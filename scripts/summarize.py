"""Print the tables of the blog post from the per-split scores in results/ (standard library only)."""

from __future__ import annotations

import csv
from pathlib import Path
from statistics import mean

RESULTS = Path(__file__).resolve().parent.parent / "results"
FULL = "rotation+negatives+network"
EDGE_TEST_SHARES = ("1.0", "0.4", "0.125")

# column title -> (method, score)
MAIN_TABLE = {
    "text only": ("text", "alone"),
    "my model": (FULL, "alone"),
    "my model + text": (FULL, "mixed"),
    "DEAL + text": ("deal", "mixed"),
}
PARTS_TABLE = {
    "plain JEPA": ("plain", "mixed"),
    "rotation": ("rotation", "mixed"),
    "+ network": ("rotation+network", "mixed"),
    "+ negatives": ("rotation+negatives", "mixed"),
    "+ both": (FULL, "mixed"),
}

Rows = list[dict[str, str]]


def read(name: str) -> Rows:
    with (RESULTS / name).open() as f:
        return list(csv.DictReader(f))


def average(rows: Rows, column: str, **where: str) -> float:
    return mean(float(row[column]) for row in rows if all(row[key] == value for key, value in where.items()))


def print_table(title: str, columns: dict[str, tuple[str, str]], scores: Rows, graphs: list[str]) -> None:
    print(f"\n{title}\n{'':10}" + "".join(f"{name:>16}" for name in columns))
    for graph in graphs:
        values = (average(scores, column, graph=graph, method=method) for method, column in columns.values())
        print(f"{graph:10}" + "".join(f"{value:16.3f}" for value in values))


def print_agreement(graphs: list[str]) -> None:
    print("\nHow often a node's rotated text embedding is closest to its own edge embedding (with negative edges)")
    rows = read("agreement.csv")
    for graph in graphs:
        print(f"{graph:10}{average(rows, 'with_negatives', graph=graph):16.1%}")


def print_edge_test() -> None:
    print("\nWikiCS with fewer edges (mixed with text, 3 splits)")
    rows = read("wikics_fewer_edges.csv")
    for share in EDGE_TEST_SHARES:
        platonic, deal = (average(rows, "mixed", keep_edges=share, method=method) for method in (FULL, "deal"))
        print(f"{float(share):>6.1%} of edges   my model {platonic:.3f}   DEAL {deal:.3f}   lead {platonic / deal - 1:+.0%}")


def main() -> None:
    scores = read("test_mrr.csv")
    graphs = list(dict.fromkeys(row["graph"] for row in scores))
    print_table("Test MRR, 10 splits", MAIN_TABLE, scores, graphs)
    print_table("What each part added (all mixed with text)", PARTS_TABLE, scores, graphs)
    print_agreement(graphs)
    print_edge_test()


if __name__ == "__main__":
    main()
