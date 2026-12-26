#!/usr/bin/env python3
"""M0.1 environment, toolchain, and Yinshui fontset provenance probe for acadpaper.

Uses only the Python standard library; detects optional PDF/image Python libraries cleanly.
Never modifies any user TeX installation or configuration.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


def _run(cmd: list[str], env: dict[str, str] | None = None, timeout: int = 20) -> dict[str, Any]:
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            timeout=timeout,
        )
        return {
            "ok": proc.returncode == 0,
            "returncode": proc.returncode,
            "stdout": proc.stdout.strip(),
            "stderr": proc.stderr.strip(),
        }
    except FileNotFoundError:
        return {"ok": False, "returncode": None, "stdout": "", "stderr": "NOT_FOUND"}
    except PermissionError as exc:
        return {"ok": False, "returncode": None, "stdout": "", "stderr": f"PERMISSION_DENIED: {exc}"}
    except subprocess.TimeoutExpired:
        return {"ok": False, "returncode": None, "stdout": "", "stderr": "TIMEOUT"}
    except Exception as exc:
        return {"ok": False, "returncode": None, "stdout": "", "stderr": f"ERROR: {exc}"}


def _find_lyx() -> str | None:
    found = shutil.which("lyx") or shutil.which("LyX")
    if found:
        return found
    candidates = [
        Path(r"C:\Program Files\LyX 2.4\bin\LyX.exe"),
        Path(r"C:\Program Files\LyX 2.3\bin\LyX.exe"),
        Path("/Applications/LyX.app/Contents/MacOS/lyx"),
    ]
    for c in candidates:
        if c.is_file():
            return str(c)
    return None


def _sha256_prefix(path: Path, length: int = 12) -> str | None:
    try:
        h = hashlib.sha256()
        with path.open("rb") as fh:
            for chunk in iter(lambda: fh.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()[:length].upper()
    except Exception:
        return None


def _classify_tex_tree(path_str: str, vars_map: dict[str, str]) -> str:
    norm = path_str.replace("\\", "/").lower()
    for key in ("TEXMFCONFIG", "TEXMFHOME", "TEXMFLOCAL", "TEXMFDIST"):
        val = (vars_map.get(key) or "").replace("\\", "/").lower().rstrip("/")
        if val and norm.startswith(val):
            return key
    return "OTHER"


def probe_environment(sanitize_paths: bool = False) -> dict[str, Any]:
    report: dict[str, Any] = {
        "os": {
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
        },
        "python": {
            "executable": "<redacted>" if sanitize_paths else sys.executable,
            "version": platform.python_version(),
            "packages": {},
        },
        "tools": {},
        "tex_trees": {},
        "yinshui_provenance": {},
        "sandbox_or_permission_notes": [],
    }

    for mod in ("pypdf", "PyPDF2", "fitz", "PIL"):
        try:
            m = __import__(mod)
            report["python"]["packages"][mod] = getattr(m, "__version__", "installed")
        except Exception:
            report["python"]["packages"][mod] = None

    tool_specs: list[tuple[str, list[str]]] = [
        ("xelatex", ["xelatex", "--version"]),
        ("pdflatex", ["pdflatex", "--version"]),
        ("bibtex", ["bibtex", "--version"]),
        ("biber", ["biber", "--version"]),
        ("kpsewhich", ["kpsewhich", "--version"]),
        ("pdffonts", ["pdffonts", "-v"]),
        ("pdftotext", ["pdftotext", "-v"]),
        ("pdfinfo", ["pdfinfo", "-v"]),
        ("pdftoppm", ["pdftoppm", "-v"]),
    ]
    for name, cmd in tool_specs:
        exe = shutil.which(cmd[0])
        res = _run(cmd) if exe else {"ok": False, "returncode": None, "stdout": "", "stderr": "NOT_FOUND"}
        first_line = (res["stdout"] or res["stderr"]).splitlines()[0] if (res["stdout"] or res["stderr"]) else ""
        if "Permission denied" in res["stderr"]:
            report["sandbox_or_permission_notes"].append(f"{name}: {res['stderr'].splitlines()[0]}")
        report["tools"][name] = {
            "found": bool(exe),
            "path": ("<redacted>" if sanitize_paths else exe) if exe else None,
            "ok": res["ok"],
            "version_line": first_line,
            "stderr_head": res["stderr"].splitlines()[0] if (not res["ok"] and res["stderr"]) else "",
        }

    lyx_exe = _find_lyx()
    if lyx_exe:
        res = _run([lyx_exe, "-version"])
        first_line = (res["stdout"] or res["stderr"]).splitlines()[0] if (res["stdout"] or res["stderr"]) else ""
        report["tools"]["lyx"] = {
            "found": True,
            "path": "<redacted>" if sanitize_paths else lyx_exe,
            "ok": res["ok"],
            "version_line": first_line,
            "stderr_head": res["stderr"].splitlines()[0] if (not res["ok"] and res["stderr"]) else "",
        }
    else:
        report["tools"]["lyx"] = {"found": False, "path": None, "ok": False, "version_line": "", "stderr_head": "NOT_FOUND"}

    # Query kpsewhich tree variables & Yinshui provenance
    if report["tools"]["kpsewhich"]["ok"]:
        raw_trees: dict[str, str] = {}
        for var in ("TEXMFDIST", "TEXMFLOCAL", "TEXMFHOME", "TEXMFCONFIG"):
            r = _run(["kpsewhich", f"-var-value={var}"])
            val = r["stdout"].splitlines()[0].strip() if r["ok"] and r["stdout"] else ""
            raw_trees[var] = val
            report["tex_trees"][var] = "<redacted>" if (sanitize_paths and val) else val

        targets = [
            "ctex-fontset-yinshui.def",
            "ctex-fontset-fandol.def",
            "ctex-fontset-windows.def",
            "ctexart.cls",
            "xeCJK.sty",
            "YinshuiSong-Regular.ttf",
            "YinshuiSong-Bold.ttf",
            "YinshuiHei-Regular.ttf",
            "YinshuiHei-Bold.ttf",
            "YinshuiWenKai-Regular.ttf",
            "YinshuiZhuqueFang-Regular.ttf",
        ]
        for t in targets:
            r = _run(["kpsewhich", "-all", t])
            hits = []
            if r["ok"] and r["stdout"]:
                for line in r["stdout"].splitlines():
                    p = line.strip()
                    if not p:
                        continue
                    hits.append(
                        {
                            "tree": _classify_tex_tree(p, raw_trees),
                            "sha256_12": _sha256_prefix(Path(p)),
                            "path": Path(p).name if sanitize_paths else p,
                        }
                    )
            report["yinshui_provenance"][t] = hits

        # Subprocess-only empty TEXMFCONFIG test (never mutates real user config)
        with tempfile.TemporaryDirectory(prefix="acad_empty_texmfcfg_") as empty_cfg:
            iso_env = os.environ.copy()
            iso_env["TEXMFCONFIG"] = empty_cfg
            r_def = _run(["kpsewhich", "-all", "ctex-fontset-yinshui.def"], env=iso_env)
            r_ttf = _run(["kpsewhich", "YinshuiSong-Regular.ttf"], env=iso_env)
            report["yinshui_provenance"]["isolated_empty_TEXMFCONFIG"] = {
                "def_found": bool(r_def["ok"] and r_def["stdout"].strip()),
                "ttf_found": bool(r_ttf["ok"] and r_ttf["stdout"].strip()),
            }

    # Check key TeX package version strings from kpsewhich-located files
    pkg_versions: dict[str, str] = {}
    if report["tools"]["kpsewhich"]["ok"]:
        for fname in ("ctex.sty", "xeCJK.sty", "latex.ltx"):
            r = _run(["kpsewhich", fname])
            if r["ok"] and r["stdout"]:
                p = Path(r["stdout"].splitlines()[0].strip())
                try:
                    text = p.read_text(encoding="utf-8", errors="replace")[:4000]
                    for line in text.splitlines():
                        if any(tok in line for tok in ("ProvidesExplPackage", "ProvidesPackage", "\\def\\fmtversion")):
                            pkg_versions[fname] = line.strip()
                            break
                except Exception:
                    pass
    report["tex_package_headers"] = pkg_versions

    # Writable scratch check
    repo_root = Path(__file__).resolve().parents[1]
    scratch = repo_root / "tests" / "_runs"
    try:
        scratch.mkdir(parents=True, exist_ok=True)
        probe_file = scratch / ".write_probe"
        probe_file.write_text("ok", encoding="utf-8")
        probe_file.unlink()
        report["writable_test_dir"] = True
    except Exception as exc:
        report["writable_test_dir"] = False
        report["sandbox_or_permission_notes"].append(f"writable_test_dir: {exc}")

    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Probe local TeX/LyX/Poppler/Python environment.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    parser.add_argument("--sanitize", action="store_true", help="Redact personal filesystem paths.")
    parser.add_argument("--out", type=Path, default=None, help="Optional file to write JSON report.")
    args = parser.parse_args(argv)

    rep = probe_environment(sanitize_paths=args.sanitize)
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        print(f"OS: {rep['os']['system']} {rep['os']['release']} ({rep['os']['machine']})")
        print(f"Python: {rep['python']['version']} | packages={rep['python']['packages']}")
        for name, info in rep["tools"].items():
            state = "OK" if info["ok"] else ("FOUND_ERR" if info["found"] else "MISSING")
            detail = info["version_line"] or info["stderr_head"]
            print(f"  {name:10s}: {state:9s} | {detail}")
        if rep["yinshui_provenance"]:
            print("Yinshui provenance:")
            for k, v in rep["yinshui_provenance"].items():
                print(f"  {k}: {v}")
        if rep["sandbox_or_permission_notes"]:
            print("Permission/sandbox notes:")
            for n in rep["sandbox_or_permission_notes"]:
                print(f"  - {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
