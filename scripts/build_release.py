#!/usr/bin/env python3
r"""Build and independently verify acadpaper release archives from single source tex/latex/acadpaper/.

Single-source version: read dynamically from tex/latex/acadpaper/acadpaper.sty
(\ProvidesPackage) and verified across all 15 runtime .sty modules.

Generates into --dist:
  1. acadpaper-tds-v{VERSION}.zip            (TDS tree: tex/latex/acadpaper/ + doc/latex/acadpaper/)
  2. acadpaper-latex-xelatex-v{VERSION}.zip  (Self-contained flat XeLaTeX starter bundle)
  3. acadpaper-latex-pdflatex-v{VERSION}.zip (Self-contained flat pdfLaTeX starter bundle)
  4. acadpaper-lyx-xelatex-v{VERSION}.zip    (Self-contained flat XeLaTeX LyX bundle: both base & enhanced at root + optional-module/)
  5. acadpaper-lyx-pdflatex-v{VERSION}.zip   (Self-contained flat pdfLaTeX LyX bundle + optional-module/)
  6. SHA256SUMS.txt

With --verify, runs full independent empty-directory unpack & compile checks WITH
hermetically isolated TEXMFHOME (never relying on repo TEXINPUTS or user TEXMFHOME):
  - Single-source 15-.sty version parity assertion
  - Zip content hygiene audit + zero broken relative Markdown link check across all 5 archives
  - TDS unpack to isolated temp TEXMFHOME + compile from outside tree + strict .fls containment & SHA-256 verification
  - Flat TeX Xe/pdf unpack (incl. paper_minimal_cover.tex) + Biber convergence + strict .fls containment & SHA-256 verification
  - Flat LyX Xe/pdf unpack + real LyX 2.4.4 (-e xetex/pdflatex & -e pdf4/pdf2) + LyX 2.3 check when installed
  - Flat LyX enhanced module in-place root verification (isolated -userdir + configure.py, NO file copy)
  - Negative missing-module trap test (isolated TEXMFHOME) + out-of-bundle .fls rejection self-test
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import posixpath
import re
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
SCRIPTS_DIR = REPO_ROOT / "scripts"
MANUALS_BUILD_DIR = REPO_ROOT / "_build" / "manuals"
LYX24_EXE = Path(r"C:\Program Files\LyX 2.4\bin\LyX.exe")
LYX23_EXE = Path(r"C:\Program Files (x86)\LyX 2.3\bin\LyX.exe")
GITHUB_BASE = "https://github.com/probmetrics/acadpaper"

for _p in (TESTS_DIR, SCRIPTS_DIR):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import build_manuals
import check_repo_hygiene
import run_m1
import run_matrix

FORBIDDEN_ZIP_PATTERNS = (
    "acadpaper_technical_design.md",
    "acadpaper_development_plan.md",
    "acadpaper_post_audit",
    "anonymous_implementation_audit",
    "documentation_and_visual_design_review",
    "design_audit",
    "design_plan_review",
    "paper_pdflatex_minion.lyx",
    ".otf",
    ".ttf",
    ".pfb",
    ".tfm",
    ".vf",
)

MD_LINK_RE = re.compile(r"(!?\[[^\]]*\]\()([^)\s]+)((?:\s+\"[^\"]*\")?\))")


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


VERSION, _STY_VERSIONS = read_and_verify_version()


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


def _ensure_quick_reference_pdf(version: str) -> Path:
    """Ensure _build/manuals/acadpaper-quick-reference.pdf exists and matches current version."""
    pdf_path = MANUALS_BUILD_DIR / "acadpaper-quick-reference.pdf"
    manifest_path = MANUALS_BUILD_DIR / "manual_manifest.json"
    if pdf_path.is_file() and manifest_path.is_file():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            q = manifest.get("outputs", {}).get("quick", {})
            if (
                manifest.get("version") == version
                and manifest.get("ok") is True
                and q.get("pages") == 2
                and q.get("sha256") == _sha256(pdf_path)
            ):
                return pdf_path
        except Exception:
            pass
    manifest = build_manuals.build_quick(MANUALS_BUILD_DIR)
    if not manifest.get("ok"):
        raise RuntimeError(f"Failed to build/verify acadpaper-quick-reference.pdf: {manifest.get('outputs', {}).get('quick', {}).get('issues')}")
    return pdf_path


def _ensure_visual_guide_pdf(version: str) -> Path | None:
    """Ensure _build/manuals/acadpaper-visual-guide.pdf matches current version when source exists."""
    guide_tex = REPO_ROOT / "manuals" / "acadpaper-visual-guide.tex"
    if not guide_tex.is_file():
        return None
    pdf_path = MANUALS_BUILD_DIR / "acadpaper-visual-guide.pdf"
    manifest_path = MANUALS_BUILD_DIR / "manual_manifest.json"
    if pdf_path.is_file() and manifest_path.is_file():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            g = manifest.get("outputs", {}).get("guide", {})
            if (
                manifest.get("version") == version
                and g.get("ok") is True
                and g.get("pages") == 16
                and g.get("sha256") == _sha256(pdf_path)
            ):
                return pdf_path
        except Exception:
            pass
    manifest = build_manuals.build_guide(MANUALS_BUILD_DIR)
    if not manifest.get("ok"):
        raise RuntimeError(f"Failed to build/verify acadpaper-visual-guide.pdf: {manifest.get('outputs', {}).get('guide', {}).get('issues')}")
    return pdf_path


def _rewrite_bundle_markdown(
    src_path: Path,
    bundle_arcname: str,
    repo_to_arc: dict[str, str],
    version: str,
) -> str:
    """Rewrite repo-relative Markdown links so bundled .md files have 0 broken local links."""
    raw = src_path.read_text(encoding="utf-8")
    src_repo_rel = src_path.resolve().relative_to(REPO_ROOT.resolve()).as_posix()
    src_repo_dir = posixpath.dirname(src_repo_rel)
    arc_dir = posixpath.dirname(bundle_arcname)

    def _rewrite_line(line: str) -> str:
        def _repl(m: re.Match[str]) -> str:
            prefix, target, suffix = m.group(1), m.group(2), m.group(3)
            if target.startswith(("http://", "https://", "mailto:", "#", "file://")):
                return m.group(0)
            if "#" in target:
                path_part, anchor = target.split("#", 1)
                anchor_s = "#" + anchor
            else:
                path_part, anchor_s = target, ""
            if not path_part:
                return m.group(0)
            repo_target = posixpath.normpath(posixpath.join(src_repo_dir, path_part))
            if repo_target in repo_to_arc:
                dst_arc = repo_to_arc[repo_target]
                rel = posixpath.relpath(dst_arc, arc_dir if arc_dir else ".")
                return f"{prefix}{rel}{anchor_s}{suffix}"
            # Not shipped inside this bundle -> link cleanly to the release tag on GitHub
            is_img = prefix.startswith("!")
            gh_kind = "raw" if is_img else "blob"
            gh_url = f"{GITHUB_BASE}/{gh_kind}/v{version}/{repo_target}{anchor_s}"
            return f"{prefix}{gh_url}{suffix}"

        return MD_LINK_RE.sub(_repl, line)

    out_lines: list[str] = []
    in_fence = False
    for ln in raw.splitlines(keepends=True):
        if re.match(r"^\s*```", ln):
            in_fence = not in_fence
            out_lines.append(ln)
        elif in_fence:
            out_lines.append(ln)
        else:
            out_lines.append(_rewrite_line(ln))
    return "".join(out_lines)


def _start_here_content(bundle_key: str, version: str) -> str:
    if bundle_key == "tds":
        return f"""# acadpaper v{version} — TDS 全局安装包

