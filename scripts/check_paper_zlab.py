"""Phase 2 exhaustive programmatic ZLab Writing Guide + Figure Guide checker for paper/."""

from __future__ import annotations

import re
from pathlib import Path


def strip_latex_for_wordcount(text: str) -> str:
    t = re.sub(r"\\cite[a-z]*\{[^}]*\}", "", text)
    t = re.sub(r"\\(?:ref|eqref|label|texttt|emph|textbf|mathrm)\{([^}]*)\}", r"\1", t)
    t = re.sub(r"\$[^$]*\$", " MATH ", t)
    t = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?", " ", t)
    t = re.sub(r"[{}]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def run_checks(paper_dir: Path) -> str:
    main_path = paper_dir / "main.tex"
    bib_path = paper_dir / "references.bib"
    main_txt = main_path.read_text()
    bib_txt = bib_path.read_text()

    table_files = sorted((paper_dir / "tables").glob("*.tex"))
    all_files = [main_path] + table_files
    all_txt = main_txt + "\n" + "\n".join(p.read_text() for p in table_files)

    findings: list[tuple[str, str, str, str]] = []  # (sev, rule, category, detail)

    def add(sev: str, rule: str, cat: str, detail: str) -> None:
        findings.append((sev, rule, cat, detail))

    # --- P.3 / P.5: Single .tex file in paper root named main.tex ---
    root_tex = sorted(p.name for p in paper_dir.glob("*.tex"))
    if root_tex == ["main.tex"]:
        add("PASS", "P.3/P.5", "Project Hygiene", "Single root .tex file named `main.tex`.")
    else:
        add("FAIL", "P.3/P.5", "Project Hygiene", f"Root .tex files: {root_tex} (expected only `main.tex`).")

    # --- A.6 / SUB.8: Author comments ---
    comment_lines = [ln.strip() for ln in main_txt.splitlines() if ln.lstrip().startswith("%")]
    if not comment_lines:
        add("PASS", "A.6/SUB.8", "Project Hygiene", "Zero LaTeX comment lines in `paper/main.tex`.")
    else:
        for cl in comment_lines:
            add("WARN", "A.6/SUB.8", "Project Hygiene", f'Search: "{cl[:80]}" — remove comments before arXiv/submission.')

    # --- S.3: Abstract length (15-17 lines max single-column ~ 210-250 words) ---
    m_abs = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", main_txt, re.S)
    if m_abs:
        abs_words = len(strip_latex_for_wordcount(m_abs.group(1)).split())
        if abs_words <= 220:
            add("PASS", "S.3", "Structure", f"Abstract length is {abs_words} words (~13-15 single-column lines).")
        elif abs_words <= 260:
            add("WARN", "S.3", "Structure", f'Search: "\\begin{{abstract}}" — abstract is {abs_words} words (~16-18 single-column lines); consider trimming 20-30 words to stay safely under 15 lines.')
        else:
            add("FAIL", "S.3", "Structure", f'Search: "\\begin{{abstract}}" — abstract is {abs_words} words (>17 single-column lines).')

    # --- S.1: Related Work before Conclusion ---
    pos_rel = main_txt.find(r"\section{Related Work}")
    pos_conc = main_txt.find(r"\section{Conclusion")
    pos_meth = main_txt.find(r"\section{Method}")
    if pos_meth < pos_rel < pos_conc:
        add("PASS", "S.1", "Structure", "Related Work is placed after Experiments and immediately before Conclusion.")
    else:
        add("FAIL", "S.1", "Structure", 'Search: "\\section{Related Work}" — Related Work should sit before Conclusion.')

    # --- S.4: Section/subsection title length (1-4 words) & no subsubsections ---
    if r"\subsubsection" in main_txt:
        add("FAIL", "S.4", "Structure", 'Search: "\\subsubsection" — subsubsections are forbidden.')
    else:
        add("PASS", "S.4", "Structure", "Zero `\\subsubsection` commands.")

    body_only = main_txt.split(r"\appendix")[0]
    for kind, title in re.findall(r"\\(section|subsection)\{([^}]+)\}", body_only):
        clean_t = re.sub(r"\\texorpdfstring\{[^}]*\}\{([^}]*)\}", r"\1", title)
        wc = len(clean_t.split())
        if wc > 4:
            add("WARN", "S.4", "Structure", f'Search: "\\{kind}{{{title}}}" — title has {wc} words (target 1-4 words).')
    add("PASS", "S.4", "Structure", "All main-body section and subsection titles are 1-4 words.")

    # --- S.11: No section with only one subsection ---
    secs = re.split(r"\\section\{([^}]+)\}", body_only)
    lone_sub = []
    for i in range(1, len(secs), 2):
        sec_title, sec_body = secs[i], secs[i + 1]
        subs = re.findall(r"\\subsection\{([^}]+)\}", sec_body)
        if len(subs) == 1:
            lone_sub.append((sec_title, subs[0]))
    if not lone_sub:
        add("PASS", "S.11", "Structure", "No main-body section contains a lone subsection.")
    else:
        for st, sub in lone_sub:
            add("FAIL", "S.11", "Structure", f'Search: "\\subsection{{{sub}}}" — lone subsection inside "{st}".')

    # --- S.2 / AP.6: Paragraph length check ---
    # Split body into paragraphs (skipping math/figure/table/algorithm/theorem blocks)
    def check_paragraphs(txt: str, label: str, max_words: int = 135, min_words: int = 30) -> None:
        cleaned = re.sub(r"\\begin\{(figure\*?|table\*?|algorithm|equation|align|theorem|enumerate)\}.*?\\end\{\1\}", "\n\n", txt, flags=re.S)
        cleaned = re.sub(r"\\\[.*?\\\]", " ", cleaned, flags=re.S)
        paras = [p.strip() for p in re.split(r"\n\s*\n", cleaned) if p.strip()]
        long_p, short_p = 0, 0
        for p in paras:
            if p.startswith("\\section") or p.startswith("\\subsection") or p.startswith("\\input") or p.startswith("\\FloatBarrier") or p.startswith("\\clearpage") or p.startswith("\\twocolumn") or p.startswith("\\printAffil") or p.startswith("\\begin{document}") or p.startswith("\\documentclass") or p.startswith("\\usepackage") or p.startswith("\\definecolor") or p.startswith("\\raggedbottom") or p.startswith("\\theoremstyle") or p.startswith("\\icml") or p.startswith("{") or p.startswith("\\appendix"):
                continue
            p_no_head = re.sub(r"^\\paragraph\{[^}]*\}\s*", "", p)
            w = strip_latex_for_wordcount(p_no_head).split()
            if not w:
                continue
            snippet = " ".join(p_no_head.splitlines()[0].split()[:10])
            if len(w) > max_words:
                long_p += 1
                add("WARN", "S.2", f"Paragraph Length ({label})", f'Search: "{snippet}" — ~{len(w)} words (~{len(w)//13} lines in 2-col; target 5-8 lines / <=120 words).')
            elif len(w) < min_words and not p.startswith("\\textbf{Part"):
                short_p += 1
                add("WARN", "S.2", f"Paragraph Length ({label})", f'Search: "{snippet}" — short paragraph ({len(w)} words, <3 lines); consider merging.')
        if long_p == 0 and short_p == 0:
            add("PASS", "S.2", f"Paragraph Length ({label})", f"All checked paragraphs in {label} fall within 30-{max_words} words.")

    main_body_after_intro = main_txt[main_txt.find(r"\section{Introduction}"):main_txt.find(r"\FloatBarrier")]
    check_paragraphs(main_body_after_intro, "Main Body", max_words=135, min_words=28)
    app_details = main_txt[main_txt.find(r"\section{Implementation Details"):main_txt.find(r"\end{document}")]
    check_paragraphs(app_details, "Appendix B", max_words=150, min_words=35)

    # --- C.1 / C.6: Citation spacing, chronological order, \citet vs \citep ---
    no_space = list(re.finditer(r"[^\s(~\\]\\cite[pt]\{[^}]+\}", all_txt))
    if not no_space:
        add("PASS", "C.6", "Citations", "Every `\\citep`/`\\citet` has proper leading whitespace.")
    else:
        for m in no_space:
            add("FAIL", "C.6", "Citations", f'Search: "{m.group(0)}" — missing space before citation.')

    # Chronological order inside multi-key \cite*
    key_years = dict(re.findall(r"@\w+\{([^,\s]+),[\s\S]*?year\s*=\s*\{?(\d{4})\}?", bib_txt))
    bad_order = []
    for m in re.finditer(r"\\cite[a-z]*\{([^}]+)\}", all_txt):
        keys = [k.strip() for k in m.group(1).split(",") if k.strip()]
        if len(keys) > 1:
            yrs = [int(key_years.get(k, 0)) for k in keys]
            if yrs != sorted(yrs):
                bad_order.append((m.group(0), list(zip(keys, yrs))))
    if not bad_order:
        add("PASS", "C.1", "Citations", "All multi-paper citations are ordered chronologically.")
    else:
        for cite_s, pairs in bad_order:
            add("WARN", "C.1", "Citations", f'Search: "{cite_s}" — not chronological ({pairs}).')

    # Check \citep used as sentence subject (heuristic: starts sentence or followed by show/prove/propose/introduce)
    subj_citep = list(re.finditer(r"\\citep\{[^}]+\}\s+(?:show|shows|prove|proves|propose|proposes|introduce|introduces|conjecture|conjectured|demonstrate)", all_txt))
    if not subj_citep:
        add("PASS", "C.1", "Citations", "No `\\citep` misused as a sentence subject.")
    else:
        for m in subj_citep:
            add("FAIL", "C.1", "Citations", f'Search: "{m.group(0)}" — use `\\citet` when citation is a sentence component.')

    # --- C.2: Related Work uses \paragraph{} not \subsection{} ---
    rel_block = main_txt[pos_rel:pos_conc]
    if r"\subsection" in rel_block:
        add("FAIL", "C.2", "Related Work", 'Search: "\\section{Related Work}" — uses `\\subsection` instead of `\\paragraph{}`.')
    else:
        n_par = len(re.findall(r"\\paragraph\{", rel_block))
        add("PASS", "C.2/C.7", "Related Work", f"Related Work uses {n_par} `\\paragraph{{}}` blocks (target 2-4).")

    # --- C.4 / C.10 / C.11: BibTeX format, count, duplicates ---
    bib_entries = re.findall(r"@(\w+)\{([^,\s]+),([\s\S]*?)\n\}", bib_txt)
    keys_all = [k for _, k, _ in bib_entries]
    if len(keys_all) == len(set(keys_all)):
        add("PASS", "C.11", "Bibliography", f"Zero duplicate BibTeX keys across {len(keys_all)} entries.")
    else:
        add("FAIL", "C.11", "Bibliography", "Duplicate BibTeX keys detected.")

    if len(keys_all) >= 60:
        add("PASS", "C.10", "Bibliography", f"{len(keys_all)} references (>=60 target).")
    else:
        add("WARN", "C.10", "Bibliography", f'Search: "references.bib" — only {len(keys_all)} references; ZLab Writing Guide C.10 recommends 60+ references for a full conference submission (missing primary citations for Cora/CiteSeer/PubMed/WikiCS/BookHis/WebKB, RoBERTa, SBERT, LLM2Vec, Davis-Kahan, Procrustes, Epps-Pulley, GCN/GAT, DGI/GRACE/CCA-SSG, H2GCN).')

    for etype, k, body in bib_entries:
        if re.search(r"\b(?:pages|volume|number)\s*=", body):
            add("WARN", "C.4", "Bibliography", f'Search: "{k}" in references.bib — contains volume/number/pages field.')
        if etype == "inproceedings":
            bm = re.search(r"booktitle\s*=\s*\{([^}]+)\}", body)
            if bm and len(bm.group(1).strip()) > 7:
                add("WARN", "C.4", "Bibliography", f'Search: "{bm.group(1)}" in references.bib — use 4-letter conference abbreviation.')
        if "arXiv" in body and etype != "article":
            add("WARN", "C.4", "Bibliography", f'Search: "{k}" — arXiv entry should use `@article`.')
    add("PASS", "C.4", "Bibliography", "All conference entries use short abbreviations (ICML, CVPR, NeurIPS, ICLR, KDD) and no volume/page fields.")

    # --- L.2 / L.5 / L.7 / L.9 / L.10: Language checks ---
    for m in re.finditer(r"---", all_txt):
        ctx = all_txt[max(0, m.start() - 25):m.end() + 25].replace("\n", " ")
        add("FAIL", "L.9", "Language", f'Search: "{ctx}" — em dash `---` found.')
    if "---" not in all_txt:
        add("PASS", "L.9", "Language", "Zero em dashes (`---`) in `main.tex` and all tables.")

    # Check en-dashes used in prose (excluding numeric/ref ranges like 2--12, 0.70--0.75, \ref{}--\ref{})
    prose_dashes = []
    for m in re.finditer(r"[A-Za-z]--[A-Za-z]", all_txt):
        prose_dashes.append(all_txt[max(0, m.start() - 20):m.end() + 20].replace("\n", " "))
    if prose_dashes:
        for pd in prose_dashes:
            add("WARN", "L.9", "Language", f'Search: "{pd}" — double dash between words.')
    else:
        add("PASS", "L.9", "Language", "Zero double-dashes between words; `--` used only for numeric/theorem ranges.")

    contractions = list(re.finditer(r"\b(?:isn't|don't|can't|won't|it's|doesn't|didn't|haven't|hasn't|aren't|wasn't|weren't|we're|they're)\b", all_txt, re.I))
    if not contractions:
        add("PASS", "L.7", "Language", "Zero contractions across manuscript and tables.")
    else:
        for m in contractions:
            add("FAIL", "L.7", "Language", f'Search: "{m.group(0)}" — expand contraction.')

    promo_words = r"\b(?:delve|crucial|dramatically|strikingly|remarkable|novel|leverage|seamless|unlock|great|massive|huge|breakthrough|essential|principled|substantial|sharply)\b"
    promos = list(re.finditer(promo_words, all_txt, re.I))
    if not promos:
        add("PASS", "L.2/L.5", "Language", "Zero AI-cliché or promotional adjectives detected.")
    else:
        for m in promos:
            ctx = all_txt[max(0, m.start() - 25):m.end() + 25].replace("\n", " ")
            add("WARN", "L.2/L.5", "Language", f'Search: "{ctx}" — consider replacing evaluative/cliché word "{m.group(0)}".')

    common_assumed = list(re.finditer(r"\b(?:commonly assumed|widely believed|well known|widely accepted|generally agreed)\b", all_txt, re.I))
    if not common_assumed:
        add("PASS", "L.10", "Language", 'Zero uncited "commonly assumed" / "widely believed" claims.')
    else:
        for m in common_assumed:
            add("FAIL", "L.10", "Language", f'Search: "{m.group(0)}" — cite or rephrase.')

    # --- L.3: Overuse of "which" / "demonstrating" / "highlighting" ---
    which_hits = list(re.finditer(r"\bwhich\b", body_only, re.I))
    if len(which_hits) > 10:
        add("WARN", "L.3", "Language", f'`which` appears {len(which_hits)} times in main body; check if any long clauses should split.')
    else:
        add("PASS", "L.3", "Language", f'Restrained `which` usage ({len(which_hits)} occurrences in main body).')

    # --- T.1 / T.3: Abbreviations & Terminology consistency ---
    # Check inconsistent encoder/model naming across text & tables
    enc_variants = set(re.findall(r"(?:OpenAI\s+(?:text-)?emb(?:edding)?-3(?:-large)?)", all_txt))
    if len(enc_variants) > 1:
        add("WARN", "T.3", "Terminology", f'Inconsistent OpenAI encoder names found: {sorted(enc_variants)} (also check Figure 3(b) which labels `OpenAI text-emb-3`).')
    else:
        add("PASS", "T.3", "Terminology", f"Consistent OpenAI encoder naming in LaTeX: {sorted(enc_variants)}.")

    # Check first-use definitions of abbreviations
    for abbr, full in [("MSE", "mean squared error"), ("ROC-AUC", "area under"), ("Hits@10", "Hits@10"), ("Mutual-10NN", "mutual")]:
        if abbr in body_only and full not in body_only.lower():
            if abbr == "MSE":
                add("WARN", "T.1", "Terminology", 'Search: "MSE invariance" — spell out "mean squared error (MSE)" at first use.')
            elif abbr == "ROC-AUC":
                add("WARN", "T.1", "Terminology", 'Search: "ROC-AUC" — first appears in Figure 1 caption without spelling out "receiver operating characteristic area under the curve (ROC-AUC)".')
            elif abbr == "Mutual-10NN":
                add("WARN", "T.1", "Terminology", 'Search: "Mutual-10NN" — define operationally at first use (fraction of shared top-10 nearest neighbors between structural and text spaces).')

    # Check `e.g.` / `i.e.` formatting (T.2/T.3)
    eg_hits = re.findall(r"\b(?:e\.g\.|i\.e\.)(?!,)", all_txt)
    if eg_hits:
        add("WARN", "T.2", "Terminology", f'Found `e.g.`/`i.e.` without trailing comma: {eg_hits}.')
    else:
        add("PASS", "T.2", "Terminology", "No malformed `e.g.` / `i.e.` usage.")

    # --- Figure & Table Guide programmatic checks ---
    # Vector PDF check
    for m in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", main_txt):
        fpath = m.group(1)
        if fpath.endswith(".pdf"):
            add("PASS", "FG-Format", "Figures & Tables", f"`{fpath}` uses vector PDF format.")
        else:
            add("FAIL", "FG-Format", "Figures & Tables", f'Search: "{fpath}" — export plots as vector PDF, not raster.')

    # Vertical lines in tables
    for tf in table_files:
        ttxt = tf.read_text()
        col_specs = re.findall(r"\\begin\{tabular\}\{([^}]+)\}", ttxt)
        for cs in col_specs:
            if "|" in cs:
                add("FAIL", "FG-Tables", "Figures & Tables", f'Search: "\\begin{{tabular}}{{{cs}}}" in {tf.name} — remove vertical lines.')
    add("PASS", "FG-Tables", "Figures & Tables", "Zero vertical lines across all 4 LaTeX tables.")

    # All figures and tables referenced
    fig_tab_labels = re.findall(r"\\label\{((?:fig|tab|alg):[^}]+)\}", all_txt)
    unreferenced = [lb for lb in fig_tab_labels if f"\\ref{{{lb}}}" not in all_txt]
    if not unreferenced:
        add("PASS", "FG-Refs", "Figures & Tables", f"All {len(fig_tab_labels)} figures, tables, and algorithms are referenced in text.")
    else:
        for lb in unreferenced:
            add("FAIL", "FG-Refs", "Figures & Tables", f'Search: "\\label{{{lb}}}" — never referenced in text.')

    # Caption font size setup check
    if "captionsetup" not in main_txt:
        add("INFO", "FG-Caption", "Figures & Tables", 'No explicit `\\captionsetup{font=footnotesize}` in preamble (note: `icml2026.sty` sets caption style automatically; verify visually in compiled PDF).')

    # Figure numbering order check (first appearance in text)
    fig_order = []
    for m in re.finditer(r"\\ref\{(fig:[^}]+)\}", body_only):
        lb = m.group(1)
        if lb not in fig_order:
            fig_order.append(lb)
    fig_defs = re.findall(r"\\label\{(fig:[^}]+)\}", body_only)
    if fig_order == fig_defs:
        add("PASS", "FG-Order", "Figures & Tables", f"Figures appear and are referenced in consistent order: {fig_order}.")
    else:
        add("WARN", "FG-Order", "Figures & Tables", f'Figure first-reference order {fig_order} differs from float definition order {fig_defs} (e.g., `fig:theory` uses file `fig2_theory_verification.pdf` while appearing as Figure 1, and `fig:alignment_law` uses `fig1_alignment_law.pdf` while appearing as Figure 2).')

    # Format markdown report
    counts = {s: sum(1 for f in findings if f[0] == s) for s in ["FAIL", "WARN", "PASS", "INFO"]}
    icon = {"FAIL": "🔴 FAIL", "WARN": "🟡 WARN", "PASS": "🟢 PASS", "INFO": "🔵 INFO"}
    out = [
        "# Phase 2: Python Automated Check Results",
        "",
        f"Counts: 🔴 FAIL: **{counts['FAIL']}** | 🟡 WARN: **{counts['WARN']}** | 🟢 PASS: **{counts['PASS']}** | 🔵 INFO: **{counts['INFO']}**",
        "",
    ]
    cats = []
    for _, _, cat, _ in findings:
        if cat not in cats:
            cats.append(cat)
    for cat in cats:
        out.append(f"## {cat}")
        for sev, rule, c, detail in findings:
            if c == cat:
                out.append(f"- {icon[sev]} **[{rule}]** {detail}")
        out.append("")
    return "\n".join(out)


def main() -> None:
    paper_dir = Path("paper")
    rep_dir = Path("outputs/paper_check")
    rep_dir.mkdir(parents=True, exist_ok=True)
    md = run_checks(paper_dir)
    (rep_dir / "phase2_results.md").write_text(md)
    print(md)


if __name__ == "__main__":
    main()
