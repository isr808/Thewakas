#!/usr/bin/env python3
"""Build gas sensing + central monitoring unit slide (CO, CH4, CO2, O2)."""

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
SCREEN = (8, 12, 16)
LINE = (90, 82, 70)
CHIP = (18, 18, 20)
PIN = (190, 175, 140)
DANGER = (220, 78, 54)
TEAL = (72, 178, 168)
BLUE = (90, 150, 210)
GREEN = (110, 190, 120)
STEEL = (55, 60, 68)

GASES = [
    {"base": "CO", "sub": "", "color": DANGER, "value": "15", "unit": "ppm", "status": "WATCH"},
    {"base": "CH", "sub": "4", "color": TEAL, "value": "2.15", "unit": "%", "status": "CRITICAL"},
    {"base": "CO", "sub": "2", "color": BLUE, "value": "0.40", "unit": "%", "status": "OK"},
    {"base": "O", "sub": "2", "color": GREEN, "value": "19.8", "unit": "%", "status": "OK"},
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
    left, top = (nw - W) // 2, (nh - H) // 2
    bg = bg.crop((left, top, left + W, top + H))
    bg = ImageEnhance.Brightness(bg).enhance(0.36)
    bg = ImageEnhance.Contrast(bg).enhance(1.15)
    bg = ImageEnhance.Color(bg).enhance(0.68)

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rectangle((0, 0, W, H), fill=(5, 4, 3, 140))
    for y in range(0, 200):
        od.line([(0, y), (W, y)], fill=(4, 3, 2, int(170 * (1 - y / 200) ** 0.75)))
    for y in range(H - 120, H):
        t = (y - (H - 120)) / 120
        od.line([(0, y), (W, y)], fill=(4, 3, 2, int(180 * t)))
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
    # Directional head
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy) or 1
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    draw.polygon(
        [
            (x1, y1),
            (x1 - 13 * ux + 7 * px, y1 - 13 * uy + 7 * py),
            (x1 - 13 * ux - 7 * px, y1 - 13 * uy - 7 * py),
        ],
        fill=color,
    )


def draw_gas_canister(
    layer: Image.Image,
    cx: int,
    cy: int,
    gas: dict,
    font_chem: ImageFont.FreeTypeFont,
    font_chem_sub: ImageFont.FreeTypeFont,
) -> None:
    d = ImageDraw.Draw(layer)
    w, h = 52, 100
    x0, y0 = cx - w // 2, cy - h // 2
    color = gas["color"]
    d.rounded_rectangle((x0, y0 + 16, x0 + w, y0 + h), radius=9, fill=(*PANEL_SOFT, 245), outline=(*color, 220), width=2)
    d.rounded_rectangle((x0 + 10, y0, x0 + w - 10, y0 + 24), radius=5, fill=(*color, 230))
    d.rounded_rectangle((x0 + 11, y0 + 36, x0 + w - 11, y0 + 68), radius=4, fill=(38, 36, 32, 235), outline=(*LINE, 140), width=1)
    for i in range(3):
        yy = y0 + 42 + i * 7
        d.line((x0 + 15, yy, x0 + w - 15, yy), fill=(*LINE, 130), width=1)
    draw_chem(d, cx, y0 + h + 6, gas["base"], gas["sub"], font_chem, font_chem_sub, CREAM, anchor="mt")


def draw_tia(layer: Image.Image, cx: int, cy: int, font_small: ImageFont.FreeTypeFont) -> None:
    d = ImageDraw.Draw(layer)
    w, h = 100, 62
    x0, y0 = cx - w // 2, cy - h // 2
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=7, fill=(*PANEL_SOFT, 235), outline=(*LINE, 150), width=1)
    d.polygon([(x0 + 22, y0 + 14), (x0 + 22, y0 + 46), (x0 + 52, y0 + 30)], outline=AMBER, fill=(42, 32, 16, 210))
    pts = [(x0 + 60 + i, y0 + 30 + int(8 * math.sin(i / 3.5))) for i in range(26)]
    d.line(pts, fill=TEAL, width=2)
    d.text((cx, y0 + h - 10), "TIA", font=font_small, fill=MUTED, anchor="mm")


