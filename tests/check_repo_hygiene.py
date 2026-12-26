#!/usr/bin/env python3
"""Public repository, release archive, and PDF metadata hygiene checker for acadpaper.

Uses only the Python standard library (with optional pypdf/pdfinfo inspection when available).
Never relies solely on .gitignore: inspects explicit candidate/tracked file lists and archives.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Iterable

FORBIDDEN_NAME_PATTERNS = (
    "acadpaper_*audit*.md",
    "acadpaper_*review*.md",
    "acadpaper_technical_design.md",
    "acadpaper_development_plan.md",
    "paper_pdflatex_minion.lyx",
    ".local_hygiene_patterns.txt",
    "*.otf",
    "*.ttf",
    "*.ttc",
    "*.woff",
    "*.woff2",
    "*.pfb",
    "*.pfm",
    "*.afm",
    "*.tfm",
    "*.vf",
    "*.map",
    "*.enc",
    "*.log",
    "*.fls",
    "*.aux",
    "*.bbl",
    "*.bcf",
    "*.blg",
    "*.synctex.gz",
)

TEXT_EXTENSIONS = {
    ".tex",
    ".sty",
    ".cls",
    ".def",
    ".lyx",
    ".module",
    ".layout",
    ".bib",
    ".md",
    ".txt",
    ".py",
    ".json",
    ".yml",
    ".yaml",
    ".toml",
    ".sh",
    ".ps1",
}

FORBIDDEN_CONTENT_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("windows_user_path", re.compile(r"[A-Za-z]:[/\\]Users[/\\][A-Za-z0-9._-]+", re.IGNORECASE)),
    ("macos_user_path", re.compile(r"/Users/[A-Za-z0-9._-]+/")),
)


def _load_extra_rules(repo_root: Path | None) -> tuple[tuple[str, re.Pattern[str]], ...]:
    """Load optional local-only regex rules from git-ignored file or env var.
    Public script NEVER hardcodes private strings or self-exemptions!
    """
    import os

    rules: list[tuple[str, re.Pattern[str]]] = []
    candidates: list[Path] = []
    env_p = os.environ.get("ACADPAPER_LOCAL_HYGIENE_PATTERNS", "").strip()
    if env_p:
        candidates.append(Path(env_p))
    if repo_root is not None:
        local_p = repo_root / "tests" / ".local_hygiene_patterns.txt"
        if local_p.is_file():
            candidates.append(local_p)
    for cp in candidates:
        if not cp.is_file():
            continue
        for idx, raw_ln in enumerate(cp.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
            ln = raw_ln.strip()
            if not ln or ln.startswith("#"):
                continue
            if ":" in ln:
                rname, rpat = ln.split(":", 1)
                rules.append((f"local_{rname.strip()}", re.compile(rpat.strip(), re.IGNORECASE)))
            else:
                rules.append((f"local_rule_{idx}", re.compile(ln, re.IGNORECASE)))
    return tuple(rules)


def _match_forbidden_name(rel_posix: str) -> str | None:
    name = Path(rel_posix).name
    for pat in FORBIDDEN_NAME_PATTERNS:
        if fnmatch.fnmatch(name.lower(), pat.lower()) or fnmatch.fnmatch(rel_posix.lower(), pat.lower()):
            return pat
    return None


def _scan_text_bytes(
    rel_posix: str,
    raw: bytes,
    extra_rules: tuple[tuple[str, re.Pattern[str]], ...] = (),
) -> list[dict[str, str | int]]:
    if Path(rel_posix).suffix.lower() not in TEXT_EXTENSIONS:
        return []
    text = raw.decode("utf-8", errors="replace")
    hits: list[dict[str, str | int]] = []
    all_rules = FORBIDDEN_CONTENT_RULES + extra_rules
    for lineno, line in enumerate(text.splitlines(), start=1):
        for rule_name, pattern in all_rules:
            m = pattern.search(line)
            if m:
                hits.append(
                    {
                        "file": rel_posix,
                        "line": lineno,
                        "rule": rule_name,
                        "match": m.group(0),
                    }
                )
    return hits


def _scan_pdf_metadata_bytes(
    rel_posix: str,
    raw: bytes,
    extra_rules: tuple[tuple[str, re.Pattern[str]], ...] = (),
) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    all_rules = FORBIDDEN_CONTENT_RULES + extra_rules
    try:
        from io import BytesIO
        from pypdf import PdfReader  # type: ignore

        reader = PdfReader(BytesIO(raw))
        meta = reader.metadata or {}
        for k, v in meta.items():
            val = str(v)
            for rule_name, pattern in all_rules:
                if pattern.search(val):
                    issues.append({"file": rel_posix, "rule": f"pdf_meta:{k}:{rule_name}", "match": val})
        if getattr(reader, "attachments", None):
            for att_name in reader.attachments.keys():
                pat = _match_forbidden_name(att_name)
                if pat:
                    issues.append({"file": rel_posix, "rule": f"pdf_attachment:{pat}", "match": att_name})
    except Exception:
        snippet = raw[:65536].decode("latin-1", errors="ignore")
        for rule_name, pattern in all_rules:
            if pattern.search(snippet):
                issues.append({"file": rel_posix, "rule": f"pdf_raw:{rule_name}", "match": rule_name})
    return issues


def collect_git_candidates(repo_root: Path, mode: str) -> list[Path]:
    if mode == "tracked":
        cmd = ["git", "-C", str(repo_root), "ls-files"]
    elif mode == "staged":
        cmd = ["git", "-C", str(repo_root), "diff", "--cached", "--name-only"]
    else:
        # public candidates: tracked + untracked non-ignored
        cmd = ["git", "-C", str(repo_root), "ls-files", "--cached", "--others", "--exclude-standard"]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"git ls-files failed: {proc.stderr.strip()}")
    paths: list[Path] = []
    for line in proc.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        p = repo_root / line
        if p.is_file():
            paths.append(p)
    return paths


def check_paths(repo_root: Path, files: Iterable[Path]) -> dict[str, object]:
    extra_rules = _load_extra_rules(repo_root)
    name_violations: list[dict[str, str]] = []
    content_violations: list[dict[str, str | int]] = []
    pdf_violations: list[dict[str, str]] = []
    scanned = 0

    for fp in sorted(files):
        rel_posix = fp.relative_to(repo_root).as_posix()
        scanned += 1
        pat = _match_forbidden_name(rel_posix)
        if pat:
            name_violations.append({"file": rel_posix, "pattern": pat})
        raw = fp.read_bytes()
        content_violations.extend(_scan_text_bytes(rel_posix, raw, extra_rules))
        if fp.suffix.lower() == ".pdf":
            pdf_violations.extend(_scan_pdf_metadata_bytes(rel_posix, raw, extra_rules))

    ok = not (name_violations or content_violations or pdf_violations)
    return {
        "ok": ok,
        "scanned_files": scanned,
        "name_violations": name_violations,
        "content_violations": content_violations,
        "pdf_violations": pdf_violations,
    }


def check_zip_archive(archive_path: Path) -> dict[str, object]:
    name_violations: list[dict[str, str]] = []
    content_violations: list[dict[str, str | int]] = []
    pdf_violations: list[dict[str, str]] = []
    scanned = 0

    with zipfile.ZipFile(archive_path, "r") as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            rel_posix = info.filename.replace("\\", "/")
            scanned += 1
            pat = _match_forbidden_name(rel_posix)
            if pat:
                name_violations.append({"file": rel_posix, "pattern": pat})
            raw = zf.read(info.filename)
            content_violations.extend(_scan_text_bytes(rel_posix, raw))
            if rel_posix.lower().endswith(".pdf"):
                pdf_violations.extend(_scan_pdf_metadata_bytes(rel_posix, raw))

    ok = not (name_violations or content_violations or pdf_violations)
    return {
        "ok": ok,
        "archive": str(archive_path),
        "scanned_files": scanned,
        "name_violations": name_violations,
        "content_violations": content_violations,
        "pdf_violations": pdf_violations,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check acadpaper public repository/archive hygiene.")
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument(
        "--mode",
        choices=("public", "tracked", "staged"),
        default="public",
        help="Which git file set to scan.",
    )
    parser.add_argument("--archive", type=Path, default=None, help="Optional release .zip archive to inspect.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    args = parser.parse_args(argv)

    if args.archive is not None:
        report = check_zip_archive(args.archive)
    else:
        files = collect_git_candidates(args.repo, args.mode)
        report = check_paths(args.repo, files)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if report["ok"] else "FAIL"
        print(f"[hygiene] {status} | scanned={report['scanned_files']}")
        for key in ("name_violations", "content_violations", "pdf_violations"):
            items = report[key]
            if items:
                print(f"  {key} ({len(items)}):")
                for item in items:
                    print(f"    - {item}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
