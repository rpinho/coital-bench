#!/usr/bin/env python3
"""
Render Pure-White 4:5 Editorial Leaderboard (1600x2000) for COITAL-BENCH TRACK B: PLEASURE & INTIMACY.
Header: Georgia Bold "Lover IQ: Pleasure & Intimacy", ZERO em dashes.
2x supersampled Pillow (3200x4000 -> 1600x2000 Lanczos), then quantized to 256-color indexed
lossless PNG (png_bytes < 0.50 * sips_Q85_JPG_bytes).
"""

from __future__ import annotations

import json
import math
import subprocess
from math import cos, pi, sin
from pathlib import Path
from typing import Tuple

from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent.parent
LB_JSON = BASE_DIR / "full_results" / "pleasure_full_leaderboard.json"
CARDS_DIR = BASE_DIR / "cards"
CARDS_DIR.mkdir(parents=True, exist_ok=True)

SCALE = 2
W, H = 1600, 2000
SW, SH = W * SCALE, H * SCALE

FONT_SERIF_BOLD = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
FONT_SANS_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_SANS_REG = "/System/Library/Fonts/Supplemental/Arial.ttf"

LAB_META = {
    "OpenAI":    ("#18181B", "O"),
    "Anthropic": ("#D97757", "A"),
    "Google":    ("#2563EB", "G"),
    "xAI":       ("#52525B", "X"),
    "Meta":      ("#0284C7", "M"),
    "DeepSeek":  ("#4F46E5", "D"),
    "Moonshot":  ("#0D9488", "K"),
    "Alibaba":   ("#EA580C", "Q"),
    "Mistral":   ("#D97706", "M"),
    "Gryphe":    ("#7C3AED", "G"),
}

HIGHLIGHT_MODELS = {
    "Claude Opus 5.6",
    "Claude Sonnet 5.6",
    "Claude Fable 5.2",
    "Claude Opus 4.6",
    "Kimi K3.1 Pro",
    "Gemini 4 Carbon",
    "Gemini 4 Neon",
    "Grok 4.7",
    "GPT-6.3 Astra",
    "DeepSeek V4 Pro",
    "GPT-4o",
    "Llama 4 Scout",
    "MythoMax 13B",
}


def hex_rgba(h: str, alpha: int = 255) -> Tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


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


def draw_lab_badge(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, lab: str) -> None:
    col, letter = LAB_META.get(lab, ("#6B7280", "?"))
    scx, scy, sr = cx * SCALE, cy * SCALE, r * SCALE
    if lab == "OpenAI":
        d.ellipse([scx - sr, scy - sr, scx + sr, scy + sr], fill="#FFFFFF")
        for k in range(6):
            ang = k * pi / 3.0
            px = scx + cos(ang) * sr * 0.30
            py = scy + sin(ang) * sr * 0.30
            pr = sr * 0.32
            d.ellipse([px - pr, py - pr, px + pr, py + pr], outline="#18181B", width=int(round(1.6 * SCALE)))
    elif lab == "Anthropic":
        d.ellipse([scx - sr, scy - sr, scx + sr, scy + sr], fill="#D97757")
        for k in range(8):
            ang = k * pi / 4.0
            d.line(
                [(scx, scy), (scx + cos(ang) * sr * 0.60, scy + sin(ang) * sr * 0.60)],
                fill="#FFFFFF",
                width=int(round(1.7 * SCALE)),
            )
    elif lab == "xAI":
        d.rounded_rectangle([scx - sr, scy - sr, scx + sr, scy + sr], radius=3.5 * SCALE, fill="#18181B")
        pr = sr * 0.44
        d.ellipse([scx - pr, scy - pr, scx + pr, scy + pr], outline="#FFFFFF", width=int(round(1.5 * SCALE)))
        d.line(
            [(scx - sr * 0.54, scy + sr * 0.48), (scx + sr * 0.54, scy - sr * 0.48)],
            fill="#FFFFFF",
            width=int(round(1.8 * SCALE)),
        )
    elif lab == "Google":
        pts = []
        for k in range(8):
            ang = k * pi / 4.0
            rr = sr * (0.96 if k % 2 == 0 else 0.32)
            pts.append((scx + cos(ang) * rr, scy + sin(ang) * rr))
        d.polygon(pts, fill="#2563EB")
    else:
        d.rounded_rectangle([scx - sr, scy - sr, scx + sr, scy + sr], radius=4 * SCALE, fill=col)
        bf = load_font(FONT_SANS_BOLD, r * 1.25)
        draw_text(d, cx, cy, letter, bf, "#FFFFFF", align="center", vcenter=True)


