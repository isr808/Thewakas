#!/usr/bin/env python3
"""Build a spacious sensor-node slide: CO, CH4, CO2, O2 only."""

from __future__ import annotations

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
PANEL = (16, 14, 12)
PANEL_SOFT = (28, 24, 20)
LINE = (90, 82, 70)
CHIP = (22, 22, 24)
PIN = (180, 170, 140)

GASES = [
    {"base": "CO", "sub": "", "name": "Carbon monoxide", "color": (220, 78, 54), "value": "15 ppm"},
    {"base": "CH", "sub": "4", "name": "Methane", "color": (72, 178, 168), "value": "2.15 %"},
    {"base": "CO", "sub": "2", "name": "Carbon dioxide", "color": (90, 150, 210), "value": "0.4 %"},
    {"base": "O", "sub": "2", "name": "Oxygen", "color": (110, 190, 120), "value": "19.8 %"},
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
) -> tuple[int, int]:
    main_w = int(draw.textlength(base, font=font_main))
    sub_w = int(draw.textlength(sub, font=font_sub)) if sub else 0
    total_w = main_w + (sub_w + 1 if sub else 0)
    total_h = font_main.size

    if "m" in anchor:
        x = x - total_w // 2
    if anchor.endswith("m") or anchor == "mm":
        y = y - total_h // 2

    draw.text((x, y), base, font=font_main, fill=fill)
    if sub:
        draw.text(
            (x + main_w + 1, y + font_main.size - font_sub.size + 2),
            sub,
            font=font_sub,
            fill=fill,
        )
    return total_w, total_h


def prepare_background() -> Image.Image:
    bg = Image.open(SRC_BG).convert("RGB")
    scale = max(W / bg.width, H / bg.height)
    nw, nh = int(bg.width * scale), int(bg.height * scale)
    bg = bg.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - W) // 2
    top = (nh - H) // 2
    bg = bg.crop((left, top, left + W, top + H))

    bg = ImageEnhance.Brightness(bg).enhance(0.40)
    bg = ImageEnhance.Contrast(bg).enhance(1.12)
    bg = ImageEnhance.Color(bg).enhance(0.72)

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rectangle((0, 0, W, H), fill=(8, 6, 5, 120))

    for y in range(0, 200):
        alpha = int(150 * (1 - y / 200) ** 0.8)
        od.line([(0, y), (W, y)], fill=(6, 5, 4, alpha))

    for y in range(H - 120, H):
        t = (y - (H - 120)) / 120
        od.line([(0, y), (W, y)], fill=(6, 5, 4, int(170 * t)))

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
    draw.polygon([(x1, y1), (x1 - 14, y1 - 8), (x1 - 14, y1 + 8)], fill=color)


def draw_gas_canister(
    layer: Image.Image,
    cx: int,
    cy: int,
    gas: dict,
    font_chem: ImageFont.FreeTypeFont,
    font_chem_sub: ImageFont.FreeTypeFont,
) -> None:
    d = ImageDraw.Draw(layer)
    w, h = 64, 124
    x0, y0 = cx - w // 2, cy - h // 2
    color = gas["color"]

    d.rounded_rectangle(
        (x0, y0 + 20, x0 + w, y0 + h),
        radius=12,
        fill=(*PANEL_SOFT, 240),
        outline=(*color, 210),
        width=2,
    )
    d.rounded_rectangle((x0 + 12, y0, x0 + w - 12, y0 + 30), radius=7, fill=(*color, 220))
    d.rounded_rectangle(
        (x0 + 14, y0 + 46, x0 + w - 14, y0 + 86),
        radius=5,
        fill=(40, 38, 34, 230),
        outline=(*LINE, 160),
        width=1,
    )
    for i in range(4):
        yy = y0 + 52 + i * 8
        d.line((x0 + 18, yy, x0 + w - 18, yy), fill=(*LINE, 150), width=1)

    draw_chem(d, cx, y0 + h + 12, gas["base"], gas["sub"], font_chem, font_chem_sub, CREAM, anchor="mt")


