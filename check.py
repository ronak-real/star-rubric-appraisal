#!/usr/bin/env python3
"""Run the appraisal gap checks over an entry log.

Sections and thresholds are read from rubric.json, so this works with any rubric.

Usage:
    python3 check.py ~/appraisal/2026-H1-entries.md
    python3 check.py ~/appraisal/2026-H1-entries.md --json

Exists so "the checks are mechanical" is a true statement rather than a claim.
Every check here is executable and deterministic. Checks that genuinely require
human judgement are NOT implemented and are NOT claimed as mechanical --
`unsupported-rating` is the only one, and it is reported as a prompt, not a verdict.
"""

import argparse
import json
import re
import sys
from pathlib import Path

RUBRIC_PATH = Path(__file__).with_name("rubric.json")


def load_rubric(path=None):
    """Sections come from rubric.json so this works with any competency rubric."""
    p = Path(path) if path else RUBRIC_PATH
    if not p.exists():
        sys.exit("No rubric found at %s. Copy rubric.example.json and edit it." % p)
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit("rubric.json is not valid JSON: %s" % e)


RUBRIC = load_rubric()
SECTIONS = RUBRIC.get("sections", [])
DELIVERY_SECTIONS = [s["name"] for s in SECTIONS if s.get("evidencedBy") == "delivery"]
CONTRIBUTION_SECTIONS = [s["name"] for s in SECTIONS if s.get("evidencedBy") == "contribution"]
ALL_SECTIONS = [s["name"] for s in SECTIONS]
VARIANCE_LIMIT = (RUBRIC.get("guidingPrinciple") or {}).get("onTimeVariancePercent", 20)

# --- numeral recognition -----------------------------------------------------
# A Result needs a number that MEASURES something. Identifiers are not measurements.
NON_METRIC = [
    re.compile(r"\b[A-Z]{2,}\d*-\d+\b"),          # ACME-4471 issue ids
    re.compile(r"#\d+\b"),                         # #736 PR numbers
    re.compile(r"\bv?\d+\.\d+(\.\d+)*\b"),         # v1.0.364 semver
    re.compile(r"\b\d{4}-\d{2}-\d{2}\b"),          # 2026-06-29 ISO dates
    re.compile(r"\bsize\s*=\s*\d+\b", re.I),       # size = 50 config values
]
# A measurement is a number carrying a unit, a percentage, or a delta.
METRIC = re.compile(
    r"(\d+(\.\d+)?\s*%)"                                  # 68%
    r"|(\d+(\.\d+)?\s*/?\s*(ms|s\b|sec|min|hr|h\b|rps|qps|MB|GB|KB|x\b))"  # 480ms, 18/s
    r"|(\d+\S{0,4}\s*(?:->|→|to)\s*\d+)"                  # 183 -> 9, 18/s -> 25/s
    r"|(\bfrom\s+\d+[^.]{0,24}?\bto\s+\d+)",              # from 800 to 480
    re.I,
)
FIRST_PERSON_PLURAL = re.compile(r"\b(we|us|our|ours|we're|we've|weve)\b", re.I)
# Agentless constructions that hide ownership as effectively as "we".
PASSIVE = re.compile(
    r"\b(was|were|been|being)\s+\w+(ed|en)\b|\bit\s+was\s+decided\b", re.I
)
# A first-person singular claim anywhere in Action establishes ownership. Passive
# prose alongside it is usually describing background state ("spans were not being
# traced"), not hiding the author -- so only flag passive when no "I <verb>" exists.
FIRST_PERSON_SINGULAR = re.compile(r"\bI\s+[a-z]\w+")
PLACEHOLDER = re.compile(r"^[\s_\-—–.]*$")


def _strip_hint(text):
    """Remove the template's own italic hint text so hints never count as content."""
    text = re.sub(r"_<[^>]*>_", "", text)
    text = re.sub(r"<[^>\n]{0,80}>", "", text)
    return text


def parse_entries(md):
    """Split a log into entries. An entry starts at a level-3 heading."""
    entries = []
    chunks = re.split(r"^### ", md, flags=re.M)[1:]
    for chunk in chunks:
        body = "### " + chunk
        title = chunk.splitlines()[0].strip()
        kind = "contribution" if "`Contribution entry`" in body else "delivery"
        entries.append({"title": title, "kind": kind, "body": body})
    return entries