本压缩包采用标准 TeX 目录结构（TeX Directory Structure，TDS），适合把 `acadpaper` 安装到个人宏包目录 `TEXMFHOME` 中，供本机所有 LaTeX 与 LyX 项目复用。本包仅包含宏包文件、文档与可选 LyX 模块，不含起步 `.tex`/`.lyx` 模板（起步模板请从 Releases 页面下载对应独立模板包，或从仓库 `templates/` 目录获取）。

## 安装步骤

1. 查询个人 `TEXMFHOME` 目录路径（若该目录尚不存在，请先手动新建）：
   ```bash
   kpsewhich -var-value=TEXMFHOME
   ```
2. 将本压缩包直接解压到上述 `TEXMFHOME` 根目录，确认解压后存在 `TEXMFHOME/tex/latex/acadpaper/acadpaper.sty` 等 15 个 `.sty` 文件。
3. 刷新文件名数据库：
   ```bash
   mktexlsr
   ```
4. 验证安装：
   ```bash
   kpsewhich acadpaper.sty
   ```

## 包内文档与可选 LyX 模块

- A4 双面速查卡（LaTeX + LyX，可直接正反打印）：[acadpaper-quick-reference.pdf](doc/latex/acadpaper/acadpaper-quick-reference.pdf)
- 使用说明：[user-guide.md](doc/latex/acadpaper/user-guide.md)
- 版式与色板：[layouts.md](doc/latex/acadpaper/layouts.md)
- 字体配置：[fonts.md](doc/latex/acadpaper/fonts.md)
- LyX 指南：[lyx-guide.md](doc/latex/acadpaper/lyx-guide.md)（可选增强模块见 [acadpaper.module](doc/latex/acadpaper/lyx/acadpaper.module)）
- 完整仓库与版式预览：{GITHUB_BASE}/tree/v{version}
"""
    if bundle_key == "latex_xelatex":
        return f"""# acadpaper v{version} — XeLaTeX 独立模板包

本压缩包已内置全部 15 个 `.sty` 宏包文件与起步模板，解压到任意空目录即可直接编译，无需先安装到系统 `TEXMFHOME`。若日后将 `.tex` 文件移到其他文件夹，请把同目录的 15 个 `acadpaper*.sty` 文件一并复制过去（或改用 TDS 全局安装包）。

## 包内文件

- `paper_xelatex.tex`：主论文起步模板（默认 `layout=academy, ornament=minimal, palette=cobalt`，`biblatex + gb7714-2015ay`）
- `paper_minimal_cover.tex`：独立封面页工作论文模板（`layout=minimal, coverabstract=true`）
- `refs.bib`：示例参考文献库
- `examples/empirical_reg_sample.tex`：外部导入回归表片段示例
- `acadpaper*.sty`（15 个）：宏包运行文件
- A4 双面速查卡：[acadpaper-quick-reference.pdf](acadpaper-quick-reference.pdf)
- 文档：[README.md](README.md) · [user-guide.md](user-guide.md) · [LICENSE](LICENSE)

## Overleaf 三步用法

1. 上传本压缩包新建项目（New Project → Upload Project）。
2. 点击左上角 **Menu**，将 **Compiler** 改为 **`XeLaTeX`**。
3. 点击 **Recompile** 即可生成 PDF（若云端未预装饮水字体，默认 `cjkfont=auto` 会自动改用开源 Fandol 字体并正常编译）。

## 本机编译命令

```bash
latexmk -xelatex paper_xelatex.tex
# 或手动四步：
xelatex paper_xelatex.tex
biber paper_xelatex
xelatex paper_xelatex.tex
xelatex paper_xelatex.tex
```

更多版式预览与字体说明见在线文档：{GITHUB_BASE}/tree/v{version}
"""
    if bundle_key == "latex_pdflatex":
        return f"""# acadpaper v{version} — pdfLaTeX 独立模板包

