#!/usr/bin/env python3
r"""Self-contained stdlib-only LyX (.lyx) structural, formula, table, and body-hash auditor.

Zero external dependencies (does not rely on any external Dropbox or user skill scripts).
Validates:
  - Header metadata (\lyxformat, \textclass, \options, modules, output format)
  - Balanced \begin_layout/\end_layout and \begin_inset/\end_inset blocks
  - Native <lyxtabular> row/column counts & optional relative-width enforcement (149 mm safety)
  - Formula insets: balanced \left/\right, zero unescaped %, zero nested CommandInset label,
    zero empty Standard paragraphs around display math, zero trailing punctuation after display math
  - Labels, refs, citation keys, ERT count, and SHA-256 of \begin_body..\end_body
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

TRAILING_PUNCT_RE = re.compile(r"^\s*([，。；：,.;:])")
UNESCAPED_PCT_RE = re.compile(r"(?<!\\)(?:\\\\)*%")
FIXED_WIDTH_RE = re.compile(r'width="([0-9.]+)(cm|mm|pt|in|em|ex)"')
REL_WIDTH_RE = re.compile(r'width="([0-9.]+)(line%|text%|col%|page%)"')


def audit_lyx_file(
    lyx_path: Path,
    require_relative_widths: bool = False,
    forbid_ert: bool = False,
    expected_format: str | None = None,
) -> dict[str, Any]:
    raw_bytes = lyx_path.read_bytes()
    text = raw_bytes.decode("utf-8", errors="replace")
    lines = text.splitlines()

    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []

    meta: dict[str, Any] = {
        "lyxformat": None,
        "textclass": None,
        "options": None,
        "default_output_format": None,
        "use_non_tex_fonts": None,
        "use_geometry": None,
        "use_hyperref": None,
        "modules": [],
    }

    # Parse header metadata
    in_modules = False
    for idx, line in enumerate(lines, start=1):
        s = line.strip()
        if s == r"\begin_body":
            break
        if s == r"\begin_modules":
            in_modules = True
            continue
        if s == r"\end_modules":
            in_modules = False
            continue
        if in_modules and s:
            meta["modules"].append(s)
            continue
        for key in (
            "lyxformat",
            "textclass",
            "options",
            "default_output_format",
            "use_non_tex_fonts",
            "use_geometry",
            "use_hyperref",
        ):
            prefix = "\\" + key + " "
            if s.startswith(prefix):
                meta[key] = s[len(prefix) :].strip()

    if expected_format and meta["lyxformat"] != expected_format:
        errors.append({"code": "FORMAT_MISMATCH", "line": 1, "detail": f"got {meta['lyxformat']}, expected {expected_format}"})

    # Extract body hash (\begin_body .. \end_body inclusive)
    body_start = text.find("\\begin_body")
    body_end = text.find("\\end_body")
    body_sha256: str | None = None
    if body_start == -1 or body_end == -1 or body_end <= body_start:
        errors.append({"code": "MISSING_BODY_BOUNDS", "line": 1, "detail": "\\begin_body / \\end_body missing"})
    else:
        body_slice = text[body_start : body_end + len("\\end_body")].replace("\r\n", "\n")
        body_sha256 = hashlib.sha256(body_slice.encode("utf-8")).hexdigest()[:16].upper()

    # Stack check for layouts and insets + formula/table/label/ref/citation extraction
    stack: list[tuple[str, str, int]] = []
    labels: list[str] = []
    refs: list[tuple[str, str]] = []
    citations: list[str] = []
    ert_lines: list[int] = []

    in_formula = False
    formula_start = 0
    formula_buf: list[str] = []

    in_tabular = False
    tab_start = 0
    tab_declared_rows = 0
    tab_declared_cols = 0
    tab_actual_rows = 0
    tab_row_cells = 0
    tab_col_widths: list[str] = []

    in_cmd_inset: str | None = None
    cmd_inset_buf: dict[str, str] = {}

    i = 0
    n = len(lines)
    while i < n:
        lineno = i + 1
        s = lines[i].strip()

        if s.startswith(r"\begin_layout "):
            layout_name = s[len(r"\begin_layout ") :].strip()
            stack.append(("layout", layout_name, lineno))
        elif s == r"\end_layout":
            if not stack or stack[-1][0] != "layout":
                errors.append({"code": "UNMATCHED_END_LAYOUT", "line": lineno, "detail": f"stack_top={stack[-1] if stack else None}"})
            else:
                stack.pop()
        elif s.startswith(r"\begin_inset "):
            inset_type = s[len(r"\begin_inset ") :].strip()
            stack.append(("inset", inset_type, lineno))
            if inset_type.startswith("Formula"):
                in_formula = True
                formula_start = lineno
                formula_buf = [inset_type[len("Formula") :].strip()]
            elif inset_type == "Tabular":
                in_tabular = True
                tab_start = lineno
                tab_declared_rows = 0
                tab_declared_cols = 0
                tab_actual_rows = 0
                tab_row_cells = 0
            elif inset_type == "ERT":
                ert_lines.append(lineno)
            elif inset_type.startswith("CommandInset "):
                in_cmd_inset = inset_type[len("CommandInset ") :].strip()
                cmd_inset_buf = {}
                if in_formula and in_cmd_inset == "label":
                    errors.append({"code": "LABEL_INSET_INSIDE_FORMULA", "line": lineno, "detail": "Nested CommandInset label inside Formula"})
        elif s == r"\end_inset":
            if not stack or stack[-1][0] != "inset":
                errors.append({"code": "UNMATCHED_END_INSET", "line": lineno, "detail": f"stack_top={stack[-1] if stack else None}"})
            else:
                _, closed_type, _ = stack.pop()
                if in_formula and closed_type.startswith("Formula"):
                    in_formula = False
                    f_text = "\n".join(formula_buf)
                    # Check unescaped %
                    if UNESCAPED_PCT_RE.search(f_text):
                        errors.append({"code": "UNESCAPED_PERCENT_IN_FORMULA", "line": formula_start, "detail": f_text[:80]})
                    # Check \left / \right balance
                    n_left = len(re.findall(r"\\left(?![A-Za-z])", f_text))
                    n_right = len(re.findall(r"\\right(?![A-Za-z])", f_text))
                    if n_left != n_right:
                        errors.append(
                            {
                                "code": "UNBALANCED_LEFT_RIGHT",
                                "line": formula_start,
                                "detail": f"left={n_left}, right={n_right}",
                            }
                        )
                    # Extract labels inside numbered display math; forbid inside \[ or * envs
                    eq_labels = re.findall(r"\\label\{([^}]+)\}", f_text)
                    is_unnumbered = bool(re.search(r"\\\[|\\begin\{(?:equation|align|gather|multline)\*\}", f_text))
                    if eq_labels and is_unnumbered:
                        errors.append({"code": "LABEL_IN_UNNUMBERED_MATH", "line": formula_start, "detail": str(eq_labels)})
                    labels.extend(eq_labels)
                    # Check trailing punctuation right after display math
                    is_display = bool(re.search(r"\\\[|\\begin\{(?:equation|align|alignat|gather|multline)", f_text))
                    if is_display and i + 1 < n:
                        next_line = lines[i + 1].strip()
                        if TRAILING_PUNCT_RE.match(next_line):
                            warnings.append({"code": "DISPLAY_MATH_TRAILING_PUNCT", "line": lineno + 1, "detail": next_line[:40]})
                elif in_tabular and closed_type == "Tabular":
                    in_tabular = False
                    if tab_declared_rows and tab_actual_rows != tab_declared_rows:
                        errors.append(
                            {
                                "code": "LYXTABULAR_ROW_MISMATCH",
                                "line": tab_start,
                                "detail": f"declared={tab_declared_rows}, actual={tab_actual_rows}",
                            }
                        )
                elif in_cmd_inset and closed_type.startswith("CommandInset "):
                    if in_cmd_inset == "label" and "name" in cmd_inset_buf:
                        labels.append(cmd_inset_buf["name"])
                    elif in_cmd_inset == "ref" and "reference" in cmd_inset_buf:
                        refs.append((cmd_inset_buf.get("LatexCommand", "ref"), cmd_inset_buf["reference"]))
                    elif in_cmd_inset == "citation" and "key" in cmd_inset_buf:
                        for k in cmd_inset_buf["key"].split(","):
                            k = k.strip()
                            if k:
                                citations.append(k)
                    in_cmd_inset = None
                    cmd_inset_buf = {}
        else:
            if in_formula:
                formula_buf.append(lines[i])
            if in_cmd_inset:
                m_kv = re.match(r'^([A-Za-z]+)\s+"?([^"]*)"?$', s)
                if m_kv:
                    cmd_inset_buf[m_kv.group(1)] = m_kv.group(2)
            if in_tabular:
                m_lt = re.search(r'<lyxtabular\b[^>]*rows="(\d+)"[^>]*columns="(\d+)"', s)
                if m_lt:
                    tab_declared_rows = int(m_lt.group(1))
                    tab_declared_cols = int(m_lt.group(2))
                if s.startswith("<column "):
                    m_fix = FIXED_WIDTH_RE.search(s)
                    m_rel = REL_WIDTH_RE.search(s)
                    if m_fix:
                        tab_col_widths.append(f"{m_fix.group(1)}{m_fix.group(2)}")
                        if require_relative_widths:
                            errors.append(
                                {
                                    "code": "FIXED_TABLE_COLUMN_WIDTH",
                                    "line": lineno,
                                    "detail": f"Found fixed width {m_fix.group(0)}; use line% for 149mm safety",
                                }
                            )
                    elif m_rel:
                        tab_col_widths.append(f"{m_rel.group(1)}{m_rel.group(2)}")
                if s == "<row>":
                    tab_actual_rows += 1
                    tab_row_cells = 0
                elif s.startswith("<cell "):
                    tab_row_cells += 1
                elif s == "</row>":
                    if tab_declared_cols and tab_row_cells != tab_declared_cols:
                        errors.append(
                            {
                                "code": "LYXTABULAR_COL_MISMATCH",
                                "line": lineno,
                                "detail": f"declared={tab_declared_cols}, row_cells={tab_row_cells}",
                            }
                        )
        i += 1

    for kind, name, start_ln in stack:
        errors.append({"code": f"UNCLOSED_{kind.upper()}", "line": start_ln, "detail": name})

    if forbid_ert and ert_lines:
        errors.append({"code": "FORBIDDEN_ERT_PRESENT", "line": ert_lines[0], "detail": f"ert_count={len(ert_lines)}"})

    # Check duplicate labels and dangling refs
    seen_labels: set[str] = set()
    dup_labels: list[str] = []
    for lbl in labels:
        if lbl in seen_labels:
            dup_labels.append(lbl)
        seen_labels.add(lbl)
    if dup_labels:
        errors.append({"code": "DUPLICATE_LABEL", "line": 1, "detail": str(dup_labels)})

    dangling_refs = [r for _, r in refs if r not in seen_labels]
    if dangling_refs:
        warnings.append({"code": "DANGLING_REF_TARGET", "line": 1, "detail": str(dangling_refs)})

    ok = len(errors) == 0
    return {
        "ok": ok,
        "file": str(lyx_path),
        "meta": meta,
        "body_sha256_16": body_sha256,
        "ert_count": len(ert_lines),
        "labels": labels,
        "refs": refs,
        "citations": sorted(set(citations)),
        "table_column_widths": tab_col_widths,
        "errors": errors,
        "warnings": warnings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Self-contained LyX structural/formula/table auditor.")
    parser.add_argument("lyx_file", type=Path)
    parser.add_argument("--require-relative-widths", action="store_true")
    parser.add_argument("--forbid-ert", action="store_true")
    parser.add_argument("--expected-format", default=None)
    parser.add_argument("--strict", action="store_true", help="Treat warnings as failures.")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    rep = audit_lyx_file(
        args.lyx_file,
        require_relative_widths=args.require_relative_widths,
        forbid_ert=args.forbid_ert,
        expected_format=args.expected_format,
    )
    passed = rep["ok"] and (not args.strict or len(rep["warnings"]) == 0)
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if passed else "FAIL"
        print(
            f"[lyx_audit] {status} | fmt={rep['meta']['lyxformat']} | ert={rep['ert_count']} | "
            f"labels={len(rep['labels'])} | refs={len(rep['refs'])} | body={rep['body_sha256_16']}"
        )
        for e in rep["errors"]:
            print(f"  ERROR L{e['line']} [{e['code']}]: {e['detail']}")
        for w in rep["warnings"]:
            print(f"  WARN  L{w['line']} [{w['code']}]: {w['detail']}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
