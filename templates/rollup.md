# <custom heading, or "Performance Self-Appraisal">

`<PERIOD | TICKET | EPIC>` **<scope label>** · <date range, if a period> · <ticket/epic ids>
Prepared <YYYY-MM-DD> · <N> delivery · <M> contribution
Rubric: `<name from rubric.json>` @ `<pinnedAt>`

---

## Headline accomplishments

Two or three. Each carries its ticket or epic id, one crisp sentence, and its numbers called out.

| # | Ticket / Epic | What | Measured |
| :-- | :--- | :--- | :--- |
| 1 | `<ID>` | _<one sentence>_ | `<before → after>` |
| 2 | `<ID>` | _<one sentence>_ | `<before → after>` |
| 3 | `<ID>` | _<one sentence>_ | `<before → after>` |

---

## Guiding principle

| Test | Pass | Fail | Rate | Notes |
| :--- | ---: | ---: | ---: | :--- |
| Successful — no rework | _ | _ | _% | |
| On-Time — within threshold of estimate | _ | _ | _% | _<derive from issue metadata — estimate field, target vs actual date, state transitions — before writing "not recorded">_ |
| Quality — coverage, minimal regressions | _ | _ | _% | |

---

## Section ratings

Below / Meets / Exceeds — the rubric's own words, nothing invented.

| Rubric section | Rating | Entries | Evidence | Gap checks |
| :--- | :--- | ---: | :--- | :--- |
| Technical Design | | | | |
| Reliability & Operations | | | | |
| Performance & Scale | | | | |
| Product Sense | | | | |
| Avoiding Rework | | | | |
| Delivery Predictability | | | | |
| Project Hygiene | | | | |
| Tooling & Automation | | | | |
| Code Review | | | | |
| Mentoring | | | | |
| Team Leverage | | | | |

> Before accepting any `no-evidence` row: mine the issue metadata (linked PRs, state
> transitions, comments, reporter, and a search of PRs you *reviewed*). A wall of `no-evidence` usually means shallow reading,
> not an unproductive period.

---

## Flagged gaps

Produced by `python3 check.py <scope>-entries.md`, not by eye.

| Check | Where | What it says | Disposition |
| :--- | :--- | :--- | :--- |
| | | | Fix before submitting / Accept as development goal |

---

## Development goals

One or two, each traced to the check that produced it, with a baseline as well as a target — a goal
without a baseline cannot be shown to have moved.

### 1. <goal>

| | |
| :--- | :--- |
| **From** | `<gap check that produced it>` |
| **Rubric section** | <which section this lifts> |
| **Why** | _<one line>_ |
| **Baseline now** | _<the current measured value>_ |
| **Target** | _<what will be true next period>_ |
| **Leading signal** | _<what shows progress before the target lands>_ |
| **Review by** | _<date>_ |

### 2. <goal>

_(same shape)_

---

## Honest notes

What a skeptical reader would raise: a slipped estimate and its cause, a rework item and its root
cause, a section with thin evidence. Naming these yourself beats having them surfaced in calibration.

- _

---

## Sources

Every claim above traces to one of these.

- _<ticket / PR / dashboard / CI run>_