本压缩包已内置全部 15 个 `.sty` 宏包文件与 pdfLaTeX 起步模板，解压到任意空目录即可直接编译。**本包仅限 Windows 本机使用**（macOS、Linux 与 Overleaf 请改用 `acadpaper-latex-xelatex-v{version}.zip`）。若日后将 `.tex` 文件移到其他文件夹，请把同目录的 15 个 `acadpaper*.sty` 文件一并复制过去（或改用 TDS 全局安装包）。

## 包内文件

- `paper_pdflatex.tex`：pdfLaTeX 主论文起步模板（默认 `layout=academy, ornament=minimal, palette=cobalt`，`biblatex + gb7714-2015ay`）
- `refs.bib`：示例参考文献库
- `examples/empirical_reg_sample.tex`：外部导入回归表片段示例
- `acadpaper*.sty`（15 个）：宏包运行文件
- A4 双面速查卡：[acadpaper-quick-reference.pdf](acadpaper-quick-reference.pdf)
- 文档：[README.md](README.md) · [user-guide.md](user-guide.md) · [LICENSE](LICENSE)

## 编译命令

```bash
latexmk -pdf paper_pdflatex.tex
# 或手动四步：
pdflatex paper_pdflatex.tex
biber paper_pdflatex
pdflatex paper_pdflatex.tex
pdflatex paper_pdflatex.tex
```

更多版式预览与字体说明见在线文档：{GITHUB_BASE}/tree/v{version}
"""
    if bundle_key == "lyx_xelatex":
        return f"""# acadpaper v{version} — LyX (XeLaTeX) 独立模板包

本压缩包已内置全部 15 个 `.sty` 宏包文件及同一目录下的 `refs.bib`，解压到任意空目录即可使用 LyX 2.3 / 2.4 打开并导出 PDF。若日后将 `.lyx` 文件移到其他文件夹，请将 `refs.bib` 与这 15 个 `acadpaper*.sty` 文件一并复制过去（或改用 TDS 全局安装包）。

## 包内文件

- `paper_xelatex.lyx`：免装模块的基础模板（`\\lyxformat 544`，LyX 2.3 / 2.4 通用，解压后即可打开导出）
- `paper_enhanced_xelatex.lyx`：增强模块模板（位于压缩包根目录，与 `refs.bib` 在同一目录下；需先按 [INSTALL_MODULE.md](optional-module/INSTALL_MODULE.md) 安装 `acadpaper.module`）
- `refs.bib`：示例参考文献库
- `acadpaper*.sty`（15 个）：宏包运行文件
- `optional-module/`：可选 `acadpaper.module`、安装说明与外部回归表片段
- A4 双面速查卡（第 2 页专供 LyX 与排错）：[acadpaper-quick-reference.pdf](acadpaper-quick-reference.pdf)
- 完整 LyX 指南：[lyx-guide.md](lyx-guide.md) · [LICENSE](LICENSE)

更多版式预览与在线文档：{GITHUB_BASE}/tree/v{version}
"""
    return f"""# acadpaper v{version} — LyX (pdfLaTeX) 独立模板包

本压缩包已内置全部 15 个 `.sty` 宏包文件及同一目录下的 `refs.bib`，**仅适用于 Windows 本机**的 LyX 2.3 / 2.4 + pdfLaTeX 环境（macOS 与 Linux 请改用 `acadpaper-lyx-xelatex-v{version}.zip`）。若日后将 `.lyx` 文件移到其他文件夹，请将 `refs.bib` 与这 15 个 `acadpaper*.sty` 文件一并复制过去（或改用 TDS 全局安装包）。

## 包内文件

- `paper_pdflatex.lyx`：免装模块的基础模板（`\\lyxformat 544`，解压后即可直接导出 `PDF (pdflatex)`）
- `refs.bib`：示例参考文献库
- `acadpaper*.sty`（15 个）：宏包运行文件
- `optional-module/`：可选 `acadpaper.module`、安装说明与外部回归表片段
- A4 双面速查卡（第 2 页专供 LyX 与排错）：[acadpaper-quick-reference.pdf](acadpaper-quick-reference.pdf)
- 完整 LyX 指南：[lyx-guide.md](lyx-guide.md) · [LICENSE](LICENSE)

更多版式预览与在线文档：{GITHUB_BASE}/tree/v{version}
"""


def _install_module_md(bundle_key: str, version: str) -> str:
    if bundle_key == "lyx_xelatex":
        intro = (
            "`paper_xelatex.lyx` 为免装模块的基础模板，无需本步骤即可直接导出。\n"
            "仅当需要通过图形界面菜单插入双盲匿名替换、要点框、双语图表标题、文末声明等增强组件"
            "（或打开压缩包根目录中的 `paper_enhanced_xelatex.lyx`）时，按以下步骤安装 `acadpaper.module`："
        )
        step3 = (
            "3. **在文档中启用模块**：\n"
            "   - **查看示范文档**：直接打开位于**压缩包根目录**（与 `refs.bib` 及 15 个 `.sty` 在同一目录）的 `paper_enhanced_xelatex.lyx` 即可导出，不要把它移入 `optional-module/` 目录。\n"
            "   - **在自己的文档中启用**：打开 `.lyx` 文件，进入 **文档 → 设置 → 模块（Document → Settings → Modules）**，选中 **`Acadpaper Enhanced Components`**，点击 **添加（Add）** 并 **确定**。"
        )
    else:
        intro = (
            "`paper_pdflatex.lyx` 为免装模块的基础模板，无需本步骤即可直接导出。\n"
            "仅当需要通过图形界面菜单插入双盲匿名替换、要点框、双语图表标题、文末声明等增强组件时，按以下步骤安装 `acadpaper.module`："
        )
        step3 = (
            "3. **在文档中启用模块**：打开 `paper_pdflatex.lyx`（或您自己的 `.lyx` 文档），进入 **文档 → 设置 → 模块（Document → Settings → Modules）**，"
            "选中 **`Acadpaper Enhanced Components`**，点击 **添加（Add）** 并 **确定**，之后即可通过 **插入 → 自定义插入件** 调用增强组件。"
        )
    return f"""# 安装可选 LyX 增强模块（acadpaper v{version}）

