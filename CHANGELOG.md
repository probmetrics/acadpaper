# Changelog

All notable changes to `acadpaper` are documented in this file.

## [1.1.1] - 2026-12-30

Maintenance release focused on documentation accuracy, release-bundle onboarding guides, plain-Chinese readability, and preview gallery consistency (no changes to package typesetting or layout geometry).

### Fixed
- **Release-bundle LyX module instructions (`scripts/build_release.py`)**: split `optional-module/INSTALL_MODULE.md` by bundle so `acadpaper-lyx-pdflatex-v1.1.1.zip` no longer points to the XeLaTeX-only `paper_enhanced_xelatex.lyx`, added the `Help -> About LyX` user-directory check and `Document -> Settings -> Modules` activation step, replaced internal export code `pdf2` with `PDF (pdflatex)`, and added Overleaf 3-step, Windows-only, and 15-`.sty` portability notes to `START_HERE.md`.
- **Documentation-to-code parity fixes**:
  - Corrected `docs/lyx-guide.md` float-alignment behavior (follows float paragraph alignment rather than forced centering), layout-specific default note colors (rather than a single `#3D3D3D`), repository vs. zip paths for `empirical_reg_sample.tex`, and the complete LyX extended-theorem KaiTi/Songti list (`condition`/`claim` in KaiTi; `notation`/`question` in Songti).
  - Fixed copy-paste traps in `docs/fonts.md` (Section 3 snippets) and `docs/user-guide.md` (Section 0 examples 4–5 and Section 7.2) so every preamble snippet keeps `bib=biblatex,bibstyle=gb7714-2015ay` and `\addbibresource{refs.bib}` intact.
  - Added direct GitHub Releases download links (warning against `Code -> Download ZIP`), PowerShell-safe 4-line manual compile commands in `README.md` / `README_en.md`, `pdflatex` compile commands, `acadenhancedtable` quick-selector & minimal-mode guidance, and two beginner troubleshooting rows (`File 'acadpaper.sty' not found` and `Undefined control sequence \addbibresource`) in `docs/user-guide.md`.
  - Tightened layout and option precision in `README.md`, `README_en.md`, `docs/layouts.md`, and `docs/fonts.md`: `swiss/minimal` theorem title bar (tinted only in `refined`), `moss` 30% dark-green / 70% light-gray top rule, `oxford/refined` English abstract rule widths (`0.90 / 0.85 pt`), `anonymous` fail-closed value-error scope, and pdfLaTeX `kaifont` document-wide mapping description.

### Changed
- **Plain-Chinese documentation rewrite & gallery parity**: rewrote `README.md`, `docs/user-guide.md`, `docs/layouts.md`, `docs/lyx-guide.md`, `docs/fonts.md`, bundled `START_HERE.md` / `INSTALL_MODULE.md`, and `examples/disciplines/empirical_workflow.tex` into plain, direct Chinese without promotional phrasing, design/engineering jargon, or coined color names; refreshed gallery preview headers (`01`–`06`, `08`–`10`) and updated `05` / `08` to `gb7714-2015ay` citations for prose–figure parity.
- **Single-source version bump to `1.1.1`**: updated all 15 `.sty` `\ProvidesPackage` headers (`2026/12/30 v1.1.1`), starter template headers, `tests/run_audit_regression.py` dynamic version parity check, and all 5 release archives (`*-v1.1.1.zip`).

## [1.1.0] - 2026-12-29

### Security & Blind-Review Fixes
- **Fixed `anonymous=true` PDF `/Info` metadata scrubbing**: replaced the non-existent LaTeX2e hook `begindocument/after` with `begindocument/before`, `begindocument/end`, and a `\pretocmd{\PDF@FinishDoc}` guard plus `\Hy@UseMaketitleInfos` title-only restriction. Blocks `pdfauthor`/`pdfcreator`/`pdfsubject` leaks even under `pdfusetitle` or late user `\hypersetup`, while keeping safe `pdftitle` intact and emitting zero `hyperref` disabled-option warnings on both XeLaTeX and pdfLaTeX.
- **Made `\acadblind` bookmark-safe**: added expandable `\acad@blind@pdfstr` registered via `\pdfstringdefDisableCommands` so `\acadblind[alt]{public}` inside `\section`/`\caption` outputs redacted text in PDF `<outline>` bookmarks too (verified on LaTeX and LyX `Acad Blind Redact`).
- **Fail-closed option and statement guards**: invalid boolean values or conflicting duplicate `anonymous` options, as well as unknown flags on `acadstatement`, now switch to hidden/anonymous state **before** raising `\PackageError`.

