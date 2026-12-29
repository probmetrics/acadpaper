#!/usr/bin/env python3
"""M4 Full L1-L7 Regression Suite (version synced dynamically from acadpaper.sty).

Covers Plan Section 6 (L1-L7) & emits strictly separated:
  - m4_public_report.json (zero private paths/texts, public open-source benchmark)
  - m4_local_report.json  (optional linked local M3.1 / M3.3 evidence, never stale auto-loaded)

Parallelizes isolated TeX compilations while running LyX 2.4.4
exports sequentially to prevent any LyX temp-profile contention.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

TESTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TESTS_DIR.parent
STY_DIR = REPO_ROOT / "tex" / "latex" / "acadpaper"
SHOWCASE_BODY = REPO_ROOT / "examples" / "showcase_body.tex"
REFS_BIB = REPO_ROOT / "templates" / "latex" / "refs.bib"
BASE_XE_LYX = REPO_ROOT / "templates" / "lyx" / "paper_xelatex.lyx"
BASE_PDF_LYX = REPO_ROOT / "templates" / "lyx" / "paper_pdflatex.lyx"
LYX_EXE = Path(r"C:\Program Files\LyX 2.4\bin\LyX.exe")

if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

import audit_lyx_struct
import audit_pdf_fonts
import check_repo_hygiene
import run_m1
import run_m2
import run_matrix


def _lyx_cmd(args: list[str], cwd: Path, env: dict[str, str], timeout: int = 90) -> tuple[int, str]:
    last_out = ""
    for attempt in range(3):
        time.sleep(0.8 if attempt == 0 else 2.0)
        try:
            proc = subprocess.run(
                [str(LYX_EXE), *args],
                cwd=str(cwd),
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
            )
            if proc.returncode == 0:
                return proc.returncode, (proc.stdout + "\n" + proc.stderr)
            last_out = proc.stdout + "\n" + proc.stderr
        except subprocess.TimeoutExpired as exc:
            last_out = f"TimeoutExpired(attempt={attempt + 1}): {exc}"
    return 1, last_out


def _read_pkg_version() -> str:
    text = (STY_DIR / "acadpaper.sty").read_text(encoding="utf-8")
    m = re.search(r"\\ProvidesPackage\{acadpaper\}\[[^\]]*\sv([0-9]+\.[0-9]+\.[0-9]+[^\s\]]*)", text)
    if not m:
        raise RuntimeError("Could not parse version from tex/latex/acadpaper/acadpaper.sty")
    return m.group(1)


PKG_VERSION = _read_pkg_version()


def _swap_lyx_layout_opts(lyx_text: str, layout: str, ornament: str) -> str:
    new_text, count = re.subn(
        r"layout=[a-z]+,ornament=[a-z]+",
        f"layout={layout},ornament={ornament}",
        lyx_text,
        count=1,
    )
    if count != 1:
        raise RuntimeError(f"Expected 1 layout/ornament option match in LyX template, got {count}")
    return new_text


def _run_tex_job(
    cid: str,
    engine: str,
    tex_src: str,
    wdir: Path,
    env: dict[str, str],
    *,
    extra_files: list[Path] | None = None,
    bib_backend: str | None = None,
) -> tuple[str, dict[str, Any]]:
    wdir.mkdir(parents=True, exist_ok=True)
    src = wdir / f"{cid}.tex"
    src.write_text(tex_src, encoding="utf-8")
    res = run_matrix.compile_tex_isolated(engine, src, wdir, extra_files=extra_files, env=env, bib_backend=bib_backend)
    return cid, res


def run_m4(
    run_dir: Path,
    *,
    max_workers: int = 3,
    m31_report: Path | None = None,
    m33_report: Path | None = None,
    visual_signoff: Path | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    env = run_m1._tex_env()
    prov = run_m2._probe_yinshui_provenance()
    body_sha = hashlib.sha256(SHOWCASE_BODY.read_bytes()).hexdigest()[:16].upper()

    public_rep: dict[str, Any] = {
        "version": PKG_VERSION,
        "run_id": run_dir.name,
        "font_provenance": prov,
        "official_benchmark_gaps": []
        if prov["ctex_fontset_yinshui_in_texmf_dist"]
        else [
            "TeX Live 2024 TEXMFDIST does not contain upstream CTeX >= 2.6.7/2.6.8 ctex-fontset-yinshui.def; "
            "XeLaTeX uses verified 6-TTF direct mapping (yinshui-xe-direct) and pdfLaTeX uses local TEXMFCONFIG adapter. "
            "Upstream pdfLaTeX zhmetrics/Windows bold-Song->Hei difference is documented per CP1 Option A."
        ],
        "layers": {},
    }

    # =========================================================================
    # L1: 22 Pure-TeX Core PDFs (11 variants x 2 engines, biblatex + gb7714-2015ay) + Option Edge Battery
    # =========================================================================
    l1_jobs = []
    for engine in ("xelatex", "pdflatex"):
        for vkey, vopts, _vlabel, _tier in run_m2.ALL_VARIANTS:
            cid = f"L1_tex_{engine}_{vkey}"
            wdir = run_dir / "L1_22tex" / f"{engine}_{vkey}"
            tex = run_m2._make_m2_driver(
                f"{vopts},cjkfont=auto,font=libertinus,bib=biblatex,bibstyle=gb7714-2015ay",
                bib_mode="biblatex",
            )
            l1_jobs.append((cid, engine, vkey, tex, wdir))

    l1_results: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        futs = {
            pool.submit(_run_tex_job, cid, eng, tex, wdir, env, extra_files=[SHOWCASE_BODY, REFS_BIB], bib_backend="biber"): (cid, eng, vkey)
            for cid, eng, vkey, tex, wdir in l1_jobs
        }
        for fut in concurrent.futures.as_completed(futs):
            cid, eng, vkey = futs[fut]
            _, res = fut.result()
            cfg = run_m1._parse_config_lines(res["log"])
            issues = run_m1._check_clean_log(res["log"])
            lbls = {x["label"]: x for x in res["aux_labels"]}
            apx_ok = (
                lbls.get("eq:A1", {}).get("display") == "A1"
                and lbls.get("eq:A1", {}).get("dest") == "equation.apx.A.1"
                and lbls.get("eq:B1", {}).get("display") == "B1"
                and lbls.get("eq:B1", {}).get("dest") == "equation.apx.B.1"
            )
            pdf_ok = False
            pages = 0
            bib_clean_ok = False
            if res["returncode"] == 0 and res["converged"] and res["pdf"]:
                p = Path(res["pdf"])
                fams = ["YinshuiSong", "Libertinus"] if eng == "xelatex" else ["Libertinus"]
                pa = audit_pdf_fonts.audit_pdf(
                    p,
                    expect_families=fams,
                    expect_texts=["引言", "参考文献", "陈致远", "周文博", "①", "Synthetic Cross-Disciplinary Framework"],
                    require_dual_extractors=True,
                )
                pdf_ok = pa["verdict"] == "PASS"
                info = run_m1._inspect_pdf_pages_and_toc(p)
                pages = info["page_count"]
                full_t = "\n".join(info["pages_text"])
                bib_clean_ok = ("陈致远 and" not in full_t) and ("[1]" not in full_t) and ("(1)" in full_t)
            ok = (
                res["returncode"] == 0
                and res["converged"]
                and res["bib_rc"] == 0
                and (f"v={PKG_VERSION}" in cfg.get("summary", ""))
                and apx_ok
                and pdf_ok
                and bib_clean_ok
                and (not issues)
            )
            l1_results.append(
                {
                    "id": cid,
                    "engine": eng,
                    "variant": vkey,
                    "body_sha256_16": body_sha,
                    "pages": pages,
                    "bib_clean_ok": bib_clean_ok,
                    "verdict": "PASS" if ok else "FAIL",
                    "issues": issues,
                    "config": cfg,
                }
            )
    l1_results.sort(key=lambda x: x["id"])

    # L1 Option edge cases (8 cases)
    opt_cases = [
        ("L1_opt_minimal_refined_merge", "layout=minimal,ornament=refined,cjkfont=auto,font=libertinus,bib=none", "WARN", "merging into 'minimal'"),
        ("L1_opt_sectionrule_oxford_forced", "layout=oxford,sectionrule=true,cjkfont=auto,font=libertinus,bib=none", "WARN", "forcing false"),
        ("L1_opt_sectionrule_minimal_forced", "layout=minimal,sectionrule=true,cjkfont=auto,font=libertinus,bib=none", "WARN", "forcing false"),
        ("L1_opt_lang_en_reject", "lang=en,bib=none", "ERR", "lang=en"),
        ("L1_opt_unknown_key_reject", "layout=oxford,foobar=1,bib=none", "ERR", "Unknown package option"),
        ("L1_opt_invalid_enum_reject", "layout=baroque,bib=none", "ERR", "Invalid value 'baroque'"),
        ("L1_opt_dup_conflict_reject", "layout=oxford,layout=moss,bib=none", "ERR", "Conflicting duplicate option"),
        ("L1_opt_unknown_theme_reject", "theme=navy,bib=none", "ERR", "Unknown package option"),
        ("L1_opt_unknown_compat_reject", "compat=econ,bib=none", "ERR", "Unknown package option"),
    ]
    opt_edge_results: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        futs_o = {}
        for cid, opts, mode, substr in opt_cases:
            tex = (
                "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
                f"\\usepackage[{opts}]{{acadpaper}}\n"
                "\\begin{document}\\title{选项检验}\\author{甲}\\date{}\\maketitle\n"
                "\\begin{abstract}摘要。\\end{abstract}\\section{引言}正文。\\end{document}\n"
            )
            futs_o[pool.submit(_run_tex_job, cid, "xelatex", tex, run_dir / "L1_opts" / cid, env)] = (cid, mode, substr)
        # Forward vs reverse option order equivalence
        fwd_tex = (
            "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
            "\\usepackage[layout=swiss,ornament=refined,palette=moss,linkmode=dual,font=erewhon,mathfont=libertinus,bib=none]{acadpaper}\n"
            "\\begin{document}\\title{顺序检验}\\author{甲}\\date{}\\maketitle\\section{引言}正文。\\end{document}\n"
        )
        rev_tex = (
            "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
            "\\usepackage[bib=none,mathfont=libertinus,font=erewhon,linkmode=dual,palette=moss,ornament=refined,layout=swiss]{acadpaper}\n"
            "\\begin{document}\\title{顺序检验}\\author{甲}\\date{}\\maketitle\\section{引言}正文。\\end{document}\n"
        )
        f_fwd = pool.submit(_run_tex_job, "L1_opt_order_fwd", "xelatex", fwd_tex, run_dir / "L1_opts" / "order_fwd", env)
        f_rev = pool.submit(_run_tex_job, "L1_opt_order_rev", "xelatex", rev_tex, run_dir / "L1_opts" / "order_rev", env)

        for fut, (cid, mode, substr) in futs_o.items():
            _, res = fut.result()
            hit = run_m1._log_contains(res["log"], substr)
            if mode == "ERR":
                ok = (res["returncode"] != 0) and hit
            else:
                ok = (res["returncode"] == 0) and res["converged"] and hit
            opt_edge_results.append({"id": cid, "verdict": "PASS" if ok else "FAIL", "rc": res["returncode"], "msg_hit": hit})

        _, rf = f_fwd.result()
        _, rr = f_rev.result()
        cf = run_m1._parse_config_lines(rf["log"])
        cr = run_m1._parse_config_lines(rr["log"])
        opt_edge_results.append({"id": "L1_opt_order_invariance", "verdict": "PASS" if (rf["returncode"] == 0 and rr["returncode"] == 0 and cf == cr and bool(cf)) else "FAIL"})

    public_rep["layers"]["L1_layouts_and_options"] = l1_results + opt_edge_results

    # =========================================================================
    # L2: 21-Footnote Dual-Extractor Raw Codepoints (Xe & pdf) + Mixed Thanks
    # =========================================================================
    fn_lines = "\n".join([f"第 {i} 句测试脚注\\footnote{{第 {i} 条实注内容，验证独立落点。}}。" for i in range(1, 22)])
    fn21_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{二十一条圈码脚注与溢出回退检验}\\author{甲}\\date{}\\maketitle\n"
        f"\\section{{脚注检验}}\n{fn_lines}\n\\end{{document}}\n"
    )
    thanks_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\acadsetup{authornote={基金资助与通讯作者无标记题注。}}\n"
        "\\begin{document}\\title{混合题注与首注检验}\\author{示例作者甲\\thanks{原生 thanks 题注。}\\and 示例作者乙}\\date{}\\maketitle\n"
        "\\section{引言}首条正文脚注应显示为圈码一\\footnote{正文第一条实注。}。\\end{document}\n"
    )
    l2_results: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        f_fn_xe = pool.submit(_run_tex_job, "L2_fn21_xe", "xelatex", fn21_tex, run_dir / "L2_fonts" / "fn21_xe", env)
        f_fn_pdf = pool.submit(_run_tex_job, "L2_fn21_pdf", "pdflatex", fn21_tex, run_dir / "L2_fonts" / "fn21_pdf", env)
        f_thk = pool.submit(_run_tex_job, "L2_thanks_mixed", "xelatex", thanks_tex, run_dir / "L2_fonts" / "thanks_mixed", env)

        for tag, fut in (("L2_fn21_dual_extractor_xelatex", f_fn_xe), ("L2_fn21_dual_extractor_pdflatex", f_fn_pdf)):
            _, res = fut.result()
            ok = False
            detail: dict[str, Any] = {"rc": res["returncode"], "issues": run_m1._check_clean_log(res["log"])}
            if res["returncode"] == 0 and res["converged"] and res["pdf"]:
                pa = audit_pdf_fonts.audit_pdf(
                    Path(res["pdf"]),
                    expect_families=["Libertinus"],
                    check_21_circled=True,
                    require_dual_extractors=True,
                )
                c21 = pa.get("circled_21") or {}
                dests = pa.get("dests") or {}
                c21_both_ok = bool(c21.get("poppler", {}).get("ok")) and bool(c21.get("pypdf", {}).get("ok"))
                ok = (
                    pa["verdict"] == "PASS"
                    and c21_both_ok
                    and dests.get("hfootnote_unique_count", 0) == 21
                    and (not detail["issues"])
                )
                detail.update({"circled_21_poppler_ok": c21.get("poppler", {}).get("ok"), "circled_21_pypdf_ok": c21.get("pypdf", {}).get("ok"), "hfootnote_unique": dests.get("hfootnote_unique_count"), "pdf_failures": pa["failures"]})
            l2_results.append({"id": tag, "verdict": "PASS" if ok else "FAIL", "detail": detail})

        _, rt = f_thk.result()
        ok_thk = False
        if rt["returncode"] == 0 and rt["converged"] and rt["pdf"]:
            t_txt = "\n".join(run_m1._inspect_pdf_pages_and_toc(Path(rt["pdf"]))["pages_text"])
            ok_thk = ("①" in t_txt) and ("(0)" not in t_txt) and ("基金资助与通讯作者无标记题注" in t_txt) and (not run_m1._check_clean_log(rt["log"]))
        l2_results.append({"id": "L2_mixed_authornote_thanks_and_first_fn", "verdict": "PASS" if ok_thk else "FAIL"})

    # Optional linked M3.1 font-recipe ledger (never silently reuse stale historical runs)
    if m31_report is not None and m31_report.is_file():
        d31 = json.loads(m31_report.read_text(encoding="utf-8"))
        l2_results.append(
            {
                "id": "L2_font_recipes_ledger_ref",
                "verdict": "PASS" if d31.get("failed", 1) == 0 else "FAIL",
                "source_report": str(m31_report),
                "public_recipes": len(d31.get("public_results", [])),
                "local_recipes": len(d31.get("local_results", [])),
                "failed": d31.get("failed"),
            }
        )
    else:
        l2_results.append(
            {
                "id": "L2_font_recipes_ledger_ref",
                "verdict": "NOT_LINKED",
                "note": "No --m31-report supplied for this run; not silently reusing historical runs.",
            }
        )
    public_rep["layers"]["L2_fonts_and_footnotes"] = l2_results

    # =========================================================================
    # L3: 5 Bibliography Paths + pagebreak=strict vs balanced Oversized Entry
    # =========================================================================
    l3_results: list[dict[str, Any]] = []
    bib_manual_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bib=manual]{acadpaper}\n"
        "\\begin{document}\\title{手排书目路径}\\author{甲}\\date{}\\maketitle\n"
        "\\section{正文}说明。\\begin{acadbiblist}\n"
        + "\n".join([f"\\item Author{i}, A. (202{i % 5}), Manual Bibliography Study {i}, Journal, {i}, 1--12." for i in range(1, 35)])
        + "\n\\end{acadbiblist}\\end{document}\n"
    )
    bib_none_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{零干预书目路径}\\author{甲}\\date{}\\maketitle\n"
        "\\section{正文}零干预。\\begin{thebibliography}{9}\\bibitem{k1}External Entry One.\\end{thebibliography}\\end{document}\n"
    )
    biblatex_ay_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bib=biblatex,bibstyle=authoryear]{acadpaper}\n"
        "\\addbibresource{refs.bib}\n"
        "\\begin{document}\\title{Biber authoryear 路径}\\author{甲}\\date{}\\maketitle\n"
        "\\section{正文}引文\\parencite{smith2021,chen2022a}。\\printbibliography\\end{document}\n"
    )
    biblatex_gb_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}\n"
        "\\addbibresource{refs.bib}\n"
        "\\begin{document}\\title{Biber gb7714-2015ay 路径}\\author{甲}\\date{}\\maketitle\n"
        "\\section{正文}引文\\parencite{smith2021,chen2022a,lin2020}。\\printbibliography\\end{document}\n"
    )
    biblatex_nat_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[backend=biber,style=authoryear,natbib=true]{biblatex}\n"
        "\\addbibresource{refs.bib}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bib=biblatex]{acadpaper}\n"
        "\\begin{document}\\title{biblatex-natbib 兼容路径}\\author{甲}\\date{}\\maketitle\n"
        "\\section{正文}引文\\citep{smith2021}与\\citet{lin2020}。\\printbibliography\\end{document}\n"
    )
    oversized_body = " ".join([f"Extended archival bibliographic note clause number {i} documenting multi-volume institutional records across periods." for i in range(1, 95)])
    strict_over_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bib=manual,pagebreak=strict]{acadpaper}\n"
        "\\begin{document}\\title{超长书目 strict 反例}\\author{甲}\\date{}\\maketitle\n"
        "\\section{正文}说明。\\begin{acadbiblist}\n"
        f"\\item Oversized, O. (2026), {oversized_body}\n"
        "\\end{acadbiblist}\\end{document}\n"
    )
    balanced_over_tex = strict_over_tex.replace("pagebreak=strict", "pagebreak=balanced").replace("strict 反例", "balanced 正常分页")
    natbib_def_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus]{acadpaper}\n"
        "\\begin{document}\\title{默认 bibnum=false 检验}\\author{甲}\\date{}\\maketitle\n"
        "\\section{正文}引文\\citep{smith2021,lin2020}。\\bibliographystyle{plainnat}\\bibliography{refs}\\end{document}\n"
    )
    natbib_num_tex = natbib_def_tex.replace("font=libertinus]", "font=libertinus,bibnum=true]")

    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        f_man = pool.submit(_run_tex_job, "L3_bib_manual", "xelatex", bib_manual_tex, run_dir / "L3_bib" / "manual", env)
        f_non = pool.submit(_run_tex_job, "L3_bib_none", "xelatex", bib_none_tex, run_dir / "L3_bib" / "none", env)
        f_bay = pool.submit(_run_tex_job, "L3_biblatex_ay", "xelatex", biblatex_ay_tex, run_dir / "L3_bib" / "biblatex_ay", env, extra_files=[REFS_BIB], bib_backend="biber")
        f_bgb = pool.submit(_run_tex_job, "L3_biblatex_gb", "xelatex", biblatex_gb_tex, run_dir / "L3_bib" / "biblatex_gb", env, extra_files=[REFS_BIB], bib_backend="biber")
        f_bnt = pool.submit(_run_tex_job, "L3_biblatex_natbib", "xelatex", biblatex_nat_tex, run_dir / "L3_bib" / "biblatex_natbib", env, extra_files=[REFS_BIB], bib_backend="biber")
        f_str = pool.submit(_run_tex_job, "L3_pb_strict_over", "xelatex", strict_over_tex, run_dir / "L3_bib" / "pb_strict", env)
        f_bal = pool.submit(_run_tex_job, "L3_pb_balanced_over", "xelatex", balanced_over_tex, run_dir / "L3_bib" / "pb_balanced", env)
        f_ndf = pool.submit(_run_tex_job, "L3_natbib_default_bibnum_false", "xelatex", natbib_def_tex, run_dir / "L3_bib" / "natbib_def", env, extra_files=[REFS_BIB], bib_backend="bibtex")
        f_ntt = pool.submit(_run_tex_job, "L3_natbib_explicit_bibnum_true", "xelatex", natbib_num_tex, run_dir / "L3_bib" / "natbib_true", env, extra_files=[REFS_BIB], bib_backend="bibtex")

        _, r_man = f_man.result()
        ok_man = r_man["returncode"] == 0 and r_man["converged"] and (not run_m1._check_clean_log(r_man["log"])) and (run_m1._inspect_pdf_pages_and_toc(Path(r_man["pdf"]))["page_count"] >= 2)
        l3_results.append({"id": "L3_bib_manual_multipage_no_bbl", "verdict": "PASS" if ok_man else "FAIL"})

        _, r_non = f_non.result()
        cfg_non = run_m1._parse_config_lines(r_non["log"])
        ok_non = r_non["returncode"] == 0 and r_non["converged"] and ("active=none" in cfg_non.get("bib", "")) and ("owner=user" in cfg_non.get("bib", ""))
        l3_results.append({"id": "L3_bib_none_zero_interference", "verdict": "PASS" if ok_non else "FAIL"})

        for tag, fut in (("L3_biber_biblatex_authoryear", f_bay), ("L3_biber_biblatex_gb7714", f_bgb), ("L3_biber_biblatex_natbib_compat", f_bnt)):
            _, rb = fut.result()
            issues = run_m1._check_clean_log(rb["log"])
            txt = "\n".join(run_m1._inspect_pdf_pages_and_toc(Path(rb["pdf"]))["pages_text"]) if (rb["returncode"] == 0 and rb["pdf"]) else ""
            ok_b = rb["returncode"] == 0 and rb["converged"] and rb["bib_rc"] == 0 and ("Smith" in txt) and (not issues)
            l3_results.append({"id": tag, "verdict": "PASS" if ok_b else "FAIL", "bib_rc": rb["bib_rc"], "issues": issues})

        _, r_str = f_str.result()
        _, r_bal = f_bal.result()
        str_overfull_v = "Overfull \\vbox" in r_str["log"]
        bal_clean = (r_bal["returncode"] == 0) and ("Overfull \\vbox" not in r_bal["log"]) and (run_m1._inspect_pdf_pages_and_toc(Path(r_bal["pdf"]))["page_count"] >= 2)
        l3_results.append(
            {
                "id": "L3_pagebreak_strict_overflow_vs_balanced_split",
                "verdict": "PASS" if (str_overfull_v and bal_clean) else "FAIL",
                "strict_overfull_vbox": str_overfull_v,
                "balanced_split_clean": bal_clean,
            }
        )

        _, r_ndf = f_ndf.result()
        _, r_ntt = f_ntt.result()
        ndf_t = "\n".join(run_m1._inspect_pdf_pages_and_toc(Path(r_ndf["pdf"]))["pages_text"]) if (r_ndf["returncode"] == 0 and r_ndf["pdf"]) else ""
        ntt_t = "\n".join(run_m1._inspect_pdf_pages_and_toc(Path(r_ntt["pdf"]))["pages_text"]) if (r_ntt["returncode"] == 0 and r_ntt["pdf"]) else ""
        ok_bn = (
            r_ndf["returncode"] == 0 and r_ndf["converged"] and ("Smith" in ndf_t) and ("[1]" not in ndf_t)
            and r_ntt["returncode"] == 0 and r_ntt["converged"] and ("Smith" in ntt_t) and ("[1]" in ntt_t)
        )
        l3_results.append({"id": "L3_bibnum_default_false_vs_true", "verdict": "PASS" if ok_bn else "FAIL"})

    public_rep["layers"]["L3_bibliography_and_pagination"] = l3_results

    # =========================================================================
    # L4: 22 Real LyX 2.4.4 Exports (11 variants x 2 engines) + 3 Theorem Counter Modes + Long-Doc Stress
    # =========================================================================
    l4_lyx_exports: list[tuple[str, str, str, Path, Path]] = []
    body_hashes_by_engine: dict[str, set[str]] = {"xelatex": set(), "pdflatex": set()}
    master_body_sha_by_engine: dict[str, str | None] = {}
    lyx_export_meta: dict[str, dict[str, Any]] = {}

    for eng, master_lyx, lyx_fmt in (("xelatex", BASE_XE_LYX, "xetex"), ("pdflatex", BASE_PDF_LYX, "pdflatex")):
        raw_master = master_lyx.read_text(encoding="utf-8")
        master_sa = audit_lyx_struct.audit_lyx_file(master_lyx, require_relative_widths=True, forbid_ert=True, expected_format="544")
        master_body_sha_by_engine[eng] = master_sa.get("body_sha256_16")
        for vkey, _vopts, _vlabel, _tier in run_m2.ALL_VARIANTS:
            lay, orn = vkey.split("_", 1)
            cid = f"L4_lyx_{eng}_{vkey}"
            wdir = run_dir / "L4_22lyx" / f"{eng}_{vkey}"
            wdir.mkdir(parents=True, exist_ok=True)
            lyx_copy = wdir / f"{vkey}.lyx"
            lyx_copy.write_text(_swap_lyx_layout_opts(raw_master, lay, orn), encoding="utf-8")
            shutil.copy2(REFS_BIB, wdir / "refs.bib")
            sa = audit_lyx_struct.audit_lyx_file(lyx_copy, require_relative_widths=True, forbid_ert=True, expected_format="544")
            bsha = sa.get("body_sha256_16")
            if bsha:
                body_hashes_by_engine[eng].add(bsha)
            rc_e, _ = _lyx_cmd(["-f", "all", "-e", lyx_fmt, str(lyx_copy)], wdir, env)
            out_tex = lyx_copy.with_suffix(".tex")
            lyx_export_meta[cid] = {"struct_ok": len(sa.get("errors", [])) == 0, "body_sha": bsha, "export_rc": rc_e, "layout": lay}
            l4_lyx_exports.append((cid, eng, vkey, out_tex, wdir))

    # Compile all 22 exported LyX .tex files in parallel (biblatex + gb7714-2015ay + biber)
    l4_22_results: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        futs_l4 = {}
        for cid, eng, vkey, out_tex, wdir in l4_lyx_exports:
            if lyx_export_meta[cid]["export_rc"] == 0 and out_tex.is_file():
                futs_l4[pool.submit(run_matrix.compile_tex_isolated, eng, out_tex, wdir, extra_files=[REFS_BIB], env=env, bib_backend="biber")] = (cid, eng, vkey)
            else:
                l4_22_results.append({"id": cid, "verdict": "FAIL", "reason": "lyx_export_failed"})
        for fut, (cid, eng, vkey) in futs_l4.items():
            res = fut.result()
            cfg = run_m1._parse_config_lines(res["log"])
            issues = run_m1._check_clean_log(res["log"])
            lbls = {x["label"]: x for x in res["aux_labels"]}
            apx_ok = lbls.get("eq:A1", {}).get("display") == "A1" and lbls.get("eq:B1", {}).get("display") == "B1"
            pdf_ok = False
            if res["returncode"] == 0 and res["converged"] and res["pdf"]:
                pa = audit_pdf_fonts.audit_pdf(
                    Path(res["pdf"]),
                    expect_families=["YinshuiSong", "Libertinus"] if eng == "xelatex" else ["Libertinus"],
                    expect_texts=["引言", "参考文献", "陈致远", "①"],
                    require_dual_extractors=True,
                )
                pdf_ok = pa["verdict"] == "PASS"
            meta = lyx_export_meta[cid]
            lay_ok = (f"req={meta['layout']}/" in cfg.get("layout", "")) and (f"v={PKG_VERSION}" in cfg.get("summary", ""))
            ok = meta["struct_ok"] and lay_ok and res["returncode"] == 0 and res["converged"] and res["bib_rc"] == 0 and apx_ok and pdf_ok and (not issues)
            l4_22_results.append({"id": cid, "engine": eng, "variant": vkey, "body_sha": meta["body_sha"], "layout_verified": lay_ok, "verdict": "PASS" if ok else "FAIL", "issues": issues})
    l4_22_results.sort(key=lambda x: x["id"])

    # Verify body SHA-256 byte-identity across all 11 variants per engine AND equality with master template
    l4_extra: list[dict[str, Any]] = [
        {
            "id": "L4_lyx_body_byte_identity_11variants",
            "verdict": "PASS"
            if (
                body_hashes_by_engine["xelatex"] == {master_body_sha_by_engine["xelatex"]}
                and body_hashes_by_engine["pdflatex"] == {master_body_sha_by_engine["pdflatex"]}
                and master_body_sha_by_engine["xelatex"] is not None
                and master_body_sha_by_engine["pdflatex"] is not None
            )
            else "FAIL",
            "xe_master_sha": master_body_sha_by_engine["xelatex"],
            "xe_hashes": sorted(body_hashes_by_engine["xelatex"]),
            "pdf_master_sha": master_body_sha_by_engine["pdflatex"],
            "pdf_hashes": sorted(body_hashes_by_engine["pdflatex"]),
        }
    ]

    # 3 LyX theorem counter modes (shared: theorems-ams, by-type: theorems-ams-bytype, by-section: theorems-ams-sec)
    raw_xe = BASE_XE_LYX.read_text(encoding="utf-8")
    for mode_tag, mods in (
        ("shared", "theorems-ams\ntheorems-ams-extended"),
        ("bytype", "theorems-ams-bytype\ntheorems-ams-extended-bytype"),
        ("bysec", "theorems-ams-bytype\ntheorems-ams-extended-bytype\ntheorems-sec-bytype"),
    ):
        wdir = run_dir / "L4_thm_modes" / mode_tag
        wdir.mkdir(parents=True, exist_ok=True)
        lyx_m = wdir / f"thm_{mode_tag}.lyx"
        mod_txt = re.sub(
            r"\\begin_modules\s*.*?\s*\\end_modules",
            f"\\\\begin_modules\n{mods}\n\\\\end_modules",
            raw_xe,
            flags=re.S,
        )
        lyx_m.write_text(mod_txt, encoding="utf-8")
        shutil.copy2(REFS_BIB, wdir / "refs.bib")
        rc_e, _ = _lyx_cmd(["-f", "all", "-e", "xetex", str(lyx_m)], wdir, env)
        out_t = lyx_m.with_suffix(".tex")
        comp = run_matrix.compile_tex_isolated("xelatex", out_t, wdir, extra_files=[REFS_BIB], env=env, bib_backend="biber") if (rc_e == 0 and out_t.is_file()) else {"returncode": 1, "converged": False, "log": "", "aux_labels": []}
        lbls = {x["label"]: x for x in comp.get("aux_labels", [])}
        ok_m = rc_e == 0 and comp["returncode"] == 0 and comp.get("converged") and (not run_m1._check_clean_log(comp["log"])) and ("thm:bound" in lbls) and ("asmp:base" in lbls)
        l4_extra.append({"id": f"L4_lyx_thm_counter_{mode_tag}", "verdict": "PASS" if ok_m else "FAIL", "thm_disp": lbls.get("thm:bound", {}).get("display"), "asmp_disp": lbls.get("asmp:base", {}).get("display")})

    # Long-Document Cross-Page Stress Suite (5 comprehensive tests run in parallel!)
    lt_rows = "\n".join([f"样本组 {i} & 0.{100+i} & $-0.{200+i}$ & 稳健 \\\\" for i in range(1, 52)])
    longtable_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\usepackage{longtable}\n"
        "\\begin{document}\\title{跨页长表测试}\\author{甲}\\date{}\\maketitle\n"
        "\\section{长表跨页验证}参见\\acadref{表}{tab:lt}。\n"
        "\\begin{longtable}{lccc}\n"
        "\\caption{跨页多行长表测试}\\label{tab:lt}\\\\\n"
        "\\toprule 组别 & 指标甲 & 指标乙 & 状态 \\\\ \\midrule\\endfirsthead\n"
        "\\acadlongtablecontcaption{4}{跨页多行长表测试}\n"
        "\\toprule 组别 & 指标甲 & 指标乙 & 状态 \\\\ \\midrule\\endhead\n"
        "\\midrule\\multicolumn{4}{r}{（续下页）}\\\\\\endfoot\n"
        "\\bottomrule\\endlastfoot\n"
        f"{lt_rows}\n\\end{{longtable}}\\end{{document}}\n"
    )

    algo_steps = "\n".join([f"\\item \\textbf{{步骤 {i}}}：跨页算法步骤说明文本，验证续页标题带“（续）”与首页超链接落点一致，第 {i} 步细节描述与参数迭代条件。" for i in range(1, 22)])
    proof_paras = "\n\n".join([f"证明段落 {i}：构造中间变量与一致集中界，检验跨页长证明在翻页后的排版稳定性与末尾证毕符位置。" for i in range(1, 20)])
    long_algo_proof_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=swiss,ornament=refined,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{跨页长算法与长证明}\\author{甲}\\date{}\\maketitle\n"
        "\\section{跨页对象}见\\acadref{算法}{alg:long1}。\n"
        f"\\begin{{acadalgorithm}}[alg:long1]{{跨页长算法测试}}\n{algo_steps}\n\\end{{acadalgorithm}}\n"
        f"\\begin{{proof}}\n{proof_paras}\n\\begin{{equation*}}a+b=c\\qedhere\\end{{equation*}}\n\\end{{proof}}\n"
        "\\end{document}\n"
    )

    classic_stack_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=classic,ornament=refined,palette=navy,cjkfont=auto,font=libertinus]{acadpaper}\n"
        "\\begin{document}\\title{经典藏青跨页色栈压测}\\author{甲}\\date{}\\maketitle\n"
        "\\section{跨页链接与盒子色栈}\n"
        + "\n\n".join([f"过渡段落 {i}：验证在页底放置长引用与长网址时不会发生色栈泄漏。" for i in range(1, 14)])
        + "\n页底长引文\\citep{smith2021,chen2022a,chen2022b,miller2023,lin2020,zhao2024}与超长网址 \\url{https://example.org/open-science/reproducible-academic-typesetting/guidelines/v2026/specification-document-with-very-long-cross-page-path-segment}。\n"
        "\\begin{theorem}[跨页定理色栈测试]\n"
        + "\n\n".join([f"定理跨页段落 {i}：检验跨页 tcolorbox 与长引文\\citep{{smith2021}}后下一页正文保持精确藏青墨色。" for i in range(1, 12)])
        + "\n\\end{theorem}\n"
        "\\clearpage\nNEXTPAGE-INK-CHECK 翻页后的正文必须严格保持经典藏青正文墨色。\n"
        "\\bibliographystyle{plainnat}\\bibliography{refs}\\end{document}\n"
    )

    min_long_abs_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=minimal,coverabstract=true,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{跨页极简封面摘要测试}\\author{甲}\\date{}\\maketitle\n"
        "\\begin{abstract}\n"
        + "\n\n".join([f"跨页封面摘要第 {i} 段：验证极简版式长摘要自然续页时所有封面页隐藏页眉页脚，并在末页后自动开启正文首页。" for i in range(1, 18)])
        + "\n\\end{abstract}\n\\section{正文首节}BODY-START-HERE 正文开始。\\end{document}\n"
    )
    min_forgot_nosec_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=minimal,coverabstract=true,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{忘写摘要且无节反例}\\author{甲}\\date{}\\maketitle\n"
        "无摘要也无节，应在文末报错。\\end{document}\n"
    )

    apx_stress_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,appendixnum=all,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{附录全边界压测}\\author{甲}\\date{}\\maketitle\n"
        "\\section{正文}正文公式\\begin{equation}x=0\\label{eq:m1}\\end{equation}。\n"
        "\\begin{table}[!htbp]\\caption{正文表一}\\label{tab:m1}\\centering\\begin{tabular}{ll}\\toprule A & B\\\\\\bottomrule\\end{tabular}\\end{table}\n"
        "\\acadappendix\n"
        "\\section*{附录前导说明（星号节不步进）}\n"
        "\\section{附录甲}\\begin{subequations}\\label{eq:subA}\n"
        "\\begin{align}a&=1\\label{eq:subA1}\\\\ b&=2\\label{eq:subA2}\\end{align}\\end{subequations}\n"
        "\\begin{table}[!htbp]\\caption{附录表甲一}\\label{tab:a1}\\centering\\begin{tabular}{ll}\\toprule C & D\\\\\\bottomrule\\end{tabular}\\end{table}\n"
        "\\section{附录乙}\\begin{equation}c=3\\label{eq:B1}\\end{equation}\n"
        "\\end{document}\n"
    )
    apx_double_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{附录二次进入拦截}\\author{甲}\\date{}\\maketitle\n"
        "\\section{正文}正文。\\acadappendix\\section{甲}\\begin{equation}a=1\\end{equation}\n"
        "\\appendix\\section{乙}\\end{document}\n"
    )

    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        f_lt = pool.submit(_run_tex_job, "L4_longtable", "xelatex", longtable_tex, run_dir / "L4_stress" / "longtable", env)
        f_ap = pool.submit(_run_tex_job, "L4_long_algo_proof", "xelatex", long_algo_proof_tex, run_dir / "L4_stress" / "algo_proof", env)
        f_cs = pool.submit(_run_tex_job, "L4_classic_colorstack", "xelatex", classic_stack_tex, run_dir / "L4_stress" / "classic_colorstack", env, extra_files=[REFS_BIB], bib_backend="bibtex")
        f_ml = pool.submit(_run_tex_job, "L4_minimal_multipage_cover", "xelatex", min_long_abs_tex, run_dir / "L4_stress" / "minimal_long_cover", env)
        f_mf = pool.submit(_run_tex_job, "L4_minimal_forgot_nosec", "xelatex", min_forgot_nosec_tex, run_dir / "L4_stress" / "minimal_forgot_nosec", env)
        f_ax = pool.submit(_run_tex_job, "L4_apx_all_subeq_star", "xelatex", apx_stress_tex, run_dir / "L4_stress" / "apx_stress", env)
        f_ad = pool.submit(_run_tex_job, "L4_apx_double_reject", "xelatex", apx_double_tex, run_dir / "L4_stress" / "apx_double", env)

        _, r_lt = f_lt.result()
        lt_info = run_m1._inspect_pdf_pages_and_toc(Path(r_lt["pdf"])) if (r_lt["returncode"] == 0 and r_lt["pdf"]) else {"page_count": 0, "pages_text": []}
        ok_lt = r_lt["returncode"] == 0 and r_lt["converged"] and lt_info["page_count"] >= 2 and ("（续）" in "\n".join(lt_info["pages_text"])) and (not run_m1._check_clean_log(r_lt["log"]))
        l4_extra.append({"id": "L4_stress_longtable_multipage", "verdict": "PASS" if ok_lt else "FAIL", "pages": lt_info["page_count"]})

        _, r_ap = f_ap.result()
        ap_info = run_m1._inspect_pdf_pages_and_toc(Path(r_ap["pdf"])) if (r_ap["returncode"] == 0 and r_ap["pdf"]) else {"page_count": 0, "pages_text": []}
        ok_ap = r_ap["returncode"] == 0 and r_ap["converged"] and ap_info["page_count"] >= 2 and ("（续）" in "\n".join(ap_info["pages_text"])) and (not run_m1._check_clean_log(r_ap["log"]))
        l4_extra.append({"id": "L4_stress_long_algo_and_proof_qedhere", "verdict": "PASS" if ok_ap else "FAIL", "pages": ap_info["page_count"]})

        _, r_cs = f_cs.result()
        ok_cs = False
        ink_hex = None
        if r_cs["returncode"] == 0 and r_cs["converged"] and r_cs["pdf"]:
            hits = run_m2._span_hex_for_token(Path(r_cs["pdf"]), "NEXTPAGE-INK-CHECK")
            ink_hex = hits[0]["color"] if hits else None
            ok_cs = (ink_hex == "#000000") and (not run_m1._check_clean_log(r_cs["log"]))
        l4_extra.append({"id": "L4_stress_classic_crosspage_colorstack", "verdict": "PASS" if ok_cs else "FAIL", "nextpage_ink": ink_hex})

        _, r_ml = f_ml.result()
        ml_info = run_m1._inspect_pdf_pages_and_toc(Path(r_ml["pdf"])) if (r_ml["returncode"] == 0 and r_ml["pdf"]) else {"page_count": 0, "pages_text": []}
        body_pg = next((i + 1 for i, t in enumerate(ml_info["pages_text"]) if "BODY-START-HERE" in t), 0)
        ok_ml = r_ml["returncode"] == 0 and r_ml["converged"] and body_pg >= 3 and (not run_m1._check_clean_log(r_ml["log"]))
        l4_extra.append({"id": "L4_stress_minimal_multipage_cover_abstract", "verdict": "PASS" if ok_ml else "FAIL", "body_start_page": body_pg})

        _, r_mf = f_mf.result()
        ok_mf = (r_mf["returncode"] != 0) and run_m1._log_contains(r_mf["log"], "cover")
        l4_extra.append({"id": "L4_stress_minimal_unclosed_cover_error", "verdict": "PASS" if ok_mf else "FAIL"})

        _, r_ax = f_ax.result()
        ax_lbls = {x["label"]: x for x in r_ax.get("aux_labels", [])}
        ok_ax = (
            r_ax["returncode"] == 0
            and r_ax["converged"]
            and ax_lbls.get("eq:subA1", {}).get("display") == "A1a"
            and ax_lbls.get("eq:subA2", {}).get("display") == "A1b"
            and ax_lbls.get("tab:a1", {}).get("display") == "A1"
            and ax_lbls.get("eq:B1", {}).get("display") == "B1"
            and ax_lbls.get("eq:B1", {}).get("dest") == "equation.apx.B.1"
            and (not run_m1._check_clean_log(r_ax["log"]))
        )
        l4_extra.append({"id": "L4_stress_appendix_all_subeq_and_starred_sec", "verdict": "PASS" if ok_ax else "FAIL", "labels": {k: ax_lbls.get(k) for k in ("eq:subA1", "eq:subA2", "tab:a1", "eq:B1")}})

        _, r_ad = f_ad.result()
        ok_ad = (r_ad["returncode"] != 0) and run_m1._log_contains(r_ad["log"], "ACAD-APPENDIX-REENTRY")
        l4_extra.append({"id": "L4_stress_appendix_double_entry_reject", "verdict": "PASS" if ok_ad else "FAIL"})

    public_rep["layers"]["L4_lyx_22variants_and_longdoc_stress"] = l4_22_results + l4_extra

    # =========================================================================
    # L5: Hygiene & Visual Candidate Status (Release zip validation completed separately in M5)
    # =========================================================================
    pub_files = check_repo_hygiene.collect_git_candidates(REPO_ROOT, "public")
    hyg = check_repo_hygiene.check_paths(REPO_ROOT, pub_files)
    if visual_signoff is not None and visual_signoff.is_file():
        vs_data = json.loads(visual_signoff.read_text(encoding="utf-8"))
        vs_item = {
            "id": "L5_visual_signoff",
            "verdict": "PASS" if vs_data.get("verdict") == "PASS" else "FAIL",
            "receipt": str(visual_signoff),
            "note": vs_data.get("note", ""),
        }
    else:
        vs_item = {
            "id": "L5_visual_signoff",
            "verdict": "MANUAL_CHECK_REQUIRED",
            "note": "Visual QA on rendered PNGs is tracked separately; pass --visual-signoff JSON after manual visual inspection.",
        }
    public_rep["layers"]["L5_hygiene_and_release_readiness"] = [
        {"id": "L5_public_repo_hygiene", "verdict": "PASS" if hyg["ok"] else "FAIL", "scanned_files": hyg["scanned_files"]},
        vs_item,
        {"id": "L5_release_zips_independent_unpack", "verdict": "EXTERNAL_M5", "note": "Completed and verified independently by scripts/build_release.py --verify"},
    ]

    # =========================================================================
    # L6: Submission & Empirical Extensions (Blind Review, Empirical Tables/siunitx,
    #     Landscape, Bilingual Captions, Subcaption, Callouts/Statements, Dual-Gen LyX)
    # =========================================================================
    import fitz  # type: ignore
    from pypdf import PdfReader  # type: ignore

    l6_results: list[dict[str, Any]] = []
    anon_tpl = (TESTS_DIR / "fixtures" / "v11_p0_anonymous.tex").read_text(encoding="utf-8")
    emp_tpl = (TESTS_DIR / "fixtures" / "v11_p0_empirical_tables.tex").read_text(encoding="utf-8")
    ls_tpl = (TESTS_DIR / "fixtures" / "v11_p1_landscape_bicap.tex").read_text(encoding="utf-8")
    st_tpl = (TESTS_DIR / "fixtures" / "v11_p1_statements_callout.tex").read_text(encoding="utf-8")
    ext_bc_src = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none,oneside]{ctexart}\n"
        "\\usepackage[layout=swiss,ornament=refined,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\usepackage{bicaption}\\captionsetup[table][bi-second]{name=Table}\n"
        "\\begin{document}\\title{外置 bicaption 协作}\\author{示例}\\date{}\\maketitle\n"
        "\\section{协作}\\begin{table}[!htbp]\\centering\\bicaption{中文表题}{English Table Title}"
        "\\begin{tabular}{lc}\\toprule A & 1\\\\\\bottomrule\\end{tabular}\\end{table}\\end{document}\n"
    )
    leaks_forbidden = ["保密作者甲", "保密作者乙", "保密测试大学", "999999", "secret@example.org", "保密市保密路", "保密实验室", "保密研究院", "保密教授丙", "888888"]
    must_keep_blind = ["【匿名隐去】", "【此处按盲审要求隐去机构】", "数据与代码可获取性"]

    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        f_ax_t = pool.submit(_run_tex_job, "L6_anon_xe_true", "xelatex", anon_tpl, run_dir / "L6_v11" / "anon_xe_true", env)
        f_ax_f = pool.submit(_run_tex_job, "L6_anon_xe_false", "xelatex", anon_tpl.replace("anonymous=true", "anonymous=false"), run_dir / "L6_v11" / "anon_xe_false", env)
        f_ap_t = pool.submit(_run_tex_job, "L6_anon_pdf_true", "pdflatex", anon_tpl, run_dir / "L6_v11" / "anon_pdf_true", env)
        f_em_x = pool.submit(_run_tex_job, "L6_emp_xe", "xelatex", emp_tpl, run_dir / "L6_v11" / "emp_xe", env)
        f_em_p = pool.submit(_run_tex_job, "L6_emp_pdf", "pdflatex", emp_tpl, run_dir / "L6_v11" / "emp_pdf", env)
        f_ls_x = pool.submit(_run_tex_job, "L6_ls_xe", "xelatex", ls_tpl, run_dir / "L6_v11" / "ls_xe", env)
        f_ls_p = pool.submit(_run_tex_job, "L6_ls_pdf", "pdflatex", ls_tpl, run_dir / "L6_v11" / "ls_pdf", env)
        f_bc_x = pool.submit(_run_tex_job, "L6_ext_bicap", "xelatex", ext_bc_src, run_dir / "L6_v11" / "ext_bicap", env)
        f_st_s = pool.submit(_run_tex_job, "L6_callout_swiss", "xelatex", st_tpl.replace("layout=moss", "layout=swiss"), run_dir / "L6_v11" / "callout_swiss", env)
        f_st_c = pool.submit(_run_tex_job, "L6_callout_classic", "xelatex", st_tpl.replace("layout=moss", "layout=classic"), run_dir / "L6_v11" / "callout_classic", env)
        f_st_m = pool.submit(_run_tex_job, "L6_callout_minimal", "xelatex", st_tpl.replace("layout=moss,ornament=refined", "layout=minimal,coverabstract=false"), run_dir / "L6_v11" / "callout_minimal", env)

        # Compile examples/disciplines/empirical_workflow.tex (copying ../tables/empirical_reg_sample.tex into temp parent/tables!)
        emp_ex_dir = run_dir / "L6_v11" / "emp_example" / "disciplines"
        emp_tbl_dir = run_dir / "L6_v11" / "emp_example" / "tables"
        emp_ex_dir.mkdir(parents=True, exist_ok=True)
        emp_tbl_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO_ROOT / "examples" / "tables" / "empirical_reg_sample.tex", emp_tbl_dir / "empirical_reg_sample.tex")
        emp_ex_src = (REPO_ROOT / "examples" / "disciplines" / "empirical_workflow.tex").read_text(encoding="utf-8")
        f_ex = pool.submit(_run_tex_job, "L6_empirical_workflow_example", "xelatex", emp_ex_src, emp_ex_dir, env)

        def _check_anon(res: dict[str, Any], is_anon: bool) -> dict[str, Any]:
            if res["returncode"] != 0 or not res.get("pdf"):
                return {"verdict": "FAIL", "reason": "compile_failed"}
            issues = run_m1._check_clean_log(res["log"])
            d = fitz.open(res["pdf"])
            t1 = "\n".join(pg.get_text("text") for pg in d)
            m1 = d.metadata or {}
            toc1 = [row[1] for row in d.get_toc()]
            d.close()
            rd = PdfReader(res["pdf"])
            t2 = "\n".join((pg.extract_text() or "") for pg in rd.pages)
            m2 = {k: str(v) for k, v in (rd.metadata or {}).items()}
            blob = (
                t1
                + "\n"
                + t2
                + "\n"
                + "\n".join(toc1)
                + "\n"
                + json.dumps(m1, ensure_ascii=False)
                + "\n"
                + json.dumps(m2, ensure_ascii=False)
            )
            leaks = [s for s in leaks_forbidden if s in blob]
            if is_anon:
                miss = [s for s in must_keep_blind if s not in t1]
                ameta = (m1.get("author") or "").strip() or (m2.get("/Author") or "").strip()
                ok = (not issues) and (not leaks) and (not miss) and (ameta == "")
                return {"verdict": "PASS" if ok else "FAIL", "leaks": leaks, "missing_keep": miss, "author_meta": ameta, "issues": issues}
            ok = (not issues) and (len(leaks) == len(leaks_forbidden))
            return {"verdict": "PASS" if ok else "FAIL", "public_tokens": len(leaks), "issues": issues}

        for cid, fut, is_a in (("L6_anon_xelatex_true", f_ax_t, True), ("L6_anon_xelatex_false", f_ax_f, False), ("L6_anon_pdflatex_true", f_ap_t, True)):
            _, r = fut.result()
            info = _check_anon(r, is_a)
            info["id"] = cid
            l6_results.append(info)

        for cid, fut in (("L6_empirical_tables_xelatex", f_em_x), ("L6_empirical_tables_pdflatex", f_em_p)):
            _, r = fut.result()
            issues = run_m1._check_clean_log(r["log"])
            nw = 0.0
            if r["returncode"] == 0 and r.get("pdf"):
                d = fitz.open(r["pdf"])
                pg = d[0]
                hits = pg.search_for("窄表齐边测试注")
                ny0 = hits[0].y0 if hits else 0
                x0, x1 = 9999.0, 0.0
                for b in pg.get_text("dict")["blocks"]:
                    if b.get("type") != 0:
                        continue
                    for ln in b["lines"]:
                        if ny0 - 2 <= ln["bbox"][1] <= ny0 + 80:
                            x0 = min(x0, ln["bbox"][0])
                            x1 = max(x1, ln["bbox"][2])
                nw = round(x1 - x0, 2)
                d.close()
            ok = r["returncode"] == 0 and (not issues) and (100.0 < nw < 280.0)
            l6_results.append({"id": cid, "verdict": "PASS" if ok else "FAIL", "narrow_note_width_pt": nw, "issues": issues})

        for cid, fut in (("L6_landscape_bicap_subcap_xelatex", f_ls_x), ("L6_landscape_bicap_subcap_pdflatex", f_ls_p)):
            _, r = fut.result()
            issues = run_m1._check_clean_log(r["log"])
            rots = []
            if r["returncode"] == 0 and r.get("pdf"):
                d = fitz.open(r["pdf"])
                rots = [d[i].rotation for i in range(len(d))]
                d.close()
            ok = r["returncode"] == 0 and (not issues) and (90 in rots) and rots[0] == 0 and rots[-1] == 0
            l6_results.append({"id": cid, "verdict": "PASS" if ok else "FAIL", "rotations": rots, "issues": issues})

        for cid, fut in (
            ("L6_external_bicaption_hook", f_bc_x),
            ("L6_callout_statements_swiss", f_st_s),
            ("L6_callout_statements_classic", f_st_c),
            ("L6_callout_statements_minimal", f_st_m),
            ("L6_empirical_workflow_example", f_ex),
        ):
            _, r = fut.result()
            issues = run_m1._check_clean_log(r["log"])
            ok = r["returncode"] == 0 and r["converged"] and (not issues)
            l6_results.append({"id": cid, "verdict": "PASS" if ok else "FAIL", "issues": issues})

    # Dual-generation LyX 2.4.4 & LyX 2.3.5.2 Format 66 module verification (never silently drop SKIPPED)
    p_lyxmod = subprocess.run(
        [sys.executable, str(TESTS_DIR / "fixtures" / "v11_p1_lyx_module_check.py")],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=300,
    )
    try:
        items_mod = json.loads(p_lyxmod.stdout)
        if not items_mod:
            l6_results.append({"id": "L6_v11_lyx_module_check", "verdict": "FAIL", "error": "empty_output"})
        for item in items_mod:
            l6_results.append(
                {
                    "id": f"L6_{item['id']}",
                    "verdict": item.get("status", "FAIL"),
                    "stderr": item.get("stderr", ""),
                    "detail": {k: v for k, v in item.items() if k not in ("id", "status", "stderr")},
                }
            )
    except Exception as exc:
        l6_results.append({"id": "L6_v11_lyx_module_check", "verdict": "FAIL", "error": str(exc)})

    public_rep["layers"]["L6_submission_and_empirical_extensions"] = l6_results

    # =========================================================================
    # L7: Six-Expert Blind-Review Hard Geometric & Typographic Assertions (R3A)
    # =========================================================================
    l7_results: list[dict[str, Any]] = []

    # 7.1 Narrow table + single \fcolorbox & \fbox centering symmetry + note width lock
    l7_center_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none,oneside]{ctexart}\n"
        "\\usepackage[layout=oxford,ornament=minimal,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{窄表与单图居中齐边硬检验}\\author{甲}\\date{}\\maketitle\n"
        "\\section{居中对称性}\n"
        "\\begin{table}[!htbp]\\centering\\caption{窄表居中检验}\\label{tab:c1}\n"
        "\\begin{tabular}{lcc}\\toprule\\bfseries 指标 & \\bfseries 均值 & \\bfseries 标准差\\\\\\midrule\n"
        "核心结果 $Y$ & 1.245 & 0.512\\\\处理项 $D$ & 0.410 & 0.492\\\\\\bottomrule\\end{tabular}\n"
        "\\acadtablenote{窄表自动齐边测试注：本段故意写长以验证表注严格锁定在窄表左右边界以内且随窄表居中。}\n"
        "\\end{table}\n"
        "\\begin{figure}[!htbp]\\centering\n"
        "\\fcolorbox{acadrule}{acadsurface}{\\parbox[c][2.0cm][c]{0.68\\linewidth}{\\centering SINGLE-FIG-BOX 单幅边框图}}\n"
        "\\caption{单幅图居中齐边检验}\\label{fig:c1}\n"
        "\\acadfignote{单图自动齐边测试注：本段故意写长以验证图注严格锁定在单幅边框图左右边界以内且整体对称居中。}\n"
        "\\end{figure}\\end{document}\n"
    )

    # 7.2 Multi-line Chinese paragraph before \begin{align} + \intertext leading preservation
    l7_align_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none,oneside]{ctexart}\n"
        "\\usepackage[layout=oxford,ornament=minimal,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{公式前段与插文行距硬检验}\\author{甲}\\date{}\\maketitle\n"
        "\\section{行距隔离}\n"
        "ALIGN-PRE-START 这是一段位于多行对齐公式紧前方的连续三行中文正文段落，用于严格检验进入多行公式环境时前一段中文正文的行距完全不会发生任何局部压缩或坍塌现象，确保纸面灰度节奏前后完全一致且基线均匀稳定。\n"
        "\\begin{align}\n"
        "  W(\\pi) &= \\mathbb{E}[Y_i(\\pi(X_i)) - c(X_i)\\pi(X_i)], \\label{eq:al1} \\\\\n"
        "  \\Delta W &= \\mathbb{E}[(\\pi^*(X_i) - \\bar{\\pi})(\\tau(X_i) - c(X_i))]. \\label{eq:al2}\n"
        "\\intertext{INTERTEXT-START 这是位于多行对齐公式内部穿插的两行连续中文解释说明文字，用于验证公式内部局部收紧绝不会泄漏至正常正文基准行距中。}\n"
        "  \\tau(x) &= \\mathbb{E}[Y_i(1) - Y_i(0) \\mid X_i = x]. \\label{eq:al3}\n"
        "\\end{align}\n"
        "\\end{document}\n"
    )

    # 7.3 Near-bottom acadenabstract orphan-title guard
    l7_enabs_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none,oneside]{ctexart}\n"
        "\\usepackage[layout=minimal,coverabstract=false,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{英文摘要孤行防断检验}\\author{甲}\\date{}\\maketitle\n"
        "\\section{正文}填充页面至接近底部后启动英文摘要。\\par\\vspace{17.8cm}临底过渡句。\n"
        "\\begin{acadenabstract}[JEL Classification]{No Orphan Abstract Title Stress Test}{Pagination; Guard}{C14}\n"
        "ENABS-BODY-FIRSTLINE This opening line must stay on the exact same page as the Abstract banner and English title.\n"
        "\\end{acadenabstract}\\end{document}\n"
    )

    # 7.4 Ordinary white table immediately after acadenhancedtable + \acadpanel: zero colortbl rule bleed
    l7_bleed_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none,oneside]{ctexart}\n"
        "\\usepackage[layout=oxford,ornament=refined,palette=oxblood,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{增强表后普通表黑线复原检验}\\author{甲}\\date{}\\maketitle\n"
        "\\section{双表紧邻}\n"
        "\\begin{table}[!htbp]\\centering\\caption{增强微底多面板表}\n"
        "\\begin{acadenhancedtable}\n"
        "\\begin{tabularx}{\\linewidth}{>{\\raggedright\\arraybackslash}X c c}\n"
        "\\acadtablecolor\\toprule\\acadrowhead \\bfseries 项 & \\bfseries (1) & \\bfseries (2)\\\\\\acadmidrule\n"
        "\\acadpanelhead{3}{Panel A：基准}\\acadpanel{3}{Panel B：稳健}\n"
        "系数 & 0.314 & 0.289\\\\\\acadbottomrule\\end{tabularx}\n"
        "\\end{acadenhancedtable}\\end{table}\n"
        "\\begin{table}[!htbp]\\centering\\caption{PLAIN-TABLE-AFTER-ENH 普通白底三线表}\n"
        "\\begin{tabular}{lcc}\\toprule\\bfseries 指标 & \\bfseries 数值 & \\bfseries 备注\\\\\\midrule\n"
        "样本量 & 6,000 & 完整\\\\\\bottomrule\\end{tabular}\\end{table}\n"
        "\\end{document}\n"
    )

    # 7.5 acadstatement typo error guard
    l7_flag_err_tex = (
        "\\documentclass[11pt,a4paper,UTF8,fontset=none,oneside]{ctexart}\n"
        "\\usepackage[layout=oxford,anonymous=true,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{拼写防漏拦截}\\author{甲}\\date{}\\maketitle\n"
        "\\begin{acadstatement}[blind-hide]{致谢}不应被静默保留。\\end{acadstatement}\\end{document}\n"
    )

    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        f7_ctr = pool.submit(_run_tex_job, "L7_narrow_center", "xelatex", l7_center_tex, run_dir / "L7_r123" / "narrow_center", env)
        f7_aln = pool.submit(_run_tex_job, "L7_align_leading", "xelatex", l7_align_tex, run_dir / "L7_r123" / "align_leading", env)
        f7_ena = pool.submit(_run_tex_job, "L7_enabs_orphan", "xelatex", l7_enabs_tex, run_dir / "L7_r123" / "enabs_orphan", env)
        f7_bld = pool.submit(_run_tex_job, "L7_rule_bleed", "xelatex", l7_bleed_tex, run_dir / "L7_r123" / "rule_bleed", env)
        f7_flg = pool.submit(_run_tex_job, "L7_flag_guard", "xelatex", l7_flag_err_tex, run_dir / "L7_r123" / "flag_guard", env)

        # Check 7.1: Centering & Note Lock
        _, r7_ctr = f7_ctr.result()
        ok_71 = False
        det_71: dict[str, Any] = {}
        if r7_ctr["returncode"] == 0 and r7_ctr.get("pdf"):
            d = fitz.open(r7_ctr["pdf"])
            pg = d[0]
            pw = pg.rect.width
            # Find narrow table rules (horizontal lines in table band) & figure box drawing
            t_cap = pg.search_for("窄表居中检验")[0]
            f_cap = pg.search_for("单幅图居中齐边检验")[0]
            t_lines = [dr["rect"] for dr in pg.get_drawings() if t_cap.y1 < dr["rect"].y0 < f_cap.y0 - 40 and dr["rect"].width > 80 and dr["rect"].height < 3]
            f_boxes = [dr["rect"] for dr in pg.get_drawings() if dr["rect"].y0 > t_cap.y1 + 50 and dr["rect"].y1 < f_cap.y0 + 2 and dr["rect"].width > 200 and dr["rect"].height > 30]
            t_note = pg.search_for("窄表自动齐边测试注")[0]
            f_note = pg.search_for("单图自动齐边测试注")[0]
            if t_lines and f_boxes:
                tr = t_lines[0]
                fr = f_boxes[0]
                t_sym = abs(tr.x0 - (pw - tr.x1))
                f_sym = abs(fr.x0 - (pw - fr.x1))
                # Measure full bbox of table note & figure note
                tn_x0, tn_x1 = 9999.0, 0.0
                fn_x0, fn_x1 = 9999.0, 0.0
                for b in pg.get_text("dict")["blocks"]:
                    for ln in b.get("lines", []):
                        y0 = ln["bbox"][1]
                        if t_note.y0 - 2 <= y0 <= t_note.y0 + 45:
                            tn_x0 = min(tn_x0, ln["bbox"][0])
                            tn_x1 = max(tn_x1, ln["bbox"][2])
                        if f_note.y0 - 2 <= y0 <= f_note.y0 + 45:
                            fn_x0 = min(fn_x0, ln["bbox"][0])
                            fn_x1 = max(fn_x1, ln["bbox"][2])
                t_lock = (tn_x0 >= tr.x0 - 2.0) and (tn_x1 <= tr.x1 + 2.0)
                f_lock = (fn_x0 >= fr.x0 - 2.0) and (fn_x1 <= fr.x1 + 2.0)
                ok_71 = (t_sym < 1.5) and (f_sym < 1.5) and t_lock and f_lock and (not run_m1._check_clean_log(r7_ctr["log"]))
                det_71 = {"tbl_sym_pt": round(t_sym, 2), "fig_sym_pt": round(f_sym, 2), "tbl_lock": t_lock, "fig_lock": f_lock}
            d.close()
        l7_results.append({"id": "L7_narrow_table_and_figure_centering_and_notelock", "verdict": "PASS" if ok_71 else "FAIL", "detail": det_71})

        # Check 7.2: Preceding paragraph & \intertext leading
        _, r7_aln = f7_aln.result()
        ok_72 = False
        det_72: dict[str, Any] = {}
        if r7_aln["returncode"] == 0 and r7_aln.get("pdf"):
            d = fitz.open(r7_aln["pdf"])
            pg = d[0]
            pre_ys: list[float] = []
            int_ys: list[float] = []
            in_pre, in_int = False, False
            for b in pg.get_text("dict")["blocks"]:
                for ln in b.get("lines", []):
                    txt = "".join(sp["text"] for sp in ln.get("spans", []))
                    by = ln["spans"][0]["origin"][1] if ln.get("spans") else ln["bbox"][3]
                    if "ALIGN-PRE-START" in txt:
                        in_pre = True
                    if in_pre:
                        if "(1)" in txt or "=" in txt or "−" in txt:
                            in_pre = False
                        else:
                            pre_ys.append(by)
                    if "INTERTEXT-START" in txt:
                        in_int = True
                    if in_int:
                        if "(3)" in txt or "=" in txt or "−" in txt:
                            in_int = False
                        else:
                            int_ys.append(by)
            pre_dys = [round(pre_ys[i + 1] - pre_ys[i], 2) for i in range(len(pre_ys) - 1)]
            int_dys = [round(int_ys[i + 1] - int_ys[i], 2) for i in range(len(int_ys) - 1)]
            ok_72 = (
                len(pre_dys) >= 2
                and all(18.0 <= dy <= 19.6 for dy in pre_dys)
                and len(int_dys) >= 1
                and all(18.0 <= dy <= 19.6 for dy in int_dys)
                and (not run_m1._check_clean_log(r7_aln["log"]))
            )
            det_72 = {"pre_align_dys": pre_dys, "intertext_dys": int_dys}
            d.close()
        l7_results.append({"id": "L7_align_preceding_para_and_intertext_leading", "verdict": "PASS" if ok_72 else "FAIL", "detail": det_72})

        # Check 7.3: XeLaTeX bold Latin/digits in headings, captions & Panel A
        sw_pdf = run_dir / "L1_22tex" / "xelatex_swiss_refined" / "L1_tex_xelatex_swiss_refined.pdf"
        emp_pdf = run_dir / "L6_v11" / "emp_example" / "disciplines" / "L6_empirical_workflow_example.pdf"
        ok_73 = False
        det_73: dict[str, Any] = {}
        if sw_pdf.is_file() and emp_pdf.is_file():
            bold_panel, bold_jel = False, False
            d1 = fitz.open(str(emp_pdf))
            for pg in d1:
                for b in pg.get_text("dict")["blocks"]:
                    for ln in b.get("lines", []):
                        for sp in ln.get("spans", []):
                            if "Panel A" in sp.get("text", "") and ("Bold" in sp.get("font", "") or (sp.get("flags", 0) & 16)):
                                bold_panel = True
            d1.close()
            d2 = fitz.open(str(sw_pdf))
            for pg in d2:
                for b in pg.get_text("dict")["blocks"]:
                    for ln in b.get("lines", []):
                        for sp in ln.get("spans", []):
                            if "JEL" in sp.get("text", "") and ("Bold" in sp.get("font", "") or (sp.get("flags", 0) & 16)):
                                bold_jel = True
            d2.close()
            ok_73 = bold_panel and bold_jel
            det_73 = {"bold_panel_a": bold_panel, "bold_jel": bold_jel}
        l7_results.append({"id": "L7_xelatex_bold_latin_and_digits", "verdict": "PASS" if ok_73 else "FAIL", "detail": det_73})

        # Check 7.4: longtable & appendix+section* right running headers
        lt_pdf = run_dir / "L4_stress" / "longtable" / "L4_longtable.pdf"
        apx_pdf = run_dir / "L4_stress" / "apx_stress" / "L4_apx_all_subeq_star.pdf"
        ok_74 = False
        det_74: dict[str, Any] = {}
        if lt_pdf.is_file() and apx_pdf.is_file():
            lt_hdrs = run_m2._extract_true_header_texts(lt_pdf)
            apx_hdrs = run_m2._extract_true_header_texts(apx_pdf)
            lt_p2_ok = len(lt_hdrs) >= 2 and ("长表跨页验证" in lt_hdrs[1])
            apx_p2_ok = len(apx_hdrs) >= 2 and ("附录" in apx_hdrs[1]) and ("一、正文" not in apx_hdrs[1])
            ok_74 = lt_p2_ok and apx_p2_ok
            det_74 = {"lt_p2_hdr": lt_hdrs[1] if len(lt_hdrs) >= 2 else "", "apx_p2_hdr": apx_hdrs[1] if len(apx_hdrs) >= 2 else ""}
        l7_results.append({"id": "L7_longtable_and_appendix_starred_headers", "verdict": "PASS" if ok_74 else "FAIL", "detail": det_74})

        # Check 7.5: acadenabstract zero orphaned title (stress test + minimal_minimal showcase)
        _, r7_ena = f7_ena.result()
        min_pdf = run_dir / "L1_22tex" / "xelatex_minimal_minimal" / "L1_tex_xelatex_minimal_minimal.pdf"
        ok_75 = False
        det_75: dict[str, Any] = {}
        if r7_ena["returncode"] == 0 and r7_ena.get("pdf") and min_pdf.is_file():
            info_s = run_m1._inspect_pdf_pages_and_toc(Path(r7_ena["pdf"]))
            pg_title_s = next((i + 1 for i, t in enumerate(info_s["pages_text"]) if "No Orphan Abstract Title" in t), -1)
            pg_body_s = next((i + 1 for i, t in enumerate(info_s["pages_text"]) if "ENABS-BODY-FIRSTLINE" in t), -2)
            info_m = run_m1._inspect_pdf_pages_and_toc(min_pdf)
            pg_abs_m = next((i + 1 for i, t in enumerate(info_m["pages_text"]) if "abstract" in t.lower()), -1)
            pg_ent_m = next((i + 1 for i, t in enumerate(info_m["pages_text"]) if "Synthetic Cross-Disciplinary Framework" in t), -2)
            ok_75 = (pg_title_s == pg_body_s > 0) and (pg_abs_m == pg_ent_m > 0)
            det_75 = {"stress_title_pg": pg_title_s, "stress_body_pg": pg_body_s, "minimal_banner_pg": pg_abs_m, "minimal_title_pg": pg_ent_m}
        l7_results.append({"id": "L7_minimal_enabstract_no_orphan_title", "verdict": "PASS" if ok_75 else "FAIL", "detail": det_75})

        # Check 7.6: Zero colortbl rule-color bleed after acadenhancedtable + \acadpanel
        _, r7_bld = f7_bld.result()
        ok_76 = False
        det_76: dict[str, Any] = {}
        if r7_bld["returncode"] == 0 and r7_bld.get("pdf"):
            d = fitz.open(r7_bld["pdf"])
            pg = d[0]
            cap_hits = pg.search_for("PLAIN-TABLE-AFTER-ENH")
            if cap_hits:
                y_start = cap_hits[0].y1
                rule_cols: list[str] = []
                for dr in pg.get_drawings():
                    if dr["rect"].y0 > y_start and dr["rect"].width > 60 and dr["rect"].height < 4:
                        for k in ("fill", "color"):
                            val = dr.get(k)
                            if val and len(val) == 3:
                                r_, g_, b_ = (int(round(max(0.0, min(1.0, c)) * 255)) for c in val)
                                rule_cols.append(f"#{r_:02X}{g_:02X}{b_:02X}")
                ok_76 = (len(rule_cols) >= 3) and all(c == "#000000" for c in rule_cols) and (not run_m1._check_clean_log(r7_bld["log"]))
                det_76 = {"ordinary_table_rule_colors": rule_cols}
            d.close()
        l7_results.append({"id": "L7_no_colortbl_rule_bleed_after_enhanced_table", "verdict": "PASS" if ok_76 else "FAIL", "detail": det_76})

        # Check 7.7: Landscape upright bottom page number + circled footnote height + Swiss 2\ccwd axis + statement flag guard
        _, r7_flg = f7_flg.result()
        flag_err_ok = (r7_flg["returncode"] != 0) and run_m1._log_contains(r7_flg["log"], "Unknown acadstatement flag")
        ls_pdf = run_dir / "L6_v11" / "ls_xe" / "L6_ls_xe.pdf"
        ls_pg_ok = False
        if ls_pdf.is_file():
            d = fitz.open(str(ls_pdf))
            for i in range(len(d)):
                if d[i].rotation == 90:
                    # fitz get_text('dict') uses unrotated portrait coords (595.28 x 841.89):
                    # visually bottom-centered landscape footer sits at x ~ 557pt, y ~ 421pt!
                    for b in d[i].get_text("dict")["blocks"]:
                        for ln in b.get("lines", []):
                            txt_ln = "".join(sp.get("text", "") for sp in ln.get("spans", [])).strip()
                            if txt_ln == str(i + 1):
                                cx = (ln["bbox"][0] + ln["bbox"][2]) / 2.0
                                cy = (ln["bbox"][1] + ln["bbox"][3]) / 2.0
                                if cx > 540.0 and abs(cy - 841.89 / 2.0) < 25.0:
                                    ls_pg_ok = True
            d.close()
        fn_pdf = run_dir / "L2_fonts" / "fn21_xe" / "L2_fn21_xe.pdf"
        fn_h_ok = False
        if fn_pdf.is_file():
            d = fitz.open(str(fn_pdf))
            bot_hs: list[float] = []
            for pg in d:
                for b in pg.get_text("dict")["blocks"]:
                    for ln in b.get("lines", []):
                        if ln["bbox"][1] > 500:
                            for sp in ln.get("spans", []):
                                if any("\u2460" <= ch <= "\u2473" for ch in sp.get("text", "")):
                                    bot_hs.append(round(sp["bbox"][3] - sp["bbox"][1], 2))
            fn_h_ok = len(bot_hs) >= 10 and min(bot_hs) >= 7.0 and (max(bot_hs) - min(bot_hs) < 1.0)
            d.close()
        sw_axis_ok = False
        if sw_pdf.is_file():
            d = fitz.open(str(sw_pdf))
            p1 = d[0]
            h1_hits = p1.search_for("一、引言")
            h2_hits = p1.search_for("一）")
            if h1_hits:
                h1_x = h1_hits[0].x0
                # Find vertical accent bar immediately left of h1_x at the same y band
                bars = [dr["rect"] for dr in p1.get_drawings() if abs(dr["rect"].y0 - h1_hits[0].y0) < 12 and dr["rect"].width < 5 and dr["rect"].height > 6 and dr["rect"].x1 < h1_x]
                # Find body paragraph first line x0 (indented 2\ccwd, e.g. "学术论文排版" or "在跨学科")
                body_x = None
                for b in p1.get_text("dict")["blocks"]:
                    for ln in b.get("lines", []):
                        if ln["bbox"][1] > h1_hits[0].y1 + 2 and ln["bbox"][1] < h1_hits[0].y1 + 45:
                            body_x = ln["bbox"][0]
                            break
                    if body_x is not None:
                        break
                sw_axis_ok = bool(bars) and (body_x is not None) and (abs(h1_x - body_x) < 2.0)
            d.close()
        ok_77 = flag_err_ok and ls_pg_ok and fn_h_ok and sw_axis_ok
        l7_results.append(
            {
                "id": "L7_landscape_pagenum_circled_fn_swiss_axis_and_flag_guard",
                "verdict": "PASS" if ok_77 else "FAIL",
                "detail": {"flag_err_ok": flag_err_ok, "landscape_pagenum_ok": ls_pg_ok, "circled_fn_uniform_ok": fn_h_ok, "swiss_2ccwd_axis_ok": sw_axis_ok},
            }
        )

        # Check 7.8: ZERO orphaned 参考文献 heading across ALL 22 L1 PDFs (R4-P0-01)
        orphan_bibs: list[str] = []
        for eng in ("xelatex", "pdflatex"):
            for vkey, _vo, _vl, _tier in run_m2.ALL_VARIANTS:
                p_l1 = run_dir / "L1_22tex" / f"{eng}_{vkey}" / f"L1_tex_{eng}_{vkey}.pdf"
                if not p_l1.is_file():
                    orphan_bibs.append(f"{eng}_{vkey}:missing")
                    continue
                d = fitz.open(str(p_l1))
                bib_pg, first_entry_pg = -1, -2
                for idx, pg in enumerate(d, start=1):
                    # Body starts at y0 >= 62pt; running header finishes by y1 <= 56pt
                    for b in pg.get_text("dict")["blocks"]:
                        for ln in b.get("lines", []):
                            if ln["bbox"][1] <= 58.0:
                                continue
                            t = "".join(sp["text"] for sp in ln.get("spans", [])).strip()
                            if t.replace(" ", "") == "参考文献":
                                bib_pg = idx
                                break
                        if bib_pg > 0:
                            break
                    if bib_pg > 0:
                        break
                for idx, pg in enumerate(d, start=1):
                    if idx >= bib_pg > 0 and any(r.y0 > 58.0 for r in pg.search_for("陈致远, 周文博")):
                        first_entry_pg = idx
                        break
                d.close()
                if bib_pg <= 0 or bib_pg != first_entry_pg:
                    orphan_bibs.append(f"{eng}_{vkey}(bib={bib_pg},entry={first_entry_pg})")
        l7_results.append(
            {
                "id": "L7_bib_heading_no_orphan_all22",
                "verdict": "PASS" if not orphan_bibs else "FAIL",
                "detail": {"orphans": orphan_bibs},
            }
        )

        # Check 7.9: biblatex pagebreak=strict prevents single-entry split / orphan line on oxford/refined (R4-P1-01)
        oxr_pdf = run_dir / "L1_22tex" / "xelatex_oxford_refined" / "L1_tex_xelatex_oxford_refined.pdf"
        ok_79 = False
        det_79: dict[str, Any] = {}
        if oxr_pdf.is_file():
            d = fitz.open(str(oxr_pdf))
            pg_zhao = next((i + 1 for i, pg in enumerate(d) if any(r.y0 > 58.0 for r in pg.search_for("赵明轩, 沈嘉禾"))), -1)
            pg_url = next((i + 1 for i, pg in enumerate(d) if any(r.y0 > 58.0 for r in pg.search_for("https://example.org"))), -2)
            next_top = ""
            if 0 < pg_zhao < len(d):
                lns = [
                    "".join(sp["text"] for sp in ln.get("spans", [])).strip()
                    for b in d[pg_zhao].get_text("dict")["blocks"]
                    for ln in b.get("lines", [])
                    if ln["bbox"][1] > 58.0
                ]
                next_top = lns[0] if lns else ""
            d.close()
            no_orphan_frag = bool(next_top) and (not next_top[0].islower()) and ("ation-document" not in next_top)
            ok_79 = (pg_zhao > 0) and (pg_zhao == pg_url) and no_orphan_frag
            det_79 = {"zhao_pg": pg_zhao, "url_pg": pg_url, "next_pg_first_line": next_top[:60]}
        l7_results.append({"id": "L7_biblatex_strict_no_entry_split", "verdict": "PASS" if ok_79 else "FAIL", "detail": det_79})

        # Check 7.10: XeLaTeX \acad@postref@glue real geometric gap before Hanzi & zero gap before punct (R4-P1-02)
        cm_pdf = run_dir / "L1_22tex" / "xelatex_classic_minimal" / "L1_tex_xelatex_classic_minimal.pdf"
        ok_710 = False
        det_710: dict[str, Any] = {}
        if cm_pdf.is_file():
            def _nonspace_char_gap(page, lch: str, rch: str, compact_ctx: str) -> float:
                for b in page.get_text("rawdict")["blocks"]:
                    for ln in b.get("lines", []):
                        chars = [ch for sp in ln.get("spans", []) for ch in sp.get("chars", []) if not ch["c"].isspace()]
                        s = "".join(c["c"] for c in chars)
                        pos = s.find(compact_ctx)
                        if pos != -1:
                            sub = chars[pos : pos + len(compact_ctx)]
                            for k in range(len(sub) - 1):
                                if sub[k]["c"] == lch and sub[k + 1]["c"] == rch:
                                    return round(sub[k + 1]["bbox"][0] - sub[k]["bbox"][2], 2)
                return -99.0

            d = fitz.open(str(cm_pdf))
            g1 = _nonspace_char_gap(d[0], "1", "成", "1成立")
            g2 = _nonspace_char_gap(d[0], ")", "可", "(1)可见")
            gp = _nonspace_char_gap(d[-1], ")", "。", "(B1)。")
            d.close()
            ok_710 = (1.1 <= g1 <= 4.0) and (1.1 <= g2 <= 4.0) and (-0.5 <= gp <= 0.8)
            det_710 = {"gap_asmp1_cheng_pt": g1, "gap_eq1_ke_pt": g2, "gap_eqB1_punct_pt": gp}
        l7_results.append({"id": "L7_postref_cjk_glue_real_gap", "verdict": "PASS" if ok_710 else "FAIL", "detail": det_710})

        # Check 7.11: Split algorithm continuation page draws full-width top rule above title band (R4-P1-04)
        alg_pdf = run_dir / "L4_stress" / "algo_proof" / "L4_long_algo_proof.pdf"
        ok_711 = False
        det_711: dict[str, Any] = {}
        if alg_pdf.is_file():
            d = fitz.open(str(alg_pdf))
            if len(d) >= 2:
                p2 = d[1]
                cont_hits = p2.search_for("（续）")
                if cont_hits:
                    cy0 = cont_hits[0].y0
                    top_rules = [dr["rect"] for dr in p2.get_drawings() if (cy0 - 15 <= dr["rect"].y0 <= cy0 + 2) and dr["rect"].width > 350 and dr["rect"].height < 3]
                    ok_711 = len(top_rules) >= 1
                    det_711 = {"cont_y0": round(cy0, 1), "top_rule_count": len(top_rules)}
            d.close()
        l7_results.append({"id": "L7_split_algo_continuation_top_rule", "verdict": "PASS" if ok_711 else "FAIL", "detail": det_711})

    public_rep["layers"]["L7_blind_review_hard_assertions"] = l7_results

    all_pub_items = [it for layer in public_rep["layers"].values() for it in layer]
    public_rep["summary"] = {
        "total": len(all_pub_items),
        "pass": sum(1 for x in all_pub_items if x["verdict"] == "PASS"),
        "non_blocking": sum(
            1 for x in all_pub_items if x["verdict"] in ("EXTERNAL_M5", "NOT_LINKED", "MANUAL_CHECK_REQUIRED", "SKIPPED")
        ),
        "fail": sum(1 for x in all_pub_items if x["verdict"] == "FAIL"),
    }

    # Build separated local report aggregating explicitly linked M3.1 / M3.3 evidence only
    local_rep: dict[str, Any] = {
        "version": PKG_VERSION,
        "run_id": run_dir.name,
        "scope": "local_only_not_for_public_archive",
        "font_provenance": prov,
        "sections": {},
    }
    for key, path in (
        ("M3_1_local_fonts_and_minion_myriad", m31_report),
        ("M3_3_lyx_module_roundtrip_and_disciplines", m33_report),
    ):
        if path is not None and path.is_file():
            d = json.loads(path.read_text(encoding="utf-8"))
            local_rep["sections"][key] = d

    (run_dir / "m4_public_report.json").write_text(json.dumps(public_rep, ensure_ascii=False, indent=2), encoding="utf-8")
    (run_dir / "m4_local_report.json").write_text(json.dumps(local_rep, ensure_ascii=False, indent=2), encoding="utf-8")
    return public_rep, local_rep


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=f"Run M4 L1-L7 full regression suite (v{PKG_VERSION}).")
    parser.add_argument("--run-id", default=dt.datetime.now().strftime("m4_%Y%m%d_%H%M%S"))
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--m31-report", type=Path, default=None, help="Optional fresh M3.1 report JSON to link")
    parser.add_argument("--m33-report", type=Path, default=None, help="Optional fresh M3.3 report JSON to link")
    parser.add_argument("--visual-signoff", type=Path, default=None, help="Optional visual QA sign-off receipt JSON")
    args = parser.parse_args(argv)
    run_dir = TESTS_DIR / "_runs" / args.run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    pub, _loc = run_m4(
        run_dir,
        max_workers=args.workers,
        m31_report=args.m31_report,
        m33_report=args.m33_report,
        visual_signoff=args.visual_signoff,
    )
    for lname, items in pub["layers"].items():
        print(f"\n=== {lname} ({len(items)}) ===")
        for it in items:
            print(f"  {it['id']:50s} : {it['verdict']}")
    print("\nPublic Summary:", pub["summary"])
    print("Public Report:", run_dir / "m4_public_report.json")
    print("Local Report: ", run_dir / "m4_local_report.json")
    return 0 if pub["summary"]["fail"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
