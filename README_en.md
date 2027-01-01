# acadpaper

[中文主页](README.md) · [LaTeX Guide (ZH)](docs/user-guide.md) · [LyX Guide (ZH)](docs/lyx-guide.md) · [Layouts & Specs (ZH)](docs/layouts.md) · [Font Configuration (ZH)](docs/fonts.md) · [Changelog](CHANGELOG.md)

**`acadpaper`** is an open-source LaTeX and LyX package for Chinese academic papers in **economics, management, and social sciences**, supporting bilingual abstracts and bilingual figure/table captions (pure English `article` mode is planned for a later release). It belongs to the **[`AcadPub Suite`](#acadpub-suite)** alongside **`acadtalk-beamer`** and **`acadfig-stata`**.

All package options are passed through a single preamble call. Within the same engine (XeLaTeX or pdfLaTeX) and editor (plain LaTeX or LyX 2.3/2.4), authors can switch among **6 layouts (11 valid variants)**, **10 sRGB palettes**, and **independent CJK, Latin, and math font settings** without editing body text, equations, tables, citations, or appendices.

> [!NOTE]
> **Version Defaults & Blind-Review Scope**: The published [`v1.0.0`](https://github.com/probmetrics/acadpaper/releases/tag/v1.0.0) tag defaulted to `layout=oxford`; starting with [`v1.1.0`](https://github.com/probmetrics/acadpaper/releases/latest), the global default is `layout=academy` (`palette=cobalt`, dual links), `layout=swiss` uses a deep slate-indigo and muted-plum dual-link palette, and all 6 layouts share pure-black `#000000` body prose and a lighter Songti/KaiTi heading hierarchy. Setting `anonymous=true` suppresses template-managed author metadata, redacts `\acadblind` in both prose and PDF bookmarks, and scrubs managed PDF `/Info` metadata (even under `pdfusetitle` or late `\hypersetup`), but cannot inspect external figures, custom macros, or unredacted prose—always inspect the final PDF body, bookmarks, and document properties before submission.

---

## Quick Start (Requires TeX Live 2022 or Later)

### 1. Starter Templates and Release Archives

Download the matching bundle from the **[GitHub Releases page](https://github.com/probmetrics/acadpaper/releases/latest)** *(do **not** use the repository's `Code → Download ZIP` button, which does not place the 15 `.sty` files alongside the starter templates)*. Each release archive includes a tailored `START_HERE.md` with exact file lists and build commands:

| Editor | Engine | Standalone Archive *(unpack and compile)* | Platform Scope and Starter Template |
|---|---|---|---|
| LaTeX | XeLaTeX *(recommended)* | `acadpaper-latex-xelatex-v1.2.0.zip` | Windows / macOS / Linux / **Overleaf** · [`paper_xelatex.tex`](templates/latex/paper_xelatex.tex) (incl. [`paper_minimal_cover.tex`](templates/latex/paper_minimal_cover.tex)) |
| LaTeX | pdfLaTeX | `acadpaper-latex-pdflatex-v1.2.0.zip` | **Windows local only** *(use XeLaTeX on macOS, Linux, and Overleaf)* · [`paper_pdflatex.tex`](templates/latex/paper_pdflatex.tex) |
| LyX 2.3 / 2.4 | XeLaTeX *(recommended)* | `acadpaper-lyx-xelatex-v1.2.0.zip` | Windows / macOS / Linux · Root ships both [`paper_xelatex.lyx`](templates/lyx/paper_xelatex.lyx) and [`paper_enhanced_xelatex.lyx`](templates/lyx/paper_enhanced_xelatex.lyx) alongside `refs.bib` |
| LyX 2.3 / 2.4 | pdfLaTeX | `acadpaper-lyx-pdflatex-v1.2.0.zip` | **Windows local only** · [`paper_pdflatex.lyx`](templates/lyx/paper_pdflatex.lyx) |
| Global Install | All | `acadpaper-tds-v1.2.0.zip` | Unpack into `TEXMFHOME` (keeps `tex/latex/acadpaper/`; `acadpaper.module` is at `doc/latex/acadpaper/lyx/acadpaper.module`) |

**Overleaf 3-Step Setup**: Upload `acadpaper-latex-xelatex-v1.2.0.zip` as a new project → open **Menu** and set **Compiler** to **`XeLaTeX`** → click **Recompile** (Overleaf invokes Biber automatically; if Yinshui fonts are not installed on the server, `cjkfont=auto` falls back to bundled open-source Fandol fonts). All 5 archives bundle the 2-page A4 quick-reference card `acadpaper-quick-reference.pdf`; the 16-page A4 visual field guide `acadpaper-visual-guide-v1.2.0.pdf` is attached separately on the GitHub Releases page.

**Local build command** *(starter templates default to GB/T 7714-2015 `biblatex` + Biber; replace `biber` with `bibtex` if using `bib=natbib`)*:
```bash
latexmk -xelatex paper_xelatex.tex
# or step by step:
xelatex paper_xelatex.tex
biber paper_xelatex
xelatex paper_xelatex.tex
xelatex paper_xelatex.tex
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
\author{Author A\acadaffilmark{1}\thanks{Corresponding author.}\and Author B\acadaffilmark{2}}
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

> Note: `\thanks{...}` already prints the `corrsymbol` marker (`*` by default); do not combine `\acadcorr\thanks{...}` on the same author. Use `\acadcorr` only when marking a corresponding author without a `\thanks` footnote.

---

## Visual Preview

The two highlights below are rendered under **XeLaTeX + Yinshui + Libertinus** (open-source defaults). Full refined-variant comparisons, 300 DPI table crops, single-layout spreads, CJK/KaiTi & dual-engine `songhei` comparisons, and the LyX 10-component preview are embedded in [Layouts & Specs](docs/layouts.md), [Font Configuration](docs/fonts.md), and [LyX Guide](docs/lyx-guide.md).

![Six Minimal Variants](examples/gallery/01_six_minimal_p1.png)

![Empirical Tables, Bilingual Captions, Landscape, Callouts, and Blind Review](examples/gallery/06_empirical_and_components.png)

---

## Key Features

- **Single Preamble Call**: Load `\usepackage[layout=..., ornament=..., palette=..., cjkfont=..., font=..., ...]{acadpaper}`. Option order does not matter, and changing layouts leaves the document body unchanged.
- **6 Layouts, 11 Valid Variants (All Pure-Black `#000000` Body Prose)**:
  - `academy` *(global default: `minimal`, plus `refined`)*: Centered-serif academic layout pairing the `oxford` geometry, 32 mm rule below the title, and pure-black body prose with the `cobalt` palette and dual cobalt/muted-violet links, plus light blue/lavender tints and tinted table headers in refined mode.
  - `oxford` *(`minimal` / `refined`)*: Centered serif layout with pure black headings and body, a 32 mm deep-red rule below the title, no section underlines, and no side rules on the abstract.
  - `minimal` *(working-paper layout)*: Frameless standalone cover page with a centered Chinese abstract heading, 159 mm text width and 1.39 line spacing, no running headers by default, and 2 em indented unboxed theorems (Kaiti) and proofs (Songti).
  - `moss` *(`minimal` / `refined`)*: Left-aligned header under a 30% dark-green / 70% light-gray two-segment top rule, 2 em indented level-1 section headings, and light green-gray tints plus accented section underlines in refined mode.
  - `swiss` *(`minimal` / `refined`)*: Deep slate-indigo and muted-plum dual-link palette (`indigo` + `linkmode=dual`) using the same lighter Songti/KaiTi heading hierarchy as `academy`/`oxford`, aligning level-1 section numbers to the 2 em first-line text indent with an indigo bar (`▌`) outside the left edge (excluded from headers and PDF bookmarks), asymmetric accent/hairline rules, light-tinted table headers, and full-width theorem title bars (tinted in refined mode) with vertical pipe separators (`|`).
  - `classic` *(`minimal` / `refined`)*: Navy-and-plum dual-link layout with unified pure-black `#000000` body prose (`v1.1.0+`) and Songti/KaiTi heading and caption typography; `refined` adds light tinted blocks and section underlines, while `minimal` uses a white background with thin left accent bars only.
- **Independent Font Configuration**: Set `cjkfont`, `kaifont`, `textfont`, `sansfont`, and `mathfont` separately or combine them freely. Open-source `cjkfont=auto` (Yinshui first, falling back to Fandol under XeLaTeX or `windows` under pdfLaTeX) and `font=libertinus` compile immediately; `cjkfont=songhei` offers one-line cross-platform traditional Songti/Heiti/Kaiti with zero fake-bold, `kaifont=kaiti` switches only the KaiTi track on both engines, and locally licensed `cjkfont=adobe`, `MinionPro`, and `MyriadPro` are supported without bundling proprietary font files. Assumptions, theorems, and propositions default to KaiTi (`thmfont=kai|song`), while definitions, remarks, and proofs stay in Songti.
- **XeLaTeX, pdfLaTeX, and LyX 2.3 / 2.4 Support**: One set of 15 `.sty` files supports both **XeLaTeX** and **pdfLaTeX (PDF mode)**. Starter templates are provided for plain LaTeX and native module-free, zero-ERT **LyX** (`\lyxformat 544`), preconfigured with GB/T 7714-2015 author-year `biblatex` + Biber and `\citep`/`\citet`. An optional 10-component visual module ([`acadpaper.module`](templates/lyx/modules/acadpaper.module)) is included for graphical insertion in LyX.
- **Separate Line-Spacing Controls and Layout Safeguards**: Isolates line spacing across Chinese body text (`1.38–1.39×`), multi-line display math and matrices (`1.06×` without altering preceding paragraph spacing or `\intertext`), baseline-aligned circled footnotes (`1.45–1.46×`), and academic tables (`table`/`table*`/`longtable` `9.4pt` default with tabular numerals)—**no need to load `zhlineskip` or `setspace`**.
- **Submission and Empirical Paper Components**:
  - **Double-Blind Mode (`anonymous=true`)**: Hides authors, affiliations, `\thanks`, `authornote`, managed PDF `/Info` fields (`/Author`/`/Creator`/`/Subject`), `acadnonblind` blocks, and `[blindhide]` statements, redacts `\acadblind` in prose and PDF bookmarks, and fails closed on invalid/conflicting anonymous flags.
  - **Empirical Regression Tables and Figures**: Multi-panel row helpers (`\acadpanelhead` and `\acadpanel`), dark-gray notes automatically matched to table/figure width and left/center/right alignment (`\acadSetNoteColor{black}` colors both prefix and body), and automatic `siunitx` decimal/bracket alignment for `\input` fragments from Stata `esttab` or R `modelsummary`, paired with **`acadfig-stata`** plots.
  - **Landscape Pages, Bilingual Captions, Subfigures, Statements, and Callouts**: `acadlandscape` (90° rotation with upright bottom-centered landscape page numbers), standalone `\acadbien{English Caption}`, `subcaption`/`bicaption` coordination, `acadstatement`, and breakable `acadcallout`.

---

## Documentation by Task and Included Examples

| What You Want to Do | Start Here |
|---|---|
| Compile your first LaTeX draft & run the 5-minute verification lab | [LaTeX Guide (ZH) · Section 1](docs/user-guide.md#1-环境要求安装方式overleaf-与编译命令) |
| Write in LyX 2.3 / 2.4, install `acadpaper.module`, or open red argument boxes | [LyX Guide (ZH)](docs/lyx-guide.md) |
| Compare all 6 layouts (11 variants), 10 sRGB palettes, and layout watch-outs | [Layouts & Specs (ZH)](docs/layouts.md) |
| Switch CJK / KaiTi / Latin / math fonts (`songhei`, `kaifont=kaiti`, `adobe`, `minion`) | [Font Configuration (ZH)](docs/fonts.md) |
| Look up all 25 preamble options, syntax rules, or migration checklists | [LaTeX Guide (ZH) · Section 2](docs/user-guide.md#2-导言区-25-项选项速查表) |
| Import Stata `esttab` / R `modelsummary` tables and `acadfig-stata` figures | [LaTeX Guide (ZH) · Section 6](docs/user-guide.md#6-实证回归表statar-导出脚本longtable-与-acadfig-stata-插图) |
| Switch double-blind review, landscape wide tables, or back-matter statements | [LaTeX Guide (ZH) · Section 7](docs/user-guide.md#7-双盲评审横向宽表要点框与文末声明) |
| Diagnose build errors (4-step check), review submission list, or inspect `.sty` modules | [LaTeX Guide (ZH) · Sections 8–9](docs/user-guide.md#8-常见报错与排查速查表) |
| Print or keep offline manuals (2-page cheat sheet / 16-page visual guide) | Bundled `acadpaper-quick-reference.pdf` in every release zip; standalone 16-page `acadpaper-visual-guide-v1.2.0.pdf` on Releases (sources in `manuals/`) |

- **Templates and Examples**: [`templates/latex/paper_minimal_cover.tex`](templates/latex/paper_minimal_cover.tex), [`examples/disciplines/economics.tex`](examples/disciplines/economics.tex), [`management.tex`](examples/disciplines/management.tex), [`social_science.tex`](examples/disciplines/social_science.tex), [`empirical_workflow.tex`](examples/disciplines/empirical_workflow.tex) (with external multi-panel regression table and pure-TikZ two-panel plot), and the 10-component LyX module demo [`templates/lyx/paper_enhanced_xelatex.lyx`](templates/lyx/paper_enhanced_xelatex.lyx).

---

## Verified Support Matrix

Only configurations actually tested locally or in CI are marked **Verified**. Untested platforms and review boundaries are marked explicitly.

| Environment / Target | Engine / Editor | Font Configuration | Status | Notes |
|---|---|---|---|---|
| Windows 11 + TeX Live 2024 (LaTeX2e 2023-11-01p1, CTeX 2.5.10) | XeLaTeX (`ctexart`) | Yinshui 6-TTF direct (`yinshui-xe-direct`) | **Verified Locally (`v1.2.0`)** | All 11 variants, 57 targeted regression checks, extended Latin/math fonts, 5 `corrsymbol` styles, 21 circled footnotes, 2-page quick card + 16-page visual guide builds, and all 5 isolated release archives verified. |
| Windows 11 + TeX Live 2024 | XeLaTeX (`ctexart`) | Fandol (`cjkfont=fandol`) | **Compile & PyMuPDF PASS / Poppler GB1 Missing** | Local Windows Poppler lacks the `Adobe-GB1` language pack; PyMuPDF confirms all 5 Fandol faces and text extraction. |
| Windows 11 + TeX Live 2024 | pdfLaTeX (`ctexart`) | Local `TEXMFCONFIG` Yinshui adapter / `windows` | **Verified Locally (`v1.2.0`)** | Local adapter provides true bold Song; upstream CTeX `zhmetrics`/`windows` maps bold Song to Hei (use XeLaTeX for guaranteed true bold Song). |
| Windows 11 + TeX Live 2024 | pdfLaTeX (`ctexart`) | `cjkfont=fandol` | **Expected Reject** | Direct pdfLaTeX does not support OpenType Fandol; the package stops with a clear error message. |
| Windows 11 + LyX 2.4.4 | XeLaTeX (`xetex`/`pdf4`) & pdfLaTeX (`pdflatex`/`pdf2`) | Same as above | **Verified Locally (`v1.2.0`)** | All 11 variants × 2 engines (22 exports, body hash byte-identical to master), in-place root enhanced template, all 10 `acadpaper.module` components, and real LyX 2.4 manual sample exports verified. |
| Windows 11 + LyX 2.3.5.2 | XeLaTeX (`xetex`/`pdf4`) & pdfLaTeX (`pdflatex`/`pdf2`) | Same as above | **Verified Locally (`v1.2.0`)** | Isolated `-userdir` checks of standalone archives, `-E lyx` round-trip, `Format 66` `acadpaper.module`, and blind-bookmark redaction passed with zero stderr warnings. |
| Windows 11 + TeX Live 2024 (Local Licensed) | XeLaTeX & pdfLaTeX | Yinshui / `songhei` / `adobe` (XeLaTeX) + `MinionPro` (+ `MyriadPro`) | **Verified Locally (PASS)** | Verified with no font substitution and zero fake-bold under `songhei`/`windows` on both engines; proprietary fonts are never bundled in this repository or release archives. |
| Ubuntu Linux / Windows Server + TeX Live 2026 (GitHub Actions CI) | XeLaTeX / pdfLaTeX (`ctexart`) | Official `yinshui` (`cjkfont=yinshui` / `auto`) | **`v1.1.1` CI PASS / `v1.2.0` On Push** | Remote CI verified repository hygiene, all 11 layout variants, starter templates, and blind-metadata/bookmark regression checks on both Ubuntu and Windows Server (TeX Live 2026); `v1.2.0` keeps package typesetting logic unchanged and adds the offline PDF manuals and documentation upgrades. |
| macOS / Overleaf | Any | Any | **Unverified** | No native macOS or Overleaf end-to-end compile test has been run yet. |
| External Uninvolved-Reader Blind Test & Physical Printout | — | — | **Unverified** | Current visual QA relies on high-DPI screen inspection and zero-chromatic `palette=mono` grayscale rendering; no external uninvolved-reader test or physical print proof has been run. |
| Pure English `article` (`lang=en`) | Any | — | **Planned Future Release** | The current release explicitly rejects `lang=en` and non-`ctexart` classes. |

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
