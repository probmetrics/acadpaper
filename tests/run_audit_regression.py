#!/usr/bin/env python3
"""Tier 1 fast audit regression suite for acadpaper v1.1.x.

Directly verifies every confirmed P0/P1 implementation defect (A1-A3, U1-U2, T1-T7)
with paired negative counterexamples and positive controls across XeLaTeX & pdfLaTeX.
Runs pure-TeX cases in parallel (<= 8 workers) in ~1-2 minutes.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import fitz  # type: ignore

TESTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TESTS_DIR.parent
STY_DIR = REPO_ROOT / "tex" / "latex" / "acadpaper"

if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

import run_m1
import run_matrix


def _repo_env() -> dict[str, str]:
    env = os.environ.copy()
    sep = ";" if os.name == "nt" else ":"
    env["TEXINPUTS"] = str(STY_DIR.resolve()) + sep + env.get("TEXINPUTS", "")
    return env


def _compile_raw(
    engine: str,
    tex_src: str,
    work_dir: Path,
    *,
    stem: str = "case",
    passes: int = 2,
    halt_on_error: bool = True,
    extra_files: list[Path] | None = None,
    bib_backend: str | None = None,
    clean_dir: bool = True,
) -> dict[str, Any]:
    if clean_dir and work_dir.exists():
        shutil.rmtree(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    if extra_files:
        for ef in extra_files:
            shutil.copy2(ef, work_dir / ef.name)
    tex_path = work_dir / f"{stem}.tex"
    tex_path.write_text(tex_src, encoding="utf-8")
    env = _repo_env()
    if halt_on_error:
        res = run_matrix.compile_tex_isolated(
            engine,
            tex_path,
            work_dir,
            env=env,
            bib_backend=bib_backend,
            max_passes=max(passes, 5) if bib_backend else max(passes, 4),
        )
        return res

    # Non-halt-on-error mode (specifically for A3 fail-closed checks)
    cmd = [engine, "-no-shell-escape", "-interaction=nonstopmode", "-recorder", tex_path.name]
    last_rc = 0
    for _ in range(passes):
        p = subprocess.run(
            cmd,
            cwd=str(work_dir),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
        )
        last_rc = p.returncode
    log_p = work_dir / f"{stem}.log"
    pdf_p = work_dir / f"{stem}.pdf"
    return {
        "returncode": last_rc,
        "log": log_p.read_text(encoding="utf-8", errors="replace") if log_p.is_file() else "",
        "pdf": str(pdf_p) if (pdf_p.is_file() and pdf_p.stat().st_size > 0) else None,
        "converged": False,
    }


def _pdf_meta_and_outline(pdf_path: Path) -> dict[str, Any]:
    doc = fitz.open(str(pdf_path))
    text = "\n".join(pg.get_text("text") for pg in doc)
    meta = {k.lower(): (v or "") for k, v in (doc.metadata or {}).items()}
    toc = [item[1] for item in doc.get_toc()]
    doc.close()

    # Cross-check with Poppler pdfinfo & pdftohtml -i -xml -stdout (<outline>)
    pdfinfo_txt = ""
    outline_xml = ""
    try:
        pi = subprocess.run(["pdfinfo", str(pdf_path)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
        pdfinfo_txt = pi.stdout or ""
    except Exception:
        pass
    try:
        ph = subprocess.run(["pdftohtml", "-i", "-xml", "-stdout", str(pdf_path)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
        m = re.search(r"<outline>.*?</outline>", ph.stdout or "", re.S)
        outline_xml = m.group(0) if m else ""
    except Exception:
        pass
    return {
        "text": text,
        "meta": meta,
        "toc": toc,
        "pdfinfo": pdfinfo_txt,
        "outline_xml": outline_xml,
    }


def _span_colors(pdf_path: Path, token: str) -> list[str]:
    doc = fitz.open(str(pdf_path))
    cols: list[str] = []
    for pg in doc:
        for b in pg.get_text("dict")["blocks"]:
            if b.get("type") != 0:
                continue
            for ln in b["lines"]:
                for sp in ln["spans"]:
                    if token in sp.get("text", ""):
                        c = int(sp.get("color", 0))
                        cols.append(f"#{c:06X}")
    doc.close()
    return cols


def _non_gray_in_pdf(pdf_path: Path) -> list[str]:
    doc = fitz.open(str(pdf_path))
    bad: list[str] = []
    for pno, pg in enumerate(doc, 1):
        for dr in pg.get_drawings():
            for key in ("color", "fill"):
                col = dr.get(key)
                if col and len(col) == 3:
                    if max(col) - min(col) > 0.015:
                        bad.append(f"p{pno}:draw:{key}:{tuple(round(x, 3) for x in col)}")
        for b in pg.get_text("dict")["blocks"]:
            if b.get("type") != 0:
                continue
            for ln in b["lines"]:
                for sp in ln["spans"]:
                    c = int(sp.get("color", 0))
                    r, g, b_ch = (c >> 16) & 0xFF, (c >> 8) & 0xFF, c & 0xFF
                    if max(r, g, b_ch) - min(r, g, b_ch) > 2:
                        bad.append(f"p{pno}:text:#{c:06X}:{sp.get('text', '')[:12]}")
    doc.close()
    return bad[:20]


def check_u1_version(run_dir: Path) -> dict[str, Any]:
    sty_files = sorted(STY_DIR.glob("*.sty"))
    vers: dict[str, str] = {}
    for sf in sty_files:
        m = re.search(r"\\ProvidesPackage\{[^}]+\}\[\d{4}/\d{2}/\d{2}\s+v([^\s\]]+)", sf.read_text(encoding="utf-8"))
        vers[sf.name] = m.group(1) if m else "MISSING"
    entry_ver = vers.get("acadpaper.sty", "MISSING")
    entry_src = (STY_DIR / "acadpaper.sty").read_text(encoding="utf-8")
    m_cmd = re.search(r"\\newcommand\{\\acad@version\}\{([^}]+)\}", entry_src)
    cmd_ver = m_cmd.group(1) if m_cmd else "MISSING"
    semver_ok = bool(re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?", entry_ver))
    all_match = (len(sty_files) == 15) and semver_ok and (cmd_ver == entry_ver) and all(v == entry_ver for v in vers.values())
    tex = (
        "\\documentclass[11pt,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[bib=none]{acadpaper}\n"
        "\\begin{document}\\title{V}\\author{A}\\date{}\\maketitle\\section{S}T\\end{document}\n"
    )
    res = _compile_raw("xelatex", tex, run_dir / "U1_ver")
    log_ok = f"ACAD-CONFIG-SUMMARY: v={entry_ver} " in res["log"]
    ok = all_match and res["returncode"] == 0 and log_ok
    return {"id": "U1_single_source_version", "verdict": "PASS" if ok else "FAIL", "entry_ver": entry_ver, "all_match": all_match, "log_ok": log_ok, "versions": vers}


def check_a1(engine: str, run_dir: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    # 1. Post-acadpaper \hypersetup (anon vs public)
    for anon in (True, False):
        flag = "anonymous=true" if anon else "anonymous=false"
        tex = (
            "\\documentclass[11pt,UTF8,fontset=none]{ctexart}\n"
            f"\\usepackage[{flag},bib=none]{{acadpaper}}\n"
            "\\hypersetup{pdfauthor={LEAKAUTH},pdfcreator={LEAKCRE},pdfsubject={LEAKSUB}}\n"
            "\\begin{document}\n"
            "\\title{SafeTitle}\\author{AUTHPRIV}\\date{}\\maketitle\n"
            "\\section{S}Body.\n"
            "\\end{document}\n"
        )
        res = _compile_raw(engine, tex, run_dir / f"A1_hypersetup_{engine}_{anon}")
        info = _pdf_meta_and_outline(Path(res["pdf"])) if res.get("pdf") else None
        if anon:
            blob = (info["pdfinfo"] + json.dumps(info["meta"])) if info else "MISSING"
            ok = res["returncode"] == 0 and info is not None and all(s not in blob for s in ("LEAKAUTH", "LEAKCRE", "LEAKSUB", "AUTHPRIV"))
        else:
            blob = (info["pdfinfo"] + json.dumps(info["meta"])) if info else ""
            ok = res["returncode"] == 0 and info is not None and all(s in blob for s in ("LEAKAUTH", "LEAKCRE", "LEAKSUB"))
        out.append({"id": f"A1_hypersetup_{engine}_{'anon' if anon else 'pub'}", "verdict": "PASS" if ok else "FAIL", "meta": info["meta"] if info else None})

    # 2. pdfusetitle before acadpaper (author in preamble AND author in body; anon vs public)
    for anon in (True, False):
        flag = "anonymous=true" if anon else "anonymous=false"
        tex = (
            "\\documentclass[11pt,UTF8,fontset=none]{ctexart}\n"
            "\\PassOptionsToPackage{pdfusetitle}{hyperref}\n"
            "\\title{SAFEPDFTITLE}\\author{LEAKPREAMBLEUSER}\n"
            f"\\usepackage[{flag},bib=none]{{acadpaper}}\n"
            "\\begin{document}\n"
            "\\date{}\\maketitle\n"
            "\\section{S}Body.\n"
            "\\end{document}\n"
        )
        res = _compile_raw(engine, tex, run_dir / f"A1_pdfusetitle_{engine}_{anon}")
        info = _pdf_meta_and_outline(Path(res["pdf"])) if res.get("pdf") else None
        no_opt_warn = "has already been used" not in res["log"]
        if anon:
            blob = (info["pdfinfo"] + json.dumps(info["meta"])) if info else "MISSING"
            title_ok = info is not None and ("SAFEPDFTITLE" in info["meta"].get("title", "") or "SAFEPDFTITLE" in info["pdfinfo"])
            ok = res["returncode"] == 0 and no_opt_warn and info is not None and ("LEAKPREAMBLEUSER" not in blob) and title_ok
        else:
            blob = (info["pdfinfo"] + json.dumps(info["meta"])) if info else ""
            ok = res["returncode"] == 0 and no_opt_warn and info is not None and ("LEAKPREAMBLEUSER" in blob)
        out.append({"id": f"A1_pdfusetitle_{engine}_{'anon' if anon else 'pub'}", "verdict": "PASS" if ok else "FAIL", "no_opt_warn": no_opt_warn, "meta": info["meta"] if info else None})

    # 3. LyX deferred hyperref (lyx=true + pdfusetitle + post-hypersetup)
    if engine == "xelatex":
        tex = (
            "\\documentclass[11pt,UTF8,fontset=none]{ctexart}\n"
            "\\PassOptionsToPackage{pdfusetitle}{hyperref}\n"
            "\\title{LYXSAFETITLE}\\author{LEAKLYXUSER}\n"
            "\\usepackage[lyx,anonymous=true,bib=none]{acadpaper}\n"
            "\\AtBeginDocument{\\hypersetup{pdfauthor={LEAKLYXLATE}}}\n"
            "\\begin{document}\\date{}\\maketitle\\section{S}Body.\\end{document}\n"
        )
        res = _compile_raw(engine, tex, run_dir / "A1_lyx_deferred_anon")
        info = _pdf_meta_and_outline(Path(res["pdf"])) if res.get("pdf") else None
        blob = (info["pdfinfo"] + json.dumps(info["meta"])) if info else "MISSING"
        ok = res["returncode"] == 0 and info is not None and ("LEAKLYXUSER" not in blob) and ("LEAKLYXLATE" not in blob)
        out.append({"id": "A1_lyx_deferred_anon", "verdict": "PASS" if ok else "FAIL", "meta": info["meta"] if info else None})
    return out


def check_a2(engine: str, run_dir: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for anon in (True, False):
        flag = "anonymous=true" if anon else "anonymous=false"
        tex = (
            "\\documentclass[11pt,UTF8,fontset=none]{ctexart}\n"
            f"\\usepackage[{flag},bib=none]{{acadpaper}}\n"
            "\\begin{document}\n"
            "\\title{T}\\author{A}\\date{}\\maketitle\n"
            "\\tableofcontents\\listoffigures\n"
            "\\section{Data \\acadblind[SAFEOPT]{LEAKBOOK}}\n"
            "\\section{NoOpt \\acadblind{LEAKNOOPT}}\n"
            "\\section{EmptyOpt \\acadblind[]{LEAKEMPTY}}\n"
            "\\section{LyxProtect \\protect\\acadblind[SAFELYX]{LEAKLYX}}\n"
            "Body \\acadblind[SAFEBODY]{LEAKBODY}.\n"
            "\\begin{figure}[htbp]\\centering\\fbox{FIG}\\caption{Cap \\acadblind[SAFECAP]{LEAKCAP}}\\end{figure}\n"
            "\\end{document}\n"
        )
        res = _compile_raw(engine, tex, run_dir / f"A2_bookmarks_{engine}_{anon}")
        info = _pdf_meta_and_outline(Path(res["pdf"])) if res.get("pdf") else None
        no_pdfstr_warn = "Token not allowed in a PDF string" not in res["log"]
        secrets = ("LEAKBOOK", "LEAKNOOPT", "LEAKEMPTY", "LEAKLYX", "LEAKBODY", "LEAKCAP")
        if info:
            out_blob = info["outline_xml"] + "\n" + "\n".join(info["toc"])
            all_blob = out_blob + "\n" + info["text"]
        else:
            out_blob = all_blob = ""
        if anon:
            ok = (
                res["returncode"] == 0
                and res["converged"]
                and no_pdfstr_warn
                and info is not None
                and all(s not in all_blob for s in secrets)
                and ("SAFEOPT" in out_blob)
                and ("SAFELYX" in out_blob)
                and ("[SAFEOPT]" not in out_blob)
                and ("[SAFELYX]" not in out_blob)
                and ("【匿名隐去】" in out_blob)
            )
        else:
            ok = (
                res["returncode"] == 0
                and res["converged"]
                and no_pdfstr_warn
                and info is not None
                and all(s in all_blob for s in secrets)
                and ("LEAKBOOK" in out_blob)
                and ("SAFEOPT" not in out_blob)
                and ("[SAFEOPT]" not in out_blob)
                and ("SAFELYX" not in out_blob)
            )
        out.append({"id": f"A2_bookmarks_{engine}_{'anon' if anon else 'pub'}", "verdict": "PASS" if ok else "FAIL", "no_pdfstr_warn": no_pdfstr_warn, "toc": info["toc"] if info else None})
    return out


def check_a3(engine: str, run_dir: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    # 1. Invalid acadstatement flag in nonstop compile -> MUST error AND suppress secret!
    tex1 = (
        "\\documentclass[11pt,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[anonymous=true,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{T}\\author{A}\\date{}\\maketitle\n"
        "\\begin{acadstatement}[blind-hide]{致谢}LEAKSTMTSECRET\\end{acadstatement}\n"
        "\\begin{acadstatement}{数据声明}KEEPDATAPUBLIC\\end{acadstatement}\n"
        "\\end{document}\n"
    )
    r1 = _compile_raw(engine, tex1, run_dir / f"A3_stmt_flag_{engine}", passes=1, halt_on_error=False)
    t1 = _pdf_meta_and_outline(Path(r1["pdf"]))["text"] if r1.get("pdf") else ""
    ok1 = (r1["returncode"] != 0) and ("Unknown acadstatement flag" in r1["log"]) and ("LEAKSTMTSECRET" not in t1) and ("KEEPDATAPUBLIC" in t1)
    out.append({"id": f"A3_stmt_failclosed_{engine}", "verdict": "PASS" if ok1 else "FAIL", "rc": r1["returncode"], "leaked": "LEAKSTMTSECRET" in t1})

    # 2. Invalid boolean anonymous=on in nonstop compile -> MUST error AND stay anonymous!
    tex2 = (
        "\\documentclass[11pt,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[anonymous=on,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{T}\\author{LEAKBOOLAUTH}\\date{}\\maketitle\\section{S}\\acadblind{LEAKBOOLBODY}\\end{document}\n"
    )
    r2 = _compile_raw(engine, tex2, run_dir / f"A3_bool_{engine}", passes=1, halt_on_error=False)
    info2 = _pdf_meta_and_outline(Path(r2["pdf"])) if r2.get("pdf") else None
    blob2 = (info2["text"] + info2["pdfinfo"]) if info2 else ""
    ok2 = (r2["returncode"] != 0) and ("Invalid boolean value" in r2["log"]) and ("LEAKBOOLAUTH" not in blob2) and ("LEAKBOOLBODY" not in blob2)
    out.append({"id": f"A3_bool_failclosed_{engine}", "verdict": "PASS" if ok2 else "FAIL", "rc": r2["returncode"]})

    # 3. Conflicting anonymous=false,anonymous=true -> MUST error AND force anonymous=true!
    tex3 = (
        "\\documentclass[11pt,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[anonymous=false,anonymous=true,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{T}\\author{LEAKCONFAUTH}\\date{}\\maketitle\\section{S}\\acadblind{LEAKCONFBODY}\\end{document}\n"
    )
    r3 = _compile_raw(engine, tex3, run_dir / f"A3_conflict_{engine}", passes=1, halt_on_error=False)
    info3 = _pdf_meta_and_outline(Path(r3["pdf"])) if r3.get("pdf") else None
    blob3 = (info3["text"] + info3["pdfinfo"]) if info3 else ""
    ok3 = (r3["returncode"] != 0) and ("Conflicting duplicate option" in r3["log"]) and ("LEAKCONFAUTH" not in blob3) and ("LEAKCONFBODY" not in blob3)
    out.append({"id": f"A3_conflict_failclosed_{engine}", "verdict": "PASS" if ok3 else "FAIL", "rc": r3["returncode"]})
    return out


def check_u2(run_dir: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    refs_bib = REPO_ROOT / "templates" / "latex" / "refs.bib"
    for engine, fname in (("xelatex", "paper_xelatex.tex"), ("pdflatex", "paper_pdflatex.tex")):
        src = (REPO_ROOT / "templates" / "latex" / fname).read_text(encoding="utf-8")
        # 1. Default starter with Biber: single star (no **), Figure A numbers, no stale "五套"/"nine variants"
        res = _compile_raw(engine, src, run_dir / f"U2_starter_{engine}", stem=Path(fname).stem, extra_files=[refs_bib], bib_backend="biber")
        info = _pdf_meta_and_outline(Path(res["pdf"])) if res.get("pdf") else None
        txt = info["text"] if info else ""
        ok1 = (
            res["returncode"] == 0
            and res["converged"]
            and res.get("bib_rc") == 0
            and ("**" not in txt)
            and ("0.315" in txt and "39.7%" in txt and "56.8%" in txt)
            and ("五套" not in txt and "nine variants" not in txt)
        )
        out.append({"id": f"U2_starter_default_{engine}", "verdict": "PASS" if ok1 else "FAIL", "rc": res["returncode"], "bib_rc": res.get("bib_rc")})

        # 2. Uncomment optional fields (classification / documentcode / extrafields) -> zero Misplaced '=' error
        uncom = (
            src.replace("  % classification = {F224.0},", "  classification = {F224.0},")
            .replace("  % documentcode   = {A},", "  documentcode   = {A},")
            .replace("  % extrafields    = {{研究方向}{定量方法与政策评估}},", "  extrafields    = {{研究方向}{定量方法与政策评估}},")
        )
        res2 = _compile_raw(engine, uncom, run_dir / f"U2_uncomment_{engine}", stem="uncom", extra_files=[refs_bib], bib_backend="biber")
        txt2 = _pdf_meta_and_outline(Path(res2["pdf"]))["text"] if res2.get("pdf") else ""
        ok2 = res2["returncode"] == 0 and ("F224.0" in txt2) and ("研究方向" in txt2)
        out.append({"id": f"U2_uncomment_meta_{engine}", "verdict": "PASS" if ok2 else "FAIL", "rc": res2["returncode"]})

    # 3. Switch Xe starter to BibTeX following header comment
    xe_src = (REPO_ROOT / "templates" / "latex" / "paper_xelatex.tex").read_text(encoding="utf-8")
    nat_src = (
        xe_src.replace("  bib=biblatex,\n  bibstyle=gb7714-2015ay", "  bib=natbib")
        .replace("\\addbibresource{refs.bib}\n", "")
        .replace("\n\\printbibliography\n", "\n\\bibliographystyle{gbt7714-author-year}\n\\bibliography{refs}\n")
    )
    r3 = _compile_raw("xelatex", nat_src, run_dir / "U2_switch_bibtex_xe", stem="nat_xe", extra_files=[refs_bib], bib_backend="bibtex")
    t3 = _pdf_meta_and_outline(Path(r3["pdf"]))["text"] if r3.get("pdf") else ""
    ok3 = r3["returncode"] == 0 and r3["converged"] and r3.get("bib_rc") == 0 and ("Smith" in t3)
    out.append({"id": "U2_switch_natbib_bibtex_xe", "verdict": "PASS" if ok3 else "FAIL", "rc": r3["returncode"], "bib_rc": r3.get("bib_rc")})
    return out


def check_t1(engine: str, run_dir: Path) -> dict[str, Any]:
    tex = (
        "\\documentclass[11pt,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[bib=none]{acadpaper}\n"
        "\\mathtoolsset{showonlyrefs=true}\n"
        "\\begin{document}\\title{T1}\\author{A}\\date{}\\maketitle\n"
        "\\tableofcontents\\listoffigures\n"
        "\\section{引言}\n"
        "\\begin{equation}\\label{eq:uncited} u = 0 \\end{equation}\n"
        "\\begin{equation}\\label{eq:cited} x = 1 \\end{equation}\n"
        "由式\\eqref{eq:cited}概括，亦见\\acadref{图}{fig:x}。\n"
        "\\section{模型 \\eqref{eq:cited} 与\\acadref{图}{fig:x}}\n"
        "\\begin{figure}[htbp]\\centering\\fbox{BOX}\\caption{结果 \\eqref{eq:cited}}\\label{fig:x}\\end{figure}\n"
        "\\end{document}\n"
    )
    res = _compile_raw(engine, tex, run_dir / f"T1_moving_{engine}")
    info = _pdf_meta_and_outline(Path(res["pdf"])) if res.get("pdf") else None
    out_blob = (info["outline_xml"] + "\n" + "\n".join(info["toc"])) if info else ""
    ok = (
        res["returncode"] == 0
        and res["converged"]
        and info is not None
        and ("(1)" in out_blob)
        and ("图 1" in out_blob)
        and ("Token not allowed" not in res["log"])
    )
    return {"id": f"T1_eqref_acadref_moving_{engine}", "verdict": "PASS" if ok else "FAIL", "toc": info["toc"] if info else None}


def check_t2(engine: str, run_dir: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    # 1. Abstract + BODY + Section -> exactly 2 pages, BODY & First on page 2, zero warning
    tex1 = (
        "\\documentclass[11pt,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=minimal,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{T}\\author{A}\\date{}\\maketitle\n"
        "\\begin{abstract}ABSTRACTTEXT\\end{abstract}\n"
        "BODYLEADIN\n"
        "\\section{FirstSec}Text.\n"
        "\\end{document}\n"
    )
    r1 = _compile_raw(engine, tex1, run_dir / f"T2_body_sec_{engine}")
    ok1 = False
    pgs1 = 0
    if r1["returncode"] == 0 and r1.get("pdf"):
        d = fitz.open(r1["pdf"])
        pgs1 = len(d)
        p2 = d[1].get_text("text") if pgs1 >= 2 else ""
        d.close()
        ok1 = (pgs1 == 2) and ("BODYLEADIN" in p2) and ("FirstSec" in p2) and ("had no abstract" not in r1["log"])
    out.append({"id": f"T2_minimal_body_and_sec_{engine}", "verdict": "PASS" if ok1 else "FAIL", "pages": pgs1})

    # 2. Abstract + BODY with NO section -> 2 pages, zero error
    tex2 = (
        "\\documentclass[11pt,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=minimal,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{T}\\author{A}\\date{}\\maketitle\n"
        "\\begin{acadabstract}ABSTRACTALIAS\\end{acadabstract}\n"
        "ONLYBODYNOSEC\n"
        "\\end{document}\n"
    )
    r2 = _compile_raw(engine, tex2, run_dir / f"T2_nosec_{engine}")
    pgs2 = len(fitz.open(r2["pdf"])) if r2.get("pdf") else 0
    ok2 = r2["returncode"] == 0 and pgs2 == 2 and ("never closed" not in r2["log"])
    out.append({"id": f"T2_minimal_acadabstract_nosec_{engine}", "verdict": "PASS" if ok2 else "FAIL", "pages": pgs2})

    # 3. Negative control: NO abstract and NO section -> MUST error!
    tex3 = (
        "\\documentclass[11pt,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=minimal,bib=none]{acadpaper}\n"
        "\\begin{document}\\title{T}\\author{A}\\date{}\\maketitle\n"
        "FORGOTABSTRACT\n"
        "\\end{document}\n"
    )
    r3 = _compile_raw(engine, tex3, run_dir / f"T2_missing_neg_{engine}", passes=1)
    ok3 = (r3["returncode"] != 0) and ("never closed" in r3["log"])
    out.append({"id": f"T2_minimal_missing_neg_{engine}", "verdict": "PASS" if ok3 else "FAIL"})
    return out


def check_t3(engine: str, run_dir: Path) -> dict[str, Any]:
    wdir = run_dir / f"T3_incr_hdr_{engine}"
    if wdir.exists():
        shutil.rmtree(wdir)
    wdir.mkdir(parents=True, exist_ok=True)
    env = _repo_env()

    def _make_src(push_down: bool) -> str:
        filler = "\\vspace*{82pt}\nSecondPagePushDown.\n\n" if push_down else ""
        return (
            "\\documentclass[11pt,UTF8,fontset=none]{ctexart}\n"
            "\\usepackage[layout=academy,bib=none]{acadpaper}\n"
            "\\begin{document}\\title{T3}\\author{A}\\date{}\\maketitle\n"
            "\\section{FIRSTSEC}Start.\n\\clearpage\n"
            f"{filler}"
            "\\section{SECONDSEC}Body two.\n"
            "\\end{document}\n"
        )

    def _one_pass(src: str) -> tuple[int, str, str]:
        tp = wdir / "hdr.tex"
        tp.write_text(src, encoding="utf-8")
        p = subprocess.run([engine, "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", "hdr.tex"], cwd=str(wdir), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        log = (wdir / "hdr.log").read_text(encoding="utf-8", errors="replace") if (wdir / "hdr.log").is_file() else ""
        hdr2 = ""
        if (wdir / "hdr.pdf").is_file():
            d = fitz.open(str(wdir / "hdr.pdf"))
            if len(d) >= 2:
                hdr2 = " ".join(
                    sp["text"]
                    for b in d[1].get_text("dict")["blocks"]
                    if b.get("type") == 0
                    for ln in b["lines"]
                    if ln["bbox"][3] <= 58.0
                    for sp in ln["spans"]
                )
            d.close()
        return p.returncode, log, hdr2

    # Pass 1 & 2 on draft 1 (SECONDSEC at top of page 2)
    rc1, _, _ = _one_pass(_make_src(False))
    rc2, _, hdr_d1 = _one_pass(_make_src(False))
    # Pass 3: incremental edit pushing SECONDSEC down -> MUST emit rerun warning!
    rc3, log_edit1, _ = _one_pass(_make_src(True))
    warned_on_edit = "Label(s) may have changed" in log_edit1
    # Pass 4: rerun -> header updates to FIRSTSEC and warning disappears!
    rc4, log_edit2, hdr_d2 = _one_pass(_make_src(True))
    quiet_after = "Label(s) may have changed" not in log_edit2

    ok = (
        rc1 == 0 and rc2 == 0 and rc3 == 0 and rc4 == 0
        and ("SECONDSEC" in hdr_d1)
        and warned_on_edit
        and ("FIRSTSEC" in hdr_d2)
        and quiet_after
    )
    return {
        "id": f"T3_incremental_header_{engine}",
        "verdict": "PASS" if ok else "FAIL",
        "hdr_d1": hdr_d1,
        "warned_on_edit": warned_on_edit,
        "hdr_d2": hdr_d2,
        "quiet_after": quiet_after,
    }


def check_t4(engine: str, run_dir: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    # 1. Effective font sizes in table, table*, longtable (default 9.4, override 8, local \small, body 10.95)
    tex_sz = (
        "\\documentclass[11pt,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[bib=none]{acadpaper}\n"
        "\\usepackage{longtable}\n"
        "\\makeatletter\n"
        "\\newcommand{\\logsz}[1]{\\typeout{ACAD-SZ-#1=\\f@size}}\n"
        "\\makeatother\n"
        "\\begin{document}\\title{T4}\\author{A}\\date{}\\maketitle\n"
        "\\begin{table}[htbp]\\centering\\begin{tabular}{cc}\\toprule\\logsz{TBL_DEF}A & 1\\\\\\bottomrule\\end{tabular}\\end{table}\n"
        "\\begin{table*}[htbp]\\centering\\begin{tabular}{cc}\\toprule\\logsz{TBLSTAR_DEF}A & 1\\\\\\bottomrule\\end{tabular}\\end{table*}\n"
        "\\begin{longtable}{cc}\\toprule\\logsz{LT_DEF}A & 1\\\\\\bottomrule\\end{longtable}\n"
        "\\begin{table}[htbp]\\centering\\small\\begin{tabular}{cc}\\toprule\\logsz{TBL_LOCAL}A & 1\\\\\\bottomrule\\end{tabular}\\end{table}\n"
        "\\acadtablesize{\\fontsize{8}{10}\\selectfont}\n"
        "\\begin{table}[htbp]\\centering\\begin{tabular}{cc}\\toprule\\logsz{TBL_8}A & 1\\\\\\bottomrule\\end{tabular}\\end{table}\n"
        "\\begin{table*}[htbp]\\centering\\begin{tabular}{cc}\\toprule\\logsz{TBLSTAR_8}A & 1\\\\\\bottomrule\\end{tabular}\\end{table*}\n"
        "\\begin{longtable}{cc}\\toprule\\logsz{LT_8}A & 1\\\\\\bottomrule\\end{longtable}\n"
        "Body after tables \\logsz{BODY_AFTER}.\n"
        "\\end{document}\n"
    )
    rsz = _compile_raw(engine, tex_sz, run_dir / f"T4_size_{engine}")
    sz_map = dict(re.findall(r"ACAD-SZ-([A-Z0-9_]+)=([0-9.]+)", rsz["log"]))
    ok_sz = (
        rsz["returncode"] == 0
        and sz_map.get("TBL_DEF") == "9.4"
        and sz_map.get("TBLSTAR_DEF") == "9.4"
        and sz_map.get("LT_DEF") == "9.4"
        and sz_map.get("TBL_8") == "8"
        and sz_map.get("TBLSTAR_8") == "8"
        and sz_map.get("LT_8") == "8"
        and sz_map.get("TBL_LOCAL") not in (None, "9.4", "8")
        and sz_map.get("BODY_AFTER") == "10.95"
    )
    out.append({"id": f"T4_table_fontsize_{engine}", "verdict": "PASS" if ok_sz else "FAIL", "sizes": sz_map})

    # 2. Alignment parity: uncentered narrow table & figure vs \centering vs LyX \begin{centering}
    tex_al = (
        "\\documentclass[11pt,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[bib=none]{acadpaper}\n"
        "\\begin{document}\\title{T4A}\\author{A}\\date{}\\maketitle\n"
        "\\begin{table}[htbp]\\caption{左对齐窄表}\n"
        "\\begin{tabular}{lcc}\\toprule LEFTTBLTOK & 1.23 & 0.45\\\\\\bottomrule\\end{tabular}\n"
        "\\acadtablenote{LEFTNOTETOK 这是一条验证左对齐窄表与注记齐左的测试注记。}\n"
        "\\end{table}\n"
        "\\begin{table}[htbp]\\centering\\caption{居中窄表}\n"
        "\\begin{tabular}{lcc}\\toprule CTRTBLTOK & 1.23 & 0.45\\\\\\bottomrule\\end{tabular}\n"
        "\\acadtablenote{CTRNOTETOK 这是一条验证居中窄表与注记同轴居中的测试注记。}\n"
        "\\end{table}\n"
        "\\begin{table}[htbp]\\caption{LyX 居中窄表}\n"
        "\\begin{centering}\\begin{tabular}{lcc}\\toprule LYXTBLTOK & 1.23 & 0.45\\\\\\bottomrule\\end{tabular}\\par\\end{centering}\n"
        "\\acadtablenote{LYXNOTETOK 这是一条验证 LyX 居中环境后注记仍居中的测试注记。}\n"
        "\\end{table}\n"
        "\\end{document}\n"
    )
    ral = _compile_raw(engine, tex_al, run_dir / f"T4_align_{engine}")
    al_detail: dict[str, Any] = {}
    ok_al = False
    if ral["returncode"] == 0 and ral.get("pdf"):
        d = fitz.open(ral["pdf"])
        pg = d[0]
        def _x0(tok: str) -> float:
            hits = pg.search_for(tok)
            return round(hits[0].x0, 2) if hits else -1.0
        lt_x, ln_x = _x0("LEFTTBLTOK"), _x0("LEFTNOTETOK")
        ct_x, cn_x = _x0("CTRTBLTOK"), _x0("CTRNOTETOK")
        yx_x, yn_x = _x0("LYXTBLTOK"), _x0("LYXNOTETOK")
        # Measure note prefix "注" directly before each note token (approx 17pt left of token)
        d.close()
        al_detail = {"left_tbl_x": lt_x, "left_note_tok_x": ln_x, "ctr_tbl_x": ct_x, "ctr_note_tok_x": cn_x, "lyx_tbl_x": yx_x, "lyx_note_tok_x": yn_x}
        # Uncentered table left x0 (~78pt) vs centered (~220pt): diff must prove left is left-aligned & ctr/lyx are centered!
        ok_al = (
            lt_x > 0 and ln_x > 0 and ct_x > 0 and cn_x > 0 and yx_x > 0 and yn_x > 0
            and abs(ln_x - lt_x) < 25.0
            and ct_x - lt_x > 80.0
            and abs(cn_x - ct_x) < 25.0
            and abs(yx_x - ct_x) < 10.0
            and abs(yn_x - yx_x) < 25.0
        )
    out.append({"id": f"T4_note_alignment_{engine}", "verdict": "PASS" if ok_al else "FAIL", "detail": al_detail})
    return out


def check_t5(run_dir: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    # 1. Xe class fontset=fandol + cjkfont=fandol -> accept
    r1 = _compile_raw("xelatex", "\\documentclass[11pt,UTF8,fontset=fandol]{ctexart}\\usepackage[cjkfont=fandol,bib=none]{acadpaper}\\begin{document}中文\\end{document}", run_dir / "T5_xe_same")
    out.append({"id": "T5_xe_class_same_fandol", "verdict": "PASS" if r1["returncode"] == 0 else "FAIL"})

    # 2. pdf class fontset=windows + cjkfont=windows -> accept
    r2 = _compile_raw("pdflatex", "\\documentclass[11pt,UTF8,fontset=windows]{ctexart}\\usepackage[cjkfont=windows,bib=none]{acadpaper}\\begin{document}中文\\end{document}", run_dir / "T5_pdf_same")
    out.append({"id": "T5_pdf_class_same_windows", "verdict": "PASS" if r2["returncode"] == 0 else "FAIL"})

    # 3. Xe class fontset=fandol + cjkfont=yinshui -> reject
    r3 = _compile_raw("xelatex", "\\documentclass[11pt,UTF8,fontset=fandol]{ctexart}\\usepackage[cjkfont=yinshui,bib=none]{acadpaper}\\begin{document}中文\\end{document}", run_dir / "T5_xe_mismatch", passes=1)
    out.append({"id": "T5_xe_class_mismatch_reject", "verdict": "PASS" if (r3["returncode"] != 0 and "was already loaded by ctexart" in r3["log"]) else "FAIL"})

    # 4. Xe class fontset=fandol + cjkfont=auto,kaifont=kaiti -> explicit KaiTi override takes effect!
    r4 = _compile_raw("xelatex", "\\documentclass[11pt,UTF8,fontset=fandol]{ctexart}\\usepackage[cjkfont=auto,kaifont=kaiti,bib=none]{acadpaper}\\begin{document}\\begin{theorem}楷体定理验证。\\end{theorem}\\end{document}", run_dir / "T5_xe_class_kaifont")
    ok4 = r4["returncode"] == 0 and ("kai=kaiti(simkai.ttf)" in r4["log"] or "kai=kaiti(KaiTi)" in r4["log"])
    out.append({"id": "T5_xe_class_kaifont_override", "verdict": "PASS" if ok4 else "FAIL", "kai_line": [ln for ln in r4["log"].splitlines() if "ACAD-CONFIG-CJK" in ln]})
    return out


def check_t6(engine: str, run_dir: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    # 1. Shared theorem counter before acadpaper
    tex1 = (
        "\\documentclass[11pt,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage{amsthm}\n"
        "\\newtheorem{theorem}{Thm}\\newtheorem{lemma}[theorem]{Lemma}\n"
        "\\usepackage[bib=none]{acadpaper}\n"
        "\\begin{document}\\begin{theorem}A\\end{theorem}\\begin{lemma}B\\end{lemma}\\end{document}\n"
    )
    r1 = _compile_raw(engine, tex1, run_dir / f"T6_shared_thm_{engine}")
    out.append({"id": f"T6_shared_thm_{engine}", "verdict": "PASS" if r1["returncode"] == 0 else "FAIL"})

    # 2. \fcolorbox mixed color models in body & figure (all 4 valid xcolor signatures)
    tex2 = (
        "\\documentclass[11pt,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[bib=none]{acadpaper}\n"
        "\\begin{document}\n"
        "\\fcolorbox{red}{yellow}{X0} "
        "\\fcolorbox{red}[rgb]{0,1,0}{X1} "
        "\\fcolorbox[rgb]{1,0,0}[rgb]{0,1,0}{X2} "
        "\\fcolorbox[rgb]{1,0,0}{0,1,0}{X3}\n"
        "\\end{document}\n"
    )
    r2 = _compile_raw(engine, tex2, run_dir / f"T6_fcolorbox_{engine}")
    out.append({"id": f"T6_fcolorbox_models_{engine}", "verdict": "PASS" if r2["returncode"] == 0 else "FAIL"})

    # 3. bib=none respects custom \refname
    tex3 = (
        "\\documentclass[11pt,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[bib=none]{acadpaper}\n"
        "\\renewcommand{\\refname}{MYCUSTOMREFS}\n"
        "\\begin{document}\\section{S}Text.\\begin{thebibliography}{9}\\bibitem{a}Entry.\\end{thebibliography}\\end{document}\n"
    )
    r3 = _compile_raw(engine, tex3, run_dir / f"T6_bibnone_refname_{engine}")
    t3 = _pdf_meta_and_outline(Path(r3["pdf"]))["text"] if r3.get("pdf") else ""
    out.append({"id": f"T6_bibnone_refname_{engine}", "verdict": "PASS" if (r3["returncode"] == 0 and "MYCUSTOMREFS" in t3) else "FAIL"})
    return out


def check_t7(engine: str, run_dir: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    # 1. Classic pure black body ink (#000000) + \acadSetNoteColor{black} prefix & body both black
    for lay in ("classic", "academy"):
        tex = (
            "\\documentclass[11pt,UTF8,fontset=none]{ctexart}\n"
            f"\\usepackage[layout={lay},ornament=refined,bib=none]{{acadpaper}}\n"
            "\\acadSetNoteColor{black}\n"
            "\\begin{document}\\title{T7}\\author{A}\\date{}\\maketitle\n"
            "\\section{S}BODYBLACKTOKEN 正文应为纯黑。\n"
            "\\begin{table}[htbp]\\centering\\begin{tabular}{lcc}\\toprule 核心指标说明 & 均值 & 标准差\\\\\\midrule 指标甲 & 1.23 & 0.45\\\\\\bottomrule\\end{tabular}\n"
            "\\acadtablenote{NOTEBLACK 表注前缀与正文均应纯黑。}\\end{table}\n"
            "\\end{document}\n"
        )
        res = _compile_raw(engine, tex, run_dir / f"T7_{lay}_{engine}")
        bcols = _span_colors(Path(res["pdf"]), "BODYBLACKTOKEN") if res.get("pdf") else []
        pcols = _span_colors(Path(res["pdf"]), "注：") if res.get("pdf") else []
        ncols = _span_colors(Path(res["pdf"]), "NOTEBLACK") if res.get("pdf") else []
        ok = (
            res["returncode"] == 0
            and bool(bcols) and all(c == "#000000" for c in bcols)
            and bool(pcols) and all(c == "#000000" for c in pcols)
            and bool(ncols) and all(c == "#000000" for c in ncols)
        )
        out.append({"id": f"T7_black_ink_and_note_{lay}_{engine}", "verdict": "PASS" if ok else "FAIL", "body": bcols, "prefix": pcols, "note": ncols})

    # 2. palette=mono with TikZ Figure A (real starter + Biber) -> zero non-gray pixels/vectors
    refs_bib = REPO_ROOT / "templates" / "latex" / "refs.bib"
    starter_src = (REPO_ROOT / "templates" / "latex" / f"paper_{engine}.tex").read_text(encoding="utf-8")
    mono_src = starter_src.replace("palette=auto,", "palette=mono,")
    rm = _compile_raw(engine, mono_src, run_dir / f"T7_mono_figA_{engine}", stem="mono_figA", extra_files=[refs_bib], bib_backend="biber")
    ng = _non_gray_in_pdf(Path(rm["pdf"])) if rm.get("pdf") else ["NO_PDF"]
    out.append({"id": f"T7_mono_zero_color_figA_{engine}", "verdict": "PASS" if (rm["returncode"] == 0 and not ng) else "FAIL", "non_gray": ng})
    return out


def check_u5_empirical_and_cover(run_dir: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    # 1. empirical_workflow.tex (Figure B + honest callout/statement)
    emp_base = run_dir / "U5_empirical"
    if emp_base.exists():
        shutil.rmtree(emp_base)
    disc_dir = emp_base / "disciplines"
    tbl_dir = emp_base / "tables"
    disc_dir.mkdir(parents=True, exist_ok=True)
    tbl_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPO_ROOT / "examples" / "tables" / "empirical_reg_sample.tex", tbl_dir / "empirical_reg_sample.tex")
    emp_src = (REPO_ROOT / "examples" / "disciplines" / "empirical_workflow.tex").read_text(encoding="utf-8")
    r_emp = _compile_raw("xelatex", emp_src, disc_dir, stem="empirical_workflow", clean_dir=False)
    info = _pdf_meta_and_outline(Path(r_emp["pdf"])) if r_emp.get("pdf") else None
    txt = info["text"] if info else ""
    ok_emp = (
        r_emp["returncode"] == 0
        and r_emp["converged"]
        and ("0.314" in txt and "0.428" in txt and "0.395" in txt and "0.098" in txt)
        and ("约为低分组的四倍" not in txt)
        and ("显著提升总体福利" not in txt)
        and ("动态事件研究" not in txt)
    )
    out.append({"id": "U5_empirical_workflow_figB_xe", "verdict": "PASS" if ok_emp else "FAIL", "rc": r_emp["returncode"]})

    # 2. paper_minimal_cover.tex with Biber -> zero spurious "had no abstract" warning!
    refs_bib = REPO_ROOT / "templates" / "latex" / "refs.bib"
    mc_src = (REPO_ROOT / "templates" / "latex" / "paper_minimal_cover.tex").read_text(encoding="utf-8")
    r_mc = _compile_raw("xelatex", mc_src, run_dir / "U5_minimal_cover", stem="paper_minimal_cover", extra_files=[refs_bib], bib_backend="biber")
    ok_mc = r_mc["returncode"] == 0 and r_mc["converged"] and r_mc.get("bib_rc") == 0 and ("had no abstract" not in r_mc["log"])
    out.append({"id": "T2_real_paper_minimal_cover_xe", "verdict": "PASS" if ok_mc else "FAIL", "rc": r_mc["returncode"], "bib_rc": r_mc.get("bib_rc")})
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Tier 1 fast audit regression suite (v1.1.x).")
    parser.add_argument("--run-id", default=dt.datetime.now().strftime("audit_reg_%Y%m%d_%H%M%S"))
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args(argv)
    run_dir = TESTS_DIR / "_runs" / args.run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    results: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = [
            pool.submit(check_u1_version, run_dir),
            pool.submit(check_u2, run_dir),
            pool.submit(check_t5, run_dir),
            pool.submit(check_u5_empirical_and_cover, run_dir),
        ]
        for eng in ("xelatex", "pdflatex"):
            futs.extend([
                pool.submit(check_a1, eng, run_dir),
                pool.submit(check_a2, eng, run_dir),
                pool.submit(check_a3, eng, run_dir),
                pool.submit(check_t1, eng, run_dir),
                pool.submit(check_t2, eng, run_dir),
                pool.submit(check_t3, eng, run_dir),
                pool.submit(check_t4, eng, run_dir),
                pool.submit(check_t6, eng, run_dir),
                pool.submit(check_t7, eng, run_dir),
            ])
        for f in futs:
            r = f.result()
            if isinstance(r, list):
                results.extend(r)
            else:
                results.append(r)

    results.sort(key=lambda x: x["id"])
    failed = [x for x in results if x["verdict"] != "PASS"]
    rep = {
        "run_id": args.run_id,
        "total": len(results),
        "pass": len(results) - len(failed),
        "fail": len(failed),
        "results": results,
    }
    rep_path = run_dir / "audit_regression_report.json"
    rep_path.write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"=== Tier 1 Audit Regression ({rep['pass']}/{rep['total']} PASS, {rep['fail']} FAIL) ===")
    for item in results:
        mark = "PASS" if item["verdict"] == "PASS" else "FAIL"
        extra = "" if mark == "PASS" else f" -> {json.dumps(item, ensure_ascii=False)[:220]}"
        print(f"  {item['id']:44s} : {mark}{extra}")
    print(f"Report: {rep_path}")
    return 0 if rep["fail"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
