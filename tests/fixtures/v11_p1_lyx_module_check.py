#!/usr/bin/env python3
"""Dual-generation LyX (2.3.5.2 & 2.4.4) isolated verification for acadpaper.module (Format 66).

Uses LyX's own templates/lyx/refs.bib, filters benign Perl locale notices on LyX 2.3 while
strictly checking PDF content, resolved Biber citations, save-as round-trip, and A2 anonymous
PDF bookmark redaction with Flex:Acad_Blind_Redact inside a section title.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEX_DIR = ROOT / "tex" / "latex" / "acadpaper"
MOD_FILE = ROOT / "templates" / "lyx" / "modules" / "acadpaper.module"
ENH_LYX = ROOT / "templates" / "lyx" / "paper_enhanced_xelatex.lyx"
REFS_BIB = ROOT / "templates" / "lyx" / "refs.bib"

LYX_CANDIDATES = [
    ("lyx24", Path(r"C:\Program Files\LyX 2.4")),
    ("lyx23", Path(r"C:\Program Files (x86)\LyX 2.3")),
]

BENIGN_STDERR_PATS = (
    "perl: warning:",
    "LANGUAGE =",
    "LC_ALL =",
    "LANG =",
    "are supported and installed on your system",
    "Falling back to",
)


def _filter_stderr(raw: str) -> str:
    kept = []
    for ln in raw.splitlines():
        s = ln.strip()
        if not s:
            continue
        if any(p in s for p in BENIGN_STDERR_PATS):
            continue
        kept.append(s)
    return "\n".join(kept)


def _run(cmd: list[str], cwd: Path, env: dict[str, str], timeout: int = 180) -> tuple[int, str, str]:
    last = (1, "", "")
    for attempt in range(2):
        time.sleep(0.8 if attempt == 0 else 2.0)
        try:
            p = subprocess.run(
                cmd,
                cwd=str(cwd),
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
            )
            last = (p.returncode, p.stdout, p.stderr)
            if p.returncode == 0:
                return last
        except subprocess.TimeoutExpired as exc:
            last = (1, "", f"TimeoutExpired(attempt={attempt + 1}): {exc}")
    return last


def _check_pdf_content(pdf_path: Path) -> tuple[bool, dict]:
    import fitz  # type: ignore

    if not pdf_path.is_file() or pdf_path.stat().st_size < 10000:
        return False, {"exists": False}
    doc = fitz.open(str(pdf_path))
    txt = "\n".join(pg.get_text("text") for pg in doc)
    toc = [item[1] for item in doc.get_toc()]
    pages = len(doc)
    doc.close()
    ok = (
        ("陈致远" in txt)
        and ("Smith" in txt)
        and ("<empty citation>" not in txt)
        and ("smith2021" not in txt)
        and ("chen2022a" not in txt)
    )
    return ok, {"pages": pages, "has_citations": ok, "toc_count": len(toc)}


def _check_anon_bookmark_lyx(lyx_exe: Path, ud: Path, work: Path, env_run: dict[str, str]) -> tuple[bool, dict]:
    """A2 LyX check: place Flex Acad Blind Redact inside Section 1 title & enable anonymous=true."""
    import fitz  # type: ignore

    anon_lyx = work / "enh_anon_bookmark.lyx"
    raw = ENH_LYX.read_text(encoding="utf-8")
    raw = raw.replace(
        "\\usepackage[lyx,layout=academy,ornament=refined,cjkfont=auto,font=libertinus]{acadpaper}",
        "\\usepackage[lyx,layout=academy,ornament=refined,anonymous=true,cjkfont=auto,font=libertinus]{acadpaper}",
        1,
    )
    blind_inset = (
        "\n\\begin_inset Flex Acad Blind Redact\n"
        "status open\n\n"
        "\\begin_layout Plain Layout\n"
        "\\begin_inset Argument 1\n"
        "status open\n\n"
        "\\begin_layout Plain Layout\n"
        "SAFEBOOKLYX\n"
        "\\end_layout\n\n"
        "\\end_inset\n\n"
        "LYXBOOKPRIVATE\n"
        "\\end_layout\n\n"
        "\\end_inset\n"
    )
    target = "\\begin_layout Section\n"
    idx = raw.find(target)
    if idx == -1:
        return False, {"reason": "no_section_found"}
    eol = raw.find("\n", idx + len(target))
    raw = raw[:eol] + blind_inset + raw[eol:]
    anon_lyx.write_text(raw, encoding="utf-8")

    rc_pdf, _, err_pdf = _run([str(lyx_exe), "-userdir", str(ud), "-f", "all", "--export", "pdf4", anon_lyx.name], work, env_run, timeout=240)
    out_pdf = anon_lyx.with_suffix(".pdf")
    if rc_pdf != 0 or not out_pdf.is_file():
        return False, {"rc_pdf": rc_pdf, "stderr": _filter_stderr(err_pdf)[:300]}

    doc = fitz.open(str(out_pdf))
    txt = "\n".join(pg.get_text("text") for pg in doc)
    toc = [item[1] for item in doc.get_toc()]
    meta = {k.lower(): (v or "") for k, v in (doc.metadata or {}).items()}
    doc.close()
    outline_xml = ""
    try:
        ph = subprocess.run(["pdftohtml", "-i", "-xml", "-stdout", str(out_pdf)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
        m = re.search(r"<outline>.*?</outline>", ph.stdout or "", re.S)
        outline_xml = m.group(0) if m else ""
    except Exception:
        pass
    out_blob = outline_xml + "\n" + "\n".join(toc)
    ok = (
        ("LYXBOOKPRIVATE" not in out_blob)
        and ("LYXBOOKPRIVATE" not in txt)
        and ("SAFEBOOKLYX" in out_blob)
        and ("[SAFEBOOKLYX]" not in out_blob)
        and (meta.get("author", "").strip() == "")
    )
    return ok, {"toc_head": toc[:3], "author_meta": meta.get("author", "")}


def verify_lyx_installation(tag: str, lyx_dir: Path) -> dict:
    lyx_exe = lyx_dir / "bin" / "LyX.exe"
    py_exe = lyx_dir / "Python" / "python.exe"
    cfg_py = lyx_dir / "Resources" / "configure.py"
    if not lyx_exe.is_file():
        return {"id": f"v11_module_{tag}", "status": "SKIPPED", "reason": f"{lyx_exe} not found"}

    with tempfile.TemporaryDirectory(prefix=f"acad_v11_{tag}_") as td:
        td_p = Path(td)
        ud = td_p / "userdir"
        (ud / "layouts").mkdir(parents=True)
        shutil.copy2(MOD_FILE, ud / "layouts" / "acadpaper.module")

        env_cfg = os.environ.copy()
        env_cfg["PATH"] = str(lyx_dir / "bin") + os.pathsep + str(lyx_dir / "Python") + os.pathsep + env_cfg.get("PATH", "")
        rc_cfg, _, _ = _run([str(py_exe), str(cfg_py)], ud, env_cfg)

        work = td_p / "work"
        work.mkdir()
        for sty in TEX_DIR.glob("*.sty"):
            shutil.copy2(sty, work / sty.name)
        shutil.copy2(REFS_BIB, work / "refs.bib")
        shutil.copy2(ENH_LYX, work / ENH_LYX.name)

        env_run = os.environ.copy()
        for k in ("TEXINPUTS", "BIBINPUTS", "BSTINPUTS"):
            env_run.pop(k, None)

        rc_tex, _, err_tex = _run([str(lyx_exe), "-userdir", str(ud), "-f", "all", "--export", "xetex", ENH_LYX.name], work, env_run)
        rc_pdf, _, err_pdf = _run([str(lyx_exe), "-userdir", str(ud), "-f", "all", "--export", "pdf4", ENH_LYX.name], work, env_run, timeout=240)
        rc_rt, _, err_rt = _run([str(lyx_exe), "-userdir", str(ud), "-f", "all", "-E", "lyx", "rt_enh.lyx", ENH_LYX.name], work, env_run)
        rc_rtpdf, _, err_rtpdf = _run([str(lyx_exe), "-userdir", str(ud), "-f", "all", "--export", "pdf4", "rt_enh.lyx"], work, env_run, timeout=240)

        p1_ok, p1_info = _check_pdf_content(work / "paper_enhanced_xelatex.pdf")
        p2_ok, p2_info = _check_pdf_content(work / "rt_enh.pdf")
        anon_ok, anon_info = _check_anon_bookmark_lyx(lyx_exe, ud, work, env_run)
        saved_fmt = ""
        if (work / "rt_enh.lyx").is_file():
            for ln in (work / "rt_enh.lyx").read_text(encoding="utf-8", errors="replace").splitlines()[:10]:
                if ln.startswith("\\lyxformat"):
                    saved_fmt = ln.strip()
                    break

        fatal_err = "\n".join(s for s in (_filter_stderr(e) for e in (err_tex, err_pdf, err_rt, err_rtpdf)) if s)
        ok = (
            rc_cfg == 0
            and rc_tex == 0
            and rc_pdf == 0
            and rc_rt == 0
            and rc_rtpdf == 0
            and p1_ok
            and p2_ok
            and anon_ok
            and (not fatal_err)
        )
        return {
            "id": f"v11_module_{tag}",
            "status": "PASS" if ok else "FAIL",
            "rc_cfg": rc_cfg,
            "rc_tex": rc_tex,
            "rc_pdf": rc_pdf,
            "rc_rt": rc_rt,
            "rc_rtpdf": rc_rtpdf,
            "pdf_content": p1_info,
            "roundtrip_content": p2_info,
            "saved_format": saved_fmt,
            "anon_bookmark_ok": anon_ok,
            "anon_bookmark_info": anon_info,
            "stderr": fatal_err[:500],
        }


def main() -> int:
    out = [verify_lyx_installation(tag, d) for tag, d in LYX_CANDIDATES]
    print(json.dumps(out, ensure_ascii=False, indent=2))
    fails = [r for r in out if r["status"] == "FAIL"]
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
