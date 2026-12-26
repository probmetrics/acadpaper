#!/usr/bin/env python3
"""M3.1 Extended Font Recipe Suite & Local Licensed Minion/Myriad Replication.

Reads tests/font_recipes.json, executes every recipe in an isolated work directory,
checks math/Greek/calligraphic/delimiter/lining-tabular-numeral rendering, dual-extractor
text fidelity, pdffonts family presence, strict zero-fallback on local licensed runs,
and emits separated public & local recipe ledgers.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any

TESTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TESTS_DIR.parent
RECIPES_JSON = TESTS_DIR / "font_recipes.json"

if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

import audit_pdf_fonts
import run_m1
import run_matrix

PROBE_BODY = r"""
\begin{document}
\title{字体配方与数学符号综合检验：Policy 2026}
\author{示例作者甲}
\date{2026年12月}
\maketitle
\begin{abstract}
本探针检验中文宋、粗宋、黑、楷、仿宋，西文正体、斜体、粗体、无衬线（\textsf{Policy 2026 Sans \textbf{Bold}}）以及数学公式符号。
\end{abstract}
\section{数学、希腊字母、花体与伸缩括号}
正文示例：\textbf{加粗宋体}、\textsf{无衬线黑体 Sans 123}、{\kaishu 楷体示例}、{\fangsong 仿宋示例}、\textit{Italic Text} 与首条脚注\footnote{圈码脚注检验。}。
设规则类 $\mathcal{F} \subset \mathcal{X}$，期望算子 $\mathbb{E}[\cdot]$ 与指示函数 $\mathbf{1}\{X_i > 0\}$，粗体参数 $\boldsymbol{\beta}$，算符 $\mathrm{VC}(\Pi)$，负数 $-0.123$：
\begin{equation}
\widehat{\Gamma}_{i}(\alpha,\beta,\theta) = \left[\frac{1}{n}\sum_{j=1}^{n} \left(Y_j - \hat{m}(X_j)\right)\right] + \mathbf{1}\{\mathcal{F}_i \ge 0\} - 0.123
\label{eq:fprobe}
\end{equation}
见式\eqref{eq:fprobe}。
\begin{table}[!htbp]
\caption{齐线与等宽数字检验表}
\centering
{\acadtblnum
\begin{tabular}{lcc}
\toprule
项 & 数值甲 & 数值乙 \\
\midrule
基准估计 & 0.111 & $-0.888$ \\
稳健对照 & 1.234 & $-2.567$ \\
\bottomrule
\end{tabular}}
\end{table}
\end{document}
"""


def _build_tex(rec: dict[str, Any]) -> str:
    pre = rec.get("pre_pkg_preamble", "")
    post = rec.get("post_pkg_preamble", "")
    pre_block = f"\\makeatletter\n{pre}\n\\makeatother\n" if pre else ""
    post_block = f"{post}\n" if post else ""
    return (
        f"\\documentclass[{rec['class_opts']}]{{ctexart}}\n"
        f"{pre_block}"
        f"\\usepackage[{rec['pkg_opts']}]{{acadpaper}}\n"
        f"{post_block}"
        f"{PROBE_BODY}"
    )


def run_m3_1(run_dir: Path, *, only_ids: set[str] | None = None) -> dict[str, Any]:
    env = run_m1._tex_env()
    data = json.loads(RECIPES_JSON.read_text(encoding="utf-8"))
    prev_map: dict[str, dict[str, Any]] = {}
    rep_file = run_dir / "m3_1_report.json"
    if only_ids and rep_file.is_file():
        old = json.loads(rep_file.read_text(encoding="utf-8"))
        for r in old.get("public_results", []) + old.get("local_results", []):
            prev_map[r["id"]] = r
    results: list[dict[str, Any]] = []

    for rec in data["recipes"]:
        rid = rec["id"]
        if only_ids and rid not in only_ids and rid in prev_map:
            results.append(prev_map[rid])
            continue
        engine = rec["engine"]
        exp = rec["expected_outcome"]
        wdir = run_dir / rid
        wdir.mkdir(parents=True, exist_ok=True)
        src = wdir / f"{rid}.tex"
        src.write_text(_build_tex(rec), encoding="utf-8")

        res = run_matrix.compile_tex_isolated(engine, src, wdir, env=env)
        log = res["log"]
        cfg = run_m1._parse_config_lines(log)
        issues = run_m1._check_clean_log(log)

        actual_verdict = "FAIL"
        detail: dict[str, Any] = {
            "returncode": res["returncode"],
            "converged": res["converged"],
            "config": cfg,
            "log_issues": issues,
        }

        if exp == "EXPECTED_REJECT":
            substr = rec.get("expect_error_substr", "")
            hit = (res["returncode"] != 0) and (run_m1._log_contains(log, substr) if substr else True)
            actual_verdict = "EXPECTED_REJECT" if hit else "FAIL"
            detail["error_match"] = hit
        else:
            # PASS or EXPECTED_FALLBACK
            pdf_ok = False
            tool_gap_only = False
            if res["returncode"] == 0 and res["converged"] and res["pdf"]:
                pdf_p = Path(res["pdf"])
                audit = audit_pdf_fonts.audit_pdf(
                    pdf_p,
                    expect_families=rec.get("expect_pdf_families", []),
                    expect_texts=["Policy 2026", "①", "0.111", "1.234"],
                    require_dual_extractors=True,
                )
                detail["pdf_audit_verdict"] = audit["verdict"]
                detail["pdf_failures"] = audit["failures"]
                detail["pdf_unverified"] = audit.get("unverified", [])
                detail["embedded_fonts"] = [f["name"] for f in audit.get("pdffonts", {}).get("fonts", [])]
                if audit.get("pymupdf_diag"):
                    detail["pymupdf_fonts"] = audit["pymupdf_diag"].get("fonts", [])
                if audit["verdict"] == "PASS":
                    pdf_ok = True
                elif (
                    audit["verdict"] == "UNVERIFIED"
                    and not audit["failures"]
                    and "poppler_missing_Adobe-GB1_language_pack" in audit.get("unverified", [])
                    and audit.get("pymupdf_diag")
                    and all(
                        any(ef.lower() in pf.lower() for pf in audit["pymupdf_diag"].get("fonts", []))
                        for ef in rec.get("expect_pdf_families", [])
                    )
                    and all(audit["pymupdf_diag"].get("expect_texts_found", {}).values())
                ):
                    # Honest Plan Section 1.3 recording: Poppler lacks Adobe-GB1 language pack on Windows,
                    # while compile + PyMuPDF font/text audit succeeded; do not falsely mark as FAIL or full Poppler PASS.
                    tool_gap_only = True

            cjk_ok = True
            if rec.get("expected_cjk_provider"):
                cjk_line = cfg.get("cjk", "")
                cjk_ok = any(f"prov={p}" in cjk_line for p in rec["expected_cjk_provider"])
                detail["cjk_provider_ok"] = cjk_ok

            fallback_ok = True
            if rec.get("forbid_fallback"):
                has_fb = ("fallback" in cfg.get("latin", "").lower()) or ("fallback" in cfg.get("cjk", "").lower()) or ("falling back" in log.lower())
                fallback_ok = not has_fb
                detail["zero_fallback_ok"] = fallback_ok

            warn_ok = True
            if exp == "EXPECTED_FALLBACK":
                wsub = rec.get("expect_warn_substr", "")
                warn_ok = run_m1._log_contains(log, wsub) if wsub else True
                detail["warn_match"] = warn_ok

            clean_ok = len(issues) == 0
            if pdf_ok and cjk_ok and fallback_ok and warn_ok and clean_ok:
                actual_verdict = exp
            elif tool_gap_only and cjk_ok and fallback_ok and warn_ok and clean_ok:
                actual_verdict = "UNVERIFIED_POPPLER_GB1_GAP"
            else:
                actual_verdict = "FAIL"

        results.append(
            {
                "id": rid,
                "group": rec["group"],
                "scope": rec["scope"],
                "engine": engine,
                "expected": exp,
                "verdict": actual_verdict,
                "detail": detail,
            }
        )

    summary = {
        "run_dir": str(run_dir),
        "total": len(results),
        "passed_or_expected": sum(1 for r in results if r["verdict"] != "FAIL"),
        "failed": sum(1 for r in results if r["verdict"] == "FAIL"),
        "public_results": [r for r in results if r["scope"] == "public"],
        "local_results": [r for r in results if r["scope"] != "public"],
    }
    (run_dir / "m3_1_report.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run M3.1 font recipes and local licensed replication.")
    parser.add_argument("--run-id", default=dt.datetime.now().strftime("m3_1_%Y%m%d_%H%M%S"))
    parser.add_argument("--only", default="", help="Comma-separated recipe IDs to re-run and merge into existing report")
    args = parser.parse_args(argv)
    run_dir = TESTS_DIR / "_runs" / args.run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    only_set = {x.strip() for x in args.only.split(",") if x.strip()} if args.only else None
    rep = run_m3_1(run_dir, only_ids=only_set)
    for bucket in ("public_results", "local_results"):
        print(f"\n=== {bucket} ({len(rep[bucket])}) ===")
        for r in rep[bucket]:
            print(f"  {r['id']:48s} : {r['verdict']} (exp={r['expected']})")
    print(f"\nTotal: {rep['passed_or_expected']}/{rep['total']} OK, {rep['failed']} FAIL")
    print(f"Report: {run_dir / 'm3_1_report.json'}")
    return 0 if rep["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
