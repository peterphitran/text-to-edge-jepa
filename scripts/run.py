"""Train one method on one graph and split, and print its test scores.

    uv run python scripts/run.py cora 0 platonic

Methods:
    platonic                two JEPAs with negative edges, the rotation, then the small network (reports both stages)
    platonic-no-negatives   the same without negative edges
    plain                   the earlier JEPA that only reads text
    deal                    DEAL
Settings are chosen on validation edges only. A GPU is strongly recommended.
"""

from __future__ import annotations

import argparse
import json

from pgj import GRAPHS, METHODS
from pgj.methods import run


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("graph", choices=GRAPHS)
    parser.add_argument("split", type=int, help="random split, 0 to 9 in the results")
    parser.add_argument("method", choices=METHODS)
    parser.add_argument("--keep-edges", type=float, default=1.0, help="share of the edges between existing nodes to keep")
    args = parser.parse_args()
    print(json.dumps(run(args.graph, args.split, args.method, args.keep_edges), indent=2))


if __name__ == "__main__":
    main()
