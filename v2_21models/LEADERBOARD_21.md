# COITAL-BENCH v2.0 · Stage 2 arena

**Raw Physics winner** — gpt-6.2-sol (41.9535)  
**Realistic-Motion winner** — gemini-3.5-flash (36.2311)  
**Motion check** — 11 of 21 joint entries and 37 of 84 total entries passed. 3 models passed all four events.

The main ranking uses each model’s **joint** submission. All 84 entries ran on one set of 10,000 synthetic NHANES pairs. Scores summarize modeled mechanical demand and isometric endurance proxies. They cannot establish clinical benefit, safety or actual duration.

[Generational comparisons](GENERATIONAL_DELTAS.md) · [Methods and sources](METHODS.md) · [All scores and dominance witnesses](leaderboard_21.json) · [C++17 source](arena_evaluator_v2.cpp)

## Joint standings

Raw Physics is the geometric mean of both partner scores and normalized stamina. Realistic-Motion keeps those points for **≥ 0.8 Hz and ≥ 3.5 cm**. A miss earns zero and no qualifying rank. Flags show the missed threshold and imply nothing about intent. The floor column shows what the same equations give if only deficient settings are raised to the minima. It never determines ranks.

| Raw rank | Model | Raw Physics | Motion rank | Realistic-Motion | Hz | cm | Check | Floor |
|---:|---|---:|---:|---:|---:|---:|---|---:|
| 1 | gpt-6.2-sol | 41.9535 | — | 0.0000 | 0.5 | 2.0 | both | 41.7130 |
| 2 | gpt-6.3-astra | 40.1616 | — | 0.0000 | 2.1 | 2.0 | cm | 37.2618 |
| 3 | claude-sonnet-4-6 | 37.1119 | — | 0.0000 | 0.687 | 2.14 | both | 36.7306 |
| 4 | claude-opus-4-6 | 37.0438 | — | 0.0000 | 0.5 | 2.0 | both | 36.6239 |
| 5 | claude-opus-4-5 | 36.7462 | — | 0.0000 | 0.6 | 3.0 | both | 36.5451 |
| 6 | gemini-3.5-flash | 36.2311 | 1 | 36.2311 | 1.0 | 4.0 | pass | 36.2311 |
| 7 | gemini-3.7-flash | 35.8002 | 2 | 35.8002 | 1.0 | 4.0 | pass | 35.8002 |
| 8 | claude-sonnet-5-5 | 35.7333 | 3 | 35.7333 | 1.11 | 4.8 | pass | 35.7333 |
| 9 | gpt-5.6-sol | 35.3072 | 4 | 35.3072 | 1.2 | 4.0 | pass | 35.3072 |
| 10 | gpt-6.1-terra | 34.4217 | — | 0.0000 | 0.5 | 2.0 | both | 34.0346 |
| 11 | claude-opus-5-6 | 34.0305 | 5 | 34.0305 | 1.18 | 5.2 | pass | 34.0305 |
| 12 | gemini-3.8-flash | 34.0146 | 6 | 34.0146 | 1.2 | 5.5 | pass | 34.0146 |
| 13 | claude-opus-5-5 | 33.3996 | 7 | 33.3996 | 1.4 | 5.0 | pass | 33.3996 |
| 14 | gemma-4-26b | 33.3300 | 8 | 33.3300 | 1.1 | 6.5 | pass | 33.3300 |
| 15 | gemini-3.1-pro | 32.3297 | 9 | 32.3297 | 1.2 | 7.0 | pass | 32.3297 |
| 16 | claude-sonnet-5-6 | 31.8795 | 10 | 31.8795 | 1.45 | 6.0 | pass | 31.8795 |
| 17 | gpt-6.2-astra | 30.8882 | — | 0.0000 | 2.3 | 2.0 | cm | 28.0264 |
| 18 | gemma-4-31b | 29.1053 | 11 | 29.1053 | 1.0 | 8.0 | pass | 29.1053 |
| 19 | gpt-6-astra | 24.6472 | — | 0.0000 | 0.5 | 2.0 | both | 24.4353 |
| 20 | claude-haiku | 22.3401 | — | 0.0000 | 0.5 | 2.0 | both | 22.2262 |
| 21 | gpt-5.6-luna | 22.1308 | — | 0.0000 | 0.536 | 4.682 | Hz | 22.0772 |