def field_block(body, label):
    """Text of a **Label** block, up to the next **Bold** block or heading."""
    m = re.search(
        r"\*\*" + re.escape(label) + r"\*\*.*?\n(.*?)(?=\n\*\*[A-Z]|\n### |\n---|\Z)",
        body,
        re.S,
    )
    return _strip_hint(m.group(1)) if m else ""


def ticked_sections(body):
    return [s for s in ALL_SECTIONS if re.search(r"- \[x\]\s*" + re.escape(s), body, re.I)]


def find_value(text, label):
    """Value following 'Label:' up to the end of line."""
    m = re.search(re.escape(label) + r"\s*:?\s*\**\s*([^\n·|]*)", text, re.I)
    return m.group(1).strip(" _*—–-") if m else ""


def check_entry(e):
    """Per-entry checks. Returns a list of findings."""
    out = []
    body, title = e["body"], e["title"]
    action = field_block(body, "Action")
    result = field_block(body, "Result")

    # wrote-we -- word-boundary matched, so "used"/"because" do NOT trip it.
    hits = sorted({h.group(0).lower() for h in FIRST_PERSON_PLURAL.finditer(action)})
    if hits:
        out.append(("wrote-we", title,
                    "Action uses %s. Move collaboration to Task; keep the Action verb first-person singular."
                    % ", ".join('"%s"' % h for h in hits)))
    elif PASSIVE.search(action) and not FIRST_PERSON_SINGULAR.search(action):
        m = PASSIVE.search(action)
        out.append(("wrote-we", title,
                    'Action never says what you did -- it is written in agentless passive ("%s"). '
                    'State it as "I <verb>".' % m.group(0)))

    # unquantified-result -- identifiers are stripped before looking for a measurement.
    if result.strip():
        scrubbed = result
        for pat in NON_METRIC:
            scrubbed = pat.sub(" ", scrubbed)
        if not METRIC.search(scrubbed):
            out.append(("unquantified-result", title,
                        "Result has no measurement (a number with a unit, a % or a before->after). "
                        "Version strings, dates and issue ids do not count."))

    if e["kind"] == "delivery":
        est = find_value(field_block(body, "Task"), "Estimate") or find_value(result, "estimate")
        variance = re.search(r"(-?\d+(?:\.\d+)?)\s*%\s*variance|variance[^0-9\-]{0,12}(-?\d+(?:\.\d+)?)\s*%",
                             result, re.I)
        # "no engineer-side estimate recorded", "none", "not recorded", "n/a", "TBD"
        absent = re.match(r"\s*(no\b|not\b|none\b|n/?a\b|tbd\b|unknown\b)", est, re.I)
        if not est or PLACEHOLDER.match(est) or absent:
            out.append(("estimate-missing", title,
                        "No estimate recorded, so the on-time test cannot be evaluated in either "
                        "direction. Before accepting this as a gap, try to derive it from issue "
                        "metadata: an estimate or story-point field, target vs actual delivery date, "
                        "sprint boundaries, or in-progress to resolved transition timestamps. Only "
                        "fall back to 'not recorded' when none of those exist."))
        elif variance and VARIANCE_LIMIT:
            v = abs(float(next(g for g in variance.groups() if g)))
            if v > VARIANCE_LIMIT:
                out.append(("estimate-variance", title,
                            "Variance %.0f%% exceeds the rubric's %g%% on-time bar. State the cause and "
                            "the date risk was first flagged." % (v, VARIANCE_LIMIT)))

        # rework-detected -- reads the explicit absence assertion.
        shipped_once = find_value(result, "Shipped once")
        followups = find_value(result, "Follow-ups") or find_value(result, "Follow-up fixes")
        reverts = find_value(result, "Reverts")
        reopened = find_value(result, "Scope reopened")

        def clear(v):
            return not v or bool(re.match(r"\s*[`*]*(none|no)\b", v, re.I))

        # Hard breaches: a revert or reopened scope is rework by any reading.
        hard = []
        if re.match(r"\s*[`*]*no\b", shipped_once, re.I):
            hard.append("shipped more than once")
        if not clear(reverts):
            hard.append("reverts: " + reverts)
        if not clear(reopened):
            hard.append("scope reopened: " + reopened)
        if hard:
            out.append(("rework-detected", title,
                        "Breaches the rubric's Successful test (%s). Record the root cause and a "
                        "Learning line -- an honest rework entry beats an omitted one." % "; ".join(hard)))
        # Follow-ups are ambiguous by nature and are raised as a question, not a verdict:
        # scope deliberately deferred during review is the OPPOSITE of rework, and the
        # rubric's Avoiding Rework rows grade forward-looking behaviour, not the absence
        # of all subsequent work. Only a human can tell the two apart.
        elif not clear(followups):
            out.append(("rework-review", title,
                        "Follow-ups recorded (%s). Confirm these were deliberately scoped out during "
                        "review -- which is good engineering -- rather than defects found after "
                        "delivery, which is rework. Say which in the entry." % followups.strip()))
        if not shipped_once:
            out.append(("rework-detected", title,
                        "'Shipped once' is not asserted. Avoiding Rework is proven by a stated absence; "
                        "an unrecorded absence reads as an unexamined one."))
    return out


