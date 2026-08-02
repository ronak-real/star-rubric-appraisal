# Worked example

> **Fictional.** `ACME-4471`, the service names and every number below are invented to demonstrate the
> template. Nothing here describes real work at any company. When you write a real entry, every figure
> must trace to a dashboard, a CI run, a pull request or an issue — see the "never invent a fact" rule
> in `SKILL.md`, which exists because an early draft of *this file* was reconstructed from memory and
> got five load-bearing facts wrong.

---

### ACME-4471 — Batch-load order line items to remove a read-path N+1

`Delivery entry` · Completed 2026-04-18 · Period 2026-H1

**Guiding principle** — Successful: `Pass` · On-Time: `Pass` · Quality: `Pass`

**Situation** — the context, and how the work reached me

> Origin: **assigned** — a follow-up to the RCA of the March 3 checkout incident, which identified a
> lazy-loading N+1 on the order read path.
>
> Production was healthy at the time (p90 ~240ms) but the defect was latent and would resurface on any
> traffic spike; the March incident was roughly a 30x surge. Investigating, I found the RCA had
> undercounted: an order read costs 2 + 3N queries, not 1 + 2N, because the response mapper touches
> three lazy collections per line item rather than two.

**Task** — what I owned

> What was actually needed: broader than the ticket. I mapped every entry point sharing those
> collections — the two REST reads, four queue consumers and a nightly job — and explicitly excluded
> the constant-time single-item endpoints so the fix was not oversold.
> Estimate: 4 days, decomposed as characterisation tests (1d), fix (0.5d), consumer audit (1.5d),
> review and rollout (1d).
> Aligned with before building: the payments team, who own one of the consumers — they confirmed
> batch loading would not change ordering guarantees they depend on.

**Action** — first person singular

> What I did: I added batch-size hints to the four lazy collections behind the N+1. The entire
> production diff is those annotations, so it reverts in a single commit.
> Alternative rejected, and why: widening the fetch graph instead — rejected because two sibling
> collections in the same graph raise a multiple-bag exception, and a global batch-size default would
> have required certifying every background query shape for no extra benefit on the hot path.
> Tests: **before** — characterised current behaviour, tightened to red, then green. 11 integration
> tests pinning exact query counts against a real database.
> If relevant: instrumentation added — database spans were not being traced, which is why this was
> invisible in APM; I turned them on as part of the change.

**Result** — needs a measurement

> Measured: query counts at N=60, pinned by the tests — order read **183 → 9**, legacy variant
> **243 → 11**, the incident endpoint **182 → 8**, item search **62 → 4**. Load test against a
> pre-fix environment: p99 **1233 → 509 ms**, throughput **18 → 25 req/s**. Full suite green,
> 1054 tests, 0 failures.
> Shipped once: `yes` · Follow-ups: one, identified during review and deliberately scoped out — a
> separate mapper inefficiency needing its own rework · Reverts: none · Scope reopened: no.
> Actual vs estimate: 4.5 days against 4 estimated, **12% variance**.

**Learning**

> The N+1 was invisible in APM because database spans were never instrumented, so the analysis had to
> be done by reading the mapper. Instrumenting the data layer first would have turned a multi-day
> investigation into a dashboard query — I now check span coverage before profiling by hand.

**Evidences** — at most 3

- [x] Technical Design
- [ ] Reliability & Operations
- [x] Performance & Scale
- [ ] Product Sense
- [x] Avoiding Rework
- [ ] Delivery Predictability
- [ ] Project Hygiene
- [ ] Tooling & Automation

**Links** — Issue: ACME-4471 · Pull request: acme/orders#736 · Metric source: query-count test suite, pre/post load comparison

---

## What this example demonstrates

**Reliability & Operations is unticked, and that is the honest call.** That competency's proof lives
in Situation-origin, and the origin here was *assigned*, not self-detected. The instrumentation work
is real and appears in the narrative, but one adjacent finding does not carry a competency whose rows
are about instrumentation, response and follow-through as a whole.

**A recorded follow-up did not fire `rework-detected`, and should not have.** It was identified
*during* review and deliberately scoped out to bound blast radius. Rubrics that grade rework
generally grade forward-looking behaviour — aligning early, planning migrations, not
over-engineering — rather than the absence of all subsequent work. The checker raises it as
`rework-review`, a question for a human, instead of a verdict.

**On-Time passes at 12% variance**, under the 20% threshold set in `rubric.json`. Change that number
for your own rubric and `estimate-variance` follows.