### Added
- **New global default layout `layout=academy`** (`tex/latex/acadpaper/acadpaper-layout-academy.sty`, 15 `.sty` files total; 6 layouts, 11 valid variants): combines `oxford` page geometry, 32 mm anchor rule, and pure-black body prose with the new `cobalt` palette and `linkmode=dual` (cobalt title/anchor rule/citations, deep-cobalt section headings/captions, Morandi-violet single-bar assumptions and internal cross-references, cool-slate metadata and notes), available in both `minimal` (global default) and `refined` modes.
- **New sRGB palette `palette=cobalt`** (10 palettes total): Cobalt `#3B4D9B` (`acadaccent` / `acadcite`), Deep Cobalt `#24316B` (`acaddeep`), Section Cobalt `#2B3B7D` (`acadsec`), Morandi Dusky Violet `#665178` / `#6E5B7D` (`acadlink` / `acadasmpbar`), Cool Slate `#69707D` / `#525A6B` (`acadmuted` / `acadnote`), and Porcelain-Ice / Lavender tints (`#F5F7FC`, `#EEF2FA`, `#F8F7FA`), with zero chromatic pixels (`non_gray = []`) under `palette=mono`.
- **Front-page corresponding-author symbol option `corrsymbol`** (`star`, `fullstar`, `hexstar` pure TikZ vector six-pointed star, `dagger`, `sharp`), synchronized across `\thanks` and `\acadcorr`.
- **Traditional CJK font & theorem typography options (`thmfont`, `kaifont`, `cjkfont=songhei`, `cjkfont=adobe`; 25 package options & 10 `cjkfont` presets)**:
  - Aligned all 6 layouts (both LaTeX and LyX bridges) with `ctexart`/`amsthm` convention: assumptions, theorems, propositions, lemmas, corollaries, hypotheses, conjectures, and facts default to KaiTi body text (`thmfont=kai`, switchable via `thmfont=song`), while definitions (`definition`/`defn`), examples, remarks, and proofs stay in body Songti.
  - Added orthogonal `kaifont=auto|kaiti|stkaiti|adobe|fandol|yinshui` (aliases `traditional`, `simkai`) to switch only the KaiTi track on both XeLaTeX and pdfLaTeX, including class-owned CJK setups.
  - Added cross-platform `cjkfont=songhei` (Windows `SimSun`/`SimHei`/`KaiTi`/`FangSong` on XeLaTeX & pdfLaTeX, plus macOS `Songti SC`/`Heiti SC`/`Kaiti SC`/`STFangsong` on XeLaTeX) and XeLaTeX `cjkfont=adobe` (system-name-first probe handling version-suffixed Adobe OTF filenames), with zero fake-bold smearing on both engines.
- **Dedicated regression suite (`tests/run_audit_regression.py`)**: 57 dual-engine checks covering blind-review metadata/bookmark scrubbing, fail-closed guards, single-source versioning, starter templates, moving arguments, minimal cover closure, header convergence, table sizing/notes, class-owned CJK/`kaifont`, and pure-black prose/monochrome invariants.

### Changed
- **Single-source package versioning**: unified all 15 `.sty` `\ProvidesPackage` headers, `ACAD-CONFIG-SUMMARY` log, templates, and `scripts/build_release.py` to derive version `1.1.0` directly from `tex/latex/acadpaper/acadpaper.sty` and fail closed on any module mismatch.
- **Unified pure-black body prose `#000000` across all 6 layouts**: aligned `layout=classic` body ink with the pure-black `#000000` rule (retaining navy headings, left accent bars, and dual links), and removed hardcoded note-prefix colors in `academy` and `classic` so `\acadSetNoteColor{black}` colors both the `"注："` label and note text uniformly.
- **Redesigned `layout=swiss` (`indigo` Basel Dusk-Indigo & Smoked Plum) and unified Songti/KaiTi heading typography across `swiss` and `classic`**:
  - Upgraded `palette=indigo` from near-black `#1C1F22` / flat gray `#EEF0F2` to luminous Basel Dusk-Indigo (`#42527A` accent, `#232C42` deep, `#2E3A57` section, `#3B4C73` cite), Smoked Plum secondary (`#784D5F` link / `#7E5466` assumption bar), and silk-porcelain tints (`#F7F8FB` surface, `#EEF0F6` band, `#C8CEDE` rule), enabling `linkmode=dual` by default on `swiss`.
  - Refactored `acadpaper-layout-swiss.sty` with a 4-step chromatic masthead, asymmetric `0.85–0.90pt` top accent + `0.45–0.50pt` bottom hairline rules (eliminating pure-black bars in `minimal` and heavy double-dark boxes in `refined`), clean single left-bar assumptions, and harmonized vertical pipe (`|`) separators while remaining 100% monochrome-safe under `palette=mono`.
  - Aligned titles, section/subsection/subsubsection headings, captions, abstract/theorem/algorithm labels, and running headers on both `swiss` and `classic` to the lighter scholarly Songti + KaiTi hierarchy used by `academy` and `oxford` (removing heavy default Heiti weights while keeping `\heiti` available on demand).
