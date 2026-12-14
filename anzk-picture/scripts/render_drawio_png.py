# -*- coding: utf-8 -*-
"""Render a .drawio XML file cleanly to 2.5D-elevated 450-DPI PNG with shadows, gradients, and vector icons."""

import argparse
import html
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_REG = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"


def parse_style(style_str: str) -> dict:
    d = {}
    for part in (style_str or "").split(";"):
        if "=" in part:
            k, v = part.split("=", 1)
            d[k.strip()] = v.strip()
        elif part.strip():
            d[part.strip()] = "1"
    return d


def hex_to_rgb(h: str, default=(255, 255, 255)):
    if not h or h == "none":
        return None
    h = h.lstrip("#")
    if len(h) == 6:
        return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))
    return default


def clean_html_text(val: str) -> str:
    if not val:
        return ""
    s = re.sub(r"<br\s*/?>", "\n", val, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    return html.unescape(s).strip()


def get_font(size_px: int, bold: bool = False):
    path = FONT_BOLD if bold and Path(FONT_BOLD).exists() else FONT_REG
    try:
        return ImageFont.truetype(path, max(10, int(size_px)))
    except Exception:
        return ImageFont.load_default()


def shift_rgb(rgb, delta):
    return tuple(max(0, min(255, c + delta)) for c in rgb)


def add_drop_shadow(base_img: Image.Image, bbox, rad: float, offset=(2, 4), blur=5, alpha=38, scale=3):
    x0, y0, x1, y1 = bbox
    ox, oy = offset[0] * scale, offset[1] * scale
    pad = int(blur * scale * 2.5)
    sw = int((x1 - x0) + pad * 2)
    sh = int((y1 - y0) + pad * 2)
    if sw <= 0 or sh <= 0:
        return
    sh_img = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh_img)
    if rad > 0:
        sd.rounded_rectangle([pad, pad, pad + (x1 - x0), pad + (y1 - y0)], radius=rad, fill=(15, 23, 42, alpha))
    else:
        sd.rectangle([pad, pad, pad + (x1 - x0), pad + (y1 - y0)], fill=(15, 23, 42, alpha))
    sh_img = sh_img.filter(ImageFilter.GaussianBlur(radius=blur * scale))
    base_img.alpha_composite(sh_img, (int(x0 + ox - pad), int(y0 + oy - pad)))


