#!/usr/bin/env python3
"""Build and verify acadpaper PDF manuals from real compiled template/example outputs.

Single-source invariants:
  - Version is read dynamically from tex/latex/acadpaper/acadpaper.sty and verified across all 15 .sty modules.
  - Every sample thumbnail/crop embedded in a manual is compiled from real repository templates/examples
    using the current tex/latex/acadpaper/*.sty files (cached by SHA-256 content fingerprint).
  - Page anchors are resolved dynamically from compiled PDFs via PyMuPDF and written into anchors.tex
    + manual_manifest.json (zero hardcoded page numbers or duplicated package macros).

Usage:
  python scripts/build_manuals.py --target quick --render-previews
  python scripts/build_manuals.py --target guide --render-previews
  python scripts/build_manuals.py --target all --render-previews
"""

from __future__ import annotations

import argparse
import concurrent.futures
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

REPO_ROOT = Path(__file__).resolve().parent.parent
STY_DIR = REPO_ROOT / "tex" / "latex" / "acadpaper"
MANUALS_DIR = REPO_ROOT / "manuals"
TEMPLATES_LATEX = REPO_ROOT / "templates" / "latex"
TEMPLATES_LYX = REPO_ROOT / "templates" / "lyx"
EXAMPLES_DIR = REPO_ROOT / "examples"
LYX24_EXE = Path(r"C:\Program Files\LyX 2.4\bin\LyX.exe")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def read_and_verify_version() -> tuple[str, dict[str, str]]:
    """Read authoritative version from acadpaper.sty and verify all 15 .sty modules match."""
    sty_files = sorted(STY_DIR.glob("*.sty"))
    if len(sty_files) != 15:
        raise RuntimeError(f"Expected 15 runtime .sty files in {STY_DIR}, found {len(sty_files)}")
    versions: dict[str, str] = {}
    for sf in sty_files:
        text = sf.read_text(encoding="utf-8")
        m = re.search(r"\\ProvidesPackage\{[^}]+\}\[[^\]]*\sv([0-9]+\.[0-9]+\.[0-9]+[^\s\]]*)", text)
        if not m:
            raise RuntimeError(f"Missing/unparseable \\ProvidesPackage version in {sf.name}")
        versions[sf.name] = m.group(1)
    entry_ver = versions["acadpaper.sty"]
    mismatches = {k: v for k, v in versions.items() if v != entry_ver}
    if mismatches:
        raise RuntimeError(f"Version mismatch across .sty modules (entry={entry_ver}): {mismatches}")
    return entry_ver, versions


def _sty_fingerprint() -> str:
    h = hashlib.sha256()
    for sf in sorted(STY_DIR.glob("*.sty")):
        h.update(sf.name.encode("utf-8"))
        h.update(sf.read_bytes())
    return h.hexdigest().upper()


def _tex_env(extra_inputs: list[Path]) -> dict[str, str]:
    env = os.environ.copy()
    parts = [str(p.resolve()) for p in extra_inputs]
    prev = env.get("TEXINPUTS", "")
    # Trailing pathsep preserves standard TeX Live search tree.
    env["TEXINPUTS"] = os.pathsep.join(parts) + os.pathsep + prev
    return env


def _run_cmd(cmd: list[str], cwd: Path, env: dict[str, str], timeout_s: int = 240) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout_s,
    )


def _compile_xelatex_biber(tex_path: Path, work_dir: Path, env: dict[str, str], use_biber: bool = True) -> Path:
    stem = tex_path.stem
    cmd = ["xelatex", "-interaction=nonstopmode", "-halt-on-error", tex_path.name]
    p1 = _run_cmd(cmd, work_dir, env)
    if p1.returncode != 0:
        raise RuntimeError(f"xelatex pass 1 failed for {tex_path}:\n{p1.stdout[-2500:]}\n{p1.stderr[-1000:]}")
    if use_biber and (work_dir / f"{stem}.bcf").is_file():
        pb = _run_cmd(["biber", stem], work_dir, env)
        if pb.returncode != 0:
            raise RuntimeError(f"biber failed for {tex_path}:\n{pb.stdout[-2000:]}\n{pb.stderr[-1000:]}")
    for pass_no in (2, 3):
        px = _run_cmd(cmd, work_dir, env)
        if px.returncode != 0:
            raise RuntimeError(f"xelatex pass {pass_no} failed for {tex_path}:\n{px.stdout[-2500:]}\n{px.stderr[-1000:]}")
        log_text = (work_dir / f"{stem}.log").read_text(encoding="utf-8", errors="replace")
        if pass_no == 2 and ("Rerun to get" not in log_text and "Please (re)run" not in log_text):
            break
    pdf = work_dir / f"{stem}.pdf"
    if not pdf.is_file():
        raise RuntimeError(f"Expected PDF missing after compilation: {pdf}")
    return pdf


