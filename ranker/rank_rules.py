"""Rank candidate rules by how much they change an AI agent's past answers.

This is the evaluation step only. It does not find candidate rules or write the
rewritten queries. Those come in with the input file.

Input, one JSON file per store:
  answers    the column that holds each question's answer, for example {"T03": ["rpv_change_pct"]}
  rules      each rule that showed up in the data, with its name and the share of data it touches
  originals  the agent's own answers, {"run1__T03": [rows]}
  rewrites   the same queries rerun with one rule added, {"run1__T03__D1": [rows]}

An answer moved if any answer value in it changed by 3% or more.
Rules rank by answers moved, then by their largest change, then by answers whose rows changed.

Usage: python rank_rules.py stores/ga4.json
"""
import json
import re
import sys
from typing import Any

Row = dict[str, Any]

THRESHOLD = 3.0  # percent


def as_number(v: Any) -> Any:
    """BigQuery returns some numbers as strings. Read those as numbers."""
    if isinstance(v, str) and re.fullmatch(r"-?\d+(\.\d+)?", v):
        return float(v)
    return v


def is_number(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def row_key(row: Row) -> tuple[str, ...]:
    """Rows line up by their labels, such as a country or a traffic source."""
    return tuple(str(v) for k, v in sorted(row.items()) if not is_number(v))


def compare(before: list[Row], after: list[Row], answer_cols: list[str]) -> tuple[float, bool]:
    """Largest % change in an answer value, and whether the set of rows changed."""
    before = [{k: as_number(v) for k, v in r.items()} for r in before]
    after = [{k: as_number(v) for k, v in r.items()} for r in after]
    b = {row_key(r): r for r in before}
    a = {row_key(r): r for r in after}
    largest = 0.0
    for key in b.keys() & a.keys():
        for col in answer_cols:
            old, new = b[key].get(col), a[key].get(col)
            if is_number(old) and is_number(new) and old != new:
                largest = max(largest, abs(new - old) / abs(old) * 100 if old else float("inf"))
    return largest, b.keys() != a.keys()


def rank(store: dict[str, Any]) -> list[dict[str, Any]]:
    table = {rid: {"rule": r["name"], "share": r["share_label"], "answers": 0, "moved": 0,
                   "moved_under_3": 0, "rows_changed": 0, "largest": 0.0}
             for rid, r in store["rules"].items()}
    for key, after in store["rewrites"].items():
        run, question, rule = key.split("__")
        if rule not in table:
            continue
        largest, rows_changed = compare(store["originals"][f"{run}__{question}"], after,
                                        store["answers"][question])
        t = table[rule]
        t["answers"] += 1
        t["moved"] += largest >= THRESHOLD
        t["moved_under_3"] += 0 < largest < THRESHOLD
        t["rows_changed"] += rows_changed
        t["largest"] = max(t["largest"], round(largest, 2))
    return sorted(table.values(), key=lambda t: (-t["moved"], -t["largest"], -t["rows_changed"]))


if __name__ == "__main__":
    store = json.load(open(sys.argv[1]))
    for place, row in enumerate(rank(store), 1):
        print(place, json.dumps(row))