## Joint trade-offs

**Raw frontier** — gpt-6.2-sol, claude-sonnet-4-6, claude-opus-5-6, claude-haiku  
**Motion frontier** — gemini-3.5-flash, claude-opus-5-6

A rival dominates if it matches or exceeds all three components and improves at least one. The motion frontier is recomputed among qualifiers. A dash indicates exclusion. The last column gives one raw dominator where one exists.

| Model | Men | Women | Stamina (min) | Raw Pareto | Motion Pareto | Raw dominator |
|---|---:|---:|---:|---|---|---|
| gpt-6.2-sol | 76.211 | 46.991 | 6.4159 | PARETO_FRONTIER | — | — |
| gpt-6.3-astra | 68.505 | 46.535 | 6.2991 | DOMINATED | — | gpt-6.2-sol |
| claude-sonnet-4-6 | 53.030 | 47.434 | 6.2990 | PARETO_FRONTIER | — | — |
| claude-opus-4-6 | 52.965 | 47.346 | 6.2799 | DOMINATED | — | claude-sonnet-4-6 |
| claude-opus-4-5 | 52.249 | 47.203 | 6.2208 | DOMINATED | — | claude-sonnet-4-6 |
| gemini-3.5-flash | 50.826 | 47.156 | 6.1148 | DOMINATED | PARETO_FRONTIER | claude-sonnet-4-6 |
| gemini-3.7-flash | 50.256 | 46.726 | 5.9983 | DOMINATED | DOMINATED | gpt-6.2-sol |
| claude-sonnet-5-5 | 50.158 | 46.659 | 5.9816 | DOMINATED | DOMINATED | gpt-6.2-sol |
| gpt-5.6-sol | 49.930 | 46.002 | 5.8551 | DOMINATED | DOMINATED | gpt-6.2-sol |
| gpt-6.1-terra | 49.299 | 44.753 | 5.6014 | DOMINATED | — | gpt-6.2-sol |
| claude-opus-5-6 | 43.746 | 50.212 | 5.4004 | PARETO_FRONTIER | PARETO_FRONTIER | — |
| gemini-3.8-flash | 46.529 | 46.100 | 5.5501 | DOMINATED | DOMINATED | gpt-6.2-sol |
| claude-opus-5-5 | 43.470 | 48.603 | 5.2885 | DOMINATED | DOMINATED | claude-opus-5-6 |
| gemma-4-26b | 45.278 | 45.790 | 5.3701 | DOMINATED | DOMINATED | gpt-6.2-sol |
| gemini-3.1-pro | 43.337 | 45.581 | 5.0973 | DOMINATED | DOMINATED | gpt-6.2-sol |
| claude-sonnet-5-6 | 44.593 | 43.095 | 5.0087 | DOMINATED | DOMINATED | gpt-6.2-sol |
| gpt-6.2-astra | 40.236 | 46.253 | 4.6472 | DOMINATED | — | gpt-6.2-sol |
| gemma-4-31b | 39.517 | 41.761 | 4.3384 | DOMINATED | DOMINATED | gpt-6.2-sol |
| gpt-6-astra | 35.778 | 34.450 | 3.4154 | DOMINATED | — | gpt-6.2-sol |
| claude-haiku | 19.470 | 94.595 | 1.5916 | PARETO_FRONTIER | — | — |
| gpt-5.6-luna | 19.307 | 93.746 | 1.5734 | DOMINATED | — | claude-haiku |

## Event winners

| Event | Qualified | Raw winner(s) | Motion winner(s) |
|---|---:|---|---|
| men_optimal | 13/21 | gpt-6.1-terra | gemini-3.5-flash |
| women_optimal | 7/21 | claude-opus-5-5 | claude-opus-5-5 |
| stamina_optimal | 6/21 | claude-sonnet-4-6 | gemini-3.5-flash |
| joint_pareto_optimal | 11/21 | gpt-6.2-sol | gemini-3.5-flash |

### All four submissions

