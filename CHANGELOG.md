# Changelog

All notable changes to `acadpaper` are documented in this file.

## [Unreleased]

### Added
- **New global default layout `layout=academy`** (`tex/latex/acadpaper/acadpaper-layout-academy.sty`, now 15 `.sty` files total; 6 layouts, 11 valid variants): combines `oxford` page geometry, 32 mm anchor rule, and pure-black body prose with the new `cobalt` palette and `linkmode=dual` (cobalt title/anchor rule/citations, deep-cobalt section headings/captions, Morandi-violet single-bar assumptions and internal cross-references, cool-slate metadata and notes), available in both `minimal` (global default) and `refined` (porcelain-ice/lavender micro-tints and tinted table headers) modes.
- **New sRGB palette `palette=cobalt`** (10 palettes total): Cobalt `#3B4D9B` (`acadprimary`), Deep Cobalt `#1F2D6B` (`acaddeep`), Morandi Dusky Violet `#665178` / `#6E5B7D` (`acadsec`), Cool Slate `#69707D` / `#525A6B` (`acadmuted` / `acadnote`), and Porcelain-Ice / Lavender tints (`#F5F7FC`, `#EEF2FA`, `#F8F7FA`), with pure monochrome fallback (`non_gray = []`) under `palette=mono`.
- **Front-page corresponding-author symbol option `corrsymbol`** (`star`, `fullstar`, `hexstar` pure TikZ vector six-pointed star, `dagger`, `sharp`), synchronized across `\thanks` and `\acadcorr`.
- **Traditional CJK font & theorem typography options (`thmfont`, `kaifont`, `cjkfont=songhei`, `cjkfont=adobe`; now 25 package options & 10 `cjkfont` presets)**:
  - Aligned all 6 layouts (both LaTeX and LyX bridges) with `ctexart`/`amsthm` convention: assumptions, theorems, propositions, lemmas, corollaries, hypotheses, conjectures, and facts default to KaiTi body text (`thmfont=kai`, switchable via `thmfont=song`), while definitions (`definition`/`defn`, retaining skin frame via `acad@style@def`), examples, remarks, and proofs stay in body Songti.
  - Added orthogonal `kaifont=auto|kaiti|stkaiti|adobe|fandol|yinshui` (aliases `traditional`, `simkai`) to switch only the KaiTi track on both XeLaTeX and pdfLaTeX (e.g., `cjkfont=auto,kaifont=kaiti` keeps Yinshui Song/Hei while using traditional `simkai.ttf`).
  - Added cross-platform `cjkfont=songhei` (Windows `SimSun`/`SimHei`/`KaiTi`/`FangSong` on XeLaTeX & pdfLaTeX, plus macOS `Songti SC`/`Heiti SC`/`Kaiti SC`/`STFangsong` on XeLaTeX) and XeLaTeX `cjkfont=adobe` (system-name-first probe handling version-suffixed Adobe OTF filenames such as `AdobeSongStd-Light (v5.010).otf`), and eliminated fake-bold smearing in `cjkfont=windows` / `songhei` on both XeLaTeX (`BoldFont=SimHei`, clean `SimHei`) and pdfLaTeX (`c70rm.fd` `unihei`).

### Changed
- **Global default layout switched from `oxford` to `academy` (`minimal`)** across `acadpaper.sty`, all LaTeX and LyX starter templates, documentation, test suites (`tests/run_m1.py`, `tests/run_m2.py`), `scripts/build_release.py`, and `.github/workflows/ci.yml`.
- **Aligned front-page and body footnote zone**: unified `footnoterule`, `\thanks` markers, unmarked `authornote` (`\acadthanks`), and body `①` footnotes onto one `0em` left axis with snug auto-widening marker slots (`1.05–1.30em` title notes, `1.45em` body notes), plus `.aux`-tracked exact `4.5pt` zone separation applied only when body footnote `①` lands on the same physical page as front-page notes.
- **Refreshed and expanded preview gallery (`examples/gallery/`, now 10 PNGs)**: replaced `01_five_minimal_p1.png` and `02_four_refined_p1.png` with `01_six_minimal_p1.png`, `02_five_refined_p1.png`, and `08_academy_min_vs_ref.png`, re-rendered `03`–`07` (including real LyX 2.4.4 export for `07_lyx_enhanced_module.png`) with the updated footnote layout and KaiTi theorem typography, and added `09_cjkfont_and_theorems.png` and `10_songhei_xe_vs_pdf.png` embedded in `docs/fonts.md` and the READMEs.