{intro}

1. 在 LyX 菜单点击 **帮助 → 关于 LyX（Help → About LyX）** 确认“用户目录”路径，然后将本目录中的 `acadpaper.module` 复制到该目录下的 `layouts/` 子目录：
   - Windows LyX 2.4：`%APPDATA%\\LyX2.4\\layouts\\`
   - Windows LyX 2.3：`%APPDATA%\\LyX2.3\\layouts\\`
   - macOS：`~/Library/Application Support/LyX-2.4/layouts/`（LyX 2.3 为 `LyX-2.3`）
   - Linux：`~/.lyx/layouts/`
2. 在 LyX 图形界面执行 **工具 → 重新配置（Tools → Reconfigure）**，等待完成后完全关闭并重启 LyX。
{step3}

详见上级目录中的 [lyx-guide.md](../lyx-guide.md)。
"""


def _write_bundle_with_docs(
    zpath: Path,
    static_files: list[tuple[Path, str]],
    md_files: list[tuple[Path, str]],
    extra_texts: list[tuple[str, str]],
    version: str,
) -> None:
    repo_to_arc: dict[str, str] = {}
    for src, arc in static_files + md_files:
        repo_rel = src.resolve().relative_to(REPO_ROOT.resolve()).as_posix()
        repo_to_arc[repo_rel] = arc

    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for src, arc in static_files:
            _add_file(zf, src, arc)
        for src, arc in md_files:
            rewritten = _rewrite_bundle_markdown(src, arc, repo_to_arc, version)
            zf.writestr(arc, rewritten.encode("utf-8"))
        for arc, text in extra_texts:
            zf.writestr(arc, text.encode("utf-8"))


def build_archives(dist_dir: Path) -> dict[str, Path]:
    ver, _ = read_and_verify_version()
    quick_pdf = _ensure_quick_reference_pdf(ver)
    dist_dir.mkdir(parents=True, exist_ok=True)
    sty_files = sorted(STY_DIR.glob("*.sty"))

    archives: dict[str, Path] = {}

    # 1. TDS archive
    tds_zip = dist_dir / f"acadpaper-tds-v{ver}.zip"
    tds_static = [(sf, f"tex/latex/acadpaper/{sf.name}") for sf in sty_files] + [
        (REPO_ROOT / "LICENSE", "doc/latex/acadpaper/LICENSE"),
        (REPO_ROOT / "templates" / "lyx" / "modules" / "acadpaper.module", "doc/latex/acadpaper/lyx/acadpaper.module"),
        (quick_pdf, "doc/latex/acadpaper/acadpaper-quick-reference.pdf"),
    ]
    tds_mds = [
        (REPO_ROOT / "CHANGELOG.md", "doc/latex/acadpaper/CHANGELOG.md"),
        (REPO_ROOT / "README.md", "doc/latex/acadpaper/README.md"),
        (REPO_ROOT / "README_en.md", "doc/latex/acadpaper/README_en.md"),
        (REPO_ROOT / "docs" / "user-guide.md", "doc/latex/acadpaper/user-guide.md"),
        (REPO_ROOT / "docs" / "layouts.md", "doc/latex/acadpaper/layouts.md"),
        (REPO_ROOT / "docs" / "fonts.md", "doc/latex/acadpaper/fonts.md"),
        (REPO_ROOT / "docs" / "lyx-guide.md", "doc/latex/acadpaper/lyx-guide.md"),
    ]
    _write_bundle_with_docs(tds_zip, tds_static, tds_mds, [("START_HERE.md", _start_here_content("tds", ver))], ver)
    archives["tds"] = tds_zip

    # 2 & 3. Flat self-contained TeX bundles (XeLaTeX & pdfLaTeX)
    for eng in ("xelatex", "pdflatex"):
        zpath = dist_dir / f"acadpaper-latex-{eng}-v{ver}.zip"
        static = [
            (REPO_ROOT / "templates" / "latex" / f"paper_{eng}.tex", f"paper_{eng}.tex"),
            (REPO_ROOT / "templates" / "latex" / "refs.bib", "refs.bib"),
            (REPO_ROOT / "examples" / "tables" / "empirical_reg_sample.tex", "examples/empirical_reg_sample.tex"),
            (REPO_ROOT / "LICENSE", "LICENSE"),
            (quick_pdf, "acadpaper-quick-reference.pdf"),
        ] + [(sf, sf.name) for sf in sty_files]
        if eng == "xelatex":
            static.append((REPO_ROOT / "templates" / "latex" / "paper_minimal_cover.tex", "paper_minimal_cover.tex"))
        mds = [
            (REPO_ROOT / "README.md", "README.md"),
            (REPO_ROOT / "docs" / "user-guide.md", "user-guide.md"),
        ]
        _write_bundle_with_docs(
            zpath,
            static,
            mds,
            [("START_HERE.md", _start_here_content(f"latex_{eng}", ver))],
            ver,
        )
        archives[f"latex_{eng}"] = zpath

    # 4 & 5. Flat self-contained LyX bundles (XeLaTeX & pdfLaTeX)
    for eng in ("xelatex", "pdflatex"):
        zpath = dist_dir / f"acadpaper-lyx-{eng}-v{ver}.zip"
        static = [
            (REPO_ROOT / "templates" / "lyx" / f"paper_{eng}.lyx", f"paper_{eng}.lyx"),
            (REPO_ROOT / "templates" / "lyx" / "refs.bib", "refs.bib"),
            (REPO_ROOT / "LICENSE", "LICENSE"),
            (quick_pdf, "acadpaper-quick-reference.pdf"),
            (REPO_ROOT / "templates" / "lyx" / "modules" / "acadpaper.module", "optional-module/acadpaper.module"),
            (REPO_ROOT / "examples" / "tables" / "empirical_reg_sample.tex", "optional-module/empirical_reg_sample.tex"),
        ] + [(sf, sf.name) for sf in sty_files]
        if eng == "xelatex":
            # Place enhanced template at bundle root alongside refs.bib and .sty files!
            static.append((REPO_ROOT / "templates" / "lyx" / "paper_enhanced_xelatex.lyx", "paper_enhanced_xelatex.lyx"))
        mds = [
            (REPO_ROOT / "docs" / "lyx-guide.md", "lyx-guide.md"),
        ]
        extras = [
            ("START_HERE.md", _start_here_content(f"lyx_{eng}", ver)),
            ("optional-module/INSTALL_MODULE.md", _install_module_md(f"lyx_{eng}", ver)),
        ]
        _write_bundle_with_docs(zpath, static, mds, extras, ver)
        archives[f"lyx_{eng}"] = zpath

    guide_pdf = _ensure_visual_guide_pdf(ver)
    extra_assets: list[Path] = []
    if guide_pdf is not None:
        dist_guide = dist_dir / f"acadpaper-visual-guide-v{ver}.pdf"
        shutil.copy2(guide_pdf, dist_guide)
        extra_assets.append(dist_guide)

    lines = [f"{_sha256(p)}  {p.name}" for p in list(archives.values()) + extra_assets]
    (dist_dir / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return archives


def _clean_env_isolated(texmfhome_dir: Path, texmfconfig_dir: Path | None = None) -> dict[str, str]:
    """Environment stripped of repo TEXINPUTS and pinned to isolated TEXMFHOME & TEXMFCONFIG."""
    env = os.environ.copy()
    env.pop("TEXINPUTS", None)
    env["TEXMFHOME"] = str(texmfhome_dir.resolve())
    cfg_dir = texmfconfig_dir if texmfconfig_dir is not None else texmfhome_dir
    env["TEXMFCONFIG"] = str(cfg_dir.resolve())
    return env


def _verify_fls_strict(
    work_dir: Path,
    stem: str,
    allowed_root: Path,
    expected_hashes: dict[str, str],
) -> tuple[bool, dict[str, Any]]:
    """Verify every INPUT acadpaper*.sty in .fls resolves strictly inside allowed_root and matches bundle SHA-256."""
    fls = work_dir / f"{stem}.fls"
    if not fls.is_file():
        return False, {"reason": "missing_fls", "sty_count": 0}
    allowed_res = allowed_root.resolve()
    repo_res = REPO_ROOT.resolve()
    resolved_set: set[Path] = set()
    for ln in fls.read_text(encoding="utf-8", errors="replace").splitlines():
        if ln.startswith("INPUT ") and "acadpaper" in ln and ln.strip().endswith(".sty"):
            raw = ln[6:].strip()
            p = Path(raw)
            resolved_set.add(p.resolve() if p.is_absolute() else (work_dir / p).resolve())
    unique_res = sorted(resolved_set)
    # Non-LyX mode loads 9 modules (acadpaper + 7 core/feature + 1 layout); LyX mode loads 10 (+ acadpaper-lyx)
    if len(unique_res) < 9:
        return False, {"reason": "too_few_sty_inputs", "sty_count": len(unique_res), "resolved": [str(x) for x in unique_res]}
    outside: list[str] = []
    repo_leaks: list[str] = []
    hash_mismatches: list[str] = []
    for resolved in unique_res:
        if resolved.is_relative_to(repo_res):
            repo_leaks.append(str(resolved))
        if not resolved.is_relative_to(allowed_res):
            outside.append(str(resolved))
        elif resolved.name in expected_hashes:
            if _sha256(resolved) != expected_hashes[resolved.name]:
                hash_mismatches.append(resolved.name)
        else:
            hash_mismatches.append(f"unexpected:{resolved.name}")
    ok = (not outside) and (not repo_leaks) and (not hash_mismatches)
    return ok, {
        "sty_count": len(unique_res),
        "outside_bundle": outside,
        "repo_leaks": repo_leaks,
        "hash_mismatches": hash_mismatches,
    }


def _check_bundle_markdown_links(unpacked_root: Path) -> list[str]:
    """Check that every relative Markdown link in every .md inside an unpacked bundle resolves to an existing file."""
    broken: list[str] = []
    root_res = unpacked_root.resolve()
    for md in sorted(unpacked_root.rglob("*.md")):
        in_fence = False
        for lineno, ln in enumerate(md.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if re.match(r"^\s*```", ln):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for m in MD_LINK_RE.finditer(ln):
                target = m.group(2)
                if target.startswith(("http://", "https://", "mailto:", "#", "file://")):
                    continue
                path_part = target.split("#", 1)[0]
                if not path_part:
                    continue
                resolved = (md.parent / path_part).resolve()
                if (not resolved.is_relative_to(root_res)) or (not resolved.exists()):
                    broken.append(f"{md.relative_to(unpacked_root).as_posix()}:{lineno} -> {target}")
    return broken


def _run_lyx_safe(lyx_exe: Path, args: list[str], cwd: Path, env: dict[str, str], timeout_s: int) -> subprocess.CompletedProcess:
    last_p = None
    for attempt in range(2):
        time.sleep(1.0 if attempt == 0 else 2.5)
        last_p = subprocess.run(
            [str(lyx_exe)] + args,
            cwd=str(cwd),
            env=env,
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


def verify_archives(archives: dict[str, Path], dist_dir: Path) -> dict[str, Any]:
    ver, sty_versions = read_and_verify_version()
    expected_sty_hashes = {sf.name: _sha256(sf) for sf in sorted(STY_DIR.glob("*.sty"))}
    checks: list[dict[str, Any]] = [
        {
            "id": "single_source_version_15sty",
            "version": ver,
            "sty_count": len(sty_versions),
            "verdict": "PASS",
        }
    ]

    # 1. Hygiene, quick-reference PDF presence, & broken relative Markdown link checks on EVERY archive
    expected_quick_sha = _sha256(_ensure_quick_reference_pdf(ver))
    for key, zpath in archives.items():
        expected_quick_arc = "doc/latex/acadpaper/acadpaper-quick-reference.pdf" if key == "tds" else "acadpaper-quick-reference.pdf"
        with zipfile.ZipFile(zpath, "r") as zf:
            names = zf.namelist()
            bad_names = [n for n in names if any(p in n.lower() for p in FORBIDDEN_ZIP_PATTERNS)]
            with tempfile.TemporaryDirectory(prefix=f"acad_hyg_{key}_") as td:
                td_p = Path(td)
                zf.extractall(td_p)
                extracted = [p for p in td_p.rglob("*") if p.is_file()]
                hyg = check_repo_hygiene.check_paths(td_p, extracted)
                broken_links = _check_bundle_markdown_links(td_p)
                q_file = td_p / expected_quick_arc
                quick_ok = q_file.is_file() and (_sha256(q_file) == expected_quick_sha)
        ok_hyg = (not bad_names) and hyg["ok"] and quick_ok
        checks.append(
            {
                "id": f"zip_hygiene_{key}",
                "archive": zpath.name,
                "sha256": _sha256(zpath),
                "file_count": len(names),
                "quick_reference_bundled": quick_ok,
                "verdict": "PASS" if ok_hyg else "FAIL",
                "bad_names": bad_names,
                "hygiene_violations": hyg["content_violations"] + hyg["name_violations"],
            }
        )
        checks.append(
            {
                "id": f"zip_markdown_links_{key}",
                "archive": zpath.name,
                "verdict": "PASS" if not broken_links else "FAIL",
                "broken_links": broken_links,
            }
        )

    # 2. TDS independent unpack to isolated temp TEXMFHOME (no TEXINPUTS!) + compile from OUTSIDE tree
    with tempfile.TemporaryDirectory(prefix="acad_tds_home_") as td_home, tempfile.TemporaryDirectory(prefix="acad_tds_doc_") as td_doc:
        home_p = Path(td_home)
        doc_p = Path(td_doc)
        with zipfile.ZipFile(archives["tds"], "r") as zf:
            zf.extractall(home_p)
        env_tds = _clean_env_isolated(home_p)
        kp = subprocess.run(["kpsewhich", "acadpaper.sty"], env=env_tds, capture_output=True, text=True, timeout=30)
        resolved = Path(kp.stdout.strip()).resolve() if kp.stdout.strip() else Path("")
        in_tds = bool(kp.stdout.strip()) and resolved.is_relative_to((home_p / "tex" / "latex" / "acadpaper").resolve())

        probe = doc_p / "tds_probe.tex"
        probe.write_text(
            "\\documentclass[11pt,a4paper,UTF8,fontset=none]{ctexart}\n"
            "\\usepackage[layout=academy,cjkfont=auto,font=libertinus,bib=none]{acadpaper}\n"
            "\\begin{document}\\title{TDS 独立验证}\\author{甲}\\date{}\\maketitle\n"
            "\\begin{abstract}验证 TDS 树外独立编译。\\end{abstract}\\section{引言}正文。\\end{document}\n",
            encoding="utf-8",
        )
        res = run_matrix.compile_tex_isolated("xelatex", probe, doc_p, env=env_tds)
        fls_ok, fls_det = _verify_fls_strict(doc_p, "tds_probe", home_p / "tex" / "latex" / "acadpaper", expected_sty_hashes)
        issues = run_m1._check_clean_log(res["log"])
        ok_tds = in_tds and res["returncode"] == 0 and res["converged"] and fls_ok and (not issues)
        checks.append(
            {
                "id": "unpack_verify_tds_outside_tree",
                "verdict": "PASS" if ok_tds else "FAIL",
                "resolved_in_temp_tds": in_tds,
                "fls": fls_det,
                "issues": issues,
            }
        )

    # 3. Flat TeX bundles (Xe incl. paper_minimal_cover.tex, and pdf): isolated empty TEXMFHOME!
    for eng in ("xelatex", "pdflatex"):
        with tempfile.TemporaryDirectory(prefix=f"acad_flat_tex_{eng}_") as td, tempfile.TemporaryDirectory(prefix="acad_empty_home_") as eh:
            td_p = Path(td)
            eh_p = Path(eh)
            with zipfile.ZipFile(archives[f"latex_{eng}"], "r") as zf:
                zf.extractall(td_p)
            env_clean = _clean_env_isolated(eh_p)
            src = td_p / f"paper_{eng}.tex"
            res = run_matrix.compile_tex_isolated(eng, src, td_p, env=env_clean, bib_backend="biber")
            fls_ok, fls_det = _verify_fls_strict(td_p, f"paper_{eng}", td_p, expected_sty_hashes)
            issues = run_m1._check_clean_log(res["log"])
            ok_ft = res["returncode"] == 0 and res["converged"] and res["bib_rc"] == 0 and fls_ok and (not issues)
            checks.append(
                {
                    "id": f"unpack_verify_flat_latex_{eng}",
                    "verdict": "PASS" if ok_ft else "FAIL",
                    "fls": fls_det,
                    "bib_rc": res["bib_rc"],
                    "issues": issues,
                }
            )
            if eng == "xelatex":
                mc_src = td_p / "paper_minimal_cover.tex"
                res_mc = run_matrix.compile_tex_isolated("xelatex", mc_src, td_p, env=env_clean, bib_backend="biber")
                fls_mc_ok, fls_mc_det = _verify_fls_strict(td_p, "paper_minimal_cover", td_p, expected_sty_hashes)
                issues_mc = run_m1._check_clean_log(res_mc["log"])
                ok_mc = res_mc["returncode"] == 0 and res_mc["converged"] and res_mc["bib_rc"] == 0 and fls_mc_ok and (not issues_mc)
                checks.append(
                    {
                        "id": "unpack_verify_flat_latex_minimal_cover",
                        "verdict": "PASS" if ok_mc else "FAIL",
                        "fls": fls_mc_det,
                        "bib_rc": res_mc["bib_rc"],
                        "issues": issues_mc,
                    }
                )

    # 4. Flat LyX bundles (Xe & pdf): isolated empty TEXMFHOME, real LyX 2.4.4 src + pdf export!
    for eng, src_fmt, pdf_fmt in (("xelatex", "xetex", "pdf4"), ("pdflatex", "pdflatex", "pdf2")):
        with tempfile.TemporaryDirectory(prefix=f"acad_flat_lyx_{eng}_") as td, tempfile.TemporaryDirectory(prefix="acad_empty_home_") as eh:
            td_p = Path(td)
            eh_p = Path(eh)
            with zipfile.ZipFile(archives[f"lyx_{eng}"], "r") as zf:
                zf.extractall(td_p)
            env_clean = _clean_env_isolated(eh_p)
            lyx_f = td_p / f"paper_{eng}.lyx"

            p1 = _run_lyx_safe(LYX24_EXE, ["-f", "all", "-e", src_fmt, str(lyx_f)], td_p, env_clean, 180)
            exp_tex = lyx_f.with_suffix(".tex")
            comp = (
                run_matrix.compile_tex_isolated(eng, exp_tex, td_p, env=env_clean, bib_backend="biber")
                if (p1.returncode == 0 and exp_tex.is_file())
                else {"returncode": 1, "converged": False, "bib_rc": 1, "log": ""}
            )
            fls_ok, fls_det = _verify_fls_strict(td_p, f"paper_{eng}", td_p, expected_sty_hashes)
            issues = run_m1._check_clean_log(comp.get("log", "")) if comp.get("log") else ["lyx_export_failed"]
            for stale_ext in (".pdf", ".aux", ".bbl", ".bcf", ".blg", ".log", ".fls", ".out", ".run.xml", ".tex"):
                stale_f = lyx_f.with_suffix(stale_ext)
                if stale_f.exists():
                    stale_f.unlink()
            p2 = _run_lyx_safe(LYX24_EXE, ["-f", "all", "-e", pdf_fmt, str(lyx_f)], td_p, env_clean, 240)
            pdf_out = lyx_f.with_suffix(".pdf")
            ok_fl = (
                p1.returncode == 0
                and comp["returncode"] == 0
                and comp.get("converged")
                and comp.get("bib_rc") == 0
                and fls_ok
                and (not issues)
                and p2.returncode == 0
                and pdf_out.is_file()
            )
            checks.append(
                {
                    "id": f"unpack_verify_flat_lyx_{eng}",
                    "verdict": "PASS" if ok_fl else "FAIL",
                    "isolated_texmfhome": True,
                    "rc_src_export": p1.returncode,
                    "rc_pdf_export": p2.returncode,
                    "fls": fls_det,
                    "issues": issues,
                }
            )

    # 4b. Flat LyX enhanced module IN-PLACE root verification (NO copy from optional-module!)
    with tempfile.TemporaryDirectory(prefix="acad_flat_lyx_enh_") as td, tempfile.TemporaryDirectory(prefix="acad_lyx_udir_") as ud, tempfile.TemporaryDirectory(prefix="acad_empty_home_") as eh:
        td_p = Path(td)
        ud_p = Path(ud)
        eh_p = Path(eh)
        with zipfile.ZipFile(archives["lyx_xelatex"], "r") as zf:
            zf.extractall(td_p)
        enh_lyx = td_p / "paper_enhanced_xelatex.lyx"
        root_placed_ok = enh_lyx.is_file() and (not (td_p / "optional-module" / "paper_enhanced_xelatex.lyx").exists())
        (ud_p / "layouts").mkdir(parents=True, exist_ok=True)
        shutil.copy2(td_p / "optional-module" / "acadpaper.module", ud_p / "layouts" / "acadpaper.module")
        env_clean = _clean_env_isolated(eh_p)
        lyx_root = LYX24_EXE.parent.parent
        py_exe = lyx_root / "Python" / "python.exe"
        cfg_py = lyx_root / "Resources" / "configure.py"
        env_cfg = env_clean.copy()
        env_cfg["PATH"] = str(lyx_root / "bin") + os.pathsep + str(lyx_root / "Python") + os.pathsep + env_cfg.get("PATH", "")
        p_cfg = subprocess.run([str(py_exe), str(cfg_py)], cwd=str(ud_p), env=env_cfg, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
        p_exp = _run_lyx_safe(LYX24_EXE, ["-userdir", str(ud_p), "-f", "all", "-e", "xetex", str(enh_lyx)], td_p, env_clean, 180)
        exp_tex = enh_lyx.with_suffix(".tex")
        comp_enh = (
            run_matrix.compile_tex_isolated("xelatex", exp_tex, td_p, env=env_clean, bib_backend="biber")
            if (p_exp.returncode == 0 and exp_tex.is_file())
            else {"returncode": 1, "converged": False, "bib_rc": 1, "log": ""}
        )
        fls_enh_ok, fls_enh_det = _verify_fls_strict(td_p, "paper_enhanced_xelatex", td_p, expected_sty_hashes)
        issues_enh = run_m1._check_clean_log(comp_enh.get("log", "")) if comp_enh.get("log") else ["lyx_enhanced_export_failed"]
        ok_enh = (
            root_placed_ok
            and p_cfg.returncode == 0
            and p_exp.returncode == 0
            and comp_enh["returncode"] == 0
            and comp_enh.get("converged")
            and comp_enh.get("bib_rc") == 0
            and fls_enh_ok
            and (not issues_enh)
        )
        checks.append(
            {
                "id": "unpack_verify_flat_lyx_enhanced_in_place_root",
                "verdict": "PASS" if ok_enh else "FAIL",
                "root_placed_ok": root_placed_ok,
                "rc_reconfigure": p_cfg.returncode,
                "rc_src_export": p_exp.returncode,
                "bib_rc": comp_enh.get("bib_rc", 1),
                "fls": fls_enh_det,
                "issues": issues_enh,
            }
        )

    # 4c. Optional LyX 2.3.5.2 unpack check (when LyX 2.3 is installed)
    if LYX23_EXE.is_file():
        with tempfile.TemporaryDirectory(prefix="acad_flat_lyx23_") as td, tempfile.TemporaryDirectory(prefix="acad_empty_home_") as eh:
            td_p = Path(td)
            eh_p = Path(eh)
            with zipfile.ZipFile(archives["lyx_xelatex"], "r") as zf:
                zf.extractall(td_p)
            env_clean = _clean_env_isolated(eh_p)
            lyx_f = td_p / "paper_xelatex.lyx"
            p23 = _run_lyx_safe(LYX23_EXE, ["-f", "all", "-e", "xetex", str(lyx_f)], td_p, env_clean, 180)
            exp_tex = lyx_f.with_suffix(".tex")
            comp23 = (
                run_matrix.compile_tex_isolated("xelatex", exp_tex, td_p, env=env_clean, bib_backend="biber")
                if (p23.returncode == 0 and exp_tex.is_file())
                else {"returncode": 1, "converged": False, "bib_rc": 1, "log": ""}
            )
            fls23_ok, fls23_det = _verify_fls_strict(td_p, "paper_xelatex", td_p, expected_sty_hashes)
            issues23 = run_m1._check_clean_log(comp23.get("log", "")) if comp23.get("log") else ["lyx23_export_failed"]
            ok23 = p23.returncode == 0 and comp23["returncode"] == 0 and comp23.get("converged") and comp23.get("bib_rc") == 0 and fls23_ok and (not issues23)
            checks.append(
                {
                    "id": "unpack_verify_flat_lyx23_xelatex",
                    "verdict": "PASS" if ok23 else "FAIL",
                    "rc_src_export": p23.returncode,
                    "bib_rc": comp23.get("bib_rc", 1),
                    "fls": fls23_det,
                    "issues": issues23,
                }
            )

    # 5. Negative trap 1: missing private module detected under isolated empty TEXMFHOME
    with tempfile.TemporaryDirectory(prefix="acad_missing_mod_trap_") as td, tempfile.TemporaryDirectory(prefix="acad_empty_home_") as eh:
        td_p = Path(td)
        eh_p = Path(eh)
        with zipfile.ZipFile(archives["latex_xelatex"], "r") as zf:
            zf.extractall(td_p)
        victim = td_p / "acadpaper-palette.sty"
        victim.unlink()
        env_clean = _clean_env_isolated(eh_p)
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

    # 6. Negative trap 2: out-of-bundle .fls path must be rejected by _verify_fls_strict
    with tempfile.TemporaryDirectory(prefix="acad_fls_trap_") as td:
        td_p = Path(td)
        fake_fls = td_p / "fake.fls"
        lines = [f"INPUT {(STY_DIR / sf.name).resolve()}" for sf in sorted(STY_DIR.glob("*.sty"))[:10]]
        fake_fls.write_text("\n".join(lines) + "\n", encoding="utf-8")
        ok_bad, det_bad = _verify_fls_strict(td_p, "fake", td_p, expected_sty_hashes)
        rejected = (not ok_bad) and bool(det_bad.get("outside_bundle")) and bool(det_bad.get("repo_leaks"))
        checks.append(
            {
                "id": "negative_trap_out_of_bundle_fls_rejected",
                "verdict": "PASS" if rejected else "FAIL",
                "detail": det_bad,
            }
        )

    rep = {
        "version": ver,
        "archives": {k: {"filename": v.name, "bytes": v.stat().st_size, "sha256": _sha256(v)} for k, v in archives.items()},
        "checks": checks,
        "failed": sum(1 for c in checks if c["verdict"] != "PASS"),
    }
    (dist_dir / "release_verification_report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    return rep


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=f"Build and independently verify acadpaper v{VERSION} release zips.")
    parser.add_argument("--dist", default="dist")
    parser.add_argument("--verify", action="store_true", help="Run independent empty-dir unpack, compile, link, and negative trap tests")
    args = parser.parse_args(argv)
    dist_dir = REPO_ROOT / args.dist
    archives = build_archives(dist_dir)
    print(f"Built v{VERSION} archives:")
    for k, p in archives.items():
        print(f"  {k:16s} -> {p.name} ({p.stat().st_size:,} bytes, SHA256={_sha256(p)[:16]})")
    if args.verify:
        rep = verify_archives(archives, dist_dir)
        print(f"\n=== Release Verification ({len(rep['checks'])} checks) ===")
        for c in rep["checks"]:
            print(f"  {c['id']:50s} : {c['verdict']}")
        print(f"\nFailed: {rep['failed']} | Report: {dist_dir / 'release_verification_report.json'}")
        return 0 if rep["failed"] == 0 else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
