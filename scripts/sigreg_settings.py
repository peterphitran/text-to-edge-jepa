"""SIGReg-JEPA training settings used for Table 1; the two large graphs train longer (run_pubmed_bookhis_v2.py)."""

_LARGE = {
    "pubmed": {"epochs": 140, "num_slices": 256, "max_steps_per_epoch": 256},
    "bookhis": {"epochs": 100, "num_slices": 256, "max_steps_per_epoch": 256},
    "arxiv": {"epochs": 140, "num_slices": 256, "max_steps_per_epoch": 256},  # chronological split, PubMed's settings
}
_DEFAULT = {"epochs": 120, "num_slices": 128, "max_steps_per_epoch": 16}


def sigreg_args(ds: str) -> dict:
    return dict(_LARGE.get(ds, _DEFAULT))
