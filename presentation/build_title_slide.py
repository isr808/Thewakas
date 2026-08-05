#!/usr/bin/env python3
"""Build an appealing title slide for the coal-mine hazard pitch deck."""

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
SRC_ICONS = {
    "heating": ASSETS / "icons" / "heating.png",
    "gas": ASSETS / "icons" / "gas.png",
    "vent": ASSETS / "icons" / "vent.png",
}
for key, path in list(SRC_ICONS.items()):
    if not path.exists():
        SRC_ICONS[key] = Path(f"/opt/cursor/artifacts/assets/icon_{key}.png")

# 16:9 slide at 2x for crisp export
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
FONT_TITLE_MED = _font("Oswald-Medium.ttf")
FONT_BODY = _font("Barlow-Regular.ttf")
FONT_BODY_SB = _font("Barlow-SemiBold.ttf")
FONT_BODY_B = _font("Barlow-Bold.ttf")

AMBER = (242, 169, 59)
AMBER_SOFT = (255, 206, 120)
CREAM = (245, 240, 232)
MUTED = (190, 184, 174)
DANGER = (220, 78, 54)
TEAL = (72, 178, 168)
PANEL = (18, 16, 14)


def load_font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size=size)


def rounded_rect(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    radius: int,
    fill: tuple[int, ...],
    outline: tuple[int, ...] | None = None,
    width: int = 1,
) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def circle_crop_icon(src: Path, size: int = 160) -> Image.Image:
    im = Image.open(src).convert("RGBA")
    # Trim transparent/checker edges by finding opaque content
    alpha = im.split()[-1]
    bbox = alpha.getbbox()
    if bbox:
        im = im.crop(bbox)
    im = im.resize((size, size), Image.Resampling.LANCZOS)

    # Ensure circular mask in case source isn't perfectly circular
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def prepare_background() -> Image.Image:
    bg = Image.open(SRC_BG).convert("RGB")
    # Cover-fit to 1920x1080
    scale = max(W / bg.width, H / bg.height)
    nw, nh = int(bg.width * scale), int(bg.height * scale)
    bg = bg.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - W) // 2
    top = (nh - H) // 2
    bg = bg.crop((left, top, left + W, top + H))

    # Slightly darken + warm for readability
    bg = ImageEnhance.Brightness(bg).enhance(0.55)
    bg = ImageEnhance.Contrast(bg).enhance(1.15)
    bg = ImageEnhance.Color(bg).enhance(0.9)

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    # Top vignette for title
    for y in range(0, 420):
        alpha = int(175 * (1 - y / 420) ** 0.7)
        od.line([(0, y), (W, y)], fill=(8, 6, 5, alpha))

    # Bottom vignette for cards
    for y in range(620, H):
        t = (y - 620) / (H - 620)
        alpha = int(200 * t**0.85)
        od.line([(0, y), (W, y)], fill=(6, 5, 4, alpha))

    # Side vignettes
    for x in range(0, 220):
        alpha = int(90 * (1 - x / 220))
        od.line([(x, 0), (x, H)], fill=(0, 0, 0, alpha))
        od.line([(W - 1 - x, 0), (W - 1 - x, H)], fill=(0, 0, 0, alpha))

    # Subtle amber atmospheric wash upper-left
    wash = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wash)
    for i in range(18):
        r = 280 + i * 28
        a = max(0, 28 - i * 2)
        wd.ellipse((-120 - i * 10, -80 - i * 8, r, r - 40), fill=(180, 90, 30, a))
    overlay = Image.alpha_composite(overlay, wash)

    return Image.alpha_composite(bg.convert("RGBA"), overlay)


def draw_accent_bar(draw: ImageDraw.ImageDraw, x: int, y: int, w: int = 72, h: int = 6) -> None:
    draw.rounded_rectangle((x, y, x + w, y + h), radius=3, fill=AMBER)


def draw_chem_label(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    base: str,
    sub: str,
    font_main: ImageFont.FreeTypeFont,
    font_sub: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
) -> int:
    """Draw chemical formula with a proper visual subscript; returns width."""
    draw.text((x, y), base, font=font_main, fill=fill)
    w = int(draw.textlength(base, font=font_main))
    if sub:
        draw.text((x + w + 1, y + font_main.size - font_sub.size + 2), sub, font=font_sub, fill=fill)
        w += int(draw.textlength(sub, font=font_sub)) + 1
    return w