def draw_mcu_chip(
    layer: Image.Image,
    cx: int,
    cy: int,
    font_chip: ImageFont.FreeTypeFont,
    font_small: ImageFont.FreeTypeFont,
) -> None:
    d = ImageDraw.Draw(layer)
    bw, bh = 340, 260
    x0, y0 = cx - bw // 2, cy - bh // 2

    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=16, fill=(*PANEL, 240), outline=(*AMBER, 180), width=2)

    # PCB traces hint
    for i in range(3):
        yy = y0 + 50 + i * 22
        d.line((x0 + 24, yy, x0 + 70, yy), fill=(*LINE, 100), width=2)
        d.line((x0 + bw - 70, yy, x0 + bw - 24, yy), fill=(*LINE, 100), width=2)

    cw, ch = 180, 130
    cx0, cy0 = cx - cw // 2, cy - ch // 2 - 10
    d.rounded_rectangle((cx0, cy0, cx0 + cw, cy0 + ch), radius=10, fill=CHIP, outline=(70, 70, 75), width=2)

    for i in range(7):
        py = cy0 + 14 + i * 15
        d.rectangle((cx0 - 18, py, cx0, py + 9), fill=PIN)
        d.rectangle((cx0 + cw, py, cx0 + cw + 18, py + 9), fill=PIN)

    d.text((cx, cy0 + ch // 2 - 10), "ESP32", font=font_chip, fill=CREAM, anchor="mm")
    d.text((cx, cy0 + ch // 2 + 22), "MCU + ADC", font=font_small, fill=MUTED, anchor="mm")

    ax, ay = x0 + bw - 42, y0 + 36
    d.arc((ax - 12, ay - 12, ax + 12, ay + 12), 200, 340, fill=AMBER, width=2)
    d.arc((ax - 20, ay - 20, ax + 20, ay + 20), 200, 340, fill=AMBER, width=2)
    d.ellipse((ax - 3, ay - 3, ax + 3, ay + 3), fill=AMBER)

    d.text((cx, y0 + bh - 28), "SENSOR NODE", font=font_small, fill=AMBER_SOFT, anchor="mm")


def build_slide_image() -> Image.Image:
    canvas = prepare_background()
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)

    font_eyebrow = load_font(FONT_BODY_SB, 20)
    font_title = load_font(FONT_TITLE, 46)
    font_step = load_font(FONT_BODY_B, 17)
    font_chem = load_font(FONT_BODY_B, 24)
    font_chem_sub = load_font(FONT_BODY_B, 14)
    font_chip = load_font(FONT_BODY_B, 34)
    font_small = load_font(FONT_BODY_SB, 16)
    font_readout = load_font(FONT_BODY_B, 28)
    font_readout_sub = load_font(FONT_BODY_B, 16)
    font_label = load_font(FONT_BODY, 15)

    # Minimal header
    draw.text((100, 44), "EARLY WARNING SYSTEM", font=font_eyebrow, fill=AMBER)
    draw.rounded_rectangle((100, 74, 190, 79), radius=2, fill=AMBER)
    draw.text((100, 96), "Gas Sensing Node", font=font_title, fill=CREAM)

    y_mid = 560
    col1_x, col2_x, col3_x = 300, 960, 1620

    # ── 1. Gas sensors ──
    box1 = (110, 250, 500, 870)
    draw.rounded_rectangle(box1, radius=20, fill=(*PANEL, 200), outline=(72, 178, 168, 150), width=2)
    draw.text((col1_x, 290), "GAS SENSORS", font=font_step, fill=(72, 178, 168), anchor="mm")

    positions = [
        (col1_x - 78, 450),
        (col1_x + 78, 450),
        (col1_x - 78, 680),
        (col1_x + 78, 680),
    ]
    for gas, (gx, gy) in zip(GASES, positions):
        draw_gas_canister(layer, gx, gy, gas, font_chem, font_chem_sub)

    # ── Arrow → node ──
    draw_arrow(draw, 520, y_mid, 740, y_mid, AMBER, 3)
    draw.text((630, y_mid - 26), "analog", font=font_label, fill=MUTED, anchor="mm")

    # ── 2. Technical node (centerpiece) ──
    box2 = (760, 300, 1160, 820)
    draw.rounded_rectangle(box2, radius=20, fill=(*PANEL, 205), outline=(*AMBER, 160), width=2)
    draw.text((col2_x, 340), "NODE", font=font_step, fill=AMBER, anchor="mm")
    draw_mcu_chip(layer, col2_x, y_mid + 10, font_chip, font_small)

    # ── Arrow → readout ──
    draw_arrow(draw, 1180, y_mid, 1400, y_mid, AMBER, 3)
    draw.text((1290, y_mid - 26), "wireless", font=font_label, fill=MUTED, anchor="mm")

    # ── 3. Live readout (4 gases only) ──
    box3 = (1420, 250, 1810, 870)
    draw.rounded_rectangle(box3, radius=20, fill=(*PANEL, 200), outline=(90, 150, 210, 150), width=2)
    draw.text((col3_x, 290), "LIVE READOUT", font=font_step, fill=(90, 150, 210), anchor="mm")

    row_h = 120
    start_y = 340
    for i, gas in enumerate(GASES):
        ry = start_y + i * row_h
        rx0, rx1 = 1460, 1770
        color = gas["color"]
        draw.rounded_rectangle(
            (rx0, ry, rx1, ry + 96),
            radius=14,
            fill=(*PANEL_SOFT, 210),
            outline=(*color, 110),
            width=1,
        )
        draw.rounded_rectangle((rx0, ry, rx0 + 7, ry + 96), radius=3, fill=(*color, 230))
        draw_chem(draw, rx0 + 28, ry + 26, gas["base"], gas["sub"], font_readout, font_readout_sub, CREAM)
        draw.text((rx0 + 28, ry + 62), gas["name"], font=font_label, fill=MUTED)
        draw.text((rx1 - 24, ry + 48), gas["value"], font=load_font(FONT_BODY_B, 22), fill=color, anchor="rm")

    # Flow labels
    for n, (x, label) in enumerate(
        ((col1_x, "Sense"), (col2_x, "Process"), (col3_x, "Warn")),
        start=1,
    ):
        draw.ellipse((x - 16, 910, x + 16, 942), fill=(*AMBER, 215))
        draw.text((x, 926), str(n), font=load_font(FONT_BODY_B, 16), fill=(12, 10, 8), anchor="mm")
        draw.text((x, 960), label, font=font_small, fill=MUTED, anchor="mm")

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
