# Mapping a competency rubric onto STAR

## The premise

STAR is a **narrative** frame — how you tell what happened. A competency rubric is an **evaluative**
frame — what counts as good. They are different kinds of thing, so "map the rubric onto STAR" cannot
mean "competency N equals Action."

What it does mean:

> **For each competency, one place in the entry carries the burden of proof.**
> Put the evidence somewhere else and the claim reads as unsupported — even when the work was excellent.

That place is recorded per section as `proofLivesIn` in `rubric.json`.

## Why it is usually not Action

Action is the naive guess, and it is often wrong. Three patterns worth recognising when you map your
own rubric:

**Anything grading how you responded rests on Situation.** If a competency distinguishes "waited to
be assigned" from "noticed it first", the evidence is **how the problem reached you**. No amount of
detail about what you did afterwards can establish it. Record the origin explicitly: self-detected,
alerted, assigned, or escalated.

**Anything grading predictability rests on the Task→Result delta.** If the bar is variance against an
estimate, the proof is the estimate and the actual. What happened in between barely matters *to that
row* — though it matters enormously to a sibling row about communicating risk early, which is exactly
why per-row scoping matters (see below).

**Anything grading absence of rework rests on negative space in Result.** No revert, no reopened
scope. An absence is invisible unless you record it on purpose, so the template asks for it as an
explicit assertion rather than leaving it implied.

## Scope claims to the row, not the section

A competency with four graded rows rarely rests on one STAR slot. A section-level claim like
"Reliability is evidenced by Situation" is true of the *incident-response* row and false of the
*instrumentation* row, which is pure Action.

So `proofLivesIn` records where the **most commonly missing** proof goes. It is a prompt, not a law.
When a section's rows genuinely diverge, say which row you are evidencing.

## Two entry types

Some competencies are earned on **other people's** work — code review, mentoring, artifacts the team
adopted. A task-keyed log cannot see them, so they score near zero forever regardless of what you
actually did. That is a container problem, not a performance problem.

`rubric.json` tags each section `evidencedBy: "delivery"` or `"contribution"`, and the two templates
match. If contribution-evidenced sections look thin at rollup, write more contribution entries — do
not raise the self-rating to compensate.

## STAR writing rules

1. **Action is "I", never "we".** A reviewer can only score what you personally did. Collaboration
   and alignment belong in Task; the Action verb stays yours. Agentless passive — "the fix was
   applied" — hides ownership just as effectively.
2. **A Result without a number is an anecdote.** "Delivered on time" is half credit. "Delivered two
   weeks early, p90 down from 800ms to 480ms, zero regressions" is full credit.
3. **Add Learning.** For senior roles the Result is not the end. One line on how the experience
   changed your approach is the self-awareness most mentoring competencies grade.
4. **Pair accomplishments with development goals.** Two or three quantified wins and one or two
   concrete growth goals is the shape reviewers expect.

## Gap checks

Run by `check.py`, which is executable code — so "the checks are mechanical" is verifiable rather
than a claim you have to trust:

```
python3 check.py ~/appraisal/<scope>-entries.md
```

Eight checks are **executable**. One is **judgement**, and is reported as a prompt rather than a
verdict — a checklist that launders opinion into finding is worse than no checklist.

| Check | Executable? | Fires when | Says |
| :--- | :--- | :--- | :--- |
| `no-evidence` | yes | Zero entries tick a section | No evidence this period. Either it went unrecorded, or it is a genuine development area. Decide which. |
| `unquantified-result` | yes | Result has no numeral carrying a unit, a `%`, or a before→after. Issue ids, PR numbers, semver and ISO dates are stripped first and do **not** count | An anecdote, not a result. Add a measurement or drop the claim. |
| `wrote-we` | yes | `\b(we\|us\|our)\b` in Action — word-boundary matched, so *used*, *because*, *reviewed* do not trip it — or agentless passive | Ownership unclear. Move collaboration to Task. |
| `estimate-missing` | yes | No estimate recorded | The on-time test is unevaluable in either direction. Try deriving it from issue metadata before accepting it as a gap. |
| `estimate-variance` | yes | Variance exceeds the rubric's threshold | Breaches the per-delivery on-time bar. Note this alone need not make the *section* Below — many rubrics set a separate, longitudinal bar. |
| `rework-detected` | yes | A revert, reopened scope, or "shipped once: no" | Breaches the no-rework test. Record the root cause and a Learning line. |
| `rework-review` | yes (a prompt) | Follow-ups recorded, but no revert | Confirm these were deliberately scoped out during review — good engineering — rather than defects found after delivery, which is rework. |
| `under-sampled` | yes | Zero contribution entries exist **and** a contribution-evidenced section has no evidence | Names the *cause*: you kept no contribution log, so the fix is logging, not activity. |
| `unsupported-rating` | **no — judgement** | Top rating claimed without evidence others adopted something | Top bars are usually about other people. Deciding whether something was genuinely adopted cannot be automated. Review by hand. |

## Deferred scope is not rework

Follow-ups you identified **during review** and deliberately scoped out to bound blast radius are the
opposite of rework — that is good engineering judgement, and most rubrics reward it. Follow-ups that
are **defects found after delivery** are rework. The checker raises them as a question because only a
human can tell the two apart.
