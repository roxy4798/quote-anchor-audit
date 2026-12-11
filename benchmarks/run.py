import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from engine import analyze

def load(name):
    return json.loads((ROOT / "examples" / (name + ".json")).read_text(encoding="utf-8"))

# Expected outcomes for each anchor in the three documented workflows.
LABELS = {
    "retention": {"appeals": "missing", "retention": "offset_changed"},
    "service-levels": {"gold-sla": "same_offset", "unspecified-tier": "ambiguous"},
    "transcript": {"unassigned": "baseline_unresolved", "speaker": "context_changed",
                   "deadline": "offset_changed"},
}


def first_match(before, after, quote):
    old, new = before.find(quote), after.find(quote)
    if old < 0:
        return "baseline_unresolved"
    if new < 0:
        return "missing"
    return "same_offset" if old == new else "offset_changed"


def main():
    totals = {"cases": 0, "first_match_correct": 0, "analyzer_correct": 0}
    for name, labels in LABELS.items():
        data = load(name)
        actual = {row["id"]: row["status"] for row in analyze(data)["anchors"]}
        for row in data["anchors"]:
            key = row["id"]
            expected = labels[key]
            baseline = first_match(data["before"], data["after"], row["quote"])
            totals["first_match_correct"] += int(baseline == expected)
            totals["analyzer_correct"] += int(actual[key] == expected)
            totals["cases"] += 1
    print(json.dumps(totals, sort_keys=True))
    return int(totals["analyzer_correct"] != totals["cases"])


if __name__ == "__main__":
    raise SystemExit(main())