def _make_sample_spec(key: str) -> dict[str, Any]:
    """Return build specification and named content anchors for each real sample PDF."""
    refs_bib = TEMPLATES_LATEX / "refs.bib"
    base_xe = (TEMPLATES_LATEX / "paper_xelatex.tex").read_text(encoding="utf-8")
    emp_src = (EXAMPLES_DIR / "disciplines" / "empirical_workflow.tex").read_text(encoding="utf-8")
    emp_tbl = EXAMPLES_DIR / "tables" / "empirical_reg_sample.tex"

    if key == "thumb-academy":
        return {
            "kind": "tex",
            "tex": base_xe,
            "extra_files": [(refs_bib, "refs.bib")],
            "anchors": {
                "thumb-academy": "从异质性效应估计到透明决策规则",
                "academy-thm": "经验最优规则的收敛界",
                "academy-alg": "交叉拟合正交规则求解流程",
                "academy-bib": "分层抽样与交叉拟合估计量的有限样本表现",
                "academy-enabs": "From Heterogeneous Effect Estimation",
                "academy-app": "补充推导与附录公式编号",
            },
        }
    if key == "thumb-swiss":
        tex = base_xe.replace("layout=academy,", "layout=swiss,").replace("ornament=auto,", "ornament=refined,")
        return {
            "kind": "tex",
            "tex": tex,
            "extra_files": [(refs_bib, "refs.bib")],
            "anchors": {
                "thumb-swiss": "从异质性效应估计到透明决策规则",
                "swiss-refined-thm": "经验最优规则的收敛界",
            },
        }
    if key == "thumb-swiss-minimal":
        tex = base_xe.replace("layout=academy,", "layout=swiss,").replace("ornament=auto,", "ornament=minimal,")
        return {
            "kind": "tex",
            "tex": tex,
            "extra_files": [(refs_bib, "refs.bib")],
            "anchors": {
                "thumb-swiss-minimal": "从异质性效应估计到透明决策规则",
                "swiss-minimal-thm": "经验最优规则的收敛界",
            },
        }
    if key == "thumb-minimal":
        min_src = (TEMPLATES_LATEX / "paper_minimal_cover.tex").read_text(encoding="utf-8")
        return {
            "kind": "tex",
            "tex": min_src,
            "extra_files": [(refs_bib, "refs.bib")],
            "anchors": {
                "thumb-minimal": "宽边距与无框封面页设计",
                "minimal-body": "正交识别与严格重叠",
            },
        }
    if key == "thumb-oxford":
        tex = base_xe.replace("layout=academy,", "layout=oxford,").replace("ornament=auto,", "ornament=minimal,")
        return {
            "kind": "tex",
            "tex": tex,
            "extra_files": [(refs_bib, "refs.bib")],
            "anchors": {"thumb-oxford": "从异质性效应估计到透明决策规则"},
        }
    if key == "thumb-classic":
        tex = base_xe.replace("layout=academy,", "layout=classic,").replace("ornament=auto,", "ornament=refined,")
        return {
            "kind": "tex",
            "tex": tex,
            "extra_files": [(refs_bib, "refs.bib")],
            "anchors": {"thumb-classic": "从异质性效应估计到透明决策规则"},
        }
    if key == "thumb-moss":
        tex = base_xe.replace("layout=academy,", "layout=moss,").replace("ornament=auto,", "ornament=minimal,")
        return {
            "kind": "tex",
            "tex": tex,
            "extra_files": [(refs_bib, "refs.bib")],
            "anchors": {"thumb-moss": "从异质性效应估计到透明决策规则"},
        }
    if key == "thumb-academy-refined":
        tex = base_xe.replace("ornament=auto,", "ornament=refined,")
        return {
            "kind": "tex",
            "tex": tex,
            "extra_files": [(refs_bib, "refs.bib")],
            "anchors": {
                "thumb-academy-refined": "从异质性效应估计到透明决策规则",
                "academy-refined-thm": "经验最优规则的收敛界",
            },
        }
    if key == "thumb-mono":
        tex = base_xe.replace("ornament=auto,", "ornament=refined,").replace("palette=auto,", "palette=mono,")
        return {
            "kind": "tex",
            "tex": tex,
            "extra_files": [(refs_bib, "refs.bib")],
            "anchors": {
                "thumb-mono": "从异质性效应估计到透明决策规则",
                "mono-thm": "经验最优规则的收敛界",
            },
        }
    if key == "font-songhei":
        tex = base_xe.replace("cjkfont=auto,", "cjkfont=songhei,").replace("font=libertinus,", "font=stix2,")
        return {
            "kind": "tex",
            "tex": tex,
            "extra_files": [(refs_bib, "refs.bib")],
            "anchors": {
                "font-songhei": "从异质性效应估计到透明决策规则",
                "font-songhei-thm": "经验最优规则的收敛界",
            },
        }
    if key == "font-kaiti":
        tex = base_xe.replace("cjkfont=auto,", "cjkfont=auto,kaifont=kaiti,")
        return {
            "kind": "tex",
            "tex": tex,
            "extra_files": [(refs_bib, "refs.bib")],
            "anchors": {
                "font-kaiti": "从异质性效应估计到透明决策规则",
                "font-kaiti-thm": "经验最优规则的收敛界",
            },
        }
    if key == "font-thmsong":
        tex = base_xe.replace("cjkfont=auto,", "cjkfont=auto,thmfont=song,")
        return {
            "kind": "tex",
            "tex": tex,
            "extra_files": [(refs_bib, "refs.bib")],
            "anchors": {
                "font-thmsong": "从异质性效应估计到透明决策规则",
                "font-thmsong-thm": "经验最优规则的收敛界",
            },
        }
    if key == "emp-public":
        # Relocate ../tables/empirical_reg_sample -> tables/empirical_reg_sample inside sample dir
        tex = emp_src.replace("../tables/empirical_reg_sample", "tables/empirical_reg_sample")
        return {
            "kind": "tex",
            "tex": tex,
            "use_biber": False,
            "extra_files": [(emp_tbl, "tables/empirical_reg_sample.tex")],
            "anchors": {
                "emp-public-p1": "经管与社科实证论文排版示范",
                "emp-public-table": "基准双重差分与交互固定效应分面板回归结果",
                "emp-public-narrow": "核心变量描述性统计",
                "emp-public-fig": "两种回归设定下的分组点估计",
                "emp-public-land": "多维异质性与七组稳健性检验",
                "emp-public-stmt": "致谢与资助声明",
            },
        }
    if key == "emp-blind":
        tex = emp_src.replace("../tables/empirical_reg_sample", "tables/empirical_reg_sample").replace(
            "anonymous=false,", "anonymous=true,"
        )
        return {
            "kind": "tex",
            "tex": tex,
            "use_biber": False,
            "extra_files": [(emp_tbl, "tables/empirical_reg_sample.tex")],
            "anchors": {
                "emp-blind-p1": "匿名文献",
                "emp-blind-stmt": "数据与代码可获取性",
            },
        }
    if key == "lyx-enhanced":
        lyx_file = TEMPLATES_LYX / "paper_enhanced_xelatex.lyx"
        mod_file = TEMPLATES_LYX / "modules" / "acadpaper.module"
        lyx_refs = TEMPLATES_LYX / "refs.bib"
        return {
            "kind": "lyx",
            "lyx_file": lyx_file,
            "module_file": mod_file,
            "extra_files": [(lyx_refs, "refs.bib")],
            "anchors": {
                "lyx-enhanced-p1": "面向可视化编辑的经管社科论文增强模板",
                "lyx-enhanced-comp": "交叉拟合双稳健政策学习标准流程",
                "lyx-enhanced-fig": "动态处理效应估计与双语图题",
                "lyx-enhanced-enabs": "Visual Enhanced Components for Economics",
            },
        }
    raise ValueError(f"Unknown sample key: {key}")


