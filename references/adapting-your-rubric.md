# Adapting this to your own rubric

Everything downstream — the checker, the templates, the rendered report — reads from `rubric.json`.
Point it at your competency framework and the rest follows.

## Fields

| Field | Purpose |
| :--- | :--- |
| `name` | Shown in the report footer |
| `source` | URL of the authoritative rubric, if it has one |
| `pinnedAt` | Commit SHA or version you transcribed from, plus the date. **Do this** — see below |
| `guidingPrinciple.tests` | The top-level bar, if your rubric states one. Rendered as the scorecard |
| `guidingPrinciple.onTimeVariancePercent` | Drives `estimate-variance`. Set `null` if your rubric names no number, and the check disables itself |
| `sections[].name` | Must match the checkbox labels in the entry templates |
| `sections[].part` | Grouping band in the report table |
| `sections[].evidencedBy` | `delivery` or `contribution` — see below |
| `sections[].proofLivesIn` | Where the burden of proof sits for that competency |
| `sections[].mustShow` | The one thing that must appear, quoted back at you while writing |
| `ratings` | Your rating labels, lowest to highest |

## Getting `evidencedBy` right

This is the field people get wrong, and it silently costs you a rating.

Mark a section **`contribution`** when it is earned on *other people's* work — code review, mentoring,
documentation others adopted. A task-keyed log structurally cannot see these, so they score near zero
forever no matter how much of it you actually do.

Mark it **`delivery`** when it is earned on your own tickets.

If you are unsure, ask: *could I evidence this from a list of tickets I closed?* If no, it is a
contribution section.

## Pin your source, and do not treat a transcription as the rating language

If you transcribe a rubric into `rubric.json`, record the commit or version in `pinnedAt`.
Transcriptions drift, and — more subtly — **condensing a behaviour cell changes what it means**.
"Explains reasoning and helps others build mental models" is a different bar from "builds mental
models": one is about their capability, the other about yours.

So when you assign yourself a rating, quote the cell from the authoritative source, not from your
transcription. Use the transcription for scanning and for driving the tooling.

## Rubrics that are private

If your rubric belongs to an employer, keep `rubric.json` out of any public repository. A reasonable
setup:

```bash
# keep the tool public, the rubric private
echo "rubric.json" >> .gitignore
cp rubric.example.json rubric.json     # then edit locally
```

`check.py --rubric /path/to/private/rubric.json` also works, so the file need not live in the repo
at all.

## Checklist labels must match

`check.py` counts a section as evidenced by matching `- [x] <section name>` in an entry. If you rename
a section in `rubric.json`, update the checkbox lists in `templates/delivery-entry.md` and
`templates/contribution-entry.md` to match, or coverage silently reads as zero.

A quick way to regenerate them:

```bash
python3 - <<'PY'
import json
r = json.load(open("rubric.json"))
for kind in ("delivery", "contribution"):
    print("\n%s:" % kind)
    for s in r["sections"]:
        if s["evidencedBy"] == kind:
            print("- [ ] %s" % s["name"])
PY
```
