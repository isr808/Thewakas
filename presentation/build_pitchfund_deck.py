#!/usr/bin/env python3
"""Build a PitchFund-structured 9-slide investor deck from existing Thewakas slides."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageFilter
from pptx import Presentation
from pptx.util import Emu, Inches

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
ASSETS = ROOT / "assets"
OUT = ROOT / "pitchfund"
ARTIFACTS = Path("/opt/cursor/artifacts")

W, H = 1920, 1080
SLIDE_W_IN, SLIDE_H_IN = 13.333, 7.5

FONT_DIR = ASSETS / "fonts"
FONT_TITLE = FONT_DIR / "Oswald-Bold.ttf"
FONT_TITLE_MED = FONT_DIR / "Oswald-Medium.ttf"
FONT_BODY = FONT_DIR / "Barlow-Regular.ttf"
FONT_BODY_SB = FONT_DIR / "Barlow-SemiBold.ttf"
FONT_BODY_B = FONT_DIR / "Barlow-Bold.ttf"

AMBER = (242, 169, 59)
AMBER_SOFT = (255, 206, 120)
CREAM = (245, 240, 232)
MUTED = (178, 170, 158)
DIM = (120, 112, 102)
PANEL = (16, 14, 12)
PANEL_SOFT = (28, 24, 20)
DANGER = (220, 78, 54)
TEAL = (72, 178, 168)
BLUE = (90, 150, 210)
GREEN = (110, 190, 120)
LINE = (90, 82, 70)

# PitchFund placeholders - edit these for your team
TEAM_NAME = "Team Thewakas"
TEAM_MEMBERS = "Founders / Engineers / Domain Advisors"
COLLEGE_NAME = "Your College / Incubator"
PRODUCT = "AI Mining Safety Helmet"
TAGLINE = "Predictive multi-gas hazard detection for underground coal mines"


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size=size)


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def bg_base(darken: float = 0.42) -> Image.Image:
    src = ASSETS / "mine_tunnel_bg.png"
    im = Image.open(src).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(darken)
    im = ImageEnhance.Contrast(im).enhance(1.15)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    # Left vignette for readable content
    for i in range(1100):
        a = int(170 * (1 - i / 1100))
        d.line([(i, 0), (i, H)], fill=(8, 6, 5, a))
    # Top/bottom bars
    d.rectangle((0, 0, W, 90), fill=(8, 6, 5, 120))
    d.rectangle((0, H - 70, W, H), fill=(8, 6, 5, 140))
    return Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB")


def panel(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], radius: int = 18) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=(*PANEL, 210), outline=(*LINE, 160), width=2)


def section_label(draw: ImageDraw.ImageDraw, x: int, y: int, text: str) -> None:
    f = font(FONT_BODY_SB, 22)
    draw.text((x, y), text.upper(), font=f, fill=AMBER)
    tw = int(draw.textlength(text.upper(), font=f))
    draw.rectangle((x, y + 30, x + min(tw, 220), y + 34), fill=AMBER)


def bullet_block(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    items: list[str],
    max_w: int,
    size: int = 28,
    gap: int = 14,
) -> int:
    f = font(FONT_BODY, size)
    cy = y
    for item in items:
        lines = wrap(draw, item, f, max_w - 36)
        draw.ellipse((x, cy + 10, x + 12, cy + 22), fill=AMBER)
        for i, line in enumerate(lines):
            draw.text((x + 28, cy + i * (size + 4)), line, font=f, fill=CREAM)
        cy += len(lines) * (size + 4) + gap
    return cy


def footer(draw: ImageDraw.ImageDraw, page: int, total: int = 9) -> None:
    f = font(FONT_BODY, 20)
    draw.text((56, H - 48), f"{PRODUCT}  /  PitchFund", font=f, fill=DIM)
    draw.text((W - 120, H - 48), f"{page} / {total}", font=f, fill=DIM)


def save_slide(im: Image.Image, name: str) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    im.convert("RGB").save(path, quality=92 if path.suffix.lower() == ".jpg" else None)
    # also PNG always for crisp export
    if path.suffix.lower() != ".png":
        png = path.with_suffix(".png")
        im.convert("RGB").save(png)
        return png
    return path


def slide_01_title() -> Path:
    im = bg_base(0.38).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")

    # PitchFund brand strip
    d.rounded_rectangle((56, 48, 420, 108), radius=10, fill=(20, 16, 12, 200), outline=(*AMBER, 180), width=2)
    d.text((76, 58), "PITCHFUND", font=font(FONT_TITLE, 36), fill=AMBER)
    d.text((76, 96), "Pitch. Innovate. Win Big.", font=font(FONT_BODY, 18), fill=MUTED)

    section_label(d, 56, 150, "Startup Pitch")
    title = "AI-Powered Predictive Detection & Early Evacuation for Underground Coal Mines"
    y = 200
    for line in wrap(d, title, font(FONT_TITLE, 54), 1180):
        d.text((56, y), line, font=font(FONT_TITLE, 54), fill=CREAM)
        y += 66

    d.text((56, y + 20), TAGLINE, font=font(FONT_BODY, 30), fill=AMBER_SOFT)

    # Team meta cards
    cards = [
        ("TEAM", TEAM_NAME),
        ("MEMBERS", TEAM_MEMBERS),
        ("COLLEGE", COLLEGE_NAME),
    ]
    cx = 56
    for label, value in cards:
        d.rounded_rectangle((cx, 820, cx + 380, 970), radius=14, fill=(14, 12, 10, 210), outline=(*LINE, 140), width=2)
        d.text((cx + 24, 840), label, font=font(FONT_BODY_SB, 18), fill=AMBER)
        for i, line in enumerate(wrap(d, value, font(FONT_BODY_B, 26), 330)[:2]):
            d.text((cx + 24, 875 + i * 32), line, font=font(FONT_BODY_B, 26), fill=CREAM)
        cx += 400

    # Right hazard icons reused from title slide assets
    icons = [
        (ASSETS / "icons" / "heating.png", "Spontaneous heating"),
        (ASSETS / "icons" / "gas.png", "Gas emission"),
        (ASSETS / "icons" / "vent.png", "Ventilation failure"),
    ]
    iy = 220
    for path, label in icons:
        if path.exists():
            icon = Image.open(path).convert("RGBA").resize((96, 96), Image.Resampling.LANCZOS)
            d.rounded_rectangle((1400, iy, 1840, iy + 120), radius=16, fill=(14, 12, 10, 200), outline=(*LINE, 120), width=2)
            im.alpha_composite(icon, (1420, iy + 12))
            d.text((1540, iy + 40), label, font=font(FONT_BODY_SB, 26), fill=CREAM)
        iy += 150

    footer(d, 1)
    return save_slide(im.convert("RGB"), "01_title.png")


def slide_02_problem() -> Path:
    # Use disaster collage as dominant visual plane with left content panel
    collage = Image.open(REPO / "artifacts" / "jharkhand-mining-disasters-collage-slide2.jpg").convert("RGB")
    collage = collage.resize((W, H), Image.Resampling.LANCZOS)
    collage = ImageEnhance.Brightness(collage).enhance(0.55)
    im = collage.convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")

    d.rounded_rectangle((48, 48, 860, 1030), radius=20, fill=(10, 8, 7, 230), outline=(*LINE, 140), width=2)
    section_label(d, 84, 84, "Problem & Opportunity")
    d.text((84, 140), "Underground coal mines\nstill fail too late.", font=font(FONT_TITLE, 48), fill=CREAM)

    items = [
        "Problem: Spontaneous heating, CH4 seepage, and ventilation failure escalate into explosions, toxic poisoning, and mass evacuations.",
        "Target customer: Underground coal operators, mine safety officers, and state mining agencies.",
        "Pain points: Reactive alarms, limited multi-gas context, delayed central visibility.",
        "Opportunity: Predictive multi-gas AI on wearable helmets with a Central Monitoring Unit.",
        "Why now: Documented disasters in Jharkhand, Jharia, and Chasnala show the human cost of late detection.",
    ]
    bullet_block(d, 84, 300, items, 720, size=26, gap=18)
    footer(d, 2)
    return save_slide(im.convert("RGB"), "02_problem_opportunity.png")


def slide_03_solution() -> Path:
    # Reuse the existing sensor/CMU slide as the solution visual
    src = ROOT / "sensor_node_slide.png"
    im = Image.open(src).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    # Top banner remap to PitchFund "Solution"
    d.rounded_rectangle((40, 24, 620, 96), radius=12, fill=(10, 8, 7, 230), outline=(*AMBER, 180), width=2)
    d.text((60, 38), "SOLUTION", font=font(FONT_BODY_SB, 20), fill=AMBER)
    d.text((60, 62), "AI Mining Safety Helmet + CMU", font=font(FONT_BODY_B, 28), fill=CREAM)
    footer(d, 3)
    return save_slide(im.convert("RGB"), "03_solution.png")


def slide_04_business() -> Path:
    im = bg_base(0.4).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    section_label(d, 56, 56, "Business Model & Go-to-Market")
    d.text((56, 110), "Create value at the face.\nCapture value at the fleet.", font=font(FONT_TITLE, 46), fill=CREAM)

    blocks = [
        ("Revenue Model", [
            "Hardware + software: helmet sensor kit + CMU license",
            "Annual SaaS for monitoring, alerts, and compliance logs",
            "Pilot-to-deploy contracts with mine operators",
        ]),
        ("Pricing Strategy", [
            "Pilot: fixed-fee PoC (1-2 faces / 30-90 days)",
            "Per-helmet subscription after validation",
            "Enterprise CMU seat licensing for control rooms",
        ]),
        ("Acquisition Channels", [
            "Mining safety conferences & DGMS-facing demos",
            "Coal PSU / contractor partnerships",
            "University + incubator referrals (PitchFund)",
        ]),
        ("Growth Plan", [
            "Jharkhand / India underground coal first",
            "Expand gases + predictive models by hazard class",
            "Regional CMU rollouts > multi-mine dashboards",
        ]),
    ]
    positions = [(56, 280), (980, 280), (56, 640), (980, 640)]
    for (title, items), (x, y) in zip(blocks, positions):
        d.rounded_rectangle((x, y, x + 880, y + 320), radius=16, fill=(14, 12, 10, 215), outline=(*LINE, 130), width=2)
        d.text((x + 28, y + 24), title, font=font(FONT_BODY_B, 28), fill=AMBER)
        bullet_block(d, x + 28, y + 80, items, 800, size=24, gap=10)

    footer(d, 4)
    return save_slide(im.convert("RGB"), "04_business_gtm.png")


def slide_05_market() -> Path:
    im = bg_base(0.4).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    section_label(d, 56, 56, "Market Analysis & Competitive Landscape")
    d.text((56, 110), "Where we play. How we win.", font=font(FONT_TITLE, 48), fill=CREAM)

    # TAM SAM SOM cards
    markets = [
        ("TAM", "Global mine digital safety & gas monitoring", "Broad industrial safety tech spend"),
        ("SAM", "Underground coal gas monitoring (India + peers)", "Wearables + control-room software"),
        ("SOM", "Jharkhand / India pilot cluster (3-5 years)", "Helmet fleets + CMU seats"),
    ]
    x = 56
    for label, a, b in markets:
        d.rounded_rectangle((x, 220, x + 580, 430), radius=16, fill=(14, 12, 10, 215), outline=(*AMBER, 120), width=2)
        d.text((x + 28, 244), label, font=font(FONT_TITLE, 40), fill=AMBER)
        for i, line in enumerate(wrap(d, a, font(FONT_BODY_B, 24), 520)):
            d.text((x + 28, 310 + i * 28), line, font=font(FONT_BODY_B, 24), fill=CREAM)
        d.text((x + 28, 380), b, font=font(FONT_BODY, 22), fill=MUTED)
        x += 610

    # Competition
    d.rounded_rectangle((56, 480, 1860, 980), radius=16, fill=(14, 12, 10, 215), outline=(*LINE, 130), width=2)
    d.text((84, 510), "Competitive Positioning", font=font(FONT_BODY_B, 30), fill=AMBER)
    cols = [
        ("Legacy fixed sensors", "Site-wired, limited predictive AI, slow mobility"),
        ("Generic IoT wearables", "Not mining-hardened; weak multi-gas CMU context"),
        ("Thewakas Helmet + CMU", "Face-level multi-gas + Isolation Forest + early evacuation workflow"),
    ]
    cx = 84
    for title, body in cols:
        d.text((cx, 580), title, font=font(FONT_BODY_B, 26), fill=CREAM)
        yy = 630
        for line in wrap(d, body, font(FONT_BODY, 24), 520):
            d.text((cx, yy), line, font=font(FONT_BODY, 24), fill=MUTED)
            yy += 32
        cx += 580

    d.text((84, 860), "Differentiators: predictive multi-gas (CO / CH4 / CO2 / O2), helmet form-factor, CMU risk gauge, software PoC ready for pitch demos.", font=font(FONT_BODY, 24), fill=AMBER_SOFT)
    footer(d, 5)
    return save_slide(im.convert("RGB"), "05_market_competition.png")


def slide_06_traction() -> Path:
    im = bg_base(0.4).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    section_label(d, 56, 56, "Traction & Validation")
    d.text((56, 110), "Software PoC ready for investor demo.", font=font(FONT_TITLE, 46), fill=CREAM)

    metrics = [
        ("1,200+", "Simulated multi-gas readings"),
        ("3 gases", "CH4 / CO / CO2 core model"),
        ("3 statuses", "Safe / Warning / Critical"),
        ("Colab", "Laptop-only live demo"),
    ]
    x = 56
    for big, small in metrics:
        d.rounded_rectangle((x, 220, x + 430, 420), radius=16, fill=(14, 12, 10, 220), outline=(*AMBER, 140), width=2)
        d.text((x + 28, 260), big, font=font(FONT_TITLE, 56), fill=AMBER)
        d.text((x + 28, 350), small, font=font(FONT_BODY, 26), fill=CREAM)
        x += 460

    items = [
        "Isolation Forest anomaly detection trained on scaled CH4/CO/CO2 features.",
        "Gradual hazard ramps designed for early-warning narrative (methane seep, combustion, ventilation failure).",
        "CMU-style dashboard artifacts: gas charts, alert feed, status tiles.",
        "Next validation: field pilot with ESP32 helmet node + wireless uplink to CMU.",
        "Product milestone: software PoC complete - READY FOR PITCH.",
    ]
    d.rounded_rectangle((56, 470, 1860, 980), radius=16, fill=(14, 12, 10, 215), outline=(*LINE, 130), width=2)
    bullet_block(d, 90, 510, items, 1680, size=28, gap=16)
    footer(d, 6)
    return save_slide(im.convert("RGB"), "06_traction.png")


def slide_07_financials() -> Path:
    im = bg_base(0.4).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    section_label(d, 56, 56, "Financial Overview")
    d.text((56, 110), "Assumptions-first path to viability.", font=font(FONT_TITLE, 46), fill=CREAM)
    d.text((56, 180), "Illustrative projections for PitchFund - replace with your model before Q&A.", font=font(FONT_BODY, 24), fill=MUTED)

    years = [
        ("Y1", "Pilots", "INR 0.4-0.8 Cr", "3-5 mine pilots"),
        ("Y2", "Deploy", "INR 2-4 Cr", "Fleet subscriptions"),
        ("Y3", "Scale", "INR 6-10 Cr", "Multi-state CMUs"),
    ]
    x = 56
    for yr, stage, rev, note in years:
        d.rounded_rectangle((x, 250, x + 580, 520), radius=16, fill=(14, 12, 10, 220), outline=(*LINE, 130), width=2)
        d.text((x + 28, 280), yr, font=font(FONT_TITLE, 42), fill=AMBER)
        d.text((x + 28, 350), stage, font=font(FONT_BODY_B, 30), fill=CREAM)
        d.text((x + 28, 410), rev, font=font(FONT_TITLE, 40), fill=AMBER_SOFT)
        d.text((x + 28, 470), note, font=font(FONT_BODY, 24), fill=MUTED)
        x += 610

    cost = [
        "Cost structure: hardware BOM, firmware/AI, CMU cloud/on-prem ops, field support.",
        "Unit economics: target payback within one avoided incident cycle for a mid-size face.",
        "Break-even: after pilot conversion ≥40% and SaaS attach on CMU seats.",
        "Key assumptions: regulatory openness to wearable gas AI; PSU procurement cycles; sensor reliability underground.",
    ]
    d.rounded_rectangle((56, 570, 1860, 980), radius=16, fill=(14, 12, 10, 215), outline=(*LINE, 130), width=2)
    bullet_block(d, 90, 610, cost, 1680, size=28, gap=14)
    footer(d, 7)
    return save_slide(im.convert("RGB"), "07_financials.png")


def slide_08_ask_team() -> Path:
    im = bg_base(0.4).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    section_label(d, 56, 56, "Funding Ask & Team")
    d.text((56, 110), "Capital to move from PoC to pilots.", font=font(FONT_TITLE, 46), fill=CREAM)

    d.rounded_rectangle((56, 220, 920, 980), radius=16, fill=(14, 12, 10, 220), outline=(*AMBER, 150), width=2)
    d.text((90, 260), "Funding Ask", font=font(FONT_BODY_B, 32), fill=AMBER)
    d.text((90, 320), "INR X Cr seed / pre-seed", font=font(FONT_TITLE, 44), fill=CREAM)
    d.text((90, 390), "(set your exact ask)", font=font(FONT_BODY, 24), fill=MUTED)
    ask_items = [
        "40% Hardware pilots (helmet nodes, sensors, ESP32)",
        "25% AI / firmware / CMU productization",
        "20% Field trials & safety certifications",
        "15% GTM, ops, and runway",
    ]
    bullet_block(d, 90, 460, ask_items, 760, size=26, gap=14)
    d.text((90, 860), "Milestones: 2 pilots > certified node > paid fleet.", font=font(FONT_BODY_SB, 24), fill=AMBER_SOFT)

    d.rounded_rectangle((980, 220, 1860, 980), radius=16, fill=(14, 12, 10, 220), outline=(*LINE, 130), width=2)
    d.text((1020, 260), "Team", font=font(FONT_BODY_B, 32), fill=AMBER)
    roles = [
        ("Founder / CEO", "Vision, partnerships, PitchFund lead"),
        ("CTO / AI", "Anomaly models, CMU software"),
        ("Hardware Lead", "Helmet node, sensors, ESP32"),
        ("Mining Advisor", "Safety ops, regulatory path"),
    ]
    yy = 340
    for role, desc in roles:
        d.text((1020, yy), role, font=font(FONT_BODY_B, 28), fill=CREAM)
        d.text((1020, yy + 40), desc, font=font(FONT_BODY, 24), fill=MUTED)
        yy += 120
    d.text((1020, 900), f"{TEAM_NAME}  /  {COLLEGE_NAME}", font=font(FONT_BODY, 22), fill=DIM)
    footer(d, 8)
    return save_slide(im.convert("RGB"), "08_funding_team.png")


def slide_09_vision() -> Path:
    im = bg_base(0.38).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    section_label(d, 56, 56, "Vision, Roadmap & Closing")
    d.text((56, 110), "From Colab PoC to mine-wide early evacuation.", font=font(FONT_TITLE, 44), fill=CREAM)

    steps = [
        ("Now", "Software PoC", "Colab demo, charts, CMU mock"),
        ("Next", "Helmet pilot", "ESP32 node + wireless uplink"),
        ("Then", "Certified fleet", "CMU seats + compliance logs"),
        ("Beyond", "Multi-mine AI", "Cross-site hazard intelligence"),
    ]
    x = 56
    for label, title, body in steps:
        d.rounded_rectangle((x, 240, x + 430, 520), radius=16, fill=(14, 12, 10, 220), outline=(*LINE, 130), width=2)
        d.text((x + 28, 270), label.upper(), font=font(FONT_BODY_SB, 20), fill=AMBER)
        d.text((x + 28, 320), title, font=font(FONT_TITLE, 34), fill=CREAM)
        for i, line in enumerate(wrap(d, body, font(FONT_BODY, 24), 360)):
            d.text((x + 28, 400 + i * 30), line, font=font(FONT_BODY, 24), fill=MUTED)
        x += 460

    d.rounded_rectangle((56, 580, 1860, 980), radius=16, fill=(14, 12, 10, 225), outline=(*AMBER, 160), width=2)
    d.text((90, 620), "Why Thewakas", font=font(FONT_BODY_B, 30), fill=AMBER)
    closing = [
        "Real hazards. Predictive detection. Faster evacuation.",
        "Key takeaway: multi-gas AI at the helmet + CMU visibility before critical thresholds.",
        "Contact: add email / phone / LinkedIn for Q&A.",
        "Thank you - questions welcome.",
    ]
    bullet_block(d, 90, 680, closing, 1680, size=28, gap=14)
    footer(d, 9)
    return save_slide(im.convert("RGB"), "09_vision_closing.png")


def build_pptx(slide_paths: list[Path], out_pptx: Path) -> None:
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W_IN)
    prs.slide_height = Inches(SLIDE_H_IN)
    blank = prs.slide_layouts[6]
    for path in slide_paths:
        slide = prs.slides.add_slide(blank)
        slide.shapes.add_picture(str(path), Emu(0), Emu(0), width=prs.slide_width, height=prs.slide_height)
    out_pptx.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_pptx))


def build_pdf(slide_paths: list[Path], out_pdf: Path) -> None:
    images = [Image.open(p).convert("RGB") for p in slide_paths]
    images[0].save(out_pdf, save_all=True, append_images=images[1:], resolution=150)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    slides = [
        slide_01_title(),
        slide_02_problem(),
        slide_03_solution(),
        slide_04_business(),
        slide_05_market(),
        slide_06_traction(),
        slide_07_financials(),
        slide_08_ask_team(),
        slide_09_vision(),
    ]
    pptx = ROOT / "Thewakas_PitchFund_Deck.pptx"
    pdf = ROOT / "Thewakas_PitchFund_Deck.pdf"
    build_pptx(slides, pptx)
    build_pdf(slides, pdf)

    # Copy key artifacts for review
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    for p in slides:
        Image.open(p).save(ARTIFACTS / p.name)
    import shutil

    shutil.copy2(pptx, ARTIFACTS / pptx.name)
    shutil.copy2(pdf, ARTIFACTS / pdf.name)
    print("Wrote", pptx)
    print("Wrote", pdf)
    print("Slides:", len(slides))


if __name__ == "__main__":
    main()
