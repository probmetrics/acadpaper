# acadpaper

[中文文档](README_zh.md) · [User Guide (ZH)](docs/user-guide.md) · [LyX & Module Guide (ZH)](docs/lyx-guide.md) · [Layout Gallery & Specs](docs/layouts.md) · [Font Recipes](docs/fonts.md) · [Changelog](CHANGELOG.md)

**`acadpaper`** is an open-source LaTeX & LyX academic paper macro package tailored for **economics, management, and social sciences**—specifically Chinese manuscripts with bilingual abstracts and captions (pure English `article` mode is planned for a future release)—and serves as the manuscript module of the **[`AcadPub Suite`](#acadpub-suite)** alongside **`acadtalk-beamer`** and **`acadfig-stata`**. Built on an orthogonal, single-entry modular architecture, it lets authors switch seamlessly across **5 layouts (9 effective variants)**, **9 sRGB palettes**, and **3 decoupled font tracks** (CJK, Latin serif/sans, and math) under both **XeLaTeX** and **pdfLaTeX**—in plain **LaTeX** or native **LyX (2.3 & 2.4)**—without touching a single line of body prose, math, tables, citations, or appendices.

---

## Key Features

- **Single Entry, Orthogonal Architecture**: Load `\usepackage[layout=..., ornament=..., palette=..., cjkfont=..., font=..., ...]{acadpaper}` in your preamble. Option order does not matter, and switching layouts leaves your document body byte-identical.
- **5 Distinct Layouts × 9 Effective Variants**:
  - `oxford` *(default: `minimal` + `refined`)*: Centered serif classical style with a 32 mm oxblood anchor rule under the title, no section underlines, and restrained abstract framing.
  - `minimal` *(working-paper style)*: Frameless standalone cover page with centered abstract title, 159 mm text block and 1.39 line spacing aligned with `oxford`/`moss`, no running headers, 2 em indented unboxed Kaiti theorems and proofs.
  - `moss` *(`minimal` + `refined`)*: Left-aligned contemporary header beneath an asymmetric two-tone deep-moss page-top rule, `2em` indented section headings, and two-tone underlines (`22 mm` accent anchored at `2em`) in refined mode.
  - `swiss` *(`minimal` + `refined`)*: High-precision Hei–Song contrast keeping section headings flush on the `2em` body grid with a crisp indigo vertical bar (`▌`) hung to the left (never leaking into headers or PDF bookmarks), plus full-width left-aligned theorem title bands in refined mode.
  - `classic` *(`minimal` + `refined`)*: Classic navy structural hierarchy with dual-color links (`cite` vs `eq/ref`), flush left-bar blocks (`minimal`) or tinted cards (`refined`).
- **3-Track Decoupled Typography**: Independently combine `cjkfont`, `textfont`, `sansfont`, and `mathfont`. Open-source `cjkfont=auto` (Yinshui with controlled Fandol/Windows fallback) + `font=libertinus` works out of the box; optional local licensed `MinionPro` + `MyriadPro` are supported without bundling any proprietary files.
- **Dual Engine & Dual Frontend (LyX 2.3 & 2.4)**: One clean set of 14 runtime `.sty` files supports both **XeLaTeX** and **pdfLaTeX (direct PDF)**, shipping with zero-ERT, zero-module **LyX** starter templates (preconfigured with GB/T 7714-2015 author-year `biblatex` + Biber and `natbib`-compatible `\citep`/`\citet`) plus an optional 10-component visual module ([`acadpaper.module`](templates/lyx/modules/acadpaper.module)).
- **Native 4-Layer Decoupled Leading & Safeguards**:
  - Built-in leading isolation across CJK body prose (`1.38–1.39×`), multi-line math/matrix environments (tightened strictly inside display boxes at `1.06×` without disturbing preceding paragraph leading or `\intertext`), baseline-aligned circled footnotes (`1.45–1.47×`), and academic tables (`9.4pt` default with tabular figures)—**no need to load `zhlineskip` or `setspace`**.
  - Automatic `microtype` protrusion, position-aware running headers (zero mixed-page bibliography/abstract bleed, longtable and appendix boundary accuracy), single-entry guarded `\acadappendix` (`appendixnum=eq|all`), and uniform-diameter Unicode `①–⑳` circled footnotes.
- **Empirical & Peer-Review Submission Toolkit (Zero Heavy Dependencies)**:
  - **One-Flag Double-Blind Review (`anonymous=true`)**: Automatically hides authors, affiliations, `\thanks`, `authornote`, PDF author metadata, `acadnonblind` blocks, and `[blindhide]` back-matter statements, while redacting inline `\acadblind[alt]{public}` text.
  - **Empirical Regression Tables & Workflow Bridge**: Multi-panel rows (`\acadpanelhead` / `\acadpanel`), automatic width-locked charcoal notes (`#3D3D3D`, centering narrow tables/figures cleanly without overflow), and an opt-in `siunitx` hook (`table-format={(}-1.3{)***}` supporting both `(SE)` and `[t/p]` brackets) for external `\input` tables (Stata `esttab` / R `modelsummary`), paired cleanly with publication-grade figures from **`acadfig-stata`**.
  - **Landscape Pages, Bilingual Captions, Subfigures & Restrained Blocks**: `acadlandscape` (90° PDF rotation with upright bottom-centered landscape page numbers and clean portrait header recovery), zero-dependency `\acadbien{English Caption}` plus opt-in `bicaption` / `subcaption` hooks, back-matter `acadstatement`, and breakable `acadcallout` across all 9 variants.

---

## Visual Gallery

All previews below are rendered from the same anonymous synthetic corpus (`examples/showcase_body.tex`) under **XeLaTeX** with **Yinshui + Libertinus** (no proprietary fonts):

![Five Minimal Variants](examples/gallery/01_five_minimal_p1.png)

![Four Refined Variants](examples/gallery/02_four_refined_p1.png)

![Enhanced Regression Table Headers at 300 DPI](examples/gallery/03_refined_tables_300dpi.png)

![Empirical Tables, Bilingual Captions, Landscape, Callouts & Blind Review](examples/gallery/06_empirical_and_components.png)

---

## Quick Start (Requires TeX Live >= 2022)

### 1. Four Public Starter Templates & Standalone Zips

| Frontend | Engine | Standalone Zip *(unpack & compile, zero install)* | Platform Scope & Starter Template |
|---|---|---|---|
| LaTeX | XeLaTeX *(all-platform default)* | `acadpaper-latex-xelatex-v1.0.0.zip` | Windows / macOS / Linux / **Overleaf** · [`paper_xelatex.tex`](templates/latex/paper_xelatex.tex) |
| LaTeX | pdfLaTeX | `acadpaper-latex-pdflatex-v1.0.0.zip` | **Windows local only** *(macOS / Linux / Overleaf: use XeLaTeX)* · [`paper_pdflatex.tex`](templates/latex/paper_pdflatex.tex) |
| LyX 2.3 / 2.4 | XeLaTeX *(LyX default)* | `acadpaper-lyx-xelatex-v1.0.0.zip` | Windows / macOS / Linux · [`paper_xelatex.lyx`](templates/lyx/paper_xelatex.lyx) |
| LyX 2.3 / 2.4 | pdfLaTeX | `acadpaper-lyx-pdflatex-v1.0.0.zip` | **Windows local only** · [`paper_pdflatex.lyx`](templates/lyx/paper_pdflatex.lyx) |
| Global Install | All | `acadpaper-tds-v1.0.0.zip` | Unpack into your `TEXMFHOME` (`tex/latex/acadpaper/` + `acadpaper.module`) |

**Overleaf 3-Step Quick Start**: Upload `acadpaper-latex-xelatex-v1.0.0.zip` as a new project → open **Menu** and set **Compiler** to **`XeLaTeX`** → click **Recompile** (Overleaf runs Biber automatically, and `cjkfont=auto` gracefully falls back to bundled open-source Fandol CJK fonts if Yinshui is absent).

**Local build command** *(starter templates default to GB/T 7714-2015 `biblatex` + Biber; switch `biber` to `bibtex` if using `bib=natbib`)*:
```bash
latexmk -xelatex paper_xelatex.tex
# or: xelatex paper_xelatex.tex && biber paper_xelatex && xelatex paper_xelatex.tex && xelatex paper_xelatex.tex
```

### 2. Minimal LaTeX Example

```latex
\documentclass[11pt,a4paper,UTF8,fontset=none,oneside]{ctexart}
\usepackage[layout=oxford,ornament=auto,cjkfont=auto,font=libertinus,bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}
\addbibresource{refs.bib}

\acadsetup{
  shorttitle     = {Reproducible Academic Typesetting},
  affiliation    = {1. School of Economics\quad 2. School of Management},
  authornote     = {Supported by an example research grant.},
  keywords       = {Policy Evaluation; Difference-in-Differences; Welfare},
  jel            = {C14, C88},
  classification = {F224.0},
  documentcode   = {A}
}

\begin{document}
\title{A Unified Framework for Economics, Management, and Social Science Papers}
\author{Author A\acadaffilmark{1}\acadcorr\thanks{Corresponding author.}\and Author B\acadaffilmark{2}}
\date{December 2026}
\maketitle

\begin{abstract}
Your Chinese abstract goes here.
\end{abstract}

\section{引言}
Switch layouts by editing only \texttt{layout=...} and \texttt{ornament=...}; add \texttt{anonymous=true} for one-flag double-blind submission\citep{chen2022a}.

\printbibliography
\end{document}
```

### 3. Additional Templates, Discipline Examples & Documentation

- **Full Handbooks**: [LaTeX User & Empirical Guide](docs/user-guide.md) (all 22 options, `\acadsetup`, theorems/hypotheses, 4 bib modes, `esttab`/`modelsummary`/`acadfig-stata` workflows, blind review, troubleshooting), [LyX & Module Cookbook](docs/lyx-guide.md) (zero-ERT starters, optional-argument clicks, 10-component menu map, 5 task recipes & preview), [Layouts & Specs](docs/layouts.md), and [Font Recipes](docs/fonts.md).
- **Templates & Examples**: [`templates/latex/paper_minimal_cover.tex`](templates/latex/paper_minimal_cover.tex), [`examples/disciplines/economics.tex`](examples/disciplines/economics.tex), [`management.tex`](examples/disciplines/management.tex), [`social_science.tex`](examples/disciplines/social_science.tex), [`empirical_workflow.tex`](examples/disciplines/empirical_workflow.tex), and the 10/10 LyX module demo [`templates/lyx/paper_enhanced_xelatex.lyx`](templates/lyx/paper_enhanced_xelatex.lyx).

---

## Verified Support Matrix (Honest Recording)

Only configurations actually tested on disk are marked **Verified**. Untested platforms and versions are explicitly recorded as **Unverified**.

| Environment / Target | Engine / Path | CJK Font Provider | Status | Notes |
|---|---|---|---|---|
| Windows 11 + TeX Live 2024 (LaTeX2e 2023-11-01p1, CTeX 2.5.10) | XeLaTeX (`ctexart`) | Yinshui 6-TTF direct (`yinshui-xe-direct`) | **Verified (PASS)** | 9 variants + extended Latin/Math + 21 circled footnotes dual-extractor verified. |
| Windows 11 + TeX Live 2024 | XeLaTeX (`ctexart`) | Fandol (`cjkfont=fandol`) | **Compile & PyMuPDF PASS / Poppler GB1 Unverified** | Windows Poppler lacks `Adobe-GB1` language pack; PyMuPDF confirms all 5 Fandol faces & text. |
| Windows 11 + TeX Live 2024 | pdfLaTeX (`ctexart`) | Local `TEXMFCONFIG` Yinshui adapter / `windows` | **Verified (PASS)** | Local adapter provides real bold Song; upstream CTeX `zhmetrics`/`windows` maps bold Song to Hei (use XeLaTeX for guaranteed true Song-Bold). |
| Windows 11 + TeX Live 2024 | pdfLaTeX (`ctexart`) | `cjkfont=fandol` | **Expected Reject** | Direct pdfLaTeX does not support `fandol`; package exits with actionable diagnostic. |
| Windows 11 + LyX 2.4.4 | XeLaTeX (`xetex`/`pdf4`) & pdfLaTeX (`pdflatex`/`pdf2`) | Same as above | **Verified (PASS)** | All 18 real LyX exports (9 variants × 2 engines, identical body hash), zero-module base starters, and 10/10 `acadpaper.module` round-trip verified. |
| Windows 11 + LyX 2.3.5.2 | XeLaTeX (`xetex`/`pdf4`) & pdfLaTeX (`pdflatex`/`pdf2`) | Same as above | **Verified (PASS)** | Clean isolated `-userdir` tests of both flat release zips, all 5 layout families, `-E lyx` round-trip re-export, and 10/10 `Format 66` `acadpaper.module` enhanced template verified with zero stderr warnings. |
| Windows 11 + TeX Live 2024 (Local Licensed) | XeLaTeX & pdfLaTeX | Yinshui + `MinionPro` (+ `MyriadPro`) | **Verified Locally (PASS)** | Strictly zero-fallback local verification; proprietary fonts never distributed. |
| TeX Live 2026 (upstream CTeX >= 2.6.8 / xeCJK >= 3.11.0) | XeLaTeX / pdfLaTeX | Official `fontset=yinshui` | **Unverified** | Official probe path implemented; awaiting TeX Live 2026 test run. |
| Linux / macOS / Overleaf | Any | Any | **Unverified** | `.github/workflows/ci.yml` is configured for Linux Xe & Windows pdf CI but has not been remotely executed. |
| Pure English `article` (`lang=en`) | Any | — | **Planned Future Release** | `v1.0.0` explicitly rejects `lang=en` and non-`ctexart` classes. |

---

## AcadPub Suite

`acadpaper` is part of the **`AcadPub Suite`** academic publishing toolkit for economics, management, and social sciences (following the unified `acad<artifact>[-<engine>]` naming convention, with `AcadPub` as the suite umbrella):

| Module | Scope & Workflow Stage | Engine / Platform |
| :--- | :--- | :--- |
| **`acadpaper`** *(this repo)* | Academic manuscript & working-paper templates (economics, management & social sciences) | LaTeX / LyX |
| **`acadtalk-beamer`** | Academic seminar & conference presentation decks | Beamer / LyX |
| **`acadfig-stata`** | Publication-grade Stata graphics scheme (`acadfig`) & `figset` toolkit | Stata 16.0+ (zero dependencies) |

---

## License

All original code, templates, modules, and documentation in this repository are released under the [MIT License](LICENSE). Third-party fonts and packages remain subject to their respective upstream licenses; no proprietary font binaries are included in this repository or its release archives.
