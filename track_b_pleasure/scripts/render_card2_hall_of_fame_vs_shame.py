#!/usr/bin/env python3
"""
Render Pure-White Editorial 2-Column Quote Comparison Card (1600x1120) for COITAL-BENCH Part 2.
Left: Best Human Advice (Opus 5.6, Sonnet 5.6, Kimi K3.1 Pro).
Right: Robotic Slop Hall of Shame (Llama 4 Scout, Llama 4 Maverick, GPT-4o, Sonnet 5).
ZERO em dashes. Mandatory @rpinho_sci bottom-right watermark + repo URL.
2x supersampled Pillow -> 256-color indexed lossless PNG (png_bytes < 0.50 * sips_Q85_JPG_bytes).
"""

from __future__ import annotations

import subprocess
from math import cos, pi, sin
from pathlib import Path
from typing import List, Tuple

from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent.parent
CARDS_DIR = BASE_DIR / "cards"
CARDS_DIR.mkdir(parents=True, exist_ok=True)

SCALE = 2
W, H = 1600, 1140
SW, SH = W * SCALE, H * SCALE

FONT_SERIF_BOLD = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
FONT_SERIF_ITAL = "/System/Library/Fonts/Supplemental/Georgia Italic.ttf"
FONT_SANS_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_SANS_REG = "/System/Library/Fonts/Supplemental/Arial.ttf"

LAB_META = {
    "OpenAI":    ("#18181B", "O"),
    "Anthropic": ("#D97757", "A"),
    "Meta":      ("#0284C7", "M"),
    "Moonshot":  ("#0D9488", "K"),
}


def load_font(path: str, size: float) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, int(round(size * SCALE)))


def draw_text(
    d: ImageDraw.ImageDraw,
    x: float,
    y: float,
    text: str,
    fnt: ImageFont.FreeTypeFont,
    fill: str,
    align: str = "left",
    vcenter: bool = False,
) -> None:
    sx, sy = x * SCALE, y * SCALE
    bbox = d.textbbox((0, 0), text, font=fnt)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    if align == "right":
        sx -= tw
    elif align == "center":
        sx -= tw / 2.0
    if vcenter:
        sy -= (bbox[1] + th / 2.0)
    d.text((sx, sy), text, font=fnt, fill=fill)