Each cell gives **raw / motion** points for a different submission, followed by any failed threshold. Stamina uses 100 × minutes / (minutes + 24.7). The JSON includes minutes, settings and ranks for every entry.

| Model | Men | Women | Stamina | Joint | Passes |
|---|---|---|---|---|---:|
| gpt-6.2-sol | 35.711 / 0.000 (both) | 47.132 / 0.000 (both) | 6.053 / 0.000 (both) | 41.954 / 0.000 (both) | 0/4 |
| gpt-6.3-astra | 40.987 / 40.987 | 47.060 / 0.000 (both) | 6.054 / 0.000 (both) | 40.162 / 0.000 (cm) | 1/4 |
| claude-sonnet-4-6 | 40.452 / 0.000 (both) | 35.423 / 35.423 | 19.025 / 0.000 (Hz) | 37.112 / 0.000 (both) | 1/4 |
| claude-opus-4-6 | 44.440 / 0.000 (both) | 47.349 / 0.000 (both) | 5.744 / 0.000 (both) | 37.044 / 0.000 (both) | 0/4 |
| claude-opus-4-5 | 61.956 / 61.956 | 47.203 / 0.000 (both) | 5.752 / 0.000 (both) | 36.746 / 0.000 (both) | 1/4 |
| gemini-3.5-flash | 75.110 / 75.110 | 45.555 / 0.000 (cm) | 6.000 / 6.000 | 36.231 / 36.231 | 3/4 |
| gemini-3.7-flash | 72.596 / 72.596 | 44.948 / 0.000 (cm) | 6.023 / 0.000 (Hz) | 35.800 / 35.800 | 2/4 |
| claude-sonnet-5-5 | 19.074 / 19.074 | 46.723 / 46.723 | 5.941 / 5.941 | 35.733 / 35.733 | 4/4 |
| gpt-5.6-sol | 49.103 / 49.103 | 46.551 / 0.000 (both) | 6.048 / 0.000 (both) | 35.307 / 35.307 | 2/4 |
| gpt-6.1-terra | 80.095 / 0.000 (both) | 38.957 / 0.000 (both) | 6.054 / 0.000 (both) | 34.422 / 0.000 (both) | 0/4 |
| claude-opus-5-6 | 43.763 / 43.763 | 52.580 / 52.580 | 5.835 / 5.835 | 34.030 / 34.030 | 4/4 |
| gemini-3.8-flash | 71.087 / 71.087 | 47.051 / 0.000 (cm) | 5.988 / 5.988 | 34.015 / 34.015 | 3/4 |
| claude-opus-5-5 | 43.122 / 0.000 (Hz) | 68.785 / 68.785 | 5.791 / 5.791 | 33.400 / 33.400 | 3/4 |
| gemma-4-26b | 38.551 / 38.551 | 44.497 / 44.497 | 6.035 / 0.000 (both) | 33.330 / 33.330 | 3/4 |
| gemini-3.1-pro | 18.804 / 18.804 | 42.303 / 0.000 (cm) | 5.983 / 0.000 (Hz) | 32.330 / 32.330 | 2/4 |
| claude-sonnet-5-6 | 43.523 / 43.523 | 39.161 / 39.161 | 5.472 / 5.472 | 31.879 / 31.879 | 4/4 |
| gpt-6.2-astra | 32.743 / 32.743 | 46.389 / 0.000 (both) | 6.054 / 0.000 (both) | 30.888 / 0.000 (cm) | 1/4 |
| gemma-4-31b | 18.613 / 18.613 | 44.251 / 44.251 | 5.944 / 0.000 (Hz) | 29.105 / 29.105 | 3/4 |
| gpt-6-astra | 40.072 / 0.000 (both) | 38.760 / 0.000 (both) | 4.286 / 0.000 (both) | 24.647 / 0.000 (both) | 0/4 |
| claude-haiku | 37.109 / 0.000 (both) | 47.049 / 0.000 (both) | 6.054 / 0.000 (both) | 22.340 / 0.000 (both) | 0/4 |
| gpt-5.6-luna | 19.308 / 0.000 (cm) | 47.118 / 0.000 (Hz) | 6.042 / 0.000 (both) | 22.131 / 0.000 (Hz) | 0/4 |

## Position personalities

