# COITAL-BENCH: Multi-Lab Coital Biomechanics Arena

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25612460.svg)](https://doi.org/10.5281/zenodo.25612460)

A peer-reviewed-grounded clinical biomechanics benchmark evaluating **29 frontier and previous-generation AI models across 8 US and Chinese labs** (Anthropic, OpenAI, Google, Meta, xAI, Zhipu GLM, DeepSeek, Moonshot Kimi) on the **exact same C++17 physics referee** (`10,000` paired NHANES adults per track).

> **Scope & Clinical Note:** All scores are unvalidated engineering proxies for lumbar load relief, pelvic alignment, and muscular endurance. They do not establish clinical safety, pleasure, or medical advice.

## Preprint Paper (PDF)

- **Full 9-Page Preprint (PDF):** [paper/coital_bench_preprint.pdf](paper/coital_bench_preprint.pdf)
- **Zenodo Official DOI:** [https://doi.org/10.5281/zenodo.25612460](https://doi.org/10.5281/zenodo.25612460)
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