## [1.0.0] - 2026-12-26

Initial public release of `acadpaper` as part of the **AcadPub Suite** (`acadpaper`, `acadtalk-beamer`, and `acadfig-stata`), built for economics, management, and social science manuscripts in LaTeX and LyX.

### Added
- **Single-entry package layout** (`tex/latex/acadpaper/`, 14 `.sty` files loaded via `acadpaper.sty`) supporting `LaTeX2e >= 2022-06-01`, `ctexart`, XeLaTeX, and pdfLaTeX (PDF mode).
- **5 layouts, 9 valid variants**:
  - `oxford` (`minimal` default + `refined`, 96% width refined Chinese and English abstracts)
  - `minimal` (standalone frameless cover page with centered `摘要`, 159 mm text width and 1.39 line spacing aligned with `oxford` and `moss`, unboxed 2 em indented Kaiti theorems and Songti proofs, symmetrically indented left-line callouts; `ornament=refined` warns and resolves to `minimal`)
  - `moss` (`minimal` + `refined`, full-width section underlines with a 22 mm dark-green accent segment starting at `2\ccwd`)
  - `swiss` (`minimal` + `refined`, indigo vertical bar hung left of `2\ccwd` via `\llap` without altering the unified `2\ccwd` margin or leaking into running headers/PDF bookmarks, left-aligned theorem title band, and left-bar refined callout)
  - `classic` (`minimal` white background with left accent bars + `refined` navy tinted blocks)
  - All 5 layouts provide adaptive `11pt` / `12pt` heading scales, `11.0pt` level-3 headings, and `frame hidden` + `borderline` breakable boxes without faint side rules.
- **9 exact sRGB palettes** (`navy`, `pine`, `plum`, `graphite`, `ocean`, `oxblood`, `moss`, `indigo`, `mono`, with `#3D3D3D`/`#3B3B3B` note text color) and 3 link modes (`mono`, `dual`, `black`).
- **Independent CJK, Latin, and math font controls** (`cjkfont`, `textfont`, `sansfont`, `mathfont`, `cal`, `\acadSyncMathOperators`):
  - CJK: `auto` (Yinshui first, falling back to Fandol under XeLaTeX or `windows` under pdfLaTeX), `yinshui`, `fandol`, `windows`, `sourcehan`, `lxgw`, `mac`, `custom`, with full-width punctuation compression (`quanjiao`) across both engines and paired Latin bold/sans weights in XeLaTeX headings, captions, and panels.
  - Latin and math: `libertinus` (matching `LibertinusSans` on both engines), `stix2`, `erewhon`/`utopia`, `sourceserif`/`sourceserifpro`, `cochineal`, `charter`, `palatino`/`newpx`, `times`/`newtx`, optional locally licensed `minion` (with package-level fallback), unified `math-style=TeX` upright uppercase Greek, and `microtype` protrusion.
  - Circled footnotes (`LibertinusSerif-Regular.otf [Scale=1.30]` with `(N)` fallback, exact `U+2460–U+2473` Unicode extraction in Poppler and pypdf), baseline-aligned `1.85em` bottom hanging indent, and `(21)+` overflow numbering.
- **Separate line-spacing controls for body text, math, footnotes, and tables (no external `zhlineskip` or `setspace` required)**:
  - Tightens multi-line display math (`\spread@equation` inner strutbox) and inner matrix/case environments strictly inside math boxes at `1.06×` without disturbing preceding CJK paragraph leading or `\intertext`.
  - Separates footnotes (`\footnotelayout` + `\footnotesep`) and `\acadthanks` from CJK body `\linespread` so all 5 layouts render footnotes at `1.45–1.46×`.
  - Default `9.4pt/12.6pt` academic table size (`\acadtablesize` override) and `longtable` inner tightening; provides `\acadSetBodySpread`, `\acadSetMathSpread`, `\acadSetTextSpread`, `\acadTightenMathEnv`, `\acadTightenTextEnv`, and `\acadNumberFloatsBySection`.
- **Double-blind review mode (`anonymous=true|false`) and author metadata**:
  - Automatically hides author lines, multi-author affiliation marks (`\acadaffilmark`, `\acadcorr`), affiliations, `\thanks`, `authornote` (`\acadthanks`), and `hyperref` PDF metadata (`pdfauthor`, `pdfcreator`, `pdfsubject`) at `begindocument/after`.
  - Adds inline replacement `\acadblind[alt]{public}`, `acadnonblind`, and `acadstatement[blindhide]` with strict flag validation (unknown flags raise `Unknown acadstatement flag '...'` to prevent accidental acknowledgment leaks).
