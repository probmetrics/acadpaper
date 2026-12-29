#!/usr/bin/env python3
"""Isolated test harness & M0 verification runner for acadpaper.

Implements:
  - Per-case clean empty build directories under tests/_runs/<run_id>/<case>/
  - Mandatory -no-shell-escape -interaction=nonstopmode -halt-on-error -recorder
  - Output freshness, .fls path verification, 6-pass convergence cap
  - Five-state verdict taxonomy: PASS, EXPECTED_REJECT, EXPECTED_FALLBACK, FAIL, UNVERIFIED
  - Suites: env, hygiene, selfcheck, p0, probes, all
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

# Allow sibling imports from tests/
TESTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TESTS_DIR.parent
FIXTURES_DIR = TESTS_DIR / "fixtures"
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

import audit_lyx_struct
import audit_pdf_fonts
import check_env
import check_repo_hygiene

NEWLABEL_RE = re.compile(r"\\newlabel\{([^}]+)\}\{\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}\}")
TBL_DIFF_RE = re.compile(r"ACAD-TBL-DIFF:([^:]+):([-+]?[0-9.]+)pt")
HBOX_RE = re.compile(r"ACAD-HBOX:([^:]+):([0-9.]+)pt")
RULECOLOR_RE = re.compile(r"ACAD-RULECOLOR:([^:]+):(.*)")
DEF_PROBE_RE = re.compile(r"ACAD-DEF-PROBE:([^:]+):(FOUND|MISSING)")
TFM_PROBE_RE = re.compile(r"ACAD-TFM-PROBE:([^:]+):(FOUND|MISSING)")


def _sha256_file(path: Path) -> str:
    if not path.is_file():
        return ""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compile_tex_isolated(
    engine: str,
    tex_source: Path,
    work_dir: Path,
    *,
    wrapper_preamble: str = "",
    extra_files: list[Path] | None = None,
    env: dict[str, str] | None = None,
    max_passes: int = 6,
    bib_backend: str | None = None,
    timeout: int = 90,
) -> dict[str, Any]:
    work_dir.mkdir(parents=True, exist_ok=True)
    if not tex_source.is_file():
        return {
            "returncode": None,
            "error_kind": "MISSING_INPUT",
            "pdf": None,
            "pdf_fresh": False,
            "log": "",
            "aux_labels": [],
            "fls_inputs": [],
            "passes": 0,
            "converged": False,
        }

    copied_src = work_dir / tex_source.name
    if tex_source.resolve() != copied_src.resolve():
        shutil.copy2(tex_source, copied_src)
    for ef in extra_files or []:
        if ef.is_file():
            dst_ef = work_dir / ef.name
            if ef.resolve() != dst_ef.resolve():
                shutil.copy2(ef, dst_ef)

    if wrapper_preamble:
        driver = work_dir / "driver.tex"
        driver.write_text(f"{wrapper_preamble}\n\\input{{{copied_src.name}}}\n", encoding="utf-8")
        target = driver
    else:
        target = copied_src

    jobname = target.stem
    pdf_path = work_dir / f"{jobname}.pdf"
    log_path = work_dir / f"{jobname}.log"
    aux_path = work_dir / f"{jobname}.aux"
    fls_path = work_dir / f"{jobname}.fls"
    bbl_path = work_dir / f"{jobname}.bbl"
    bcf_path = work_dir / f"{jobname}.bcf"

    start_ts = time.time() - 0.5
    cmd = [engine, "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", "-recorder", target.name]

    last_rc: int | None = None
    last_stdout = ""
    last_stderr = ""
    passes = 0
    converged = False
    prev_aux_hash = ""
    prev_bcf_hash = ""
    bib_runs = 0
    bib_rc: int | None = None

    for p in range(1, max_passes + 1):
        passes = p
        proc = subprocess.run(
            cmd,
            cwd=str(work_dir),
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
        if last_rc != 0:
            break

        cur_aux_hash = _sha256_file(aux_path)
        cur_bcf_hash = _sha256_file(bcf_path)

        # Trigger bibliography backend on control-file changes when requested (up to 2 times for late-pass changes)
        if bib_backend == "bibtex" and cur_aux_hash and cur_aux_hash != prev_aux_hash and bib_runs < 2:
            bproc = subprocess.run(["bibtex", jobname], cwd=str(work_dir), capture_output=True, text=True, env=env, timeout=60)
            bib_runs += 1
            bib_rc = bproc.returncode
            if bib_rc != 0:
                last_rc = bib_rc
                break
            prev_aux_hash = cur_aux_hash
            continue
        if bib_backend == "biber" and cur_bcf_hash and cur_bcf_hash != prev_bcf_hash and bib_runs < 2:
            bproc = subprocess.run(["biber", jobname], cwd=str(work_dir), capture_output=True, text=True, env=env, timeout=60)
            bib_runs += 1
            bib_rc = bproc.returncode
            if bib_rc != 0:
                last_rc = bib_rc
                break
            prev_bcf_hash = cur_bcf_hash
            continue

        log_text_now = log_path.read_text(encoding="utf-8", errors="replace") if log_path.is_file() else last_stdout
        needs_rerun = any(
            pat in log_text_now
            for pat in (
                "Rerun to get cross-references right",
                "Rerun to get outlines right",
                "Label(s) may have changed",
                "Please (re)run Biber",
            )
        )
        if p >= 2 and cur_aux_hash == prev_aux_hash and not needs_rerun:
            converged = True
            break
        if p == 1 and not needs_rerun and not aux_path.is_file():
            converged = True
            break
        prev_aux_hash = cur_aux_hash
        prev_bcf_hash = cur_bcf_hash

    log_text = log_path.read_text(encoding="utf-8", errors="replace") if log_path.is_file() else (last_stdout + "\n" + last_stderr)
    pdf_exists = pdf_path.is_file() and pdf_path.stat().st_size > 0
    pdf_fresh = pdf_exists and (pdf_path.stat().st_mtime >= start_ts)

    fls_inputs: list[str] = []
    if fls_path.is_file():
        for line in fls_path.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("INPUT "):
                fls_inputs.append(line[6:].strip())

    aux_labels: list[dict[str, str]] = []
    if aux_path.is_file():
        for m in NEWLABEL_RE.finditer(aux_path.read_text(encoding="utf-8", errors="replace")):
            aux_labels.append(
                {
                    "label": m.group(1),
                    "display": m.group(2),
                    "page": m.group(3),
                    "title": m.group(4),
                    "dest": m.group(5),
                }
            )

    tbl_diffs = {m.group(1): float(m.group(2)) for m in TBL_DIFF_RE.finditer(log_text)}
    hboxes = {m.group(1): float(m.group(2)) for m in HBOX_RE.finditer(log_text)}
    rulecolors = {m.group(1): m.group(2).strip() for m in RULECOLOR_RE.finditer(log_text)}
    def_probes = {m.group(1): m.group(2) for m in DEF_PROBE_RE.finditer(log_text)}
    tfm_probes = {m.group(1): m.group(2) for m in TFM_PROBE_RE.finditer(log_text)}

    overfull_h = re.findall(r"Overfull \\hbox \(([0-9.]+)pt too wide\)", log_text)
    overfull_v = re.findall(r"Overfull \\vbox \(([0-9.]+)pt too high\)", log_text)

    return {
        "cmd": " ".join(cmd),
        "returncode": last_rc,
        "passes": passes,
        "converged": converged,
        "bib_ran": bib_runs > 0,
        "bib_runs": bib_runs,
        "bib_rc": bib_rc,
        "bbl_fresh": bbl_path.is_file() and bbl_path.stat().st_mtime >= start_ts,
        "pdf": str(pdf_path) if pdf_exists else None,
        "pdf_fresh": pdf_fresh,
        "log_path": str(log_path) if log_path.is_file() else None,
        "log": log_text,
        "stdout_stderr_tail": (last_stdout + "\n" + last_stderr)[-600:],
        "fls_hits_copy": any(copied_src.name in p for p in fls_inputs),
        "fls_count": len(fls_inputs),
        "aux_labels": aux_labels,
        "tbl_diffs_pt": tbl_diffs,
        "hboxes_pt": hboxes,
        "rulecolors": rulecolors,
        "def_probes": def_probes,
        "tfm_probes": tfm_probes,
        "overfull_hbox_pt": [float(x) for x in overfull_h],
        "overfull_vbox_pt": [float(x) for x in overfull_v],
    }


def run_selfchecks(run_dir: Path) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []

    # Self-check 1: Missing input file must be diagnosed explicitly as MISSING_INPUT
    sc1 = compile_tex_isolated("xelatex", FIXTURES_DIR / "does_not_exist_999.tex", run_dir / "sc_missing_input")
    ok1 = sc1.get("error_kind") == "MISSING_INPUT" and not sc1["pdf_fresh"]
    results.append({"id": "SC1_missing_input", "verdict": "PASS" if ok1 else "FAIL", "detail": sc1.get("error_kind")})

    # Self-check 2: Stale PDF pre-planted before failing compile must NOT be treated as fresh PASS
    sc2_dir = run_dir / "sc_stale_pdf"
    sc2_dir.mkdir(parents=True, exist_ok=True)
    stale_pdf = sc2_dir / "p0_n1_pdflatex_fandol_class.pdf"
    stale_pdf.write_bytes(b"%PDF-1.4\n% stale pre-existing artifact\n")
    old_t = time.time() - 3600
    os.utime(stale_pdf, (old_t, old_t))
    sc2 = compile_tex_isolated("pdflatex", FIXTURES_DIR / "p0_n1_pdflatex_fandol_class.tex", sc2_dir)
    ok2 = (sc2["returncode"] != 0) and (not sc2["pdf_fresh"])
    results.append(
        {
            "id": "SC2_stale_pdf_trap",
            "verdict": "PASS" if ok2 else "FAIL",
            "detail": f"rc={sc2['returncode']}, pdf_fresh={sc2['pdf_fresh']}",
        }
    )

    # Self-check 3: LyX auditor must pass valid 544 fixture and fail broken fixed-width + unclosed inset fixture
    lyx_ok = audit_lyx_struct.audit_lyx_file(
        FIXTURES_DIR / "p0_sample_valid.lyx", require_relative_widths=True, forbid_ert=True, expected_format="544"
    )
    bad_lyx = run_dir / "sc_bad.lyx"
    bad_lyx.write_text(
        (FIXTURES_DIR / "p0_sample_valid.lyx")
        .read_text(encoding="utf-8")
        .replace('width="14line%"', 'width="2.4cm"')
        .replace("\\end_layout\n\n\\end_body", "\\end_body"),
        encoding="utf-8",
    )
    lyx_bad = audit_lyx_struct.audit_lyx_file(bad_lyx, require_relative_widths=True, expected_format="544")
    bad_codes = {e["code"] for e in lyx_bad["errors"]}
    ok3 = lyx_ok["ok"] and (not lyx_bad["ok"]) and ("FIXED_TABLE_COLUMN_WIDTH" in bad_codes) and ("UNCLOSED_LAYOUT" in bad_codes)
    results.append(
        {
            "id": "SC3_lyx_auditor_pos_neg",
            "verdict": "PASS" if ok3 else "FAIL",
            "detail": f"valid_ok={lyx_ok['ok']}, bad_codes={sorted(bad_codes)}",
        }
    )

    # Self-check 4: Hygiene checker must catch forbidden blueprint/font filename in synthetic archive
    bad_zip = run_dir / "sc_bad_release.zip"
    import zipfile

    with zipfile.ZipFile(bad_zip, "w") as zf:
        zf.writestr("acadpaper_design_audit.md", "private path " + "C:/" + "Users/demo/secret")
        zf.writestr("MinionPro-Regular.otf", b"fake-font-bytes")
    hyg_bad = check_repo_hygiene.check_zip_archive(bad_zip)
    ok4 = (not hyg_bad["ok"]) and len(hyg_bad["name_violations"]) == 2 and len(hyg_bad["content_violations"]) >= 1
    results.append(
        {
            "id": "SC4_hygiene_archive_trap",
            "verdict": "PASS" if ok4 else "FAIL",
            "detail": f"name_v={len(hyg_bad['name_violations'])}, content_v={len(hyg_bad['content_violations'])}",
        }
    )

    # Self-check 5: Missing BibTeX database must fail backend and NOT falsely produce a fresh populated .bbl
    sc5_dir = run_dir / "sc_missing_bbl"
    sc5_dir.mkdir(parents=True, exist_ok=True)
    sc5_tex = sc5_dir / "missing_bib.tex"
    sc5_tex.write_text(
        "\\documentclass{article}\n\\usepackage[authoryear]{natbib}\n\\begin{document}\n"
        "Cite \\citep{nonexistent_key_999}.\n\\bibliographystyle{plainnat}\n\\bibliography{nonexistent_db_999}\n\\end{document}\n",
        encoding="utf-8",
    )
    sc5 = compile_tex_isolated("pdflatex", sc5_tex, sc5_dir / "work", bib_backend="bibtex")
    ok5 = sc5["bib_ran"] and (sc5["bib_rc"] != 0)
    results.append(
        {
            "id": "SC5_missing_bib_backend_trap",
            "verdict": "PASS" if ok5 else "FAIL",
            "detail": f"bib_ran={sc5['bib_ran']}, bib_rc={sc5['bib_rc']}",
        }
    )

    return results


def run_p0_suite(run_dir: Path) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []

    def rec(cid: str, verdict: str, engine: str, detail: dict[str, Any]) -> None:
        results.append({"id": cid, "engine": engine, "verdict": verdict, "detail": detail})

    # --- Group N1: Class loading ---
    r = compile_tex_isolated("pdflatex", FIXTURES_DIR / "p0_n1_pdflatex_fandol_class.tex", run_dir / "p0_n1_class")
    marker_absent = "ACAD-P0-CLASS-RETURNED" not in r["log"]
    mentions_fandol = "fandol" in r["log"].lower()
    ok = (r["returncode"] != 0) and marker_absent and mentions_fandol
    rec(
        "P0_N1_fandol_class_reject",
        "EXPECTED_REJECT" if ok else "FAIL",
        "pdflatex",
        {"rc": r["returncode"], "marker_absent": marker_absent, "mentions_fandol": mentions_fandol},
    )

    r = compile_tex_isolated("pdflatex", FIXTURES_DIR / "p0_n1_pdflatex_fandol_late.tex", run_dir / "p0_n1_late")
    marker_present = "ACAD-P0-CLASS-RETURNED" in r["log"]
    mentions_fandol = "fandol" in r["log"].lower()
    ok = (r["returncode"] != 0) and marker_present and mentions_fandol
    rec(
        "P0_N1_fandol_late_reject",
        "EXPECTED_REJECT" if ok else "FAIL",
        "pdflatex",
        {"rc": r["returncode"], "marker_present": marker_present, "mentions_fandol": mentions_fandol},
    )

    r = compile_tex_isolated("pdflatex", FIXTURES_DIR / "p0_n1_pdflatex_none_pos.tex", run_dir / "p0_n1_pos")
    pdf_txt_ok = False
    if r["returncode"] == 0 and r["pdf"]:
        pop = audit_pdf_fonts.extract_poppler_text(Path(r["pdf"]))
        pdf_txt_ok = pop["ok"] and ("中文后置加载正向对照" in pop["text"])
    ok = (r["returncode"] == 0) and ("ACAD-P0-CLASS-RETURNED" in r["log"]) and pdf_txt_ok and r["fls_hits_copy"]
    rec(
        "P0_N1_none_pos",
        "PASS" if ok else "FAIL",
        "pdflatex",
        {"rc": r["returncode"], "pdf_txt_ok": pdf_txt_ok, "fls_hits_copy": r["fls_hits_copy"]},
    )

    # --- Group N2: Dependency conflicts (3 neg + 3 pos) ---
    r = compile_tex_isolated("pdflatex", FIXTURES_DIR / "p0_n2a_openbox_neg.tex", run_dir / "p0_n2a_neg")
    ok = (r["returncode"] != 0) and ("\\openbox" in r["log"] and "already defined" in r["log"])
    rec("P0_N2a_openbox_order_neg", "EXPECTED_REJECT" if ok else "FAIL", "pdflatex", {"rc": r["returncode"]})

    r = compile_tex_isolated("pdflatex", FIXTURES_DIR / "p0_n2a_openbox_pos.tex", run_dir / "p0_n2a_pos")
    rec("P0_N2a_openbox_order_pos", "PASS" if (r["returncode"] == 0 and r["pdf_fresh"]) else "FAIL", "pdflatex", {"rc": r["returncode"]})

    r = compile_tex_isolated("pdflatex", FIXTURES_DIR / "p0_n2b_natbib_clash_neg.tex", run_dir / "p0_n2b_neg")
    ok = (r["returncode"] != 0) and ("Option clash for package natbib" in r["log"])
    rec("P0_N2b_natbib_clash_neg", "EXPECTED_REJECT" if ok else "FAIL", "pdflatex", {"rc": r["returncode"]})

    r = compile_tex_isolated("pdflatex", FIXTURES_DIR / "p0_n2b_natbib_clash_pos.tex", run_dir / "p0_n2b_pos")
    rec("P0_N2b_natbib_clash_pos", "PASS" if (r["returncode"] == 0 and r["pdf_fresh"]) else "FAIL", "pdflatex", {"rc": r["returncode"]})

    r = compile_tex_isolated("pdflatex", FIXTURES_DIR / "p0_n2c_natbib_biblatex_neg.tex", run_dir / "p0_n2c_neg")
    ok = (r["returncode"] != 0) and ("Incompatible package 'natbib'" in r["log"])
    rec("P0_N2c_natbib_biblatex_neg", "EXPECTED_REJECT" if ok else "FAIL", "pdflatex", {"rc": r["returncode"]})

    r = compile_tex_isolated("pdflatex", FIXTURES_DIR / "p0_n2c_biblatex_natbibcompat_pos.tex", run_dir / "p0_n2c_pos")
    rec(
        "P0_N2c_biblatex_natbibcompat_pos",
        "PASS" if (r["returncode"] == 0 and r["pdf_fresh"]) else "FAIL",
        "pdflatex",
        {"rc": r["returncode"]},
    )

    # --- Group N3: 149mm tables & colortbl rule-color isolation ---
    r = compile_tex_isolated("xelatex", FIXTURES_DIR / "p0_n3a_fixedcm_overflow_neg.tex", run_dir / "p0_n3a_neg")
    d4 = r["tbl_diffs_pt"].get("fixed4", -999.0)
    d5 = r["tbl_diffs_pt"].get("fixed5", -999.0)
    ok = (r["returncode"] == 0) and (d4 > 30.0) and (d5 > 30.0)
    rec(
        "P0_N3a_fixedcm_149mm_overflow_neg",
        "EXPECTED_REJECT" if ok else "FAIL",
        "xelatex",
        {"rc": r["returncode"], "fixed4_diff_pt": d4, "fixed5_diff_pt": d5},
    )

    r = compile_tex_isolated("xelatex", FIXTURES_DIR / "p0_n3b_4col_6pt_smalloverflow_neg.tex", run_dir / "p0_n3b_neg")
    d4s = r["tbl_diffs_pt"].get("rel4_6pt", -999.0)
    ok = (r["returncode"] == 0) and (0.0 < d4s < 3.0)
    rec(
        "P0_N3b_4col_6pt_small_overflow_neg",
        "EXPECTED_REJECT" if ok else "FAIL",
        "xelatex",
        {"rc": r["returncode"], "rel4_6pt_diff_pt": d4s},
    )

    r = compile_tex_isolated("xelatex", FIXTURES_DIR / "p0_n3c_relwidth_35pt_pos.tex", run_dir / "p0_n3c_pos")
    r4 = r["tbl_diffs_pt"].get("rel4_35pt", 999.0)
    r5 = r["tbl_diffs_pt"].get("rel5_35pt", 999.0)
    rc_init = r["rulecolors"].get("init", "")
    rc_after = r["rulecolors"].get("after_enhanced", "")
    rc_restored = bool(rc_init) and (rc_init == rc_after)
    ok = (r["returncode"] == 0) and (r4 <= 0.0) and (r5 <= 0.0) and rc_restored
    rec(
        "P0_N3c_relwidth_35pt_and_rulecolor_pos",
        "PASS" if ok else "FAIL",
        "xelatex",
        {"rc": r["returncode"], "rel4_35pt_pt": r4, "rel5_35pt_pt": r5, "rulecolor_restored": rc_restored},
    )

    r = compile_tex_isolated("pdflatex", FIXTURES_DIR / "p0_n3d_colortbl_leak_neg.tex", run_dir / "p0_n3d_neg")
    rc_before = r["rulecolors"].get("before", "")
    rc_leaked = r["rulecolors"].get("after_outside_group", "")
    leaked = (r["returncode"] == 0) and bool(rc_before) and (rc_before != rc_leaked) and ("red" in rc_leaked)
    rec(
        "P0_N3d_colortbl_outside_leak_neg",
        "EXPECTED_REJECT" if leaked else "FAIL",
        "pdflatex",
        {"rc": r["returncode"], "before": rc_before, "after": rc_leaked},
    )

    # --- Group N4: Appendix numbering & double-entry guard ---
    r = compile_tex_isolated("xelatex", FIXTURES_DIR / "p0_n4a_native_appendix_wrongnum_neg.tex", run_dir / "p0_n4a_neg")
    eq_a1 = [x for x in r["aux_labels"] if x["label"] == "eq:A1"]
    ok = (r["returncode"] == 0) and bool(eq_a1) and (eq_a1[0]["display"] == "3")
    rec(
        "P0_N4a_native_appendix_wrongnum_neg",
        "EXPECTED_REJECT" if ok else "FAIL",
        "xelatex",
        {"rc": r["returncode"], "eq:A1": eq_a1[0] if eq_a1 else None},
    )

    r = compile_tex_isolated("xelatex", FIXTURES_DIR / "p0_n4b_double_appendix_dupdest_neg.tex", run_dir / "p0_n4b_neg")
    eq_a1 = [x for x in r["aux_labels"] if x["label"] == "eq:A1"]
    eq_b1 = [x for x in r["aux_labels"] if x["label"] == "eq:B1"]
    dup_detected = (
        (r["returncode"] == 0)
        and bool(eq_a1)
        and bool(eq_b1)
        and (eq_a1[0]["display"] == "A1")
        and (eq_b1[0]["display"] == "A1")
        and (eq_a1[0]["dest"] == eq_b1[0]["dest"])
    )
    rec(
        "P0_N4b_posthook_double_appendix_neg",
        "EXPECTED_REJECT" if dup_detected else "FAIL",
        "xelatex",
        {"rc": r["returncode"], "eq:A1": eq_a1[0] if eq_a1 else None, "eq:B1": eq_b1[0] if eq_b1 else None},
    )

    r = compile_tex_isolated("xelatex", FIXTURES_DIR / "p0_n4c_entry_guarded_appendix_pos.tex", run_dir / "p0_n4c_pos")
    eq_a1 = [x for x in r["aux_labels"] if x["label"] == "eq:A1"]
    eq_b1 = [x for x in r["aux_labels"] if x["label"] == "eq:B1"]
    ok = (
        (r["returncode"] == 0)
        and bool(eq_a1)
        and bool(eq_b1)
        and (eq_a1[0]["display"] == "A1")
        and (eq_b1[0]["display"] == "B1")
        and (eq_a1[0]["dest"] == "equation.apx.A.1")
        and (eq_b1[0]["dest"] == "equation.apx.B.1")
    )
    rec(
        "P0_N4c_entry_guarded_appendix_pos",
        "PASS" if ok else "FAIL",
        "xelatex",
        {"rc": r["returncode"], "eq:A1": eq_a1[0] if eq_a1 else None, "eq:B1": eq_b1[0] if eq_b1 else None},
    )

    r = compile_tex_isolated("xelatex", FIXTURES_DIR / "p0_n4d_entry_guarded_reentry_neg.tex", run_dir / "p0_n4d_neg")
    ok = (r["returncode"] != 0) and ("ACAD-APPENDIX-REENTRY" in r["log"])
    rec(
        "P0_N4d_entry_guarded_reentry_neg",
        "EXPECTED_REJECT" if ok else "FAIL",
        "xelatex",
        {"rc": r["returncode"], "has_guard_error": "ACAD-APPENDIX-REENTRY" in r["log"]},
    )

    return results


def run_probes_suite(run_dir: Path) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []

    # 1. XeLaTeX Yinshui 21-footnote probes across 4 modes
    xe_modes = [
        ("M0_probe_xe_forced_cjk", "forced_cjk", ["YinshuiSong", "LibertinusSerif"]),
        ("M0_probe_xe_actualtext", "actualtext", ["YinshuiSong", "LibertinusSerif"]),
        ("M0_probe_xe_libertinus_slot", "libertinus_slot", ["YinshuiSong", "LibertinusSerif"]),
        ("M0_probe_xe_fandol_slot", "fandol_slot", ["FandolSong", "LibertinusSerif"]),
    ]
    for cid, mode, fams in xe_modes:
        r = compile_tex_isolated(
            "xelatex",
            FIXTURES_DIR / "probe_yinshui_footnotes_xe.tex",
            run_dir / cid,
            wrapper_preamble=f"\\def\\PROBEMODE{{{mode}}}",
        )
        pdf_rep = (
            audit_pdf_fonts.audit_pdf(
                Path(r["pdf"]),
                expect_families=fams,
                expect_texts=["六角色字形测试", "常规宋体", "粗体宋体"],
                check_21_circled=True,
                require_dual_extractors=True,
            )
            if (r["returncode"] == 0 and r["pdf"])
            else None
        )
        verdict = "FAIL"
        if pdf_rep is not None:
            c21 = pdf_rep.get("circled_21") or {}
            pop_c = c21.get("poppler", {})
            pyp_c = c21.get("pypdf", {})
            if mode == "forced_cjk":
                # Expected defect: both extractors see U+2780..U+2789 wrong dingbats
                caught = (not pop_c.get("ok")) and (not pyp_c.get("ok")) and bool(pop_c.get("wrong_dingbat_U2780_U2789")) and bool(pyp_c.get("wrong_dingbat_U2780_U2789"))
                verdict = "EXPECTED_REJECT" if caught else "FAIL"
            elif mode == "actualtext":
                # Expected divergence: Poppler honors /ActualText while pypdf still reads U+2780..U+2789
                caught_div = bool(pop_c.get("ok")) and (not pyp_c.get("ok")) and bool(pyp_c.get("wrong_dingbat_U2780_U2789"))
                verdict = "EXPECTED_REJECT" if caught_div else "FAIL"
            elif mode == "libertinus_slot":
                verdict = pdf_rep["verdict"]
            elif mode == "fandol_slot":
                # On Windows TL2024 without poppler-data Adobe-GB1, audit_pdf returns UNVERIFIED (not fake PASS)
                verdict = pdf_rep["verdict"]
        results.append(
            {
                "id": cid,
                "engine": "xelatex",
                "mode": mode,
                "compile_rc": r["returncode"],
                "hboxes_pt": r["hboxes_pt"],
                "verdict": verdict,
                "pdf_audit": pdf_rep,
            }
        )

    # 2. pdfLaTeX Yinshui + silent TFM probe (local adapter)
    r_pdf = compile_tex_isolated(
        "pdflatex",
        FIXTURES_DIR / "probe_yinshui_footnotes_pdf.tex",
        run_dir / "M0_probe_pdf_auto",
        wrapper_preamble="\\def\\PROBEMODE{auto}",
    )
    pdf_rep = (
        audit_pdf_fonts.audit_pdf(
            Path(r_pdf["pdf"]),
            expect_families=["Libertinus"],
            expect_texts=["六角色字形测试", "常规宋体"],
            check_21_circled=True,
            require_dual_extractors=True,
        )
        if (r_pdf["returncode"] == 0 and r_pdf["pdf"])
        else None
    )
    def_ok = (
        r_pdf["def_probes"].get("ctex-fontset-yinshui.def") == "FOUND"
        and r_pdf["def_probes"].get("acad_nonexistent_9999.def") == "MISSING"
    )
    verdict_pdf = pdf_rep["verdict"] if (pdf_rep and def_ok) else "FAIL"
    results.append(
        {
            "id": "M0_probe_pdf_auto_and_def",
            "engine": "pdflatex",
            "compile_rc": r_pdf["returncode"],
            "hboxes_pt": r_pdf["hboxes_pt"],
            "def_probes": r_pdf["def_probes"],
            "def_silent_probe_ok": def_ok,
            "verdict": verdict_pdf,
            "pdf_audit": pdf_rep,
        }
    )

    # 3. pdfLaTeX isolated empty TEXMFCONFIG (TTF kept in TEXMFHOME, local .def hidden):
    #    3a. strict_yinshui must reject; 3b. auto must fall back to windows!
    with tempfile.TemporaryDirectory(prefix="acad_iso_cfg_") as empty_cfg:
        iso_env = os.environ.copy()
        iso_env["TEXMFCONFIG"] = empty_cfg

        r_strict = compile_tex_isolated(
            "pdflatex",
            FIXTURES_DIR / "probe_yinshui_footnotes_pdf.tex",
            run_dir / "M0_probe_pdf_iso_strict",
            wrapper_preamble="\\def\\PROBEMODE{strict_yinshui}",
            env=iso_env,
        )
        strict_ok = (
            r_strict["returncode"] != 0
            and r_strict["def_probes"].get("ctex-fontset-yinshui.def") == "MISSING"
            and "ACAD-YINSHUI-DEF-MISSING" in r_strict["log"]
        )
        results.append(
            {
                "id": "M0_probe_pdf_iso_strict_yinshui_reject",
                "engine": "pdflatex",
                "compile_rc": r_strict["returncode"],
                "def_probes": r_strict["def_probes"],
                "verdict": "EXPECTED_REJECT" if strict_ok else "FAIL",
            }
        )

        r_fb = compile_tex_isolated(
            "pdflatex",
            FIXTURES_DIR / "probe_yinshui_footnotes_pdf.tex",
            run_dir / "M0_probe_pdf_iso_fallback",
            wrapper_preamble="\\def\\PROBEMODE{auto}",
            env=iso_env,
        )
        fb_ok = (
            r_fb["returncode"] == 0
            and r_fb["def_probes"].get("ctex-fontset-yinshui.def") == "MISSING"
            and "ACAD-CJK-PROVIDER:windows-fallback" in r_fb["log"]
        )
        results.append(
            {
                "id": "M0_probe_pdf_iso_auto_windows_fallback",
                "engine": "pdflatex",
                "compile_rc": r_fb["returncode"],
                "def_probes": r_fb["def_probes"],
                "verdict": "EXPECTED_FALLBACK" if fb_ok else "FAIL",
            }
        )

    # 4. Classic preamble \default@color (#1E242B) cross-page color-stack probe under XeLaTeX
    r_col = compile_tex_isolated(
        "xelatex",
        FIXTURES_DIR / "probe_classic_defaultcolor_stack.tex",
        run_dir / "M0_probe_classic_colorstack",
    )
    markers = [
        "PAGE1-BODY-MARKER",
        "LINK-START",
        "LINK-END",
        "PAGE2-AFTER-LINK-MARKER",
        "BOX-START",
        "BOX-END",
        "PAGE3-AFTER-BOX-MARKER",
    ]
    col_audit = (
        audit_pdf_fonts.audit_pdf(
            Path(r_col["pdf"]),
            expect_texts=["PAGE1-BODY-MARKER", "PAGE2-AFTER-LINK-MARKER", "PAGE3-AFTER-BOX-MARKER"],
            require_dual_extractors=True,
            check_page_colors=True,
            color_markers=markers,
        )
        if (r_col["returncode"] == 0 and r_col["pdf"])
        else None
    )
    col_verdict = "FAIL"
    color_assertions: dict[str, Any] = {}
    if col_audit and col_audit["verdict"] == "PASS" and col_audit.get("page_colors", {}).get("available"):
        m_hits = col_audit["page_colors"]["markers"]
        def _first(k: str) -> dict[str, Any]:
            return m_hits[k][0] if m_hits.get(k) else {}

        p1 = _first("PAGE1-BODY-MARKER")
        ls = _first("LINK-START")
        le = _first("LINK-END")
        p2 = _first("PAGE2-AFTER-LINK-MARKER")
        bs = _first("BOX-START")
        be = _first("BOX-END")
        p3 = _first("PAGE3-AFTER-BOX-MARKER")

        link_crossed = bool(ls and le and ls.get("page") == 1 and le.get("page") == 2)
        box_crossed = bool(bs and be and bs.get("page") == 2 and be.get("page") == 3)
        body_colors_ok = (
            p1.get("color") == "#1E242B"
            and p2.get("color") == "#1E242B"
            and p3.get("color") == "#1E242B"
            and p2.get("page") == 2
            and p3.get("page") == 3
        )
        color_assertions = {
            "link_crossed_p1_to_p2": link_crossed,
            "box_crossed_p2_to_p3": box_crossed,
            "body_colors_all_1E242B": body_colors_ok,
            "marker_samples": {"p1": p1, "ls": ls, "le": le, "p2": p2, "bs": bs, "be": be, "p3": p3},
        }
        col_verdict = "PASS" if (link_crossed and box_crossed and body_colors_ok) else "FAIL"

    results.append(
        {
            "id": "M0_probe_classic_defaultcolor_stack",
            "engine": "xelatex",
            "compile_rc": r_col["returncode"],
            "verdict": col_verdict,
            "color_assertions": color_assertions,
            "pdf_failures": col_audit["failures"] if col_audit else ["compile_failed"],
        }
    )

    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run isolated acadpaper M0 test suites.")
    parser.add_argument(
        "--suite",
        choices=("env", "hygiene", "selfcheck", "p0", "probes", "all"),
        default="all",
    )
    parser.add_argument("--run-id", default=dt.datetime.now().strftime("m0_%Y%m%d_%H%M%S"))
    args = parser.parse_args(argv)

    run_dir = TESTS_DIR / "_runs" / args.run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    summary: dict[str, Any] = {"run_id": args.run_id, "suites": {}}

    if args.suite in ("env", "all"):
        summary["suites"]["env"] = check_env.probe_environment(sanitize_paths=False)

    if args.suite in ("hygiene", "all"):
        files = check_repo_hygiene.collect_git_candidates(REPO_ROOT, "public")
        summary["suites"]["hygiene"] = check_repo_hygiene.check_paths(REPO_ROOT, files)

    if args.suite in ("selfcheck", "all"):
        summary["suites"]["selfcheck"] = run_selfchecks(run_dir / "selfcheck")

    if args.suite in ("p0", "all"):
        summary["suites"]["p0"] = run_p0_suite(run_dir / "p0")

    if args.suite in ("probes", "all"):
        summary["suites"]["probes"] = run_probes_suite(run_dir / "probes")

    report_path = run_dir / "m0_report.json"
    report_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    # Compact console summary
    any_fail = False
    if "hygiene" in summary["suites"]:
        h = summary["suites"]["hygiene"]
        print(f"[hygiene] {'PASS' if h['ok'] else 'FAIL'} (scanned={h['scanned_files']})")
        if not h["ok"]:
            any_fail = True

    for sname in ("selfcheck", "p0", "probes"):
        if sname not in summary["suites"]:
            continue
        print(f"\n=== Suite: {sname} ===")
        for item in summary["suites"][sname]:
            v = item["verdict"]
            print(f"  {item['id']:42s} : {v}")
            if v == "FAIL":
                any_fail = True

    print(f"\nReport written to: {report_path}")
    return 1 if any_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
