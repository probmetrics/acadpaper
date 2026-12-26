#!/usr/bin/env python3
"""Dual-generation LyX (2.3.5.2 & 2.4.4) isolated verification for acadpaper.module (Format 66)."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEX_DIR = ROOT / "tex" / "latex" / "acadpaper"
MOD_FILE = ROOT / "templates" / "lyx" / "modules" / "acadpaper.module"
ENH_LYX = ROOT / "templates" / "lyx" / "paper_enhanced_xelatex.lyx"
REFS_BIB = ROOT / "templates" / "latex" / "refs.bib"

LYX_CANDIDATES = [
    ("lyx24", Path(r"C:\Program Files\LyX 2.4")),
    ("lyx23", Path(r"C:\Program Files (x86)\LyX 2.3")),
]


def _run(cmd: list[str], cwd: Path, env: dict[str, str], timeout: int = 180) -> tuple[int, str, str]:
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
    return p.returncode, p.stdout, p.stderr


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
        rc_cfg, _, err_cfg = _run([str(py_exe), str(cfg_py)], ud, env_cfg)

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
        rc_pdf, _, err_pdf = _run([str(lyx_exe), "-userdir", str(ud), "-f", "all", "--export", "pdf4", ENH_LYX.name], work, env_run)
        rc_rt, _, err_rt = _run([str(lyx_exe), "-userdir", str(ud), "-f", "all", "-E", "lyx", "rt_enh.lyx", ENH_LYX.name], work, env_run)
        rc_rtpdf, _, err_rtpdf = _run([str(lyx_exe), "-userdir", str(ud), "-f", "all", "--export", "pdf4", "rt_enh.lyx"], work, env_run)

        pdf_ok = (work / "paper_enhanced_xelatex.pdf").is_file() and (work / "rt_enh.pdf").is_file()
        all_err = "\n".join(s.strip() for s in (err_tex, err_pdf, err_rt, err_rtpdf) if s.strip())
        ok = (rc_cfg == 0 and rc_tex == 0 and rc_pdf == 0 and rc_rt == 0 and rc_rtpdf == 0 and pdf_ok and not all_err)
        return {
            "id": f"v11_module_{tag}",
            "status": "PASS" if ok else "FAIL",
            "rc_cfg": rc_cfg,
            "rc_tex": rc_tex,
            "rc_pdf": rc_pdf,
            "rc_rt": rc_rt,
            "rc_rtpdf": rc_rtpdf,
            "pdf_ok": pdf_ok,
            "stderr": all_err[:500],
        }


def main() -> int:
    out = [verify_lyx_installation(tag, d) for tag, d in LYX_CANDIDATES]
    print(json.dumps(out, ensure_ascii=False, indent=2))
    fails = [r for r in out if r["status"] == "FAIL"]
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
