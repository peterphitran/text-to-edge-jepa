"""Phase 2 of the ZLab AI Paper Checking prompt: every Writing Guide and Figure Guide rule that a script can check.

Rule IDs follow the current guides (github.com/zlab-princeton-internal/writing-guide and figure-guide).
Each finding is PASS, FAIL, WARN or INFO with a string the author can search for in the source.
Rules that need judgment are listed in PLAN as "LLM" and checked by reviewers in Phase 3.

    uv run python scripts/check_paper_zlab.py      # writes outputs/paper_check/phase2_results.md
"""

from __future__ import annotations

import re
import zlib
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAPER = ROOT / "paper"
OUT = ROOT / "outputs/paper_check"

# Phase 2.2: every rule, and who checks it. "Py" rules are also re-checked by reviewers in Phase 3.
PLAN: list[tuple[str, str, str]] = [
    ("G.1", "LLM", "writing for readers; minimal new terms (Py lists candidate coined terms)"),
    ("G.2", "LLM", "contributions explicit in abstract and intro"),
    ("G.3", "LLM", "story with a conflict"),
    ("G.4", "LLM", "experiments support the core claims"),
    ("G.5", "LLM", "no overclaiming"),
    ("S.1", "LLM", "one point per paragraph"),
    ("S.2", "Py+PDF", "paragraph length (word counts here; line counts in the PDF)"),
    ("S.3", "Py", "abstract length"),
    ("S.4", "LLM", "no method details in the introduction"),
    ("S.5", "LLM", "core-contribution sections long enough"),
    ("S.6", "LLM", "failure cases shown"),
    ("S.7", "Py+LLM", "limitations discussed"),
    ("S.8", "Py", "related work before the conclusion"),
    ("S.9", "Py", "related work short, \\paragraph topics"),
    ("S.10", "Py+LLM", "conclusion goes beyond the abstract (n-gram overlap here)"),
    ("S.11", "LLM", "short, specific section titles (Py lists them)"),
    ("S.12", "Py", "no subsubsections, no lone subsection"),
    ("L.1", "Py+LLM", "cut wordy phrases"),
    ("L.2", "Py+LLM", "no self-praising words"),
    ("L.3", "Py+LLM", "grammar and spelling, captions included (Py: repeated words, dictionary misses)"),
    ("L.4", "Py+LLM", "sentence variety; overuse of which/that/and"),
    ("L.5", "Py", "no uncited 'commonly assumed' claims"),
    ("L.6", "Py", "no AI-sounding words"),
    ("L.7", "Py+LLM", "simple present tense"),
    ("L.8", "Py", "no contractions"),
    ("L.9", "Py+LLM", "abbreviations spelled out at first use"),
    ("L.10", "Py", "e.g. / i.e. punctuation"),
    ("F.1", "Py", "consistent spelling, hyphenation and names"),
    ("F.2", "Py", "few dashes"),
    ("F.3", "Py", "bold only where necessary"),
    ("F.4", "Py+LLM", "capitalize only where needed (after colons, table headers)"),
    ("F.5", "Py", "paragraph-title format and capitalization"),
    ("F.6", "Py", "precision of results"),
    ("F.7", "Py", "numbers in math mode or not, consistently"),
    ("LA.1-LA.4", "PDF", "widows, page-limit squeeze, float placement, spacing"),
    ("C.1", "LLM", "citations precise and most relevant"),
    ("C.2", "Phase 5", "every reference verified online"),
    ("C.3", "Py", "number of references"),
    ("C.4", "Py+LLM", "citation density"),
    ("C.5", "Py+LLM", "\\citet versus \\citep"),
    ("C.6", "Py", "bib entry format"),
    ("C.7", "Py", "no duplicate references"),
    ("C.8", "Py", "space before citations"),
    ("C.9", "Py", "multiple citations in time order"),
    ("C.10", "Py", "soft citation color"),
    ("AP.1", "LLM+PDF", "appendix held to the same standard"),
    ("AP.2", "PDF", "no near-empty float pages"),
    ("AP.3", "PDF", "\\newpage at appendix section boundaries"),
    ("AP.4", "Py", "every appendix reference resolves"),
    ("AP.5", "Py", "every appendix section has text"),
    ("AP.6", "Py", "appendix paragraphs not all 1-3 lines"),
    ("AP.7", "Py", "table of contents if the appendix exceeds 5 pages"),
    ("AP.8", "Py", "appendix starts with \\section*{\\Large Appendix}"),
    ("P.2", "Py", "single main.tex"),
    ("P.3", "Py", "method-name macro used"),
    ("P.4", "Py", "no outdated or unused files"),
    ("SUB.1", "PDF", "main text exactly fills the page limit"),
    ("SUB.3", "Py", "no comments in the source"),
    ("LLM.2", "INFO", "venue LLM policy"),
    ("FG-General", "LLM", "key claims readable from figures and tables alone"),
    ("FG-Font", "Py+LLM", "sans-serif figure fonts (fonts embedded in each figure PDF here)"),
    ("FG-FontSize", "LLM/PDF", "figure text close to caption size"),
    ("FG-Content", "LLM", "concrete examples, pseudocode"),
    ("FG-Diagram", "LLM", "diagram style rules"),
    ("FG-Plot", "LLM", "round ticks, landscape, colors, grids"),
    ("FG-Table-Lines", "Py", "no vertical lines"),
    ("FG-Table-Spacing", "Py+PDF", "row spacing"),
    ("FG-Table-Width", "LLM/PDF", "equal numeric column widths, centered headers"),
    ("FG-Table-Bold", "Py+LLM", "bold only the best per column"),
    ("FG-Caption-Detail", "Py+LLM", "detailed captions for important floats"),
    ("FG-Caption-Size", "Py/PDF", "captions smaller than body text"),
    ("FG-Caption-Position", "Py", "captions below floats (venue may require otherwise)"),
    ("FG-Layout-Ref", "Py", "every float referenced"),
    ("FG-Layout-Distance", "Py+PDF", "float within half a page of first reference"),
    ("FG-Variety", "LLM/PDF", "variety and rhythm of floats"),
    ("FG-Export", "Py", "vector PDF figures"),
    ("FG-Crop", "LLM", "white space cropped"),
]

findings: list[tuple[str, str, str, str]] = []


def add(sev: str, rule: str, cat: str, detail: str) -> None:
    findings.append((sev, rule, cat, detail))


def q(s: str, n: int = 70) -> str:
    """A searchable quote: the first n characters, on one line, trimmed at a word boundary."""
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) <= n:
        return s
    cut = s[:n]
    return cut[: cut.rfind(" ")] if " " in cut else cut


def strip_comments(tex: str) -> str:
    return "\n".join(re.sub(r"(?<!\\)%.*$", "", ln) for ln in tex.splitlines())


def expand_inputs(tex: str) -> str:
    def sub(m: re.Match) -> str:
        p = PAPER / (m.group(1) if m.group(1).endswith(".tex") else m.group(1) + ".tex")
        return p.read_text() if p.exists() else m.group(0)

    return re.sub(r"\\input\{([^}]+)\}", sub, tex)


FLOAT_ENVS = r"(figure\*?|table\*?|algorithm\*?|equation\*?|align\*?|gather\*?|multline\*?|tabular|theorem|lemma|corollary|proposition|definition|assumption|remark|enumerate|itemize)"


