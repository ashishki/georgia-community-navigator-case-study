"""Recalculate the public benchmark and compare recorded synthetic file receipts."""

import csv
import json
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent


def session_comparison():
    with (HERE / "session-pairs.csv").open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    followups = [row for row in rows if int(row["turn"]) > 1]
    cases = {row["case"] for row in rows}
    if len({(row["case"], row["turn"]) for row in rows}) != len(rows):
        raise ValueError("Duplicate case and turn")
    print(f"{len(cases)} cases, {len(rows)} paired turns, {len(followups)} follow-ups")
    for mode in ("fresh", "resumed"):
        seconds = median(float(row[f"{mode}_delivery_s"]) for row in followups)
        events = sum(int(row[f"{mode}_web_events"]) for row in rows)
        print(f"{mode:>7} | median follow-up {seconds:.3f} s | web events {events}")
    earlier = sum(
        float(row["resumed_delivery_s"]) < float(row["fresh_delivery_s"])
        for row in followups
    )
    print(f"Earlier with session reuse on {earlier}/{len(followups)} follow-ups")


def bank_case():
    data = json.loads((HERE / "bank-case.json").read_text(encoding="utf-8"))
    first, edit, other, back = data["steps"]
    if not (first["case"] == edit["case"] == back["case"] != other["case"]):
        raise ValueError("Expected a switch away from the bank case and back")
    original, revised = first["document"], edit["document"]
    old_value = "10 December 2026: GEL 710.00."
    new_value = "10 December 2026: GEL 810.00."
    if original["text"].count(old_value) != 1 or (
        original["text"].replace(old_value, new_value) != revised["text"]
    ):
        raise ValueError("The revision does not match the requested change")
    if revised["sha256"] == original["sha256"] or back["document"] != revised:
        raise ValueError("Check the document recorded on return")
    print("Bank case | one amount changed | latest text, size and recorded digest match")


if __name__ == "__main__":
    session_comparison()
    bank_case()
