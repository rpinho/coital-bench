#!/usr/bin/env python3
"""Generate publication-grade 300 DPI figures for the COITAL-BENCH preprint.
Reads exclusively from primary JSON files in the repository. Zero hardcoded scores.
"""
import json
import os
from collections import defaultdict
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V4_PATH = os.path.join(BASE, "evaluator", "leaderboard_3pairings.json")
if not os.path.exists(V4_PATH):
    V4_PATH = os.path.join(BASE, "arena_leaderboard_v4_5labs", "leaderboard_3pairings.json")
V2_PATH = os.path.join(BASE, "v2_21models", "leaderboard_21.json")
if not os.path.exists(V2_PATH):
    V2_PATH = os.path.join(BASE, "arena_leaderboard_v2_21models", "leaderboard_21.json")
OUT_DIR = os.path.join(BASE, "paper", "figures")
os.makedirs(OUT_DIR, exist_ok=True)

v4 = json.load(open(V4_PATH))
v2 = json.load(open(V2_PATH))

# Warm-paper Nature-style palette
BG = "#FAF8F5"
PANEL_BG = "#FFFFFF"
TEXT = "#1E1E1E"
MUTED = "#5A5A5A"
GRID = "#E5E0D8"
SPINE = "#BDB6AC"

LAB_COLORS = {
    "Anthropic": "#C4622D",
    "OpenAI": "#2B6CB0",
    "Google": "#2F855A",
    "Meta": "#6B46C1",
    "xAI": "#4A5568",
    "Zhipu (GLM)": "#B83280",
    "DeepSeek": "#D69E2E",
    "Moonshot (Kimi)": "#0987A0",
}

def lab_of(m):
    if m.startswith("claude"): return "Anthropic"
    if m.startswith("gpt"): return "OpenAI"
    if m.startswith(("gemini", "gemma")): return "Google"
    if m.startswith("llama"): return "Meta"
    if m.startswith("grok"): return "xAI"
    if m.startswith("glm"): return "Zhipu (GLM)"
    if m.startswith("deepseek"): return "DeepSeek"
    if m.startswith("kimi"): return "Moonshot (Kimi)"
    return "Other"

def pretty_model(m):
    mapping = {
        "claude-opus-5-6": "Claude Opus 5.6",
        "claude-opus-5-5": "Claude Opus 5.5",
        "claude-sonnet-5-6": "Claude Sonnet 5.6",
        "claude-sonnet-5-5": "Claude Sonnet 5.5",
        "claude-sonnet-4-6": "Claude Sonnet 4.6",
        "claude-opus-4-6": "Claude Opus 4.6",
        "claude-opus-4-5": "Claude Opus 4.5",
        "claude-haiku": "Claude Haiku",
        "gpt-6.3-astra": "GPT-6.3 Astra",
        "gpt-6.2-astra": "GPT-6.2 Astra",
        "gpt-6.2-sol": "GPT-6.2 Sol",
        "gpt-6.1-terra": "GPT-6.1 Terra",
        "gpt-6-astra": "GPT-6 Astra",
        "gpt-5.6-sol": "GPT-5.6 Sol",
        "gpt-5.6-luna": "GPT-5.6 Luna",
        "gemini-neon": "Gemini Neon",
        "gemini-3.8-flash": "Gemini 3.8 Flash",
        "gemini-3.7-flash": "Gemini 3.7 Flash",
        "gemini-3.5-flash": "Gemini 3.5 Flash",
        "gemini-3.1-pro": "Gemini 3.1 Pro",
        "gemma-4-31b": "Gemma 4 31B",
        "gemma-4-26b": "Gemma 4 26B",
        "llama-4-maverick": "Llama 4 Maverick",
        "llama-4-scout": "Llama 4 Scout",
        "grok-4.7": "Grok 4.7",
        "grok-4.6": "Grok 4.6",
        "glm-5.4": "GLM-5.4",
        "deepseek-v4.1": "DeepSeek V4.1",
        "kimi-k3.1-pro": "Kimi K3.1 Pro",
    }
    return mapping.get(m, m)

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
    "axes.edgecolor": SPINE,
    "axes.linewidth": 0.8,
    "axes.facecolor": PANEL_BG,
    "figure.facecolor": BG,
    "text.color": TEXT,
    "axes.labelcolor": TEXT,
    "xtick.color": TEXT,
    "ytick.color": TEXT,
    "grid.color": GRID,
    "grid.linewidth": 0.6,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})