def draw_gradient_rounded_rect(base_img: Image.Image, bbox, rad: float, fill_rgb, stroke_rgb, lw: int,
                               grad_delta: int = 12, bevel_highlight: bool = True, scale: int = 3):
    x0, y0, x1, y1 = [int(round(v)) for v in bbox]
    w, h = max(1, x1 - x0), max(1, y1 - y0)
    card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    if rad > 0:
        md.rounded_rectangle([0, 0, w - 1, h - 1], radius=rad, fill=255)
    else:
        md.rectangle([0, 0, w - 1, h - 1], fill=255)

    # Vertical gradient fill
    grad = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    top_c = shift_rgb(fill_rgb, grad_delta)
    bot_c = shift_rgb(fill_rgb, -grad_delta // 2)
    for yy in range(h):
        t = yy / max(1, h - 1)
        rc = tuple(int(top_c[k] * (1 - t) + bot_c[k] * t) for k in range(3)) + (255,)
        gd.line([(0, yy), (w - 1, yy)], fill=rc)
    card.paste(grad, (0, 0), mask)

    # Subtle 2.5D top inner highlight + bottom rim
    cd = ImageDraw.Draw(card)
    if bevel_highlight and h > 8 * scale:
        hi_y = max(1, lw)
        cd.line([(int(rad), hi_y), (w - int(rad) - 1, hi_y)], fill=(255, 255, 255, 110), width=max(1, scale))
    if stroke_rgb:
        if rad > 0:
            cd.rounded_rectangle([0, 0, w - 1, h - 1], radius=rad, outline=stroke_rgb + (255,), width=lw)
        else:
            cd.rectangle([0, 0, w - 1, h - 1], outline=stroke_rgb + (255,), width=lw)

    base_img.alpha_composite(card, (x0, y0))


def draw_header_icon(base_img: Image.Image, kind: str, cx: float, cy: float, r: float, scale: int):
    size = int(math.ceil(r * 2.6))
    ico = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(ico)
    lc = size / 2.0
    d.ellipse([lc - r, lc - r, lc + r, lc + r], fill=(255, 255, 255, 48), outline=(255, 255, 255, 165), width=max(1, scale))
    lw = max(2, int(round(1.9 * scale)))
    ic = (255, 255, 255, 255)
    s = r * 0.54

    if kind == "database":
        d.ellipse([lc - s, lc - s * 0.85, lc + s, lc - s * 0.35], outline=ic, width=lw)
        d.arc([lc - s, lc - s * 0.25, lc + s, lc + s * 0.25], 0, 180, fill=ic, width=lw)
        d.arc([lc - s, lc + s * 0.30, lc + s, lc + s * 0.80], 0, 180, fill=ic, width=lw)
        d.line([(lc - s, lc - s * 0.60), (lc - s, lc + s * 0.55)], fill=ic, width=lw)
        d.line([(lc + s, lc - s * 0.60), (lc + s, lc + s * 0.55)], fill=ic, width=lw)
    elif kind == "sliders":
        for idx, kx in enumerate([-0.38, 0.38, -0.08]):
            yy = lc + (idx - 1) * s * 0.62
            d.line([(lc - s, yy), (lc + s, yy)], fill=ic, width=lw)
            kr = s * 0.24
            d.ellipse([lc + kx * s - kr, yy - kr, lc + kx * s + kr, yy + kr], fill=ic)
    elif kind == "layers":
        for idx, dy in enumerate([-0.46, 0.0, 0.46]):
            yy = lc + dy * s
            pts = [(lc, yy - s * 0.34), (lc + s * 0.95, yy), (lc, yy + s * 0.34), (lc - s * 0.95, yy)]
            if idx == 0:
                d.polygon(pts, fill=(255, 255, 255, 95))
                d.line(pts + [pts[0]], fill=ic, width=lw)
            else:
                d.line([pts[3], pts[2], pts[1]], fill=ic, width=lw)
    elif kind == "shield":
        pts = [
            (lc, lc - s * 0.92),
            (lc + s * 0.85, lc - s * 0.58),
            (lc + s * 0.72, lc + s * 0.28),
            (lc, lc + s * 0.95),
            (lc - s * 0.72, lc + s * 0.28),
            (lc - s * 0.85, lc - s * 0.58),
        ]
        d.line(pts + [pts[0]], fill=ic, width=lw)
        d.line([(lc - s * 0.35, lc + s * 0.02), (lc - s * 0.08, lc + s * 0.30), (lc + s * 0.42, lc - s * 0.26)], fill=ic, width=lw)
    elif kind == "chart":
        bw = s * 0.42
        for idx, bh in enumerate([0.48, 0.78, 1.08]):
            bx = lc + (idx - 1) * s * 0.65
            d.rectangle([bx - bw / 2, lc + s * 0.65 - bh * s * 1.1, bx + bw / 2, lc + s * 0.65], fill=ic)

    base_img.alpha_composite(ico, (int(round(cx - lc)), int(round(cy - lc))))


def draw_arrow_poly(draw, x, y, w, h, direction, fill, outline, width, scale=3):
    if direction == "west":
        head = min(w * 0.36, h * 0.48)
        dy = h * 0.22
        pts = [
            (x, y + h / 2),
            (x + head, y),
            (x + head, y + dy),
            (x + w, y + dy),
            (x + w, y + h - dy),
            (x + head, y + h - dy),
            (x + head, y + h),
        ]
    elif direction == "south":
        # Proper bold arrowhead even when shaft width w is narrow
        head = min(h * 0.46, max(10 * scale, w * 0.75))
        head_half_w = max(w * 0.5, 9 * scale)
        cx = x + w / 2
        dx = w * 0.26
        pts = [
            (cx, y + h),
            (cx + head_half_w, y + h - head),
            (x + w - dx, y + h - head),
            (x + w - dx, y),
            (x + dx, y),
            (x + dx, y + h - head),
            (cx - head_half_w, y + h - head),
        ]
    else:
        head = min(w * 0.36, h * 0.48)
        dy = h * 0.22
        pts = [
            (x + w, y + h / 2),
            (x + w - head, y),
            (x + w - head, y + dy),
            (x, y + dy),
            (x, y + h - dy),
            (x + w - head, y + h - dy),
            (x + w - head, y + h),
        ]
    draw.polygon(pts, fill=fill + (255,) if fill else None)
    if outline and width > 1:
        draw.line(pts + [pts[0]], fill=outline + (255,), width=width, joint="curve")


def draw_edge(draw, pts, stroke, width, start_arrow=False, end_arrow=True, scale=3):
    sc = stroke + (255,)
    for i in range(len(pts) - 1):
        draw.line([pts[i], pts[i + 1]], fill=sc, width=width)

    def arrow_head(p_from, p_to):
        dx, dy = p_to[0] - p_from[0], p_to[1] - p_from[1]
        ang = math.atan2(dy, dx)
        L = 8 * scale
        a1 = ang + math.pi * 0.82
        a2 = ang - math.pi * 0.82
        p1 = (p_to[0] + L * math.cos(a1), p_to[1] + L * math.sin(a1))
        p2 = (p_to[0] + L * math.cos(a2), p_to[1] + L * math.sin(a2))
        draw.polygon([p_to, p1, p2], fill=sc)

    if end_arrow and len(pts) >= 2:
        arrow_head(pts[-2], pts[-1])
    if start_arrow and len(pts) >= 2:
        arrow_head(pts[1], pts[0])


def detect_header_icon(txt: str) -> str:
    if "输入数据" in txt:
        return "database"
    if "第一层" in txt:
        return "sliders"
    if "第二层" in txt:
        return "layers"
    if "第三层" in txt:
        return "shield"
    if "多维评测" in txt:
        return "chart"
    return ""


def render(drawio_path: Path, out_png: Path, scale: int = 3):
    tree = ET.parse(str(drawio_path))
    root = tree.getroot()
    mgm = root.find(".//mxGraphModel")
    pw = int(float(mgm.attrib.get("pageWidth", "1000")))
    ph = int(float(mgm.attrib.get("pageHeight", "1250")))

    cells = root.findall(".//mxCell")
    vertices = {}
    edges = []

    for c in cells:
        cid = c.attrib.get("id", "")
        if cid in ("0", "1"):
            continue
        if c.attrib.get("vertex") == "1":
            g = c.find("mxGeometry")
            if g is None:
                continue
            x = float(g.attrib.get("x", 0))
            y = float(g.attrib.get("y", 0))
            w = float(g.attrib.get("width", 0))
            h = float(g.attrib.get("height", 0))
            vertices[cid] = (x, y, w, h, c.attrib.get("value", ""), parse_style(c.attrib.get("style", "")))
        elif c.attrib.get("edge") == "1":
            edges.append(c)

    max_x = max((v[0] + v[2] for v in vertices.values()), default=pw)
    max_y = max((v[1] + v[3] for v in vertices.values()), default=ph)
    W = int((max(pw, max_x) + 24) * scale)
    H = int((max(ph, max_y) + 24) * scale)
    ox, oy = 12 * scale, 12 * scale

    img = Image.new("RGBA", (W, H), (255, 255, 255, 255))

    for cid, (x, y, w, h, val, st) in vertices.items():
        sx, sy, sw, sh = ox + x * scale, oy + y * scale, w * scale, h * scale
        fill = hex_to_rgb(st.get("fillColor", "#ffffff"), (255, 255, 255))
        stroke = hex_to_rgb(st.get("strokeColor", "#000000"), (0, 0, 0))
        if st.get("strokeColor") == "none":
            stroke = None
        lw = max(1, int(float(st.get("strokeWidth", 1)) * scale))
        shape = st.get("shape", "")
        txt = clean_html_text(val)
        icon_kind = detect_header_icon(txt)

        if shape == "mxgraph.arrows2.arrow":
            draw = ImageDraw.Draw(img)
            if st.get("direction", "east") == "west" and fill:
                add_drop_shadow(img, [sx, sy, sx + sw, sy + sh], 4 * scale, offset=(2, 3), blur=4, alpha=26, scale=scale)
                draw = ImageDraw.Draw(img)
            draw_arrow_poly(draw, sx, sy, sw, sh, st.get("direction", "east"), fill, stroke, lw, scale=scale)
        elif "rhombus" in st:
            add_drop_shadow(img, [sx + sw * 0.15, sy + sh * 0.15, sx + sw * 0.85, sy + sh * 0.85], 4 * scale, offset=(2, 3), blur=4, alpha=24, scale=scale)
            draw = ImageDraw.Draw(img)
            pts = [(sx + sw / 2, sy), (sx + sw, sy + sh / 2), (sx + sw / 2, sy + sh), (sx, sy + sh / 2)]
            draw.polygon(pts, fill=fill + (255,) if fill else None)
            if stroke:
                draw.line(pts + [pts[0]], fill=stroke + (255,), width=lw)
        else:
            rad = 7 * scale if st.get("rounded") == "1" else 0
            if fill is None:
                if stroke:
                    d2 = ImageDraw.Draw(img)
                    if rad > 0:
                        d2.rounded_rectangle([sx, sy, sx + sw, sy + sh], radius=rad, outline=stroke + (255,), width=lw)
                    else:
                        d2.rectangle([sx, sy, sx + sw, sy + sh], outline=stroke + (255,), width=lw)
            else:
                # Soft 2.5D shadow on outer blocks, stage pills, headers, and cards
                is_outer = (w >= 400 and h >= 140)
                is_hdr = (w >= 300 and h <= 44 and sum(fill) < 480)
                if is_outer:
                    add_drop_shadow(img, [sx, sy, sx + sw, sy + sh], rad, offset=(2, 5), blur=7, alpha=32, scale=scale)
                    draw_gradient_rounded_rect(img, [sx, sy, sx + sw, sy + sh], rad, fill, stroke, lw, grad_delta=4, bevel_highlight=True, scale=scale)
                elif is_hdr:
                    add_drop_shadow(img, [sx, sy, sx + sw, sy + sh], rad, offset=(1, 3), blur=4, alpha=38, scale=scale)
                    draw_gradient_rounded_rect(img, [sx, sy, sx + sw, sy + sh], rad, fill, stroke, lw, grad_delta=18, bevel_highlight=True, scale=scale)
                else:
                    add_drop_shadow(img, [sx, sy, sx + sw, sy + sh], rad, offset=(1, 2.5), blur=3, alpha=22, scale=scale)
                    draw_gradient_rounded_rect(img, [sx, sy, sx + sw, sy + sh], rad, fill, stroke, lw, grad_delta=7, bevel_highlight=True, scale=scale)

        if icon_kind:
            ir = min(sh * 0.34, 13 * scale)
            icx = sx + 22 * scale
            icy = sy + sh / 2
            draw_header_icon(img, icon_kind, icx, icy, ir, scale)
        draw = ImageDraw.Draw(img)

        if txt:
            fsize = float(st.get("fontSize", 12)) * scale
            bold = st.get("fontStyle", "0") == "1"
            fcolor = hex_to_rgb(st.get("fontColor", "#1f2937"), (31, 41, 55))
            font = get_font(fsize, bold)
            lines = txt.split("\n")
            line_hs = []
            for ln in lines:
                bb = draw.textbbox((0, 0), ln, font=font)
                line_hs.append(bb[3] - bb[1])
            gap = 3 * scale
            total_h = sum(line_hs) + gap * max(0, len(lines) - 1)
            cy = sy + (sh - total_h) / 2
            x_shift = (10 * scale) if icon_kind else 0
            for ln, lh in zip(lines, line_hs):
                bb = draw.textbbox((0, 0), ln, font=font)
                lw_px = bb[2] - bb[0]
                cx = sx + (sw - lw_px) / 2 + x_shift
                draw.text((cx, cy - bb[1]), ln, fill=fcolor + (255,), font=font)
                cy += lh + gap

    draw = ImageDraw.Draw(img)
    for c in edges:
        st = parse_style(c.attrib.get("style", ""))
        stroke = hex_to_rgb(st.get("strokeColor", "#334155"), (51, 65, 85))
        lw = max(1, int(float(st.get("strokeWidth", 1.5)) * scale))
        src_id = c.attrib.get("source")
        tgt_id = c.attrib.get("target")
        g = c.find("mxGeometry")
        pts = []
        if src_id in vertices and tgt_id in vertices:
            sx0, sy0, sw0, sh0 = vertices[src_id][:4]
            tx0, ty0, tw0, th0 = vertices[tgt_id][:4]
            ex = float(st.get("exitX", 0.5))
            ey = float(st.get("exitY", 0.5))
            nx = float(st.get("entryX", 0.5))
            ny = float(st.get("entryY", 0.5))
            p_start = (ox + (sx0 + sw0 * ex) * scale, oy + (sy0 + sh0 * ey) * scale)
            p_end = (ox + (tx0 + tw0 * nx) * scale, oy + (ty0 + th0 * ny) * scale)
            pts = [p_start]
            arr = g.find("Array") if g is not None else None
            if arr is not None:
                for mp in arr.findall("mxPoint"):
                    pts.append((ox + float(mp.attrib["x"]) * scale, oy + float(mp.attrib["y"]) * scale))
            pts.append(p_end)
        elif g is not None:
            sp = g.find("mxPoint[@as='sourcePoint']")
            tp = g.find("mxPoint[@as='targetPoint']")
            if sp is not None and tp is not None:
                pts = [(ox + float(sp.attrib["x"]) * scale, oy + float(sp.attrib["y"]) * scale)]
                arr = g.find("Array")
                if arr is not None:
                    for mp in arr.findall("mxPoint"):
                        pts.append((ox + float(mp.attrib["x"]) * scale, oy + float(mp.attrib["y"]) * scale))
                pts.append((ox + float(tp.attrib["x"]) * scale, oy + float(tp.attrib["y"]) * scale))

        if len(pts) >= 2:
            sa = st.get("startArrow", "none") != "none"
            ea = st.get("endArrow", "classic") != "none"
            draw_edge(draw, pts, stroke, lw, start_arrow=sa, end_arrow=ea, scale=scale)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(str(out_png), dpi=(450, 450))
    print(f"RENDERED_25D_PNG: {out_png} ({W}x{H}, 450 DPI)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("drawio")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--scale", type=int, default=3)
    args = ap.parse_args()
    render(Path(args.drawio), Path(args.out), args.scale)


if __name__ == "__main__":
    main()