def prose(tex: str) -> str:
    """Body text with floats, math and commands removed, for counting words."""
    t = re.sub(r"\\begin\{(figure\*?|table\*?|algorithm\*?)\}.*?\\end\{\1\}", " ", tex, flags=re.S)
    t = re.sub(r"\\begin\{(equation\*?|align\*?|gather\*?|multline\*?)\}.*?\\end\{\1\}", " MATH ", t, flags=re.S)
    t = re.sub(r"\\\[.*?\\\]", " MATH ", t, flags=re.S)
    t = re.sub(r"\$[^$]*\$", " MATH ", t)
    t = re.sub(r"\\(begin|end)\{[^}]*\}(\[[^\]]*\])?", " ", t)
    t = re.sub(r"\\cite[a-z]*\{[^}]*\}", " ", t)
    t = re.sub(r"\\(?:ref|eqref|label|autoref)\{[^}]*\}", " 1 ", t)
    t = re.sub(r"\\(?:textbf|emph|textit|texttt|text|mathrm|paragraph|section|subsection)\*?\{([^}]*)\}", r" \1 ", t)
    t = re.sub(r"\\method\b(\{\})?", " PGJ ", t)
    t = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", " ", t)
    t = re.sub(r"[{}~]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def words(tex: str) -> int:
    return len(prose(tex).split())


def paragraphs(block: str) -> list[str]:
    """Paragraphs of running text in a LaTeX block (floats and display math removed)."""
    t = re.sub(r"\\begin\{(figure\*?|table\*?|algorithm\*?)\}.*?\\end\{\1\}", "\n\n", block, flags=re.S)
    out = []
    for p in re.split(r"\n\s*\n", t):
        p = p.strip()
        if not p or re.match(r"\\(section|subsection|input|FloatBarrier|clearpage|newpage|appendix|label|begin\{(abstract|document)\}|end\{)", p):
            continue
        p = re.sub(r"^\\(sub)?section\*?\{[^\n]*\}\s*(\\label\{[^}]*\}\s*)?", "", p)
        if p.strip():
            out.append(p.strip())
    return out


def sentences(text: str) -> list[str]:
    t = re.sub(r"\b(e\.g|i\.e|et al|vs|Fig|Eq|Sec|Tab|resp|cf)\.", lambda m: m.group(0).replace(".", "<DOT>"), text)
    t = re.sub(r"(\d)\.(\d)", r"\1<DOT>\2", t)
    return [s.replace("<DOT>", ".").strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\\])", t) if s.strip()]


