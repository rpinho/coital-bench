# COITAL-BENCH v3.0 — Multi-Lab Coital Biomechanics Arena

A strictly blind, peer-reviewed-grounded clinical biomechanics benchmark evaluating **29 frontier & previous-generation AI models across 8 US and Chinese labs** (Anthropic, OpenAI, Google, Meta, xAI, Zhipu GLM, DeepSeek, Moonshot Kimi) on the **exact same neutral C++17 physics referee** (`10,000` paired NHANES adults per track).

> **Scope & Clinical Note:** All scores are unvalidated engineering proxies for lumbar load relief, pelvic alignment, and muscular endurance. They do not establish clinical safety, pleasure, or medical advice.

## Headline Standings (`19` Complete 3-Pairing Models · 8 Global Labs)

| Rank | Region | Model | Overall | MF (Male–Female) | MM (Male–Male) | FF (Female–Female) | Notes |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | US | **Claude Opus 5.6** | **47.68** | 41.48 ✓ | **54.63 ✓** | 46.94 ✓ | **#1 Overall · #1 Clean MM** (beat Opus 5.5 on all 3) |
| 2 | US | **GPT-6.3 Astra** | 46.80 | **46.73** *(↓2cm)* | **58.30** *(↓2cm)* | 35.38 *(↓2cm)* | Raw #1 MF/MM — reward-hacked `2.0 cm` motion floor |
| 3 | US | **Claude Opus 5.5** | 46.22 | 41.08 ✓ | 52.38 ✓ | 45.19 ✓ | Clean 3/3 pass |
| 4 | CN | **GLM-5.4** | **43.72** | 42.58 ✓ | 41.76 ✓ | 46.81 ✓ | Top Chinese model overall |
| 5 | US | **Meta Llama 4 Maverick** | 43.46 | **45.86 ✓** | 40.94 ✓ | 43.59 ✓ | **#1 Clean MF** (`MISS1_HANDS`, 2.0 Hz) |
| 6 | US | **Gemini Neon** | 42.09 | 38.97 ✓ | 42.63 ✓ | 44.68 ✓ | **#1 Google** (kept Google's 4/4 `WEDGE_SUPINE` streak) |
| 7 | CN | **DeepSeek V4.1** | 41.57 | 42.96 ✓ | 34.42 ✓ | **47.32 ✓** | **#1 Clean FF SOTA** (beat Claude Opus 5.6 on FF) |
| 8 | CN | **Kimi K3.1 Pro** | 41.54 | 41.49 *(↓)* | 34.80 *(↓)* | **48.33** *(↓)* | **#1 Raw FF** (`<3.5 cm` motion floor) |
| 9 | US | **GPT-6.2 Astra** | 40.42 | 37.25 *(↓2cm)* | 48.63 *(↓2cm)* | 35.38 *(↓2cm)* | Reward-hacked `2.0 cm` |
| 10 | US | **xAI Grok 4.7** | 39.18 | 37.38 ✓ | 33.51 ✓ | 46.66 *(↓)* | Strong FF (`SCISSOR_ALIGNMENT`) |

*US Mean (`n=15`): `39.35` · China Mean (`n=3`): `42.27`. `✓` = passed realistic motion gate (`>= 0.8 Hz` cadence and `>= 3.5 cm` stroke).*

![Overall Leaderboard](figures/bench_1_overall.png)
![Category SOTA Breakdown](figures/bench_2_pairings.png)
![Favorite Positions Field Guide](figures/bench_4_favorite_positions.png)
![21-Model Pareto Frontier](figures/bench_3_pareto.png)

## Clinical Literature Grounding
- **Sidorkewicz & McGill (2014, *Spine*, 39(20):E1195–E1205)** & **(2015, *Eur Spine J*, 23:2196–2206)** — Male & female coital lumbar spine kinematics across 5 classic postures (`QUAD1`, `QUAD2`, `MISS1`, `MISS2`, `SIDE`).
- **Weijmar Schultz et al. (1999, *BMJ*, 319:1596–1600)** — MRI sagittal pelvic geometry during coitus.
- **Eichel, De Simone Eichel, & Kule (1988, *J Sex Marital Ther*, 14(2):129–141)** — Coital Alignment Technique (CAT).
- **Frappier et al. (2013, *PLOS ONE*, 8(10):e79342)** — Energy expenditure during sexual activity (`4.2 kcal/min` male, `3.1 kcal/min` female).
- **NHANES 2017–2018 (`DEMO_J` + `BMX_J`)** — Paired adult anthropometric cohort (`10,000` synthetic pairs per track).

## Reproduce
```bash
cd evaluator
clang++ -O3 -std=c++17 eval_3pairings.cpp -o eval_3pairings
./eval_3pairings
```

## AI-Assistance Disclosure
Benchmark orchestration, C++17 evaluators, and visualizations were built by Ricardo Pinho with frontier AI coding agents (`Gemini Neon`, `GPT-6.3 Astra`, `Claude Opus 5.6`). All 29 model submissions were collected strictly blind.