def _resolve_anchors(pdf_path: Path, anchor_map: dict[str, str]) -> tuple[dict[str, dict[str, Any]], int]:
    """Locate 1-indexed page and match bbox for each named anchor via PyMuPDF."""
    import fitz

    doc = fitz.open(str(pdf_path))
    resolved: dict[str, dict[str, Any]] = {}
    try:
        total = len(doc)
        page_texts = [re.sub(r"\s+", "", doc[i].get_text("text")) for i in range(total)]
        for akey, needle in anchor_map.items():
            compact_needle = re.sub(r"\s+", "", needle)
            found_idx = -1
            for idx, txt in enumerate(page_texts):
                if compact_needle in txt:
                    found_idx = idx
                    break
            if found_idx < 0:
                # Try case-insensitive fallback for English titles
                low_needle = compact_needle.lower()
                for idx, txt in enumerate(page_texts):
                    if low_needle in txt.lower():
                        found_idx = idx
                        break
            if found_idx < 0:
                raise RuntimeError(f"Anchor {akey!r} ({needle!r}) not found in {pdf_path} ({total} pages)")
            pg = doc[found_idx]
            resolved[akey] = {
                "page": found_idx + 1,
                "anchor_text": needle,
                "rotation": int(pg.rotation),
                "width_pt": round(pg.rect.width, 1),
                "height_pt": round(pg.rect.height, 1),
            }
        return resolved, total
    finally:
        doc.close()