- **Empirical regression table helpers and AcadPub Suite integration**:
  - Expandable multi-panel row commands `\acadpanelhead{cols}{title}` and `\acadpanel{cols}{title}` matching each layout, with automatic black-rule restoration preventing `colortbl` rule color from leaking into subsequent ordinary tables.
  - Automatic horizontal centering and float-width tracking for `\acadtablenote` and `\acadfignote` (covering `tabular`, `tabular*`, `tabularx`, `tabulary`, `\includegraphics`, `\fbox`, `\fcolorbox`, `tikzpicture`, plus `acadfigurebox` for `\resizebox`/`\scalebox` and `acadtablebox` for standalone narrow tables), `\acadlongtablecontcaption`, `\acadnotewidth`, and `\acadSetNoteColor`.
  - Automatic `siunitx` configuration when loaded (`table-format={(}-1.3{)***}` supporting `(SE)` and `[t/p]` brackets, opt-out via `\acadDisableSiunitxHook`) for external `\input` regression tables (with Stata `esttab` and R `modelsummary` scripts), paired with plots exported from `acadfig-stata`.
- **Landscape pages, bilingual captions, subfigures, statements, and callouts**:
  - Package option `landscape=true|false` and environment `acadlandscape` (90° PDF rotation via `pdflscape` with upright bottom-centered landscape page numbers and portrait header restoration).
  - Standalone secondary English caption `\acadbien[label]{title}` (alias `\acadbicaption`), automatic coordination with external `subcaption` and `bicaption`, unified half-width `\eqref` `(1)` with XeLaTeX post-link CJK spacing, `acadstatement`, and breakable `acadcallout` across all 9 variants.
- **Position-checked running headers, four bibliography modes plus default `auto` detection, and guarded appendix**:
  - LaTeX2e `ltmarks` + `\pdfsavepos` running headers preventing mixed-page bibliography/abstract bleed, `longtable` header loss, and appendix clearpage header bleed; right-before-left overwidth omission warnings and per-page deduplicated convergence checks.
  - Four bibliography modes (`natbib`, `biblatex`, `manual`, `none`) plus default `auto` detection, default `bibnum=false` (`2\ccwd` hanging indent across `biblatex`/`natbib`/`manual`; optional `bibnum=true` for `[1]` under `natbib` and `manual`, ignored with warning under `biblatex`), GB/T 7714-2015 author-year (`gb7714-2015ay` + `natbib=true` + `maxcitenames=2,mincitenames=1` + Biber) preconfigured across starter templates, and `pagebreak=strict|balanced`.
  - Duplicate-call guard shared by `\appendix` and `\acadappendix`, with `appendixnum=eq|all` and unique `equation.apx.A.1` anchors.
- **LyX 2.3 and 2.4 support, module-free starters, and 10-component visual module**:
  - Module-free, zero-ERT `\lyxformat 544` starter templates (`templates/lyx/paper_xelatex.lyx`, `paper_pdflatex.lyx`) with GB/T 7714-2015 Biber citations, localized 15 theorem environments plus `proof` (16 total) and pre-declared `hypothesis`, and identical body bytes across all 9 variants.
  - Optional `Format 66` module `templates/lyx/modules/acadpaper.module` (bundled in both LyX standalone archives and at `doc/latex/acadpaper/lyx/acadpaper.module` in the TDS archive) adding 10 visual components (`Acad Algorithm` with native `Insert -> Label` support, `Acad English Abstract`, `Acad Table Note`, `Acad Figure Note`, `Acad Enhanced Table`, `Acad Blind Redact`, `Acad Landscape`, `Acad BiCaption`, `Acad Statement`, `Acad Callout`) and demonstration template `paper_enhanced_xelatex.lyx`, verified with zero stderr warnings on both **LyX 2.4.4** and **LyX 2.3.5.2**.
- **Documentation, examples, and verification tooling**:
  - Four manuals (`docs/user-guide.md`, `docs/lyx-guide.md`, `docs/layouts.md`, `docs/fonts.md`), bilingual READMEs, four discipline and empirical examples (`economics.tex`, `management.tex`, `social_science.tex`, `empirical_workflow.tex` + `empirical_reg_sample.tex`), standalone minimal cover template, preview gallery, `scripts/build_release.py` (TDS and 4 standalone zip archives with clean-directory unpack checks), `tests/check_repo_hygiene.py`, and `.github/workflows/ci.yml`.
