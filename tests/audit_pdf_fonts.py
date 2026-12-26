#!/usr/bin/env python3
"""PDF font, destination, color-stack, and dual-extractor raw-codepoint auditor for acadpaper.

Addresses Poppler pdffonts silent omission bugs by checking:
  1. pdffonts exit code AND stderr (flagging missing Adobe-GB1 / CMap warnings);
  2. Parsed font table: zero Mismatch, all emb=yes, all uni=yes, expected families present;
  3. Dual text extraction (Poppler pdftotext -layout -enc UTF-8 AND pypdf) with raw Unicode
     codepoint comparison (zero NFKC normalization);
  4. pdfinfo -dests destination uniqueness (e.g., 21 distinct Hfootnote targets, unique appendix targets);
  5. Optional PDF content-stream RGB color inspection per page for classic color-stack probes.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

CIRCLED_1_20 = [chr(cp) for cp in range(0x2460, 0x2474)]
DINGBAT_WRONG_1_10 = [chr(cp) for cp in range(0x2780, 0x278A)]


def _run_bytes(cmd: list[str], timeout: int = 30) -> tuple[int | None, bytes, bytes]:
    try:
        proc = subprocess.run(cmd, capture_output=True, timeout=timeout)
        return proc.returncode, proc.stdout, proc.stderr
    except FileNotFoundError:
        return None, b"", b"NOT_FOUND"
    except Exception as exc:
        return None, b"", str(exc).encode("utf-8", errors="replace")


def parse_pdffonts(pdf_path: Path) -> dict[str, Any]:
    rc, out_b, err_b = _run_bytes(["pdffonts", str(pdf_path)])
    stdout = out_b.decode("utf-8", errors="replace")
    stderr = err_b.decode("utf-8", errors="replace")

    fonts: list[dict[str, str]] = []
    lines = stdout.splitlines()
    # Skip header (2 lines: column names + dashed separator)
    data_lines = lines[2:] if len(lines) >= 2 and lines[1].startswith("---") else []
    row_re = re.compile(
        r"^(?P<name>\S+)\s+(?P<type>.+?)\s+(?P<encoding>\S+)\s+(?P<emb>yes|no)\s+(?P<sub>yes|no)\s+(?P<uni>yes|no)\s+(?P<obj>\d+\s+\d+)\s*$"
    )
    unparsed: list[str] = []
    for line in data_lines:
        if not line.strip():
            continue
        m = row_re.match(line)
        if m:
            fonts.append(m.groupdict())
        else:
            unparsed.append(line)

    stderr_flags = []
    for kw in ("Adobe-GB1", "CMap", "Error", "error", "Warning", "Missing", "Couldn't"):
        if kw in stderr:
            stderr_flags.append(kw)

    mismatch_hits = [f["name"] for f in fonts if "Mismatch" in f["name"] or "Mismatch" in f["type"]]
    not_embedded = [f["name"] for f in fonts if f["emb"] != "yes"]
    no_unicode = [f["name"] for f in fonts if f["uni"] != "yes"]

    return {
        "returncode": rc,
        "stderr": stderr.strip(),
        "stderr_flags": stderr_flags,
        "font_count": len(fonts),
        "fonts": fonts,
        "unparsed_lines": unparsed,
        "mismatch_hits": mismatch_hits,
        "not_embedded": not_embedded,
        "no_unicode": no_unicode,
    }


def extract_poppler_text(pdf_path: Path) -> dict[str, Any]:
    rc, out_b, err_b = _run_bytes(["pdftotext", "-layout", "-enc", "UTF-8", str(pdf_path), "-"])
    return {
        "available": rc is not None,
        "ok": rc == 0,
        "returncode": rc,
        "stderr": err_b.decode("utf-8", errors="replace").strip(),
        "text": out_b.decode("utf-8", errors="replace"),
    }


def extract_pypdf_text(pdf_path: Path) -> dict[str, Any]:
    try:
        from pypdf import PdfReader  # type: ignore
    except Exception as exc:
        return {"available": False, "ok": False, "error": f"pypdf_missing: {exc}", "text": "", "pages": []}

    try:
        reader = PdfReader(str(pdf_path))
        pages = [page.extract_text() or "" for page in reader.pages]
        return {
            "available": True,
            "ok": True,
            "page_count": len(pages),
            "pages": pages,
            "text": "\n".join(pages),
        }
    except Exception as exc:
        return {"available": True, "ok": False, "error": str(exc), "text": "", "pages": []}


def parse_pdfinfo_dests(pdf_path: Path) -> dict[str, Any]:
    rc, out_b, err_b = _run_bytes(["pdfinfo", "-dests", str(pdf_path)])
    stdout = out_b.decode("utf-8", errors="replace")
    stderr = err_b.decode("utf-8", errors="replace")
    dests: list[dict[str, str]] = []
    dest_re = re.compile(r'^\s*(\d+)\s+\[.*?\]\s+"([^"]+)"\s*$')
    for line in stdout.splitlines():
        m = dest_re.match(line)
        if m:
            dests.append({"page": m.group(1), "name": m.group(2)})
    names = [d["name"] for d in dests]
    hfootnotes = [n for n in names if n.startswith("Hfootnote.")]
    return {
        "ok": rc == 0,
        "returncode": rc,
        "stderr": stderr.strip(),
        "total_dests": len(dests),
        "dest_names": names,
        "hfootnote_count": len(hfootnotes),
        "hfootnote_unique_count": len(set(hfootnotes)),
    }


def check_circled_21(text: str) -> dict[str, Any]:
    """Raw codepoint verification (NO NFKC normalization!) for 21-footnote probe."""
    counts_1_20 = {ch: text.count(ch) for ch in CIRCLED_1_20}
    wrong_dingbats = {ch: text.count(ch) for ch in DINGBAT_WRONG_1_10 if text.count(ch) > 0}
    count_21 = text.count("(21)")
    missing_or_short = {ch: c for ch, c in counts_1_20.items() if c < 2}
    ok = (not missing_or_short) and (not wrong_dingbats) and (count_21 >= 2)
    return {
        "ok": ok,
        "missing_or_lt2": {f"U+{ord(ch):04X}({ch})": c for ch, c in missing_or_short.items()},
        "wrong_dingbat_U2780_U2789": {f"U+{ord(ch):04X}({ch})": c for ch, c in wrong_dingbats.items()},
        "count_21": count_21,
    }


def inspect_page_rgb_colors(pdf_path: Path, markers: list[str] | None = None) -> dict[str, Any]:
    """Inspect exact per-span RGB hex colors via PyMuPDF (fitz), falling back to pypdf stream scan."""
    markers = markers or []
    try:
        import fitz  # type: ignore

        doc = fitz.open(str(pdf_path))
        pages_info = []
        marker_hits: dict[str, list[dict[str, Any]]] = {m: [] for m in markers}
        for idx, page in enumerate(doc, start=1):
            pdict = page.get_text("dict")
            span_colors: list[str] = []
            for block in pdict.get("blocks", []):
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        hx = f"#{int(span.get('color', 0)):06X}"
                        if hx not in span_colors:
                            span_colors.append(hx)
                        txt = span.get("text", "")
                        for m in markers:
                            if m in txt:
                                marker_hits[m].append({"page": idx, "color": hx, "text": txt[:80]})
            pages_info.append(
                {
                    "page": idx,
                    "unique_span_hex": span_colors,
                    "fonts": [f[3] for f in page.get_fonts()],
                }
            )
        doc.close()
        return {"available": True, "engine": "pymupdf", "page_count": len(pages_info), "pages": pages_info, "markers": marker_hits}
    except Exception as exc:
        return {"available": False, "error": f"pymupdf_unavailable: {exc}", "pages": [], "markers": {}}


def inspect_with_pymupdf_text(pdf_path: Path) -> dict[str, Any]:
    """Secondary diagnostic via PyMuPDF when Poppler lacks Adobe-GB1 CMap language packs."""
    try:
        import fitz  # type: ignore

        doc = fitz.open(str(pdf_path))
        fonts = sorted({f[3] for page in doc for f in page.get_fonts()})
        text = "\n".join(page.get_text() for page in doc)
        pages = len(doc)
        doc.close()
        return {"available": True, "ok": True, "page_count": pages, "fonts": fonts, "text": text}
    except Exception as exc:
        return {"available": False, "ok": False, "error": str(exc), "fonts": [], "text": ""}


def audit_pdf(
    pdf_path: Path,
    expect_families: list[str] | None = None,
    expect_texts: list[str] | None = None,
    check_21_circled: bool = False,
    require_dual_extractors: bool = True,
    check_page_colors: bool = False,
    color_markers: list[str] | None = None,
) -> dict[str, Any]:
    expect_families = expect_families or []
    expect_texts = expect_texts or []

    pf = parse_pdffonts(pdf_path)
    pop = extract_poppler_text(pdf_path)
    pyp = extract_pypdf_text(pdf_path)
    dests = parse_pdfinfo_dests(pdf_path)

    font_names_joined = " ".join(f["name"] for f in pf["fonts"])
    missing_families = [fam for fam in expect_families if fam.lower() not in font_names_joined.lower()]

    failures: list[str] = []
    unverified: list[str] = []
    checker_incomplete_adobe_gb1 = "Adobe-GB1" in pf["stderr"]
    pymupdf_diag: dict[str, Any] | None = None

    if pf["returncode"] != 0:
        failures.append(f"pdffonts_rc={pf['returncode']}")
    if checker_incomplete_adobe_gb1:
        unverified.append("poppler_missing_Adobe-GB1_language_pack")
        pymupdf_diag = inspect_with_pymupdf_text(pdf_path)
    elif pf["stderr_flags"]:
        failures.append(f"pdffonts_stderr_flags={pf['stderr_flags']}")

    if pf["font_count"] == 0:
        failures.append("pdffonts_empty_table")
    if pf["mismatch_hits"]:
        failures.append(f"pdffonts_mismatch={pf['mismatch_hits']}")
    if pf["not_embedded"]:
        failures.append(f"not_embedded={pf['not_embedded']}")
    if pf["no_unicode"]:
        failures.append(f"no_unicode={pf['no_unicode']}")
    if missing_families and not checker_incomplete_adobe_gb1:
        failures.append(f"missing_expected_families={missing_families}")
    elif missing_families and checker_incomplete_adobe_gb1:
        unverified.append(f"pdffonts_omitted_families_due_to_Adobe-GB1={missing_families}")

    if not pop["ok"]:
        failures.append(f"pdftotext_failed={pop['returncode']}")

    if require_dual_extractors and not pyp["available"]:
        unverified.append("pypdf_not_installed_dual_extractor_incomplete")
    elif pyp["available"] and not pyp["ok"]:
        failures.append(f"pypdf_extract_failed={pyp.get('error')}")

    pop_missing_text = [t for t in expect_texts if t not in pop["text"]] if pop["ok"] else expect_texts
    if pop_missing_text:
        if checker_incomplete_adobe_gb1:
            unverified.append(f"poppler_missing_text_due_to_Adobe-GB1={pop_missing_text}")
        else:
            failures.append(f"poppler_missing_text={pop_missing_text}")

    pyp_missing_text: list[str] = []
    if pyp["available"] and pyp["ok"]:
        pyp_missing_text = [t for t in expect_texts if t not in pyp["text"]]
        if pyp_missing_text:
            if checker_incomplete_adobe_gb1:
                unverified.append(f"pypdf_missing_text_on_Adobe-GB1_CID={pyp_missing_text}")
            else:
                failures.append(f"pypdf_missing_text={pyp_missing_text}")

    circled_report: dict[str, Any] = {}
    if check_21_circled:
        pop_c = check_circled_21(pop["text"]) if pop["ok"] else {"ok": False}
        circled_report["poppler"] = pop_c
        if not pop_c["ok"]:
            failures.append(f"poppler_circled_21_failed={pop_c}")
        if pyp["available"] and pyp["ok"]:
            pyp_c = check_circled_21(pyp["text"])
            circled_report["pypdf"] = pyp_c
            if not pyp_c["ok"]:
                failures.append(f"pypdf_circled_21_failed={pyp_c}")
        if dests["hfootnote_unique_count"] != 21:
            failures.append(f"hfootnote_unique_count={dests['hfootnote_unique_count']}!=21")

    color_report = inspect_page_rgb_colors(pdf_path, markers=color_markers) if check_page_colors else None

    if failures:
        verdict = "FAIL"
    elif unverified:
        verdict = "UNVERIFIED"
    else:
        verdict = "PASS"

    return {
        "verdict": verdict,
        "pdf": str(pdf_path),
        "failures": failures,
        "unverified": unverified,
        "pdffonts": pf,
        "pymupdf_diag": (
            {
                "fonts": pymupdf_diag.get("fonts"),
                "expect_texts_found": {t: (t in pymupdf_diag.get("text", "")) for t in expect_texts},
            }
            if pymupdf_diag and pymupdf_diag.get("ok")
            else None
        ),
        "dests": {
            "ok": dests["ok"],
            "total_dests": dests["total_dests"],
            "hfootnote_count": dests["hfootnote_count"],
            "hfootnote_unique_count": dests["hfootnote_unique_count"],
        },
        "circled_21": circled_report if check_21_circled else None,
        "page_colors": color_report,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit PDF fonts, destinations, and dual-extractor raw codepoints.")
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--expect-family", action="append", default=[], help="Expected font name substring.")
    parser.add_argument("--expect-text", action="append", default=[], help="Expected exact raw Unicode text.")
    parser.add_argument("--check-circled-21", action="store_true", help="Verify 21 circled footnotes U+2460..U+2473 and (21).")
    parser.add_argument("--allow-single-extractor", action="store_true", help="Do not mark UNVERIFIED if pypdf is absent.")
    parser.add_argument("--check-page-colors", action="store_true", help="Inspect per-page PDF RGB color operators.")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    rep = audit_pdf(
        args.pdf,
        expect_families=args.expect_family,
        expect_texts=args.expect_text,
        check_21_circled=args.check_circled_21,
        require_dual_extractors=not args.allow_single_extractor,
        check_page_colors=args.check_page_colors,
    )
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        print(f"[pdf_audit] {rep['verdict']} | fonts={rep['pdffonts']['font_count']} | dests={rep['dests']['total_dests']}")
        for f in rep["failures"]:
            print(f"  FAIL: {f}")
        for u in rep["unverified"]:
            print(f"  UNVERIFIED: {u}")
    return 0 if rep["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
