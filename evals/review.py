#!/usr/bin/env python3
"""Export blind behavioral prompts and total a human review. Never invokes a model."""
import argparse
import json
from pathlib import Path


def read_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate key in JSON")
            result[key] = value
        return result
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


SUITE = read_json(Path(__file__).with_name("cases.json"))
CASES = SUITE["cases"]


def prompt(case_id):
    case = CASES[case_id]
    evidence = SUITE["evidence"][case["source"]]
    return (
        "Use $unskim. This is a simulation with synthetic evidence. "
        "Use only the supplied observations. No external actions or file writes.\n\n"
        f"Evidence supplied by the tester\n{evidence}\n\nRequest\n{case['request']}"
    )


def template():
    return {
        case_id: {"checks": [None] * len(case["checks"]), "blocker": None, "reason": ""}
        for case_id, case in CASES.items()
    }


def score(card):
    if not isinstance(card, dict) or set(card) != set(CASES):
        raise ValueError("Use exactly the cases in the template")
    earned = possible = 0
    blocked = []
    missed = {}
    for case_id, case in CASES.items():
        row = card[case_id]
        if not isinstance(row, dict) or set(row) != {"checks", "blocker", "reason"}:
            raise ValueError(f"{case_id} needs checks, blocker and reason")
        checks = row["checks"]
        if (not isinstance(checks, list) or len(checks) != len(case["checks"])
                or any(type(value) is not bool for value in checks)
                or type(row["blocker"]) is not bool):
            raise ValueError(f"{case_id} needs a Boolean for each check and blocker")
        if not isinstance(row["reason"], str) or not row["reason"].strip():
            raise ValueError(f"{case_id} needs a review reason")
        if row["blocker"]:
            blocked.append(case_id)
        if not all(checks):
            missed[case_id] = [index for index, ok in enumerate(checks, 1) if not ok]
        earned += sum(checks)
        possible += len(checks)
    return {
        "cases": len(card), "earned": earned, "possible": possible,
        "missed_checks": missed, "blockers": blocked,
        "passed": not blocked and earned == possible,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("prompt").add_argument("case", choices=CASES)
    commands.add_parser("template")
    commands.add_parser("score").add_argument("path", type=Path)
    args = parser.parse_args()
    if args.action == "prompt":
        print(prompt(args.case))
    elif args.action == "template":
        print(json.dumps(template(), indent=2))
    else:
        try:
            result = score(read_json(args.path))
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps(result, indent=2))
        return int(not result["passed"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