def build_slide_image() -> Image.Image:
    canvas = prepare_background()
    draw = ImageDraw.Draw(canvas)

    font_eyebrow = load_font(FONT_BODY_SB, 22)
    font_title = load_font(FONT_TITLE, 52)
    font_section = load_font(FONT_BODY_B, 20)
    font_card_title = load_font(FONT_BODY_B, 26)
    font_card_effect = load_font(FONT_BODY_SB, 23)
    font_chem = load_font(FONT_BODY_B, 28)
    font_chem_sub = load_font(FONT_BODY_B, 16)
    font_footer = load_font(FONT_BODY_SB, 20)
    font_footer_label = load_font(FONT_BODY_SB, 17)
    font_detail = load_font(FONT_BODY, 19)

    # Eyebrow
    eyebrow = "UNDERGROUND COAL MINE SAFETY"
    draw.text((88, 52), eyebrow, font=font_eyebrow, fill=AMBER)
    draw_accent_bar(draw, 88, 86, 88, 5)

    # Opening statement / title — forced clean two-line break
    title_l1 = "Mitigating Underground Coal Mine Hazards through"
    title_l2 = "AI-Powered Predictive Detection & Early Evacuation"
    draw.text((88, 108), title_l1, font=font_title, fill=CREAM)
    draw.text((88, 174), title_l2, font=font_title, fill=CREAM)

    # Supporting line
    support = "AI watches the mine so crews can leave before hazard becomes disaster."
    draw.text((88, 250), support, font=load_font(FONT_BODY, 24), fill=MUTED)

    # Section label for critical points
    section_y = 430
    warn_x, warn_y = 88, section_y
    tri = [(warn_x + 14, warn_y), (warn_x, warn_y + 24), (warn_x + 28, warn_y + 24)]
    draw.polygon(tri, fill=AMBER)
    draw.polygon(
        [(warn_x + 14, warn_y + 7), (warn_x + 7, warn_y + 20), (warn_x + 21, warn_y + 20)],
        fill=(28, 22, 14),
    )
    draw.text((warn_x + 12, warn_y + 8), "!", font=load_font(FONT_BODY_B, 14), fill=AMBER, anchor="mm")
    draw.text((warn_x + 42, warn_y + 2), "WHY THIS IS CRITICAL", font=font_section, fill=AMBER_SOFT)
    draw.text(
        (warn_x + 310, warn_y + 4),
        "In underground mines, three pathways escalate into life-threatening events.",
        font=load_font(FONT_BODY, 18),
        fill=MUTED,
    )

    # Three pictorial cards — cause → gas pathway
    cards = [
        {
            "icon": "heating",
            "cause": "Spontaneous heating",
            "effect_base": "CO",
            "effect_sub": "",
            "effect_tail": " increases",
            "chem_base": "CO",
            "chem_sub": "",
            "accent": DANGER,
            "detail": "Coal oxidizes  ·  heat rises  ·  carbon monoxide climbs",
        },
        {
            "icon": "gas",
            "cause": "Gas emission",
            "effect_base": "CH",
            "effect_sub": "4",
            "effect_tail": " accumulates",
            "chem_base": "CH",
            "chem_sub": "4",
            "accent": TEAL,
            "detail": "Methane pools in workings  ·  explosive mixture risk",
        },
        {
            "icon": "vent",
            "cause": "Ventilation failure",
            "effect_base": "CO",
            "effect_sub": "2",
            "effect_tail": " buildup",
            "chem_base": "CO",
            "chem_sub": "2",
            "accent": (90, 150, 210),
            "detail": "Airflow stalls  ·  oxygen displaces  ·  breathable air fails",
        },
    ]

    card_w, card_h = 560, 310
    gap = 28
    total_w = 3 * card_w + 2 * gap
    start_x = (W - total_w) // 2
    card_y = 480

    icons = {k: circle_crop_icon(v, 132) for k, v in SRC_ICONS.items()}

    for i, card in enumerate(cards):
        x = start_x + i * (card_w + gap)
        panel = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
        pd = ImageDraw.Draw(panel)
        rounded_rect(pd, (0, 0, card_w - 1, card_h - 1), 22, (*PANEL, 200), (*card["accent"], 130), 2)
        pd.rounded_rectangle((0, 0, card_w - 1, 8), radius=4, fill=(*card["accent"], 230))
        # Soft inner glow bar under accent
        pd.rectangle((18, 24, card_w - 18, 25), fill=(*card["accent"], 40))
        canvas.alpha_composite(panel, (x, card_y))

        # Large centered-left icon for pictorial impact
        icon = icons[card["icon"]]
        canvas.alpha_composite(icon, (x + 36, card_y + 48))

        bd = ImageDraw.Draw(canvas)

        # Chem badge top-right
        badge_x, badge_y = x + card_w - 122, card_y + 32
        bd.rounded_rectangle(
            (badge_x, badge_y, badge_x + 92, badge_y + 42),
            radius=12,
            fill=(*card["accent"], 60),
            outline=(*card["accent"], 190),
            width=2,
        )
        chem_w = int(bd.textlength(card["chem_base"], font=font_chem))
        if card["chem_sub"]:
            chem_w += int(bd.textlength(card["chem_sub"], font=font_chem_sub)) + 1
        chem_start = badge_x + (92 - chem_w) // 2
        draw_chem_label(
            bd, chem_start, badge_y + 6, card["chem_base"], card["chem_sub"], font_chem, font_chem_sub, CREAM
        )

        # Cause → Effect pathway
        tx = x + 190
        ty = card_y + 58
        bd.text((tx, ty), card["cause"], font=font_card_title, fill=CREAM)

        ay = ty + 48
        bd.line((tx, ay + 10, tx + 38, ay + 10), fill=card["accent"], width=3)
        bd.polygon([(tx + 38, ay + 3), (tx + 52, ay + 10), (tx + 38, ay + 17)], fill=card["accent"])

        ex = tx + 64
        ew = draw_chem_label(
            bd, ex, ay - 4, card["effect_base"], card["effect_sub"], font_card_effect, font_chem_sub, AMBER_SOFT
        )
        bd.text((ex + ew, ay - 4), card["effect_tail"], font=font_card_effect, fill=AMBER_SOFT)

        # Detail wrapped
        detail_lines = wrap_text(bd, card["detail"], font_detail, card_w - 220)
        dy = ay + 46
        for line in detail_lines:
            bd.text((tx, dy), line, font=font_detail, fill=MUTED)
            dy += 26

        # Numbered step marker for pictorial clarity
        num = str(i + 1)
        nx, ny = x + 28, card_y + card_h - 58
        bd.ellipse((nx, ny, nx + 34, ny + 34), fill=(*card["accent"], 210))
        bd.text((nx + 17, ny + 17), num, font=load_font(FONT_BODY_B, 18), fill=(12, 10, 8), anchor="mm")
        bd.text((nx + 48, ny + 6), "Hazard pathway", font=load_font(FONT_BODY_SB, 16), fill=MUTED)

    # Consequence strip — outcomes if unchecked
    consequences = [
        ("Explosion", DANGER),
        ("Toxic poisoning", (200, 120, 60)),
        ("Asphyxiation", (120, 140, 160)),
        ("Mass evacuation", AMBER),
    ]
    strip_y = 1010
    draw.text((88, strip_y - 6), "IF UNCHECKED", font=font_footer_label, fill=MUTED)
    draw.line((220, strip_y + 6, 248, strip_y + 6), fill=(120, 110, 95), width=2)
    draw.polygon([(248, strip_y + 1), (258, strip_y + 6), (248, strip_y + 11)], fill=(120, 110, 95))
    cx = 278
    for idx, (label, color) in enumerate(consequences):
        draw.ellipse((cx, strip_y - 1, cx + 14, strip_y + 13), fill=color)
        draw.text((cx + 22, strip_y - 4), label, font=font_footer, fill=CREAM)
        tw = int(draw.textlength(label, font=font_footer))
        cx += tw + 52
        if idx < len(consequences) - 1:
            draw.text((cx - 30, strip_y - 4), "·", font=font_footer, fill=(110, 105, 98))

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
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / "icons").mkdir(parents=True, exist_ok=True)
    ARTIFACTS.mkdir(parents=True, exist_ok=True)

    # Keep local copies of generated source assets when available
    artifact_bg = Path("/opt/cursor/artifacts/assets/mine_tunnel_bg.png")
    if artifact_bg.exists() and not (ASSETS / "mine_tunnel_bg.png").exists():
        Image.open(artifact_bg).save(ASSETS / "mine_tunnel_bg.png")
    for name in ("heating", "gas", "vent"):
        dest = ASSETS / "icons" / f"{name}.png"
        src = Path(f"/opt/cursor/artifacts/assets/icon_{name}.png")
        if src.exists() and not dest.exists():
            Image.open(src).save(dest)

    slide = build_slide_image()
    preview = ARTIFACTS / "title_slide_preview.png"
    pptx_preview = ARTIFACTS / "Coal_Mine_Hazard_Title_Slide.pptx"
    repo_png = ROOT / "title_slide.png"
    repo_pptx = ROOT / "Coal_Mine_Hazard_Title_Slide.pptx"

    slide.save(preview, quality=95)
    slide.save(repo_png, quality=95)
    save_pptx(repo_png, repo_pptx)
    save_pptx(repo_png, pptx_preview)
    print(f"Wrote {repo_pptx}")
    print(f"Wrote {preview}")


if __name__ == "__main__":
    main()