def _build_lyx_sample(spec: dict[str, Any], sdir: Path) -> Path:
    """Export paper_enhanced_xelatex.lyx with real LyX 2.4 using an isolated temp -userdir."""
    if not LYX24_EXE.is_file():
        raise RuntimeError(f"LyX 2.4 executable not found at {LYX24_EXE} for real LyX sample build.")
    lyx_dst = sdir / "paper_enhanced_xelatex.lyx"
    shutil.copy2(spec["lyx_file"], lyx_dst)
    for src_p, dst_rel in spec["extra_files"]:
        dst_p = sdir / dst_rel
        dst_p.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_p, dst_p)
    for sf in sorted(STY_DIR.glob("*.sty")):
        shutil.copy2(sf, sdir / sf.name)

    with tempfile.TemporaryDirectory(prefix="acad_man_lyx_") as ud:
        ud_p = Path(ud)
        (ud_p / "layouts").mkdir(parents=True, exist_ok=True)
        shutil.copy2(spec["module_file"], ud_p / "layouts" / "acadpaper.module")
        lyx_root = LYX24_EXE.parent.parent
        py_exe = lyx_root / "Python" / "python.exe"
        cfg_py = lyx_root / "Resources" / "configure.py"
        env = _tex_env([STY_DIR, sdir])
        env_cfg = env.copy()
        env_cfg["PATH"] = str(lyx_root / "bin") + os.pathsep + str(lyx_root / "Python") + os.pathsep + env_cfg.get("PATH", "")
        p_cfg = _run_cmd([str(py_exe), str(cfg_py)], ud_p, env_cfg, timeout_s=180)
        if p_cfg.returncode != 0:
            raise RuntimeError(f"LyX configure.py failed:\n{p_cfg.stdout[-1500:]}\n{p_cfg.stderr[-1000:]}")
        time.sleep(0.8)
        p_exp = _run_cmd(
            [str(LYX24_EXE), "-userdir", str(ud_p), "-f", "all", "-e", "xetex", lyx_dst.name],
            sdir,
            env,
            timeout_s=180,
        )
        if p_exp.returncode != 0:
            raise RuntimeError(f"LyX -e xetex failed:\n{p_exp.stdout[-1500:]}\n{p_exp.stderr[-1000:]}")
        exp_tex = lyx_dst.with_suffix(".tex")
        if not exp_tex.is_file():
            raise RuntimeError(f"LyX exported .tex missing: {exp_tex}")
        built_pdf = _compile_xelatex_biber(exp_tex, sdir, env, use_biber=True)
        final_pdf = sdir / "main.pdf"
        shutil.copy2(built_pdf, final_pdf)
        return final_pdf


def _build_single_sample(
    key: str,
    samples_root: Path,
    sty_fp: str,
    force: bool,
) -> dict[str, Any]:
    spec = _make_sample_spec(key)
    fp_hash = hashlib.sha256()
    fp_hash.update(sty_fp.encode("utf-8"))
    fp_hash.update(spec["kind"].encode("utf-8"))
    if spec["kind"] == "tex":
        fp_hash.update(spec["tex"].encode("utf-8"))
    else:
        fp_hash.update(spec["lyx_file"].read_bytes())
        fp_hash.update(spec["module_file"].read_bytes())
    for src_p, dst_rel in spec["extra_files"]:
        fp_hash.update(dst_rel.encode("utf-8"))
        fp_hash.update(src_p.read_bytes())
    fp_hash.update(json.dumps(spec["anchors"], sort_keys=True, ensure_ascii=False).encode("utf-8"))
    fingerprint = fp_hash.hexdigest().upper()

    sdir = samples_root / key
    sdir.mkdir(parents=True, exist_ok=True)
    pdf_path = sdir / "main.pdf"
    meta_path = sdir / "fingerprint.json"

    if (not force) and pdf_path.is_file() and meta_path.is_file():
        try:
            cached = json.loads(meta_path.read_text(encoding="utf-8"))
            if (
                cached.get("fingerprint") == fingerprint
                and cached.get("sha256") == _sha256_file(pdf_path)
                and set(cached.get("anchors", {}).keys()) == set(spec["anchors"].keys())
            ):
                cached["pdf"] = pdf_path.resolve().as_posix()
                cached["cached"] = True
                return cached
        except Exception:
            pass

    if spec["kind"] == "tex":
        for src_p, dst_rel in spec["extra_files"]:
            dst_p = sdir / dst_rel
            dst_p.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_p, dst_p)
        tex_path = sdir / "main.tex"
        tex_path.write_text(spec["tex"], encoding="utf-8")
        env = _tex_env([STY_DIR])
        _compile_xelatex_biber(tex_path, sdir, env, use_biber=spec.get("use_biber", True))
    else:
        _build_lyx_sample(spec, sdir)

    resolved_anchors, total_pages = _resolve_anchors(pdf_path, spec["anchors"])
    info = {
        "key": key,
        "kind": spec["kind"],
        "fingerprint": fingerprint,
        "pdf": pdf_path.resolve().as_posix(),
        "sha256": _sha256_file(pdf_path),
        "total_pages": total_pages,
        "anchors": resolved_anchors,
        "cached": False,
    }
    meta_path.write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return info


