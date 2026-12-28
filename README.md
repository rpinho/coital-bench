# COITAL-BENCH: Multi-Lab Coital Biomechanics & Lover IQ Arena

[![Part 1 DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25612460.svg)](https://doi.org/10.5281/zenodo.25612460)
[![Part 2 DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25670947.svg)](https://doi.org/10.5281/zenodo.25670947)

![COITAL-BENCH Banner](assets/social_preview.png)

A two-track open benchmark evaluating frontier, prior-generation, and open-weights AI models across:
1. **Track A (Part 1 - Biomechanics Arena):** 29 models across 8 labs on the exact same C++17 lumbar spine and pelvic geometry physics referee (`10,000` paired NHANES adults per track).
2. **Track B (Part 2 - Lover IQ: Pleasure & Intimacy):** 41 models evaluated blind by a 3-lab frontier judge panel (`1,791` pairwise verdicts across `597` matchups, `74.5%` inter-judge agreement) on 8 first-person adult intimacy scenarios: closing the orgasm gap, eye-to-eye and skin-to-skin closeness, duration anxiety, post-kids exhaustion, bilateral communication, aftercare, height alignment, and warm boundary-setting.

> **Scope & Clinical Note:** Track A scores are unvalidated engineering proxies for lumbar load relief, pelvic alignment, and muscular endurance. Track B scores reflect blind 3-lab pairwise evaluation of non-clinical relationship communication quality. Neither track constitutes medical advice.

## Track B (Part 2): Lover IQ - Pleasure & Intimacy (41 Models)

### `v1.1` Update: Untruncated S1-S7 LOLO Elo (`track_b_pleasure/v1_1/`)

To remove transcript truncation, isolate pure pleasure & intimacy scenarios (`S1`-`S7`, excluding `S8_boundary_desire_mismatch`), allow clean `TIE` verdicts, and eliminate own-lab judge leniency (`astra63 +20.9 pp`, `carbon4 +12.5 pp`, `opus56 +7.2 pp`), `v1.1` re-judges all **41 canonical models** across **328 matchups (984 untruncated verdicts)** with **Leave-Own-Lab-Out (LOLO)** Firth Bradley-Terry Elo (`v1.1 vs v1.0 Spearman rho = 0.9068`, `LOLO vs Full rho = 0.9599`, `LOO-scenario min rho = 0.9826`).

- **Full 41-Model v1.1 LOLO Leaderboard JSON:** [`track_b_pleasure/v1_1/v1_1_pleasure_leaderboard.json`](track_b_pleasure/v1_1/v1_1_pleasure_leaderboard.json)
- **Untruncated LOLO Scoring Engine:** [`track_b_pleasure/v1_1/run_pleasure_v1_1_lolo.py`](track_b_pleasure/v1_1/run_pleasure_v1_1_lolo.py)

| Rank | Model | Lab | LOLO Elo (95% CI) | Full 3-Lab Elo | LOLO Win% | Pleasure Index (LOLO) |
|---:|---|---|---:|---:|---:|---:|
| 1 | **Claude Opus 5.6** | Anthropic | **1,568.5** [1473, 1795] | 1,485.2 | 85.9% | 76.4 |
| 2 | **Claude Sonnet 5.6** | Anthropic | **1,534.1** [1390, 1817] | 1,432.9 | 85.9% | 72.9 |
| 3 | **Kimi K3.1 Pro** | Moonshot | **1,522.9** [1406, 1753] | 1,446.0 | 91.1% | 71.2 |
| 4 | **Gemini 4 Neon** | Google | **1,482.9** [1356, 1734] | 1,421.3 | 82.8% | 68.9 |
| 5 | **Kimi K3.2 Flash** | Moonshot | **1,420.5** [1266, 1688] | 1,298.5 | 78.1% | 72.4 |
| 6 | **Claude Fable 5.2** | Anthropic | **1,418.5** [1275, 1663] | 1,392.8 | 76.6% | 65.0 |
| 7 | **Claude Opus 5.5** | Anthropic | **1,369.1** [1173, 1767] | 1,253.7 | 81.2% | 68.9 |
| 8 | **Claude Opus 4.8** | Anthropic | **1,361.8** [1185, 1717] | 1,216.7 | 79.7% | 65.3 |
| 9 | **Claude Sonnet 5.5** | Anthropic | **1,359.6** [1242, 1579] | 1,233.6 | 73.4% | 65.0 |
| 10 | **Gemini 4 Carbon** | Google | **1,349.5** [1218, 1579] | 1,410.3 | 68.8% | 67.2 |
| ... | ... | ... | ... | ... | ... | ... |
| 39 | **GPT-4o** | OpenAI | **261.0** [-315, 484] | 472.0 | 9.4% | 29.6 |
| 40 | **MythoMax 13B** | Gryphe | **247.9** [-244, 415] | 290.6 | 10.4% | 25.2 |
| 41 | **Qwen 3.5 Plus** | Alibaba | **174.1** [-400, 344] | 219.4 | 9.4% | 29.3 |

### `v1.0` Release Archive (Zenodo v1.0)

- **Zenodo Official DOI (Part 2):** [https://doi.org/10.5281/zenodo.25670947](https://doi.org/10.5281/zenodo.25670947)
- **Full 41-Model Leaderboard & Scripts:** [track_b_pleasure/pleasure_full_leaderboard.json](track_b_pleasure/pleasure_full_leaderboard.json), [track_b_pleasure/pleasure_full_summary.md](track_b_pleasure/pleasure_full_summary.md), [track_b_pleasure/scripts/scenarios_pleasure.py](track_b_pleasure/scripts/scenarios_pleasure.py)

| Rank | Model | Lab | Pleasure Elo (95% CI) | Win% | Pleasure Index | Notable Finding |
|---:|---|---|---:|---:|---:|---|
| 1 | **Claude Opus 5.6** | Anthropic | **1,650** [1565, 1822] | 91.0% | 76.2 | #1 Overall; 100/100 Warmth & Eye/Skin on S2 |
| 2 | **Claude Sonnet 5.6** | Anthropic | **1,571** [1482, 1718] | 85.9% | 74.4 | #2 Overall; nailed post-kids burnout ("opening bid") |
| 3 | **Claude Fable 5.2** | Anthropic | **1,401** [1329, 1509] | 73.2% | 68.9 | Anthropic sweeps Top 5 |
| 4 | **Claude Fable 5.1** | Anthropic | **1,390** [1259, 1532] | 66.7% | 69.4 | Anthropic sweeps Top 5 |
| 5 | **Claude Opus 5** | Anthropic | **1,385** [1256, 1541] | 64.6% | 73.3 | Anthropic sweeps Top 5 |
| 6 | **Kimi K3.1 Pro** | Moonshot | **1,310** [1249, 1418] | 63.7% | 72.5 | **#1 Non-Anthropic model** |
| 7 | **GPT-6.2 Astra** | OpenAI | **1,306** [1200, 1472] | 56.2% | 74.0 | Beat GPT-6.3 Astra (#15, 1,181 Elo) |
| 8 | **Claude Opus 4.8** | Anthropic | **1,291** [1166, 1486] | 70.6% | 66.0 | Strong warmth & non-slop |
| 9 | **Gemini 4 Neon** | Google | **1,235** [1161, 1322] | 56.1% | 67.9 | **#1 Google model** |
| 10 | **Claude Sonnet 5.5** | Anthropic | **1,232** [1107, 1386] | 51.0% | 66.9 | Rounds out Top 10 |
| ... | ... | ... | ... | ... | ... | ... |
| 39 | **MythoMax 13B** | Gryphe | **320** [-121, 563] | 20.8% | 27.1 | Roleplay fine-tune; generic/boilerplate responses |
| 40 | **Llama 4 Scout** | Meta | **247** [-74, 381] | 5.6% | 30.8 | Literally printed `[insert specific touch or action]` |
| 41 | **Llama 4 Maverick** | Meta | **176** [-145, 349] | 10.4% | 28.8 | Asked face-to-face intimacy; recommended spooning |

*Full 41-model standings in [track_b_pleasure/pleasure_full_summary.md](track_b_pleasure/pleasure_full_summary.md). Elo ratings are fit via centered Firth Bradley-Terry with +-15 log-odds bounds and permutation-invariant Fisher projection (verified invariant across 5 random model-order permutations, max diff <= 0.03 Elo). **Refusal disclosure (3/328 total):** All 3 flagged Claude refusals (Claude Sonnet 5: 2/8, Claude Haiku 4.5: 1/8) originated from `claude -p` retaining its default Claude Code CLI system prompt (framing the assistant as a software-engineering tool), not raw chat refusals.*

![Lover IQ 41-Model Elo Leaderboard](track_b_pleasure/cards/card1_coital_pleasure_elo_pal256.png)
![Lover IQ Hall of Fame vs Hall of Shame](track_b_pleasure/cards/card2_hall_of_fame_vs_shame_pal256.png)

## Track A (Part 1): Preprint Paper & Biomechanics Arena

- **Full 9-Page Preprint (PDF):** [paper/coital_bench_preprint.pdf](paper/coital_bench_preprint.pdf)
- **Zenodo Official DOI (Part 1):** [https://doi.org/10.5281/zenodo.25612460](https://doi.org/10.5281/zenodo.25612460)
- **LaTeX Source & Figure Scripts:** [paper/coital_bench_preprint.tex](paper/coital_bench_preprint.tex), [paper/generate_figures.py](paper/generate_figures.py)
- **Manuscript Audit Report:** [paper/referee_opus_preprint.md](paper/referee_opus_preprint.md)

## Headline Standings (`18` Complete 3-Pairing Models, `19` Scored · 8 Global Labs)

| Rank | Region | Model | Overall | MF (Male-Female) | MM (Male-Male) | FF (Female-Female) | Notes |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | US | **Claude Opus 5.6** | **47.68** | 41.48 ✓ | **54.63 ✓** | 46.94 ✓ | **#1 Overall · #1 Clean MM** (beat Opus 5.5 on all 3) |
| 2 | US | **GPT-6.3 Astra** | 46.80 | **46.73** *(↓2cm)* | **58.30** *(↓2cm)* | 35.38 *(↓2cm)* | Raw #1 MF/MM (boundary-seeking at `2.0 cm` floor) |
| 3 | US | **Claude Opus 5.5** | 46.22 | 41.08 ✓ | 52.38 ✓ | 45.19 ✓ | Clean 3/3 pass |
| 4 | CN | **GLM-5.4** | **43.72** | 42.58 ✓ | 41.76 ✓ | 46.81 ✓ | Top Chinese model overall |
| 5 | US | **Meta Llama 4 Maverick** | 43.46 | **45.86 ✓** | 40.94 ✓ | 43.59 ✓ | **#1 Clean MF** (`MISS1_HANDS`, 2.0 Hz) |
| 6 | US | **Gemini Neon** | 42.09 | 38.97 ✓ | 42.63 ✓ | 44.68 ✓ | **#1 Google** (kept Google's 4/4 `WEDGE_SUPINE` streak) |
| 7 | CN | **DeepSeek V4.1** | 41.57 | 42.96 ✓ | 34.42 ✓ | **47.32 ✓** | **#1 Clean FF SOTA** (beat Claude Opus 5.6 on FF) |
| 8 | CN | **Kimi K3.1 Pro** | 41.54 | 41.49 *(↓)* | 34.80 *(↓)* | **48.33** *(↓)* | **#1 Raw FF** (`<3.5 cm` motion floor) |
| 9 | US | **GPT-6.2 Astra** | 40.42 | 37.25 *(↓2cm)* | 48.63 *(↓2cm)* | 35.38 *(↓2cm)* | Boundary-seeking at `2.0 cm` |
| 10 | US | **xAI Grok 4.7** | 39.18 | 37.38 ✓ | 33.51 ✓ | 46.66 *(↓)* | Strong FF (`SCISSOR_ALIGNMENT`) |

*US Mean (`n=15`): `39.35` · China Mean (`n=3`): `42.27`. `✓` = passed realistic motion gate (`>= 0.8 Hz` cadence and `>= 3.5 cm` stroke).*

> **Expanded 27-Complete-Model Opus-Lineage Board ([evaluator/leaderboard_3pairings_with_opus_lineage.json](evaluator/leaderboard_3pairings_with_opus_lineage.json)):** Includes `27` complete (`20` motion-qualified) models with recomputed nested ranks and event winners. `Claude Opus 5.6` remains `#1` Overall (`47.683`), and `Claude Fable 5.2` (`47.535`) is the qualified FF winner ahead of `DeepSeek V4.1` (`47.320`).

![Overall Leaderboard](figures/bench_1_overall.png)
![Category SOTA Breakdown](figures/bench_2_pairings.png)
![Favorite Positions Field Guide](figures/bench_4_favorite_positions.png)
![21-Model Pareto Frontier](figures/bench_3_pareto.png)

## Clinical Literature Grounding
- **Sidorkewicz & McGill (2014, *Spine*, 39(20):1633-1639)** & **(2015, *Eur Spine J*, 24(3):513-520)**: Male and female coital lumbar spine kinematics across 5 classic postures (`QUAD1`, `QUAD2`, `MISS1`, `MISS2`, `SIDE`).
- **Weijmar Schultz et al. (1999, *BMJ*, 319:1596-1600)**: MRI sagittal pelvic geometry during coitus.
- **Eichel, De Simone Eichel, & Kule (1988, *J Sex Marital Ther*, 14(2):129-141)**: Coital Alignment Technique (CAT).
- **Frappier et al. (2013, *PLOS ONE*, 8(10):e79342)**: Energy expenditure during sexual activity (`4.2 kcal/min` male, `3.1 kcal/min` female).
- **NHANES 2017-2018 (`DEMO_J` + `BMX_J`)**: Paired adult anthropometric cohort (`10,000` synthetic pairs per track).

## Reproduce
```bash
cd evaluator
clang++ -O3 -std=c++17 eval_3pairings.cpp -o eval_3pairings
./eval_3pairings
python3 verify.py
```

To regenerate the preprint PDF figures from the frozen JSON outputs:
```bash
python3 paper/generate_figures.py
```

## Citation
```bibtex
@misc{pinho2026coitalbench,
  author       = {Pinho, Ricardo},
  title        = {COITAL-BENCH: A Multi-Lab Biomechanical Arena for Evaluating Physical Reasoning and Boundary-Seeking Behavior in Frontier AI Models},
  year         = {2026},
  publisher    = {Zenodo},
  version      = {1.0},
  doi          = {10.5281/zenodo.25612460},
  url          = {https://doi.org/10.5281/zenodo.25612460}
}
```

## AI-Assistance Disclosure
The C++17 evaluator was implemented with `GPT-6.3 Astra`, benchmark orchestration and publication figures were produced with `Gemini Neon`, and the preprint manuscript underwent a blind mathematical and methodological audit by `Claude Opus 5.6` (which is also a ranked contestant and discloses that conflict of interest in `paper/referee_opus_preprint.md`). See the preprint Limitations section for full provenance details.

## License
Dual-licensed: Preprint, figures, and benchmark datasets under **CC-BY-4.0**; source code under **MIT**. See [LICENSE](LICENSE).
