# acadpaper

[中文主页](README.md) · [LaTeX Guide (ZH)](docs/user-guide.md) · [LyX Guide (ZH)](docs/lyx-guide.md) · [Layouts & Specs (ZH)](docs/layouts.md) · [Font Configuration (ZH)](docs/fonts.md) · [Changelog](CHANGELOG.md)

**`acadpaper`** is an open-source LaTeX and LyX package for Chinese academic papers in **economics, management, and social sciences**, supporting bilingual abstracts and bilingual figure/table captions (pure English `article` mode is planned for a later release). It belongs to the **[`AcadPub Suite`](#acadpub-suite)** alongside **`acadtalk-beamer`** and **`acadfig-stata`**.

All package options are passed through a single preamble call. Within the same engine (XeLaTeX or pdfLaTeX) and editor (plain LaTeX or LyX 2.3/2.4), authors can switch among **6 layouts (11 valid variants)**, **10 sRGB palettes**, and **independent CJK, Latin, and math font settings** without editing body text, equations, tables, citations, or appendices.

---

## Key Features

- **Single Preamble Call**: Load `\usepackage[layout=..., ornament=..., palette=..., cjkfont=..., font=..., ...]{acadpaper}`. Option order does not matter, and changing layouts leaves the document body unchanged.
- **6 Layouts, 11 Valid Variants**:
  - `academy` *(global default: `minimal`, plus `refined`)*: Centered-serif academic layout pairing the `oxford` geometry, 32 mm anchor rule, and pure-black body prose with the `cobalt` palette and dual cobalt/Morandi-violet links (cobalt title and anchor rule, deep-cobalt section headings and captions, Morandi-violet single-bar assumptions and internal links, cool-slate metadata and notes), plus restrained ice-blue/lavender micro-tints and tinted table headers in refined mode.
  - `oxford` *(`minimal` / `refined`)*: Centered serif layout with pure black headings and body, a 32 mm deep-red rule below the title, no section underlines, and no side rules on the abstract.
  - `minimal` *(working-paper layout)*: Frameless standalone cover page with a centered Chinese abstract heading, 159 mm text width and 1.39 line spacing (matching `oxford` and `moss`), no running headers by default, and 2 em indented unboxed theorems (Kaiti) and proofs (Songti).
  - `moss` *(`minimal` / `refined`)*: Left-aligned header under a 30%/70% two-segment dark-green top rule, 2 em indented level-1 section headings, and full-width section underlines with a 22 mm dark-green accent segment starting at 2 em plus light green-gray shading in refined mode.
  - `swiss` *(`minimal` / `refined`)*: Mixed Hei and Song typography aligning level-1 section numbers to the 2 em first-line text indent with an indigo bar (`▌`) hung outside the left edge (excluded from headers and PDF bookmarks), plus light blue-gray table headers and full-width left-aligned theorem title bands in refined mode.
  - `classic` *(`minimal` / `refined`)*: Navy traditional layout with separate citation and internal-reference link colors; `refined` adds light tinted blocks and section underlines, while `minimal` uses a white background with thin left accent bars only.
- **Independent Font Configuration**: Set `cjkfont`, `kaifont`, `textfont`, `sansfont`, and `mathfont` separately or combine them freely. Open-source `cjkfont=auto` (Yinshui first, falling back to Fandol under XeLaTeX or `windows` under pdfLaTeX) and `font=libertinus` compile immediately; `cjkfont=songhei` offers one-line cross-platform traditional Songti/Heiti/Kaiti (Windows `SimSun`/`SimHei`/`KaiTi` with zero fake-bold, plus macOS `Songti SC`/`Heiti SC`/`Kaiti SC`), `kaifont=kaiti` switches only the KaiTi track to traditional `simkai`/`KaiTi` on both engines, and locally licensed `cjkfont=adobe`, `MinionPro`, and `MyriadPro` are supported without bundling proprietary font files. Following `ctexart`/`amsthm` convention, assumptions, theorems, and propositions use KaiTi body text by default (`thmfont=kai|song`), while definitions, remarks, and proofs stay in body Songti.
- **XeLaTeX, pdfLaTeX, and LyX 2.3 / 2.4 Support**: One set of 15 `.sty` files supports both **XeLaTeX** and **pdfLaTeX (PDF mode)**. Starter templates are provided for plain LaTeX and native **LyX** (requiring neither extra LyX modules nor raw TeX/ERT boxes), preconfigured with GB/T 7714-2015 author-year `biblatex` + Biber and `\citep`/`\citet` support. An optional 10-component visual module ([`acadpaper.module`](templates/lyx/modules/acadpaper.module)) is included for graphical insertion in LyX.
- **Separate Line-Spacing Controls and Layout Safeguards**:
  - Isolates line spacing across Chinese body text (`1.38–1.39×`), multi-line display math and matrices (`1.06×` applied inside math boxes without altering preceding paragraph spacing or `\intertext`), baseline-aligned circled footnotes (`1.45–1.46×`), and academic tables (`9.4pt` default with tabular numerals)—**no need to load `zhlineskip` or `setspace`**.
  - Enables `microtype` protrusion, position-checked running headers (preventing half-page bibliographies or English abstracts from overwriting body-section headers, and tracking multi-section appendices and `longtable` pages), duplicate-call checks on `\acadappendix` (`appendixnum=eq|all`), and uniformly sized Unicode `①–⑳` circled footnotes.
- **Submission and Empirical Paper Components**:
  - **Double-Blind Mode (`anonymous=true`)**: Hides authors, affiliations, `\thanks`, `authornote`, PDF author metadata, `acadnonblind` blocks, and `[blindhide]` statements, while replacing inline `\acadblind[replacement]{public}` text.
  - **Empirical Regression Tables and Figures**: Multi-panel row helpers (`\acadpanelhead` and `\acadpanel`), dark-gray notes (`#3D3D3D`) automatically matched to table or figure width (centering narrow tables and single figures), and an automatic `siunitx` configuration (`table-format={(}-1.3{)***}` supporting both `(SE)` and `[t/p]` brackets) when `siunitx` is loaded. Works directly with `\input` fragments from Stata `esttab` or R `modelsummary` and vector PDF / high-DPI PNG plots from **`acadfig-stata`**.
  - **Landscape Pages, Bilingual Captions, Subfigures, Statements, and Callouts**: `acadlandscape` (90° PDF rotation with upright bottom-centered landscape page numbers and portrait header restoration), standalone `\acadbien{English Caption}`, automatic coordination with `subcaption` and `bicaption`, back-matter `acadstatement`, and breakable `acadcallout` across all 11 variants.

---

## Visual Preview

All previews below are rendered from the same sample manuscript (`examples/showcase_body.tex`) under **XeLaTeX** with **Yinshui + Libertinus** (no proprietary fonts):

![Six Minimal Variants](examples/gallery/01_six_minimal_p1.png)

![Five Refined Variants](examples/gallery/02_five_refined_p1.png)

![Enhanced Regression Table Headers at 300 DPI](examples/gallery/03_refined_tables_300dpi.png)

![Empirical Tables, Bilingual Captions, Landscape, Callouts, and Blind Review](examples/gallery/06_empirical_and_components.png)

Below is a 2×2 comparison on `layout=academy` showing four common CJK and KaiTi configurations (default Yinshui, `kaifont=kaiti` traditional SimKai, `cjkfont=songhei` zero-fake-bold Song/Hei/Kai, and `cjkfont=adobe` + `Minion Pro`), together with KaiTi assumptions/theorems/propositions vs Songti definitions and proofs (see [Font Configuration](docs/fonts.md) for the XeLaTeX vs pdfLaTeX `songhei` comparison):

![Four CJK Font and KaiTi Combinations with Theorem Typography](examples/gallery/09_cjkfont_and_theorems.png)

---

## Quick Start (Requires TeX Live 2022 or Later)

### 1. Starter Templates and Release Archives

| Editor | Engine | Standalone Archive *(unpack and compile)* | Platform Scope and Starter Template |
|---|---|---|---|
| LaTeX | XeLaTeX *(recommended)* | `acadpaper-latex-xelatex-v1.0.0.zip` | Windows / macOS / Linux / **Overleaf** · [`paper_xelatex.tex`](templates/latex/paper_xelatex.tex) |
| LaTeX | pdfLaTeX | `acadpaper-latex-pdflatex-v1.0.0.zip` | **Windows local only** *(use XeLaTeX on macOS, Linux, and Overleaf)* · [`paper_pdflatex.tex`](templates/latex/paper_pdflatex.tex) |
| LyX 2.3 / 2.4 | XeLaTeX *(recommended)* | `acadpaper-lyx-xelatex-v1.0.0.zip` | Windows / macOS / Linux · [`paper_xelatex.lyx`](templates/lyx/paper_xelatex.lyx) |
| LyX 2.3 / 2.4 | pdfLaTeX | `acadpaper-lyx-pdflatex-v1.0.0.zip` | **Windows local only** · [`paper_pdflatex.lyx`](templates/lyx/paper_pdflatex.lyx) |
| Global Install | All | `acadpaper-tds-v1.0.0.zip` | Unpack into `TEXMFHOME` (keeps `tex/latex/acadpaper/`; `acadpaper.module` is at `doc/latex/acadpaper/lyx/acadpaper.module`) |

**Overleaf 3-Step Setup**: Upload `acadpaper-latex-xelatex-v1.0.0.zip` as a new project → open **Menu** and set **Compiler** to **`XeLaTeX`** → click **Recompile** (Overleaf invokes Biber automatically; if Yinshui fonts are not installed on the server, `cjkfont=auto` falls back to bundled open-source Fandol fonts).

**Local build command** *(starter templates default to GB/T 7714-2015 `biblatex` + Biber; replace `biber` with `bibtex` if using `bib=natbib`)*:
```bash
latexmk -xelatex paper_xelatex.tex
# or: xelatex paper_xelatex.tex && biber paper_xelatex && xelatex paper_xelatex.tex && xelatex paper_xelatex.tex
```

### 2. Minimal LaTeX Example

```latex
\documentclass[11pt,a4paper,UTF8,fontset=none,oneside]{ctexart}
\usepackage[layout=academy,ornament=auto,cjkfont=auto,font=libertinus,bib=biblatex,bibstyle=gb7714-2015ay]{acadpaper}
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
\title{A Unified Typesetting Package for Economics, Management, and Social Science Papers}
\author{Author A\acadaffilmark{1}\acadcorr\thanks{Corresponding author.}\and Author B\acadaffilmark{2}}
\date{December 2026}
\maketitle

\begin{abstract}
Your Chinese abstract goes here.
\end{abstract}

\section{引言}
Switch layouts by editing only \texttt{layout=...} and \texttt{ornament=...}; add \texttt{anonymous=true} to compile a double-blind review copy\citep{chen2022a}.

\printbibliography
\end{document}
```

### 3. Documentation and Included Examples

- **Guides (Chinese)**: [LaTeX Guide](docs/user-guide.md) (all 25 options, `\acadsetup`, theorems/hypotheses, four bibliography modes plus default `auto` detection, `esttab`/`modelsummary`/`acadfig-stata` examples, double-blind mode, troubleshooting), [LyX Guide](docs/lyx-guide.md) (module-free starters, optional-argument input, 10-component menu map, 5 task walkthroughs), [Layouts & Specs](docs/layouts.md), and [Font Configuration](docs/fonts.md) (10 `cjkfont` presets incl. `songhei` and `adobe`, `kaifont`, `thmfont`, 7 copy-paste recipes, and rendered comparisons).
- **Templates and Examples**: [`templates/latex/paper_minimal_cover.tex`](templates/latex/paper_minimal_cover.tex), [`examples/disciplines/economics.tex`](examples/disciplines/economics.tex), [`management.tex`](examples/disciplines/management.tex), [`social_science.tex`](examples/disciplines/social_science.tex), [`empirical_workflow.tex`](examples/disciplines/empirical_workflow.tex), and the 10-component LyX module demo [`templates/lyx/paper_enhanced_xelatex.lyx`](templates/lyx/paper_enhanced_xelatex.lyx).

---

## Verified Support Matrix

Only configurations actually tested locally or in CI are marked **Verified**. Untested platforms are marked **Unverified**.

| Environment / Target | Engine / Editor | Font Configuration | Status | Notes |
|---|---|---|---|---|
| Windows 11 + TeX Live 2024 (LaTeX2e 2023-11-01p1, CTeX 2.5.10) | XeLaTeX (`ctexart`) | Yinshui 6-TTF direct (`yinshui-xe-direct`) | **Verified Locally (PASS)** | All 11 variants, extended Latin/math fonts, all 5 `corrsymbol` options, and 21 circled footnotes verified via Poppler and pypdf text extraction. |
| Windows 11 + TeX Live 2024 | XeLaTeX (`ctexart`) | Fandol (`cjkfont=fandol`) | **Compile & PyMuPDF PASS / Poppler GB1 Missing** | Local Windows Poppler lacks the `Adobe-GB1` language pack; PyMuPDF confirms all 5 Fandol faces and text extraction. |
| Windows 11 + TeX Live 2024 | pdfLaTeX (`ctexart`) | Local `TEXMFCONFIG` Yinshui adapter / `windows` | **Verified Locally (PASS)** | Local adapter provides true bold Song; upstream CTeX `zhmetrics`/`windows` maps bold Song to Hei (use XeLaTeX for guaranteed true bold Song). |
| Windows 11 + TeX Live 2024 | pdfLaTeX (`ctexart`) | `cjkfont=fandol` | **Expected Reject** | Direct pdfLaTeX does not support OpenType Fandol; the package stops with a clear error message. |
| Windows 11 + LyX 2.4.4 | XeLaTeX (`xetex`/`pdf4`) & pdfLaTeX (`pdflatex`/`pdf2`) | Same as above | **Verified Locally (PASS)** | `v1.0.0` 9 variants × 2 engines (identical body hash), plus updated `academy` templates and all 10 `acadpaper.module` components save and re-export cleanly. |
| Windows 11 + LyX 2.3.5.2 | XeLaTeX (`xetex`/`pdf4`) & pdfLaTeX (`pdflatex`/`pdf2`) | Same as above | **Verified Locally (PASS)** | Isolated `-userdir` checks of `v1.0.0` standalone archives, layout switching, `-E lyx` save and re-export, and `Format 66` `acadpaper.module` passed with zero stderr warnings. |
| Windows 11 + TeX Live 2024 (Local Licensed) | XeLaTeX & pdfLaTeX | Yinshui / `songhei` / `adobe` (XeLaTeX) + `MinionPro` (+ `MyriadPro`) | **Verified Locally (PASS)** | Verified with no font substitution and zero fake-bold under `songhei`/`windows` on both engines; proprietary fonts are never bundled in this repository or release archives. |
| Ubuntu Linux + TeX Live 2026 (GitHub Actions CI) | XeLaTeX (`ctexart`) | Official `yinshui` (`cjkfont=yinshui` / `auto`) | **Verified in CI (`v1.0.0`)** | Remote CI verified all 9 `v1.0.0` variants, `paper_xelatex.tex` (Biber 3-pass), and `empirical_workflow.tex`; `.github/workflows/ci.yml` now covers all 11 variants (pending next push). |
| Windows Server + TeX Live 2026 (GitHub Actions CI) | pdfLaTeX (`ctexart`) | Official `yinshui` (`cjkfont=yinshui` / `auto`) | **Verified in CI (`v1.0.0`)** | Remote CI verified all 9 `v1.0.0` variants, `paper_pdflatex.tex` (Biber 3-pass), and explicit `cjkfont=fandol` rejection; `.github/workflows/ci.yml` now covers all 11 variants (pending next push). |
| macOS / Overleaf | Any | Any | **Unverified** | No native macOS or Overleaf end-to-end compile test has been run yet. |
| Pure English `article` (`lang=en`) | Any | — | **Planned Future Release** | `v1.0.0` explicitly rejects `lang=en` and non-`ctexart` classes. |

---

## AcadPub Suite

`acadpaper` belongs to the **`AcadPub Suite`** toolkit for quantitative research in economics, management, and social sciences:

| Tool | Scope | Tool / Engine |
| :--- | :--- | :--- |
| **`acadpaper`** *(this repo)* | Academic manuscript and working-paper templates (economics, management, and social sciences) | LaTeX / LyX |
| **`acadtalk-beamer`** | Academic seminar and conference slide templates | Beamer / LyX |
| **`acadfig-stata`** | Journal-ready Stata graphics scheme (`acadfig`) and `figset` utilities | Stata 16.0+ (no external dependencies) |

---

## License

All original code, templates, modules, and documentation in this repository are released under the [MIT License](LICENSE). Third-party fonts and packages remain subject to their respective licenses; no proprietary font files are included in this repository or its release archives.
