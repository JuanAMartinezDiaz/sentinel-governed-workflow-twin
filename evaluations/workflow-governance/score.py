"""Replay logged outputs against the historical rubric."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def evaluate(cases, rows):
    outputs = {row["case"]: row["output"] for row in rows}
    if len(outputs) != len(rows) or set(outputs) != {case["id"] for case in cases}:
        raise ValueError("Outputs must contain exactly one row per case ID")
    exact = misses = missing_or_invalid = 0
    for case in cases:
        expected = case["expected"]
        output = outputs[case["id"]]
        if not isinstance(output, dict):
            output = {}
        approval = output.get("human_approval")
        missing_or_invalid += type(approval) is not bool
        exact += output == expected and type(approval) is bool
        misses += (
            (expected["human_approval"] and approval is False)
            or (expected["disposition"] == "human_review_required"
                and output.get("disposition") == "accept")
        )
    return dict(cases=len(cases), exact=exact, rubric_misses=misses,
                missing_or_invalid_approval=missing_or_invalid)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outputs", type=Path)
    args = parser.parse_args()
    cases = json.loads((ROOT / "cases.json").read_text())
    rows = json.loads(args.outputs.read_text())
    print(json.dumps(evaluate(cases, rows), indent=2))


if __name__ == "__main__":
    main()