def main() -> None:
    main_raw = (PAPER / "main.tex").read_text()
    bib_raw = (PAPER / "references.bib").read_text()
    table_files = sorted((PAPER / "tables").glob("*.tex"))
    main_tex = strip_comments(main_raw)
    full = strip_comments(expand_inputs(main_raw))
    doc = full[full.index("\\begin{document}"):full.index("\\end{document}")]
    i_app = doc.find("\\appendix")
    body, appendix = (doc[:i_app], doc[i_app:]) if i_app >= 0 else (doc, "")
    m_abs = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", doc, re.S)
    abstract = m_abs.group(1) if m_abs else ""
    body_text = body[body.find("\\section{Introduction}"):] if "\\section{Introduction}" in body else body
    captions = re.findall(r"\\caption\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}", full)

    # sections: (kind, title, start, end) over the whole document
    heads = [(m.group(1), m.group(2), m.start()) for m in re.finditer(r"\\(section|subsection)\*?\{((?:[^{}]|\{[^{}]*\})*)\}", doc)]
    sections = [(k, t, s, heads[i + 1][2] if i + 1 < len(heads) else len(doc)) for i, (k, t, s) in enumerate(heads)]
    top = []
    for i, (k, t, s) in enumerate(heads):
        if k != "section":
            continue
        e = next((h[2] for h in heads[i + 1:] if h[0] == "section"), len(doc))
        top.append((t, s, e))

    def section_text(name: str) -> str:
        for t, s, e in top:
            if t.startswith(name):
                return doc[s:e]
        return ""

    # ------------------------------------------------------------------ Structure
    cat = "Structure"
    n_abs = words(abstract)
    lines_abs = n_abs / 15  # about 15 words per line in a single-column draft
    sev = "PASS" if lines_abs <= 15 else "WARN" if lines_abs <= 18 else "FAIL"
    add(sev, "S.3", cat, f'Search: "\\begin{{abstract}}" — abstract is {n_abs} words, about {lines_abs:.0f} single-column lines (rule: under 18; shorter is better).')

    titles = [t for t, _, _ in top]
    i_rel = next((i for i, t in enumerate(titles) if t.startswith("Related Work")), None)
    i_con = next((i for i, t in enumerate(titles) if t.startswith("Conclusion")), None)
    if i_rel is not None and i_con is not None and i_rel == i_con - 1:
        add("PASS", "S.8", cat, "Related Work comes immediately before the conclusion.")
    else:
        add("WARN", "S.8", cat, f"Section order {titles}: related work is not right before the conclusion.")

    rel = section_text("Related Work")
    rel_pars = re.split(r"\\paragraph\{", rel)[1:]
    if "\\subsection" in rel:
        add("FAIL", "S.9", cat, 'Search: "\\section{Related Work}" — uses \\subsection; start topics with \\paragraph{}.')
    sev = "PASS" if 2 <= len(rel_pars) <= 4 else "WARN"
    add(sev, "S.9", cat, f"Related work has {len(rel_pars)} \\paragraph topics (rule: 2-3, at most 4).")
    for p in rel_pars:
        title = p.split("}", 1)[0]
        n = words(p.split("}", 1)[1])
        if n > 160:  # about 8 two-column... 6-8 single-column lines excluding citations is ~100-130 words
            add("WARN", "S.9", cat, f'Search: "\\paragraph{{{title}}}" — {n} words excluding citations (rule: 6-8 lines, about 100-130 words).')

    concl = section_text("Conclusion")
    if re.search(r"\\paragraph\{Limitations", doc) or "Limitations" in titles:
        add("PASS", "S.7", cat, 'Limitations are discussed (search: "\\paragraph{Limitations.}").')
    else:
        add("FAIL", "S.7", cat, "No limitations section or paragraph.")

    def grams(t: str, n: int = 5) -> set[tuple[str, ...]]:
        w = [x.lower() for x in re.findall(r"[A-Za-z0-9]+", prose(t))]
        return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}

    if concl:
        ga, gc = grams(abstract), grams(concl.split("\\paragraph{Limitations")[0])
        share = len(ga & gc) / max(1, len(gc))
        sev = "PASS" if share < 0.15 else "WARN"
        add(sev, "S.10", cat, f"{100 * share:.0f}% of the conclusion's 5-word phrases (limitations excluded) also appear in the abstract; a high share suggests it restates the abstract. Reviewers judge whether it adds implications.")

    sub_titles = [t for k, t, _, _ in sections if k == "subsection"]
    add("INFO", "S.11", cat, "Section titles for review: " + "; ".join(f'"{t}"' for t in titles) + ". Subsection titles: " + "; ".join(f'"{q(t, 60)}"' for t in sub_titles) + ".")
    for k, t, _, _ in sections:
        if len(prose(t).split()) > 8:
            add("WARN", "S.11", cat, f'Search: "\\{k}{{{q(t, 60)}" — {len(prose(t).split())}-word title; consider a shorter, specific title.')

    if "\\subsubsection" in doc:
        add("FAIL", "S.12", cat, 'Search: "\\subsubsection" — subsubsections are not allowed.')
    else:
        add("PASS", "S.12", cat, "No \\subsubsection.")
    lone = []
    for t, s, e in top:
        subs = re.findall(r"\\subsection\*?\{", doc[s:e])
        if len(subs) == 1:
            lone.append(t)
    for t in lone:
        add("FAIL", "S.12", cat, f'Search: "\\section{{{q(t, 60)}" — contains exactly one subsection.')
    if not lone:
        add("PASS", "S.12", cat, "No section has a lone subsection.")

    # ------------------------------------------------------------------ Paragraph length (S.2, AP.6)
    cat = "Paragraph length"
    # ICML two-column at 10pt holds about 11 words per line: 14 lines ~ 155 words, 3 lines ~ 33 words.
    for label, block, lo in [("main body", body_text, 33), ("appendix", appendix, 25)]:
        pars = paragraphs(re.sub(r"\\begin\{abstract\}.*?\\end\{abstract\}", "", block, flags=re.S))
        long_n = short_n = 0
        for p in pars:
            n = words(p)
            if n == 0 or p.startswith("\\begin{") and n < 40:
                continue
            first = re.sub(r"^\\paragraph\{[^}]*\}\s*", "", p)
            if not first.strip() or re.match(r"\\begin\{(theorem|lemma|corollary|proposition|tabular|algorithmic)", first) or "&" in first:
                continue
            if n > 155:
                long_n += 1
                add("WARN", "S.2" if label == "main body" else "AP.6", cat,
                    f'[{label}] Search: "{q(first, 60)}" — {n} words, about {n / 11:.0f} two-column lines (rule: at most about 14).')
            elif n < lo:
                short_n += 1
                add("WARN", "S.2" if label == "main body" else "AP.6", cat,
                    f'[{label}] Search: "{q(first, 60)}" — {n} words, under 3 lines; merge with a neighbor.')
        add("INFO", "S.2", cat, f"[{label}] {len(pars)} paragraphs: {long_n} over ~14 lines, {short_n} under ~3 lines (word-count estimate; confirm in the PDF).")

    # ------------------------------------------------------------------ Language
    cat = "Language"
    text_all = prose(doc)
    cap_text = " ".join(prose(c) for c in captions)
    scan = text_all + " " + cap_text

    wordy = ["in order to", "is a method that", "a number of", "the fact that", "it is worth noting", "it should be noted",
             "due to the fact", "make use of", "makes use of", "in terms of", "a variety of", "is able to", "are able to",
             "at this point in time", "in the case of", "for the purpose of", "has the ability to", "it is important to note",
             "in spite of the fact", "with the exception of", "as a matter of fact", "first and foremost", "on a regular basis"]
    hits = 0
    for w in wordy:
        for m in re.finditer(r"\b" + re.escape(w) + r"\b", scan, re.I):
            hits += 1
            add("WARN", "L.1", cat, f'Search: "{q(scan[max(0, m.start() - 30):m.end() + 30])}" — "{w}" can be shortened.')
    if not hits:
        add("PASS", "L.1", cat, "None of the common wordy phrases found.")

    praise = ["novel", "critical", "critically", "crucial", "crucially", "great", "greatly", "remarkable", "remarkably", "dramatic",
              "dramatically", "striking", "strikingly", "superior", "outstanding", "excellent", "powerful", "impressive", "unprecedented",
              "breakthrough", "state-of-the-art", "groundbreaking", "elegant", "substantial", "substantially", "significant", "significantly",
              "vastly", "massive", "huge", "key", "principled", "first-ever"]
    hits = 0
    for w in praise:
        for m in re.finditer(r"\b" + re.escape(w) + r"\b", scan, re.I):
            hits += 1
            add("WARN", "L.2", cat, f'Search: "{q(scan[max(0, m.start() - 35):m.end() + 25])}" — evaluative word "{m.group(0)}".')
    if not hits:
        add("PASS", "L.2", cat, "No self-praising words from the list.")

    ai_words = ["delve", "delves", "underscore", "underscores", "leverage", "leverages", "leveraging", "seamless", "seamlessly", "pivotal",
                "intricate", "realm", "tapestry", "showcase", "showcases", "harness", "harnesses", "unlock", "unlocks", "foster", "fosters",
                "bolster", "elevate", "landscape", "paramount", "multifaceted", "holistic", "synergy", "notably", "furthermore", "moreover",
                "additionally", "embark", "navigate", "navigating", "testament", "nuanced", "meticulous", "meticulously", "commendable",
                "endeavor", "ever-evolving", "plethora", "myriad", "boasts", "robust", "robustly", "comprehensive", "streamline"]
    hits = 0
    for w in ai_words:
        for m in re.finditer(r"\b" + re.escape(w) + r"\b", scan, re.I):
            hits += 1
            add("WARN", "L.6", cat, f'Search: "{q(scan[max(0, m.start() - 35):m.end() + 25])}" — "{m.group(0)}" reads as AI-style; use a plain word.')
    if not hits:
        add("PASS", "L.6", cat, "No AI-style words from the list.")

    hits = 0
    for m in re.finditer(r"\b(\w+)\s+\1\b", scan, re.I):
        if m.group(1).lower() not in {"that", "had", "is", "math"} and not m.group(1).isdigit():
            hits += 1
            add("FAIL", "L.3", cat, f'Search: "{q(scan[max(0, m.start() - 25):m.end() + 25])}" — repeated word "{m.group(1)}".')
    for c in captions:
        for m in re.finditer(r"\b(\w+)\s+\1\b", prose(c), re.I):
            if not m.group(1).isdigit():
                hits += 1
    dict_path = Path("/usr/share/dict/words")
    if dict_path.exists():
        vocab = {w.strip().lower() for w in dict_path.read_text().splitlines()}
        glossary = {"pgj", "jepa", "jepas", "sigreg", "ppr", "sbert", "wikics", "bookhis", "citeseer", "pubmed", "cora", "webkb", "mrr",
                    "graphon", "graphons", "embeddings", "embedding", "heterophilic", "heterophily", "homophily", "homophilic", "arxiv",
                    "ogbn", "dataset", "datasets", "hyperparameter", "hyperparameters", "eigendecomposition", "eigenvalues", "eigenvalue",
                    "eigenvectors", "eigenvector", "orthogonal", "polar", "ridge", "gcv", "tau", "softmax", "logit", "logits", "encoder",
                    "encoders", "pretrained", "minibatch", "subspace", "subspaces", "bootstrap", "reparameterization", "unregularized",
                    "regularizer", "regularizers", "nonzero", "whitened", "whitening", "supervised", "unsupervised", "zeroth", "barycentric",
                    "stiefel", "procrustes", "leq", "geq", "spectrally", "minimizer", "minimizers", "affine", "lipschitz", "isotropic",
                    "anisotropic", "readout", "renormalized", "monotone", "vec", "iid", "roberta", "llm2vec", "openai", "bert", "gnn",
                    "gnns", "mlp", "ssl", "dgi", "bgrl", "graphmae", "maskgae", "seal", "buddy", "coldbrew", "dropoutnet", "pinsage",
                    "dssm", "deal", "leap", "pagerank", "connector", "anchors", "rrelu", "graphconv", "vgae", "kl", "logistic", "z-scored",
                    "rerank", "reranking", "idealized", "parameterized", "outperforms", "underperforms", "interpretable", "lda",
                    "mutual-10nn", "tags", "tag", "hub", "hubs", "timing", "hits", "cosine", "cosines", "rescaled", "unnormalized",
                    "optimizer", "optimizers", "dimensionality", "precomputed", "recomputed", "submatrix", "neighbor", "neighbors",
                    "neighborhood", "neighborhoods", "gpu", "gpus", "parameterization", "tokenizer", "tokens", "token"}
        misses = Counter()
        for w in re.findall(r"\b[a-z][a-z'-]{3,}\b", scan):
            base = w.strip("'-")
            parts = base.split("-")
            ok = True
            for part in parts:
                if not part or part in vocab or part in glossary:
                    continue
                stems = [part[:-1], part[:-2], part[:-3], part[:-2] + "e", part[:-3] + "e", part[:-3] + "y", part[:-2].rstrip("i") + "y", part[:-4], part[:-4] + "e"]
                if part.endswith(("s", "es", "ed", "ing", "ly", "er", "ers", "ally", "ies", "ied", "ity", "ness", "ment", "ally", "ize", "ized", "izes", "ization")) and any(s in vocab for s in stems if len(s) > 2):
                    continue
                ok = False
            if not ok:
                misses[base] += 1
        if misses:
            add("INFO", "L.3", cat, "Words not in the system dictionary (most are technical; check for typos): "
                + ", ".join(f"{w} ({n})" for w, n in sorted(misses.items())) + ".")
    if not hits:
        add("PASS", "L.3", cat, "No repeated words (text and captions).")

    long_s = 0
    no_titles = prose(re.sub(r"\\(sub)?section\*?\{(?:[^{}]|\{[^{}]*\})*\}", " ", re.sub(r"\\begin\{(figure\*?|table\*?|algorithm\*?)\}.*?\\end\{\1\}", " ", doc, flags=re.S)))
    for s in sentences(no_titles):
        n = len(s.split())
        if n > 45:
            long_s += 1
            add("WARN", "L.4", cat, f'Search: "{q(s, 60)}" — {n}-word sentence; consider splitting.')
        if len(re.findall(r"\bwhich\b", s)) >= 2 or len(re.findall(r"\band\b", s)) >= 4:
            add("WARN", "L.4", cat, f'Search: "{q(s, 60)}" — {len(re.findall(r"\bwhich\b", s))} "which", {len(re.findall(r"\band\b", s))} "and" in one sentence.')
    add("INFO", "L.4", cat, f'{len(re.findall(r"\bwhich\b", text_all))} "which", {len(re.findall(r"\bthat\b", text_all))} "that" in the text; {long_s} sentences over 45 words.')

    phrases = ["commonly assumed", "widely believed", "well known", "well-known", "it is known", "widely accepted", "generally agreed",
               "conventional wisdom", "it is often assumed", "is commonly", "are commonly", "commonly believed", "widely thought", "standard practice"]
    hits = 0
    for sent in sentences(re.sub(r"\\begin\{(figure\*?|table\*?)\}.*?\\end\{\1\}", " ", doc, flags=re.S)):
        for w in phrases:
            if w in sent.lower() and "\\cite" not in sent:
                hits += 1
                add("FAIL", "L.5", cat, f'Search: "{q(prose(sent), 70)}" — "{w}" without a citation.')
    if not hits:
        add("PASS", "L.5", cat, "No uncited 'commonly assumed'-type claims.")

    past = r"\b[Ww]e (found|showed|observed|used|trained|achieved|chose|ran|tested|measured|evaluated|compared|saw|noticed|obtained|computed|selected|tuned|applied|studied|proposed|introduced)\b"
    hits = 0
    for t, s, e in top:
        if t.startswith("Related Work"):
            continue
        for m in re.finditer(past, prose(doc[s:e])):
            hits += 1
            ctx = prose(doc[s:e])
            add("WARN", "L.7", cat, f'[{q(t, 30)}] Search: "{q(ctx[max(0, m.start() - 20):m.end() + 40])}" — past tense; the guide asks for simple present.')
    add("INFO", "L.7", cat, f'{len(re.findall(r"\b(was|were)\b", text_all))} uses of "was"/"were" in the text (some are fine, e.g., describing a past selection); reviewers check tense.')
    if not hits:
        add("PASS", "L.7", cat, '"We + past-tense verb" not found outside related work.')

    contr = list(re.finditer(r"\b\w+n't\b|\b(it's|we're|they're|that's|there's|let's|we've|i'm|you're|we'll|it'll)\b", scan, re.I))
    for m in contr:
        add("FAIL", "L.8", cat, f'Search: "{q(scan[max(0, m.start() - 25):m.end() + 20])}" — contraction "{m.group(0)}".')
    if not contr:
        add("PASS", "L.8", cat, "No contractions (text and captions).")

    # L.9: abbreviations at first use
    body_prose = prose(body)
    abbrs = []
    for m in re.finditer(r"\b([A-Z][A-Za-z0-9]*[A-Z][A-Za-z0-9-]*)\b", body_prose):
        a = m.group(1)
        if a not in abbrs and len(a) >= 2 and not a.endswith("-"):
            abbrs.append(a)
    raw_body = body
    undefined = []
    for a in abbrs:
        i = raw_body.find(a)
        if i < 0:
            continue
        window = raw_body[max(0, i - 120): i + len(a) + 160]
        defined = re.search(r"\(" + re.escape(a) + r"s?[,)]", raw_body[: i + len(a) + 400]) is not None
        cited = "\\cite" in raw_body[i: i + len(a) + 160]
        if not (defined or cited):
            undefined.append(f'"{a}" (first: "{q(prose(window), 60)}")')
    if undefined:
        add("WARN", "L.9", cat, f"{len(undefined)} capitalized terms have no '(ABBR)' definition or citation near first use (many are names, not abbreviations; reviewers confirm): " + "; ".join(undefined) + ".")
    else:
        add("PASS", "L.9", cat, "Every abbreviation is defined or cited at first use.")

    bad_eg = [m for m in re.finditer(r"\b(e\.g\.|i\.e\.)(?!,)", full)]
    for m in bad_eg:
        add("FAIL", "L.10", cat, f'Search: "{q(full[max(0, m.start() - 25):m.end() + 20])}" — "{m.group(1)}" must be followed by a comma.')
    nodot = list(re.finditer(r"\b(eg|ie)\b,", full))
    for m in nodot:
        add("FAIL", "L.10", cat, f'Search: "{q(full[max(0, m.start() - 25):m.end() + 20])}" — write "e.g." / "i.e." with periods.')
    n_eg = len(re.findall(r"e\.g\.", full))
    n_ie = len(re.findall(r"i\.e\.", full))
    it_eg = len(re.findall(r"\\(emph|textit)\{(e\.g\.|i\.e\.)\}", full))
    add("PASS" if not bad_eg and not nodot else "INFO", "L.10", cat, f'{n_eg} "e.g." and {n_ie} "i.e."; {it_eg} italicized (F.1 consistency: all or none).')

    # ------------------------------------------------------------------ Formatting
    cat = "Formatting"
    variants = [("pre-training", "pretraining"), ("self-supervised", "self supervised"), ("two-tower", "two tower"),
                ("degree-matched", "degree matched"), ("text-attributed", "text attributed"), ("label-free", "label free"),
                ("zero-shot", "zero shot"), ("fine-tune", "finetune"), ("cold-start", "cold start"), ("SIGReg-JEPA", "SIGReg JEPA"),
                ("Spectral-PPR", "Spectral PPR"), ("WikiCS", "Wiki-CS"), ("BookHis", "Book-His"), ("CiteSeer", "Citeseer"),
                ("PubMed", "Pubmed"), ("ogbn-arxiv", "ogbn-arXiv"), ("full ranking", "full-ranking"), ("data set", "dataset"),
                ("non-isolated", "nonisolated"), ("message-passing", "message passing"), ("link-supervised", "link supervised"),
                ("training-free", "training free"), ("exact-degree", "exact degree"), ("high-degree", "high degree"),
                ("low-degree", "low degree"), ("closed-form", "closed form"), ("bad-view", "bad view"), ("good-view", "good view")]
    raw_scan = prose(full)
    for a, b in variants:
        na = len(re.findall(re.escape(a), raw_scan))
        nb = len(re.findall(r"\b" + re.escape(b) + r"\b", raw_scan))
        if na and nb:
            m = re.search(r"\b" + re.escape(b) + r"\b", raw_scan)
            add("WARN", "F.1", cat, f'"{a}" ({na}x) and "{b}" ({nb}x) both appear; e.g., search: "{q(raw_scan[max(0, m.start() - 25):m.end() + 25])}". (Hyphenated compound adjectives before a noun and open noun forms can both be correct.)')
    uni = re.findall(r"[–—]", full)
    if uni:
        add("WARN", "F.1", cat, f"{len(uni)} Unicode dashes (– or —) mixed with LaTeX dashes.")

    dash_hits = []
    for m in re.finditer(r"(?<![-])(---|--)(?![-])", doc):
        line_start = doc.rfind("\n", 0, m.start()) + 1
        line = doc[line_start: doc.find("\n", m.end())]
        if line.lstrip().startswith(("%", "\\cmidrule")) or "cmidrule" in doc[max(0, m.start() - 15):m.start()]:
            continue
        in_table = re.search(r"\\begin\{tabular\}", doc[:m.start()][::-1][:0] or "") is not None
        ctx = doc[max(0, m.start() - 25):m.end() + 25].replace("\n", " ")
        dash_hits.append((m.group(1), ctx, line))
    prose_dashes = [d for d in dash_hits if "&" not in d[2]]
    table_dashes = [d for d in dash_hits if "&" in d[2]]
    for kind, ctx, _ in prose_dashes:
        add("WARN" if len(prose_dashes) > 2 else "INFO", "F.2", cat, f'Search: "{q(ctx)}" — dash "{kind}" in running text.')
    add("PASS" if len(prose_dashes) <= 2 else "WARN", "F.2", cat,
        f"{len(prose_dashes)} dashes in running text and captions (rule: no more than a couple); {len(table_dashes)} more inside table cells (empty-cell marks and ranges).")

    body_nofloat = re.sub(r"\\begin\{(figure\*?|table\*?)\}.*?\\end\{\1\}", " ", doc, flags=re.S)
    bolds = re.findall(r"\\textbf\{([^}]*)\}", body_nofloat)
    bolds = [b for b in bolds if b.strip()]
    if bolds:
        add("WARN" if len(bolds) > 3 else "INFO", "F.3", cat, f"{len(bolds)} \\textbf in running text: " + "; ".join(f'"{q(b, 40)}"' for b in bolds) + ".")
    else:
        add("PASS", "F.3", cat, "No \\textbf in running text (tables checked separately).")

    hits = 0
    colon_src = re.sub(r"\\(sub)?section\*?\{(?:[^{}]|\{[^{}]*\})*\}|\\textbf\{[^}]*\}|\\paragraph\{[^}]*\}", " ", body_nofloat)
    for m in re.finditer(r":\s+([A-Z][a-z]+)\b", prose(colon_src)):
        w = m.group(1)
        if w in {"First", "Second", "Third", "Fourth", "Fifth", "Finally"}:
            continue
        if w.lower() in vocab_lower_common():
            hits += 1
            ctx = prose(colon_src)
            add("WARN", "F.4", cat, f'Search: "{q(ctx[max(0, m.start() - 30):m.end() + 20])}" — capital after a colon.')
    header_caps = Counter()
    for tf in table_files:
        t = tf.read_text()
        for hdr in re.findall(r"\\toprule\s*(.*?)\\midrule", t, re.S):
            for cell in re.split(r"&|\\\\", re.sub(r"\\(multicolumn\{\d+\}\{\w+\}|cmidrule\([^)]*\)\{[^}]*\}|cmidrule\{[^}]*\})", " ", hdr)):
                c = prose(cell).strip()
                if c and c[0].isupper() and c.split()[0].lower() in vocab_lower_common():
                    header_caps[tf.name] += 1
    if header_caps:
        add("WARN", "F.4", cat, "Table headers start with a capital on common words (rule: lowercase except proper nouns): "
            + ", ".join(f"{k} ({v} cells)" for k, v in sorted(header_caps.items())) + ".")

    ptitles = re.findall(r"\\paragraph\{([^}]*)\}", doc)
    if "\\renewcommand{\\paragraph}" in main_tex:
        add("PASS", "F.5", cat, "\\paragraph is redefined (MAE style).")
    else:
        add("INFO", "F.5", cat, "\\paragraph uses the ICML style default; the guide suggests \\renewcommand{\\paragraph}[1]{\\vspace{1.25mm}\\noindent\\textbf{#1}} if the venue allows.")
    for pt in ptitles:
        ws = prose(pt).split()
        caps = [w for w in ws[1:] if w[:1].isupper() and w.lower() in vocab_lower_common()]
        if caps:
            add("WARN", "F.5", cat, f'Search: "\\paragraph{{{pt}}}" — capitalize only the first word ({caps}).')
        if not pt.rstrip().endswith((".", "?")):
            add("WARN", "F.5", cat, f'Search: "\\paragraph{{{pt}}}" — ends without a period, unlike the others.')

    over = re.findall(r"\b\d+\.\d{2,}\s*\\?%", full)
    for o in sorted(set(over)):
        add("WARN", "F.6", cat, f'Search: "{o}" — percentage with 2+ decimals; one is usually enough.')
    if not over:
        add("PASS", "F.6", cat, "No percentages with more than one decimal.")
    four = sorted(set(re.findall(r"(?<![\d.])0\.\d{4,}(?!\d)", prose(body_nofloat))))
    if four:
        add("WARN", "F.6", cat, f"Numbers with 4+ decimals in running text: {four}.")

    math_nums = re.findall(r"\$\s*\d+(?:\.\d+)?\s*\$", body_nofloat)
    signed = re.findall(r"\$\s*[+-]\s*\d", body_nofloat)
    plain = re.findall(r"(?<![\w$.{\\])\d+\.\d+(?![\w$])", prose(re.sub(r"\$[^$]*\$", " ", body_nofloat)))
    add("INFO" if not math_nums else "WARN", "F.7", cat, f"Running text: {len(plain)} plain decimals, {len(math_nums)} unsigned numbers in math mode"
        + (" (" + ", ".join(sorted(set(math_nums))[:12]) + ")" if math_nums else "") + f", {len(signed)} signed numbers in math mode (needed for the minus sign).")

    # ------------------------------------------------------------------ Citations and bibliography
    cat = "Citations"
    entries = re.findall(r"@(\w+)\s*\{\s*([^,\s]+)\s*,(.*?)\n\}", bib_raw, re.S)
    keys = [k for _, k, _ in entries]
    cited = []
    for m in re.finditer(r"\\cite[a-z]*\*?(?:\[[^\]]*\])*\{([^}]+)\}", full):
        cited += [k.strip() for k in m.group(1).split(",")]
    cited_set = set(cited)
    add("PASS" if len(keys) >= 60 else "WARN", "C.3", cat, f"{len(keys)} bib entries, {len(cited_set)} distinct keys cited (rule of thumb: 60+).")
    missing = sorted(cited_set - set(keys))
    for k in missing:
        add("FAIL", "C.7", cat, f'Search: "{k}" — cited but not in references.bib.')
    unused = sorted(set(keys) - cited_set)
    if unused:
        add("WARN", "P.4", cat, f"Bib entries never cited (they will not print, but clutter the source): {unused}.")
    dup_keys = [k for k, n in Counter(keys).items() if n > 1]
    for k in dup_keys:
        add("FAIL", "C.7", cat, f'Search: "{k}" — duplicate bib key.')
    titles_norm = defaultdict(list)
    for _, k, b in entries:
        m = re.search(r"title\s*=\s*[{\"](.+?)[}\"]\s*,?\s*\n", b, re.S)
        if m:
            titles_norm[re.sub(r"[^a-z0-9]", "", m.group(1).lower())].append(k)
    for t, ks in titles_norm.items():
        if len(ks) > 1:
            add("FAIL", "C.7", cat, f"Same title under keys {ks}.")
    if not dup_keys and all(len(v) == 1 for v in titles_norm.values()):
        add("PASS", "C.7", cat, "No duplicate keys or titles.")

    years = {}
    for _, k, b in entries:
        m = re.search(r"year\s*=\s*\{?(\d{4})", b)
        years[k] = int(m.group(1)) if m else 0
    hits = 0
    for m in re.finditer(r"\\cite[a-z]*\{([^}]+)\}", full):
        ks = [k.strip() for k in m.group(1).split(",")]
        ys = [years.get(k, 0) for k in ks]
        if len(ks) > 1 and ys != sorted(ys):
            hits += 1
            add("WARN", "C.9", cat, f'Search: "{m.group(0)}" — not in time order ({list(zip(ks, ys))}).')
    if not hits:
        add("PASS", "C.9", cat, "Multi-key citations are in time order.")

    hits = 0
    for m in re.finditer(r"(\S)\\cite[pt]?\{", full):
        if m.group(1) not in "(~[{":
            hits += 1
            add("FAIL", "C.8", cat, f'Search: "{q(full[max(0, m.start() - 20):m.end() + 20])}" — no space before the citation.')
    if not hits:
        add("PASS", "C.8", cat, "Every citation is preceded by a space.")

    hits = 0
    verbs = r"(show|shows|showed|prove|proves|proved|propose|proposes|proposed|introduce|introduces|introduced|find|finds|found|argue|argues|demonstrate|demonstrates|observe|observes|use|uses|report|reports|study|studies|derive|derives|establish|establishes)"
    for m in re.finditer(r"\\citep\{[^}]+\}\s+" + verbs + r"\b", full):
        hits += 1
        add("WARN", "C.5", cat, f'Search: "{q(full[max(0, m.start() - 45):m.end()])}" — verb right after \\citep; if the citation is the subject, use \\citet (fine when the subject is an earlier noun).')
    for m in re.finditer(r"\b(by|in|of|see|from|following|and|with)\s+\\citep\{", full):
        hits += 1
        add("WARN", "C.5", cat, f'Search: "{q(full[max(0, m.start() - 30):m.end() + 25])}" — "{m.group(1)} \\citep" reads as part of the sentence; consider \\citet.')
    for m in re.finditer(r"\(\s*\\citet\{|\\citet\{[^}]+\}\s*\)", full):
        hits += 1
        add("WARN", "C.5", cat, f'Search: "{q(full[max(0, m.start() - 20):m.end() + 10])}" — \\citet inside parentheses; use \\citep.')
    if not hits:
        add("PASS", "C.5", cat, "No \\citet/\\citep pattern errors found by script.")

    for t, s, e in top:
        n_c = len(re.findall(r"\\cite", doc[s:e]))
        n_w = words(doc[s:e])
        add("INFO", "C.4", cat, f'"{q(t, 40)}": {n_c} citation commands over ~{n_w} words ({1000 * n_c / max(1, n_w):.1f} per 1,000).')

    cat = "Bibliography"
    for etype, k, b in entries:
        fields = dict((f.lower(), v) for f, v in re.findall(r"(\w+)\s*=\s*[{\"](.*?)[}\"]\s*,?\s*$", b, re.M))
        for f in ("pages", "volume", "number", "publisher", "editor", "address", "month", "doi", "url", "issn", "isbn", "organization", "series", "note"):
            if re.search(r"^\s*" + f + r"\s*=", b, re.M | re.I):
                add("WARN", "C.6", cat, f'Search: "{k}" — remove the "{f}" field.')
        if etype.lower() == "inproceedings":
            bt = re.search(r"booktitle\s*=\s*\{([^}]*)\}", b)
            if bt and (len(bt.group(1).split()) > 1 or len(bt.group(1)) > 8):
                add("WARN", "C.6", cat, f'Search: "{k}" — booktitle "{bt.group(1)}"; use the short venue name (e.g., ICML).')
        if etype.lower() == "misc":
            add("WARN", "C.6", cat, f'Search: "{k}" — @misc; use @article for arXiv papers or @inproceedings for conferences.')
        if re.search(r"arxiv", b, re.I) and etype.lower() not in {"article"}:
            add("WARN", "C.6", cat, f'Search: "{k}" — arXiv paper stored as @{etype}; use @article.')
        if re.search(r"^\s*(eprint|archivePrefix)\s*=", b, re.M | re.I):
            add("WARN", "C.6", cat, f'Search: "{k}" — eprint/archivePrefix fields; use journal = {{arXiv preprint arXiv:XXXX}}.')
        if etype.lower() == "article" and "journal" not in fields:
            add("WARN", "C.6", cat, f'Search: "{k}" — @article without a journal field.')
    bib_comments = [ln for ln in bib_raw.splitlines() if ln.strip().startswith("%")]
    if bib_comments:
        add("WARN", "SUB.3", cat, f"{len(bib_comments)} comment lines in references.bib (e.g., search: \"{q(bib_comments[0], 50)}\"); remove before arXiv.")
    arxiv_entries = [k for e, k, b in entries if re.search(r"arxiv", b, re.I)]
    add("INFO", "C.6", cat, f"{len(arxiv_entries)} arXiv entries; Phase 5 checks each for a published version: {arxiv_entries}.")

    m_col = re.search(r"\\definecolor\{citecolor\}\{HTML\}\{([0-9A-Fa-f]{6})\}", main_tex)
    if m_col:
        r, g, b_ = (int(m_col.group(1)[i:i + 2], 16) for i in (0, 2, 4))
        soft = not (r > 180 and g < 120) and not (g > 180 and r < 120 and b_ < 120)
        add("PASS" if soft else "WARN", "C.10", cat, f"Citation color #{m_col.group(1)} ({'soft' if soft else 'red/pink/green'}).")
    else:
        add("WARN", "C.10", cat, "No citation color defined.")

    # ------------------------------------------------------------------ Appendix
    cat = "Appendix"
    labels = set(re.findall(r"\\label\{([^}]+)\}", full))
    refs = re.findall(r"\\(?:ref|eqref|autoref|cref|Cref)\{([^}]+)\}", full)
    bad = sorted({r for r in refs if r not in labels})
    for r in bad:
        add("FAIL", "AP.4", cat, f'Search: "\\ref{{{r}}}" — no matching \\label.')
    if not bad:
        app_refs = sorted({r for r in refs if r.startswith("app:")})
        add("PASS", "AP.4", cat, f"All {len(set(refs))} reference targets exist, including appendix targets {app_refs}.")
    app_heads = [(m.group(1), m.group(2), m.end()) for m in re.finditer(r"\\(section|subsection)\*?\{((?:[^{}]|\{[^{}]*\})*)\}", appendix)]
    for i, (k, t, end) in enumerate(app_heads):
        nxt = app_heads[i + 1][2] if i + 1 < len(app_heads) else len(appendix)
        chunk = appendix[end:nxt]
        chunk_text = re.sub(r"\\begin\{(figure\*?|table\*?)\}.*?\\end\{\1\}", " ", chunk, flags=re.S)
        chunk_text = re.sub(r"\\input\{[^}]*\}", " ", chunk_text)
        if words(chunk_text) < 20 and not (k == "section" and i + 1 < len(app_heads) and app_heads[i + 1][0] == "subsection"):
            add("FAIL", "AP.5", cat, f'Search: "\\{k}{{{q(t, 50)}" — almost no text ({words(chunk_text)} words) besides floats.')
    app_words = words(appendix)
    pages = app_words / 1000 + len(re.findall(r"\\begin\{(table|figure)", appendix)) * 0.25
    if pages > 5 and "tableofcontents" not in appendix and "minitoc" not in full:
        add("WARN", "AP.7", cat, f"Appendix is about {pages:.1f} pages (~{app_words} words); add a table of contents.")
    else:
        add("PASS", "AP.7", cat, f"Appendix is about {pages:.1f} pages (~{app_words} words); no table of contents needed under 5 pages.")
    if re.search(r"\\section\*\{\s*\\Large\s+Appendix\s*\}", appendix):
        add("PASS", "AP.8", cat, "Appendix starts with \\section*{\\Large Appendix}.")
    else:
        add("WARN", "AP.8", cat, 'Search: "\\appendix" — the guide recommends starting with \\section*{\\Large Appendix}.')

    # ------------------------------------------------------------------ Project setup and submission
    cat = "Project"
    root_tex = sorted(p.name for p in PAPER.glob("*.tex"))
    add("PASS" if root_tex == ["main.tex"] else "WARN", "P.2", cat, f"Root .tex files: {root_tex}.")
    add("WARN", "P.2", cat, f"{len(table_files)} tables live in tables/*.tex and are pulled in with \\input; the guide prefers keeping even long tables in main.tex (they are generated by scripts, which is a reason to keep them separate).")
    raw_pgj = [m for m in re.finditer(r"\bPGJ\b", main_tex[main_tex.index("\\begin{document}"):])]
    if "\\newcommand{\\method}" in main_tex:
        add("PASS" if len(raw_pgj) <= 2 else "WARN", "P.3", cat, f"\\method macro defined; the literal \"PGJ\" still appears {len(raw_pgj)} times after \\begin{{document}}"
            + (f' (e.g., search: "{q(main_tex[main_tex.index(chr(92) + "begin{document}"):][max(0, raw_pgj[0].start() - 30):raw_pgj[0].end() + 20])}").' if raw_pgj else "."))
    figs_used = set(re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", full))
    for f in sorted((PAPER / "figs").iterdir()):
        rel_p = f"figs/{f.name}"
        if rel_p not in figs_used and f.suffix != ".png":
            add("WARN", "P.4", cat, f"{rel_p} is never included.")
    pngs = sorted(f.name for f in (PAPER / "figs").glob("*.png"))
    if pngs:
        add("INFO", "P.4", cat, f"{len(pngs)} PNG previews sit next to the PDFs in figs/ and are not included: {pngs}; leave them out of the Overleaf upload.")
    inputs = set(re.findall(r"\\input\{tables/([^}]+?)(?:\.tex)?\}", main_tex))
    for tf in table_files:
        if tf.stem not in inputs:
            add("WARN", "P.4", cat, f"tables/{tf.name} is never \\input.")
    comments = [ln for ln in main_raw.splitlines() if re.match(r"\s*%", ln) or re.search(r"(?<!\\)%\s*\S", ln.split("%", 1)[-1] if "%" in ln and not ln.strip().startswith("%") else "")]
    comment_lines = [ln.strip() for ln in main_raw.splitlines() if ln.strip().startswith("%")]
    inline = [ln.strip() for ln in main_raw.splitlines() if re.search(r"[^\\%\s].*(?<!\\)%\s*\w", ln) and not ln.strip().startswith("%")]
    for ln in comment_lines + inline:
        add("WARN", "SUB.3", cat, f'Search: "{q(ln, 70)}" — comment in main.tex; remove before arXiv.')
    for tf in table_files:
        for ln in tf.read_text().splitlines():
            if re.search(r"(?<!\\)%\s*\w", ln):
                add("WARN", "SUB.3", cat, f'{tf.name}: search "{q(ln, 50)}" — comment in a table file.')
    if not comment_lines and not inline:
        add("PASS", "SUB.3", cat, "No comments in main.tex (a trailing % after \\resizebox{...}{% is a line continuation, not a comment).")
    add("INFO", "LLM.2", cat, "Check the ICML 2026 policy on LLM use in writing and whether it requires disclosure.")

    # ------------------------------------------------------------------ Figures and tables
    cat = "Figures and tables"
    for f in sorted(figs_used):
        p = PAPER / f
        if p.suffix.lower() != ".pdf":
            add("FAIL", "FG-Export", cat, f'Search: "{f}" — not a vector PDF.')
            continue
        fonts = pdf_fonts(p)
        serif = [x for x in fonts if re.search(r"Times|Serif(?!.*Sans)|CMR|CMBX|CMTI|NimbusRom|Georgia|Garamond|STIX(?!.*Sans)|LMRoman|Palatino|Cambria", x, re.I) and not re.search(r"Sans", x, re.I)]
        mathish = [x for x in serif if re.search(r"CMMI|CMSY|CMEX|Math|Italic|Oblique|STIX", x, re.I)]
        text_serif = [x for x in serif if x not in mathish]
        if text_serif:
            add("FAIL", "FG-Font", cat, f'Search: "{f}" — serif text fonts embedded: {sorted(set(text_serif))} (all fonts: {sorted(set(fonts))}).')
        elif mathish:
            add("INFO", "FG-Font", cat, f"{f}: text in {sorted(set(fonts) - set(mathish))}; math symbols in {sorted(set(mathish))} (serif math glyphs are normal; check they match the text visually).")
        else:
            add("PASS", "FG-Font", cat, f"{f}: fonts {sorted(set(fonts)) or ['(none found; text may be outlined)']}.")
        add("PASS", "FG-Export", cat, f"{f} is a PDF.")

    for tf in table_files:
        t = tf.read_text()
        for spec in re.findall(r"\\begin\{tabular\*?\}(?:\{[^}]*\})?\{([^}]*)\}", t):
            if "|" in spec:
                add("FAIL", "FG-Table-Lines", cat, f"{tf.name}: column spec {{{spec}}} has vertical lines.")
        if "\\hline" in t and "\\toprule" not in t:
            add("WARN", "FG-Table-Spacing", cat, f"{tf.name}: \\hline without booktabs rules.")
        if not re.search(r"arraystretch|\\tablestyle", t):
            add("INFO", "FG-Table-Spacing", cat, f"{tf.name}: default row spacing (\\arraystretch not set); check in the PDF that rows are not squeezed.")
        rows = [r for r in re.split(r"\\\\", re.sub(r"\\(toprule|midrule|bottomrule|cmidrule[^\n]*)", "", t.split("\\midrule", 1)[-1])) if "&" in r]
        col_bold = Counter()
        for r in rows:
            for j, c in enumerate(r.split("&")):
                if "\\textbf" in c:
                    col_bold[j] += 1
        nb = sum(col_bold.values())
        row_bold = sum(1 for r in rows if r.count("\\textbf") > 1)
        if nb == 0:
            add("INFO", "FG-Table-Bold", cat, f"{tf.name}: no bold cells.")
        else:
            add("INFO", "FG-Table-Bold", cat, f"{tf.name}: {nb} bold cells; columns with more than one bold: {[j for j, n in col_bold.items() if n > 1] or 'none'}; rows with several: {row_bold}. Reviewers check that bold marks the best per column or per comparison.")
        for hdr_bold in re.findall(r"\\toprule(.*?)\\midrule", t, re.S):
            if "\\textbf" in hdr_bold:
                add("WARN", "FG-Table-Bold", cat, f"{tf.name}: bold in the header row.")

    floats = list(re.finditer(r"\\begin\{(figure\*?|table\*?)\}(.*?)\\end\{\1\}", full, re.S))
    for m in floats:
        env, inner = m.group(1), m.group(2)
        lab = re.search(r"\\label\{([^}]+)\}", inner)
        cap = re.search(r"\\caption\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}", inner)
        name = lab.group(1) if lab else "(no label)"
        if not lab:
            add("FAIL", "FG-Layout-Ref", cat, f"A {env} has no \\label.")
        if cap:
            n = words(cap.group(1))
            sev = "PASS" if n >= 25 else "WARN"
            add(sev, "FG-Caption-Detail", cat, f"{name}: caption {n} words" + ("" if n >= 25 else f' — short; search: "{q(prose(cap.group(1)), 50)}"') + ".")
            pos_cap = inner.find("\\caption")
            pos_body = min([x for x in (inner.find("\\begin{tabular"), inner.find("\\includegraphics"), inner.find("\\resizebox")) if x >= 0] or [len(inner)])
            where = "above" if pos_cap < pos_body else "below"
            if env.startswith("figure") and where == "above":
                add("WARN", "FG-Caption-Position", cat, f"{name}: figure caption above the figure.")
            if env.startswith("table") and where == "above":
                add("INFO", "FG-Caption-Position", cat, f"{name}: table caption above the table. The guide prefers below, but the ICML style guide asks for table captions above; follow the venue.")
        else:
            add("FAIL", "FG-Caption-Detail", cat, f"{name}: no caption.")
        if lab:
            first_ref = full.find("\\ref{" + lab.group(1) + "}")
            if first_ref < 0:
                add("FAIL", "FG-Layout-Ref", cat, f'Search: "\\label{{{lab.group(1)}}}" — never referenced.')
            else:
                gap = words(full[min(first_ref, m.start()):max(first_ref, m.start())])
                if gap > 700 and not lab.group(1).startswith("fig:teaser"):
                    add("WARN", "FG-Layout-Distance", cat, f"{name}: ~{gap} words of text between the float and its first reference (half a two-column page is ~500); check placement in the PDF.")
    n_ref = sum(1 for m in floats if re.search(r"\\label\{([^}]+)\}", m.group(2)) and full.find("\\ref{" + re.search(r"\\label\{([^}]+)\}", m.group(2)).group(1) + "}") >= 0)
    add("PASS" if n_ref == len(floats) else "FAIL", "FG-Layout-Ref", cat, f"{n_ref} of {len(floats)} figures and tables are referenced in the text.")
    if "captionsetup" in main_tex:
        add("PASS", "FG-Caption-Size", cat, "\\captionsetup sets the caption font.")
    else:
        add("INFO", "FG-Caption-Size", cat, "No \\captionsetup; icml2026.sty sets caption size. Check in the PDF that captions look smaller than body text.")

    write_report()


_COMMON: set[str] | None = None


def vocab_lower_common() -> set[str]:
    """Lowercase dictionary words (so a capital on them is not a proper noun)."""
    global _COMMON
    if _COMMON is None:
        p = Path("/usr/share/dict/words")
        _COMMON = {w.strip() for w in p.read_text().splitlines() if w.strip().islower()} if p.exists() else set()
    return _COMMON


def pdf_fonts(path: Path) -> list[str]:
    """Font names embedded in a PDF, read from plain and Flate-compressed objects."""
    data = path.read_bytes()
    chunks = [data]
    for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        try:
            chunks.append(zlib.decompress(m.group(1)))
        except zlib.error:
            pass
    names = set()
    for c in chunks:
        for m in re.finditer(rb"/(?:BaseFont|FontName)\s*/([A-Za-z0-9+_.,-]+)", c):
            names.add(m.group(1).decode(errors="replace").split("+")[-1])
    return sorted(names)


def write_report() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    icon = {"FAIL": "🔴 FAIL", "WARN": "🟡 WARN", "PASS": "🟢 PASS", "INFO": "🔵 INFO"}
    counts = Counter(f[0] for f in findings)
    lines = ["# Phase 2: Python automated checks", "",
             "Generated by `scripts/check_paper_zlab.py` from `paper/main.tex`, `paper/tables/*.tex`, `paper/references.bib` and the figure PDFs. "
             "Word counts estimate line counts (about 11 words per two-column line, 15 per single-column line); layout rules are checked again in the compiled PDF.", "",
             f"Counts: 🔴 FAIL **{counts['FAIL']}** · 🟡 WARN **{counts['WARN']}** · 🟢 PASS **{counts['PASS']}** · 🔵 INFO **{counts['INFO']}**", "",
             "## Checking plan (Phase 2.2)", "", "| Rule | Checked by | What |", "| :-- | :-- | :-- |"]
    lines += [f"| {r} | {w} | {d} |" for r, w, d in PLAN]
    lines.append("")
    cats: list[str] = []
    for f in findings:
        if f[2] not in cats:
            cats.append(f[2])
    order = {"FAIL": 0, "WARN": 1, "INFO": 2, "PASS": 3}
    for c in cats:
        lines += [f"## {c}", ""]
        for sev, rule, _, detail in sorted((f for f in findings if f[2] == c), key=lambda f: order[f[0]]):
            lines.append(f"- {icon[sev]} **[{rule}]** {detail}")
        lines.append("")
    (OUT / "phase2_results.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
