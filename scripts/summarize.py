"""Print the tables of the blog post from the per-split scores in results/ (standard library only)."""

from __future__ import annotations

import csv
from pathlib import Path
from statistics import mean

RESULTS = Path(__file__).resolve().parent.parent / "results"
GRAPHS = ["cora", "citeseer", "pubmed", "wikics", "bookhis"]
FULL = "rotation+negatives+network"


def read(name: str) -> list[dict[str, str]]:
    with (RESULTS / name).open() as f:
        return list(csv.DictReader(f))


def average(rows: list[dict[str, str]], column: str, **where: str) -> float:
    return mean(float(r[column]) for r in rows if all(r[k] == v for k, v in where.items()))


def table(title: str, columns: dict[str, tuple[str, str]], rows: list[dict[str, str]]) -> None:
    print(f"\n{title}\n{'':10}" + "".join(f"{c:>16}" for c in columns))
    for g in GRAPHS:
        print(f"{g:10}" + "".join(f"{average(rows, col, graph=g, method=m):16.3f}" for m, col in columns.values()))


scores = read("test_mrr.csv")
table("Test MRR, 10 splits", {"text only": ("text", "alone"), "my model": (FULL, "alone"), "my model + text": (FULL, "mixed"), "DEAL + text": ("deal", "mixed")}, scores)
table("What each part added (all mixed with text)", {
    "plain JEPA": ("plain", "mixed"), "rotation": ("rotation", "mixed"), "+ network": ("rotation+network", "mixed"),
    "+ negatives": ("rotation+negatives", "mixed"), "+ both": (FULL, "mixed"),
}, scores)

print("\nHow often a node's rotated text embedding is closest to its own edge embedding (with negative edges)")
for g in GRAPHS:
    print(f"{g:10}{average(read('agreement.csv'), 'with_negatives', graph=g):16.1%}")

print("\nWikiCS with fewer edges (mixed with text, 3 splits)")
thin = read("wikics_fewer_edges.csv")
for keep in ("1.0", "0.4", "0.125"):
    ours, deal = (average(thin, "mixed", keep_edges=keep, method=m) for m in (FULL, "deal"))
    print(f"{float(keep):>6.1%} of edges   my model {ours:.3f}   DEAL {deal:.3f}   lead {ours / deal - 1:+.0%}")
