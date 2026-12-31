"""Two JEPAs, one on node text and one on edges, for predicting the edges of new nodes."""

# Kept here, away from torch, so scripts/modal_run.py can use them on a computer that only has Modal installed.
GRAPHS = ("cora", "citeseer", "pubmed", "wikics", "bookhis")
METHODS = ("platonic", "platonic-no-negatives", "plain", "deal")
