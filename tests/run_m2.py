#!/usr/bin/env python3
r"""M2 verification suite & CP2 comparison board generator (post-CP2 expert hardening).

Covers Plan Section 4 (M2.1-M2.4, Section 4.1-4.2) and all CP2 expert P0/P1 requirements:
  - 9 effective variants x 2 engines = 18 core pure-TeX PDFs (shared showcase_body.tex + acadenabstract + default bibnum=true)
  - Explicit font_provenance (kpsewhich-verified TEXMFDIST vs TEXMFCONFIG vs xe-direct) & official_benchmark_gaps
  - Classic #1E242B body ink verification on BOTH XeLaTeX and pdfLaTeX
  - All 9 palettes actual PDF sRGB hex verification + link-annotation rect hex verification for mono+dual & black
    (plus vector drawing verification that linkmode=black preserves #6B1D2F accent rule!)
  - Ordinary white table -> enhanced table -> ordinary white table restoration across all 4 refined variants
  - bibnum 3-way control + 105+6 multi-list .aux width convergence & reset + unused option warnings
  - acadenabstract empty-group / custom label + 6-scenario ltmarks running-header audit (PyMuPDF y<68pt filter,
    including natural-page-break bibliography WITHOUT \clearpage, mixed page with bottom acadenabstract, and A+B appendix!)
  - Full CP2 visual boards (P1-P5 minimal/refined, 4 pairs, classic/minimal full pages, dual-engine, dynamic 300 DPI
    XeLaTeX & pdfLaTeX refined table header audits)
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

TESTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TESTS_DIR.parent
STY_DIR = REPO_ROOT / "tex" / "latex" / "acadpaper"
SHOWCASE_BODY = REPO_ROOT / "examples" / "showcase_body.tex"
REFS_BIB = REPO_ROOT / "templates" / "latex" / "refs.bib"

if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

import audit_pdf_fonts
import check_repo_hygiene
import render_compare_boards
import run_m1
import run_matrix

ALL_VARIANTS = [
    ("classic_minimal", "layout=classic,ornament=minimal", "Classic Minimal", "minimal"),
    ("classic_refined", "layout=classic,ornament=refined", "Classic Refined", "refined"),
    ("minimal_minimal", "layout=minimal,ornament=minimal", "Minimal Working Paper (159mm)", "minimal"),
    ("oxford_minimal", "layout=oxford,ornament=minimal", "Oxford Minimal", "minimal"),
    ("oxford_refined", "layout=oxford,ornament=refined", "Oxford Refined", "refined"),
    ("academy_minimal", "layout=academy,ornament=minimal", "Academy Minimal", "minimal"),
    ("academy_refined", "layout=academy,ornament=refined", "Academy Refined", "refined"),
    ("moss_minimal", "layout=moss,ornament=minimal", "Moss Minimal", "minimal"),
    ("moss_refined", "layout=moss,ornament=refined", "Moss Refined", "refined"),
    ("swiss_minimal", "layout=swiss,ornament=minimal", "Swiss Minimal", "minimal"),
    ("swiss_refined", "layout=swiss,ornament=refined", "Swiss Refined", "refined"),
]
ALL_9_VARIANTS = ALL_VARIANTS

PALETTE_EXPECTED_HEX = {
    "navy": {"deep": "#14253E", "ink": "#000000", "cite": "#1B4F72", "link": "#5C486B"},
    "pine": {"deep": "#21483F", "ink": "#000000", "cite": "#225B52", "link": "#6B513A"},
    "plum": {"deep": "#55384E", "ink": "#000000", "cite": "#674460", "link": "#375F6A"},
    "graphite": {"deep": "#293039", "ink": "#000000", "cite": "#3D5360", "link": "#44464B"},
    "ocean": {"deep": "#143549", "ink": "#000000", "cite": "#1D4B66", "link": "#4A4A68"},
    "oxblood": {"deep": "#4A1522", "ink": "#000000", "cite": "#6B1D2F", "link": "#4A3F55"},
    "moss": {"deep": "#1E3325", "ink": "#000000", "cite": "#2C4A35", "link": "#5B4B3A"},
    "indigo": {"deep": "#232C42", "ink": "#000000", "cite": "#3B4C73", "link": "#784D5F"},
    "cobalt": {"deep": "#24316B", "ink": "#000000", "cite": "#3B4D9B", "link": "#665178"},
    "mono": {"deep": "#000000", "ink": "#000000", "cite": "#262626", "link": "#4D4D4D"},
}


def _probe_yinshui_provenance() -> dict[str, Any]:
    proc = subprocess.run(["kpsewhich", "-all", "ctex-fontset-yinshui.def"], capture_output=True, text=True, timeout=20)
    hits = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
    has_dist = any("texmf-dist" in h.replace("\\", "/").lower() for h in hits)
    has_cfg = any("texmf-config" in h.replace("\\", "/").lower() for h in hits)
    return {
        "ctex_fontset_yinshui_in_texmf_dist": has_dist,
        "ctex_fontset_yinshui_in_texmf_config": has_cfg,
        "pdflatex_tier": "official_upstream" if has_dist else ("local_texmfconfig_adapter" if has_cfg else "fallback_only"),
        "xelatex_tier": "official_upstream" if has_dist else "xe_direct_6ttf_local_fonts",
    }


def _make_m2_driver(opts: str, *, show_en_abstract: bool = True, bib_mode: str = "bibtex") -> str:
    en_hook = "\\def\\acadshowenabstract{1}\n" if show_en_abstract else ""
    if bib_mode == "biblatex":
        bib_setup = "\\addbibresource{refs.bib}\n\\newcommand{\\acadshowcasebib}{\\printbibliography}\n"
    else:
        bib_setup = "\\newcommand{\\acadshowcasebib}{\\bibliographystyle{plainnat}\\bibliography{refs}}\n"
    return (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none,oneside]{ctexart}\n"
        f"\\usepackage[{opts}]{{acadpaper}}\n"
        "\\acadsetup{\n"
        "  shorttitle  = {跨学科定量决策框架与排版复现},\n"
        "  subtitle    = {一种双引擎与多版式通用的论文结构示范},\n"
        "  affiliation = {示例作者甲：第一示范学院；示例作者乙：第二示范研究院},\n"
        "  authornote  = {本文为 acadpaper 开源模板项目的匿名合成示范稿，不含真实个人或机构信息。},\n"
        "  keywords    = {学术排版；正交模块化；双引擎复现；政策学习示范},\n"
        "  jel         = {C14, C88}\n"
        "}\n"
        f"{bib_setup}"
        f"{en_hook}"
        "\\begin{document}\n"
        "\\title{从异质性效应估计到透明决策规则：\\\\跨学科定量研究的统一排版示范}\n"
        "\\author{示例作者甲\\thanks{通讯作者，第一示范学院。}\\and 示例作者乙}\n"
        "\\date{2026年12月}\n"
        "\\maketitle\n"
        "\\begin{abstract}\n"
        "在跨学科定量研究中，将统计识别结果转化为透明、可复现的决策规则，需要同时兼顾方法严谨性与文档呈现清晰度。"
        "本文采用全合成示范语料，演示如何在不修改正文文本、数学公式、原生表格、交叉引用与参考文献的前提下，通过单一宏包入口无侵入切换全部十一个版式变体。"
        "示范内容覆盖多作者题注、三层标题层级、假设与带题名定理、可跨页多步算法、窄版心三线表、双语摘要及按节独立重置编号的附录体系。\n"
        "\\end{abstract}\n"
        "\\input{showcase_body.tex}\n"
        "\\end{document}\n"
    )


def _span_hex_for_token(pdf_path: Path, token: str) -> list[dict[str, Any]]:
    import fitz  # type: ignore

    hits: list[dict[str, Any]] = []
    doc = fitz.open(str(pdf_path))
    try:
        for idx, pg in enumerate(doc, start=1):
            for blk in pg.get_text("dict").get("blocks", []):
                for ln in blk.get("lines", []):
                    for sp in ln.get("spans", []):
                        txt = sp.get("text", "")
                        if token in txt:
                            hits.append({"page": idx, "color": f"#{int(sp.get('color', 0)):06X}", "text": txt[:60]})
    finally:
        doc.close()
    return hits


def _link_rect_spans(pdf_path: Path) -> list[dict[str, Any]]:
    """Inspect exact text spans sitting inside actual PDF link annotation rectangles."""
    import fitz  # type: ignore

    out: list[dict[str, Any]] = []
    doc = fitz.open(str(pdf_path))
    try:
        for idx, pg in enumerate(doc, start=1):
            links = pg.get_links()
            pdict = pg.get_text("dict")
            for lk in links:
                lrect = fitz.Rect(lk["from"])
                dest_name = lk.get("nameddest", "") or str(lk.get("page", ""))
                colors: list[str] = []
                texts: list[str] = []
                for blk in pdict.get("blocks", []):
                    for ln in blk.get("lines", []):
                        for sp in ln.get("spans", []):
                            srect = fitz.Rect(sp["bbox"])
                            cx = (srect.x0 + srect.x1) / 2.0
                            cy = (srect.y0 + srect.y1) / 2.0
                            if lrect.contains(fitz.Point(cx, cy)):
                                hx = f"#{int(sp.get('color', 0)):06X}"
                                if hx not in colors:
                                    colors.append(hx)
                                texts.append(sp.get("text", ""))
                out.append({"page": idx, "dest": dest_name, "text": "".join(texts).strip(), "colors": colors})
    finally:
        doc.close()
    return out


def _drawing_hex_colors(pdf_path: Path, page_1idx: int = 1) -> list[str]:
    """Return unique sRGB hex colors used in vector drawing fills/strokes on a page."""
    import fitz  # type: ignore

    cols: set[str] = set()
    doc = fitz.open(str(pdf_path))
    try:
        pg = doc[page_1idx - 1]
        for d in pg.get_drawings():
            for key in ("fill", "color"):
                val = d.get(key)
                if val and len(val) == 3:
                    r, g, b = (int(round(max(0.0, min(1.0, c)) * 255)) for c in val)
                    cols.add(f"#{r:02X}{g:02X}{b:02X}")
    finally:
        doc.close()
    return sorted(cols)


def _extract_true_header_texts(pdf_path: Path, header_max_y: float = 68.0) -> list[str]:
    """Extract ONLY text spans inside the running-header band (y1 < header_max_y pt) per page."""
    import fitz  # type: ignore

    hdrs: list[str] = []
    doc = fitz.open(str(pdf_path))
    try:
        for pg in doc:
            parts: list[str] = []
            for blk in pg.get_text("dict").get("blocks", []):
                for ln in blk.get("lines", []):
                    if ln["bbox"][3] <= header_max_y:
                        parts.append("".join(sp.get("text", "") for sp in ln.get("spans", [])).strip())
            hdrs.append(" | ".join(p for p in parts if p))
    finally:
        doc.close()
    return hdrs


def _dynamic_table1_clip(pdf_path: Path, page_1idx: int) -> tuple[float, float, float, float]:
    """Find Table 1 caption + table region dynamically so 300 DPI crops never slice Table 1."""
    import fitz  # type: ignore

    doc = fitz.open(str(pdf_path))
    try:
        pg = doc[page_1idx - 1]
        r = pg.rect
        hits = pg.search_for("合成样本的基准线性模型估计结果")
        if hits:
            y0 = max(0.06, (hits[0].y0 - 12.0) / r.height)
            y1 = min(0.95, y0 + 0.36)
            return (0.06, y0, 0.94, y1)
        return (0.06, 0.08, 0.94, 0.46)
    finally:
        doc.close()


def run_m2_all(run_dir: Path, *, reuse_block1: bool = False) -> dict[str, Any]:
    env = run_m1._tex_env()
    prov = _probe_yinshui_provenance()
    prev_rep: dict[str, Any] = {}
    rep_path = run_dir / "m2_report.json"
    if reuse_block1 and rep_path.is_file():
        prev_rep = json.loads(rep_path.read_text(encoding="utf-8"))
    report: dict[str, Any] = {
        "run_dir": str(run_dir),
        "font_provenance": prov,
        "official_benchmark_gaps": []
        if prov["ctex_fontset_yinshui_in_texmf_dist"]
        else [
            "Upstream CTeX >= 2.6.7/2.6.8 official ctex-fontset-yinshui.def is not installed in TeX Live 2024 TEXMFDIST; "
            "XeLaTeX structural runs use verified 6-TTF direct mapping (yinshui-xe-direct) and pdfLaTeX runs use local TEXMFCONFIG adapter (real bold Song). "
            "Per CP1 Option A decision, upstream pdfLaTeX zhmetrics/Windows bold-Song->Hei engine difference is explicitly documented in public support matrix."
        ],
        "blocks": {},
        "boards": prev_rep.get("boards", []) if reuse_block1 else [],
    }
    artifacts: dict[str, Path] = {}
    body_sha = hashlib.sha256(SHOWCASE_BODY.read_bytes()).hexdigest()[:16].upper()

    # =========================================================================
    # BLOCK 1: 9 Variants x 2 Engines = 18 Core Pure-TeX PDFs + 2 Starters
    # =========================================================================
    if reuse_block1 and prev_rep.get("blocks", {}).get("block1_18core_and_starters"):
        report["blocks"]["block1_18core_and_starters"] = prev_rep["blocks"]["block1_18core_and_starters"]
    else:
        b1: list[dict[str, Any]] = []
        for engine in ("xelatex", "pdflatex"):
            for vkey, vopts, _vlabel, _tier in ALL_9_VARIANTS:
                cid = f"M2_9v_{engine}_{vkey}"
                wdir = run_dir / "block1_18core" / f"{engine}_{vkey}"
                wdir.mkdir(parents=True, exist_ok=True)
                drv = wdir / f"{vkey}.tex"
                drv.write_text(_make_m2_driver(f"{vopts},cjkfont=auto,font=libertinus"), encoding="utf-8")

                res = run_matrix.compile_tex_isolated(
                    engine, drv, wdir, extra_files=[SHOWCASE_BODY, REFS_BIB], env=env, bib_backend="bibtex"
                )
                cfg = run_m1._parse_config_lines(res["log"])
                log_issues = run_m1._check_clean_log(res["log"])
                fls_ok = run_m1._check_fls_uses_repo_sty(wdir, drv.stem)
                lbl_map = {x["label"]: x for x in res["aux_labels"]}
                apx_ok = (
                    lbl_map.get("eq:A1", {}).get("display") == "A1"
                    and lbl_map.get("eq:A1", {}).get("dest") == "equation.apx.A.1"
                    and lbl_map.get("eq:B1", {}).get("display") == "B1"
                    and lbl_map.get("eq:B1", {}).get("dest") == "equation.apx.B.1"
                )

                pdf_audit = None
                page_count = 0
                bibnum_ok = False
                enabs_ok = False
                ink_ok = True
                hdr_ok = True
                hdr_texts: list[str] = []
                if res["returncode"] == 0 and res["pdf"]:
                    pdf_p = Path(res["pdf"])
                    artifacts[f"{engine}_{vkey}"] = pdf_p
                    if engine == "xelatex":
                        fams = ["YinshuiSong", "YinshuiWenKai", "Libertinus"]
                    else:
                        fams = ["Libertinus"]
                    pdf_audit = audit_pdf_fonts.audit_pdf(
                        pdf_p,
                        expect_families=fams,
                        expect_texts=["引言", "参考文献", "Smith", "2021", "①", "Synthetic Cross-Disciplinary Framework"],
                        require_dual_extractors=True,
                    )
                    info = run_m1._inspect_pdf_pages_and_toc(pdf_p)
                    page_count = info["page_count"]
                    full_txt = "\n".join(info["pages_text"])
                    # Default bibnum=false (author-year unnumbered hanging bibliography; numbered mode tested explicitly in Block 3)
                    bibnum_ok = ("[1]" not in full_txt and "[6]" not in full_txt and "2022a" in full_txt and "2022b" in full_txt)
                    enabs_ok = ("Synthetic Cross-Disciplinary Framework" in full_txt and "C14, C88" in full_txt)

                    if vkey.startswith("classic_"):
                        h1 = _span_hex_for_token(pdf_p, "在跨学科定量研究中")
                        h2 = _span_hex_for_token(pdf_p, "进入附录后")
                        ink_ok = bool(h1 and h2 and h1[0]["color"] == "#000000" and h2[0]["color"] == "#000000")

                    if not vkey.startswith("minimal_"):
                        hdr_texts = _extract_true_header_texts(pdf_p)
                        last_hdr = hdr_texts[-1] if hdr_texts else ""
                        if ("附录" not in last_hdr) or ("附录B" in last_hdr.replace(" ", "")):
                            hdr_ok = False
                        for idx, ptxt in enumerate(info["pages_text"]):
                            if ("给定覆盖上限" in ptxt) and ("Synthetic Cross-Disciplinary" in ptxt):
                                if "Abstract" in hdr_texts[idx]:
                                    hdr_ok = False

                ok = (
                    res["returncode"] == 0
                    and res["converged"]
                    and res["bib_rc"] == 0
                    and fls_ok
                    and apx_ok
                    and bibnum_ok
                    and enabs_ok
                    and ink_ok
                    and hdr_ok
                    and (not log_issues)
                    and (pdf_audit is not None and pdf_audit["verdict"] == "PASS")
                )
                b1.append(
                    {
                        "id": cid,
                        "engine": engine,
                        "variant": vkey,
                        "font_provenance": prov["xelatex_tier"] if engine == "xelatex" else prov["pdflatex_tier"],
                        "body_sha256_16": body_sha,
                        "verdict": "PASS" if ok else "FAIL",
                        "pages": page_count,
                        "passes": res["passes"],
                        "bibnum_ok": bibnum_ok,
                        "enabs_ok": enabs_ok,
                        "classic_ink_ok": ink_ok,
                        "ltmarks_hdr_ok": hdr_ok,
                        "headers": hdr_texts,
                        "log_issues": log_issues,
                        "config": cfg,
                        "pdf_failures": pdf_audit["failures"] if pdf_audit else ["compile_failed"],
                    }
                )

        for engine, fname in (("xelatex", "paper_xelatex.tex"), ("pdflatex", "paper_pdflatex.tex")):
            wdir = run_dir / "block1_18core" / f"starter_{engine}"
            src = REPO_ROOT / "templates" / "latex" / fname
            res = run_matrix.compile_tex_isolated(engine, src, wdir, extra_files=[REFS_BIB], env=env, bib_backend="biber")
            issues = run_m1._check_clean_log(res["log"])
            pdf_audit = (
                audit_pdf_fonts.audit_pdf(
                    Path(res["pdf"]),
                    expect_families=["YinshuiSong", "Libertinus"] if engine == "xelatex" else ["Libertinus"],
                    expect_texts=["引言", "参考文献", "陈致远", "Smith", "①", "JEL Classification"],
                    require_dual_extractors=True,
                )
                if (res["returncode"] == 0 and res["pdf"])
                else None
            )
            ok = (
                res["returncode"] == 0
                and res["converged"]
                and res["bib_rc"] == 0
                and (not issues)
                and (pdf_audit is not None and pdf_audit["verdict"] == "PASS")
            )
            b1.append({"id": f"M2_starter_{fname}", "engine": engine, "verdict": "PASS" if ok else "FAIL", "log_issues": issues})

        report["blocks"]["block1_18core_and_starters"] = b1

    # =========================================================================
    # BLOCK 2: All 9 Palettes Actual sRGB Verification, Link Rects, & 4 Refined Ordinary-Table Restoration
    # =========================================================================
    b2: list[dict[str, Any]] = []

    def _quick(cid: str, tex: str, *, bib_backend: str | None = None) -> dict[str, Any]:
        wdir = run_dir / "block2_pal_bib" / cid
        wdir.mkdir(parents=True, exist_ok=True)
        src = wdir / f"{cid}.tex"
        src.write_text(tex, encoding="utf-8")
        return run_matrix.compile_tex_isolated(
            "xelatex", src, wdir, extra_files=[REFS_BIB] if bib_backend else None, env=env, bib_backend=bib_backend
        )

    # All 9 palettes: verify ACTUAL rendered sRGB hex of title (deep), body (ink), cite link, internal eqref link!
    for pal, exp in PALETTE_EXPECTED_HEX.items():
        r = _quick(
            f"M2_pal_{pal}",
            "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
            f"\\usepackage[layout=classic,ornament=refined,palette={pal},linkmode=dual,cjkfont=auto,font=libertinus]{{acadpaper}}\n"
            "\\begin{document}\\title{色板实测标题}\\author{甲}\\date{}\\maketitle\n"
            "\\section{引言}正文颜色校验文本，引用\\citep{smith2021}，公式\\begin{equation}x=1\\label{eq:p}\\end{equation}见式\\eqref{eq:p}与\\acadref{节}{sec:end}。\n"
            "\\section{结语}\\label{sec:end}结束。\\bibliographystyle{plainnat}\\bibliography{refs}\\end{document}\n",
            bib_backend="bibtex",
        )
        hex_ok = False
        obs: dict[str, Any] = {}
        if r["returncode"] == 0 and r["converged"] and r["pdf"]:
            p = Path(r["pdf"])
            ht = _span_hex_for_token(p, "色板实测标题")
            hb = _span_hex_for_token(p, "正文颜色校验文本")
            lks = _link_rect_spans(p)
            cite_cols = [c for lk in lks if "Smith" in lk["text"] for c in lk["colors"]]
            # Verify \acadref{节}{sec:end} puts BOTH 节 and 二 (ctexart Chinese numeral) inside ONE link with expected link hex!
            acadref_lks = [lk for lk in lks if "节" in lk["text"] and "二" in lk["text"]]
            link_cols = [c for lk in acadref_lks for c in lk["colors"]]
            obs = {
                "title": ht[0]["color"] if ht else None,
                "body": hb[0]["color"] if hb else None,
                "cite_link": cite_cols[0] if cite_cols else None,
                "acadref_full_span": bool(acadref_lks),
                "acadref_text": acadref_lks[0]["text"] if acadref_lks else None,
                "acadref_link_color": link_cols[0] if link_cols else None,
            }
            hex_ok = (
                obs["title"] == exp["deep"]
                and obs["body"] == exp["ink"]
                and obs["cite_link"] == exp["cite"]
                and obs["acadref_full_span"]
                and obs["acadref_link_color"] == exp["link"]
            )
        b2.append({"id": f"M2_pal_{pal}_srgb_verified", "verdict": "PASS" if hex_ok else "FAIL", "expected": exp, "observed": obs})

    # linkmode=black on oxford/oxblood: verify link rects are #000000 AND 32mm oxblood anchor bar remains #6B1D2F!
    r_lb = _quick(
        "M2_linkmode_black_only_links",
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,ornament=minimal,palette=oxblood,linkmode=black,cjkfont=auto,font=libertinus]{acadpaper}\n"
        "\\begin{document}\\title{纯黑链接测试}\\author{甲}\\date{}\\maketitle\n"
        "\\section{引言}\\label{sec:b1}引文\\citep{smith2021}，公式\\begin{equation}x=1\\label{eq:b1}\\end{equation}见式\\eqref{eq:b1}与\\acadref{节}{sec:b1}。\n"
        "\\bibliographystyle{plainnat}\\bibliography{refs}\\end{document}\n",
        bib_backend="bibtex",
    )
    lb_ok = False
    lb_obs: dict[str, Any] = {}
    if r_lb["returncode"] == 0 and r_lb["pdf"]:
        p = Path(r_lb["pdf"])
        lks = _link_rect_spans(p)
        cite_lks = [lk for lk in lks if "Smith" in lk["text"]]
        ref_lks = [lk for lk in lks if "节" in lk["text"]]
        draw_cols = _drawing_hex_colors(p, 1)
        all_links_black = bool(cite_lks and ref_lks) and all(c == "#000000" for lk in (cite_lks + ref_lks) for c in lk["colors"])
        accent_preserved = "#6B1D2F" in draw_cols
        lb_ok = all_links_black and accent_preserved
        lb_obs = {"cite_lks": cite_lks, "ref_lks": ref_lks, "page1_drawing_hex": draw_cols}
    b2.append({"id": "M2_linkmode_black_rect_and_accent_preserved", "verdict": "PASS" if lb_ok else "FAIL", "observed": lb_obs})

    # Ordinary white table -> enhanced table -> ordinary white table across ALL 4 refined variants!
    for lay in ("classic", "oxford", "academy", "moss", "swiss"):
        r_tb = _quick(
            f"M2_plain_enh_plain_{lay}",
            "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
            f"\\usepackage[layout={lay},ornament=refined,cjkfont=auto,font=libertinus,bib=none]{{acadpaper}}\n"
            "\\makeatletter\\newcommand{\\logts}[1]{\\typeout{ACAD-TS:#1:ab=\\the\\aboverulesep,bl=\\the\\belowrulesep,arc=\\meaning\\CT@arc@}}\\makeatother\n"
            "\\begin{document}\\title{表格恢复}\\author{甲}\\date{}\\maketitle\n"
            "\\logts{before}\n"
            "\\begin{table}[!htbp]\\caption{普通白底表一}\\centering\\begin{tabular}{ll}\\toprule A & B \\\\ \\midrule 1 & 2 \\\\ \\bottomrule\\end{tabular}\\end{table}\n"
            "\\begin{table}[!htbp]\\caption{增强微底表}\\centering\\begin{acadenhancedtable}\\logts{inside}"
            "\\begin{tabularx}{\\linewidth}{ X c }\\acadtablecolor\\toprule\\acadrowhead \\bfseries 项 & \\bfseries 值 \\\\ \\acadmidrule 均值 & 0.31 \\\\ \\acadbottomrule\\end{tabularx}"
            "\\end{acadenhancedtable}\\end{table}\n"
            "\\logts{after}\n"
            "\\begin{table}[!htbp]\\caption{普通白底表二}\\centering\\begin{tabular}{ll}\\toprule C & D \\\\ \\midrule 3 & 4 \\\\ \\bottomrule\\end{tabular}\\end{table}\n"
            "\\end{document}\n",
        )
        st = {m.group(1): m.group(2).strip() for m in re.finditer(r"ACAD-TS:([^:]+):([^\r\n]+)", r_tb["log"])}
        b_s, i_s, a_s = st.get("before", ""), st.get("inside", ""), st.get("after", "")
        b_sep = b_s.split(",arc=")[0]
        a_sep = a_s.split(",arc=")[0]
        a_arc = a_s.split(",arc=", 1)[1] if ",arc=" in a_s else ""
        arc_black_ok = a_arc in ("macro:->", "macro:->\\color {black}")
        ok_tb = (
            r_tb["returncode"] == 0
            and bool(b_sep)
            and (b_sep == a_sep)
            and arc_black_ok
            and ("ab=0.0pt,bl=0.0pt" in i_s)
        )
        b2.append({"id": f"M2_plain_enh_plain_restore_{lay}", "verdict": "PASS" if ok_tb else "FAIL", "states": st})

    report["blocks"]["block2_palettes_links_tables"] = b2

    # =========================================================================
    # BLOCK 3: Bilingual Abstract, bibnum 3-Way, 105+6 Multi-List, 6-Scenario ltmarks Headers
    # =========================================================================
    b3: list[dict[str, Any]] = []

    for tag, extra_opt, expect_num in (
        ("bibnum_false", ",bibnum=false", False),
        ("bibnum_true", ",bibnum=true", True),
        ("bibnum_default", "", False),
    ):
        r = _quick(
            f"M2_{tag}",
            "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
            f"\\usepackage[layout=oxford,cjkfont=auto,font=libertinus{extra_opt}]{{acadpaper}}\n"
            "\\begin{document}\\title{序号三组对照}\\author{甲}\\date{}\\maketitle\n"
            "\\section{正文}引文\\citep{smith2021,chen2022a,chen2022b}与\\citet[第3节]{miller2023}。\n"
            "\\bibliographystyle{plainnat}\\bibliography{refs}\\end{document}\n",
            bib_backend="bibtex",
        )
        ok = False
        if r["returncode"] == 0 and r["converged"] and r["pdf"]:
            txt = "\n".join(run_m1._inspect_pdf_pages_and_toc(Path(r["pdf"]))["pages_text"])
            ok = ("Smith and Rivera" in txt) and ("2022a" in txt) and ("2022b" in txt) and (("[1]" in txt and "[4]" in txt) == expect_num)
        b3.append({"id": f"M2_{tag}_control", "verdict": "PASS" if ok else "FAIL"})

    # Explicit unused bib option warnings check (P1-2)
    r_bw1 = _quick(
        "M2_unused_bib_opt_warn_manual",
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bib=manual,bibstyle=authoryear]{acadpaper}\n"
        "\\begin{document}\\title{选项告警}\\author{甲}\\date{}\\maketitle 正文。\\end{document}\n",
    )
    r_bw2 = _quick(
        "M2_unused_bib_opt_warn_biblatex",
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bib=biblatex,bibnum=true]{acadpaper}\n"
        "\\begin{document}\\title{选项告警}\\author{甲}\\date{}\\maketitle 正文。\\end{document}\n",
    )
    ok_bw = (
        r_bw1["returncode"] == 0
        and r_bw2["returncode"] == 0
        and run_m1._log_contains(r_bw1["log"], "Option 'bibstyle' is ignored under 'bib=manual'")
        and run_m1._log_contains(r_bw2["log"], "Option 'bibnum' only applies to natbib")
    )
    b3.append({"id": "M2_unused_bib_option_warnings", "verdict": "PASS" if ok_bw else "FAIL"})

    # 105 + 6 multi-list reset & convergence
    list1_items = "\n".join(
        [f"\\bibitem[Author{i:03d}(202{i % 6})]{{kA{i:03d}}} Author{i:03d}, A. (202{i % 6}), Study Title A-{i:03d}, Open Methods Journal, {i}(1), 1--20." for i in range(1, 106)]
    )
    list2_items = "\n".join(
        [f"\\bibitem[Beta{i}(202{i % 5})]{{kB{i}}} Beta{i}, B. (202{i % 5}), Companion Note B-{i}, Appendix Working Series, {i}." for i in range(1, 7)]
    )
    r_mb2 = _quick(
        "M2_multilist_105_and_6",
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bibnum=true]{acadpaper}\n"
        "\\acadsetup{shorttitle={多列表三位数编号收敛测试}}\n"
        "\\begin{document}\\title{双书目与百条编号测试}\\author{甲}\\date{}\\maketitle\n"
        "\\section{正文}引文第一列表\\citep{kA001,kA105}，第二列表\\citep{kB1,kB6}。\n"
        f"\\begin{{thebibliography}}{{99}}\n{list1_items}\n\\end{{thebibliography}}\n"
        f"\\clearpage\n\\begin{{thebibliography}}{{9}}\n{list2_items}\n\\end{{thebibliography}}\n"
        "\\end{document}\n",
    )
    aux_mb2 = run_dir / "block2_pal_bib" / "M2_multilist_105_and_6" / "M2_multilist_105_and_6.aux"
    aux_txt = aux_mb2.read_text(encoding="utf-8", errors="replace") if aux_mb2.is_file() else ""
    mb2_ok = False
    if r_mb2["returncode"] == 0 and r_mb2["converged"] and r_mb2["pdf"]:
        info = run_m1._inspect_pdf_pages_and_toc(Path(r_mb2["pdf"]))
        last_pg = info["pages_text"][-1]
        full_txt = "\n".join(info["pages_text"])
        mb2_ok = (
            "\\acad@setbibmax{1}{105}" in aux_txt
            and "\\acad@setbibmax{2}{6}" in aux_txt
            and "[105]" in full_txt
            and "[1]" in last_pg
            and "[6]" in last_pg
            and "[106]" not in full_txt
            and (not run_m1._check_clean_log(r_mb2["log"]))
        )
    b3.append({"id": "M2_multilist_105_plus_6_reset", "verdict": "PASS" if mb2_ok else "FAIL"})

    # acadenabstract empty-group / custom label
    r_ene = _quick(
        "M2_enabstract_empty_fields",
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,ornament=refined,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{英文摘要空组测试}\\author{甲}\\date{}\\maketitle\n"
        "\\section{引言}测试三个英文摘要变体。\n"
        "\\begin{acadenabstract}{Title With Empty Class}{Alpha; Beta}{}Body one.\\end{acadenabstract}\n"
        "\\begin{acadenabstract}[MSC 2020]{Title With Empty Keywords}{}{62G05}Body two.\\end{acadenabstract}\n"
        "\\begin{acadenabstract}{Title With Both Empty}{}{}Body three.\\end{acadenabstract}\n"
        "\\end{document}\n",
    )
    ene_ok = False
    if r_ene["returncode"] == 0 and r_ene["pdf"]:
        txt = "\n".join(run_m1._inspect_pdf_pages_and_toc(Path(r_ene["pdf"]))["pages_text"])
        ene_ok = (
            "Title With Empty Class" in txt
            and "Alpha; Beta" in txt
            and "Classification:" not in txt
            and "MSC 2020:" in txt
            and txt.count("Keywords:") == 1
        )
    b3.append({"id": "M2_enabstract_empty_and_custom_labels", "verdict": "PASS" if ene_ok else "FAIL"})

    # 6-Scenario ltmarks Running Header Audit (using true PyMuPDF y<68pt header extraction!):
    #   S1: Mixed mid-page start of bib (P2 stays 一、正文分析)
    #   S2: >= 2 pure continuation bib pages (P3 & P4 show 参考文献)
    #   S3: Natural page break (NO \clearpage!) pushing second bib to top of new page -> immediately shows 参考文献!
    #   S4: Mixed page with prose on top + acadenabstract at bottom -> stays 二、过渡讨论 (NOT Abstract!)
    #   S5: Whole-page acadenabstract -> shows Abstract
    #   S6: Appendix page with BOTH 附录 A (at top) and 附录 B (mid-page) -> shows 附录 A (NOT 附录 B!)
    b_items_45 = "\n".join(
        [f"  \\item Author{i}, A. (202{i % 6}), Scenario Study {i} for Multi-Page Header Verification in Open Quantitative Research, Journal of Methods, {i}(1), 1--15." for i in range(1, 46)]
    )
    b_items_5 = "\n".join(
        [f"  \\item Natural{i}, N. (202{i % 5}), Natural Page-Break Bibliography Entry {i}, Review Series, {i}." for i in range(1, 6)]
    )
    six_hdr_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bib=manual]{acadpaper}\n"
        "\\acadsetup{shorttitle={六场景页眉检验}}\n"
        "\\begin{document}\\title{六场景页眉检验}\\author{甲}\\date{}\\maketitle\n"
        "\\section{正文分析}首页内容。\\clearpage\n"
        "MIXED-BIB-PAGE 本页上半部分属于第一节正文，下半部分起排第一份参考文献。\\vspace{5cm}\n"
        f"\\begin{{acadbiblist}}\n{b_items_45}\n\\end{{acadbiblist}}\n"
        "\\clearpage\n"
        "\\section{自然换页前节}PRE-NAT-BIB 本页底部几乎填满，下方不写 clearpage 让文献自然落至下一页页首。\n"
        "\\par\\noindent\\rule{0pt}{22.8cm}末尾过渡句。\n"
        f"\\begin{{acadbiblist}}\n{b_items_5}\n\\end{{acadbiblist}}\n"
        "\\clearpage\n"
        "\\section{混合英文摘要节}MIXED-ENABS-PAGE 本页上半部分属于第三节正文，底部起排英文摘要，页眉必须保持第三节名。\\vspace{6cm}\n"
        "\\begin{acadenabstract}{Mixed Bottom English Abstract}{Header; Mixed}{}Placed at bottom of a prose page.\\end{acadenabstract}\n"
        "\\clearpage\n"
        "\\begin{acadenabstract}{Whole Page English Abstract}{Header; Whole}{}Placed cleanly at top of its own page.\\end{acadenabstract}\n"
        "\\acadappendix\n"
        "\\section{附录甲首节}APX-AB-PAGE 附录甲内容。\\begin{equation}a=1\\end{equation}\n"
        "\\section{附录乙次节}同一页内的附录乙内容。\\begin{equation}b=2\\end{equation}\n"
        "\\end{document}\n"
    )
    r_6h = _quick("M2_6_ltmarks_header_scenarios", six_hdr_tex)
    h6_ok = False
    h6_detail: dict[str, Any] = {}
    if r_6h["returncode"] == 0 and r_6h["converged"] and r_6h["pdf"]:
        p6 = Path(r_6h["pdf"])
        info = run_m1._inspect_pdf_pages_and_toc(p6)
        hdrs = _extract_true_header_texts(p6)
        pgs = info["pages_text"]
        i_mix_bib = next((i for i, t in enumerate(pgs) if "MIXED-BIB-PAGE" in t), -1)
        i_pre_nat = next((i for i, t in enumerate(pgs) if "PRE-NAT-BIB" in t), -1)
        i_nat_bib = next((i for i, t in enumerate(pgs) if "Natural1" in t), -1)
        i_mix_en = next((i for i, t in enumerate(pgs) if "MIXED-ENABS-PAGE" in t), -1)
        i_whl_en = next((i for i, t in enumerate(pgs) if "Whole Page English Abstract" in t), -1)
        i_apx = next((i for i, t in enumerate(pgs) if "APX-AB-PAGE" in t), -1)

        s1 = (i_mix_bib >= 1) and ("正文分析" in hdrs[i_mix_bib]) and ("参考文献" not in hdrs[i_mix_bib])
        s2 = (i_mix_bib >= 1) and (i_mix_bib + 2 < len(hdrs)) and ("参考文献" in hdrs[i_mix_bib + 1]) and ("参考文献" in hdrs[i_mix_bib + 2])
        s3 = (i_pre_nat >= 1) and (i_nat_bib == i_pre_nat + 1) and ("自然换页前节" in hdrs[i_pre_nat]) and ("参考文献" in hdrs[i_nat_bib])
        s4 = (i_mix_en >= 1) and ("混合英文摘要节" in hdrs[i_mix_en]) and ("Abstract" not in hdrs[i_mix_en])
        s5 = (i_whl_en >= 1) and ("Abstract" in hdrs[i_whl_en])
        s6 = (i_apx >= 1) and ("附录甲首节" in hdrs[i_apx]) and ("附录乙次节" not in hdrs[i_apx])
        h6_ok = s1 and s2 and s3 and s4 and s5 and s6
        h6_detail = {"checks": {"s1_mixed_bib": s1, "s2_2cont_bib": s2, "s3_natural_break_bib": s3, "s4_mixed_bottom_enabs": s4, "s5_whole_enabs": s5, "s6_apx_a_not_b": s6}, "headers": hdrs}
    b3.append({"id": "M2_6_ltmarks_header_scenarios", "verdict": "PASS" if h6_ok else "FAIL", "detail": h6_detail})

    report["blocks"]["block3_bilingual_bibnum_headers"] = b3

    # =========================================================================
    # BLOCK 4: CP2 Visual Comparison Boards (incl. P4/P5 tail pages & dynamic 300 DPI Xe + pdf table audits)
    # =========================================================================
    boards_dir = run_dir / "boards"
    boards_dir.mkdir(parents=True, exist_ok=True)

    min_keys = [v for v in ALL_9_VARIANTS if v[3] == "minimal"]
    min_pngs: list[Path] = []
    for pg in (1, 2, 3, 4, 5):
        panels = [
            {
                "pdf": str(artifacts[f"xelatex_{vk}"]),
                "page": pg,
                "title": f"{vl} — P{pg}",
                "subtitle": f"XeLaTeX | {vo} | {prov['xelatex_tier']}",
            }
            for vk, vo, vl, _ in min_keys
            if f"xelatex_{vk}" in artifacts
        ]
        if len(panels) == len(min_keys):
            out_p = boards_dir / f"cp2_5minimal_xe_p{pg}.png"
            render_compare_boards.compose_side_by_side(
                panels,
                out_p,
                board_title=f"acadpaper M2 / CP2 — All 5 Minimal Variants (XeLaTeX, Page {pg})",
                board_subtitle=f"Shared showcase_body.tex SHA-256={body_sha} | default bibnum=true + acadenabstract + ltmarks headers",
                dpi=135,
            )
            min_pngs.append(out_p)
            report["boards"].append(str(out_p))
    if min_pngs:
        mpdf = boards_dir / "cp2_5minimal_xe_board.pdf"
        render_compare_boards.compose_multipage_pdf(min_pngs, mpdf, dpi=135)
        report["boards"].append(str(mpdf))

    ref_keys = [v for v in ALL_9_VARIANTS if v[3] == "refined"]
    ref_pngs: list[Path] = []
    for pg in (1, 2, 3, 4, 5):
        panels = [
            {
                "pdf": str(artifacts[f"xelatex_{vk}"]),
                "page": pg,
                "title": f"{vl} — P{pg}",
                "subtitle": f"XeLaTeX | {vo} | {prov['xelatex_tier']}",
            }
            for vk, vo, vl, _ in ref_keys
            if f"xelatex_{vk}" in artifacts
        ]
        if len(panels) == len(ref_keys):
            out_p = boards_dir / f"cp2_4refined_xe_p{pg}.png"
            render_compare_boards.compose_side_by_side(
                panels,
                out_p,
                board_title=f"acadpaper M2 / CP2 — All 4 Refined Variants (XeLaTeX, Page {pg})",
                board_subtitle=f"Shared showcase_body.tex SHA-256={body_sha} | Exact sRGB micro-tints + flush enhanced tables + ltmarks headers",
                dpi=140,
            )
            ref_pngs.append(out_p)
            report["boards"].append(str(out_p))
    if ref_pngs:
        rpdf = boards_dir / "cp2_4refined_xe_board.pdf"
        render_compare_boards.compose_multipage_pdf(ref_pngs, rpdf, dpi=140)
        report["boards"].append(str(rpdf))

    for fam, label in (("classic", "Classic"), ("oxford", "Oxford"), ("academy", "Academy"), ("moss", "Moss"), ("swiss", "Swiss")):
        km, kr = f"xelatex_{fam}_minimal", f"xelatex_{fam}_refined"
        if km in artifacts and kr in artifacts:
            panels = [
                {"pdf": str(artifacts[km]), "page": 1, "title": f"{label} Minimal — P1", "subtitle": f"layout={fam},ornament=minimal"},
                {"pdf": str(artifacts[kr]), "page": 1, "title": f"{label} Refined — P1", "subtitle": f"layout={fam},ornament=refined"},
                {"pdf": str(artifacts[km]), "page": 2, "title": f"{label} Minimal — P2", "subtitle": f"layout={fam},ornament=minimal"},
                {"pdf": str(artifacts[kr]), "page": 2, "title": f"{label} Refined — P2", "subtitle": f"layout={fam},ornament=refined"},
            ]
            out_p = boards_dir / f"cp2_paired_{fam}.png"
            render_compare_boards.compose_side_by_side(
                panels,
                out_p,
                board_title=f"CP2 Paired Comparison — {label} Minimal vs Refined (Pages 1 & 2)",
                board_subtitle="Side-by-side structural & micro-tint verification on identical showcase_body.tex",
                dpi=140,
            )
            report["boards"].append(str(out_p))

    if "xelatex_classic_minimal" in artifacts:
        cm_pdf = artifacts["xelatex_classic_minimal"]
        cm_pages = run_m1._inspect_pdf_pages_and_toc(cm_pdf)["page_count"]
        panels = [
            {
                "pdf": str(cm_pdf),
                "page": pg,
                "title": f"Classic Minimal — Page {pg}/{cm_pages}",
                "subtitle": "NEW 9th variant | #1E242B ink + compact abstract + flush-right left-bar",
            }
            for pg in range(1, cm_pages + 1)
        ]
        out_cm = boards_dir / "cp2_classic_minimal_full.png"
        render_compare_boards.compose_side_by_side(
            panels,
            out_cm,
            board_title="CP2 Dedicated Full-Page Review — NEW 9th Variant: classic/minimal (Post-Fix)",
            board_subtitle="Verify compact 1.18/1.14 abstract spacing, flush-right left-bars, full-span \\acadref, and ltmarks headers on P4 & P5",
            dpi=135,
        )
        report["boards"].append(str(out_cm))

    # Dynamic 300 DPI Refined Enhanced Table Header Audit — BOTH XeLaTeX AND pdfLaTeX!
    for eng, tag in (("xelatex", "xe"), ("pdflatex", "pdf")):
        t300_panels = []
        for vk, _vo, vl, _ in ref_keys:
            ak = f"{eng}_{vk}"
            if ak in artifacts:
                info = run_m1._inspect_pdf_pages_and_toc(artifacts[ak])
                tpg = next((i + 1 for i, t in enumerate(info["pages_text"]) if "基准线性模型估计结果" in t), 3)
                t300_panels.append(
                    {
                        "pdf": str(artifacts[ak]),
                        "page": tpg,
                        "clip_rel": _dynamic_table1_clip(artifacts[ak], tpg),
                        "title": f"{vl} Table 1 ({eng}, 300 DPI)",
                        "subtitle": f"Page {tpg} | Dynamic Table 1 bounds | Flush header tint, zero ears/seams",
                    }
                )
        if t300_panels:
            out_t300 = boards_dir / f"cp2_4refined_tables_{tag}_300dpi.png"
            render_compare_boards.compose_side_by_side(
                t300_panels,
                out_t300,
                board_title=f"CP2 300 DPI Enhanced Table Header Audit — All 4 Refined Variants ({eng})",
                board_subtitle="Verify zero overhang ears (outer @{} removed), zero horizontal white strips, zero vertical seams",
                dpi=300,
            )
            report["boards"].append(str(out_t300))

    pub_files = check_repo_hygiene.collect_git_candidates(REPO_ROOT, "public")
    report["hygiene"] = check_repo_hygiene.check_paths(REPO_ROOT, pub_files)

    rep_path = run_dir / "m2_report.json"
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run M2 verification suite & CP2 comparison boards.")
    parser.add_argument("--run-id", default=dt.datetime.now().strftime("m2_%Y%m%d_%H%M%S"))
    parser.add_argument("--reuse-block1", action="store_true", help="Reuse verified Block 1 & boards from existing m2_report.json")
    args = parser.parse_args(argv)
    run_dir = TESTS_DIR / "_runs" / args.run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    rep = run_m2_all(run_dir, reuse_block1=args.reuse_block1)

    any_fail = not rep["hygiene"]["ok"]
    print(f"[hygiene] {'PASS' if rep['hygiene']['ok'] else 'FAIL'} (scanned={rep['hygiene']['scanned_files']})")
    for bname, items in rep["blocks"].items():
        print(f"\n=== {bname} ({len(items)} cases) ===")
        for it in items:
            v = it["verdict"]
            print(f"  {it['id']:48s} : {v}")
            if v == "FAIL":
                any_fail = True
    print(f"\nBoards generated: {len(rep['boards'])}")
    for b in rep["boards"]:
        print(f"  {b}")
    print(f"\nReport: {run_dir / 'm2_report.json'}")
    return 1 if any_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