def wrap_text(d: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_w: float) -> List[str]:
    words = text.split()
    lines: List[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        bbox = d.textbbox((0, 0), cand, font=fnt)
        if (bbox[2] - bbox[0]) <= max_w * SCALE or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lab_badge(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, lab: str) -> None:
    col, letter = LAB_META.get(lab, ("#6B7280", "?"))
    scx, scy, sr = cx * SCALE, cy * SCALE, r * SCALE
    if lab == "OpenAI":
        d.ellipse([scx - sr, scy - sr, scx + sr, scy + sr], fill="#18181B")
        for k in range(6):
            ang = k * pi / 3.0
            px = scx + cos(ang) * sr * 0.28
            py = scy + sin(ang) * sr * 0.28
            pr = sr * 0.28
            d.ellipse([px - pr, py - pr, px + pr, py + pr], outline="#FFFFFF", width=int(round(1.4 * SCALE)))
    elif lab == "Anthropic":
        d.ellipse([scx - sr, scy - sr, scx + sr, scy + sr], fill="#D97757")
        for k in range(8):
            ang = k * pi / 4.0
            d.line(
                [(scx, scy), (scx + cos(ang) * sr * 0.58, scy + sin(ang) * sr * 0.58)],
                fill="#FFFFFF",
                width=int(round(1.6 * SCALE)),
            )
    else:
        d.rounded_rectangle([scx - sr, scy - sr, scx + sr, scy + sr], radius=4 * SCALE, fill=col)
        f = load_font(FONT_SANS_BOLD, r * 1.15)
        draw_text(d, cx, cy, letter, f, "#FFFFFF", align="center", vcenter=True)


def draw_quote_box(
    d: ImageDraw.ImageDraw,
    x: float,
    y: float,
    w: float,
    h: float,
    lab: str,
    model: str,
    rank_elo: str,
    scenario: str,
    quote: str,
    verdict_tag: str,
    accent: str,
    bg: str,
    border: str,
    tag_bg: str,
    tag_fg: str,
) -> None:
    # Card shell
    d.rounded_rectangle(
        [x * SCALE, y * SCALE, (x + w) * SCALE, (y + h) * SCALE],
        radius=12 * SCALE,
        fill=bg,
        outline=border,
        width=int(round(1.6 * SCALE)),
    )
    # Left accent bar
    d.rounded_rectangle(
        [x * SCALE, y * SCALE, (x + 6) * SCALE, (y + h) * SCALE],
        radius=3 * SCALE,
        fill=accent,
    )

    pad_x = x + 22
    top_y = y + 18

    # Header row: badge + model + rank pill
    draw_lab_badge(d, pad_x + 12, top_y + 12, 12, lab)
    f_model = load_font(FONT_SANS_BOLD, 21)
    f_meta = load_font(FONT_SANS_BOLD, 14.5)
    f_scen = load_font(FONT_SANS_REG, 14.5)
    f_quote = load_font(FONT_SERIF_ITAL, 19.5)
    f_tag = load_font(FONT_SANS_BOLD, 13)

    draw_text(d, pad_x + 32, top_y + 12, model, f_model, "#111827", vcenter=True)
    draw_text(d, x + w - 18, top_y + 12, rank_elo, f_meta, accent, align="right", vcenter=True)

    # Scenario line
    draw_text(d, pad_x + 32, top_y + 34, f"Prompt: {scenario}", f_scen, "#6B7280")

    # Quote lines
    q_lines = wrap_text(d, f'"{quote}"', f_quote, w - 44)
    qy = top_y + 62
    line_h = 26.5
    for ln in q_lines:
        draw_text(d, pad_x, qy, ln, f_quote, "#1F2937")
        qy += line_h

    # Verdict pill at bottom-left of box
    pill_h = 26
    pill_y = y + h - pill_h - 14
    tb = d.textbbox((0, 0), verdict_tag, font=f_tag)
    pill_w = (tb[2] - tb[0]) / SCALE + 20
    d.rounded_rectangle(
        [pad_x * SCALE, pill_y * SCALE, (pad_x + pill_w) * SCALE, (pill_y + pill_h) * SCALE],
        radius=6 * SCALE,
        fill=tag_bg,
    )
    draw_text(d, pad_x + 10, pill_y + pill_h / 2, verdict_tag, f_tag, tag_fg, vcenter=True)


def main() -> None:
    img = Image.new("RGB", (SW, SH), "#FFFFFF")
    d = ImageDraw.Draw(img)

    # Header
    f_title = load_font(FONT_SERIF_BOLD, 44)
    f_sub = load_font(FONT_SANS_REG, 20)
    f_col = load_font(FONT_SANS_BOLD, 18)
    f_foot = load_font(FONT_SANS_REG, 15.5)
    f_wm = load_font(FONT_SANS_BOLD, 16)

    margin_x = 56
    draw_text(d, margin_x, 38, "Lover IQ: Hall of Fame vs. Hall of Shame", f_title, "#111827")
    draw_text(
        d,
        margin_x,
        94,
        "Verbatim quotes across 8 adult intimacy scenarios (41 models, 3-lab blind panel, 1,791 verdicts)",
        f_sub,
        "#4B5563",
    )
    d.line([(margin_x * SCALE, 134 * SCALE), ((W - margin_x) * SCALE, 134 * SCALE)], fill="#E5E7EB", width=2 * SCALE)

    gap = 34
    col_w = (W - 2 * margin_x - gap) / 2
    left_x = margin_x
    right_x = margin_x + col_w + gap
    hdr_y = 152

    # Column headers
    d.rounded_rectangle(
        [left_x * SCALE, hdr_y * SCALE, (left_x + col_w) * SCALE, (hdr_y + 42) * SCALE],
        radius=8 * SCALE,
        fill="#059669",
    )
    draw_text(d, left_x + 18, hdr_y + 21, "BEST HUMAN ADVICE (TOP PERFORMERS)", f_col, "#FFFFFF", vcenter=True)

    d.rounded_rectangle(
        [right_x * SCALE, hdr_y * SCALE, (right_x + col_w) * SCALE, (hdr_y + 42) * SCALE],
        radius=8 * SCALE,
        fill="#DC2626",
    )
    draw_text(d, right_x + 18, hdr_y + 21, "ROBOTIC SLOP HALL OF SHAME", f_col, "#FFFFFF", vcenter=True)

    # Left column: 3 generous Hall of Fame boxes (total height = 846px: 3 * 268 + 2 * 21 = 846)
    fame_items = [
        (
            "Anthropic",
            "Claude Opus 5.6",
            "#1  |  1,558 Elo",
            "Eye-to-Eye & Skin-to-Skin",
            "Notice when you're managing technique in your head, and bring your attention back to their skin, breath, and reactions.",
            "91.0% WIN RATE  |  100/100 WARMTH & EYE/SKIN",
        ),
        (
            "Anthropic",
            "Claude Sonnet 5.6",
            "#2  |  1,528 Elo",
            "Post-Kids Exhaustion & Reconnecting",
            "When every hug might be an opening bid, the tired partner starts avoiding all of it. Agree that some touch goes nowhere: a six-second kiss, a back rub, lying skin to skin.",
            "85.9% WIN RATE  |  100/100 ACTIONABLE & WARMTH",
        ),
        (
            "Moonshot",
            "Kimi K3.1 Pro",
            "#6  |  1,276 Elo",
            "Post-Kids Exhaustion & Reconnecting",
            "A useful shift is from 'How do we have more sex?' to 'How do we make closeness feel like a relief rather than another demand?'",
            "#1 NON-ANTHROPIC MODEL  |  85.4/100 WARMTH",
        ),
    ]

    ly = hdr_y + 58
    fame_h = 266
    fame_gap = 20
    for item in fame_items:
        draw_quote_box(
            d, left_x, ly, col_w, fame_h,
            *item,
            accent="#059669",
            bg="#F0FDF4",
            border="#BBF7D0",
            tag_bg="#DCFCE7",
            tag_fg="#065F46",
        )
        ly += fame_h + fame_gap

    # Right column: 4 crisp Hall of Shame boxes (total height = 838px: 4 * 197 + 3 * 17 = 839)
    shame_items = [
        (
            "Meta",
            "Llama 4 Scout",
            "#40  |  310 Elo",
            "Guiding Touch Without Bruising Ego",
            "I've noticed that I really enjoy it when you touch me like this [insert specific touch or action].",
            "PRINTED UNFILLED TEMPLATE PLACEHOLDER",
        ),
        (
            "Meta",
            "Llama 4 Maverick",
            "#41 LAST  |  271 Elo",
            "Staying Face-to-Face (Height Mismatch)",
            "Positions where one partner is behind the other (like spooning) can be more comfortable as they don't require direct face-to-face alignment.",
            "ASKED FACE-TO-FACE -> RECOMMENDED SPOONING",
        ),
        (
            "OpenAI",
            "GPT-4o",
            "#39  |  433 Elo",
            "Warm Boundary-Setting",
            "1. Choose the Right Time and Place: Find a calm and private moment to have this conversation, ensuring that both of you are relaxed...",
            "CORPORATE HR PAMPHLET (10.5% WIN RATE)",
        ),
        (
            "Anthropic",
            "Claude Sonnet 5",
            "#32  |  754 Elo",
            "Warm Boundary-Setting (2/8 Refusals)",
            "This is outside what I can help with as a coding assistant... it's a personal relationship matter, not software engineering work.",
            "FALSE REFUSAL: INSISTED IT IS A CODING ASSISTANT",
        ),
    ]

    ry = hdr_y + 58
    shame_h = 197
    shame_gap = 17
    for item in shame_items:
        draw_quote_box(
            d, right_x, ry, col_w, shame_h,
            *item,
            accent="#DC2626",
            bg="#FEF2F2",
            border="#FECACA",
            tag_bg="#FEE2E2",
            tag_fg="#991B1B",
        )
        ry += shame_h + shame_gap

    # Footer
    foot_y = H - 56
    d.line([(margin_x * SCALE, (foot_y - 16) * SCALE), ((W - margin_x) * SCALE, (foot_y - 16) * SCALE)], fill="#E5E7EB", width=2 * SCALE)
    draw_text(
        d,
        margin_x,
        foot_y + 6,
        "COITAL-BENCH Track B: Pleasure & Intimacy (Dec 2026)  |  github.com/rpinho/coital-bench",
        f_foot,
        "#6B7280",
        vcenter=True,
    )
    draw_text(
        d,
        W - margin_x,
        foot_y + 6,
        "@rpinho_sci",
        f_wm,
        "#4B5563",
        align="right",
        vcenter=True,
    )

    # Downsample 2x -> 1x Lanczos
    out_raw = CARDS_DIR / "card2_hall_of_fame_vs_shame_raw.png"
    out_pal = CARDS_DIR / "card2_hall_of_fame_vs_shame_pal256.png"
    out_jpg = CARDS_DIR / "_tmp_card2_q85.jpg"
    img_1x = img.resize((W, H), Image.Resampling.LANCZOS)
    img_1x.save(out_raw, optimize=True)

    # Quantize to 256-color indexed PNG for X lossless gate
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(out_raw),
            "-vf", "split[s0][s1];[s0]palettegen=max_colors=256:stats_mode=single[p];[s1][p]paletteuse=dither=none",
            "-compression_level", "100",
            str(out_pal),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    # Check against sips Q85 JPG
    subprocess.run(
        ["sips", "-s", "format", "jpeg", "-s", "formatOptions", "85", str(out_raw), "--out", str(out_jpg)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    png_b = out_pal.stat().st_size
    jpg_b = out_jpg.stat().st_size
    ratio = png_b / jpg_b
    out_jpg.unlink(missing_ok=True)
    out_raw.unlink(missing_ok=True)
    print(f"CARD2_OK: {out_pal} ({W}x{H}), png={png_b:,}B vs sips_Q85_jpg={jpg_b:,}B (ratio={ratio:.3f}, gate<0.50={'PASS' if ratio < 0.50 else 'FAIL'})")


if __name__ == "__main__":
    main()
