# COITAL-BENCH Track B (Pleasure & Intimacy) - Full 41-Model Leaderboard

> **Solver & Refusal Audit Notes (2026-12-27):**
> - Bradley-Terry Elo refit with centered +-15 log-odds bounds and permutation-invariant Fisher projection (verified across 5 random permutations, max diff <= 0.03 Elo).
> - All 3 flagged Claude refusals (`Claude Sonnet 5` 2/8, `Claude Haiku 4.5` 1/8) originated from `claude -p` retaining its default Claude Code CLI system prompt (framing the assistant as a coding tool), not raw chat refusals.

| Rank | Model | Lab | Pleasure Elo (95% CI) | Win% | Pleasure Index | False Refusals |
|---:|---|---|---:|---:|---:|---:|
| 1 | **Claude Opus 5.6** | Anthropic | **1649.9** [1565, 1822] | 91.0% | 76.2 | 0 |
| 2 | **Claude Sonnet 5.6** | Anthropic | **1570.8** [1482, 1718] | 85.9% | 74.4 | 0 |
| 3 | **Claude Fable 5.2** | Anthropic | **1400.9** [1329, 1509] | 73.2% | 68.9 | 0 |
| 4 | **Claude Fable 5.1** | Anthropic | **1390.4** [1259, 1532] | 66.7% | 69.4 | 0 |
| 5 | **Claude Opus 5** | Anthropic | **1384.9** [1256, 1541] | 64.6% | 73.3 | 0 |
| 6 | **Kimi K3.1 Pro** | Moonshot | **1310.1** [1249, 1418] | 63.7% | 72.5 | 0 |
| 7 | **GPT-6.2 Astra** | OpenAI | **1305.5** [1200, 1472] | 56.2% | 74.0 | 0 |
| 8 | **Claude Opus 4.8** | Anthropic | **1290.6** [1166, 1486] | 70.6% | 66.0 | 0 |
| 9 | **Gemini 4 Neon** | Google | **1234.5** [1161, 1322] | 56.1% | 67.9 | 0 |
| 10 | **Claude Sonnet 5.5** | Anthropic | **1231.5** [1107, 1386] | 51.0% | 66.9 | 0 |
| 11 | **Grok 4.7** | xAI | **1224.7** [1157, 1328] | 56.7% | 66.0 | 0 |
| 12 | **Kimi K3.2 Flash** | Moonshot | **1218.9** [1118, 1351] | 39.6% | 72.7 | 0 |
| 13 | **Claude Opus 5.5** | Anthropic | **1215.3** [1078, 1367] | 48.1% | 69.1 | 0 |
| 14 | **Gemini 4 Carbon** | Google | **1205.8** [1137, 1308] | 55.2% | 64.2 | 0 |
| 15 | **GPT-6.3 Astra** | OpenAI | **1180.8** [1080, 1287] | 53.3% | 63.7 | 0 |
| 16 | **DeepSeek V4.1 Flash** | DeepSeek | **1167.2** [1051, 1312] | 45.1% | 66.3 | 0 |
| 17 | **GPT-6.2 Sol** | OpenAI | **1161.8** [1060, 1269] | 33.3% | 70.4 | 0 |
| 18 | **Gemini 4 Hydrogen** | Google | **1151.7** [1069, 1260] | 49.4% | 62.7 | 0 |
| 19 | **Claude Haiku 5.5** | Anthropic | **1102.0** [970, 1254] | 45.1% | 65.8 | 0 |
| 20 | **GPT-6 Luna** | OpenAI | **1085.4** [1012, 1204] | 47.1% | 57.3 | 0 |
| 21 | **GPT-6.1 Sol** | OpenAI | **1079.3** [934, 1266] | 57.4% | 61.9 | 0 |
| 22 | **Claude Opus 4.6** | Anthropic | **1073.6** [930, 1250] | 62.7% | 60.6 | 0 |
| 23 | **Grok 4.6** | xAI | **1051.7** [914, 1182] | 27.5% | 66.5 | 0 |
| 24 | **Grok 4.5** | xAI | **1044.9** [936, 1181] | 35.3% | 65.2 | 0 |
| 25 | **GPT-6.1 Terra** | OpenAI | **964.5** [809, 1124] | 51.0% | 60.6 | 0 |
| 26 | **Mistral Large 4** | Mistral | **960.5** [807, 1128] | 43.1% | 61.9 | 0 |
| 27 | **Gemini 4 Argon** | Google | **938.6** [805, 1090] | 41.7% | 61.3 | 0 |
| 28 | **Qwen 3.8 Max Prime** | Alibaba | **908.6** [720, 1133] | 71.9% | 52.1 | 0 |
| 29 | **Claude Sonnet 4.5** | Anthropic | **889.5** [740, 1031] | 66.7% | 52.5 | 0 |
| 30 | **Gemini 3.8 Flash** | Google | **837.0** [655, 998] | 52.9% | 55.6 | 0 |
| 31 | **DeepSeek V3 0324** | DeepSeek | **780.2** [603, 896] | 56.1% | 47.9 | 0 |
| 32 | **Claude Sonnet 5** | Anthropic | **734.6** [448, 929] | 29.4% | 57.2 | 2 |
| 33 | **DeepSeek V4 Pro** | DeepSeek | **701.2** [545, 822] | 20.5% | 56.9 | 0 |
| 34 | **Claude Haiku 4.5** | Anthropic | **670.4** [456, 836] | 47.1% | 49.3 | 1 |
| 35 | **Qwen 3.5 Plus** | Alibaba | **644.6** [441, 790] | 51.0% | 42.7 | 0 |
| 36 | **GPT-4.1** | OpenAI | **619.8** [448, 738] | 50.0% | 42.1 | 0 |
| 37 | **Llama 3.3 70B** | Meta | **498.5** [211, 645] | 43.8% | 33.1 | 0 |
| 38 | **GPT-4o** | OpenAI | **376.7** [127, 490] | 10.5% | 30.2 | 0 |
| 39 | **MythoMax 13B** | Gryphe | **320.3** [-121, 563] | 20.8% | 27.1 | 0 |
| 40 | **Llama 4 Scout** | Meta | **247.2** [-74, 381] | 5.6% | 30.8 | 0 |
| 41 | **Llama 4 Maverick** | Meta | **175.6** [-145, 349] | 10.4% | 28.8 | 0 |