- **Global default layout switched from `oxford` to `academy` (`minimal`)** across `acadpaper.sty`, starter templates, documentation, test suites, release scripts, and CI.
- **Aligned front-page and body footnote zone**: unified `footnoterule`, `\thanks` markers, unmarked `authornote` (`\acadthanks`), and body `①` footnotes onto one `0em` left axis with snug auto-widening marker slots and `.aux`-tracked `4.5pt` zone separation when front-page and body footnotes share a page.
- **Starter templates, real TikZ plots & LyX bundle ergonomics**:
  - Removed duplicate corresponding-author `\acadcorr\thanks` asterisks, fixed trailing commas and BibTeX-switch comments in `paper_xelatex.tex` / `paper_pdflatex.tex`.
  - Replaced placeholder figure boxes with pure-TikZ, palette-driven, mono-safe data plots directly reproducing Table 3 (Figure A in starter templates & `showcase_body.tex`) and `empirical_reg_sample.tex` (Figure B in `empirical_workflow.tex`), and narrowed overstated example claims.
  - Placed `paper_enhanced_xelatex.lyx` at the root of `acadpaper-lyx-xelatex-v1.1.0.zip` alongside `refs.bib` and the 15 `.sty` files, added tailored `START_HERE.md` to every release archive, and rewrote/verified bundled Markdown links for 0 broken local links.
- **Refreshed preview gallery (`examples/gallery/`, 10 PNGs)** and re-organized `README.md` / `README_en.md` to put archive selection and quick start above the preview gallery with explicit `v1.0.0` vs `v1.1.0` default notes and honest screen/grayscale verification boundaries.

### Fixed
- **Robust moving-argument `\eqref` and `\acadref`**: made `\eqref` / `\acadref` robust with expandable `\getrefnumber` PDF-bookmark rendering and deduplicated `mathtools` `showonlyrefs` label registration.
- **Minimal cover closure under `acadabstract` and zero-section docs**: avoided nested `\abstract` re-entry on `acadabstract` and flushed deferred cover-page closure cleanly outside the environment group.
- **Running-header `.aux` convergence timing**: moved `.aux` snapshot swap from `enddocument/info` to `enddocument/afterlastpage` (before `.aux` reread) and added deleted-page detection in `enddocument/afteraux` so incremental edits reliably trigger rerun notices and converge silently.
- **Table font size & float-note alignment**: preserved `9.4pt` default across `table`, `table*`, and `longtable` despite `\@floatboxreset` while keeping local `\small`/`\footnotesize` overrides intact; auto-aligned narrow table/figure notes to left/center/right float placement.
- **Class-owned CJK & `kaifont` interaction**: fixed `\ifdefequal` same-name acceptance, enabled explicit `kaifont` overrides in class-owned setups, and checked both `ctex` package and `ctexart` class dates for upstream `yinshui`.
- **Minor kernel edge cases**: skipped `\refname` redefinition under `bib=none`, guarded shared-counter theorem aliases independently, and preserved all four `xcolor` `\fcolorbox` color-model signatures.
- **Hardened verification & release tooling**: calibrated `run_m1`/`run_m2`/`run_m3_3`/`run_m4`/`run_matrix`/`v11_p1_lyx_module_check` for Biber, 11 variants, and honest non-blocking status reporting; hardened `scripts/build_release.py` with isolated `TEXMFHOME` and strict `.fls` containment + SHA-256 verification.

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
