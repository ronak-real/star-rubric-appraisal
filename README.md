# star-rubric-appraisal

A [Claude Code](https://claude.com/claude-code) skill that turns completed engineering work into
performance self-appraisal evidence — STAR-format entries mapped to **your** competency rubric, with
an **executable** gap checker.

Most self-appraisal advice stops at "use STAR and add metrics". This adds the two things that
actually make a self-appraisal survive review: it knows *where in the story* each competency's proof
belongs, and it mechanically catches the places you hand-waved.

```bash
git clone https://github.com/ronak-real/star-rubric-appraisal ~/.claude/skills/appraisal
```

Then `/appraisal` in Claude Code. Edit `rubric.json` first — the bundled one is a neutral example.

## Commands

| Command | Does |
| :--- | :--- |
| `/appraisal add <issue-id \| description>` | Append a **delivery entry** for your own work |
| `/appraisal contrib <description>` | Append a **contribution entry** — reviews, mentoring, artifacts |
| `/appraisal rollup [scope]` | Aggregate into a rated self-appraisal, Markdown + editable HTML |
| `/appraisal update [url ...]` | Re-fetch the rubric, report what changed, ingest extra source docs |

Output lands in `~/appraisal/`. Scope is a period, a ticket, or an epic — it renders as a badge in the
report header so the document states what it covers.

## The two ideas worth stealing

### 1. The proof for a competency is usually not in Action

STAR is a *narrative* frame; a rubric is an *evaluative* frame. So the mapping isn't
"competency N = Action" — it's **where the burden of proof lives**, recorded per section as
`proofLivesIn`. Three patterns where the naive guess is wrong:

| If the competency grades… | Proof lives in | Because |
| :--- | :--- | :--- |
| How you responded to problems | **Situation** | The bar is "waited to be assigned" vs "noticed it first" — that's *how the problem reached you*. Nothing you did afterwards can establish it. |
| Predictability | **Task→Result delta** | The bar is variance against estimate. What happened in between barely matters *to that row*. |
| Avoiding rework | **Result, as an absence** | No revert, no reopened scope. An absence is invisible unless recorded on purpose. |

### 2. Some competencies are earned on other people's work

Code review, mentoring, artifacts the team adopted — a task-keyed log **structurally cannot see
them**, so they score near zero forever no matter how much of it you do. That's a container problem,
not a performance problem.

`rubric.json` tags each section `evidencedBy: "delivery"` or `"contribution"`, and there are two entry
templates to match. The `under-sampled` check exists to tell you the fix is *logging*, not activity.

## The gap checker

`check.py` is real code, not a prose checklist. That distinction matters: an earlier version of this
tool *described* its checks as "mechanical" while shipping no implementation, which meant the same
model that wrote an entry also graded it. Two independent adversarial reviews found that two of the
checks were, on inspection, broken:

- `under-sampled` **could never fire** — its condition was structurally unsatisfiable.
- `unquantified-result` **passed on any digit**, so `v1.0.364, 2026-06-29, #736` scored as a measurement.
- `wrote-we` as specified was **substring matching** — it would have flagged "**us**ed",
  "beca**us**e" and "revie**we**d" in nearly every entry.

All are now word-boundary matched, identifier-stripped, and covered by adversarial test cases.

```bash
python3 check.py ~/appraisal/2026-H1-entries.md
python3 check.py ~/appraisal/2026-H1-entries.md --json
python3 check.py entries.md --rubric ~/private/rubric.json
```

Eight checks are executable. One — `unsupported-rating` — is judgement, and is reported as a **prompt
rather than a verdict**, because a checklist that launders opinion into finding is worse than no
checklist.

Two calls the checker deliberately gets nuanced:

- **Deferred scope is not rework.** Follow-ups identified *during review* and scoped out to bound
  blast radius are good engineering; defects found *after delivery* are rework. It raises them as a
  question rather than a verdict.
- **Passive voice only matters when you never say what you did.** "Spans were not being traced"
  describes background state; it isn't hiding you. The check fires only when an Action contains no
  first-person claim at all.

## The report

`templates/rollup.html` is self-contained — no CDN, no framework, no build step.

- **Editable in place.** Every field binds to a JSON path in an embedded data island. Edit → Save
  writes back into that island and re-serialises the whole file (File System Access API where
  supported, download fallback otherwise). Verified round trip: edit → save → reopen → edit still there.
- **Fails loudly.** Malformed JSON renders an error panel with the parse error, never a blank page —
  a blank appraisal reads as "no gaps found", the worst possible failure here.
- **Theme-aware and print-ready.** Light/dark via tokens; the toolbar drops out when printing.

Because edits live in the data island rather than the markup, a later rollup must read the existing
island first and treat hand-edited fields as authoritative — otherwise it clobbers them.

## Never invent a fact

The rule the whole thing is built around, and it was learned the hard way: an early worked example
here was reconstructed from session notes rather than read from source. It fabricated the Situation,
invented a rejected alternative, and asserted "no follow-ups" when the pull request tracked two —
landing on precisely the three fields the mapping calls sole proof for three separate competencies.

The real sources held *stronger* evidence than the invention. So the Situation origin, the rejected
alternative, and the shipped-once assertion must each trace to a URL, and sources override
recollection. If a metric isn't in a dashboard, CI run, PR or issue, it's written `not measured` and
the checker flags it.

## Layout

```
SKILL.md                          driver — commands, rules, metadata-mining guidance
rubric.json                       your competency rubric (edit this first)
rubric.example.json               pristine copy to reset from
check.py                          executable gap checker
references/star-mapping.md        where the proof lives, and the checks
references/adapting-your-rubric.md pointing it at your own framework
templates/                        delivery-entry · contribution-entry · rollup (md + html)
examples/                         a fully synthetic worked example
```

## Using a private rubric

If your rubric belongs to an employer, keep it out of the repo:

```bash
echo "rubric.json" >> .gitignore
cp rubric.example.json rubric.json     # edit locally, never commit
```

`--rubric /path/to/private/rubric.json` also works, so it needn't live here at all.

## Licence

MIT — see [LICENSE](LICENSE).
