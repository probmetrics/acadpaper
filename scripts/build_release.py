#!/usr/bin/env python3
"""Build and independently verify acadpaper release archives from single source tex/latex/acadpaper/.

Generates into dist/:
  1. acadpaper-tds-v1.0.0.zip            (TDS tree: tex/latex/acadpaper/ + doc/latex/acadpaper/)
  2. acadpaper-latex-xelatex-v1.0.0.zip  (Self-contained flat XeLaTeX starter bundle)
  3. acadpaper-latex-pdflatex-v1.0.0.zip (Self-contained flat pdfLaTeX starter bundle)
  4. acadpaper-lyx-xelatex-v1.0.0.zip    (Self-contained flat XeLaTeX LyX 544 bundle + optional-module/)
  5. acadpaper-lyx-pdflatex-v1.0.0.zip   (Self-contained flat pdfLaTeX LyX 544 bundle + optional-module/)
  6. SHA256SUMS.txt

With --verify, runs full independent empty-directory unpack & compile checks WITHOUT
injecting the development repository onto TEXINPUTS:
  - Zip content hygiene audit (zero forbidden filenames, paths, private texts, font binaries)
  - TDS unpack to isolated temp TEXMFHOME + compile from outside tree + .fls path verification
  - Flat TeX Xe/pdf unpack to empty temp dir + BibTeX convergence + .fls path verification
  - Flat LyX Xe/pdf unpack to empty temp dir + real LyX 2.4.4 -e xetex/pdflatex & -e pdf4/pdf2
  - Negative missing-module trap test: deletes acadpaper-palette.sty from a disposable unpack
    and asserts that the verifier catches the missing file cleanly.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
STY_DIR = REPO_ROOT / "tex" / "latex" / "acadpaper"
TESTS_DIR = REPO_ROOT / "tests"
LYX_EXE = Path(r"C:\Program Files\LyX 2.4\bin\LyX.exe")

if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

import check_repo_hygiene
import run_m1
import run_matrix

VERSION = "1.0.0"

FORBIDDEN_ZIP_PATTERNS = (
    "acadpaper_technical_design.md",
    "acadpaper_development_plan.md",
    "design_audit",
    "design_plan_review",
    "paper_pdflatex_minion.lyx",
    ".otf",
    ".ttf",
    ".pfb",
    ".tfm",
    ".vf",
)


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def _add_file(zf: zipfile.ZipFile, src: Path, arcname: str) -> None:
    if not src.is_file():
        raise FileNotFoundError(f"Required release input missing: {src}")
    zf.write(src, arcname=arcname)


def build_archives(dist_dir: Path) -> dict[str, Path]:
    dist_dir.mkdir(parents=True, exist_ok=True)
    sty_files = sorted(STY_DIR.glob("*.sty"))
    if len(sty_files) != 14:
        raise RuntimeError(f"Expected 14 runtime .sty files in {STY_DIR}, found {len(sty_files)}")

    archives: dict[str, Path] = {}

    # 1. TDS archive
    tds_zip = dist_dir / f"acadpaper-tds-v{VERSION}.zip"
    with zipfile.ZipFile(tds_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for sf in sty_files:
            _add_file(zf, sf, f"tex/latex/acadpaper/{sf.name}")
        for doc_src, arc in (
            (REPO_ROOT / "LICENSE", "doc/latex/acadpaper/LICENSE"),
            (REPO_ROOT / "CHANGELOG.md", "doc/latex/acadpaper/CHANGELOG.md"),
            (REPO_ROOT / "README.md", "doc/latex/acadpaper/README.md"),
            (REPO_ROOT / "README_zh.md", "doc/latex/acadpaper/README_zh.md"),
            (REPO_ROOT / "docs" / "user-guide.md", "doc/latex/acadpaper/user-guide.md"),
            (REPO_ROOT / "docs" / "layouts.md", "doc/latex/acadpaper/layouts.md"),
            (REPO_ROOT / "docs" / "fonts.md", "doc/latex/acadpaper/fonts.md"),
            (REPO_ROOT / "docs" / "lyx-guide.md", "doc/latex/acadpaper/lyx-guide.md"),
            (REPO_ROOT / "templates" / "lyx" / "modules" / "acadpaper.module", "doc/latex/acadpaper/lyx/acadpaper.module"),
        ):
            _add_file(zf, doc_src, arc)
    archives["tds"] = tds_zip

    # 2 & 3. Flat self-contained TeX bundles (XeLaTeX & pdfLaTeX)
    for eng in ("xelatex", "pdflatex"):
        zpath = dist_dir / f"acadpaper-latex-{eng}-v{VERSION}.zip"
        with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            _add_file(zf, REPO_ROOT / "templates" / "latex" / f"paper_{eng}.tex", f"paper_{eng}.tex")
            _add_file(zf, REPO_ROOT / "templates" / "latex" / "refs.bib", "refs.bib")
            if eng == "xelatex":
                _add_file(zf, REPO_ROOT / "templates" / "latex" / "paper_minimal_cover.tex", "paper_minimal_cover.tex")
            _add_file(zf, REPO_ROOT / "examples" / "tables" / "empirical_reg_sample.tex", "examples/empirical_reg_sample.tex")
            for sf in sty_files:
                _add_file(zf, sf, sf.name)
            _add_file(zf, REPO_ROOT / "LICENSE", "LICENSE")
            _add_file(zf, REPO_ROOT / "README_zh.md", "README_zh.md")
            _add_file(zf, REPO_ROOT / "docs" / "user-guide.md", "user-guide.md")
        archives[f"latex_{eng}"] = zpath

    # 4 & 5. Flat self-contained LyX bundles (XeLaTeX & pdfLaTeX)
    for eng in ("xelatex", "pdflatex"):
        zpath = dist_dir / f"acadpaper-lyx-{eng}-v{VERSION}.zip"
        with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            _add_file(zf, REPO_ROOT / "templates" / "lyx" / f"paper_{eng}.lyx", f"paper_{eng}.lyx")
            _add_file(zf, REPO_ROOT / "templates" / "lyx" / "refs.bib", "refs.bib")
            for sf in sty_files:
                _add_file(zf, sf, sf.name)
            _add_file(zf, REPO_ROOT / "LICENSE", "LICENSE")
            _add_file(zf, REPO_ROOT / "docs" / "lyx-guide.md", "lyx-guide.md")
            _add_file(zf, REPO_ROOT / "templates" / "lyx" / "modules" / "acadpaper.module", "optional-module/acadpaper.module")
            _add_file(zf, REPO_ROOT / "examples" / "tables" / "empirical_reg_sample.tex", "optional-module/empirical_reg_sample.tex")
            if eng == "xelatex":
                _add_file(zf, REPO_ROOT / "templates" / "lyx" / "paper_enhanced_xelatex.lyx", "optional-module/paper_enhanced_xelatex.lyx")
        archives[f"lyx_{eng}"] = zpath

    # Checksums
    lines = [f"{_sha256(p)}  {p.name}" for p in archives.values()]
    (dist_dir / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return archives


def _clean_env_without_repo() -> dict[str, str]:
    """Environment stripped of any repo TEXINPUTS so unpacked archives MUST be 100% self-contained."""
    env = os.environ.copy()
    env.pop("TEXINPUTS", None)
    return env


def _fls_sty_paths(work_dir: Path, stem: str) -> list[str]:
    fls = work_dir / f"{stem}.fls"
    if not fls.is_file():
        return []
    hits = []
    for ln in fls.read_text(encoding="utf-8", errors="replace").splitlines():
        if ln.startswith("INPUT ") and "acadpaper" in ln and ln.strip().endswith(".sty"):
            hits.append(ln[6:].strip())
    return sorted(set(hits))


def verify_archives(archives: dict[str, Path], dist_dir: Path) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    repo_norm = str(REPO_ROOT.resolve()).replace("\\", "/").lower()

    # 1. Hygiene check on EVERY archive member
    for key, zpath in archives.items():
        with zipfile.ZipFile(zpath, "r") as zf:
            names = zf.namelist()
            bad_names = [n for n in names if any(p in n.lower() for p in FORBIDDEN_ZIP_PATTERNS)]
            with tempfile.TemporaryDirectory(prefix=f"acad_hyg_{key}_") as td:
                td_p = Path(td)
                zf.extractall(td_p)
                extracted = [p for p in td_p.rglob("*") if p.is_file()]
                hyg = check_repo_hygiene.check_paths(td_p, extracted)
        ok = (not bad_names) and hyg["ok"]
        checks.append(
            {
                "id": f"zip_hygiene_{key}",
                "archive": zpath.name,
                "sha256": _sha256(zpath),
                "file_count": len(names),
                "verdict": "PASS" if ok else "FAIL",
                "bad_names": bad_names,
                "hygiene_violations": hyg["content_violations"] + hyg["name_violations"],
            }
        )

    # 2. TDS independent unpack to temp TEXMFHOME + compile from OUTSIDE tree
    with tempfile.TemporaryDirectory(prefix="acad_tds_home_") as td_home, tempfile.TemporaryDirectory(prefix="acad_tds_doc_") as td_doc:
        home_p = Path(td_home)
        doc_p = Path(td_doc)
        with zipfile.ZipFile(archives["tds"], "r") as zf:
            zf.extractall(home_p)
        env_tds = _clean_env_without_repo()
        # Use recursive TDS path (tex/latex//) so kpathsea truly traverses tex/latex/acadpaper/ hierarchy!
        tds_root = str((home_p / "tex" / "latex").resolve())
        env_tds["TEXINPUTS"] = tds_root + "//" + os.pathsep + env_tds.get("TEXINPUTS", "")
        kp = subprocess.run(["kpsewhich", "acadpaper.sty"], env=env_tds, capture_output=True, text=True, timeout=30)
        resolved = kp.stdout.strip().replace("\\", "/")
        in_tds = (home_p / "tex" / "latex" / "acadpaper").resolve().as_posix().lower() in resolved.lower() and repo_norm not in resolved.lower()

        probe = doc_p / "tds_probe.tex"
        probe.write_text(
            "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
            "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
            "\\begin{document}\\title{TDS 独立验证}\\author{甲}\\date{}\\maketitle\n"
            "\\begin{abstract}验证 TDS 树外独立编译。\\end{abstract}\\section{引言}正文。\\end{document}\n",
            encoding="utf-8",
        )
        res = run_matrix.compile_tex_isolated("xelatex", probe, doc_p, env=env_tds)
        fls_hits = _fls_sty_paths(doc_p, "tds_probe")
        fls_clean = bool(fls_hits) and all(repo_norm not in h.replace("\\", "/").lower() for h in fls_hits)
        ok_tds = in_tds and res["returncode"] == 0 and res["converged"] and (not run_m1._check_clean_log(res["log"])) and fls_clean
        checks.append(
            {
                "id": "unpack_verify_tds_outside_tree",
                "verdict": "PASS" if ok_tds else "FAIL",
                "resolved_in_temp_tds": in_tds,
                "fls_sty_count": len(fls_hits),
                "fls_zero_repo_leak": fls_clean,
                "issues": run_m1._check_clean_log(res["log"]),
            }
        )

    # 3. Flat TeX bundles (Xe & pdf): unpack in isolated empty dir outside repo, NO repo TEXINPUTS!
    for eng in ("xelatex", "pdflatex"):
        with tempfile.TemporaryDirectory(prefix=f"acad_flat_tex_{eng}_") as td:
            td_p = Path(td)
            with zipfile.ZipFile(archives[f"latex_{eng}"], "r") as zf:
                zf.extractall(td_p)
            env_clean = _clean_env_without_repo()
            src = td_p / f"paper_{eng}.tex"
            res = run_matrix.compile_tex_isolated(eng, src, td_p, env=env_clean, bib_backend="biber")
            fls_hits = _fls_sty_paths(td_p, f"paper_{eng}")
            fls_clean = bool(fls_hits) and all(repo_norm not in h.replace("\\", "/").lower() for h in fls_hits)
            issues = run_m1._check_clean_log(res["log"])
            ok_ft = res["returncode"] == 0 and res["converged"] and res["bib_rc"] == 0 and fls_clean and (not issues)
            checks.append(
                {
                    "id": f"unpack_verify_flat_latex_{eng}",
                    "verdict": "PASS" if ok_ft else "FAIL",
                    "fls_sty_count": len(fls_hits),
                    "fls_zero_repo_leak": fls_clean,
                    "bib_rc": res["bib_rc"],
                    "issues": issues,
                }
            )

    # 4. Flat LyX bundles (Xe & pdf): unpack in isolated empty dir outside repo with ZERO TEXINPUTS!
    for eng, src_fmt, pdf_fmt in (("xelatex", "xetex", "pdf4"), ("pdflatex", "pdflatex", "pdf2")):
        with tempfile.TemporaryDirectory(prefix=f"acad_flat_lyx_{eng}_") as td:
            td_p = Path(td)
            with zipfile.ZipFile(archives[f"lyx_{eng}"], "r") as zf:
                zf.extractall(td_p)
            env_clean = _clean_env_without_repo()
            lyx_f = td_p / f"paper_{eng}.lyx"

            def _run_lyx_safe(args: list[str], timeout_s: int) -> subprocess.CompletedProcess:
                last_p = None
                for attempt in range(2):
                    if attempt > 0:
                        time.sleep(2.0)
                    else:
                        time.sleep(1.0)
                    last_p = subprocess.run(
                        [str(LYX_EXE)] + args,
                        cwd=str(td_p),
                        env=env_clean,
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        errors="replace",
                        timeout=timeout_s,
                    )
                    if last_p.returncode == 0:
                        return last_p
                assert last_p is not None
                return last_p

            p1 = _run_lyx_safe(["-f", "all", "-e", src_fmt, str(lyx_f)], 180)
            exp_tex = lyx_f.with_suffix(".tex")
            comp = run_matrix.compile_tex_isolated(eng, exp_tex, td_p, env=env_clean, bib_backend="biber") if (p1.returncode == 0 and exp_tex.is_file()) else {"returncode": 1, "converged": False, "bib_rc": 1, "log": ""}
            fls_hits = _fls_sty_paths(td_p, f"paper_{eng}")
            fls_clean = bool(fls_hits) and all(repo_norm not in h.replace("\\", "/").lower() for h in fls_hits)
            issues = run_m1._check_clean_log(comp.get("log", "")) if comp.get("log") else ["lyx_export_failed"]
            for stale_ext in (".pdf", ".aux", ".bbl", ".bcf", ".blg", ".log", ".fls", ".out", ".run.xml", ".tex"):
                stale_f = lyx_f.with_suffix(stale_ext)
                if stale_f.exists():
                    stale_f.unlink()
            p2 = _run_lyx_safe(["-f", "all", "-e", pdf_fmt, str(lyx_f)], 240)
            pdf_out = lyx_f.with_suffix(".pdf")
            ok_fl = p1.returncode == 0 and comp["returncode"] == 0 and comp.get("converged") and comp.get("bib_rc") == 0 and fls_clean and (not issues) and p2.returncode == 0 and pdf_out.is_file()
            checks.append(
                {
                    "id": f"unpack_verify_flat_lyx_{eng}",
                    "verdict": "PASS" if ok_fl else "FAIL",
                    "zero_texinputs_env": True,
                    "rc_src_export": p1.returncode,
                    "rc_pdf_export": p2.returncode,
                    "fls_zero_repo_leak": fls_clean,
                    "issues": issues,
                }
            )

    # 4b. Flat LyX enhanced module independent unpack & compile (optional-module/acadpaper.module + paper_enhanced_xelatex.lyx)
    with tempfile.TemporaryDirectory(prefix="acad_flat_lyx_enh_") as td, tempfile.TemporaryDirectory(prefix="acad_lyx_udir_") as ud:
        td_p = Path(td)
        ud_p = Path(ud)
        with zipfile.ZipFile(archives["lyx_xelatex"], "r") as zf:
            zf.extractall(td_p)
        (ud_p / "layouts").mkdir(parents=True, exist_ok=True)
        shutil.copy2(td_p / "optional-module" / "acadpaper.module", ud_p / "layouts" / "acadpaper.module")
        enh_lyx = td_p / "paper_enhanced_xelatex.lyx"
        shutil.copy2(td_p / "optional-module" / "paper_enhanced_xelatex.lyx", enh_lyx)
        env_clean = _clean_env_without_repo()
        lyx_root = LYX_EXE.parent.parent
        py_exe = lyx_root / "Python" / "python.exe"
        cfg_py = lyx_root / "Resources" / "configure.py"
        env_cfg = env_clean.copy()
        env_cfg["PATH"] = str(lyx_root / "bin") + os.pathsep + str(lyx_root / "Python") + os.pathsep + env_cfg.get("PATH", "")
        p_cfg = subprocess.run([str(py_exe), str(cfg_py)], cwd=str(ud_p), env=env_cfg, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
        p_exp = subprocess.run([str(LYX_EXE), "-userdir", str(ud_p), "-f", "all", "-e", "xetex", str(enh_lyx)], cwd=str(td_p), env=env_clean, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
        exp_tex = enh_lyx.with_suffix(".tex")
        comp_enh = run_matrix.compile_tex_isolated("xelatex", exp_tex, td_p, env=env_clean, bib_backend="biber") if (p_exp.returncode == 0 and exp_tex.is_file()) else {"returncode": 1, "converged": False, "bib_rc": 1, "log": ""}
        fls_hits = _fls_sty_paths(td_p, "paper_enhanced_xelatex")
        fls_clean = bool(fls_hits) and all(repo_norm not in h.replace("\\", "/").lower() for h in fls_hits)
        issues_enh = run_m1._check_clean_log(comp_enh.get("log", "")) if comp_enh.get("log") else ["lyx_enhanced_export_failed"]
        ok_enh = p_cfg.returncode == 0 and p_exp.returncode == 0 and comp_enh["returncode"] == 0 and comp_enh.get("converged") and comp_enh.get("bib_rc") == 0 and fls_clean and (not issues_enh)
        checks.append(
            {
                "id": "unpack_verify_flat_lyx_enhanced_module",
                "verdict": "PASS" if ok_enh else "FAIL",
                "rc_reconfigure": p_cfg.returncode,
                "rc_src_export": p_exp.returncode,
                "bib_rc": comp_enh.get("bib_rc", 1),
                "fls_zero_repo_leak": fls_clean,
                "issues": issues_enh,
            }
        )

    # 5. Negative missing-module trap test (Plan Section 7 M5.2): delete acadpaper-palette.sty from a disposable unpack!
    with tempfile.TemporaryDirectory(prefix="acad_missing_mod_trap_") as td:
        td_p = Path(td)
        with zipfile.ZipFile(archives["latex_xelatex"], "r") as zf:
            zf.extractall(td_p)
        victim = td_p / "acadpaper-palette.sty"
        victim.unlink()
        env_clean = _clean_env_without_repo()
        res_trap = run_matrix.compile_tex_isolated("xelatex", td_p / "paper_xelatex.tex", td_p, env=env_clean)
        caught = (res_trap["returncode"] != 0) and run_m1._log_contains(res_trap["log"], "acadpaper-palette.sty")
        checks.append(
            {
                "id": "negative_trap_missing_private_module_detected",
                "verdict": "PASS" if caught else "FAIL",
                "deleted_module": "acadpaper-palette.sty",
                "rc": res_trap["returncode"],
                "error_mentions_missing_file": caught,
            }
        )

    rep = {
        "version": VERSION,
        "archives": {k: {"filename": v.name, "bytes": v.stat().st_size, "sha256": _sha256(v)} for k, v in archives.items()},
        "checks": checks,
        "failed": sum(1 for c in checks if c["verdict"] != "PASS"),
    }
    (dist_dir / "release_verification_report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    return rep


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build and independently verify acadpaper release zips.")
    parser.add_argument("--dist", default="dist")
    parser.add_argument("--verify", action="store_true", help="Run independent empty-dir unpack, compile, and negative trap tests")
    args = parser.parse_args(argv)
    dist_dir = REPO_ROOT / args.dist
    archives = build_archives(dist_dir)
    print("Built archives:")
    for k, p in archives.items():
        print(f"  {k:16s} -> {p.name} ({p.stat().st_size:,} bytes, SHA256={_sha256(p)[:16]})")
    if args.verify:
        rep = verify_archives(archives, dist_dir)
        print(f"\n=== Release Verification ({len(rep['checks'])} checks) ===")
        for c in rep["checks"]:
            print(f"  {c['id']:48s} : {c['verdict']}")
        print(f"\nFailed: {rep['failed']} | Report: {dist_dir / 'release_verification_report.json'}")
        return 0 if rep["failed"] == 0 else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