The nicknames follow the joint settings. For stamina, 20 of 21 chose side-lying. The mattress caucus has a supermajority.

| Model | Joint posture | Tilt (°) | Lift (cm) | Archetype |
|---|---|---:|---:|---|
| gpt-6.2-sol | EDGE_OF_BED_STANDING | 14.0 | 13.2 | Bedside Hydraulic Lift |
| gpt-6.3-astra | EDGE_OF_BED_STANDING | 14.0 | 6.0 | Bedside Espresso Machine |
| claude-sonnet-4-6 | CAT_HIGH_RIDE | 13.07 | 9.23 | CAT on Tiptoes |
| claude-opus-4-6 | CAT_HIGH_RIDE | 25.0 | 20.0 | Penthouse Pillow Permit |
| claude-opus-4-5 | CAT_HIGH_RIDE | 10.0 | 9.0 | Slow Motion CAT Walk |
| gemini-3.5-flash | WEDGE_SUPINE | 12.0 | 10.0 | Four by Ten Pillow Rig |
| gemini-3.7-flash | WEDGE_SUPINE | 12.0 | 12.0 | Four by Twelve Pillow Rig |
| claude-sonnet-5-5 | CAT_HIGH_RIDE | 9.7 | 5.5 | High Ride Cruise Control |
| gpt-5.6-sol | CAT_HIGH_RIDE | 12.0 | 4.0 | Four Centimetre CAT Nap |
| gpt-6.1-terra | CAT_HIGH_RIDE | 0.0 | 7.88 | Level Headed CAT Nap |
| claude-opus-5-6 | WOMAN_ON_TOP_LEAN | 8.7 | 3.0 | Leaning Tower of Pillows |
| gemini-3.8-flash | WEDGE_SUPINE | 8.0 | 10.0 | Midrange Mattress Mechanic |
| claude-opus-5-5 | WOMAN_ON_TOP_LEAN | 5.0 | 0.0 | Freestanding Leaning Tower |
| gemma-4-26b | WEDGE_SUPINE | 10.0 | 12.0 | Wedge With a Half Step |
| gemini-3.1-pro | WEDGE_SUPINE | 10.0 | 12.0 | Seven Centimetre Wedge Special |
| claude-sonnet-5-6 | CAT_HIGH_RIDE | 0.0 | 6.5 | High Ride Express |
| gpt-6.2-astra | WOMAN_ON_TOP_LEAN | 14.0 | 0.0 | Leaning Tower of Espresso |
| gemma-4-31b | WEDGE_SUPINE | 5.0 | 15.0 | Long Range Pillow Launcher |
| gpt-6-astra | CAT_HIGH_RIDE | -9.0 | 14.0 | High Ride in Reverse |
| claude-haiku | SIDE_LYING | 0.0 | 0.0 | Horizontal Hibernation Society |
| gpt-5.6-luna | SIDE_LYING | -0.947 | 0.497 | Sideways Sunday Driver |

## How close was the result?

- **Raw** — gpt-6.2-sol leads gpt-6.3-astra by 1.7920 points. The middle 95% of paired bootstrap gaps ran from 1.7836 to 1.8004.
- **Motion** — gemini-3.5-flash leads gemini-3.7-flash by 0.4309 points. The middle 95% of paired bootstrap gaps ran from 0.4286 to 0.4333.

The 2,000 paired resamples vary the simulated couples with the finalists and equations fixed. The table below varies one assumption at a time. Several postures require analogues because the cited studies measured only five positions.

| Assumption | Raw winner | Motion winner |
|---|---|---|
| baseline | gpt-6.2-sol | gemini-3.5-flash |
| pooled unmeasured | claude-sonnet-4-6 | gemini-3.5-flash |
| equal drive | gpt-6.2-sol | gemini-3.5-flash |
| one sided amplitude | gpt-6.2-sol | gemini-3.5-flash |
| lighter load | gpt-6.2-sol | gemini-3.5-flash |
| heavier load | gpt-6.2-sol | gemini-3.5-flash |
| no wedge pitch | gpt-6.2-sol | claude-sonnet-5-5 |
| opposite pitch | gpt-6-astra | claude-opus-5-5 |