def draw_esp32(
    layer: Image.Image,
    cx: int,
    cy: int,
    font_chip: ImageFont.FreeTypeFont,
    font_small: ImageFont.FreeTypeFont,
) -> None:
    d = ImageDraw.Draw(layer)
    bw, bh = 250, 170
    x0, y0 = cx - bw // 2, cy - bh // 2
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=12, fill=(*PANEL, 250), outline=(*AMBER, 200), width=2)
    for i in range(3):
        yy = y0 + 36 + i * 18
        d.line((x0 + 14, yy, x0 + 46, yy), fill=(*LINE, 100), width=2)
        d.line((x0 + bw - 46, yy, x0 + bw - 14, yy), fill=(*LINE, 100), width=2)

    cw, ch = 136, 98
    cx0, cy0 = cx - cw // 2, cy - ch // 2 - 4
    d.rounded_rectangle((cx0, cy0, cx0 + cw, cy0 + ch), radius=8, fill=CHIP, outline=(65, 65, 70), width=2)
    for i in range(5):
        py = cy0 + 12 + i * 15
        d.rectangle((cx0 - 14, py, cx0, py + 8), fill=PIN)
        d.rectangle((cx0 + cw, py, cx0 + cw + 14, py + 8), fill=PIN)
    d.text((cx, cy0 + ch // 2 - 8), "ESP32", font=font_chip, fill=CREAM, anchor="mm")
    d.text((cx, cy0 + ch // 2 + 18), "MCU + ADC", font=font_small, fill=MUTED, anchor="mm")

    ax, ay = x0 + bw - 32, y0 + 28
    d.arc((ax - 9, ay - 9, ax + 9, ay + 9), 200, 340, fill=AMBER, width=2)
    d.arc((ax - 16, ay - 16, ax + 16, ay + 16), 200, 340, fill=AMBER, width=2)
    d.ellipse((ax - 2, ay - 2, ax + 2, ay + 2), fill=AMBER)
    d.text((cx, y0 + bh - 18), "FIELD NODE", font=font_small, fill=AMBER_SOFT, anchor="mm")


def draw_power_supply(layer: Image.Image, cx: int, cy: int, font_small: ImageFont.FreeTypeFont, font_tiny: ImageFont.FreeTypeFont) -> None:
    d = ImageDraw.Draw(layer)
    w, h = 110, 70
    x0, y0 = cx - w // 2, cy - h // 2
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=8, fill=(30, 26, 22, 240), outline=(*DANGER, 160), width=1)
    d.text((cx, y0 + 14), "5V PSU", font=font_small, fill=CREAM, anchor="mm")
    d.line((x0 + 18, y0 + 36, x0 + 48, y0 + 36), fill=DANGER, width=3)
    d.line((x0 + 62, y0 + 36, x0 + 92, y0 + 36), fill=(70, 70, 80), width=3)
    d.text((x0 + 33, y0 + 52), "5V", font=font_tiny, fill=DANGER, anchor="mm")
    d.text((x0 + 77, y0 + 52), "GND", font=font_tiny, fill=DIM, anchor="mm")


def draw_central_monitoring_unit(
    layer: Image.Image,
    box: tuple[int, int, int, int],
    fonts: dict,
) -> None:
    """Physical CMU rack + embedded operations display."""
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = box

    # Outer steel cabinet
    d.rounded_rectangle((x0, y0, x1, y1), radius=16, fill=(28, 30, 34, 250), outline=(90, 95, 105), width=3)
    # Rivets
    for rx in (x0 + 18, x1 - 18):
        for ry in (y0 + 24, y1 - 24):
            d.ellipse((rx - 4, ry - 4, rx + 4, ry + 4), fill=STEEL)

    # Header plate
    d.rounded_rectangle((x0 + 20, y0 + 16, x1 - 20, y0 + 58), radius=6, fill=(18, 20, 24), outline=(*AMBER, 160), width=1)
    d.text(((x0 + x1) // 2, y0 + 37), "CENTRAL MONITORING UNIT", font=fonts["cmu_title"], fill=AMBER, anchor="mm")

    # Status LEDs on cabinet
    led_y = y0 + 78
    for i, (label, color) in enumerate((("PWR", GREEN), ("LINK", TEAL), ("ALERT", DANGER))):
        lx = x0 + 40 + i * 70
        d.ellipse((lx, led_y, lx + 14, led_y + 14), fill=color)
        d.text((lx + 20, led_y + 7), label, font=fonts["tiny"], fill=MUTED, anchor="lm")

    # Embedded monitor bezel
    mx0, my0, mx1, my1 = x0 + 24, y0 + 110, x1 - 24, y1 - 70
    d.rounded_rectangle((mx0, my0, mx1, my1), radius=10, fill=(16, 16, 18), outline=(50, 55, 62), width=2)
    d.rounded_rectangle((mx0 + 10, my0 + 10, mx1 - 10, my1 - 10), radius=8, fill=(*SCREEN, 255))

    # Screen top bar
    d.rectangle((mx0 + 10, my0 + 10, mx1 - 10, my0 + 42), fill=(14, 20, 26))
    d.ellipse((mx0 + 22, my0 + 20, mx0 + 34, my0 + 32), fill=DANGER)
    d.text((mx0 + 42, my0 + 26), "LIVE", font=fonts["tiny"], fill=DANGER, anchor="lm")
    d.text(((mx0 + mx1) // 2, my0 + 26), "CENTRAL OPERATIONS CENTER", font=fonts["bar"], fill=AMBER_SOFT, anchor="mm")

    # 2×2 gas tiles inside screen
    pad = 18
    grid_l, grid_t = mx0 + 18, my0 + 52
    grid_r, grid_b = mx1 - 18, my0 + 300
    gap = 10
    tw = (grid_r - grid_l - gap) // 2
    th = (grid_b - grid_t - gap) // 2
    status_color = {"OK": GREEN, "WATCH": AMBER, "CRITICAL": DANGER}

    for i, gas in enumerate(GASES):
        col, row = i % 2, i // 2
        tx = grid_l + col * (tw + gap)
        ty = grid_t + row * (th + gap)
        sc = status_color[gas["status"]]
        d.rounded_rectangle((tx, ty, tx + tw, ty + th), radius=8, fill=(16, 22, 28), outline=(*gas["color"], 130), width=1)
        d.rectangle((tx, ty, tx + 4, ty + th), fill=(*gas["color"], 230))
        draw_chem(d, tx + 12, ty + 10, gas["base"], gas["sub"], fonts["tile"], fonts["tile_sub"], CREAM)
        d.text((tx + tw - 10, ty + 14), gas["status"], font=fonts["tiny"], fill=sc, anchor="ra")
        d.text((tx + 12, ty + 46), gas["value"], font=fonts["value"], fill=gas["color"])
        vw = int(d.textlength(gas["value"], font=fonts["value"]))
        d.text((tx + 12 + vw + 6, ty + 56), gas["unit"], font=fonts["unit"], fill=MUTED)

    # Gauge + trend inside screen bottom
    bot_y = grid_b + 14
    gauge_cx, gauge_cy, radius = mx0 + 120, bot_y + 78, 62
    bbox = (gauge_cx - radius, gauge_cy - radius, gauge_cx + radius, gauge_cy + radius)
    d.arc(bbox, 180, 360, fill=(45, 42, 38), width=11)
    d.arc(bbox, 180, 230, fill=GREEN, width=11)
    d.arc(bbox, 230, 300, fill=AMBER, width=11)
    d.arc(bbox, 300, 360, fill=DANGER, width=11)
    pct = 0.82
    angle = math.radians(180 + 180 * pct)
    nx = gauge_cx + int((radius - 14) * math.cos(angle))
    ny = gauge_cy + int((radius - 14) * math.sin(angle))
    d.line((gauge_cx, gauge_cy, nx, ny), fill=CREAM, width=3)
    d.ellipse((gauge_cx - 5, gauge_cy - 5, gauge_cx + 5, gauge_cy + 5), fill=AMBER)
    d.text((gauge_cx, gauge_cy - 22), "82%", font=fonts["gauge"], fill=DANGER, anchor="mm")
    d.text((gauge_cx, gauge_cy + 6), "CRITICAL", font=fonts["tiny"], fill=AMBER_SOFT, anchor="mm")
    d.text((gauge_cx, gauge_cy + 22), "EXPLOSION RISK", font=fonts["tiny"], fill=MUTED, anchor="mm")

    # Trend panel
    tx0, ty0, tx1, ty1 = mx0 + 210, bot_y, mx1 - 18, my1 - 18
    d.rounded_rectangle((tx0, ty0, tx1, ty1), radius=6, fill=(6, 10, 14), outline=(*LINE, 90), width=1)
    d.text((tx0 + 10, ty0 + 6), "TREND  ·  24 HRS", font=fonts["tiny"], fill=DIM)
    d.text((tx1 - 10, ty0 + 6), "CH₄ ↑  O₂ ↓", font=fonts["tiny"], fill=MUTED, anchor="ra")
    for i in range(1, 4):
        gy = ty0 + 24 + i * ((ty1 - ty0 - 36) // 4)
        d.line((tx0 + 10, gy, tx1 - 10, gy), fill=(35, 40, 46), width=1)
    n = 20
    ch4, o2 = [], []
    for i in range(n):
        t = i / (n - 1)
        px = tx0 + 12 + int(t * (tx1 - tx0 - 24))
        ch4.append((px, ty1 - 12 - int((0.22 + 0.4 * t + 0.28 * t**3) * (ty1 - ty0 - 40))))
        o2.append((px, ty1 - 12 - int((0.72 - 0.16 * t) * (ty1 - ty0 - 40))))
    d.line(ch4, fill=DANGER, width=2)
    d.line(o2, fill=GREEN, width=2)

    # Cabinet footer: logging / AI / early warning strip
    foot_y = y1 - 52
    items = [("DATA LOG", TEAL), ("AI RISK", AMBER), ("EARLY WARN", DANGER)]
    fw = (x1 - x0 - 48) // 3
    for i, (label, color) in enumerate(items):
        fx = x0 + 24 + i * fw
        d.rounded_rectangle((fx, foot_y, fx + fw - 10, foot_y + 32), radius=6, fill=(20, 22, 26), outline=(*color, 120), width=1)
        d.ellipse((fx + 12, foot_y + 10, fx + 24, foot_y + 22), fill=color)
        d.text((fx + 32, foot_y + 16), label, font=fonts["tiny"], fill=CREAM, anchor="lm")


def build_slide_image() -> Image.Image:
    canvas = prepare_background()
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)

    font_eyebrow = load_font(FONT_BODY_SB, 17)
    font_title = load_font(FONT_TITLE, 36)
    font_step = load_font(FONT_BODY_B, 14)
    font_chem = load_font(FONT_BODY_B, 16)
    font_chem_sub = load_font(FONT_BODY_B, 10)
    font_chip = load_font(FONT_BODY_B, 24)
    font_small = load_font(FONT_BODY_SB, 12)
    font_tiny = load_font(FONT_BODY_SB, 11)
    font_label = load_font(FONT_BODY, 13)

    fonts_cmu = {
        "cmu_title": load_font(FONT_BODY_B, 16),
        "bar": load_font(FONT_BODY_B, 13),
        "tiny": font_tiny,
        "tile": load_font(FONT_BODY_B, 18),
        "tile_sub": load_font(FONT_BODY_B, 11),
        "value": load_font(FONT_BODY_B, 26),
        "unit": load_font(FONT_BODY, 12),
        "gauge": load_font(FONT_BODY_B, 22),
    }

    # Header
    draw.text((56, 28), "EARLY WARNING SYSTEM", font=font_eyebrow, fill=AMBER)
    draw.rounded_rectangle((56, 52, 138, 56), radius=2, fill=AMBER)
    draw.text((56, 66), "Spontaneous Coal Heating — Gas Monitor", font=font_title, fill=CREAM)

    # Flowchart step labels across top of content
    steps = [
        (200, "1  SENSE"),
        (520, "2  FIELD NODE"),
        (1380, "3  CENTRAL MONITORING UNIT"),
    ]
    for x, label in steps:
        draw.text((x, 145), label, font=font_step, fill=AMBER_SOFT, anchor="mm")

    # ── Panel 1+2: sensors + field node ──
    left = (40, 170, 820, 1040)
    draw.rounded_rectangle(left, radius=18, fill=(*PANEL, 185), outline=(*LINE, 90), width=1)

    # Sensors
    draw.text((180, 200), "GAS SENSORS", font=font_step, fill=TEAL, anchor="mm")
    positions = [(110, 320), (250, 320), (110, 480), (250, 480)]
    for gas, (gx, gy) in zip(GASES, positions):
        draw_gas_canister(layer, gx, gy, gas, font_chem, font_chem_sub)

    draw_arrow(draw, 290, 320, 360, 320, AMBER, 2)
    draw_arrow(draw, 290, 480, 360, 400, AMBER, 2)
    draw.text((325, 290), "analog", font=font_label, fill=DIM, anchor="mm")

    draw_tia(layer, 420, 360, font_small)
    draw_arrow(draw, 470, 360, 530, 420, AMBER, 2)

    draw.text((640, 200), "NODE", font=font_step, fill=AMBER, anchor="mm")
    draw_esp32(layer, 640, 420, font_chip, font_small)

    # Power into node
    draw_power_supply(layer, 640, 620, font_small, font_tiny)
    draw_arrow(draw, 640, 585, 640, 520, AMBER, 2)

    # Wireless out from node
    for r in (16, 28, 40):
        draw.arc((640 - r, 700 - r // 2, 640 + r, 700 + r), 250, 290, fill=AMBER, width=2)
    draw.text((640, 740), "wireless uplink", font=font_label, fill=MUTED, anchor="mm")

    draw.text(
        (430, 980),
        "Sense  →  Amplify  →  Digitize  →  Transmit",
        font=load_font(FONT_BODY_SB, 15),
        fill=MUTED,
        anchor="mm",
    )

    # Arrow between field and CMU
    draw_arrow(draw, 840, 480, 920, 480, AMBER, 4)
    draw.text((880, 450), "RF / Wi-Fi", font=font_label, fill=AMBER_SOFT, anchor="mm")

    # ── Panel 3: Central Monitoring Unit ──
    draw_central_monitoring_unit(layer, (940, 170, 1880, 1040), fonts_cmu)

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
