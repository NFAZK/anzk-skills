#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
render_svg_pdf.py — Render an HTML5 + inline SVG scientific architecture diagram to
100% pure-vector PDF (rasters == 0 verified via PyMuPDF) and 450-DPI PNG via Playwright Chromium.

Usage:
    python render_svg_pdf.py diagram.html --pdf fig1.pdf --png fig1.png --width 9.20in --height 4.24in
"""
import argparse
import re
import sys
from pathlib import Path

import pymupdf
from playwright.sync_api import sync_playwright

FORBIDDEN_IN_SVG = re.compile(r"<(span|div|p|br|b|i|u|sup|sub)\b", re.I)


def validate_svg_xml_safety(html_text: str) -> None:
    """Catch HTML tags accidentally placed inside <svg>...</svg>, which silently truncate SVG rendering."""
    for idx, m in enumerate(re.finditer(r"<svg\b[^>]*>(.*?)</svg>", html_text, flags=re.S | re.I), 1):
        svg_body = m.group(1)
        bad = FORBIDDEN_IN_SVG.search(svg_body)
        if bad:
            snippet = svg_body[max(0, bad.start() - 40): min(len(svg_body), bad.end() + 40)].replace("\n", " ")
            sys.exit(
                f"[FAIL] Illegal HTML tag <{bad.group(1)}> found inside <svg> block #{idx}!\n"
                f"       Context: ...{snippet}...\n"
                f"       Use pure SVG <tspan dy='...'> and Unicode combining marks (e.g. r&#772;) instead."
            )


def main() -> None:
    ap = argparse.ArgumentParser(description="Render HTML5+SVG diagram to pure-vector PDF + 450-DPI PNG.")
    ap.add_argument("html", help="Input HTML file containing inline <svg>.")
    ap.add_argument("--pdf", required=True, help="Output vector PDF path.")
    ap.add_argument("--png", help="Optional output high-DPI PNG path.")
    ap.add_argument("--width", default="9.20in", help="CSS/PDF page width (e.g. 9.20in).")
    ap.add_argument("--height", default="4.24in", help="CSS/PDF page height (e.g. 4.24in).")
    ap.add_argument("--dpi", type=int, default=450, help="PNG export DPI (default: 450).")
    ap.add_argument("--allow-rasters", action="store_true", help="Do not fail if raster xrefs exist in PDF.")
    args = ap.parse_args()

    html_path = Path(args.html).resolve()
    if not html_path.exists():
        sys.exit(f"[FAIL] Input HTML not found: {html_path}")

    html_text = html_path.read_text(encoding="utf-8")
    validate_svg_xml_safety(html_text)

    pdf_path = Path(args.pdf).resolve()
    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(html_path.as_uri(), wait_until="load")
        page.pdf(
            path=str(pdf_path),
            width=args.width,
            height=args.height,
            margin={"top": "0in", "right": "0in", "bottom": "0in", "left": "0in"},
            print_background=True,
            prefer_css_page_size=True,
        )
        browser.close()

    doc = pymupdf.open(str(pdf_path))
    n_rasters = sum(1 for x in range(1, doc.xref_length()) if doc.xref_get_key(x, "Subtype")[1] == "/Image")
    if args.png:
        png_path = Path(args.png).resolve()
        png_path.parent.mkdir(parents=True, exist_ok=True)
        doc[0].get_pixmap(dpi=args.dpi, alpha=False).save(str(png_path))
        print(f"[OK] PNG ({args.dpi} DPI): {png_path} ({png_path.stat().st_size:,} bytes)")
    doc.close()

    print(f"[OK] PDF: {pdf_path} ({pdf_path.stat().st_size:,} bytes, rasters={n_rasters})")
    if not args.allow_rasters and n_rasters != 0:
        sys.exit(f"[FAIL] Expected pure-vector PDF (rasters=0), but found {n_rasters} raster image objects.")


if __name__ == "__main__":
    main()
