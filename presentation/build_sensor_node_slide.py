#!/usr/bin/env python3
"""Build gas sensing node + monitoring dashboard slide (CO, CH4, CO2, O2)."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont
from pptx import Presentation
from pptx.util import Emu, Inches

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
ARTIFACTS = Path("/opt/cursor/artifacts")
SRC_BG = ASSETS / "mine_tunnel_bg.png"
if not SRC_BG.exists():
    SRC_BG = Path("/opt/cursor/artifacts/assets/mine_tunnel_bg.png")

W, H = 1920, 1080
FONT_DIR = ROOT / "assets" / "fonts"


def _font(name: str) -> Path:
    preferred = FONT_DIR / name
    if preferred.exists():
        return preferred
    alt = Path("/tmp") / name
    if alt.exists():
        return alt
    raise FileNotFoundError(name)


FONT_TITLE = _font("Oswald-Bold.ttf")
FONT_BODY = _font("Barlow-Regular.ttf")
FONT_BODY_SB = _font("Barlow-SemiBold.ttf")
FONT_BODY_B = _font("Barlow-Bold.ttf")

AMBER = (242, 169, 59)
AMBER_SOFT = (255, 206, 120)
CREAM = (245, 240, 232)
MUTED = (170, 164, 154)
DIM = (110, 104, 96)
PANEL = (14, 12, 11)
PANEL_SOFT = (26, 22, 19)
SCREEN = (10, 14, 18)
LINE = (90, 82, 70)
CHIP = (18, 18, 20)
PIN = (190, 175, 140)
DANGER = (220, 78, 54)
TEAL = (72, 178, 168)
BLUE = (90, 150, 210)
GREEN = (110, 190, 120)

GASES = [
    {"base": "CO", "sub": "", "name": "Carbon monoxide", "color": DANGER, "value": "15", "unit": "ppm", "status": "watch"},
    {"base": "CH", "sub": "4", "name": "Methane", "color": TEAL, "value": "2.15", "unit": "%", "status": "critical"},
    {"base": "CO", "sub": "2", "name": "Carbon dioxide", "color": BLUE, "value": "0.40", "unit": "%", "status": "ok"},
    {"base": "O", "sub": "2", "name": "Oxygen", "color": GREEN, "value": "19.8", "unit": "%", "status": "ok"},
]


def load_font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size=size)


def draw_chem(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    base: str,
    sub: str,
    font_main: ImageFont.FreeTypeFont,
    font_sub: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    anchor: str = "lt",
) -> int:
    main_w = int(draw.textlength(base, font=font_main))
    sub_w = int(draw.textlength(sub, font=font_sub)) if sub else 0
    total_w = main_w + (sub_w + 1 if sub else 0)
    total_h = font_main.size

    if "m" in anchor:
        x -= total_w // 2
    if anchor.endswith("m") or anchor == "mm":
        y -= total_h // 2

    draw.text((x, y), base, font=font_main, fill=fill)
    if sub:
        draw.text(
            (x + main_w + 1, y + font_main.size - font_sub.size + 2),
            sub,
            font=font_sub,
            fill=fill,
        )
    return total_w


def prepare_background() -> Image.Image:
    bg = Image.open(SRC_BG).convert("RGB")
    scale = max(W / bg.width, H / bg.height)
    nw, nh = int(bg.width * scale), int(bg.height * scale)
    bg = bg.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - W) // 2
    top = (nh - H) // 2
    bg = bg.crop((left, top, left + W, top + H))

    bg = ImageEnhance.Brightness(bg).enhance(0.38)
    bg = ImageEnhance.Contrast(bg).enhance(1.15)
    bg = ImageEnhance.Color(bg).enhance(0.7)

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rectangle((0, 0, W, H), fill=(6, 5, 4, 130))

    for y in range(0, 220):
        alpha = int(160 * (1 - y / 220) ** 0.75)
        od.line([(0, y), (W, y)], fill=(5, 4, 3, alpha))
    for y in range(H - 140, H):
        t = (y - (H - 140)) / 140
        od.line([(0, y), (W, y)], fill=(5, 4, 3, int(180 * t)))

    return Image.alpha_composite(bg.convert("RGBA"), overlay)


def draw_arrow(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: tuple[int, int, int] = AMBER,
    width: int = 3,
) -> None:
    draw.line((x0, y0, x1, y1), fill=color, width=width)
    draw.polygon([(x1, y1), (x1 - 12, y1 - 7), (x1 - 12, y1 + 7)], fill=color)


def draw_gas_canister(
    layer: Image.Image,
    cx: int,
    cy: int,
    gas: dict,
    font_chem: ImageFont.FreeTypeFont,
    font_chem_sub: ImageFont.FreeTypeFont,
    scale: float = 1.0,
) -> None:
    d = ImageDraw.Draw(layer)
    w, h = int(54 * scale), int(108 * scale)
    x0, y0 = cx - w // 2, cy - h // 2
    color = gas["color"]

    d.rounded_rectangle(
        (x0, y0 + 18, x0 + w, y0 + h),
        radius=10,
        fill=(*PANEL_SOFT, 245),
        outline=(*color, 220),
        width=2,
    )
    d.rounded_rectangle((x0 + 10, y0, x0 + w - 10, y0 + 26), radius=6, fill=(*color, 230))
    d.rounded_rectangle(
        (x0 + 12, y0 + 40, x0 + w - 12, y0 + 74),
        radius=4,
        fill=(38, 36, 32, 235),
        outline=(*LINE, 150),
        width=1,
    )
    for i in range(3):
        yy = y0 + 46 + i * 8
        d.line((x0 + 16, yy, x0 + w - 16, yy), fill=(*LINE, 140), width=1)

    draw_chem(d, cx, y0 + h + 8, gas["base"], gas["sub"], font_chem, font_chem_sub, CREAM, anchor="mt")


def draw_tia_block(layer: Image.Image, cx: int, cy: int, font_small: ImageFont.FreeTypeFont) -> None:
    d = ImageDraw.Draw(layer)
    w, h = 118, 70
    x0, y0 = cx - w // 2, cy - h // 2
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=8, fill=(*PANEL_SOFT, 230), outline=(*LINE, 160), width=1)
    # Op-amp triangle
    tri = [(x0 + 28, y0 + 18), (x0 + 28, y0 + 52), (x0 + 62, y0 + 35)]
    d.polygon(tri, outline=AMBER, fill=(40, 32, 18, 200))
    # Sine wave
    pts = []
    for i in range(28):
        sx = x0 + 70 + i
        sy = y0 + 35 + int(10 * math.sin(i / 4.0))
        pts.append((sx, sy))
    if len(pts) > 1:
        d.line(pts, fill=TEAL, width=2)
    d.text((cx, y0 + h - 12), "TIA", font=font_small, fill=MUTED, anchor="mm")


def draw_mcu_chip(
    layer: Image.Image,
    cx: int,
    cy: int,
    font_chip: ImageFont.FreeTypeFont,
    font_small: ImageFont.FreeTypeFont,
) -> None:
    d = ImageDraw.Draw(layer)
    bw, bh = 300, 210
    x0, y0 = cx - bw // 2, cy - bh // 2

    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=14, fill=(*PANEL, 245), outline=(*AMBER, 190), width=2)

    # PCB traces
    for i in range(4):
        yy = y0 + 42 + i * 20
        d.line((x0 + 18, yy, x0 + 58, yy), fill=(*LINE, 110), width=2)
        d.line((x0 + bw - 58, yy, x0 + bw - 18, yy), fill=(*LINE, 110), width=2)

    cw, ch = 160, 118
    cx0, cy0 = cx - cw // 2, cy - ch // 2 - 6
    d.rounded_rectangle((cx0, cy0, cx0 + cw, cy0 + ch), radius=9, fill=CHIP, outline=(65, 65, 70), width=2)

    for i in range(6):
        py = cy0 + 14 + i * 16
        d.rectangle((cx0 - 16, py, cx0, py + 9), fill=PIN)
        d.rectangle((cx0 + cw, py, cx0 + cw + 16, py + 9), fill=PIN)

    d.text((cx, cy0 + ch // 2 - 10), "ESP32", font=font_chip, fill=CREAM, anchor="mm")
    d.text((cx, cy0 + ch // 2 + 20), "MCU + ADC", font=font_small, fill=MUTED, anchor="mm")

    ax, ay = x0 + bw - 38, y0 + 32
    d.arc((ax - 10, ay - 10, ax + 10, ay + 10), 200, 340, fill=AMBER, width=2)
    d.arc((ax - 18, ay - 18, ax + 18, ay + 18), 200, 340, fill=AMBER, width=2)
    d.ellipse((ax - 3, ay - 3, ax + 3, ay + 3), fill=AMBER)

    d.text((cx, y0 + bh - 22), "SENSOR NODE", font=font_small, fill=AMBER_SOFT, anchor="mm")


def draw_gauge(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    radius: int,
    pct: float,
    font_big: ImageFont.FreeTypeFont,
    font_small: ImageFont.FreeTypeFont,
) -> None:
    """Semi-circle risk gauge."""
    # Track
    bbox = (cx - radius, cy - radius, cx + radius, cy + radius)
    draw.arc(bbox, 180, 360, fill=(50, 46, 40), width=14)

    # Color segments: green → amber → red
    draw.arc(bbox, 180, 230, fill=GREEN, width=14)
    draw.arc(bbox, 230, 300, fill=AMBER, width=14)
    draw.arc(bbox, 300, 360, fill=DANGER, width=14)

    # Needle
    angle = math.radians(180 + 180 * min(max(pct, 0), 1))
    nx = cx + int((radius - 18) * math.cos(angle))
    ny = cy + int((radius - 18) * math.sin(angle))
    draw.line((cx, cy, nx, ny), fill=CREAM, width=3)
    draw.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=AMBER)

    draw.text((cx, cy - 28), f"{int(pct * 100)}%", font=font_big, fill=DANGER, anchor="mm")
    draw.text((cx, cy + 8), "CRITICAL", font=font_small, fill=AMBER_SOFT, anchor="mm")
    draw.text((cx, cy + 28), "EXPLOSION RISK", font=font_small, fill=MUTED, anchor="mm")


def draw_trend(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    font_small: ImageFont.FreeTypeFont,
) -> None:
    x0, y0, x1, y1 = box
    draw.rounded_rectangle((x0, y0, x1, y1), radius=8, fill=(8, 12, 16, 220), outline=(*LINE, 100), width=1)
    draw.text((x0 + 12, y0 + 8), "TREND  ·  LAST 24 HRS", font=font_small, fill=DIM)

    # Grid lines
    for i in range(1, 4):
        gy = y0 + 28 + i * ((y1 - y0 - 40) // 4)
        draw.line((x0 + 12, gy, x1 - 12, gy), fill=(40, 45, 50), width=1)

    # Rising CH4 trend (critical path)
    pts = []
    n = 24
    for i in range(n):
        t = i / (n - 1)
        px = x0 + 16 + int(t * (x1 - x0 - 32))
        # Slow rise then spike
        base = 0.25 + 0.35 * t + 0.25 * (t**3)
        py = y1 - 16 - int(base * (y1 - y0 - 50))
        pts.append((px, py))
    draw.line(pts, fill=DANGER, width=2)

    # O2 gentle decline
    pts2 = []
    for i in range(n):
        t = i / (n - 1)
        px = x0 + 16 + int(t * (x1 - x0 - 32))
        base = 0.7 - 0.15 * t
        py = y1 - 16 - int(base * (y1 - y0 - 50))
        pts2.append((px, py))
    draw.line(pts2, fill=GREEN, width=2)

    draw.text((x1 - 14, y0 + 8), "CH₄ ↑  O₂ ↓", font=font_small, fill=MUTED, anchor="ra")


def draw_dashboard(
    layer: Image.Image,
    box: tuple[int, int, int, int],
    fonts: dict,
) -> None:
    """Central operations monitor — 4 gases only."""
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = box

    # Bezel / monitor frame
    d.rounded_rectangle((x0, y0, x1, y1), radius=18, fill=(22, 20, 18, 245), outline=(70, 64, 56), width=3)
    d.rounded_rectangle((x0 + 14, y0 + 14, x1 - 14, y1 - 14), radius=12, fill=(*SCREEN, 255), outline=(40, 50, 60), width=1)

    # Top bar
    d.rectangle((x0 + 14, y0 + 14, x1 - 14, y0 + 52), fill=(16, 22, 28, 255))
    d.text(((x0 + x1) // 2, y0 + 33), "CENTRAL OPERATIONS CENTER", font=fonts["bar"], fill=AMBER, anchor="mm")
    # Live dot
    d.ellipse((x0 + 28, y0 + 26, x0 + 40, y0 + 38), fill=DANGER)
    d.text((x0 + 48, y0 + 33), "LIVE", font=fonts["tiny"], fill=DANGER, anchor="lm")

    # 2×2 gas tiles
    pad = 28
    inner_l, inner_t = x0 + pad, y0 + 68
    inner_r, inner_b = x1 - pad, y0 + 340
    gap = 14
    tw = (inner_r - inner_l - gap) // 2
    th = (inner_b - inner_t - gap) // 2

    status_color = {"ok": GREEN, "watch": AMBER, "critical": DANGER}

    for i, gas in enumerate(GASES):
        col, row = i % 2, i // 2
        tx = inner_l + col * (tw + gap)
        ty = inner_t + row * (th + gap)
        sc = status_color[gas["status"]]

        d.rounded_rectangle((tx, ty, tx + tw, ty + th), radius=10, fill=(18, 24, 30), outline=(*gas["color"], 140), width=1)
        d.rectangle((tx, ty, tx + 5, ty + th), fill=(*gas["color"], 230))

        draw_chem(d, tx + 16, ty + 12, gas["base"], gas["sub"], fonts["tile"], fonts["tile_sub"], CREAM)
        d.text((tx + tw - 14, ty + 18), gas["status"].upper(), font=fonts["tiny"], fill=sc, anchor="ra")

        d.text((tx + 16, ty + 52), gas["value"], font=fonts["value"], fill=gas["color"])
        vw = int(d.textlength(gas["value"], font=fonts["value"]))
        d.text((tx + 16 + vw + 8, ty + 64), gas["unit"], font=fonts["unit"], fill=MUTED)

    # Bottom row: gauge + trend
    bot_y = inner_b + 18
    gauge_cx = x0 + 150
    gauge_cy = bot_y + 95
    draw_gauge(d, gauge_cx, gauge_cy, 78, 0.82, fonts["gauge"], fonts["tiny"])

    trend_box = (x0 + 260, bot_y, x1 - pad, y1 - 28)
    draw_trend(d, trend_box, fonts["tiny"])


def build_slide_image() -> Image.Image:
    canvas = prepare_background()
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)

    font_eyebrow = load_font(FONT_BODY_SB, 18)
    font_title = load_font(FONT_TITLE, 40)
    font_step = load_font(FONT_BODY_B, 15)
    font_chem = load_font(FONT_BODY_B, 18)
    font_chem_sub = load_font(FONT_BODY_B, 11)
    font_chip = load_font(FONT_BODY_B, 28)
    font_small = load_font(FONT_BODY_SB, 13)
    font_label = load_font(FONT_BODY, 14)

    fonts_dash = {
        "bar": load_font(FONT_BODY_B, 15),
        "tiny": load_font(FONT_BODY_SB, 12),
        "tile": load_font(FONT_BODY_B, 22),
        "tile_sub": load_font(FONT_BODY_B, 13),
        "value": load_font(FONT_BODY_B, 32),
        "unit": load_font(FONT_BODY, 14),
        "gauge": load_font(FONT_BODY_B, 26),
    }

    # Header
    draw.text((72, 36), "EARLY WARNING SYSTEM", font=font_eyebrow, fill=AMBER)
    draw.rounded_rectangle((72, 62, 156, 66), radius=2, fill=AMBER)
    draw.text((72, 78), "Spontaneous Coal Heating — Gas Monitor", font=font_title, fill=CREAM)

    # ── LEFT: technical node assembly ──
    left_box = (56, 200, 900, 1020)
    draw.rounded_rectangle(left_box, radius=20, fill=(*PANEL, 190), outline=(*LINE, 100), width=1)

    # Sensors cluster
    draw.text((200, 230), "GAS SENSORS", font=font_step, fill=TEAL, anchor="mm")
    sensor_positions = [(130, 360), (270, 360), (130, 540), (270, 540)]
    for gas, (gx, gy) in zip(GASES, sensor_positions):
        draw_gas_canister(layer, gx, gy, gas, font_chem, font_chem_sub, scale=1.05)

    # Signal path: sensors → TIA → MCU
    draw_arrow(draw, 320, 360, 400, 360, AMBER, 2)
    draw_arrow(draw, 320, 540, 400, 450, AMBER, 2)
    draw.text((360, 320), "analog", font=font_label, fill=DIM, anchor="mm")

    draw_tia_block(layer, 470, 400, font_small)
    draw_arrow(draw, 530, 400, 600, 460, AMBER, 2)

    # ESP32 node (technical centerpiece)
    draw.text((740, 230), "NODE", font=font_step, fill=AMBER, anchor="mm")
    draw_mcu_chip(layer, 740, 470, font_chip, font_small)

    # Power rails
    draw.line((620, 640, 860, 640), fill=DANGER, width=2)
    draw.line((620, 656, 860, 656), fill=(80, 80, 90), width=2)
    draw.text((640, 624), "5V", font=font_label, fill=DANGER, anchor="lm")
    draw.text((640, 668), "GND", font=font_label, fill=DIM, anchor="lm")

    # Wireless out
    draw.text((740, 720), "processed data", font=font_label, fill=MUTED, anchor="mm")
    # Antenna waves
    for r in (18, 30, 42):
        draw.arc((740 - r, 740 - r, 740 + r, 740 + r), 240, 300, fill=AMBER, width=2)

    # Flow caption under node panel
    draw.text(
        ((left_box[0] + left_box[2]) // 2, 980),
        "Sense  →  Amplify  →  Digitize  →  Transmit",
        font=load_font(FONT_BODY_SB, 16),
        fill=MUTED,
        anchor="mm",
    )

    # ── Arrow to dashboard ──
    draw_arrow(draw, 920, 500, 1020, 500, AMBER, 4)
    draw.text((970, 470), "wireless", font=font_label, fill=AMBER_SOFT, anchor="mm")

    # ── RIGHT: monitoring dashboard ──
    draw_dashboard(layer, (1040, 200, 1860, 1020), fonts_dash)

    canvas = Image.alpha_composite(canvas, layer)
    return canvas.convert("RGB")


def save_pptx(slide_png: Path, out_pptx: Path) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    slide.shapes.add_picture(str(slide_png), Emu(0), Emu(0), width=prs.slide_width, height=prs.slide_height)
    prs.save(str(out_pptx))


def main() -> None:
    ARTIFACTS.mkdir(parents=True, exist_ok=True)

    slide = build_slide_image()
    repo_png = ROOT / "sensor_node_slide.png"
    repo_pptx = ROOT / "Gas_Sensing_Node_Slide.pptx"
    preview = ARTIFACTS / "sensor_node_slide_preview.png"
    pptx_preview = ARTIFACTS / "Gas_Sensing_Node_Slide.pptx"

    slide.save(repo_png, quality=95)
    slide.save(preview, quality=95)
    save_pptx(repo_png, repo_pptx)
    save_pptx(repo_png, pptx_preview)
    print(f"Wrote {repo_pptx}")
    print(f"Wrote {preview}")


if __name__ == "__main__":
    main()
