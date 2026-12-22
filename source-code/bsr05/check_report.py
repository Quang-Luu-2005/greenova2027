"""Verify aggregate validation statistics without recordings or model weights."""

import csv
import json
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[2] / "result/bsr05"


def check(actual, expected, label):
    if actual != expected:
        raise ValueError(f"{label}: {actual} != {expected}")


def verify(models):
    baseline = models["V4"]["dev"]
    for model, metrics in models.items():
        groups = metrics["dev"]
        check(groups.keys(), baseline.keys(), model)
        for group, row in groups.items():
            for field in ("clips", "words", "characters"):
                check(row[field], baseline[group][field], f"{model}/{group}/{field}")
            for metric, errors, total in (("WER", "errors", "words"),
                                          ("CER", "char_errors", "characters")):
                rate = round(100 * row[errors] / row[total], 4)
                check(rate, row[metric], f"{model}/{group}/{metric}")
        for total, parts in (("single", ["north", "central", "south"]),
                             ("turns", ["fast_turns", "spaced_turns"])):
            for field in ("clips", "words", "errors", "characters", "char_errors"):
                check(sum(groups[p][field] for p in parts), groups[total][field],
                      f"{model}/{total}/{field}")


def main():
    report = json.loads((RESULTS / "v6/comparison.json").read_text(encoding="utf-8"))
    verify(report["full"])
    verify(report["legacy"])
    with (RESULTS / "v6/epochs.csv").open(encoding="utf-8-sig", newline="") as f:
        epochs = list(csv.DictReader(f))
    check(len(epochs), 13, "epochs")
    chosen, = [row for row in epochs if float(row["epoch"]) == report["epoch"]]
    v4, v6 = (report["full"][model]["dev"] for model in ("V4", "V6"))
    print("Group       Samples   WER V4   WER V6   Change in word errors")
    for group in ("single", "north", "central", "south", "76", "92", "turns"):
        a, b = v4[group], v6[group]
        check(float(chosen["wer_" + group]), b["WER"], group)
        print(f"{group:10} {b['clips']:8} {a['WER']:8.2f} {b['WER']:8.2f}"
              f" {b['errors'] - a['errors']:+8}")
    for key in ("negation_errors", "numbers_errors", "units_errors", "codes_errors"):
        check(int(chosen[key]), v6["single"][key] + v6["turns"][key], key)
    print(f"OK - epoch {report['epoch']}, step {chosen['step']}")


if __name__ == "__main__":
    main()
