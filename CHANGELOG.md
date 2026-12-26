# Changelog

All notable changes to `acadpaper` are documented in this file.

## [1.0.0] - 2026-12-26

Initial public release of `acadpaper` as part of the **AcadPub Suite** (`acadpaper` · `acadtalk-beamer` · `acadfig-stata`), tailored for economics, management, and social science manuscripts in LaTeX and LyX.

### Added
- **Single-entry orthogonal package architecture** (`tex/latex/acadpaper/`, 14 runtime `.sty` files with unique public entry `acadpaper.sty`) supporting `LaTeX2e >= 2022-06-01`, `ctexart`, XeLaTeX, and pdfLaTeX (PDF mode).
- **5 layouts × 9 effective variants**:
  - `oxford` (`minimal` default + `refined`, 96% refined abstract & English abstract alignment)
  - `minimal` (standalone frameless cover page with centered `摘要`, 159 mm text width and 1.39 rhythm aligned with `oxford`/`moss`, symmetrically indented left-hairline callouts; `ornament=refined` warns and merges cleanly into `minimal`)
  - `moss` (`minimal` + `refined`, `22 mm` deep accent bar anchored cleanly at `2\ccwd`)
  - `swiss` (`minimal` + `refined`, crisp indigo vertical bar hung left of `2\ccwd` via `\llap` without disturbing the unified `2\ccwd` axis or leaking into headers/PDF bookmarks, left-aligned theorem title band, and left-bar refined callout)
  - `classic` (`minimal` white background with flush left-bars + `refined` classic navy cards)
  - All 5 skins include adaptive `11pt` / `12pt` heading scales, `11.0pt` H3 clarity, and `frame hidden` + `borderline` breakable boxes with zero ghost side lines.
- **9 exact sRGB palettes** (`navy`, `pine`, `plum`, `graphite`, `ocean`, `oxblood`, `moss`, `indigo`, `mono`, with laser-print-ready `#3D3D3D`/`#3B3B3B` furniture ink) and 3 link modes (`mono`, `dual`, `black`).
- **3-track decoupled font engine & microtypography** (`cjkfont`, `textfont`, `sansfont`, `mathfont`, `cal`, `\acadSyncMathOperators`):
  - CJK: `auto` (Yinshui-first with controlled Fandol/Windows fallback), `yinshui`, `fandol`, `windows`, `sourcehan`, `lxgw`, `mac`, `custom`, with full-width punctuation compression (`quanjiao`) enabled across both engines and paired Latin bold/sans weights in XeLaTeX headings/captions/panels.
  - Latin & Math: `libertinus` (unified `LibertinusSans` on both engines), `stix2`, `erewhon`/`utopia`, `sourceserif`/`sourceserifpro`, `cochineal`, `charter`, `palatino`/`newpx`, `times`/`newtx`, optional local licensed `minion` (with controlled package-level fallback), unified `math-style=TeX` upright Greek, and `microtype` protrusion.
  - Probe-safe circled footnotes (`LibertinusSerif-Regular.otf [Scale=1.30]` -> `(N)` fallback, exact `U+2460–U+2473` dual-extractor ToUnicode fidelity) with baseline-aligned `1.85em` bottom hanging box and `(21)+` overflow fallback.
- **Native 4-layer decoupled leading engine (zero external `zhlineskip`/`setspace` dependency)**:
  - Tightens multi-line display math (`\spread@equation` inner strutbox) and inner matrix/case environments strictly inside math boxes at `1.06×` without disturbing preceding CJK paragraph leading or `\intertext`.
  - Decouples footnotes (`\footnotelayout` + `\footnotesep`) and `\acadthanks` from CJK body `\linespread` so all 5 skins render footnotes at calibrated `1.45–1.47×` baseline.
  - Default `9.4pt/12.6pt` academic table typography (`\acadtablesize` override) and `longtable` inner tightening; exposes `\acadSetBodySpread`, `\acadSetMathSpread`, `\acadSetTextSpread`, `\acadTightenMathEnv`, `\acadTightenTextEnv`, and `\acadNumberFloatsBySection`.
- **One-flag double-blind peer-review mode (`anonymous=true|false`) & author metadata**:
  - Automatically suppresses author lines, multi-author affiliation superscripts (`\acadaffilmark`/`\acadcorr`), affiliations, `\thanks`, `authornote` (`\acadthanks`), and `hyperref` PDF metadata (`pdfauthor`, `pdfcreator`, `pdfsubject`) at `begindocument/after`.
  - Adds zero-dependency inline redaction `\acadblind[alt]{public}`, `acadnonblind`, and strict-flag `acadstatement[blindhide]` (unknown flags error loudly to prevent accidental acknowledgment leaks).
