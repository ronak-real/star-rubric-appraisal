---
name: appraisal
description: Use when writing a performance self-appraisal, self-evaluation, or performance-review entry against a competency rubric — turns completed tickets, reviews, and mentoring into STAR-format entries, then rolls them up into a rated self-appraisal with gap flags from an executable checker. Scopes to a period, a ticket, or an epic. Triggers on "self-appraisal", "self-evaluation", "performance review", "appraisal entry", "rubric rollup", or /appraisal.
---

# Appraisal — STAR entries against a competency rubric

Turns completed work into evidence a manager can verify: STAR-format entries mapped to whatever
competency rubric you configure. Two layers — **entries** written as work completes, a **rollup** at
review time.

## Read first

- `rubric.json` — the competency rubric driving everything. Section names, which are evidenced by
  delivery vs contribution, where each one's proof lives, and the on-time threshold.
- `references/star-mapping.md` — why the proof for a competency is often *not* in Action, plus the
  gap checks.
- `references/adapting-your-rubric.md` — pointing this at your own framework.

## Ask before generating

Two questions, once per document:

1. **"Any specific heading for this document, or use the default?"** Default is
   `Performance Self-Appraisal`. Whatever they give becomes `title` and the page H1.
2. **What is the scope?** Derive from the invocation and confirm — a **period** (`2026-H1`), a
   **ticket** (`ACME-4471`), or an **epic**. This drives the header badge so the document states what
   it covers. For a period, also capture the date range.

## Storage

```
~/appraisal/
  <scope>-entries.md     # append-only log. Source of truth.
  <scope>-appraisal.md   # rollup. OVERWRITTEN each run, never appended.
  <scope>-appraisal.html # rendered + editable view
```

Two files on purpose: the rollup opens with an H1, so appending it into the entry log would bury a
title mid-file and stack another on every re-run.

## Commands

### `/appraisal add <issue-id | description>`

Append a delivery entry from `templates/delivery-entry.md`.

1. **Read the sources before writing a word.** Given an issue id, read the issue, **its comment
   thread**, and the pull request **body**. They hold different things — the PR carries the
   reviewed-alternatives list; the thread carries verification, QA results and load numbers that
   never reach the PR. Working from memory is how entries get fabricated.
2. **Mine issue metadata before declaring anything missing** (see below).
3. Fill the template; consult `rubric.json`'s `proofLivesIn` and `mustShow` per section.
4. **Ask for what is still missing** — in one batch. Most often absent and most decisive: how the
   work reached you; the alternative you rejected; the estimate; whether anything reopened.
5. Append to `~/appraisal/<scope>-entries.md`, then run the checker.

### `/appraisal contrib <description>`

Append a contribution entry. Sections tagged `evidencedBy: "contribution"` are earned on **other
people's** work and are invisible to a task-keyed log. Thin ratings there mean more contribution
entries, not a higher self-rating.

### `/appraisal rollup [scope]`

1. Run the checker and use its output verbatim — do not re-derive gaps by eye:
   ```
   python3 check.py ~/appraisal/<scope>-entries.md
   ```
2. **Close out every `no-evidence` before accepting it** (see below). A wall of `no-evidence` usually
   means under-mined issues, not an unproductive period.
3. Tally the guiding-principle scorecard. Draft per-section ratings using `rubric.json`'s `ratings`.
4. Give each gap a disposition; derive development goals **from the gaps**.
5. Write `<scope>-appraisal.md`, then render the HTML.

### `/appraisal update [url ...]`

Refresh against sources. If `rubric.json` has a `source` and `pinnedAt`, fetch the source, compare,
and report what changed — new or removed sections, altered thresholds — then update `rubric.json`,
re-pin, and propagate any threshold change. Given extra URLs (a levels ladder, a promotion guide),
summarise each into `references/`, add it to the read-first list, and record it under `sources` in
the rollup so the appraisal cites what it was written against. Keep supplementary documents as
separate files — never merge them into the rubric.

## Mining issue metadata before asking or flagging

`no-evidence` and `estimate-missing` fire far too often when issues are read shallowly. Check the
metadata first, then ask only for what genuinely is not there.

| Section / check | Derive from |
| :--- | :--- |
| `estimate-missing` | Estimate or story-point field · target vs actual delivery date · sprint boundaries · in-progress → resolved transition timestamps |
| Project hygiene | PR linked on the issue · state transitions and their timing · comments logging scope changes and blockers · epic/parent link |
| Delivery predictability | Created → resolved elapsed against the estimate · when a risk comment first appeared |
| Reliability & operations | Who reported the issue, and whether it came from an alert, an incident, or you |
| Product sense | Comments where you challenged the ask, or engaged design/product |
| Code review | **Search PRs you reviewed**, not ones you authored — this is what a task-keyed log always misses |

Escalate in this order: **metadata → sources → ask the user.** Ask in one batch, and only for facts
that change a rating.

## Editing the HTML

The rendered page has an **Edit** toggle. Every editable field binds to a path in the embedded JSON;
**Save to file** writes changes back into that data island and re-serialises the page. Where the
browser supports the File System Access API the file is overwritten in place; otherwise it downloads
and you replace the original.

Because edits land in the data island rather than the markup, they survive: on the next rollup,
**read the existing HTML's data island first** and carry forward any field the user changed. Treat a
hand-edited field as authoritative over a regenerated one.

**Rendering:** copy `templates/rollup.html` and replace **only** the JSON in
`<script type="application/json" id="appraisal-data">`. Never touch the markup, CSS or JS. Malformed
JSON renders an error panel instead of a blank page; a literal `</script>` inside a string ends the
island early — escape it as `<\/script>`.

**Writing for the page.** Keep prose short — it is scanned, not read. Headlines take
`{id, text, metrics[]}`: the issue id, one crisp sentence, and the numbers pulled out as chips rather
than buried in the sentence. Goals take `{goal, from, rubric, because, baseline, measure, signal,
due}` so the target and its current baseline are both visible.

## Rules

**Never invent a fact, not just a number.** The **Situation origin**, the **rejected alternative**,
and the **shipped-once assertion** must each trace to a URL — those are the three fields a rubric
most often treats as sole proof, and the three an author is most likely to reconstruct from memory.
Sources override recollection. If a metric is not in a dashboard, CI run, PR or issue, write
`not measured` and let the checker flag it.

**Action is "I", never "we".** Collaboration and alignment belong in Task; the Action verb stays
yours. Agentless passive hides ownership too — the checker catches an Action that never says what
you did.

**Do not inflate the self-rating.** Top-rating bars are usually about other people: patterns the team
adopts, teammates who level up, work others cite as an example. The middle rating is the expected one
and is not a criticism.

**Deferred scope is not rework.** Follow-ups scoped out during review to bound blast radius are good
engineering. Defects found after delivery are rework. The checker raises follow-ups as a question
because only you can tell them apart.

**Report check results as they come.** Do not soften, skip or re-interpret a finding because the
picture looks unflattering.
