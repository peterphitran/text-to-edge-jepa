"""Build ogbn-arxiv with SBERT features for the chronological cold-start split, on Modal.

Downloads the OGB arXiv graph (edges, publication year, node -> MAG paper id) and its titles and
abstracts from snap.stanford.edu, embeds "Title: ... \\tAbstract: ..." with sentence-transformers
all-MiniLM-L6-v2 (the model behind the Graph-COM sbert_x features used for the other graphs), and saves
arxiv_chrono.npz (num_nodes, undirected edges u < v, unit-norm float32 embeddings, year) to the Modal
volume pgj-arxiv.

    modal run scripts/modal_arxiv_prepare.py::main
"""

from __future__ import annotations

import modal

image = modal.Image.debian_slim(python_version="3.12").pip_install(
    "numpy", "pandas", "torch", "sentence-transformers"
)
volume = modal.Volume.from_name("pgj-arxiv", create_if_missing=True)
app = modal.App("pgj-arxiv-prepare", image=image)

GRAPH_URL = "https://snap.stanford.edu/ogb/data/nodeproppred/arxiv.zip"
TEXT_URL = "https://snap.stanford.edu/ogb/data/misc/ogbn_arxiv/titleabs.tsv.gz"


@app.function(gpu="L4", cpu=8.0, memory=32768, timeout=3 * 3600, volumes={"/vol": volume})
def prepare() -> dict:
    import csv
    import urllib.request
    import zipfile
    from pathlib import Path

    import numpy as np
    import pandas as pd
    from sentence_transformers import SentenceTransformer

    work = Path("/tmp/arxiv")
    work.mkdir(exist_ok=True)
    urllib.request.urlretrieve(GRAPH_URL, work / "arxiv.zip")
    urllib.request.urlretrieve(TEXT_URL, work / "titleabs.tsv.gz")
    with zipfile.ZipFile(work / "arxiv.zip") as z:
        z.extractall(work)
    root = work / "arxiv"

    edges = pd.read_csv(root / "raw/edge.csv.gz", header=None).to_numpy(dtype=np.int64)
    year = pd.read_csv(root / "raw/node_year.csv.gz", header=None).to_numpy(dtype=np.int64).ravel()
    pid = pd.read_csv(root / "mapping/nodeidx2paperid.csv.gz")["paper id"].to_numpy(dtype=np.int64)
    n = len(year)
    assert len(pid) == n

    text = pd.read_csv(work / "titleabs.tsv.gz", sep="\t", header=None, names=["pid", "title", "abstract"],
                       quoting=csv.QUOTE_NONE, dtype=str, keep_default_na=False)
    text = text[text["pid"].str.fullmatch(r"\d+")]
    by_pid = dict(zip(text["pid"].astype(np.int64), zip(text["title"], text["abstract"]), strict=True))
    docs, missing = [], 0
    for p in pid:
        t, a = by_pid.get(int(p), ("", ""))
        missing += int(not t and not a)
        docs.append(f"Title: {t.strip()}\tAbstract: {a.strip()}")

    u, v = np.minimum(edges[:, 0], edges[:, 1]), np.maximum(edges[:, 0], edges[:, 1])
    keep = u != v
    und = np.unique(np.stack([u[keep], v[keep]], axis=1), axis=0)

    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cuda")
    emb = model.encode(docs, batch_size=512, normalize_embeddings=True, show_progress_bar=False, convert_to_numpy=True)

    np.savez(Path("/vol/arxiv_chrono.npz"), num_nodes=n, edges=und, emb=emb.astype(np.float32), year=year)
    volume.commit()
    years, counts = np.unique(year, return_counts=True)
    return {"nodes": n, "directed_edges": int(len(edges)), "undirected_edges": int(len(und)), "missing_text": missing,
            "emb_shape": list(emb.shape), "years": {int(y): int(c) for y, c in zip(years, counts)}, "example": docs[0][:200]}


@app.local_entrypoint()
def main() -> None:
    info = prepare.remote()
    for k, v in info.items():
        print(k, v)
