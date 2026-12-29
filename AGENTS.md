# acadpaper Project Rules (Layer 3)

## 1. Identity
`acadpaper` is an MIT-licensed Chinese/bilingual academic LaTeX & LyX template package (`ctexart`, XeLaTeX + pdfLaTeX, LyX 2.3/2.4) for economics, management, and social sciences, part of the **AcadPub Suite** (`acadpaper`, `acadtalk-beamer`, `acadfig-stata`).

## 2. Architecture & Frozen Invariants
- **Single entry, 15 `.sty` files** under `tex/latex/acadpaper/` loaded via `acadpaper.sty` (`LaTeX2e >= 2022-06-01`).
- **6 layouts (11 valid variants)**, **10 sRGB palettes**, **10 `cjkfont` presets**, **25 options**:
  - Global default: `layout=academy` (`ornament=minimal`, `palette=cobalt`, `linkmode=dual`, `corrsymbol=star`, `thmfont=kai`, `kaifont=auto`).
  - Theorem typography (`ctexart`/`amsthm`): assumptions/theorems/propositions/lemmas/corollaries/hypotheses use KaiTi (`thmfont=kai|song`); `definition` (`acad@style@def`), examples, remarks, and proofs stay in body Songti.
  - Traditional CJK options: `cjkfont=songhei` (Win/macOS zero-fake-bold Song/Hei/Kai), `cjkfont=windows` (zero-fake-bold on both Xe & pdfLaTeX), `cjkfont=adobe` (XeLaTeX system-name-first probe), and orthogonal `kaifont=kaiti|stkaiti|adobe|fandol|yinshui`.
  - Dual-link default layouts: `academy`, `classic`, `swiss`. Single-link default layouts: `oxford`, `minimal`, `moss`.
  - Unified scholarly Songti + KaiTi hierarchy across all 6 layouts (aligned with `academy`/`oxford`; zero default heavy Heiti on titles, headings, captions, or running headers; `swiss` uses Basel Dusk-Indigo `#42527A`/`#232C42` + Smoked Plum `#784D5F` with asymmetric rules & hanging micro-bar).
  - Pure-white paper (`#FFFFFF`) & pure-black body prose (`#000000`) everywhere; `palette=mono` must emit zero non-gray strokes/fills.
- **Zero-leakage public hygiene**: never commit proprietary fonts (`.otf`/`.ttf`/`.pfb`/`.tfm` etc.), personal user paths, or gitignored design/review blueprints (`acadpaper_*audit*.md`, `acadpaper_*review*.md`, `acadpaper_technical_design.md`, `acadpaper_development_plan.md`).
- **Visual & local sync discipline**:
  - Any layout/typography/footnote change must refresh affected `examples/gallery/*.png` assets (including real LyX export for `07_lyx_enhanced_module.png`) and docs (`README.md`, `README_en.md`, `docs/*.md`, `CHANGELOG.md`).
  - After editing `tex/latex/acadpaper/*.sty` or `templates/lyx/`, sync local `TEXMFHOME` (`mktexlsr`) and user LyX 2.3/2.4 templates/modules before local LyX testing.

## 3. Repository Map
- `tex/latex/acadpaper/`: 15 `.sty` modules (`acadpaper.sty`, `lang`, `core`, `palette`, `fonts`, `meta`, `bib`, `components`, `lyx`, plus 6 `layout-*.sty`; running headers live in `core`).
- `templates/latex/`: XeLaTeX, pdfLaTeX, and `paper_minimal_cover.tex` starters.
- `templates/lyx/`: `\lyxformat 544` module-free starters, `paper_enhanced_xelatex.lyx`, `refs.bib`, and `modules/acadpaper.module` (`Format 66`, 10 visual components).
- `examples/`: `showcase_body.tex`, `disciplines/` (4 field/empirical demos), `gallery/` (10 PNG previews).
- `docs/`: `user-guide.md`, `lyx-guide.md`, `layouts.md`, `fonts.md` (Chinese primary; `README.md` is Chinese default, `README_en.md` is English).
- `scripts/build_release.py`: builds TDS + 4 standalone archives with clean-directory unpack checks.
- `tests/`: `check_repo_hygiene.py`, `run_m1.py`, `run_m2.py`, `audit_pdf_fonts.py`.

## 4. Verification Commands
- Public hygiene gate (mandatory before commit/release):
  `python tests/check_repo_hygiene.py --mode public`
- Layout/variant dual-engine matrices:
  `python tests/run_m1.py` / `python tests/run_m2.py`
- Release archives + clean unpack verification:
  `python scripts/build_release.py --dist dist/<run-id> --verify`

## 5. Current Status & Next Steps (2026-12-30)
- **Published**: tag `v1.0.0` (`edbb4cd`, never move/rewrite); `v1.1.0` revision (blind metadata/bookmark/fail-closed fixes, single-source `1.1.0`, unified pure-black `#000000` body & Songti/KaiTi hierarchy across all 6 layouts, Basel Dusk-Indigo `swiss` redesign, real TikZ figures, `gb7714-2015ay` gallery refresh, synced local `TEXMFHOME` & LyX 2.3/2.4) passed all verification suites (`57/57` audit, `47/47` M2, `21/21` isolated 5-archive release, `95/95` public hygiene).
- **Next**: await explicit user instruction before pushing `main` or creating/publishing the `v1.1.0` GitHub tag/release.
