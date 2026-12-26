"""Practice interpreting fictional process observations. No live system access."""
import argparse
import json
from process_lab import NOTES, Snapshot, compare, scenarios


def cases():
    records = scenarios()
    baseline = Snapshot("10:00:00", "host", "A", records[0].processes)
    for number, observation in enumerate(records, 1):
        left, right, reasons = compare(baseline, observation)
        if baseline.scope == observation.scope and {pid for pid, _ in left} & {pid for pid, _ in right}:
            reasons.append("pid")
        yield number, observation, reasons


def review(answers, lang):
    if lang not in NOTES:
        raise ValueError(f"Unsupported language: {lang}")
    tasks = list(cases())
    if len(answers) != len(tasks):
        raise ValueError("Provide one answer per case")
    result = []
    for (number, _, expected), answer in zip(tasks, answers):
        if not isinstance(answer, str):
            raise ValueError(f"Check answer {number}")
        selected = {token.strip() for token in answer.lower().split("+")}
        if selected - NOTES[lang].keys():
            raise ValueError(f"Check answer {number}")
        result.append({"case": number, "correct": selected == set(expected),
                       "missed": sorted(set(expected) - selected),
                       "extra": sorted(selected - set(expected)),
                       "notes": [NOTES[lang][key] for key in expected]})
    return {"score": sum(item["correct"] for item in result), "total": len(tasks),
            "cases": result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", choices=NOTES, default="tr")
    parser.add_argument("--answers", nargs="+")
    args = parser.parse_args()
    if args.answers:
        try:
            print(json.dumps(review(args.answers, args.lang), indent=2, ensure_ascii=False))
        except ValueError as error:
            parser.error(str(error))
    else:
        print("A · host · 10:00:00", sorted(scenarios()[0].processes))
        for number, row, _ in cases():
            print(number, row.source, row.scope, row.time, sorted(row.processes))
        print(" / ".join(NOTES[args.lang]))
