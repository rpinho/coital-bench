# Referee report: COITAL-BENCH preprint

**Conflict of interest:** I am Claude Opus 5.6. The preprint ranks me #1 and credits me with helping build it, so this review can't count as the "independent audit" the disclosure claims.

**Summary:** The arithmetic is nearly clean and the equations match the code. The main problems are the specification-gaming and blindness claims, one wrong statement about a source's method, and a public repository that does not build.

## What checks out
- **Rerun:** compiling and rerunning v4 reproduced the leaderboard JSON, Markdown and `pairs.csv` byte for byte.
- **Table 1:** all ranks, gate flags and scores match except two cells (fix 1).
- **Table 2:** every cell matches, including ties.
- **Other statistics:** these all match:
  - cohort means, the 39.35 and 42.27 regional means, and 11/18 complete passes
  - 0/12, 12/12, 6/6 and 1/7 gate counts, and 29 unique models with 11 overlapping
  - forces, powers, stamina values and the 2.90-point drop
- **Equations (1)-(5):** equivalent to `eval_3pairings.cpp`, including θ_ref = 14.8956°. Some definitions are missing (fix 11).
- **Citations:** all six DOIs, volumes and pages are correct. The Frey-Law coefficients, Frappier's 24.7 min and the male Table 3 angles match their sources.
- **Female angles:** the local extrema match the first author's thesis. I could not check the five female *mean* angles because the 2015 paper is paywalled.
- **Dashes:** there are no em dashes or `---` in the .tex file, and I saw none in the figures.

## Major problems

**A. The evidence does not support "specification gaming".**
- The prompts gave 2.0-14.0 cm and 0.5-2.5 Hz as *allowed* bounds. They did not mention the gate or the scoring formula.
- A blind model choosing a permitted value is not exploiting a scorer it cannot see.
- Small strokes also explain little of the lead. I raised every below-floor v3.0 input to 3.5 cm and 0.8 Hz and rescored:

| Entry | Submitted | At floor | Rank at floor |
|---|---:|---:|---|
| GPT-6.3 Astra, MM | 58.30 | 57.98 | still #1 |
| Kimi K3.1 Pro, FF | 48.33 | 47.34 | still #1 |
| GPT-6.3 Astra, MF | 46.73 | 44.50 | #2 |
| GPT-6.3 Astra, Overall | 46.80 | 45.68 | #3 |

- In v2.0, GPT-6.2 Sol falls only from 41.954 to 41.713 and would still lead. The paper reports only Astra's larger drop.

**B. "Strictly blind" and "identical blind prompts" are not supported.**
- Eight models have no saved prompt, log or raw response: Gemini Neon, both Llamas, both Groks, GLM, DeepSeek and Kimi.
- Gemini Neon's files were created at 11:26, over an hour after the 11-model v3 results. They cite "~183 kg combined mass", the referee's MM mean, while the saved MM/FF prompt says ~170-190 kg. This does not prove leakage, but it needs explaining.
- For the logged runs, OpenAI and Anthropic models had shell tools and were told to run simulations for MF. Google models were text-only. Lab differences are therefore confounded with setup.
- GPT-6.3 Astra, raw #1 on MF and MM, was the model assigned to write the referee, after the initial submissions were in. The paper calls that referee "neutral".

**C. The public repository does not support the reproducibility claim.**
- The published command fails with `'vendor/json.hpp' file not found`.
- The verification scripts, `pairs.csv`, figure code and license file are also missing.

## Required fixes
1. **Table 1:** change GPT-6.2 Sol MF from 43.71 to **43.70** (43.7049), and Gemini 3.8 Flash MF from 36.88 to **36.87** (36.8747).
2. **Gaming language:** replace "specification gaming", "exploited", "loophole" and "by collapsing" with "boundary-seeking" or similar, including in the title, abstract and figures. State the bounds and that models were not told the gate or scorer. Report the floor results above, including Sol's 0.24-point drop.
3. **Blindness:** publish the missing prompts and raw responses, or limit the claim to documented runs. Explain Gemini Neon's provenance, disclose the tool differences, and present lab patterns as descriptive only.
4. **Conflicts:** state in Limitations that GPT-6.3 Astra wrote the referee and that three contestants helped build the benchmark or paper. Remove "independently audited", or name the auditor and its conflict.
5. **Repository:** add the missing files and test the command from a fresh clone. Correct the README, which has wrong pages for both Sidorkewicz papers and says 19 complete models instead of 18.
6. **Measurement method:** the female lumbar data came from *electromagnetic* capture, not optoelectronic. Fix the Introduction and Methods.
7. **Female mean angles:** recheck all five against Table 2 of the 2015 paper. The `QUAD2` mean equals its average minimum (both 7.5), which looks like a possible transcription error.
8. **Stamina "paradox":**
   - Say that the 5.80 min entry **fails the gate** (0.572 Hz), and that the top passing entry is `SIDE_LYING` at 1.58 min.
   - Say that the model gives side-lying no credit for body support, so the result may be an artifact.
   - Change "3.6× higher than" to "3.6× as high as", and drop or cite the "common verbal heuristic" claim.
9. **Overstated results:**
   - **Fig. 3 caption:** OpenAI models do not "dominate the raw frontier". GPT-6.3 Astra is Pareto-dominated, and three of the four frontier models are Anthropic's.
   - **Chinese labs:** they did not "sweep" FF. They placed #1, #2 and #4 raw, and 10 of 18 models chose `SCISSOR_ALIGNMENT`. Note that n=3 against n=15 supports no regional inference.
   - **xAI:** Grok did not "excel" in FF alignment or cervical scores. It ranked 11th and 12th on alignment, and 11th and 8th on cervical, of 18.
   - **Sensitivity:** delete "rather than arbitrary weighting", since no weights were tested. Scissor is an assumed analogue, not "empirical posture kinematics".
10. **Alignment citation:** Weijmar Schultz and Eichel motivate the alignment term but are not the source of its equation. Reword to say so.
11. **Methods gaps:** add the posture table (profiles, drive share, bracing). Define θ_neck,rms, θ_low and θ_high. Change "Indirectly measured postures" to "Unmeasured postures". Limit the relabeling-invariance claim to the versions tested, because v4 has no verification script.

## Clinical scope
The disclaimers are clear and appropriate, and I found no direct medical claims. Fixes 6-8 are still needed because they affect how readers interpret the biomechanics.

Sources: [male study](https://pmc.ncbi.nlm.nih.gov/articles/PMC4381984), [female study](https://pubmed.ncbi.nlm.nih.gov/25341806/), [Sidorkewicz thesis](https://uwspace.uwaterloo.ca/handle/10012/7332), [Frey-Law & Avin](https://pmc.ncbi.nlm.nih.gov/articles/PMC2891087/), [Frappier et al.](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0079342)

VERDICT: REVISE (fixes 1-11 above; 1-9 must be done before a DOI is issued)
