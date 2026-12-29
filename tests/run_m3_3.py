#!/usr/bin/env python3
"""M3.3 Verification Suite:
  1. Optional LyX module (templates/lyx/modules/acadpaper.module) & enhanced template
     (templates/lyx/paper_enhanced_xelatex.lyx) in an isolated LyX 2.4.4 -userdir:
     - Export -e xetex + compile + verify Acad_Algorithm (nested list, label),
       Acad_English_Abstract (custom label + empty 4th arg), Acad_Table_Note,
       Acad_Enhanced_Table + plain table restoration, native appendix.
     - Real LyX save-as (-e lyx) round-trip + re-open + re-export (-e xetex & -e pdf4)
       confirming zero degradation to ERT.
  2. Clean isolated LyX 2.4.4 -userdir WITHOUT acadpaper.module:
     - Verify base templates paper_xelatex.lyx & paper_pdflatex.lyx open, export
       (-e xetex / -e pdflatex) and compile cleanly with zero module dependency.
  3. Standalone templates/latex/paper_minimal_cover.tex & 4 discipline examples
     (economics JEL, management CLC + appendixnum=all, social_science no-class)
      social_science no-classification).
  4. Metadata edge cases: PACS, classification, documentcode, extrafields with
     commas, duplicate labels via \acadaddmeta, replacement & clearing.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

TESTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TESTS_DIR.parent
STY_DIR = REPO_ROOT / "tex" / "latex" / "acadpaper"
REFS_BIB = REPO_ROOT / "templates" / "latex" / "refs.bib"
MODULE_SRC = REPO_ROOT / "templates" / "lyx" / "modules" / "acadpaper.module"
ENH_LYX = REPO_ROOT / "templates" / "lyx" / "paper_enhanced_xelatex.lyx"
BASE_XE_LYX = REPO_ROOT / "templates" / "lyx" / "paper_xelatex.lyx"
BASE_PDF_LYX = REPO_ROOT / "templates" / "lyx" / "paper_pdflatex.lyx"
LYX_EXE = Path(r"C:\Program Files\LyX 2.4\bin\LyX.exe")

if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

import audit_lyx_struct
import audit_pdf_fonts
import run_m1
import run_matrix


def _run_lyx(args: list[str], cwd: Path, env: dict[str, str], timeout: int = 240) -> tuple[int, str]:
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
    return proc.returncode, (proc.stdout + "\n" + proc.stderr)


def run_m3_3(run_dir: Path) -> dict[str, Any]:
    env = run_m1._tex_env()
    checks: list[dict[str, Any]] = []

    # -------------------------------------------------------------------------
    # 1. Isolated LyX 2.4.4 -userdir WITH acadpaper.module installed + configure.py
    # -------------------------------------------------------------------------
    udir_mod = run_dir / "lyx_userdir_with_mod"
    (udir_mod / "layouts").mkdir(parents=True, exist_ok=True)
    shutil.copy2(MODULE_SRC, udir_mod / "layouts" / "acadpaper.module")
    lyx_root = LYX_EXE.parent.parent
    env_cfg = env.copy()
    env_cfg["PATH"] = str(lyx_root / "bin") + os.pathsep + str(lyx_root / "Python") + os.pathsep + env_cfg.get("PATH", "")
    subprocess.run(
        [str(lyx_root / "Python" / "python.exe"), str(lyx_root / "Resources" / "configure.py")],
        cwd=str(udir_mod),
        env=env_cfg,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=180,
    )

    # Export enhanced template (-e xetex), compile, inspect exported TeX & PDF
    w_enh = run_dir / "enhanced_lyx_with_mod"
    w_enh.mkdir(parents=True, exist_ok=True)
    cp_enh = w_enh / ENH_LYX.name
    shutil.copy2(ENH_LYX, cp_enh)
    shutil.copy2(REFS_BIB, w_enh / "refs.bib")

    # Structural check on 544 master
    enh_struct = audit_lyx_struct.audit_lyx_file(ENH_LYX, require_relative_widths=True, forbid_ert=False, expected_format="544")
    enh_struct_ok = len(enh_struct.get("errors", [])) == 0

    rc_xetex, out_xetex = _run_lyx(["-userdir", str(udir_mod), "-f", "all", "-e", "xetex", str(cp_enh)], w_enh, env)
    exp_tex = cp_enh.with_suffix(".tex")
    tex_txt = exp_tex.read_text(encoding="utf-8", errors="replace") if exp_tex.is_file() else ""
    tex_markers_ok = (
        "\\begin{acadalgorithm}{交叉拟合双稳健政策学习标准流程\\label{alg:enh1}}" in tex_txt
        and "\\begin{itemize}" in tex_txt
        and "\\begin{acadenabstract}[JEL Classification]{Visual Enhanced Components" in tex_txt
        and "\\acadtablenote{" in tex_txt
        and "\\begin{acadenhancedtable}" in tex_txt
        and "\\appendix" in tex_txt
    )
    comp_enh = (
        run_matrix.compile_tex_isolated("xelatex", exp_tex, w_enh, extra_files=[REPO_ROOT / "templates" / "lyx" / "refs.bib"], env=env, bib_backend="biber")
        if (rc_xetex == 0 and exp_tex.is_file())
        else {"returncode": 1, "converged": False, "pdf": None, "log": "", "aux_labels": []}
    )
    enh_issues = run_m1._check_clean_log(comp_enh.get("log", "")) if comp_enh.get("log") else ["export_failed"]
    lbl_map = {x["label"]: x for x in comp_enh.get("aux_labels", [])}
    enh_lbl_ok = (
        lbl_map.get("alg:enh1", {}).get("display") == "1"
        and lbl_map.get("eq:enh_A1", {}).get("display") == "A1"
        and lbl_map.get("eq:enh_A1", {}).get("dest") == "equation.apx.A.1"
    )
    enh_pdf_ok = False
    if comp_enh["returncode"] == 0 and comp_enh.get("converged") and comp_enh["pdf"]:
        pa = audit_pdf_fonts.audit_pdf(
            Path(comp_enh["pdf"]),
            expect_families=["YinshuiSong", "Libertinus"],
            expect_texts=["交叉拟合双稳健政策学习标准流程", "Visual Enhanced Components", "JEL Classification", "①", "陈致远"],
            require_dual_extractors=True,
        )
        enh_pdf_ok = pa["verdict"] == "PASS"

    ok_enh = enh_struct_ok and rc_xetex == 0 and tex_markers_ok and comp_enh["returncode"] == 0 and comp_enh.get("converged") and (not enh_issues) and enh_lbl_ok and enh_pdf_ok
    checks.append(
        {
            "id": "M3_3_enhanced_lyx_module_export_and_compile",
            "verdict": "PASS" if ok_enh else "FAIL",
            "detail": {
                "struct_ok": enh_struct_ok,
                "rc_xetex": rc_xetex,
                "tex_markers_ok": tex_markers_ok,
                "enh_lbl_ok": enh_lbl_ok,
                "pdf_ok": enh_pdf_ok,
                "issues": enh_issues,
                "lyx_out_tail": out_xetex[-300:],
            },
        }
    )

    # Real LyX 2.4.4 save-as round-trip (-e lyx -> re-open -> -e xetex & direct -e pdf4) + empty 4th arg test!
    w_rt = run_dir / "enhanced_lyx_roundtrip"
    w_rt.mkdir(parents=True, exist_ok=True)
    cp_rt_in = w_rt / "rt_input.lyx"
    # Modify a copy: clear 4th arg of Acad_English_Abstract to test empty {} hiding classification row!
    rt_src_txt = ENH_LYX.read_text(encoding="utf-8").replace(
        "\\begin_inset Argument 4\nstatus open\n\n\\begin_layout Plain Layout\nC14, C88\n\\end_layout",
        "\\begin_inset Argument 4\nstatus open\n\n\\begin_layout Plain Layout\n\\end_layout",
    )
    cp_rt_in.write_text(rt_src_txt, encoding="utf-8")
    shutil.copy2(REFS_BIB, w_rt / "refs.bib")

    # Export upgraded LyX copy (real LyX 2.4.4 save format) -> re-open -> export xetex & direct pdf4!
    rc_save, out_save = _run_lyx(["-userdir", str(udir_mod), "-f", "all", "-e", "lyx", str(cp_rt_in)], w_rt, env)
    # Note: LyX -e lyx outputs rt_input.lyx or rt_input.24.lyx? Check with explicit target via lyx24x or -e lyx24x!
    rt_saved = w_rt / "rt_saved.lyx"
    rc_save2, out_save2 = _run_lyx(["-userdir", str(udir_mod), "-f", "all", "-E", "lyx", str(rt_saved), str(cp_rt_in)], w_rt, env)
    rt_txt = rt_saved.read_text(encoding="utf-8", errors="replace") if rt_saved.is_file() else ""
    rt_kept_widgets = (
        "\\begin_layout Acad Algorithm" in rt_txt
        and "\\begin_inset Flex Acad English Abstract" in rt_txt
        and "\\begin_inset Flex Acad Table Note" in rt_txt
        and "\\begin_inset Flex Acad Enhanced Table" in rt_txt
    )
    rc_rt_tex, out_rt_tex = _run_lyx(["-userdir", str(udir_mod), "-f", "all", "-e", "xetex", str(rt_saved)], w_rt, env) if rt_saved.is_file() else (1, "")
    rt_tex_p = rt_saved.with_suffix(".tex")
    rt_comp = (
        run_matrix.compile_tex_isolated("xelatex", rt_tex_p, w_rt, extra_files=[REPO_ROOT / "templates" / "lyx" / "refs.bib"], env=env, bib_backend="biber")
        if (rc_rt_tex == 0 and rt_tex_p.is_file())
        else {"returncode": 1, "converged": False, "pdf": None, "log": ""}
    )
    empty_class_hidden = False
    if rt_comp["returncode"] == 0 and rt_comp["pdf"]:
        p_txt = "\n".join(run_m1._inspect_pdf_pages_and_toc(Path(rt_comp["pdf"]))["pages_text"])
        empty_class_hidden = ("Visual Enhanced Components" in p_txt) and ("JEL Classification:" not in p_txt) and ("Classification:" not in p_txt)

    # Also direct LyX -e pdf4 on the re-opened saved copy!
    rc_rt_pdf4, out_rt_pdf4 = _run_lyx(["-userdir", str(udir_mod), "-f", "all", "-e", "pdf4", str(rt_saved)], w_rt, env) if rt_saved.is_file() else (1, "")
    rt_pdf4 = rt_saved.with_suffix(".pdf")
    ok_rt = (
        rc_save2 == 0
        and rt_saved.is_file()
        and rt_kept_widgets
        and rc_rt_tex == 0
        and rt_comp["returncode"] == 0
        and rt_comp.get("converged")
        and empty_class_hidden
        and rc_rt_pdf4 == 0
        and rt_pdf4.is_file()
    )
    checks.append(
        {
            "id": "M3_3_lyx_244_module_roundtrip_and_empty_enabs_arg",
            "verdict": "PASS" if ok_rt else "FAIL",
            "detail": {
                "rc_save_E_lyx": rc_save2,
                "rt_kept_widgets": rt_kept_widgets,
                "rc_rt_tex": rc_rt_tex,
                "empty_class_hidden": empty_class_hidden,
                "rc_rt_pdf4": rc_rt_pdf4,
                "saved_format_line": next((ln for ln in rt_txt.splitlines()[:10] if ln.startswith("\\lyxformat")), None),
                "lyx_err_tail": (out_save2 + "\n" + out_rt_pdf4)[-300:],
            },
        }
    )

    # -------------------------------------------------------------------------
    # 2. Clean isolated LyX 2.4.4 -userdir WITHOUT acadpaper.module -> base templates work!
    # -------------------------------------------------------------------------
    udir_clean = run_dir / "lyx_userdir_clean_nomod"
    udir_clean.mkdir(parents=True, exist_ok=True)
    for tag, src_lyx, engine, src_fmt, pdf_fmt in (
        ("base_xe_clean_nomod", BASE_XE_LYX, "xelatex", "xetex", "pdf4"),
        ("base_pdf_clean_nomod", BASE_PDF_LYX, "pdflatex", "pdflatex", "pdf2"),
    ):
        wdir = run_dir / tag
        wdir.mkdir(parents=True, exist_ok=True)
        cp = wdir / src_lyx.name
        shutil.copy2(src_lyx, cp)
        shutil.copy2(REFS_BIB, wdir / "refs.bib")
        rc1, o1 = _run_lyx(["-userdir", str(udir_clean), "-f", "all", "-e", src_fmt, str(cp)], wdir, env)
        no_mod_warn = ("unknown" not in o1.lower()) and ("module" not in o1.lower() or "acadpaper" not in o1.lower())
        rc2, o2 = _run_lyx(["-userdir", str(udir_clean), "-f", "all", "-e", pdf_fmt, str(cp)], wdir, env)
        out_p = cp.with_suffix(".pdf")
        ok_c = rc1 == 0 and rc2 == 0 and no_mod_warn and out_p.is_file() and out_p.stat().st_size > 10000
        checks.append(
            {
                "id": f"M3_3_{tag}",
                "verdict": "PASS" if ok_c else "FAIL",
                "detail": {"rc_src": rc1, "rc_pdf": rc2, "no_mod_warn": no_mod_warn, "pdf_bytes": out_p.stat().st_size if out_p.is_file() else 0},
            }
        )

    # -------------------------------------------------------------------------
    # 3. Standalone paper_minimal_cover.tex & 4 discipline examples
    # -------------------------------------------------------------------------
    standalone_jobs = [
        ("minimal_cover", REPO_ROOT / "templates" / "latex" / "paper_minimal_cover.tex", "biber", ["宽边距与无框封面页设计", "JEL Classification", "陈致远"]),
        ("disc_economics", REPO_ROOT / "examples" / "disciplines" / "economics.tex", None, ["JEL 分类号", "C14, C21, H53", "中图分类号", "文献标识码"]),
        ("disc_management", REPO_ROOT / "examples" / "disciplines" / "management.tex", None, ["中图分类号", "F272", "文献标识码", "数字化转型"]),
        ("disc_social_science", REPO_ROOT / "examples" / "disciplines" / "social_science.tex", None, ["基层治理"]),
    ]
    for tag, src_tex, bib_be, expect_txts in standalone_jobs:
        wdir = run_dir / tag
        wdir.mkdir(parents=True, exist_ok=True)
        res = run_matrix.compile_tex_isolated(
            "xelatex", src_tex, wdir, extra_files=[REFS_BIB] if bib_be else None, env=env, bib_backend=bib_be
        )
        issues = run_m1._check_clean_log(res["log"])
        extra_ok = True
        extra_info: dict[str, Any] = {}
        if res["returncode"] == 0 and res["converged"] and res["pdf"]:
            p = Path(res["pdf"])
            info = run_m1._inspect_pdf_pages_and_toc(p)
            full_txt = "\n".join(info["pages_text"])
            txt_ok = all(t in full_txt for t in expect_txts)
            if tag == "minimal_cover":
                # Verify standalone cover page -> body starts on Page 2!
                extra_ok = ("一、引言" not in info["pages_text"][0]) and ("一、引言" in info["pages_text"][1])
            elif tag == "disc_management":
                lbls = {x["label"]: x for x in res["aux_labels"]}
                t_dest = lbls.get("tab:mgmt_A1", {}).get("dest", "")
                extra_ok = (
                    lbls.get("eq:mgmt_A1", {}).get("display") == "A1"
                    and lbls.get("eq:mgmt_A1", {}).get("dest") == "equation.apx.A.1"
                    and lbls.get("tab:mgmt_A1", {}).get("display") == "A1"
                    and t_dest.startswith("table.")
                    and t_dest != lbls.get("eq:mgmt_A1", {}).get("dest")
                )
                extra_info["apx_all_labels"] = {"eq": lbls.get("eq:mgmt_A1"), "tab": lbls.get("tab:mgmt_A1")}
            elif tag == "disc_social_science":
                # Verify zero classification labels in BOTH CN and EN abstracts!
                extra_ok = ("JEL" not in full_txt) and ("Classification:" not in full_txt) and ("中图分类号" not in full_txt)
            pa = audit_pdf_fonts.audit_pdf(p, expect_families=["YinshuiSong"], expect_texts=expect_txts[:2], require_dual_extractors=True)
            ok_j = txt_ok and extra_ok and (not issues) and (pa["verdict"] == "PASS")
        else:
            ok_j = False
        checks.append({"id": f"M3_3_{tag}", "verdict": "PASS" if ok_j else "FAIL", "issues": issues, "extra": extra_info})

    # -------------------------------------------------------------------------
    # 4. Metadata stress: PACS, classification, documentcode, extrafields commas/dup/replace/clear
    # -------------------------------------------------------------------------
    w_meta = run_dir / "metadata_stress"
    w_meta.mkdir(parents=True, exist_ok=True)
    meta_tex = w_meta / "metadata_stress.tex"
    meta_tex.write_text(
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\acadsetup{\n"
        "  shorttitle={初始短题},\n"
        "  keywords={甲；乙},\n"
        "  pacs={05.45.-a, 89.75.-k},\n"
        "  classification={O211},\n"
        "  documentcode={A},\n"
        "  extrafields={{旧字段}{将被替换}}\n"
        "}\n"
        "% Multi-call overwrite + clear + extrafields replace with inner comma + duplicate-label append\n"
        "\\acadsetup{\n"
        "  shorttitle={最终短题},\n"
        "  extrafields={{基金编号}{NSFC-01, NSFC-02},{空值项}{}}\n"
        "}\n"
        "\\acadaddmeta{基金编号}{MOE-03}\n"
        "\\acadaddmeta{}{跳过空标签}\n"
        "\\begin{document}\\title{元数据全字段与多轮覆盖测试}\\author{甲}\\date{}\\maketitle\n"
        "\\begin{abstract}摘要正文。\\end{abstract}\n"
        "\\section{引言}正文。\\end{document}\n",
        encoding="utf-8",
    )
    r_m = run_matrix.compile_tex_isolated("xelatex", meta_tex, w_meta, env=env)
    m_ok = False
    if r_m["returncode"] == 0 and r_m["converged"] and r_m["pdf"]:
        t_m = "\n".join(run_m1._inspect_pdf_pages_and_toc(Path(r_m["pdf"]))["pages_text"])
        m_ok = (
            "05.45.-a, 89.75.-k" in t_m
            and "O211" in t_m
            and "NSFC-01, NSFC-02" in t_m
            and "MOE-03" in t_m
            and "将被替换" not in t_m
            and "空值项" not in t_m
            and "跳过空标签" not in t_m
            and (not run_m1._check_clean_log(r_m["log"]))
        )
    checks.append({"id": "M3_3_metadata_pacs_extrafields_replace_and_dup", "verdict": "PASS" if m_ok else "FAIL"})

    # Also verify extrafields={} clears completely with zero stray separators
    w_mc = run_dir / "metadata_clear"
    w_mc.mkdir(parents=True, exist_ok=True)
    mc_tex = w_mc / "metadata_clear.tex"
    mc_tex.write_text(
        "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
        "\\usepackage[layout=oxford,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
        "\\acadsetup{keywords={待清空},jel={C14},extrafields={{标签}{值}}}\n"
        "\\acadsetup{keywords={},jel={},extrafields={}}\n"
        "\\begin{document}\\title{全空元数据测试}\\author{甲}\\date{}\\maketitle\n"
        "\\begin{abstract}全空元数据摘要正文。\\end{abstract}\n"
        "\\section{引言}正文。\\end{document}\n",
        encoding="utf-8",
    )
    r_mc = run_matrix.compile_tex_isolated("xelatex", mc_tex, w_mc, env=env)
    mc_ok = False
    if r_mc["returncode"] == 0 and r_mc["converged"] and r_mc["pdf"]:
        t_mc = "\n".join(run_m1._inspect_pdf_pages_and_toc(Path(r_mc["pdf"]))["pages_text"])
        mc_ok = ("关键词" not in t_mc) and ("JEL" not in t_mc) and ("标签" not in t_mc) and (not run_m1._check_clean_log(r_mc["log"]))
    checks.append({"id": "M3_3_metadata_full_clear_no_stray_labels", "verdict": "PASS" if mc_ok else "FAIL"})

    rep = {
        "run_dir": str(run_dir),
        "checks": checks,
        "failed": sum(1 for c in checks if c["verdict"] != "PASS"),
    }
    (run_dir / "m3_3_report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    return rep


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run M3.3 LyX module round-trip and discipline examples.")
    parser.add_argument("--run-id", default=dt.datetime.now().strftime("m3_3_%Y%m%d_%H%M%S"))
    args = parser.parse_args(argv)
    run_dir = TESTS_DIR / "_runs" / args.run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    rep = run_m3_3(run_dir)
    print(f"\n=== M3.3 Checks ({len(rep['checks'])}) ===")
    for c in rep["checks"]:
        print(f"  {c['id']:50s} : {c['verdict']}")
    print(f"\nFailed: {rep['failed']} | Report: {run_dir / 'm3_3_report.json'}")
    return 0 if rep["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