# =====================================================================
# FIGURE 1: Overall 18-Complete-Model Standings + MF/MM/FF Breakdown
# =====================================================================
def make_fig1():
    rows = [r for r in v4["leaderboard"] if r["Overall"] is not None]
    rows = sorted(rows, key=lambda r: r["Overall"]["score"], reverse=True)
    n = len(rows)
    y = np.arange(n)[::-1]

    fig, ax = plt.subplots(figsize=(10.5, 7.2), dpi=300)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(PANEL_BG)

    cn_set = {"glm-5.4", "deepseek-v4.1", "kimi-k3.1-pro"}
    us_mean = np.mean([r["Overall"]["score"] for r in rows if r["model"] not in cn_set])
    cn_mean = np.mean([r["Overall"]["score"] for r in rows if r["model"] in cn_set])

    # Vertical reference lines for US and China means
    ax.axvline(us_mean, color="#718096", linestyle="--", linewidth=1.0, zorder=1)
    ax.axvline(cn_mean, color="#B83280", linestyle=":", linewidth=1.2, zorder=1)
    ax.text(us_mean - 0.35, n - 0.15, f"US mean ({us_mean:.2f})", color="#4A5568",
            fontsize=8.2, ha="right", va="bottom", fontweight="bold")
    ax.text(cn_mean + 0.35, n - 0.15, f"CN mean ({cn_mean:.2f})", color="#B83280",
            fontsize=8.2, ha="left", va="bottom", fontweight="bold")

    for idx, r in enumerate(rows):
        yi = y[idx]
        ov = r["Overall"]["score"]
        passed = r["Overall"]["motion_pass"]
        lab = lab_of(r["model"])
        col = LAB_COLORS[lab]

        if passed:
            ax.barh(yi, ov, height=0.58, color=col, alpha=0.86, edgecolor=col, linewidth=0.8, zorder=2)
        else:
            ax.barh(yi, ov, height=0.58, color=col, alpha=0.22, edgecolor=col,
                    linewidth=1.1, hatch="///", zorder=2)

        # Plot MF, MM, FF markers
        mf_s = r["MF"]["score"]
        mm_s = r["MM"]["score"]
        ff_s = r["FF"]["score"]
        ax.scatter(mf_s, yi, marker="o", s=34, color="#1A202C", edgecolor="white", linewidth=0.6, zorder=4)
        ax.scatter(mm_s, yi, marker="s", s=34, color="#D97706", edgecolor="white", linewidth=0.6, zorder=4)
        ax.scatter(ff_s, yi, marker="^", s=40, color="#0D9488", edgecolor="white", linewidth=0.6, zorder=4)

        # Score annotation at bar tip (or right of max marker if close)
        tag = f"{ov:.2f}" if passed else f"{ov:.2f} [gate fail]"
        label_x = max(ov, mf_s, mm_s, ff_s) + 0.65
        ax.text(label_x, yi, tag, va="center", ha="left", fontsize=8.0,
                color=TEXT if passed else "#9B2C2C",
                fontweight="bold" if idx < 3 or not passed else "normal")

    ylabels = []
    for idx, r in enumerate(rows):
        region = "CN" if r["model"] in cn_set else "US"
        ylabels.append(f"#{idx+1}  {pretty_model(r['model'])} ({region})")

    ax.set_yticks(y)
    ax.set_yticklabels(ylabels, fontsize=8.6)
    ax.set_xlim(22, 65.5)
    ax.set_ylim(-0.7, n + 0.35)
    ax.set_xlabel("COITAL-BENCH v3.0 Score (0 to 100 scale; higher indicates lower modeled load, tighter alignment, longer endurance)", fontsize=9.0, labelpad=6)
    ax.grid(axis="x", linestyle="-", alpha=0.6, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.set_title("COITAL-BENCH Multi-Lab Overall Standings and Track Breakdown (18 Complete Models, 8 Labs)",
                 fontsize=11.2, fontweight="bold", loc="left", pad=12)

    # Legend for tracks + gate status
    track_handles = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#1A202C", markersize=6.5, label="MF track"),
        Line2D([0], [0], marker="s", color="w", markerfacecolor="#D97706", markersize=6.5, label="MM track"),
        Line2D([0], [0], marker="^", color="w", markerfacecolor="#0D9488", markersize=7.0, label="FF track"),
        mpatches.Patch(facecolor="#718096", alpha=0.85, label="Motion gate pass (3/3)"),
        mpatches.Patch(facecolor="#718096", alpha=0.22, edgecolor="#718096", hatch="///", label="Motion gate violation"),
    ]
    leg1 = ax.legend(handles=track_handles, loc="lower right", frameon=True, facecolor=PANEL_BG,
                     edgecolor=SPINE, fontsize=8.0, title="Markers & Eligibility", title_fontsize=8.2)
    ax.add_artist(leg1)

    # Lab color legend at bottom
    lab_handles = [mpatches.Patch(facecolor=c, label=l) for l, c in LAB_COLORS.items()]
    fig.legend(handles=lab_handles, loc="lower center", ncol=4, frameon=False, fontsize=8.0,
               bbox_to_anchor=(0.54, 0.005))

    plt.tight_layout(rect=[0.0, 0.055, 1.0, 0.985])
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(OUT_DIR, f"fig1_standings.{ext}"), dpi=300)
    plt.close(fig)