- **Empirical regression table toolkit & AcadPub Suite workflow integration**:
  - Expandable multi-panel row helpers `\acadpanelhead{cols}{title}` and `\acadpanel{cols}{title}` with skin-aligned styling and automatic black-rule restoration preventing `colortbl` bleed into subsequent ordinary tables.
  - Automatic horizontal centering and float-width tracking for `\acadtablenote` and `\acadfignote` (covering `tabular`/`tabular*`/`tabularx`/`tabulary`, `\includegraphics`/`\fbox`/`\fcolorbox`/`tikzpicture`, plus `acadfigurebox` for `\resizebox`/`\scalebox` and `acadtablebox` for standalone narrow tables), `\acadlongtablecontcaption`, `\acadnotewidth`, and `\acadSetNoteColor`.
  - Zero-overhead opt-in `siunitx` hook (`table-format={(}-1.3{)***}`, supporting both `(SE)` and `[t/p]` brackets, `\acadDisableSiunitxHook` opt-out) for external `\input` regression tables (with full runnable Stata `esttab` and R `modelsummary` recipes), paired with publication-grade figures from `acadfig-stata`.
- **Opt-in landscape pages, bilingual captions, subfigures, statements, and callouts**:
  - Package option `landscape=true|false` and environment `acadlandscape` (90° PDF rotation via `pdflscape` with upright visually bottom-centered landscape page numbers and clean portrait header recovery).
  - Zero-dependency skin-aligned secondary English caption `\acadbien[label]{title}` (alias `\acadbicaption`) plus opt-in cooperation hooks for external `subcaption` and `bicaption` packages, unified half-width `\eqref` `(1)` + XeLaTeX post-link CJK spacing glue, `acadstatement`, and breakable `acadcallout` across all 9 variants.
- **Native position-aware running headers, 5-path bibliography ownership & guarded appendix**:
  - LaTeX2e `ltmarks` + `\pdfsavepos` running headers eliminating mixed-page bibliography/abstract bleed, longtable header loss, and appendix clearpage header bleed; right-before-left overwidth truncation and per-page deduplicated convergence.
  - Five-path bibliography ownership (`auto`, `natbib`, `biblatex`, `manual`, `none`), default `bibnum=false` (`2\ccwd` hanging indent across `biblatex`/`natbib`/`manual`; optional `bibnum=true` for `[1]`), GB/T 7714-2015 author-year (`gb7714-2015ay` + `natbib=true` + `maxcitenames=2,mincitenames=1` + Biber) preconfigured across all starter templates, and `pagebreak=strict|balanced`.
  - Single-entry guarded `\appendix` / `\acadappendix` with `appendixnum=eq|all` and unique `equation.apx.A.1` anchors.
- **LyX 2.3 & 2.4 bridge, two-tier templates & 10-component visual module**:
  - Zero-ERT, zero-module `\lyxformat 544` base starters (`templates/lyx/paper_xelatex.lyx`, `paper_pdflatex.lyx`) with GB/T 7714-2015 Biber citations, localized 16-environment AMS theorems + pre-declared `hypothesis`, and identical body bytes across all 9 variants.
  - Optional `Format 66` module `templates/lyx/modules/acadpaper.module` (bundled in both flat LyX zips and TDS archive) providing 10 visual components (`Acad Algorithm` with native `Insert -> Label` support, `Acad English Abstract`, `Acad Table Note`, `Acad Figure Note`, `Acad Enhanced Table`, `Acad Blind Redact`, `Acad Landscape`, `Acad BiCaption`, `Acad Statement`, `Acad Callout`) and 10/10 demonstration template `paper_enhanced_xelatex.lyx`, verified with zero stderr warnings on both **LyX 2.4.4** and **LyX 2.3.5.2**.
- **Comprehensive documentation, discipline examples & release verification**:
  - Four dedicated manuals (`docs/user-guide.md`, `docs/lyx-guide.md`, `docs/layouts.md`, `docs/fonts.md`), bilingual READMEs, four economics/management/social-science examples (`economics.tex`, `management.tex`, `social_science.tex`, `empirical_workflow.tex` + `empirical_reg_sample.tex`), standalone minimal cover starter, visual gallery, `scripts/build_release.py` (TDS + 4 flat zip archives with independent empty-directory verification), `tests/check_repo_hygiene.py`, and `.github/workflows/ci.yml`.