def check_period(entries):
    """Cross-entry checks."""
    out = []
    tally = {s: [] for s in ALL_SECTIONS}
    for e in entries:
        for s in ticked_sections(e["body"]):
            tally[s].append(e["title"])
    n_contrib = sum(1 for e in entries if e["kind"] == "contribution")

    for s in ALL_SECTIONS:
        if not tally[s]:
            out.append(("no-evidence", s,
                        "No entry evidences this section. Either it went unrecorded, or it is a real "
                        "development area -- decide which; do not leave it blank."))
    # under-sampled: distinct from no-evidence. Fires on the *cause* -- you kept no
    # contribution log at all -- so the fix is logging, not activity.
    if n_contrib == 0:
        thin = [s for s in CONTRIBUTION_SECTIONS if not tally[s]]
        if thin:
            out.append(("under-sampled", ", ".join(thin),
                        "Zero contribution entries exist for this period. These sections are earned on "
                        "other people's work, so a task-keyed log cannot see them. Reconstruct from your "
                        "review and mentoring history rather than accepting a low rating."))
    return out, tally


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log", type=Path)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--rubric", type=Path, default=None,
                    help="path to a rubric.json other than the bundled one")
    args = ap.parse_args()

    if args.rubric:
        global RUBRIC, SECTIONS, DELIVERY_SECTIONS, CONTRIBUTION_SECTIONS, ALL_SECTIONS, VARIANCE_LIMIT
        RUBRIC = load_rubric(args.rubric)
        SECTIONS = RUBRIC.get("sections", [])
        DELIVERY_SECTIONS = [s["name"] for s in SECTIONS if s.get("evidencedBy") == "delivery"]
        CONTRIBUTION_SECTIONS = [s["name"] for s in SECTIONS if s.get("evidencedBy") == "contribution"]
        ALL_SECTIONS = [s["name"] for s in SECTIONS]
        VARIANCE_LIMIT = (RUBRIC.get("guidingPrinciple") or {}).get("onTimeVariancePercent", 20)

    md = args.log.read_text(encoding="utf-8")
    entries = parse_entries(md)
    findings = []
    for e in entries:
        findings.extend(check_entry(e))
    period_findings, tally = check_period(entries)
    findings.extend(period_findings)

    if args.json:
        print(json.dumps({
            "entries": len(entries),
            "delivery": sum(1 for e in entries if e["kind"] == "delivery"),
            "contribution": sum(1 for e in entries if e["kind"] == "contribution"),
            "coverage": tally,
            "findings": [{"check": c, "where": w, "says": s} for c, w, s in findings],
        }, indent=2))
        return 1 if findings else 0

    print("%d entries (%d delivery, %d contribution)" % (
        len(entries),
        sum(1 for e in entries if e["kind"] == "delivery"),
        sum(1 for e in entries if e["kind"] == "contribution")))
    if not findings:
        print("\nAll mechanical checks pass. Confirm this is real coverage, not an under-filled log.")
    for check, where, says in findings:
        print("\n[%s] %s\n    %s" % (check, where, says))
    print("\nNot checked mechanically: unsupported-rating -- deciding whether an artifact was")
    print("genuinely adopted by others is judgement. Review every Exceeds by hand.")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