def build_samples(out_dir: Path, keys: list[str], force: bool = False) -> dict[str, dict[str, Any]]:
    samples_root = out_dir / "samples"
    samples_root.mkdir(parents=True, exist_ok=True)
    sty_fp = _sty_fingerprint()

    # Split pure TeX workers (parallel up to 6) from LyX workers (serialized)
    tex_keys = [k for k in keys if k != "lyx-enhanced"]
    lyx_keys = [k for k in keys if k == "lyx-enhanced"]

    results: dict[str, dict[str, Any]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(6, max(1, len(tex_keys)))) as pool:
        futs = {pool.submit(_build_single_sample, k, samples_root, sty_fp, force): k for k in tex_keys}
        for fut in concurrent.futures.as_completed(futs):
            k = futs[fut]
            results[k] = fut.result()
    for k in lyx_keys:
        results[k] = _build_single_sample(k, samples_root, sty_fp, force)
    return {k: results[k] for k in keys}


def write_generated_tex_headers(out_dir: Path, version: str, samples: dict[str, dict[str, Any]]) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "version.tex").write_text(
        f"% Auto-generated by scripts/build_manuals.py from tex/latex/acadpaper/acadpaper.sty\n"
        f"\\renewcommand{{\\ManualVersion}}{{v{version}}}\n",
        encoding="utf-8",
    )

    lines = [
        "% Auto-generated manifest-locked sample PDF anchors (POSIX paths, fully expandable).",
        "\\makeatletter",
    ]
    for info in samples.values():
        pdf_posix = Path(info["pdf"]).resolve().as_posix()
        for akey, adet in info["anchors"].items():
            pg = int(adet["page"])
            lines.append(f"\\@namedef{{acad@anc@pdf@{akey}}}{{{pdf_posix}}}")
            lines.append(f"\\@namedef{{acad@anc@pg@{akey}}}{{{pg}}}")
    lines.extend(
        [
            "\\renewcommand{\\AnchorPdf}[1]{\\@nameuse{acad@anc@pdf@#1}}",
            "\\renewcommand{\\AnchorPage}[1]{\\@nameuse{acad@anc@pg@#1}}",
            "\\makeatother",
        ]
    )
    (out_dir / "anchors.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _audit_manual_log(log_text: str, max_overfull_pt: float = 2.0) -> list[str]:
    issues: list[str] = []
    for ln in log_text.splitlines():
        if "Missing character:" in ln:
            issues.append(f"missing_char: {ln.strip()}")
        if re.search(r"LaTeX Warning: (Reference|Citation) .* undefined", ln):
            issues.append(f"undef_ref: {ln.strip()}")
        if "There were undefined references" in ln:
            issues.append(f"undef_summary: {ln.strip()}")
        if "Overfull \\vbox" in ln:
            issues.append(f"overfull_vbox: {ln.strip()}")
        m = re.search(r"Overfull \\hbox \(([0-9.]+)pt too wide\)", ln)
        if m and float(m.group(1)) > max_overfull_pt:
            issues.append(f"overfull_hbox_{m.group(1)}pt: {ln.strip()}")
    return issues


def _audit_manual_pdf(
    pdf_path: Path,
    version: str,
    expected_pages: int,
    required_markers: dict[int, list[str]],
    min_toc_entries: int = 0,
) -> dict[str, Any]:
    import fitz

    doc = fitz.open(str(pdf_path))
    issues: list[str] = []
    page_stats: list[dict[str, Any]] = []
    total_internal_links = 0
    broken_links = 0
    toc_len = 0
    try:
        actual_pages = len(doc)
        if actual_pages != expected_pages:
            issues.append(f"page_count_mismatch: expected={expected_pages}, actual={actual_pages}")

        toc = doc.get_toc()
        toc_len = len(toc)
        if min_toc_entries and toc_len < min_toc_entries:
            issues.append(f"toc_too_few_entries: expected>={min_toc_entries}, actual={toc_len}")

        for idx in range(actual_pages):
            pno = idx + 1
            page = doc[idx]
            txt = page.get_text("text")
            compact = re.sub(r"\s+", "", txt)
            if len(compact) < 220:
                issues.append(f"page_{pno}_sparse_or_blank: chars={len(compact)}")
            if "\ufffd" in txt:
                issues.append(f"page_{pno}_replacement_char_U_FFFD")
            if re.search(r"[\u2780-\u2789]", txt):
                issues.append(f"page_{pno}_dingbat_tounicode_drift")
            expected_footer = f"{pno}/{expected_pages}"
            if expected_footer not in compact:
                issues.append(f"page_{pno}_missing_footer_page_ratio: {expected_footer}")
            if f"v{version}" not in compact:
                issues.append(f"page_{pno}_missing_version_tag: v{version}")
            for marker in required_markers.get(pno, []):
                if re.sub(r"\s+", "", marker) not in compact:
                    issues.append(f"page_{pno}_missing_marker: {marker}")

            for lnk in page.get_links():
                if lnk.get("kind") in (fitz.LINK_GOTO, fitz.LINK_NAMED):
                    total_internal_links += 1
                    tgt = lnk.get("page", -1)
                    if not (0 <= tgt < actual_pages):
                        broken_links += 1
                        issues.append(f"page_{pno}_broken_internal_link: target={tgt}")

            fonts = doc.get_page_fonts(idx, full=True)
            type3 = [f[3] for f in fonts if f[2] == "Type3"]
            if type3:
                issues.append(f"page_{pno}_type3_fonts: {type3}")
            blocks = page.get_text("blocks")
            body_bottom = max((b[3] for b in blocks if b[3] < page.rect.height - 26.0), default=0.0)
            fill_pct = round(100.0 * body_bottom / (page.rect.height - 28.0), 1)
            page_stats.append(
                {
                    "page": pno,
                    "chars": len(compact),
                    "font_count": len(fonts),
                    "body_bottom_pt": round(body_bottom, 1),
                    "page_height_pt": round(page.rect.height, 1),
                    "vertical_fill_pct": fill_pct,
                }
            )
    finally:
        doc.close()

    pdffonts_issues: list[str] = []
    if shutil.which("pdffonts"):
        pf = subprocess.run(
            ["pdffonts", str(pdf_path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
        if pf.returncode == 0:
            for ln in pf.stdout.splitlines()[2:]:
                parts = ln.split()
                if len(parts) >= 6:
                    tail = parts[-5:-2]
                    if len(tail) == 3 and (tail[0] != "yes" or tail[2] != "yes"):
                        pdffonts_issues.append(f"pdffonts_flag: {ln.strip()}")
    issues.extend(pdffonts_issues)
    return {
        "pdf": pdf_path.resolve().as_posix(),
        "bytes": pdf_path.stat().st_size,
        "sha256": _sha256_file(pdf_path),
        "pages": actual_pages,
        "toc_entries": toc_len,
        "internal_links": total_internal_links,
        "broken_links": broken_links,
        "page_stats": page_stats,
        "issues": issues,
        "ok": len(issues) == 0,
    }


def _render_previews(pdf_path: Path, out_dir: Path, prefix: str, dpi: int = 200) -> list[str]:
    import fitz
    from PIL import Image, ImageOps

    doc = fitz.open(str(pdf_path))
    rendered: list[Path] = []
    try:
        zoom = dpi / 72.0
        mat = fitz.Matrix(zoom, zoom)
        for idx, page in enumerate(doc, 1):
            pix = page.get_pixmap(matrix=mat, alpha=False)
            out_png = out_dir / f"{prefix}_p{idx:02d}.png" if len(doc) > 2 else out_dir / f"{prefix}_p{idx}.png"
            pix.save(str(out_png))
            rendered.append(out_png)
    finally:
        doc.close()

    outputs = [p.resolve().as_posix() for p in rendered]
    if len(rendered) == 2:
        im1 = ImageOps.expand(Image.open(rendered[0]).convert("RGB"), border=2, fill=(197, 204, 226))
        im2 = ImageOps.expand(Image.open(rendered[1]).convert("RGB"), border=2, fill=(197, 204, 226))
        gap, pad = 36, 28
        board = Image.new("RGB", (pad * 2 + im1.width + gap + im2.width, pad * 2 + max(im1.height, im2.height)), (242, 244, 249))
        board.paste(im1, (pad, pad))
        board.paste(im2, (pad + im1.width + gap, pad))
        if board.width > 2800:
            scale = 2800 / board.width
            board = board.resize((2800, int(round(board.height * scale))), Image.Resampling.LANCZOS)
        spread = out_dir / f"{prefix}_spread.png"
        board.save(str(spread), optimize=True)
        outputs.append(spread.resolve().as_posix())
    elif len(rendered) > 2:
        # Build crisp 2x2 boards (<= 2600px wide) for readable visual review
        for b_idx, start in enumerate(range(0, len(rendered), 4), 1):
            chunk = rendered[start : start + 4]
            imgs = [ImageOps.expand(Image.open(p).convert("RGB"), border=2, fill=(197, 204, 226)) for p in chunk]
            cw = max(im.width for im in imgs)
            ch = max(im.height for im in imgs)
            cols = 2
            rows = 2 if len(imgs) > 2 else 1
            gap, pad = 32, 24
            board = Image.new("RGB", (pad * 2 + cols * cw + (cols - 1) * gap, pad * 2 + rows * ch + (rows - 1) * gap), (242, 244, 249))
            for i, im in enumerate(imgs):
                r, c = divmod(i, cols)
                board.paste(im, (pad + c * (cw + gap), pad + r * (ch + gap)))
            if board.width > 2600:
                scale = 2600 / board.width
                board = board.resize((2600, int(round(board.height * scale))), Image.Resampling.LANCZOS)
            bpath = out_dir / f"{prefix}_board_{b_idx}.png"
            board.save(str(bpath), optimize=True)
            outputs.append(bpath.resolve().as_posix())
    return outputs


def compile_manual(
    tex_file: Path,
    out_dir: Path,
    version: str,
    expected_pages: int,
    required_markers: dict[int, list[str]],
    render_previews: bool,
    preview_prefix: str,
    min_toc_entries: int = 0,
    dpi: int = 220,
) -> dict[str, Any]:
    work_dir = out_dir / f"work_{tex_file.stem}"
    work_dir.mkdir(parents=True, exist_ok=True)
    env = _tex_env([MANUALS_DIR, out_dir])
    stem = tex_file.stem
    cmd = [
        "xelatex",
        "-interaction=nonstopmode",
        "-halt-on-error",
        f"-output-directory={work_dir.resolve()}",
        str(tex_file.resolve()),
    ]
    log_text = ""
    for pass_no in (1, 2, 3):
        p = _run_cmd(cmd, MANUALS_DIR, env, timeout_s=240)
        log_path = work_dir / f"{stem}.log"
        log_text = log_path.read_text(encoding="utf-8", errors="replace") if log_path.is_file() else p.stdout
        if p.returncode != 0:
            raise RuntimeError(
                f"xelatex failed on {tex_file.name} (pass {pass_no}):\n{p.stdout[-3000:]}\n{p.stderr[-1000:]}"
            )
        if pass_no >= 2 and ("Rerun to get" not in log_text and "Label(s) may have changed" not in log_text):
            break

    built_pdf = work_dir / f"{stem}.pdf"
    final_pdf = out_dir / f"{stem}.pdf"
    shutil.copy2(built_pdf, final_pdf)

    log_issues = _audit_manual_log(log_text, max_overfull_pt=2.0)
    pdf_audit = _audit_manual_pdf(
        final_pdf,
        version,
        expected_pages,
        required_markers,
        min_toc_entries=min_toc_entries,
    )
    all_issues = log_issues + pdf_audit["issues"]
    pdf_audit["log_issues"] = log_issues
    pdf_audit["issues"] = all_issues
    pdf_audit["ok"] = len(all_issues) == 0

    if render_previews:
        pdf_audit["previews"] = _render_previews(final_pdf, out_dir, preview_prefix, dpi=dpi)
    return pdf_audit


QUICK_SAMPLES = ["thumb-academy", "thumb-swiss", "thumb-minimal"]
GUIDE_SAMPLES = [
    "thumb-academy",
    "thumb-oxford",
    "thumb-classic",
    "thumb-minimal",
    "thumb-moss",
    "thumb-swiss",
    "thumb-academy-refined",
    "thumb-swiss-minimal",
    "thumb-mono",
    "font-songhei",
    "font-kaiti",
    "font-thmsong",
    "emp-public",
    "emp-blind",
    "lyx-enhanced",
]


def build_quick(
    out_dir: Path,
    force_samples: bool = False,
    render_previews: bool = False,
    existing_samples: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    ver, _ = read_and_verify_version()
    samples = existing_samples if existing_samples is not None else build_samples(out_dir, QUICK_SAMPLES, force=force_samples)
    write_generated_tex_headers(out_dir, ver, samples)

    tex_path = MANUALS_DIR / "acadpaper-quick-reference.tex"
    markers = {
        1: ["LaTeX与LyX双面速查卡", "三层分工", "六套版式", "四组常用导言区配置", "正文核心命令与环境速查"],
        2: ["LyX2.3/2.4关键设置", "可选增强模块10项可视化组件速查", "LyX表格浮动体嵌套结构", "按四步排查报错", "投稿前五项核对清单"],
    }
    res = compile_manual(
        tex_file=tex_path,
        out_dir=out_dir,
        version=ver,
        expected_pages=2,
        required_markers=markers,
        render_previews=render_previews,
        preview_prefix="preview_quick",
        dpi=220,
    )
    manifest = {
        "version": ver,
        "target": "quick",
        "samples": samples,
        "outputs": {"quick": res},
        "ok": res["ok"],
    }
    (out_dir / "manual_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def build_guide(
    out_dir: Path,
    force_samples: bool = False,
    render_previews: bool = False,
    existing_samples: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    ver, _ = read_and_verify_version()
    samples = existing_samples if existing_samples is not None else build_samples(out_dir, GUIDE_SAMPLES, force=force_samples)
    write_generated_tex_headers(out_dir, ver, samples)

    tex_path = MANUALS_DIR / "acadpaper-visual-guide.tex"
    markers = {
        1: ["图文使用手册", "按需要查阅"],
        2: ["三层分工", "五分钟上手练习"],
        3: ["六套版式（上）", "academy"],
        4: ["六套版式（下）", "moss"],
        5: ["修饰与色板", "十套sRGB色板实样"],
        6: ["字体配置", "楷体"],
        7: ["元数据与脚注", "圈码脚注"],
        8: ["理论与算法", "英文摘要"],
        9: ["文献与附录", "Biber"],
        10: ["实证回归表", "Stata"],
        11: ["子图与横表", "横向宽表"],
        12: ["双盲评审", "人工核对范围"],
        13: ["LyX配置", "10项可视化组件"],
        14: ["LyX导出效果", "浮动体"],
        15: ["常见报错排查", "环境检查命令"],
        16: ["投稿核对清单", "25项公开导言区选项"],
    }
    res = compile_manual(
        tex_file=tex_path,
        out_dir=out_dir,
        version=ver,
        expected_pages=16,
        required_markers=markers,
        render_previews=render_previews,
        preview_prefix="preview_guide",
        min_toc_entries=16,
        dpi=190,
    )
    return {
        "version": ver,
        "target": "guide",
        "samples": samples,
        "outputs": {"guide": res},
        "ok": res["ok"],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Build and verify acadpaper PDF manuals.")
    ap.add_argument("--target", choices=("quick", "guide", "all", "samples"), default="quick")
    ap.add_argument("--out", default=str(REPO_ROOT / "_build" / "manuals"))
    ap.add_argument("--force-samples", action="store_true")
    ap.add_argument("--render-previews", action="store_true")
    args = ap.parse_args()

    out_dir = Path(args.out)
    ver, _ = read_and_verify_version()

    if args.target == "samples":
        samples = build_samples(out_dir, GUIDE_SAMPLES, force=args.force_samples)
        write_generated_tex_headers(out_dir, ver, samples)
        print(json.dumps({"version": ver, "samples": samples}, ensure_ascii=False, indent=2))
        return 0

    if args.target == "quick":
        manifest = build_quick(out_dir, force_samples=args.force_samples, render_previews=args.render_previews)
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
        return 0 if manifest["ok"] else 1

    if args.target == "guide":
        manifest = build_guide(out_dir, force_samples=args.force_samples, render_previews=args.render_previews)
        (out_dir / "manual_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
        return 0 if manifest["ok"] else 1

    # target == "all"
    samples = build_samples(out_dir, GUIDE_SAMPLES, force=args.force_samples)
    write_generated_tex_headers(out_dir, ver, samples)
    q = build_quick(out_dir, render_previews=args.render_previews, existing_samples=samples)
    g = build_guide(out_dir, render_previews=args.render_previews, existing_samples=samples)
    combined = {
        "version": ver,
        "target": "all",
        "samples": samples,
        "outputs": {
            "quick": q["outputs"]["quick"],
            "guide": g["outputs"]["guide"],
        },
        "ok": q["ok"] and g["ok"],
    }
    (out_dir / "manual_manifest.json").write_text(json.dumps(combined, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(combined, ensure_ascii=False, indent=2))
    return 0 if combined["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