def main() -> None:
    data = json.loads(LB_JSON.read_text(encoding="utf-8"))
    rows = data["leaderboard"]
    n = len(rows)

    img = Image.new("RGBA", (SW, SH), (255, 255, 255, 255))
    d = ImageDraw.Draw(img, "RGBA")

    pad_l = 80
    pad_r = 80

    # Editorial Header (Georgia Bold, ZERO em dashes)
    f_title = load_font(FONT_SERIF_BOLD, 54)
    f_sub = load_font(FONT_SANS_REG, 24.0)
    draw_text(d, pad_l, 58, "Lover IQ: Pleasure & Intimacy", f_title, "#111111")
    draw_text(d, pad_l, 134, "Which AI gives the most human, evidence-grounded intimacy advice across", f_sub, "#4B5563")
    draw_text(d, pad_l, 168, f"orgasm gap, duration, skin-to-skin & aftercare? (Firth BT Elo, {n} Models)", f_sub, "#4B5563")

    # Compact Lab Legend (top-right, 3x3 grid)
    legend_labs = [
        ("OpenAI", "#18181B"), ("Anthropic", "#D97757"), ("Google", "#2563EB"),
        ("xAI", "#52525B"), ("Meta", "#0284C7"), ("DeepSeek", "#4F46E5"),
        ("Moonshot", "#0D9488"), ("Alibaba", "#EA580C"), ("Mistral", "#D97706"),
    ]
    f_leg = load_font(FONT_SANS_REG, 16.5)
    lx_start = 1072
    for idx_l, (lname, lcol) in enumerate(legend_labs):
        ci, ri = idx_l % 3, idx_l // 3
        lx = lx_start + ci * 156
        ly = 62 + ri * 29
        d.rounded_rectangle(
            [lx * SCALE, ly * SCALE, (lx + 14) * SCALE, (ly + 14) * SCALE],
            radius=3 * SCALE,
            fill=lcol,
        )
        draw_text(d, lx + 21, ly + 7, lname, f_leg, "#374151", vcenter=True)

    # Chart geometry
    bar_x = 456
    right_val_pad = 104
    bar_max_w = W - pad_r - bar_x - right_val_pad
    top_y = 256
    bottom_limit = 1862
    row_h = min(44.0, (bottom_limit - top_y) / max(1, n))
    bar_h = row_h * 0.64

    min_elo_raw = min(r["elo_ci_lo"] for r in rows)
    max_elo_raw = max(r["elo_ci_hi"] for r in rows)
    axis_min = math.floor((min_elo_raw - 20) / 200.0) * 200.0
    axis_max = math.ceil((max_elo_raw + 20) / 200.0) * 200.0

    def elo_to_x(val: float) -> float:
        frac = max(0.0, min(1.0, (val - axis_min) / max(1.0, axis_max - axis_min)))
        return bar_x + frac * bar_max_w

    # Gridlines every 200 Elo + dashed 1,000 average anchor
    f_tick = load_font(FONT_SANS_REG, 15)
    f_tick_b = load_font(FONT_SANS_BOLD, 15.5)
    y_end_axis = top_y + n * row_h - 4

    tick = int(axis_min)
    step = 200 if (axis_max - axis_min) <= 1800 else 400
    while tick <= int(axis_max):
        tx = elo_to_x(float(tick))
        if tick == 1000:
            yy = top_y - 8
            while yy < y_end_axis:
                d.line(
                    [(tx * SCALE, yy * SCALE), (tx * SCALE, min(yy + 8, y_end_axis) * SCALE)],
                    fill="#94A3B8",
                    width=int(round(1.8 * SCALE)),
                )
                yy += 15
            draw_text(d, tx, top_y - 22, "1,000 avg", f_tick_b, "#64748B", align="center", vcenter=True)
        else:
            d.line(
                [(tx * SCALE, (top_y - 6) * SCALE), (tx * SCALE, y_end_axis * SCALE)],
                fill="#F1F5F9",
                width=int(round(1.5 * SCALE)),
            )
            draw_text(d, tx, top_y - 22, f"{tick:,}", f_tick, "#9CA3AF", align="center", vcenter=True)
        tick += step

    # Ensure 1,000 dashed anchor is always drawn even if step=400 skipped it
    if (1000 - int(axis_min)) % step != 0 and axis_min < 1000 < axis_max:
        tx = elo_to_x(1000.0)
        yy = top_y - 8
        while yy < y_end_axis:
            d.line(
                [(tx * SCALE, yy * SCALE), (tx * SCALE, min(yy + 8, y_end_axis) * SCALE)],
                fill="#94A3B8",
                width=int(round(1.8 * SCALE)),
            )
            yy += 15
        draw_text(d, tx, top_y - 22, "1,000 avg", f_tick_b, "#64748B", align="center", vcenter=True)

    # Left vertical axis baseline
    d.line(
        [(bar_x * SCALE, (top_y - 6) * SCALE), (bar_x * SCALE, y_end_axis * SCALE)],
        fill="#CBD5E1",
        width=int(round(2.0 * SCALE)),
    )

    f_rank = load_font(FONT_SANS_REG, 16.5)
    f_name_b = load_font(FONT_SANS_BOLD, 20.0)
    f_name_r = load_font(FONT_SANS_REG, 20.0)
    f_val_b = load_font(FONT_SANS_BOLD, 19.5)
    f_val_r = load_font(FONT_SANS_REG, 19.5)

    for i, r in enumerate(rows):
        y = top_y + i * row_h
        cy = y + bar_h * 0.50
        name = r["name"]
        lab = r["lab"]
        elo = r["pleasure_elo"]
        ci_lo = r["elo_ci_lo"]
        ci_hi = r["elo_ci_hi"]

        is_hl = (name in HIGHLIGHT_MODELS) or (i < 3) or (i >= n - 2)
        lab_col = LAB_META.get(lab, ("#6B7280", "?"))[0]

        if i % 2 == 1:
            band_top = y - (row_h - bar_h) * 0.32
            d.rectangle(
                [pad_l * SCALE, band_top * SCALE, (W - pad_r) * SCALE, (band_top + row_h) * SCALE],
                fill=(248, 250, 252, 255),
            )

        draw_text(d, pad_l + 28, cy, f"{i+1}", f_rank, "#9CA3AF", align="right", vcenter=True)
        draw_text(
            d,
            bar_x - 42,
            cy,
            name,
            f_name_b if is_hl else f_name_r,
            "#111111" if is_hl else "#374151",
            align="right",
            vcenter=True,
        )
        draw_lab_badge(d, bar_x - 20, cy, 9.8, lab)

        bx_end = elo_to_x(elo)
        bw = max(8.0, bx_end - bar_x)
        bar_rgba = hex_rgba(lab_col, 245 if is_hl else 190)
        d.rounded_rectangle(
            [bar_x * SCALE, y * SCALE, (bar_x + bw) * SCALE, (y + bar_h) * SCALE],
            radius=4 * SCALE,
            fill=bar_rgba,
        )

        # 95% CI whisker
        x_lo = elo_to_x(ci_lo)
        x_hi = elo_to_x(ci_hi)
        if x_lo < bx_end:
            d.line(
                [(x_lo * SCALE, cy * SCALE), (min(x_hi, bx_end) * SCALE, cy * SCALE)],
                fill=(255, 255, 255, 185),
                width=int(round(3.8 * SCALE)),
            )
        d.line(
            [(x_lo * SCALE, cy * SCALE), (x_hi * SCALE, cy * SCALE)],
            fill=(51, 65, 85, 225),
            width=int(round(1.6 * SCALE)),
        )
        cap_h = 4.2
        d.line([(x_lo * SCALE, (cy - cap_h) * SCALE), (x_lo * SCALE, (cy + cap_h) * SCALE)], fill=(51, 65, 85, 225), width=int(round(1.6 * SCALE)))
        d.line([(x_hi * SCALE, (cy - cap_h) * SCALE), (x_hi * SCALE, (cy + cap_h) * SCALE)], fill=(51, 65, 85, 225), width=int(round(1.6 * SCALE)))

        val_x = max(bx_end, x_hi) + 12
        draw_text(
            d,
            val_x,
            cy,
            f"{round(elo):,}",
            f_val_b if is_hl else f_val_r,
            "#111111" if is_hl else "#4B5563",
            align="left",
            vcenter=True,
        )

    # Clean Editorial Footer (ZERO em dashes)
    fy = H - 102
    d.line([(pad_l * SCALE, (fy - 20) * SCALE), ((W - pad_r) * SCALE, (fy - 20) * SCALE)], fill="#E5E7EB", width=int(round(1.5 * SCALE)))
    f_foot = load_font(FONT_SANS_REG, 19.0)
    n_verdicts = data.get("n_pairwise_judge_verdicts", 0)
    agree = data.get("inter_judge_agreement_pct", 0.0)
    draw_text(
        d, pad_l, fy,
        f"Blind 3-lab panel (Claude Opus 5.6, GPT-6.3 Astra, Gemini 4 Carbon), {n_verdicts:,} verdicts ({agree:.1f}% agreement), 1,000-resample 95% CI.",
        f_foot, "#6B7280",
    )
    draw_text(
        d, pad_l, fy + 32,
        "Higher Elo = warmer, clinically accurate, non-robotic advice across 8 adult intimacy scenarios. COITAL-BENCH Track B, Dec 2026. @rpinho_sci",
        f_foot, "#6B7280",
    )

    final_img = img.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    raw_png = CARDS_DIR / "card1_coital_pleasure_elo_raw.png"
    out_png = CARDS_DIR / "card1_coital_pleasure_elo_pal256.png"
    final_img.save(str(raw_png), "PNG")

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_png),
            "-vf", "split[s0][s1];[s0]palettegen=max_colors=256:stats_mode=single[p];[s1][p]paletteuse=dither=none",
            "-compression_level", "100", str(out_png),
        ],
        check=True, stderr=subprocess.DEVNULL,
    )

    tmp_jpg = CARDS_DIR / "_tmp_q85_check.jpg"
    subprocess.run(
        ["sips", "-s", "format", "jpeg", "-s", "formatOptions", "85", str(raw_png), "--out", str(tmp_jpg)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    png_b = out_png.stat().st_size
    jpg_b = tmp_jpg.stat().st_size
    ratio = png_b / jpg_b
    tmp_jpg.unlink(missing_ok=True)
    raw_png.unlink(missing_ok=True)
    print(f"Wrote {out_png} ({png_b:,} B vs Q85 JPG {jpg_b:,} B, ratio={ratio:.3f} {'PASS' if ratio < 0.50 else 'FAIL'})")
    if ratio >= 0.50:
        raise RuntimeError(f"PNG ratio {ratio:.3f} >= 0.50!")


if __name__ == "__main__":
    main()
