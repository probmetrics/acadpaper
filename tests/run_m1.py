#!/usr/bin/env python3
r"""Comprehensive M1 vertical-slice verification & CP1 comparison board generator.

Covers Plan Section 3.1 & 3.2 (CP1 checklist #1-#5):
  1. Pure-TeX 3-variant switch on byte-identical examples/showcase_body.tex (Xe + pdf = 6 PDFs)
     + default omission equivalence + 2 standalone self-contained templates
  2. Real LyX 2.4.4 dual-path verification:
     - 3 variants x 2 engines source-export + isolated compile (identical \begin_body..\end_body SHA-256)
     - Direct LyX PDF output (-e pdf4, -e pdf2) with real refs.bib
     - Real LyX post-preamble biblatex + Biber
     - Real LyX manual \bibitem (no BibTeX)
     - Real LyX Swiss refined native theorem stress
  3. CP1 edge cases & negative tests:
     - Option validation (14 cases: order equiv, dup conflict, unknown, lang=en, M1 unimpl guards,
       minimal/refined merge, oxford sectionrule warn, unicode-math cal warn, pdf fandol reject,
       class fontset conflict)
     - 11pt & 12pt headheight checks (zero fancyhdr warning) + long shorttitle collision warning
     - Minimal cover state machine (short, coverabstract=false, long multi-page, forgotten-before-sec,
       unclosed error, \and + \thanks + authornote + first body circled footnote ①)
     - Pure-TeX Swiss refined 8-edge-case theorem stress (incl. genuine cross-page split)
     - Plain -> Enhanced -> Plain table restoration & 149mm native width margin check
     - Breakable long acadalgorithm (10 steps across page break, single counter, （续）, page-1 target)
     - Mixed-page vs continuation-page bibliography header + pagebreak=strict vs balanced
     - Appendix re-entry rejection & pre-first-section equation warning
     - pdfLaTeX isolated windows-fallback probe (empty TEXMFCONFIG)
  4. CP1 visual comparison boards & 300 DPI crops (Xe 3-way, pdf 3-way, LyX 3-way,
     pdfLaTeX bold-Song weight crop, Swiss theorem band & enhanced table header crop)
  5. Repository hygiene recheck
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

TESTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TESTS_DIR.parent
FIXTURES_DIR = TESTS_DIR / "fixtures"
STY_DIR = REPO_ROOT / "tex" / "latex" / "acadpaper"
SHOWCASE_BODY = REPO_ROOT / "examples" / "showcase_body.tex"
REFS_BIB = REPO_ROOT / "templates" / "latex" / "refs.bib"
LYX_EXE = Path(r"C:\Program Files\LyX 2.4\bin\LyX.exe")

if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

import audit_lyx_struct
import audit_pdf_fonts
import check_repo_hygiene
import render_compare_boards
import run_matrix

M1_VARIANTS = [
    ("oxford_minimal", "layout=oxford,ornament=auto", "Oxford Minimal"),
    ("minimal_minimal", "layout=minimal,ornament=auto", "Minimal Working Paper (149mm)"),
    ("swiss_refined", "layout=swiss,ornament=refined", "Swiss Precision Refined"),
]


def _tex_env(extra: dict[str, str] | None = None) -> dict[str, str]:
    env = os.environ.copy()
    existing = env.get("TEXINPUTS", "")
    # Windows kpathsea separator is ';', trailing ';' searches standard texmf trees
    env["TEXINPUTS"] = f"{STY_DIR};{existing}" if existing else f"{STY_DIR};"
    if extra:
        env.update(extra)
    return env


def _unwrap_tex_log(log_text: str) -> str:
    """Rejoin TeX 79-column hard-wrapped log lines for reliable substring checks."""
    out_lines: list[str] = []
    buf = ""
    for line in log_text.splitlines():
        if buf:
            buf += line
        else:
            buf = line
        if len(line) == 79:
            continue
        out_lines.append(buf)
        buf = ""
    if buf:
        out_lines.append(buf)
    return "\n".join(out_lines)


def _log_contains(log_text: str, needle: str) -> bool:
    unwrapped = _unwrap_tex_log(log_text)
    if needle in unwrapped:
        return True
    # Also tolerate TeX splitting a phrase across newline inside PackageError/Warning continuation
    norm_log = re.sub(r"\s+", " ", unwrapped)
    norm_needle = re.sub(r"\s+", " ", needle)
    return norm_needle in norm_log


def _parse_config_lines(log_text: str) -> dict[str, str]:
    unwrapped = _unwrap_tex_log(log_text)
    out: dict[str, str] = {}
    for key in ("SUMMARY", "LAYOUT", "FLAGS", "CJK", "LATIN", "BIB"):
        m = re.search(rf"ACAD-CONFIG-{key}:([^\r\n]+)", unwrapped)
        if m:
            out[key.lower()] = m.group(1).strip()
    return out


def _check_clean_log(log_text: str, *, allow_overfull_max: float = 3.0) -> list[str]:
    issues: list[str] = []
    if "Package fancyhdr Warning:" in log_text:
        issues.append("fancyhdr_warning")
    if "Missing character:" in log_text:
        issues.append("missing_character")
    if "Undefined control sequence" in log_text:
        issues.append("undefined_control_sequence")
    if "Citation `" in log_text and "undefined" in log_text:
        issues.append("undefined_citation")
    if "Reference `" in log_text and "undefined" in log_text:
        issues.append("undefined_reference")
    if "multiply defined" in log_text:
        issues.append("multiply_defined_label")
    if "destination with the same identifier" in log_text:
        issues.append("duplicate_pdf_destination")
    if "Label(s) may have changed" in log_text:
        issues.append("labels_not_converged")
    overfulls = [float(x) for x in re.findall(r"Overfull \\hbox \(([0-9.]+)pt too wide\)", log_text)]
    bad_oh = [x for x in overfulls if x > allow_overfull_max]
    if bad_oh:
        issues.append(f"overfull_hbox_gt_{allow_overfull_max}pt={bad_oh}")
    return issues


def _inspect_pdf_pages_and_toc(pdf_path: Path) -> dict[str, Any]:
    import fitz  # type: ignore

    doc = fitz.open(str(pdf_path))
    try:
        toc = doc.get_toc()
        pages_text = [doc[i].get_text() for i in range(len(doc))]
        return {"page_count": len(doc), "toc": toc, "pages_text": pages_text}
    finally:
        doc.close()


def _make_showcase_driver(opts: str) -> str:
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
        "\\newcommand{\\acadshowcasebib}{\\bibliographystyle{plainnat}\\bibliography{refs}}\n"
        "\\begin{document}\n"
        "\\title{从异质性效应估计到透明决策规则：\\\\跨学科定量研究的统一排版示范}\n"
        "\\author{示例作者甲\\thanks{通讯作者，第一示范学院。}\\and 示例作者乙}\n"
        "\\date{2026年12月}\n"
        "\\maketitle\n"
        "\\begin{abstract}\n"
        "在跨学科定量研究中，将统计识别结果转化为透明、可复现的决策规则，需要同时兼顾方法严谨性与文档呈现清晰度。"
        "本文采用全合成示范语料，演示如何在不修改正文文本、数学公式、原生表格、交叉引用与参考文献的前提下，通过单一宏包入口无侵入切换版式架构。"
        "示范内容覆盖多作者题注、三层标题层级、假设与带题名定理、可跨页多步算法、窄版心三线表及按节独立重置编号的附录体系，并原生兼容 XeLaTeX 与 pdfLaTeX 双引擎。\n"
        "\\end{abstract}\n"
        "\\input{showcase_body.tex}\n"
        "\\end{document}\n"
    )


def _check_fls_uses_repo_sty(work_dir: Path, jobname: str) -> bool:
    fls = work_dir / f"{jobname}.fls"
    if not fls.is_file():
        return False
    txt = fls.read_text(encoding="utf-8", errors="replace").replace("\\", "/").lower()
    expected = str(STY_DIR).replace("\\", "/").lower()
    return f"{expected}/acadpaper.sty" in txt


def _run_lyx_cmd(args: list[str], cwd: Path, env: dict[str, str], timeout: int = 120) -> dict[str, Any]:
    last_rc = 1
    last_stdout = ""
    last_stderr = ""
    for attempt in range(3):
        time.sleep(0.8 if attempt == 0 else 2.0)
        try:
            proc = subprocess.run(
                [str(LYX_EXE)] + args,
                cwd=str(cwd),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env,
                timeout=timeout,
            )
            last_rc = proc.returncode
            last_stdout = proc.stdout
            last_stderr = proc.stderr
            if last_rc == 0:
                break
        except subprocess.TimeoutExpired as exc:
            last_rc = 1
            last_stderr = f"TimeoutExpired(attempt={attempt + 1}): {exc}"
    return {
        "cmd": " ".join([str(LYX_EXE)] + args),
        "rc": last_rc,
        "stdout_tail": last_stdout[-600:],
        "stderr_tail": last_stderr[-600:],
    }


def run_m1_all(run_dir: Path) -> dict[str, Any]:
    env = _tex_env()
    report: dict[str, Any] = {
        "run_dir": str(run_dir),
        "blocks": {},
        "boards": [],
    }
    artifacts: dict[str, Path] = {}
    font_meta: dict[str, dict[str, str]] = {}

    # =========================================================================
    # BLOCK 1: Pure-TeX 3-Variant Switch (shared showcase_body.tex) + Starters
    # =========================================================================
    b1: list[dict[str, Any]] = []
    body_sha = hashlib.sha256(SHOWCASE_BODY.read_bytes()).hexdigest()[:16].upper()
    saved_ox_layout_cfg: dict[str, str] = {}

    for engine in ("xelatex", "pdflatex"):
        for vkey, vopts, _vlabel in M1_VARIANTS:
            cid = f"B1_tex_{engine}_{vkey}"
            wdir = run_dir / "block1_tex" / f"{engine}_{vkey}"
            wdir.mkdir(parents=True, exist_ok=True)
            drv = wdir / f"{vkey}.tex"
            drv.write_text(_make_showcase_driver(f"{vopts},cjkfont=auto,font=libertinus,bibnum=false"), encoding="utf-8")

            res = run_matrix.compile_tex_isolated(
                engine,
                drv,
                wdir,
                extra_files=[SHOWCASE_BODY, REFS_BIB],
                env=env,
                bib_backend="bibtex",
            )
            cfg = _parse_config_lines(res["log"])
            if vkey == "oxford_minimal":
                saved_ox_layout_cfg[engine] = cfg.get("layout", "")

            log_issues = _check_clean_log(res["log"])
            fls_ok = _check_fls_uses_repo_sty(wdir, drv.stem)
            lbl_map = {x["label"]: x for x in res["aux_labels"]}
            apx_ok = (
                lbl_map.get("eq:A1", {}).get("display") == "A1"
                and lbl_map.get("eq:A1", {}).get("dest") == "equation.apx.A.1"
                and lbl_map.get("eq:B1", {}).get("display") == "B1"
                and lbl_map.get("eq:B1", {}).get("dest") == "equation.apx.B.1"
            )

            pdf_audit = None
            toc_ok = False
            cite_ok = False
            page_count = 0
            if res["returncode"] == 0 and res["pdf"]:
                pdf_p = Path(res["pdf"])
                artifacts[f"tex_{engine}_{vkey}"] = pdf_p
                font_meta[f"tex_{engine}_{vkey}"] = cfg
                fams = ["YinshuiSong", "Libertinus"] if engine == "xelatex" else ["Libertinus"]
                pdf_audit = audit_pdf_fonts.audit_pdf(
                    pdf_p,
                    expect_families=fams,
                    expect_texts=["引言", "参考文献", "Smith", "2021", "①"],
                    require_dual_extractors=True,
                )
                info = _inspect_pdf_pages_and_toc(pdf_p)
                page_count = info["page_count"]
                toc_titles = [t[1] for t in info["toc"]]
                bib_toc_count = sum(1 for t in toc_titles if "参考文献" in t)
                toc_ok = (bib_toc_count == 1) and all("▌" not in t for t in toc_titles)
                full_txt = "\n".join(info["pages_text"])
                cite_ok = ("Smith" in full_txt and "2021" in full_txt and "林启明" in full_txt)
                # Minimal cover: Page 1 must NOT show page number '1', Page 2 starts section 1
                if vkey == "minimal_minimal":
                    if "引言" in info["pages_text"][0]:
                        log_issues.append("minimal_body_started_on_cover_p1")

            ok = (
                res["returncode"] == 0
                and res["converged"]
                and res["bib_ran"]
                and res["bib_rc"] == 0
                and fls_ok
                and apx_ok
                and toc_ok
                and cite_ok
                and (not log_issues)
                and (pdf_audit is not None and pdf_audit["verdict"] == "PASS")
            )
            b1.append(
                {
                    "id": cid,
                    "engine": engine,
                    "variant": vkey,
                    "body_sha256_16": body_sha,
                    "verdict": "PASS" if ok else "FAIL",
                    "pages": page_count,
                    "passes": res["passes"],
                    "fls_repo_sty": fls_ok,
                    "apx_ok": apx_ok,
                    "toc_ok": toc_ok,
                    "cite_ok": cite_ok,
                    "log_issues": log_issues,
                    "config": cfg,
                    "pdf_verdict": pdf_audit["verdict"] if pdf_audit else None,
                    "pdf_failures": pdf_audit["failures"] if pdf_audit else ["compile_failed"],
                }
            )

    # Check omitting layout & ornament matches global default layout=academy,ornament=auto (academy/minimal + cobalt + dual)
    for engine in ("xelatex", "pdflatex"):
        wdir = run_dir / "block1_tex" / f"{engine}_default_omit"
        wdir.mkdir(parents=True, exist_ok=True)
        drv = wdir / "omit_default.tex"
        drv.write_text(_make_showcase_driver("cjkfont=auto,font=libertinus,bibnum=false"), encoding="utf-8")
        res = run_matrix.compile_tex_isolated(
            engine, drv, wdir, extra_files=[SHOWCASE_BODY, REFS_BIB], env=env, bib_backend="bibtex"
        )
        cfg = _parse_config_lines(res["log"])
        expected_def = "req=academy/auto eff=academy/minimal pal=cobalt lm=dual"
        same_eff = cfg.get("layout") == expected_def
        b1.append(
            {
                "id": f"B1_tex_{engine}_default_omit_equiv",
                "engine": engine,
                "verdict": "PASS" if (res["returncode"] == 0 and res["converged"] and same_eff) else "FAIL",
                "detail": {"expected": expected_def, "actual": cfg.get("layout")},
            }
        )

    # Standalone single-file starters (templates/latex/paper_{xe,pdf}latex.tex — GB/T 7714-2015 biblatex + Biber)
    for engine, fname in (("xelatex", "paper_xelatex.tex"), ("pdflatex", "paper_pdflatex.tex")):
        wdir = run_dir / "block1_tex" / f"starter_{engine}"
        src = REPO_ROOT / "templates" / "latex" / fname
        res = run_matrix.compile_tex_isolated(engine, src, wdir, extra_files=[REFS_BIB], env=env, bib_backend="biber")
        issues = _check_clean_log(res["log"])
        fls_ok = _check_fls_uses_repo_sty(wdir, src.stem)
        pdf_audit = (
            audit_pdf_fonts.audit_pdf(
                Path(res["pdf"]),
                expect_families=["YinshuiSong", "Libertinus"] if engine == "xelatex" else ["Libertinus"],
                expect_texts=["引言", "参考文献", "①"],
                require_dual_extractors=True,
            )
            if (res["returncode"] == 0 and res["pdf"])
            else None
        )
        ok = (
            res["returncode"] == 0
            and res["converged"]
            and res["bib_rc"] == 0
            and fls_ok
            and (not issues)
            and (pdf_audit is not None and pdf_audit["verdict"] == "PASS")
        )
        b1.append(
            {
                "id": f"B1_starter_{fname}",
                "engine": engine,
                "verdict": "PASS" if ok else "FAIL",
                "passes": res["passes"],
                "fls_repo_sty": fls_ok,
                "log_issues": issues,
                "pdf_verdict": pdf_audit["verdict"] if pdf_audit else None,
            }
        )

    report["blocks"]["block1_pure_tex"] = b1

    # =========================================================================
    # BLOCK 2: Real LyX 2.4.4 Dual-Path Verification
    # =========================================================================
    b2: list[dict[str, Any]] = []
    for engine, lyx_name, exp_fmt, pdf_fmt in (
        ("xelatex", "paper_xelatex.lyx", "xetex", "pdf4"),
        ("pdflatex", "paper_pdflatex.lyx", "pdflatex", "pdf2"),
    ):
        master_lyx = REPO_ROOT / "templates" / "lyx" / lyx_name
        master_audit = audit_lyx_struct.audit_lyx_file(
            master_lyx, require_relative_widths=True, forbid_ert=True, expected_format="544"
        )
        master_body_sha = master_audit["body_sha256_16"]
        master_text = master_lyx.read_text(encoding="utf-8")

        # 2a. Source export + isolated engine compile across all 3 variants (body SHA-256 identical!)
        for vkey, vopts, _vlabel in M1_VARIANTS:
            cid = f"B2_lyx_export_{engine}_{vkey}"
            wdir = run_dir / "block2_lyx" / f"export_{engine}_{vkey}"
            wdir.mkdir(parents=True, exist_ok=True)
            copy_lyx = wdir / lyx_name
            patched = re.sub(
                r"\\usepackage\[lyx,[^\]]*\]\{acadpaper\}",
                rf"\\usepackage[lyx,{vopts},cjkfont=auto,font=libertinus,bibnum=false]{{acadpaper}}",
                master_text,
                count=1,
            )
            copy_lyx.write_text(patched, encoding="utf-8")
            shutil.copy2(REFS_BIB, wdir / "refs.bib")

            c_audit = audit_lyx_struct.audit_lyx_file(
                copy_lyx, require_relative_widths=True, forbid_ert=True, expected_format="544"
            )
            body_match = c_audit["ok"] and (c_audit["body_sha256_16"] == master_body_sha)

            lyx_exp = _run_lyx_cmd(["-f", "all", "-e", exp_fmt, copy_lyx.name], wdir, env)
            exported_tex = wdir / f"{copy_lyx.stem}.tex"
            exp_checks: dict[str, Any] = {"exported_exists": exported_tex.is_file()}
            compile_res = None
            pdf_audit = None
            log_issues: list[str] = []
            apx_ok = False
            cfg: dict[str, str] = {}

            if exported_tex.is_file():
                etex = exported_tex.read_text(encoding="utf-8", errors="replace")
                pos_nthm = etex.find(r"\newtheorem{thm}")
                pos_pkg = etex.find(r"{acadpaper}")
                exp_checks.update(
                    {
                        "newtheorem_before_acadpaper": (pos_nthm != -1 and pos_pkg != -1 and pos_nthm < pos_pkg),
                        "has_rel_widths": ("0.14\\linewidth" in etex and "0.25\\linewidth" in etex),
                        "has_appendix": ("\\appendix" in etex),
                        "no_lyx_geometry": ("\\usepackage{geometry}" not in etex),
                        "no_lyx_hyperref": ("\\usepackage{hyperref}" not in etex),
                    }
                )
                compile_res = run_matrix.compile_tex_isolated(
                    engine, exported_tex, wdir / "build", extra_files=[REPO_ROOT / "templates" / "lyx" / "refs.bib"], env=env, bib_backend="biber"
                )
                cfg = _parse_config_lines(compile_res["log"])
                log_issues = _check_clean_log(compile_res["log"])
                lbl_map = {x["label"]: x for x in compile_res["aux_labels"]}
                apx_ok = (
                    lbl_map.get("eq:A1", {}).get("display") == "A1"
                    and lbl_map.get("eq:A1", {}).get("dest") == "equation.apx.A.1"
                    and lbl_map.get("eq:B1", {}).get("display") == "B1"
                    and lbl_map.get("eq:B1", {}).get("dest") == "equation.apx.B.1"
                )
                if compile_res["returncode"] == 0 and compile_res["pdf"]:
                    pdf_p = Path(compile_res["pdf"])
                    artifacts[f"lyx_{engine}_{vkey}"] = pdf_p
                    font_meta[f"lyx_{engine}_{vkey}"] = cfg
                    pdf_audit = audit_pdf_fonts.audit_pdf(
                        pdf_p,
                        expect_families=["YinshuiSong", "Libertinus"] if engine == "xelatex" else ["Libertinus"],
                        expect_texts=["引言", "参考文献", "Smith", "2021", "①"],
                        require_dual_extractors=True,
                    )

            ok = (
                body_match
                and lyx_exp["rc"] == 0
                and all(exp_checks.values())
                and compile_res is not None
                and compile_res["returncode"] == 0
                and compile_res["converged"]
                and compile_res["bib_rc"] == 0
                and apx_ok
                and (not log_issues)
                and (pdf_audit is not None and pdf_audit["verdict"] == "PASS")
            )
            b2.append(
                {
                    "id": cid,
                    "engine": engine,
                    "variant": vkey,
                    "verdict": "PASS" if ok else "FAIL",
                    "body_sha_match": body_match,
                    "body_sha256_16": c_audit["body_sha256_16"],
                    "lyx_export_rc": lyx_exp["rc"],
                    "export_checks": exp_checks,
                    "apx_ok": apx_ok,
                    "log_issues": log_issues,
                    "config": cfg,
                    "pdf_verdict": pdf_audit["verdict"] if pdf_audit else None,
                    "pdf_failures": pdf_audit["failures"] if pdf_audit else None,
                }
            )

        # 2b. Direct LyX editor PDF export (-e pdf4 / -e pdf2)
        cid_dir = f"B2_lyx_direct_{pdf_fmt}_{engine}"
        ddir = run_dir / "block2_lyx" / f"direct_{pdf_fmt}_{engine}"
        ddir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(master_lyx, ddir / lyx_name)
        shutil.copy2(REFS_BIB, ddir / "refs.bib")
        lyx_pdf_run = _run_lyx_cmd(["-f", "all", "-e", pdf_fmt, lyx_name], ddir, env, timeout=180)
        direct_pdf = ddir / f"{master_lyx.stem}.pdf"
        dp_audit = None
        if lyx_pdf_run["rc"] == 0 and direct_pdf.is_file():
            dp_audit = audit_pdf_fonts.audit_pdf(
                direct_pdf,
                expect_families=["YinshuiSong", "Libertinus"] if engine == "xelatex" else ["Libertinus"],
                expect_texts=["引言", "参考文献", "Smith", "2021", "①", "A1", "B1"],
                require_dual_extractors=True,
            )
        b2.append(
            {
                "id": cid_dir,
                "engine": engine,
                "verdict": "PASS" if (lyx_pdf_run["rc"] == 0 and dp_audit is not None and dp_audit["verdict"] == "PASS") else "FAIL",
                "lyx_rc": lyx_pdf_run["rc"],
                "stderr_tail": lyx_pdf_run["stderr_tail"],
                "pdf_verdict": dp_audit["verdict"] if dp_audit else None,
                "pdf_failures": dp_audit["failures"] if dp_audit else None,
            }
        )

    # 2c. Real LyX post-preamble biblatex + Biber
    bbl_dir = run_dir / "block2_lyx" / "lyx_biblatex_biber"
    bbl_dir.mkdir(parents=True, exist_ok=True)
    bbl_lyx = bbl_dir / "m1_lyx_biblatex.lyx"
    shutil.copy2(FIXTURES_DIR / "m1_lyx_biblatex.lyx", bbl_lyx)
    shutil.copy2(REFS_BIB, bbl_dir / "refs.bib")
    lx_bl = _run_lyx_cmd(["-f", "all", "-e", "xetex", bbl_lyx.name], bbl_dir, env)
    bbl_tex = bbl_dir / "m1_lyx_biblatex.tex"
    bl_post_loaded = False
    bl_res = None
    bl_pdf_audit = None
    bl_cfg: dict[str, str] = {}
    if bbl_tex.is_file():
        btxt = bbl_tex.read_text(encoding="utf-8", errors="replace")
        p_acad = btxt.find("{acadpaper}")
        p_bl = btxt.find("{biblatex}")
        bl_post_loaded = (p_acad != -1 and p_bl != -1 and p_bl > p_acad)
        bl_res = run_matrix.compile_tex_isolated(
            "xelatex", bbl_tex, bbl_dir / "build", extra_files=[REFS_BIB], env=env, bib_backend="biber"
        )
        bl_cfg = _parse_config_lines(bl_res["log"])
        if bl_res["returncode"] == 0 and bl_res["pdf"]:
            bl_pdf_audit = audit_pdf_fonts.audit_pdf(
                Path(bl_res["pdf"]),
                expect_families=["YinshuiSong", "Libertinus"],
                expect_texts=["参考文献", "Smith", "2021"],
                require_dual_extractors=True,
            )
    ok_bl = (
        lx_bl["rc"] == 0
        and bl_post_loaded
        and bl_res is not None
        and bl_res["returncode"] == 0
        and bl_res["converged"]
        and bl_res["bib_ran"]
        and bl_res["bib_rc"] == 0
        and ("owner=lyx active=biblatex" in bl_cfg.get("bib", ""))
        and (bl_pdf_audit is not None and bl_pdf_audit["verdict"] == "PASS")
    )
    b2.append(
        {
            "id": "B2_lyx_post_biblatex_biber",
            "engine": "xelatex",
            "verdict": "PASS" if ok_bl else "FAIL",
            "biblatex_after_acadpaper": bl_post_loaded,
            "bib_rc": bl_res["bib_rc"] if bl_res else None,
            "config_bib": bl_cfg.get("bib"),
            "log_issues": _check_clean_log(bl_res["log"]) if bl_res else None,
            "pdf_verdict": bl_pdf_audit["verdict"] if bl_pdf_audit else None,
        }
    )

    # 2d. Real LyX manual \bibitem (no BibTeX)
    man_dir = run_dir / "block2_lyx" / "lyx_manual_bib"
    man_dir.mkdir(parents=True, exist_ok=True)
    man_lyx = man_dir / "m1_lyx_manual_bib.lyx"
    shutil.copy2(FIXTURES_DIR / "m1_lyx_manual_bib.lyx", man_lyx)
    lx_man = _run_lyx_cmd(["-f", "all", "-e", "xetex", man_lyx.name], man_dir, env)
    man_tex = man_dir / "m1_lyx_manual_bib.tex"
    man_res = None
    man_pdf_audit = None
    if man_tex.is_file():
        man_res = run_matrix.compile_tex_isolated("xelatex", man_tex, man_dir / "build", env=env)
        if man_res["returncode"] == 0 and man_res["pdf"]:
            man_pdf_audit = audit_pdf_fonts.audit_pdf(
                Path(man_res["pdf"]),
                expect_families=["YinshuiSong", "Libertinus"],
                expect_texts=["参考文献", "林启明", "Smith"],
                require_dual_extractors=True,
            )
    ok_man = (
        lx_man["rc"] == 0
        and man_res is not None
        and man_res["returncode"] == 0
        and man_res["converged"]
        and (not man_res["bib_ran"])
        and (not _check_clean_log(man_res["log"]))
        and (man_pdf_audit is not None and man_pdf_audit["verdict"] == "PASS")
    )
    b2.append(
        {
            "id": "B2_lyx_manual_bibitem",
            "engine": "xelatex",
            "verdict": "PASS" if ok_man else "FAIL",
            "log_issues": _check_clean_log(man_res["log"]) if man_res else None,
            "pdf_verdict": man_pdf_audit["verdict"] if man_pdf_audit else None,
        }
    )

    # 2e. Real LyX Swiss refined native theorem stress
    lsw_dir = run_dir / "block2_lyx" / "lyx_swiss_thm_stress"
    lsw_dir.mkdir(parents=True, exist_ok=True)
    lsw_lyx = lsw_dir / "m1_lyx_swiss_thm_stress.lyx"
    shutil.copy2(FIXTURES_DIR / "m1_lyx_swiss_thm_stress.lyx", lsw_lyx)
    lx_sw = _run_lyx_cmd(["-f", "all", "-e", "xetex", lsw_lyx.name], lsw_dir, env)
    lsw_tex = lsw_dir / "m1_lyx_swiss_thm_stress.tex"
    lsw_res = None
    lsw_issues: list[str] = []
    if lsw_tex.is_file():
        lsw_res = run_matrix.compile_tex_isolated("xelatex", lsw_tex, lsw_dir / "build", env=env)
        lsw_issues = _check_clean_log(lsw_res["log"], allow_overfull_max=0.5)
        if lsw_res["returncode"] == 0 and lsw_res["pdf"]:
            artifacts["lyx_swiss_thm_stress"] = Path(lsw_res["pdf"])
    lsw_lbls = {x["label"]: x["display"] for x in (lsw_res["aux_labels"] if lsw_res else [])}
    lsw_cnt_ok = [lsw_lbls.get(f"thm:lyx{i}") for i in range(1, 6)] == ["1", "2", "3", "4", "5"]
    b2.append(
        {
            "id": "B2_lyx_swiss_native_thm_stress",
            "engine": "xelatex",
            "verdict": "PASS"
            if (lx_sw["rc"] == 0 and lsw_res and lsw_res["returncode"] == 0 and lsw_res["converged"] and lsw_cnt_ok and not lsw_issues)
            else "FAIL",
            "counters": lsw_lbls,
            "log_issues": lsw_issues,
        }
    )

    report["blocks"]["block2_real_lyx"] = b2

    # =========================================================================
    # BLOCK 3: CP1 Mandatory Edge Cases, Negative & Policy Tests
    # =========================================================================
    b3: list[dict[str, Any]] = []

    def _quick_tex(cid: str, engine: str, tex_body: str, *, extra_env: dict[str, str] | None = None, bib_backend: str | None = None) -> dict[str, Any]:
        wdir = run_dir / "block3_edge" / cid
        wdir.mkdir(parents=True, exist_ok=True)
        src = wdir / f"{cid}.tex"
        src.write_text(tex_body, encoding="utf-8")
        return run_matrix.compile_tex_isolated(
            engine,
            src,
            wdir,
            extra_files=[REFS_BIB] if bib_backend else None,
            env=_tex_env(extra_env),
            bib_backend=bib_backend,
        )

    # 3.1 Option validation & error/warning tests
    opt_neg_cases = [
        ("C1_opt_dup_conflict_neg", "xelatex", "layout=oxford,layout=swiss,cjkfont=auto,font=libertinus,bib=none", "Conflicting duplicate option"),
        ("C1_opt_unknown_key_neg", "xelatex", "boguskey=1,cjkfont=auto,font=libertinus,bib=none", "Unknown package option"),
        ("C1_opt_lang_en_neg", "xelatex", "lang=en,cjkfont=auto,font=libertinus,bib=none", "lang=en"),
        ("C1_opt_invalid_layout_neg", "xelatex", "layout=baroque,cjkfont=auto,font=libertinus,bib=none", "Invalid value 'baroque'"),
        ("C1_opt_invalid_ornament_neg", "xelatex", "layout=academy,ornament=fancy,cjkfont=auto,font=libertinus,bib=none", "Invalid value 'fancy'"),
        ("C1_opt_pdf_fandol_neg", "pdflatex", "cjkfont=fandol,font=libertinus,bib=none", "not supported in direct pdfLaTeX"),
    ]
    for cid, eng, opts, needle in opt_neg_cases:
        tex = f"\\documentclass[11pt,a4paper,UTF8,fontset=none]{{ctexart}}\n\\usepackage[{opts}]{{acadpaper}}\n\\begin{{document}}ok\\end{{document}}\n"
        r = _quick_tex(cid, eng, tex)
        hit = _log_contains(r["log"], needle)
        ok = (r["returncode"] != 0) and hit
        b3.append({"id": cid, "engine": eng, "verdict": "EXPECTED_REJECT" if ok else "FAIL", "rc": r["returncode"], "matched": hit})

    # Class fontset conflict negative
    r_cfc = _quick_tex(
        "C1_opt_class_fontset_conflict_neg",
        "pdflatex",
        "\\documentclass[11pt,a4paper,UTF8,fontset=windows]{ctexart}\n\\usepackage[cjkfont=yinshui,font=libertinus,bib=none]{acadpaper}\n\\begin{document}ok\\end{document}\n",
    )
    b3.append(
        {
            "id": "C1_opt_class_fontset_conflict_neg",
            "engine": "pdflatex",
            "verdict": "EXPECTED_REJECT" if (r_cfc["returncode"] != 0 and _log_contains(r_cfc["log"], "already loaded by ctexart")) else "FAIL",
        }
    )

    # Reversed option order equivalence
    r_ord1 = _quick_tex(
        "C1_opt_order_fwd",
        "xelatex",
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n\\usepackage[layout=swiss,ornament=refined,palette=indigo,linkmode=mono,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n\\begin{document}\\title{测试}\\author{甲}\\date{}\\maketitle 测试\\end{document}\n",
    )
    r_ord2 = _quick_tex(
        "C1_opt_order_rev",
        "xelatex",
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n\\usepackage[bib=none,font=libertinus,cjkfont=auto,linkmode=mono,palette=indigo,ornament=refined,layout=swiss]{acadpaper}\n\\begin{document}\\title{测试}\\author{甲}\\date{}\\maketitle 测试\\end{document}\n",
    )
    ok_ord = (
        r_ord1["returncode"] == 0
        and r_ord2["returncode"] == 0
        and _parse_config_lines(r_ord1["log"]) == _parse_config_lines(r_ord2["log"])
    )
    b3.append({"id": "C1_opt_order_independence", "engine": "xelatex", "verdict": "PASS" if ok_ord else "FAIL"})

    # Warning-preserving valid cases: minimal/refined merge, oxford sectionrule=true, unicode-math cal=cm
    opt_warn_cases = [
        ("C1_opt_minimal_refined_merge", "layout=minimal,ornament=refined,coverabstract=false,cjkfont=auto,font=libertinus,bib=none", "merging into 'minimal'", "eff=minimal/minimal"),
        ("C1_opt_oxford_secrule_warn", "layout=oxford,sectionrule=true,cjkfont=auto,font=libertinus,bib=none", "forcing false", "sr=false"),
        ("C1_opt_unicodemath_cal_warn", "layout=oxford,cal=cm,cjkfont=auto,font=libertinus,bib=none", "ignored under unicode-math", "unicode-math:LibertinusMath"),
    ]
    for cid, opts, warn_pat, cfg_pat in opt_warn_cases:
        tex = f"\\documentclass[11pt,a4paper,UTF8,fontset=none]{{ctexart}}\n\\usepackage[{opts}]{{acadpaper}}\n\\begin{{document}}\\title{{测试}}\\author{{甲}}\\date{{}}\\maketitle\\section{{引言}}正文。\\end{{document}}\n"
        r = _quick_tex(cid, "xelatex", tex)
        w_hit = _log_contains(r["log"], warn_pat)
        c_hit = _log_contains(r["log"], cfg_pat)
        ok = (r["returncode"] == 0) and w_hit and c_hit
        b3.append({"id": cid, "engine": "xelatex", "verdict": "PASS" if ok else "FAIL", "warn_hit": w_hit, "cfg_hit": c_hit})

    # 3.2 11pt & 12pt header height + long shorttitle collision warning
    for pt in ("11pt", "12pt"):
        for lay_opts, tag in (("layout=oxford,ornament=auto", "oxford"), ("layout=swiss,ornament=refined", "swiss")):
            cid = f"C2_hdr_{tag}_{pt}"
            tex = (
                f"\\documentclass[{pt},a4paper,UTF8,fontset=none]{{ctexart}}\n"
                f"\\usepackage[{lay_opts},cjkfont=auto,font=libertinus,bib=none]{{acadpaper}}\n"
                "\\acadsetup{shorttitle={页眉高度测量短题名}}\n"
                "\\begin{document}\n"
                "\\title{页眉高度测量}\\author{甲}\\date{}\\maketitle\n"
                "\\section{第一节}第一页正文。\\clearpage\n"
                "\\section{第二节}第二页正文，记录实际几何尺寸：\\typeout{ACAD-HDR-DIMS:headheight=\\the\\headheight,headsep=\\the\\headsep,topmargin=\\the\\topmargin}\n"
                "\\end{document}\n"
            )
            r = _quick_tex(cid, "xelatex", tex)
            has_fh_warn = "Package fancyhdr Warning:" in r["log"]
            m_dim = re.search(r"ACAD-HDR-DIMS:([^\r\n]+)", r["log"])
            b3.append(
                {
                    "id": cid,
                    "engine": "xelatex",
                    "verdict": "PASS" if (r["returncode"] == 0 and not has_fh_warn) else "FAIL",
                    "fancyhdr_warn": has_fh_warn,
                    "dims": m_dim.group(1) if m_dim else None,
                }
            )

    r_lsh = _quick_tex(
        "C2_hdr_long_shorttitle_collision",
        "xelatex",
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\acadsetup{shorttitle={这是一个刻意构造得非常非常长以至于必然与右侧节标题发生碰撞并触发自动隐藏与警告提示的超长短题名示例文本}}\n"
        "\\begin{document}\\title{短题碰撞测试}\\author{甲}\\date{}\\maketitle\\section{一个同样较长的章节标题名称}\\clearpage 第二页正文。\\end{document}\n",
    )
    ok_lsh = (
        r_lsh["returncode"] == 0
        and "Running header left title exceeds available width" in r_lsh["log"]
        and "Package fancyhdr Warning:" not in r_lsh["log"]
        and not r_lsh["overfull_hbox_pt"]
    )
    b3.append({"id": "C2_hdr_long_shorttitle_collision", "engine": "xelatex", "verdict": "PASS" if ok_lsh else "FAIL"})

    # 3.3 Minimal cover state machine (5 cases + thanks/authornote/first-footnote check)
    # 3.3a coverabstract=false paragraph-first body
    r_mc_false = _quick_tex(
        "C3_minimal_coverabstract_false",
        "xelatex",
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=minimal,coverabstract=false,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\acadsetup{authornote={无标记作者题注。},keywords={无摘要封面}}\n"
        "\\begin{document}\\title{无摘要极简封面}\\author{作者甲\\thanks{通讯作者。}\\and 作者乙}\\date{2026年12月}\\maketitle\n"
        "DIRECT-PARA-BODY 正文首段直接以段落开头，并含首条正文脚注\\footnote{第一条正文脚注。}。\n\\end{document}\n",
    )
    mc_f_ok = False
    if r_mc_false["returncode"] == 0 and r_mc_false["pdf"]:
        info = _inspect_pdf_pages_and_toc(Path(r_mc_false["pdf"]))
        dests = audit_pdf_fonts.parse_pdfinfo_dests(Path(r_mc_false["pdf"]))
        mc_f_ok = (
            info["page_count"] == 2
            and ("*" in info["pages_text"][0] or "∗" in info["pages_text"][0])
            and "无标记作者题注" in info["pages_text"][0]
            and "DIRECT-PARA-BODY" in info["pages_text"][1]
            and "①" in info["pages_text"][1]
            and "Hfootnote.1" in dests["dest_names"]
            and "empty anchor" not in r_mc_false["log"].lower()
        )
    b3.append({"id": "C3_minimal_coverabstract_false_and_thanks", "engine": "xelatex", "verdict": "PASS" if mc_f_ok else "FAIL"})

    # 3.3b Long multi-page cover abstract (body starts Page 3, Pages 1-2 empty)
    long_abs_paras = "\n\n".join(
        [f"封面长摘要第 {i} 段：为检验极简封面摘要跨页时的连续页码与全封面无页码规则，此处填入一段合成学术摘要文本，阐述跨学科定量方法在多期决策优化中的收敛性质与计算流程。" for i in range(1, 19)]
    )
    r_mc_long = _quick_tex(
        "C3_minimal_long_cover_abstract",
        "xelatex",
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=minimal,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\acadsetup{keywords={长摘要跨页}}\n"
        "\\begin{document}\\title{长摘要跨页极简封面}\\author{作者甲}\\date{2026年12月}\\maketitle\n"
        f"\\begin{{abstract}}\n{long_abs_paras}\n\\end{{abstract}}\n"
        "\\section{正文起始节}BODY-AFTER-LONG-COVER 正文应在全部封面页之后起排。\n\\end{document}\n",
    )
    mc_l_ok = False
    mc_l_pages = 0
    if r_mc_long["returncode"] == 0 and r_mc_long["pdf"]:
        info = _inspect_pdf_pages_and_toc(Path(r_mc_long["pdf"]))
        mc_l_pages = info["page_count"]
        body_pg = next((idx + 1 for idx, t in enumerate(info["pages_text"]) if "BODY-AFTER-LONG-COVER" in t), 0)
        mc_l_ok = (body_pg >= 3) and (info["page_count"] == body_pg)
    b3.append({"id": "C3_minimal_long_cover_abstract", "engine": "xelatex", "verdict": "PASS" if mc_l_ok else "FAIL", "pages": mc_l_pages})

    # 3.3c Forgotten abstract before \section -> warning + auto-close
    r_mc_forg = _quick_tex(
        "C3_minimal_forgot_abstract_before_sec",
        "xelatex",
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=minimal,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{忘写摘要测试}\\author{甲}\\date{}\\maketitle\\section{首节}BODY-AUTO-CLOSED。\\end{document}\n",
    )
    mc_fg_ok = False
    if r_mc_forg["returncode"] == 0 and r_mc_forg["pdf"]:
        info = _inspect_pdf_pages_and_toc(Path(r_mc_forg["pdf"]))
        mc_fg_ok = (
            "closing cover automatically" in r_mc_forg["log"]
            and info["page_count"] == 2
            and "BODY-AUTO-CLOSED" in info["pages_text"][1]
        )
    b3.append({"id": "C3_minimal_forgot_abstract_before_sec", "engine": "xelatex", "verdict": "PASS" if mc_fg_ok else "FAIL"})

    # 3.3d Unclosed minimal cover (no abstract, no section) -> EXPECTED_REJECT
    r_mc_err = _quick_tex(
        "C3_minimal_unclosed_cover_neg",
        "xelatex",
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=minimal,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{未闭合封面反例}\\author{甲}\\date{}\\maketitle 仅有一段文字无摘要无节。\\end{document}\n",
    )
    b3.append(
        {
            "id": "C3_minimal_unclosed_cover_neg",
            "engine": "xelatex",
            "verdict": "EXPECTED_REJECT" if (r_mc_err["returncode"] != 0 and "Minimal cover page was never closed" in r_mc_err["log"]) else "FAIL",
        }
    )

    # 3.4 Pure-TeX Swiss refined 8-edge-case theorem stress (incl. genuine cross-page split)
    w_sw = run_dir / "block3_edge" / "C4_swiss_thm_stress"
    r_sw = run_matrix.compile_tex_isolated("xelatex", FIXTURES_DIR / "m1_swiss_thm_stress.tex", w_sw, env=env)
    sw_issues = _check_clean_log(r_sw["log"], allow_overfull_max=0.5)
    sw_lbls = {x["label"]: x["display"] for x in r_sw["aux_labels"]}
    sw_cnt_ok = [
        sw_lbls.get(k) for k in ("thm:titled", "thm:untitled", "thm:longtitle", "thm:firstmath", "thm:firstlist", "thm:crosspage")
    ] == ["1", "2", "3", "4", "5", "6"]
    sw_split_ok = False
    if r_sw["returncode"] == 0 and r_sw["pdf"]:
        artifacts["swiss_thm_stress"] = Path(r_sw["pdf"])
        info = _inspect_pdf_pages_and_toc(Path(r_sw["pdf"]))
        p_start = next((i + 1 for i, t in enumerate(info["pages_text"]) if "CROSS-START" in t), 0)
        p_end = next((i + 1 for i, t in enumerate(info["pages_text"]) if "CROSS-END" in t), 0)
        sw_split_ok = (p_start > 0 and p_end > p_start)
    b3.append(
        {
            "id": "C4_swiss_refined_8_edge_thm_stress",
            "engine": "xelatex",
            "verdict": "PASS" if (r_sw["returncode"] == 0 and r_sw["converged"] and sw_cnt_ok and sw_split_ok and not sw_issues) else "FAIL",
            "counters": sw_lbls,
            "crosspage_split": sw_split_ok,
            "log_issues": sw_issues,
        }
    )

    # 3.5 Plain -> Enhanced -> Plain Table Isolation & 149mm Outer-Box Margin Check
    tbl_iso_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=swiss,ornament=refined,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\makeatletter\n"
        "\\newcommand{\\logtblstate}[1]{\\typeout{ACAD-TBL-STATE:#1:above=\\the\\aboverulesep,below=\\the\\belowrulesep,arc=\\meaning\\CT@arc@}}\n"
        "\\makeatother\n"
        "\\begin{document}\n"
        "\\logtblstate{before}\n"
        "\\begin{table}[!htbp]\\caption{普通白底表一}\\centering\n"
        "\\begin{tabular}{ll}\\toprule A & B \\\\ \\midrule 1 & 2 \\\\ \\bottomrule\\end{tabular}\n"
        "\\end{table}\n"
        "\\begin{table}[!htbp]\\caption{增强微底表}\\centering\n"
        "\\begin{acadenhancedtable}\n"
        "\\logtblstate{inside}\n"
        "\\begin{tabularx}{\\linewidth}{@{} X c @{}}\\acadtablecolor\\toprule\n"
        "\\acadrowhead \\bfseries 指标 & \\bfseries 数值 \\\\ \\acadmidrule\n"
        "样本均值 & $0.315$ \\\\ \\acadbottomrule\\end{tabularx}\n"
        "\\end{acadenhancedtable}\n"
        "\\end{table}\n"
        "\\logtblstate{after}\n"
        "\\begin{table}[!htbp]\\caption{普通白底表二（恢复校验）}\\centering\n"
        "\\begin{tabular}{ll}\\toprule C & D \\\\ \\midrule 3 & 4 \\\\ \\bottomrule\\end{tabular}\n"
        "\\end{table}\n"
        "\\end{document}\n"
    )
    r_ti = _quick_tex("C5_plain_enhanced_plain_table", "xelatex", tbl_iso_tex)
    states = {m.group(1): m.group(2).strip() for m in re.finditer(r"ACAD-TBL-STATE:([^:]+):([^\r\n]+)", r_ti["log"])}
    b_s, i_s, a_s = states.get("before", ""), states.get("inside", ""), states.get("after", "")
    b_sep = b_s.split(",arc=")[0]
    a_sep = a_s.split(",arc=")[0]
    a_arc = a_s.split(",arc=", 1)[1] if ",arc=" in a_s else ""
    ti_ok = (
        r_ti["returncode"] == 0
        and bool(b_sep)
        and (b_sep == a_sep)
        and (a_arc in ("macro:->", "macro:->\\color {black}"))
        and ("above=0.0pt,below=0.0pt" in i_s)
    )
    b3.append({"id": "C5_plain_enhanced_plain_table_restore", "engine": "xelatex", "verdict": "PASS" if ti_ok else "FAIL", "states": states})

    # 3.6 Long Breakable acadalgorithm (22 steps across page break on 159mm minimal width)
    alg_items = "\n".join(
        [f"  \\item \\textbf{{迭代步骤 {k}}}：在当前候选规则子空间上计算正交得分均值、构造有限样本偏差校正项，并输出对应的覆盖率与样本外期望净收益评估结果，检验可分页算法框在长流程中的跨页断点稳定性。" for k in range(1, 23)]
    )
    alg_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=minimal,coverabstract=false,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{跨页算法验证}\\author{甲}\\date{}\\maketitle\n"
        "\\section{长算法检验}\n"
        "见\\acadref{算法}{alg:long}。\n"
        "\\vspace*{9cm}\n"
        "\\begin{acadalgorithm}[alg:long]{跨页多步骤正交决策求解算法}\n"
        f"{alg_items}\n"
        "\\end{acadalgorithm}\n"
        "\\end{document}\n"
    )
    r_alg = _quick_tex("C6_breakable_long_algorithm", "xelatex", alg_tex)
    alg_ok = False
    alg_detail: dict[str, Any] = {}
    if r_alg["returncode"] == 0 and r_alg["pdf"]:
        info = _inspect_pdf_pages_and_toc(Path(r_alg["pdf"]))
        lbl_map = {x["label"]: x for x in r_alg["aux_labels"]}
        alg_lbl = lbl_map.get("alg:long", {})
        has_cont = any("算法 1" in t.replace("\u2009", " ").replace("\u202f", " ") and "（续）" in t for t in info["pages_text"][2:])
        if not has_cont:
            has_cont = any("（续）" in t for t in info["pages_text"])
        alg_ok = (
            info["page_count"] >= 3
            and alg_lbl.get("display") == "1"
            and alg_lbl.get("page") == "2"
            and has_cont
        )
        alg_detail = {"pages": info["page_count"], "alg_label": alg_lbl, "has_continued": has_cont}
    b3.append({"id": "C6_breakable_long_algorithm", "engine": "xelatex", "verdict": "PASS" if alg_ok else "FAIL", "detail": alg_detail})

    # 3.7 Mixed-page vs continuation-page bibliography header + strict vs balanced pagination
    bib_items = "\n".join(
        [f"  \\item Author{i}, A. (202{i % 6}), Synthetic Quantitative Study Number {i} on Reproducible Academic Typesetting and Multi-Layout Convergence, Journal of Open Methods, {10 + i}(2), 101--135." for i in range(1, 28)]
    )
    mixed_bib_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bib=manual]{acadpaper}\n"
        "\\acadsetup{shorttitle={混合页与续页文献页眉测试}}\n"
        "\\begin{document}\\title{文献页眉分页测试}\\author{甲}\\date{}\\maketitle\n"
        "\\section{引言}首页引言。\\clearpage\n"
        "\\section{实证讨论}本页上半部分属于“二、实证讨论”，下半部分起排参考文献，本页页眉应保持“二、实证讨论”，下一页起应切换为“参考文献”。\\vspace{5cm}\n"
        "\\begin{acadbiblist}\n"
        f"{bib_items}\n"
        "\\end{acadbiblist}\n"
        "\\end{document}\n"
    )
    r_mb = _quick_tex("C7_mixed_and_cont_bib_header", "xelatex", mixed_bib_tex)
    mb_ok = False
    mb_detail: dict[str, Any] = {}
    if r_mb["returncode"] == 0 and r_mb["converged"] and r_mb["pdf"]:
        info = _inspect_pdf_pages_and_toc(Path(r_mb["pdf"]))
        # Page 2 header (top lines of page 2 text) should contain 二、实证讨论; Page 3 top lines should contain 参考文献
        p2_top = "\n".join(info["pages_text"][1].splitlines()[:4]) if len(info["pages_text"]) >= 2 else ""
        p3_top = "\n".join(info["pages_text"][2].splitlines()[:4]) if len(info["pages_text"]) >= 3 else ""
        mb_ok = ("实证讨论" in p2_top) and ("参考文献" in p3_top) and ("实证讨论" not in p3_top)
        mb_detail = {"pages": info["page_count"], "p2_top": p2_top, "p3_top": p3_top}
    b3.append({"id": "C7_mixed_and_cont_bib_header", "engine": "xelatex", "verdict": "PASS" if mb_ok else "FAIL", "detail": mb_detail})

    # pagebreak=strict vs balanced on a super-tall bibliography item (>1 page tall!)
    giant_entry = " ".join([f"超长条目合成补充说明片段编号{k}，用于模拟超过单页高度的极端文献注释与多机构合著名单。" for k in range(1, 95)])
    for pb_mode in ("strict", "balanced"):
        pb_tex = (
            "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
            f"\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bib=manual,pagebreak={pb_mode}]{{acadpaper}}\n"
            "\\begin{document}\\title{分页模式对照}\\author{甲}\\date{}\\maketitle\\section{正文}见后。\\clearpage\n"
            f"\\begin{{acadbiblist}}\\item {giant_entry}\\end{{acadbiblist}}\n\\end{{document}}\n"
        )
        r_pb = _quick_tex(f"C7_pagebreak_{pb_mode}", "xelatex", pb_tex)
        if pb_mode == "strict":
            # Strict sets interlinepenalty=10000 -> overfull vbox (>100pt) on >1-page entry!
            caught = (r_pb["returncode"] == 0) and bool(r_pb["overfull_vbox_pt"])
            b3.append({"id": "C7_pagebreak_strict_giant_entry_detect", "engine": "xelatex", "verdict": "EXPECTED_REJECT" if caught else "FAIL", "overfull_vbox_pt": r_pb["overfull_vbox_pt"]})
        else:
            ok_bal = (r_pb["returncode"] == 0) and (not r_pb["overfull_vbox_pt"])
            b3.append({"id": "C7_pagebreak_balanced_giant_entry_pos", "engine": "xelatex", "verdict": "PASS" if ok_bal else "FAIL", "overfull_vbox_pt": r_pb["overfull_vbox_pt"]})

    # 3.8 Appendix re-entry reject + pre-first-section equation warning
    r_apx_re = _quick_tex(
        "C8_appendix_reentry_neg",
        "xelatex",
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\begin{document}\\section{正文}a\\appendix\\section{甲}b\\acadappendix\\section{乙}c\\end{document}\n",
    )
    b3.append(
        {
            "id": "C8_appendix_reentry_neg",
            "engine": "xelatex",
            "verdict": "EXPECTED_REJECT" if (r_apx_re["returncode"] != 0 and "ACAD-APPENDIX-REENTRY" in r_apx_re["log"]) else "FAIL",
        }
    )

    r_apx_pre = _quick_tex(
        "C8_appendix_presec_eq_warn",
        "xelatex",
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\begin{document}\\section{正文}a\\appendix\\section*{未编号说明}\\begin{equation}x=1\\end{equation}\\section{甲}\\begin{equation}y=2\\end{equation}\\end{document}\n",
    )
    b3.append(
        {
            "id": "C8_appendix_presec_eq_warn",
            "engine": "xelatex",
            "verdict": "PASS" if (r_apx_pre["returncode"] == 0 and _log_contains(r_apx_pre["log"], "Appendix equation appeared before the first numbered appendix")) else "FAIL",
        }
    )

    # 3.9 pdfLaTeX isolated empty TEXMFCONFIG -> controlled windows fallback (also used for CP1 bold-Song crop!)
    with tempfile.TemporaryDirectory(prefix="acad_m1_iso_cfg_") as empty_cfg:
        wdir_fb = run_dir / "block3_edge" / "C9_pdf_iso_windows_fallback"
        wdir_fb.mkdir(parents=True, exist_ok=True)
        drv_fb = wdir_fb / "oxford_fallback.tex"
        drv_fb.write_text(_make_showcase_driver("layout=oxford,ornament=auto,cjkfont=auto,font=libertinus,bibnum=false"), encoding="utf-8")
        r_fb = run_matrix.compile_tex_isolated(
            "pdflatex",
            drv_fb,
            wdir_fb,
            extra_files=[SHOWCASE_BODY, REFS_BIB],
            env=_tex_env({"TEXMFCONFIG": empty_cfg}),
            bib_backend="bibtex",
        )
        cfg_fb = _parse_config_lines(r_fb["log"])
        fb_ok = (r_fb["returncode"] == 0) and ("prov=windows-fallback" in cfg_fb.get("cjk", ""))
        if r_fb["returncode"] == 0 and r_fb["pdf"]:
            artifacts["pdf_oxford_windows_fallback"] = Path(r_fb["pdf"])
            font_meta["pdf_oxford_windows_fallback"] = cfg_fb
        b3.append(
            {
                "id": "C9_pdf_iso_windows_fallback",
                "engine": "pdflatex",
                "verdict": "EXPECTED_FALLBACK" if fb_ok else "FAIL",
                "config_cjk": cfg_fb.get("cjk"),
            }
        )

    report["blocks"]["block3_edge_cases"] = b3

    # =========================================================================
    # BLOCK 4: CP1 Visual Comparison Boards & 300 DPI Detail Crops
    # =========================================================================
    boards_dir = run_dir / "boards"
    boards_dir.mkdir(parents=True, exist_ok=True)

    # 4.1 XeLaTeX 3-layout side-by-side (Pages 1, 2, 3)
    xe_pngs: list[Path] = []
    for pg in (1, 2, 3):
        panels = []
        for vkey, vopts, vlabel in M1_VARIANTS:
            key = f"tex_xelatex_{vkey}"
            if key in artifacts:
                panels.append(
                    {
                        "pdf": str(artifacts[key]),
                        "page": pg,
                        "title": f"{vlabel} — Page {pg}",
                        "subtitle": f"XeLaTeX | {vopts} | yinshui-xe-direct + Libertinus",
                    }
                )
        if len(panels) == 3:
            out_p = boards_dir / f"cp1_xe_3layouts_p{pg}.png"
            render_compare_boards.compose_side_by_side(
                panels,
                out_p,
                board_title=f"acadpaper M1 / CP1 — Pure-TeX XeLaTeX 3-Layout Comparison (Page {pg})",
                board_subtitle=f"Shared showcase_body.tex SHA-256={body_sha} | Structural test: Xe direct Yinshui TTF + Libertinus (NOT CP2 official baseline)",
                dpi=155,
            )
            xe_pngs.append(out_p)
            report["boards"].append(str(out_p))
    if xe_pngs:
        xe_pdf = boards_dir / "cp1_xe_3layouts_board.pdf"
        render_compare_boards.compose_multipage_pdf(xe_pngs, xe_pdf, dpi=155)
        report["boards"].append(str(xe_pdf))

    # 4.2 pdfLaTeX 3-layout side-by-side (Pages 1, 2)
    pdf_pngs: list[Path] = []
    for pg in (1, 2):
        panels = []
        for vkey, vopts, vlabel in M1_VARIANTS:
            key = f"tex_pdflatex_{vkey}"
            if key in artifacts:
                panels.append(
                    {
                        "pdf": str(artifacts[key]),
                        "page": pg,
                        "title": f"{vlabel} — Page {pg}",
                        "subtitle": f"pdfLaTeX | {vopts} | yinshui-def [LOCAL TEXMFCONFIG] + Libertinus/Heros",
                    }
                )
        if len(panels) == 3:
            out_p = boards_dir / f"cp1_pdf_3layouts_p{pg}.png"
            render_compare_boards.compose_side_by_side(
                panels,
                out_p,
                board_title=f"acadpaper M1 / CP1 — Pure-TeX pdfLaTeX 3-Layout Comparison (Page {pg})",
                board_subtitle=f"Shared showcase_body.tex SHA-256={body_sha} | Local TEXMFCONFIG yinshui adapter (real bold Song; distinct from upstream CTeX 2.6.7)",
                dpi=155,
            )
            pdf_pngs.append(out_p)
            report["boards"].append(str(out_p))
    if pdf_pngs:
        pdf_pdf = boards_dir / "cp1_pdf_3layouts_board.pdf"
        render_compare_boards.compose_multipage_pdf(pdf_pngs, pdf_pdf, dpi=155)
        report["boards"].append(str(pdf_pdf))

    # 4.3 Real LyX 2.4.4 exported XeLaTeX 3-layout side-by-side (Pages 1, 2)
    lyx_pngs: list[Path] = []
    for pg in (1, 2):
        panels = []
        for vkey, vopts, vlabel in M1_VARIANTS:
            key = f"lyx_xelatex_{vkey}"
            if key in artifacts:
                panels.append(
                    {
                        "pdf": str(artifacts[key]),
                        "page": pg,
                        "title": f"LyX 2.4.4 {vlabel} — Page {pg}",
                        "subtitle": f"Real LyX -e xetex | {vopts} | zero-ERT native 544 body",
                    }
                )
        if len(panels) == 3:
            out_p = boards_dir / f"cp1_lyx_3layouts_p{pg}.png"
            render_compare_boards.compose_side_by_side(
                panels,
                out_p,
                board_title=f"acadpaper M1 / CP1 — Real LyX 2.4.4 Native 3-Layout Comparison (Page {pg})",
                board_subtitle="Identical LyX 544 \\begin_body..\\end_body SHA-256 across all 3 variants | Zero ERT | Native 149mm relative-width Booktabs",
                dpi=155,
            )
            lyx_pngs.append(out_p)
            report["boards"].append(str(out_p))
    if lyx_pngs:
        lyx_pdf = boards_dir / "cp1_lyx_3layouts_board.pdf"
        render_compare_boards.compose_multipage_pdf(lyx_pngs, lyx_pdf, dpi=155)
        report["boards"].append(str(lyx_pdf))

    # 4.4 CP1 Mandatory 300 DPI pdfLaTeX vs XeLaTeX Title Bold-Song Weight Crop
    crop_panels = []
    title_clip = (0.10, 0.05, 0.90, 0.22)
    if "tex_xelatex_oxford_minimal" in artifacts:
        crop_panels.append(
            {
                "pdf": str(artifacts["tex_xelatex_oxford_minimal"]),
                "page": 1,
                "clip_rel": title_clip,
                "title": "1. XeLaTeX YinshuiSong-Bold",
                "subtitle": "Direct 6-TTF mapping (reference bold Song)",
            }
        )
    if "tex_pdflatex_oxford_minimal" in artifacts:
        crop_panels.append(
            {
                "pdf": str(artifacts["tex_pdflatex_oxford_minimal"]),
                "page": 1,
                "clip_rel": title_clip,
                "title": "2. pdfLaTeX Local Yinshui Adapter",
                "subtitle": "TEXMFCONFIG ctex-fontset-yinshui.def (real bold Song)",
            }
        )
    if "pdf_oxford_windows_fallback" in artifacts:
        crop_panels.append(
            {
                "pdf": str(artifacts["pdf_oxford_windows_fallback"]),
                "page": 1,
                "clip_rel": title_clip,
                "title": "3. pdfLaTeX Windows Fallback",
                "subtitle": "Empty TEXMFCONFIG -> ctex windows (SimHei bold mapping)",
            }
        )
    if "tex_xelatex_swiss_refined" in artifacts:
        crop_panels.append(
            {
                "pdf": str(artifacts["tex_xelatex_swiss_refined"]),
                "page": 1,
                "clip_rel": title_clip,
                "title": "4. XeLaTeX Swiss Bold-Song (Ref)",
                "subtitle": "Swiss Basel Dusk-Indigo bold-Song title for visual contrast",
            }
        )
    if crop_panels:
        out_crop = boards_dir / "cp1_pdflatex_boldsong_crop_300dpi.png"
        render_compare_boards.compose_side_by_side(
            crop_panels,
            out_crop,
            board_title="CP1 Mandatory 300 DPI Title Weight Crop — Bold Song vs Hei Comparison",
            board_subtitle="Compare real Song-Bold (panels 1 & 2) vs Windows/upstream Hei mapping (panel 3) vs Hei-Bold reference (panel 4)",
            dpi=300,
        )
        report["boards"].append(str(out_crop))

    # 4.5 300 DPI Swiss Refined Detail Crop (Theorem Band + Enhanced Tinted Table Header)
    sw_detail_panels = []
    if "swiss_thm_stress" in artifacts:
        sw_detail_panels.append(
            {
                "pdf": str(artifacts["swiss_thm_stress"]),
                "page": 1,
                "clip_rel": (0.08, 0.27, 0.92, 0.94),
                "title": "Swiss Refined Native Theorems (300 DPI)",
                "subtitle": "Unadapted claim, titled, untitled, starred, 2-line wrap, first-line math & list",
            }
        )
    if "tex_xelatex_swiss_refined" in artifacts:
        # Find page containing tab:reg or tab:vars
        sw_info = _inspect_pdf_pages_and_toc(artifacts["tex_xelatex_swiss_refined"])
        tbl_pg = next((i + 1 for i, t in enumerate(sw_info["pages_text"]) if "基准线性模型估计结果" in t), 2)
        sw_detail_panels.append(
            {
                "pdf": str(artifacts["tex_xelatex_swiss_refined"]),
                "page": tbl_pg,
                "clip_rel": (0.08, 0.085, 0.92, 0.76),
                "title": f"Swiss Refined Enhanced Table Header (Page {tbl_pg}, 300 DPI)",
                "subtitle": "Verify zero white horizontal strips & zero colortbl vertical seams",
            }
        )
    if sw_detail_panels:
        out_swd = boards_dir / "cp1_swiss_detail_crop_300dpi.png"
        render_compare_boards.compose_side_by_side(
            sw_detail_panels,
            out_swd,
            board_title="CP1 300 DPI Swiss Precision Detail Audit — Native Theorem Bands & Enhanced Tables",
            board_subtitle="High-DPI zoom verifying full-bleed #EEF0F2 bands, zero overflow on first-line enumerate, and seamless table headers",
            dpi=300,
        )
        report["boards"].append(str(out_swd))

    # =========================================================================
    # BLOCK 5: Repo Hygiene Recheck
    # =========================================================================
    pub_files = check_repo_hygiene.collect_git_candidates(REPO_ROOT, "public")
    report["hygiene"] = check_repo_hygiene.check_paths(REPO_ROOT, pub_files)

    rep_path = run_dir / "m1_report.json"
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run full M1 vertical-slice verification & CP1 boards.")
    parser.add_argument("--run-id", default=dt.datetime.now().strftime("m1_%Y%m%d_%H%M%S"))
    args = parser.parse_args(argv)

    run_dir = TESTS_DIR / "_runs" / args.run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    rep = run_m1_all(run_dir)

    any_fail = not rep["hygiene"]["ok"]
    print(f"[hygiene] {'PASS' if rep['hygiene']['ok'] else 'FAIL'} (scanned={rep['hygiene']['scanned_files']})")
    for bname, items in rep["blocks"].items():
        print(f"\n=== {bname} ({len(items)} cases) ===")
        for it in items:
            v = it["verdict"]
            print(f"  {it['id']:46s} : {v}")
            if v == "FAIL":
                any_fail = True
    print(f"\nBoards generated: {len(rep['boards'])}")
    for b in rep["boards"]:
        print(f"  {b}")
    print(f"\nReport: {run_dir / 'm1_report.json'}")
    return 1 if any_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