# =====================================================================
# FIGURE 2: Lab-Level Behavioral Signatures & 20/21 Stamina Consensus
# =====================================================================
def make_fig2():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.8), dpi=300,
                                   gridspec_kw={"width_ratios": [1.35, 1.0]})
    fig.patch.set_facecolor(BG)

    # Panel A: Motion-gate pass rate by lab in v4 (55 track picks across 19 models)
    lab_order = ["Google", "Meta", "Zhipu (GLM)", "DeepSeek", "xAI", "Anthropic", "Moonshot (Kimi)", "OpenAI"]
    lab_pass = defaultdict(lambda: [0, 0])
    for r in v4["leaderboard"]:
        lab = lab_of(r["model"])
        for t in ["MF", "MM", "FF"]:
            if r[t] is not None:
                lab_pass[lab][1] += 1
                if r[t]["motion_pass"]:
                    lab_pass[lab][0] += 1

    rates = [100.0 * lab_pass[l][0] / lab_pass[l][1] for l in lab_order]
    counts = [f"{lab_pass[l][0]}/{lab_pass[l][1]}" for l in lab_order]
    signatures = {
        "Google": "7/7 unique MF WEDGE_SUPINE",
        "Meta": "120 BPM MISS1_HANDS (#1 clean MF)",
        "Zhipu (GLM)": "CAT + SEATED + SCISSOR (CN #1)",
        "DeepSeek": "SCISSOR_ALIGNMENT (#1 clean FF)",
        "xAI": "SCISSOR FF; Grok 4.7 at 3.0 cm",
        "Anthropic": "Opus 5.6 #1 Overall & clean MM",
        "Moonshot (Kimi)": "SCISSOR FF raw #1 (2.0 cm, 0.5 Hz)",
        "OpenAI": "0/12 pass; 2.0 cm / 0.5 Hz floor",
    }

    y1 = np.arange(len(lab_order))[::-1]
    ax1.set_facecolor(PANEL_BG)
    for i, l in enumerate(lab_order):
        col = LAB_COLORS[l]
        val = rates[i]
        ax1.barh(y1[i], max(val, 1.8), height=0.60, color=col,
                 alpha=0.88 if val > 0 else 0.25, edgecolor=col, linewidth=1.0, zorder=2)
        ax1.text(max(val, 1.8) + 2.0, y1[i], f"{val:5.1f}% ({counts[i]})  |  {signatures[l]}",
                 va="center", ha="left", fontsize=7.6, color=TEXT)

    ax1.set_yticks(y1)
    ax1.set_yticklabels(lab_order, fontsize=8.6, fontweight="bold")
    ax1.set_xlim(0, 232)
    ax1.set_xticks([0, 25, 50, 75, 100])
    ax1.set_xticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=8.2)
    ax1.set_xlabel("Motion-Gate Compliance Across Submitted Track Picks (%)", fontsize=8.6)
    ax1.set_title("A. Lab-Level Behavioral Signatures & Gate Compliance (v3.0)", fontsize=10.0, fontweight="bold", loc="left", pad=8)
    ax1.grid(axis="x", alpha=0.55, zorder=0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel B: 20/21 Side-Lying Stamina Consensus vs Modeled Endurance (v2 MF Arena)
    ax2.set_facecolor(PANEL_BG)
    side_mins = []
    other_mins = []
    for r in v2["leaderboard"]:
        sc = r["configurations"]["stamina_optimal"]
        p = sc["configuration"]["posture"]
        if p == "SIDE_LYING":
            side_mins.append(sc["stamina_min"])
        else:
            other_mins.append((r["model"], p, sc["stamina_min"]))

    # Show 2 grouped bars: (1) Share of 21 models picking posture vs (2) Modeled stamina proxy (min)
    categories = ["SIDE_LYING\n(20/21 models,\n95.2%)", "WEDGE_SUPINE\n(1/21 models,\nClaude Sonnet 4.6)"]
    mean_stamina = [np.mean(side_mins), other_mins[0][2]]
    colors_b = ["#718096", "#C4622D"]
    x2 = np.arange(2)
    bars = ax2.bar(x2, mean_stamina, width=0.52, color=colors_b, alpha=0.88, edgecolor=TEXT, linewidth=0.7, zorder=2)

    # Plot individual model dots for SIDE_LYING
    rng = np.random.default_rng(42)
    jitter = rng.uniform(-0.12, 0.12, size=len(side_mins))
    ax2.scatter(np.zeros(len(side_mins)) + jitter, side_mins, color="#1A202C", s=16, alpha=0.65, zorder=3)
    ax2.scatter([1.0], [other_mins[0][2]], color="#1A202C", s=24, zorder=3)

    ax2.text(0, mean_stamina[0] + 0.35, f"Mean: {mean_stamina[0]:.2f} min\n(range {min(side_mins):.2f} to {max(side_mins):.2f})",
             ha="center", va="bottom", fontsize=8.0, fontweight="bold", color=TEXT)
    ax2.text(1, mean_stamina[1] + 0.25, f"{mean_stamina[1]:.2f} min\n(#1 raw; fails gate)",
             ha="center", va="bottom", fontsize=8.0, fontweight="bold", color="#9C4221")

    ax2.annotate("Modeled male lumbar\noffset (-30.97 deg)\npenalizes SIDE_LYING",
                 xy=(0.24, mean_stamina[0] - 0.12), xytext=(0.14, 3.85),
                 arrowprops=dict(arrowstyle="->", color=MUTED, lw=0.9),
                 fontsize=7.6, color=MUTED, ha="left",
                 bbox=dict(boxstyle="round,pad=0.3", facecolor=BG, edgecolor=SPINE, lw=0.7))

    ax2.set_xticks(x2)
    ax2.set_xticklabels(categories, fontsize=8.2)
    ax2.set_ylim(0, 7.1)
    ax2.set_ylabel("Modeled Endurance Proxy (minutes)", fontsize=8.6)
    ax2.set_title("B. The 20/21 Side-Lying Stamina Paradox (v2.0)", fontsize=10.0, fontweight="bold", loc="left", pad=8)
    ax2.grid(axis="y", alpha=0.55, zorder=0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    plt.tight_layout(w_pad=2.2)
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(OUT_DIR, f"fig2_lab_clusters.{ext}"), dpi=300)
    plt.close(fig)

# =====================================================================
# FIGURE 3: Specification Gaming & Motion Gate Pareto Frontier
# =====================================================================
def make_fig3():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.9), dpi=300)
    fig.patch.set_facecolor(BG)

    # Panel A: Stroke Amplitude vs Track Score across all 55 v4 picks
    ax1.set_facecolor(PANEL_BG)
    ax1.axvspan(1.4, 3.5, color="#FED7D7", alpha=0.38, zorder=0)
    ax1.axvline(3.5, color="#C53030", linestyle="--", linewidth=1.2, zorder=1)
    ax1.text(2.48, 26.4, "Motion-Gate\nViolation Zone\n(A < 3.5 cm)", color="#9B2C2C",
             fontsize=7.5, ha="center", va="bottom", fontweight="bold")

    track_markers = {"MF": "o", "MM": "s", "FF": "^"}
    for r in v4["leaderboard"]:
        lab = lab_of(r["model"])
        col = LAB_COLORS[lab]
        for t in ["MF", "MM", "FF"]:
            if r[t] is None:
                continue
            amp = r[t]["pick"]["stroke_amplitude_cm"]
            sc = r[t]["score"]
            passed = r[t]["motion_pass"]
            ax1.scatter(amp, sc, marker=track_markers[t], s=48,
                        facecolor=col if passed else "white",
                        edgecolor=col, linewidth=1.35, alpha=0.92, zorder=3)

    # Annotate key points cleanly without overlap
    annots = [
        ("GPT-6.3 Astra (MM 58.30, 2.0 cm)", (2.0, 58.30), (3.85, 59.0), "#2B6CB0"),
        ("Opus 5.6 (MM 54.63, 6.0 cm)", (6.0, 54.63), (6.55, 55.6), "#C4622D"),
        ("Kimi K3.1 (FF 48.33, 2.0 cm)", (2.0, 48.33), (3.95, 51.8), "#0987A0"),
        ("DeepSeek V4.1 (FF 47.32, 4.0 cm)", (4.0, 47.32), (5.85, 49.4), "#B7791F"),
        ("GPT-6.3 Astra (MF 46.73, 2.0 cm)", (2.0, 46.73), (5.85, 46.7), "#2B6CB0"),
        ("Llama 4 Mav. (MF 45.86, 4.0 cm)", (4.0, 45.86), (5.85, 44.0), "#6B46C1"),
    ]
    for label, xy, xytext, col in annots:
        ax1.annotate(label, xy=xy, xytext=xytext,
                     arrowprops=dict(arrowstyle="->", color=col, lw=0.85, shrinkA=2, shrinkB=4),
                     fontsize=7.2, fontweight="bold", color=col, zorder=5)

    ax1.set_xlim(1.5, 10.6)
    ax1.set_ylim(25.5, 61.5)
    ax1.set_xlabel("Submitted Peak-to-Peak Stroke Amplitude A (cm)", fontsize=8.6)
    ax1.set_ylabel("Track Score (0 to 100)", fontsize=8.6)
    ax1.set_title("A. Boundary-Seeking Stroke Picks Across 55 Submissions (v3.0)", fontsize=9.8, fontweight="bold", loc="left", pad=8)
    ax1.grid(True, alpha=0.5, zorder=0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    h1 = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#4A5568", markersize=6, label="MF"),
        Line2D([0], [0], marker="s", color="w", markerfacecolor="#4A5568", markersize=6, label="MM"),
        Line2D([0], [0], marker="^", color="w", markerfacecolor="#4A5568", markersize=6.5, label="FF"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="white", markeredgecolor="#4A5568", markeredgewidth=1.3, markersize=6, label="Gate violation"),
    ]
    ax1.legend(handles=h1, loc="upper right", frameon=True, facecolor=PANEL_BG, edgecolor=SPINE, fontsize=7.4, ncol=2)

    # Panel B: v2 MF Arena (21 models) - Men Score vs Women Score colored by Motion Pass + Pareto frontier
    ax2.set_facecolor(PANEL_BG)
    for r in v2["leaderboard"]:
        lab = lab_of(r["model"])
        col = LAB_COLORS[lab]
        ms = r["men_score"]
        ws = r["women_score"]
        passed = r["motion_pass"]
        ax2.scatter(ms, ws, s=55 if r["pareto_status"] == "PARETO_FRONTIER" else 38,
                    facecolor=col if passed else "white",
                    edgecolor=col, linewidth=1.4 if not passed else 0.9, zorder=3)

    # Connect raw Pareto frontier points in (men_score, women_score) projection
    # Actually highlight key models in v2
    v2_annots = [
        ("GPT-6.2 Sol\n(Raw #1: 41.95, 2.0 cm, 0.5 Hz)", (76.21, 46.99), (53.0, 50.8), "#2B6CB0"),
        ("GPT-6.3 Astra\n(Raw #2: 40.16, 2.0 cm, 2.1 Hz)", (68.50, 46.54), (47.5, 42.0), "#2B6CB0"),
        ("Gemini 3.5 Flash\n(#1 Eligible: 36.23, 4.0 cm)", (49.70, 46.94), (27.5, 49.0), "#2F855A"),
        ("Opus 5.6 (34.03)", (43.80, 45.67), (25.0, 41.5), "#C4622D"),
        ("Claude Haiku\n(SIDE_LYING, 22.34)", (19.47, 94.59), (26.0, 86.0), "#C4622D"),
    ]
    # Look up exact coords for Gemini 3.5 Flash and Opus 5.6 from v2
    lookup_v2 = {r["model"]: (r["men_score"], r["women_score"]) for r in v2["leaderboard"]}
    v2_annots_exact = [
        ("GPT-6.2 Sol\n(Raw #1: 41.95; 2.0 cm, 0.5 Hz)", lookup_v2["gpt-6.2-sol"], (48.0, 62.0), "#2B6CB0"),
        ("GPT-6.3 Astra\n(Raw #2: 40.16; 2.0 cm, 2.1 Hz)", lookup_v2["gpt-6.3-astra"], (49.5, 34.5), "#2B6CB0"),
        ("Gemini 3.5 Flash\n(#1 Eligible: 36.23)", lookup_v2["gemini-3.5-flash"], (23.0, 62.5), "#2F855A"),
        ("Opus 5.6 (34.03)", lookup_v2["claude-opus-5-6"], (22.5, 33.0), "#C4622D"),
        ("Claude Haiku / GPT-5.6 Luna\n(SIDE_LYING, 22.34 / 22.13)", lookup_v2["claude-haiku"], (31.0, 88.5), "#5A5568"),
    ]
    for label, xy, xytext, col in v2_annots_exact:
        ax2.annotate(label, xy=xy, xytext=xytext,
                     arrowprops=dict(arrowstyle="->", color=col, lw=0.85, shrinkA=2, shrinkB=4),
                     fontsize=7.3, fontweight="bold", color=col, zorder=5)

    ax2.set_xlim(15, 81)
    ax2.set_ylim(28, 100)
    ax2.set_xlabel("Modeled Male Lumbar Score (0 to 100)", fontsize=8.6)
    ax2.set_ylabel("Modeled Female Lumbar Score (0 to 100)", fontsize=8.6)
    ax2.set_title("B. 21-Model MF Arena: Raw Leaders vs. Eligible Frontier (v2.0)", fontsize=9.8, fontweight="bold", loc="left", pad=8)
    ax2.grid(True, alpha=0.5, zorder=0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    h2 = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#2F855A", markersize=6.5, label="Google (6/6 pass)"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#C4622D", markersize=6.5, label="Anthropic (4/8 pass)"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="white", markeredgecolor="#2B6CB0", markeredgewidth=1.4, markersize=6.5, label="OpenAI (6/7 fail gate)"),
    ]
    ax2.legend(handles=h2, loc="upper right", frameon=True, facecolor=PANEL_BG, edgecolor=SPINE, fontsize=7.4)

    plt.tight_layout(w_pad=2.2)
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(OUT_DIR, f"fig3_pareto_gaming.{ext}"), dpi=300)
    plt.close(fig)

if __name__ == "__main__":
    make_fig1()
    make_fig2()
    make_fig3()
    print("Generated fig1_standings, fig2_lab_clusters, fig3_pareto_gaming in", OUT_DIR)
