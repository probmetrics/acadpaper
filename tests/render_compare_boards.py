#!/usr/bin/env python3
"""Render side-by-side comparison PNG/PDF boards and high-DPI detail crops for acadpaper.

Requires PyMuPDF (fitz) and Pillow (PIL).
Every panel carries explicit provenance metadata (layout, engine, actual font provider,
and whether local adapter / fallback was used) so M1 structural tests are never confused
with official CP2 benchmarks.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def _load_ui_font(size: int) -> Any:
    from PIL import ImageFont  # type: ignore

    candidates = [
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for fp in candidates:
        if Path(fp).is_file():
            try:
                return ImageFont.truetype(fp, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def render_pdf_page(pdf_path: Path, page_1idx: int, dpi: int = 160, clip_rel: tuple[float, float, float, float] | None = None) -> Any:
    """Render 1-indexed PDF page (or relative clip box (x0,y0,x1,y1) in [0,1]) to RGB PIL Image."""
    import fitz  # type: ignore
    from PIL import Image  # type: ignore

    doc = fitz.open(str(pdf_path))
    try:
        if page_1idx < 1 or page_1idx > len(doc):
            return None
        page = doc[page_1idx - 1]
        mat = fitz.Matrix(dpi / 72.0, dpi / 72.0)
        clip = None
        if clip_rel is not None:
            r = page.rect
            clip = fitz.Rect(
                r.x0 + clip_rel[0] * r.width,
                r.y0 + clip_rel[1] * r.height,
                r.x0 + clip_rel[2] * r.width,
                r.y0 + clip_rel[3] * r.height,
            )
        pix = page.get_pixmap(matrix=mat, clip=clip, alpha=False)
        return Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    finally:
        doc.close()


def compose_side_by_side(
    panels: list[dict[str, Any]],
    out_png: Path,
    *,
    board_title: str = "",
    board_subtitle: str = "",
    dpi: int = 160,
    out_pdf: Path | None = None,
) -> Path:
    """Compose side-by-side panels into a labeled PNG (and optional single-page PDF).

    Each panel dict has:
      pdf (Path or str), page (int, 1-indexed), title (str), subtitle (str),
      optional clip_rel ((x0,y0,x1,y1) relative box)
    """
    from PIL import Image, ImageDraw  # type: ignore

    rendered: list[tuple[dict[str, Any], Any]] = []
    for p in panels:
        img = render_pdf_page(Path(p["pdf"]), int(p.get("page", 1)), dpi=dpi, clip_rel=p.get("clip_rel"))
        if img is None:
            # Create explicit missing-page placeholder so callers see gaps honestly
            img = Image.new("RGB", (600, 840), (248, 240, 240))
            d = ImageDraw.Draw(img)
            d.text((40, 400), f"Missing page {p.get('page', 1)}", fill=(160, 20, 20), font=_load_ui_font(26))
        rendered.append((p, img))

    pad = 28
    gap = 24
    top_banner_h = 84 if board_title else 16
    panel_hdr_h = 70

    # Normalize panel widths if heights differ slightly (keep aspect ratio)
    target_w = max(img.width for _, img in rendered)
    norm_panels: list[tuple[dict[str, Any], Any]] = []
    for meta, img in rendered:
        if img.width != target_w and meta.get("clip_rel") is None:
            new_h = int(round(img.height * (target_w / img.width)))
            img = img.resize((target_w, new_h), Image.Resampling.LANCZOS)
        norm_panels.append((meta, img))

    max_img_h = max(img.height for _, img in norm_panels)
    total_w = pad * 2 + sum(img.width for _, img in norm_panels) + gap * (len(norm_panels) - 1)
    total_h = top_banner_h + panel_hdr_h + max_img_h + pad

    canvas = Image.new("RGB", (total_w, total_h), (246, 247, 249))
    draw = ImageDraw.Draw(canvas)

    f_board = _load_ui_font(26)
    f_bsub = _load_ui_font(16)
    f_ptitle = _load_ui_font(20)
    f_psub = _load_ui_font(15)

    if board_title:
        draw.text((pad, 16), board_title, fill=(20, 24, 30), font=f_board)
        if board_subtitle:
            draw.text((pad, 52), board_subtitle, fill=(80, 88, 98), font=f_bsub)
        draw.line([(pad, top_banner_h - 6), (total_w - pad, top_banner_h - 6)], fill=(205, 210, 218), width=2)

    x = pad
    for meta, img in norm_panels:
        y_hdr = top_banner_h + 6
        draw.text((x, y_hdr), meta.get("title", ""), fill=(15, 20, 28), font=f_ptitle)
        draw.text((x, y_hdr + 28), meta.get("subtitle", ""), fill=(75, 82, 92), font=f_psub)
        y_img = top_banner_h + panel_hdr_h
        canvas.paste(img, (x, y_img))
        draw.rectangle([x - 1, y_img - 1, x + img.width, y_img + img.height], outline=(190, 196, 204), width=2)
        x += img.width + gap

    out_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(str(out_png), format="PNG")
    if out_pdf is not None:
        out_pdf.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(str(out_pdf), format="PDF", resolution=float(dpi))
    return out_png


def compose_multipage_pdf(png_paths: list[Path], out_pdf: Path, dpi: int = 160) -> Path:
    from PIL import Image  # type: ignore

    imgs = [Image.open(str(p)).convert("RGB") for p in png_paths if p.is_file()]
    if not imgs:
        raise ValueError("No PNG files to combine into PDF")
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    imgs[0].save(str(out_pdf), format="PDF", save_all=True, append_images=imgs[1:], resolution=float(dpi))
    return out_pdf


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render comparison PNG/PDF board from JSON spec.")
    parser.add_argument("spec_json", type=Path, help="JSON spec with board_title, board_subtitle, dpi, out_png, out_pdf, panels.")
    args = parser.parse_args(argv)
    spec = json.loads(args.spec_json.read_text(encoding="utf-8"))
    out_png = compose_side_by_side(
        spec["panels"],
        Path(spec["out_png"]),
        board_title=spec.get("board_title", ""),
        board_subtitle=spec.get("board_subtitle", ""),
        dpi=int(spec.get("dpi", 160)),
        out_pdf=Path(spec["out_pdf"]) if spec.get("out_pdf") else None,
    )
    print(f"[render_compare_boards] Wrote {out_png}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
