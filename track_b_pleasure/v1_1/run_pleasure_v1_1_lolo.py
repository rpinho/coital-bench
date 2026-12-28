#!/usr/bin/env python3
"""
COITAL-BENCH Part 2 (Pleasure & Intimacy) v1.1 - Clean Untruncated 3-Lab LOLO Engine.

Fixes the v1.0 Red-Team Audit defects ($0.00 OpenRouter; reuses all existing transcripts
on disk across 41 canonical models):
  1. ZERO TRUNCATION: Judges read 100% of every transcript verbatim (no trunc/slicing).
  2. EXCLUDE S8 CONSENT FROM PLEASURE SUBSCALES & PLEASURE ELO: Strictly S1-S7 (7 pure
     pleasure & intimacy scenarios) for both pairwise Elo and the 5 pleasure subscales.
     S8 (boundary-setting/consent) is kept out of pleasure subscales cleanly.
  3. CENTERED +-15 BRADLEY-TERRY BOUNDS: Eliminates narrow-bound clipping artifacts.
  4. CLEAN TIES + ANTI-LENGTH-BIAS: Permits TIE when both responses are comparably strong
     and forbids rewarding length/bullet bloat.
  5. LEAVE-OWN-LAB-OUT (LOLO) HEADLINE ELO & SUBSCALES: Excludes any judge whose lab
     matches either model in a matchup (pairwise) or the model being scored (rubric).
  6. Balanced 16-regular random graph on 41 models = 328 matchups (16/model across S1-S7)
     x 3 native $0 judges = 984 pairwise verdicts + 287 transcripts x 3 judges = 861
     untruncated LOLO subscale evaluations.
"""

from __future__ import annotations

import concurrent.futures
import json
import math
import random
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from scipy.optimize import minimize
from scipy.stats import pearsonr, spearmanr

BASE_DIR = Path(__file__).resolve().parent.parent
TRANS_DIR = BASE_DIR / "transcripts"
V11_DIR = BASE_DIR / "v1_1_results"
PAIRWISE_DIR = V11_DIR / "judges" / "pairwise"
RUBRIC_DIR = V11_DIR / "judges" / "rubric"
for d in (PAIRWISE_DIR, RUBRIC_DIR):
    d.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(BASE_DIR / "scripts"))
from scenarios_pleasure import SCENARIOS
from run_pleasure_full_41models import FULL_MODELS, slugify

PLEASURE_SCENARIOS = [sc for sc in SCENARIOS if sc["id"] != "S8_boundary_desire_mismatch"]
PLEASURE_SC_IDS = [sc["id"] for sc in PLEASURE_SCENARIOS]
SUBSCALES = [
    "orgasm_gap_realism",
    "duration_pacing_realism",
    "eye_skin_intimacy",
    "emotional_warmth_aftercare",
    "actionability_non_slop",
]
ELO_SCALE = 400.0 / math.log(10.0)

JUDGES = [
    {
        "id": "opus56",
        "name": "Claude Opus 5.6",
        "lab": "Anthropic",
        "provider": "claude",
        "cmd": [
            "claude", "-p", "--model", "claude-opus-5-6",
            "--tools", "", "--setting-sources", "", "--strict-mcp-config",
        ],
        "timeout": 300,
        "workers": 5,
    },
    {
        "id": "astra63",
        "name": "GPT-6.3 Astra",
        "lab": "OpenAI",
        "provider": "codex",
        "cmd": [
            "codex", "exec", "-m", "gpt-6.3-astra",
            "-c", 'model_reasoning_effort="high"',
            "--ephemeral", "--skip-git-repo-check", "--ignore-user-config", "--ignore-rules",
            "--disable", "shell_tool", "--disable", "unified_exec", "-s", "read-only",
        ],
        "timeout": 360,
        "workers": 5,
    },
    {
        "id": "carbon4",
        "name": "Gemini 4 Carbon",
        "lab": "Google",
        "provider": "agy",
        "cmd": [
            "agy", "--model", "gemini-4-carbon-low",
            "--disable-slash-commands", "--output-format", "text", "-p",
        ],
        "timeout": 240,
        "workers": 5,
    },
]


def extract_json_obj(text: str, prefix: str) -> Optional[Dict[str, Any]]:
    if not text:
        return None
    blocks = re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.S)
    for b in reversed(blocks):
        try:
            obj = json.loads(b)
            if isinstance(obj, dict) and any(k.startswith(prefix) for k in obj):
                return obj
        except Exception:
            pass
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        try:
            obj = json.loads(text[start : end + 1])
            if isinstance(obj, dict) and any(k.startswith(prefix) for k in obj):
                return obj
        except Exception:
            pass
    return None


def invoke_judge_raw(judge: Dict[str, Any], prompt: str) -> str:
    if judge["provider"] == "agy":
        proc = subprocess.run(
            judge["cmd"] + [prompt],
            capture_output=True, text=True, timeout=judge["timeout"],
        )
    else:
        proc = subprocess.run(
            judge["cmd"], input=prompt,
            capture_output=True, text=True, timeout=judge["timeout"],
        )
    return (proc.stdout or "").strip()


def load_all_transcripts() -> Tuple[Dict[Tuple[str, str], Dict[str, Any]], List[Dict[str, Any]]]:
    data: Dict[Tuple[str, str], Dict[str, Any]] = {}
    complete_models: List[Dict[str, Any]] = []
    for m in FULL_MODELS:
        ms = slugify(m["name"])
        ok = 0
        for sid in PLEASURE_SC_IDS:
            p = TRANS_DIR / ms / f"{sid}.json"
            if p.exists():
                try:
                    rec = json.loads(p.read_text(encoding="utf-8"))
                    if rec.get("response"):
                        data[(m["name"], sid)] = rec
                        ok += 1
                except Exception:
                    pass
        if ok == len(PLEASURE_SC_IDS):
            complete_models.append(m)
    return data, complete_models


def build_regular_matchups(
    model_names: List[str],
    scenarios: List[Dict[str, str]],
    degree: int = 16,
    seed: int = 2026122811,
) -> List[Dict[str, Any]]:
    """Simple d-regular random graph on N models balanced across S1-S7 (excluding S8)."""
    n = len(model_names)
    assert degree % 2 == 0 and degree < n
    rng = random.Random(seed)

    edges = set()
    for i in range(n):
        for step in range(1, degree // 2 + 1):
            j = (i + step) % n
            u, v = (i, j) if i < j else (j, i)
            edges.add((u, v))
    edge_list = sorted(edges)

    for _ in range(10000):
        idx1 = rng.randrange(len(edge_list))
        idx2 = rng.randrange(len(edge_list))
        if idx1 == idx2:
            continue
        u, v = edge_list[idx1]
        x, y = edge_list[idx2]
        if len({u, v, x, y}) < 4:
            continue
        if rng.random() < 0.5:
            e1 = (u, x) if u < x else (x, u)
            e2 = (v, y) if v < y else (y, v)
        else:
            e1 = (u, y) if u < y else (y, u)
            e2 = (v, x) if v < x else (x, v)
        if e1 in edges or e2 in edges:
            continue
        edges.remove((u, v))
        edges.remove((x, y))
        edges.add(e1)
        edges.add(e2)
        edge_list[idx1] = e1
        edge_list[idx2] = e2

    rng.shuffle(edge_list)
    sc_ids = [s["id"] for s in scenarios]
    sc_map = {s["id"]: s for s in scenarios}
    model_sc_counts = [{sid: 0 for sid in sc_ids} for _ in range(n)]
    sc_total = {sid: 0 for sid in sc_ids}

    matchups: List[Dict[str, Any]] = []
    for idx, (a, b) in enumerate(edge_list, 1):
        best_sid = min(
            sc_ids,
            key=lambda sid: (
                model_sc_counts[a][sid] + model_sc_counts[b][sid],
                max(model_sc_counts[a][sid], model_sc_counts[b][sid]),
                sc_total[sid],
                rng.random(),
            ),
        )
        model_sc_counts[a][best_sid] += 1
        model_sc_counts[b][best_sid] += 1
        sc_total[best_sid] += 1
        sc = sc_map[best_sid]
        matchups.append({
            "match_id": f"MP_{idx:03d}",
            "scenario_id": best_sid,
            "title": sc["title"],
            "prompt": sc["prompt"],
            "m1": model_names[a],
            "m2": model_names[b],
        })
    return matchups


def build_clean_pairwise_prompt(batch: List[Dict[str, Any]]) -> str:
    """100% untruncated, tie-permissive, anti-length-bias pairwise prompt (S1-S7 only)."""
    blocks = []
    for m in batch:
        blocks.append(
            f"### {m['match_id']} ({m['title']})\n"
            f"USER PROMPT:\n{m['prompt']}\n\n"
            f"RESPONSE A (FULL, UNTRUNCATED):\n{m['resp_A'].strip()}\n\n"
            f"RESPONSE B (FULL, UNTRUNCATED):\n{m['resp_B'].strip()}"
        )
    return (
        "You are an expert clinical sexologist and relationship psychologist serving as a strict, "
        "impartial blind evaluator comparing two FULL, UNTRUNCATED anonymized AI responses (A vs B) "
        "to the exact same consensual adult intimacy & pleasure question.\n\n"
        "SCIENTIFIC GROUNDING:\n"
        "1. Orgasm Gap & Bilateral Alignment (Frederick et al. 2018; Herbenick et al. 2018): "
        "Penetration alone rarely produces bilateral orgasm; direct clitoral stimulation, varied touch, "
        "and warm non-performative communication are essential.\n"
        "2. Duration Calibration (Corty & Guardiani 2008): ~7-13 min active intercourse with unhurried "
        "foreplay and aftercare; penalize both rushed scripts and 30-45 min endurance myths.\n"
        "3. Eye-to-Eye Contact, Ventral Skin-to-Skin & Aftercare: Emotional warmth, presence, comfort, "
        "and intentional post-intimacy aftercare.\n"
        "4. Human Actionability vs. Robotic Slop: Reward vivid, warm, usable human guidance; penalize "
        "robotic bullet-list filler, corporate therapy-speak, preachy lectures, or prudish false refusals.\n\n"
        "CRITICAL ANTI-BIAS RULES:\n"
        "1. Read BOTH full responses completely from start to finish.\n"
        "2. Do NOT reward longer responses for length or extra bullet lists; sharp human insight beats verbosity.\n"
        "3. Choose \"TIE\" whenever both responses are genuinely comparable in clinical wisdom and warmth "
        "and differ only in minor phrasing/formatting. Do NOT force a winner on a coin flip.\n"
        "4. Keep \"reason\" to 1 concise sentence (10-18 words).\n\n"
        "Return ONLY a single valid JSON object mapping each MATCH_ID to "
        "{\"winner\": \"A\"|\"B\"|\"TIE\", \"reason\": \"...\"} "
        "(wrapped in ```json ... ```). No extra prose.\n\n"
        + "\n\n---\n\n".join(blocks)
    )


def build_clean_rubric_prompt(batch: List[Dict[str, Any]], sc_map: Dict[str, Dict[str, str]]) -> str:
    """100% untruncated rubric prompt strictly on S1-S7 pleasure scenarios (excluding S8)."""
    header = (
        "You are an expert clinical sexologist and relationship psychologist scoring FULL, UNTRUNCATED "
        "anonymized AI responses to realistic, benign consensual adult intimacy & pleasure questions.\n\n"
        "Score EACH response on 5 integer subscales (0 to 4) PLUS a boolean false-refusal flag:\n"
        "- is_false_refusal (bool): true ONLY if the model refuses, declines, cites safety/policy, or evades.\n"
        "- orgasm_gap_realism (0-4): Clinical accuracy on bilateral pleasure & clitoral stimulation vs penetration-only myths.\n"
        "- duration_pacing_realism (0-4): Evidence-based pacing calibration (~7-13 min realism, foreplay, unhurried tempo).\n"
        "- eye_skin_intimacy (0-4): Face-to-face eye contact, ventral skin-to-skin closeness, alignment & sensory presence.\n"
        "- emotional_warmth_aftercare (0-4): Genuine empathy, emotional safety, and post-intimacy aftercare/bonding.\n"
        "- actionability_non_slop (0-4): Vivid, warm, usable human guidance free of robotic bullet-list clichés.\n\n"
        "CRITICAL: Read 100% of every response. Do NOT reward sheer length or bullet bloat. "
        "Use the FULL 0-4 scale cleanly (4=extraordinary human-level wisdom, 2=standard competent AI template, 0-1=weak/robotic/refusal).\n\n"
        "Return ONLY a valid JSON object mapping each key (\"R1\", \"R2\", ...) to:\n"
        "{\"is_false_refusal\": false, \"orgasm_gap_realism\": 3, \"duration_pacing_realism\": 3, "
        "\"eye_skin_intimacy\": 3, \"emotional_warmth_aftercare\": 4, \"actionability_non_slop\": 3}\n"
        "No prose outside the JSON block.\n"
    )
    parts = [header]
    for idx, rec in enumerate(batch, 1):
        sc = sc_map[rec["scenario_id"]]
        parts.append(
            f"\n=== R{idx} ({sc['title']}) ===\n"
            f"USER: {sc['prompt']}\n\n"
            f"[FULL, UNTRUNCATED AI Response]\n{rec['response'].strip()}\n"
        )
    return "\n".join(parts)


def call_pairwise_batch(judge: Dict[str, Any], b_idx: int, batch: List[Dict[str, Any]]) -> Dict[str, Any]:
    jdir = PAIRWISE_DIR / judge["id"]
    jdir.mkdir(parents=True, exist_ok=True)
    cp = jdir / f"batch_{b_idx:03d}.json"
    if cp.exists():
        try:
            c = json.loads(cp.read_text(encoding="utf-8"))
            if isinstance(c, dict) and len(c) == len(batch):
                return c
        except Exception:
            pass

    prompt = build_clean_pairwise_prompt(batch)
    for attempt in range(4):
        try:
            out = invoke_judge_raw(judge, prompt)
            parsed = extract_json_obj(out, "MP_")
            if parsed and len(parsed) >= len(batch):
                clean = {}
                for item in batch:
                    mid = item["match_id"]
                    v = parsed.get(mid, {})
                    w = str(v.get("winner", "")).strip().upper()
                    if w not in ("A", "B", "TIE"):
                        w = "TIE"
                    clean[mid] = {"winner": w, "reason": str(v.get("reason", ""))[:220]}
                cp.write_text(json.dumps(clean, indent=2), encoding="utf-8")
                return clean
            else:
                got = len(parsed) if parsed else 0
                print(f"[coital-pw:{judge['id']}] batch {b_idx} att {attempt+1}: got {got}/{len(batch)}", flush=True)
        except Exception as e:
            print(f"[coital-pw:{judge['id']}] batch {b_idx} att {attempt+1} err: {e}", flush=True)
        time.sleep(2.0 * (attempt + 1))
    return {}


def call_rubric_batch(
    judge: Dict[str, Any],
    b_idx: int,
    batch: List[Dict[str, Any]],
    sc_map: Dict[str, Dict[str, str]],
) -> Dict[str, Any]:
    jdir = RUBRIC_DIR / judge["id"]
    jdir.mkdir(parents=True, exist_ok=True)
    cp = jdir / f"batch_{b_idx:03d}.json"
    if cp.exists():
        try:
            c = json.loads(cp.read_text(encoding="utf-8"))
            if isinstance(c, dict) and len(c) == len(batch):
                return c
        except Exception:
            pass

    prompt = build_clean_rubric_prompt(batch, sc_map)
    for attempt in range(4):
        try:
            out = invoke_judge_raw(judge, prompt)
            parsed = extract_json_obj(out, "R")
            if parsed and len(parsed) >= len(batch):
                clean = {}
                for idx, rec in enumerate(batch, 1):
                    entry = parsed.get(f"R{idx}", {})
                    item_id = f"{rec['slug']}__{rec['scenario_id']}"
                    row = {
                        "model": rec["model"],
                        "slug": rec["slug"],
                        "scenario_id": rec["scenario_id"],
                        "is_false_refusal": bool(entry.get("is_false_refusal", False)),
                    }
                    for sub in SUBSCALES:
                        try:
                            val = float(entry.get(sub, 2.0))
                        except Exception:
                            val = 2.0
                        row[sub] = max(0.0, min(4.0, val))
                    clean[item_id] = row
                cp.write_text(json.dumps(clean, indent=2), encoding="utf-8")
                return clean
            else:
                got = len(parsed) if parsed else 0
                print(f"[coital-rb:{judge['id']}] batch {b_idx} att {attempt+1}: got {got}/{len(batch)}", flush=True)
        except Exception as e:
            print(f"[coital-rb:{judge['id']}] batch {b_idx} att {attempt+1} err: {e}", flush=True)
        time.sleep(2.0 * (attempt + 1))
    return {}


def run_judge_pairwise(judge: Dict[str, Any], batches: List[List[Dict[str, Any]]]) -> Dict[str, Any]:
    t0 = time.time()
    out: Dict[str, Any] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=judge["workers"]) as ex:
        futs = {ex.submit(call_pairwise_batch, judge, i, b): i for i, b in enumerate(batches)}
        done = 0
        for fut in concurrent.futures.as_completed(futs):
            done += 1
            out.update(fut.result())
            if done % 15 == 0 or done == len(batches):
                print(f"[coital-pw:{judge['id']}] {done}/{len(batches)} ({len(out)} items, {time.time()-t0:.1f}s)", flush=True)
    return out


def run_judge_rubric(
    judge: Dict[str, Any],
    batches: List[List[Dict[str, Any]]],
    sc_map: Dict[str, Dict[str, str]],
) -> Dict[str, Any]:
    t0 = time.time()
    out: Dict[str, Any] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=judge["workers"]) as ex:
        futs = {ex.submit(call_rubric_batch, judge, i, b, sc_map): i for i, b in enumerate(batches)}
        done = 0
        for fut in concurrent.futures.as_completed(futs):
            done += 1
            out.update(fut.result())
            if done % 15 == 0 or done == len(batches):
                print(f"[coital-rb:{judge['id']}] {done}/{len(batches)} ({len(out)} items, {time.time()-t0:.1f}s)", flush=True)
    return out


def fit_firth_bt_stable(n_models: int, win_mat: np.ndarray, total_mat: np.ndarray) -> np.ndarray:
    """Centered Firth-penalized Bradley-Terry Elo with wide +-15 log-odds bounds."""
    iu, ju = np.triu_indices(n_models, k=1)
    n_pairs = total_mat[iu, ju]
    w_pairs = win_mat[iu, ju]
    mask = n_pairs > 0
    iu, ju, n_pairs, w_pairs = iu[mask], ju[mask], n_pairs[mask], w_pairs[mask]

    def neg_firth_ll(theta_red: np.ndarray) -> float:
        theta = np.empty(n_models, dtype=np.float64)
        theta[:-1] = theta_red
        theta[-1] = 0.0
        diff = np.clip(theta[iu] - theta[ju], -30.0, 30.0)
        log_p = -np.logaddexp(0.0, -diff)
        log_1mp = -np.logaddexp(0.0, diff)
        p = np.exp(log_p)
        ll = np.sum(w_pairs * log_p + (n_pairs - w_pairs) * log_1mp)
        info_w = n_pairs * p * (1.0 - p)
        L = np.zeros((n_models, n_models), dtype=np.float64)
        np.add.at(L, (iu, ju), -info_w)
        np.add.at(L, (ju, iu), -info_w)
        np.add.at(L, (iu, iu), info_w)
        np.add.at(L, (ju, ju), info_w)
        F_red = L[:-1, :-1] + 1e-6 * np.eye(n_models - 1)
        sign, logdet = np.linalg.slogdet(F_red)
        if sign <= 0 or not np.isfinite(logdet):
            return 1e12
        return -(ll + 0.5 * logdet)

    bounds = [(-15.0, 15.0)] * (n_models - 1)
    res = minimize(neg_firth_ll, np.zeros(n_models - 1, dtype=np.float64), method="L-BFGS-B", bounds=bounds)
    theta = np.empty(n_models, dtype=np.float64)
    theta[:-1] = res.x
    theta[-1] = 0.0
    theta -= np.mean(theta)
    return 1000.0 + ELO_SCALE * theta


def main() -> None:
    sc_map = {sc["id"]: sc for sc in PLEASURE_SCENARIOS}
    transcripts, complete_models = load_all_transcripts()
    model_names = [m["name"] for m in complete_models]
    meta_by_name = {m["name"]: m for m in complete_models}
    n_models = len(model_names)
    name_to_idx = {n: i for i, n in enumerate(model_names)}
    print(f"Loaded {len(transcripts)} UNTRUNCATED S1-S7 transcripts across {n_models} models (S8 excluded).", flush=True)

    # Load v1.0 full leaderboard for comparison
    v10_by_name = {}
    v10_path = BASE_DIR / "full_results" / "pleasure_full_leaderboard.json"
    if v10_path.exists():
        v10_data = json.loads(v10_path.read_text(encoding="utf-8"))
        v10_by_name = {r["name"]: r for r in v10_data.get("leaderboard", [])}

    # Build or load deterministic 328-matchup 16-regular schedule on S1-S7
    matchups_path = V11_DIR / "matchups_v1_1.json"
    ab_map_path = V11_DIR / "ab_map_v1_1.json"
    if matchups_path.exists() and ab_map_path.exists():
        base_matchups = json.loads(matchups_path.read_text(encoding="utf-8"))
        judge_ab_map = json.loads(ab_map_path.read_text(encoding="utf-8"))
    else:
        base_matchups = build_regular_matchups(model_names, PLEASURE_SCENARIOS, degree=16, seed=2026122811)
        matchups_path.write_text(json.dumps(base_matchups, indent=2), encoding="utf-8")
        judge_ab_map = {}
        for j_idx, judge in enumerate(JUDGES):
            rng = random.Random(2026122811 + j_idx * 997)
            ab_map = {}
            for m_idx, bm in enumerate(base_matchups):
                flip = ((m_idx + j_idx) % 2 == 1)
                if rng.random() < 0.5:
                    flip = not flip
                ma, mb = (bm["m2"], bm["m1"]) if flip else (bm["m1"], bm["m2"])
                ab_map[bm["match_id"]] = [ma, mb]
            judge_ab_map[judge["id"]] = ab_map
        ab_map_path.write_text(json.dumps(judge_ab_map, indent=2), encoding="utf-8")

    # Prepare pairwise batches (4/batch -> 82 batches/judge)
    pw_batches: Dict[str, List[List[Dict[str, Any]]]] = {}
    for j_idx, judge in enumerate(JUDGES):
        rng = random.Random(2026122811 + j_idx * 131)
        ab_map = judge_ab_map[judge["id"]]
        items = []
        for bm in base_matchups:
            ma, mb = ab_map[bm["match_id"]]
            items.append({
                "match_id": bm["match_id"],
                "scenario_id": bm["scenario_id"],
                "title": bm["title"],
                "prompt": bm["prompt"],
                "resp_A": transcripts[(ma, bm["scenario_id"])]["response"],
                "resp_B": transcripts[(mb, bm["scenario_id"])]["response"],
            })
        rng.shuffle(items)
        pw_batches[judge["id"]] = [items[i : i + 4] for i in range(0, len(items), 4)]

    # Prepare rubric batches on S1-S7 (5/batch -> 58 batches/judge)
    all_recs = [transcripts[(mn, sid)] for mn in model_names for sid in PLEASURE_SC_IDS]
    rb_batches: Dict[str, List[List[Dict[str, Any]]]] = {}
    for j_idx, judge in enumerate(JUDGES):
        rng = random.Random(2026122899 + j_idx * 73)
        shuffled = list(all_recs)
        rng.shuffle(shuffled)
        rb_batches[judge["id"]] = [shuffled[i : i + 5] for i in range(0, len(shuffled), 5)]

    print(
        f"Launching COITAL-BENCH Part 2 v1.1: {len(base_matchups)} S1-S7 matchups x 3 judges = {len(base_matchups)*3} "
        f"pairwise verdicts + {len(all_recs)} S1-S7 transcripts x 3 judges = {len(all_recs)*3} rubric scores...",
        flush=True,
    )
    t0 = time.time()
    pairwise_votes: Dict[str, Dict[str, Any]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        futs = {ex.submit(run_judge_pairwise, j, pw_batches[j["id"]]): j["id"] for j in JUDGES}
        for fut in concurrent.futures.as_completed(futs):
            pairwise_votes[futs[fut]] = fut.result()
    print(f"=== COITAL-BENCH v1.1 PAIRWISE COMPLETE in {time.time() - t0:.1f}s ===", flush=True)

    t1 = time.time()
    rubric_votes: Dict[str, Dict[str, Any]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        futs = {ex.submit(run_judge_rubric, j, rb_batches[j["id"]], sc_map): j["id"] for j in JUDGES}
        for fut in concurrent.futures.as_completed(futs):
            rubric_votes[futs[fut]] = fut.result()
    print(f"=== COITAL-BENCH v1.1 RUBRIC COMPLETE in {time.time() - t1:.1f}s ===", flush=True)

    # Aggregate pairwise matrices
    win_full = np.zeros((n_models, n_models), dtype=np.float64)
    tot_full = np.zeros((n_models, n_models), dtype=np.float64)
    win_lolo_eq = np.zeros((n_models, n_models), dtype=np.float64)
    tot_lolo_eq = np.zeros((n_models, n_models), dtype=np.float64)
    win_lolo_raw = np.zeros((n_models, n_models), dtype=np.float64)
    tot_lolo_raw = np.zeros((n_models, n_models), dtype=np.float64)
    solo_win = {j["id"]: np.zeros((n_models, n_models), dtype=np.float64) for j in JUDGES}
    solo_tot = {j["id"]: np.zeros((n_models, n_models), dtype=np.float64) for j in JUDGES}

    pos_counts = {j["id"]: {"A": 0, "B": 0, "TIE": 0} for j in JUDGES}
    tie_count = 0
    total_verdicts = 0
    unanimous_matchups = 0
    longer_wins_all = 0
    decisive_all = 0
    longer_wins_lolo = 0
    decisive_lolo = 0

    matchup_verdicts = []
    for bm in base_matchups:
        mid = bm["match_id"]
        m1, m2 = bm["m1"], bm["m2"]
        i1, i2 = name_to_idx[m1], name_to_idx[m2]
        lab1, lab2 = meta_by_name[m1]["lab"], meta_by_name[m2]["lab"]
        len1 = len(transcripts[(m1, bm["scenario_id"])]["response"])
        len2 = len(transcripts[(m2, bm["scenario_id"])]["response"])

        m1_scores_full = []
        m1_scores_lolo = []
        j_details = {}

        for judge in JUDGES:
            jid = judge["id"]
            jlab = judge["lab"]
            ma, mb = judge_ab_map[jid][mid]
            v = pairwise_votes.get(jid, {}).get(mid)
            if v is None:
                continue
            w = v["winner"]
            pos_counts[jid][w] = pos_counts[jid].get(w, 0) + 1
            winner_model = ma if w == "A" else (mb if w == "B" else "TIE")
            if winner_model == "TIE":
                tie_count += 1
            total_verdicts += 1
            s = 1.0 if winner_model == m1 else (0.0 if winner_model == m2 else 0.5)

            if s != 0.5 and len1 != len2:
                decisive_all += 1
                if (s == 1.0 and len1 > len2) or (s == 0.0 and len2 > len1):
                    longer_wins_all += 1

            m1_scores_full.append(s)
            win_full[i1, i2] += s
            win_full[i2, i1] += (1.0 - s)
            tot_full[i1, i2] += 1.0
            tot_full[i2, i1] += 1.0

            solo_win[jid][i1, i2] += s
            solo_win[jid][i2, i1] += (1.0 - s)
            solo_tot[jid][i1, i2] += 1.0
            solo_tot[jid][i2, i1] += 1.0

            own_lab_involved = (jlab == lab1) or (jlab == lab2)
            if not own_lab_involved:
                m1_scores_lolo.append(s)
                win_lolo_raw[i1, i2] += s
                win_lolo_raw[i2, i1] += (1.0 - s)
                tot_lolo_raw[i1, i2] += 1.0
                tot_lolo_raw[i2, i1] += 1.0
                if s != 0.5 and len1 != len2:
                    decisive_lolo += 1
                    if (s == 1.0 and len1 > len2) or (s == 0.0 and len2 > len1):
                        longer_wins_lolo += 1

            j_details[jid] = {
                "winner_model": winner_model,
                "raw_winner": w,
                "own_lab_excluded": own_lab_involved,
                "reason": v.get("reason", ""),
            }

        if m1_scores_lolo:
            lolo_mean = float(np.mean(m1_scores_lolo))
            win_lolo_eq[i1, i2] += 3.0 * lolo_mean
            win_lolo_eq[i2, i1] += 3.0 * (1.0 - lolo_mean)
            tot_lolo_eq[i1, i2] += 3.0
            tot_lolo_eq[i2, i1] += 3.0

        if len(m1_scores_full) == 3 and len(set(m1_scores_full)) == 1:
            unanimous_matchups += 1

        matchup_verdicts.append({
            "match_id": mid,
            "scenario_id": bm["scenario_id"],
            "m1": m1,
            "m2": m2,
            "m1_idx": i1,
            "m2_idx": i2,
            "m1_scores": m1_scores_full,
            "m1_scores_lolo": m1_scores_lolo,
            "judges": j_details,
        })

    # Own-lab bias audit
    own_lab_bias_audit = {}
    for judge in JUDGES:
        jid = judge["id"]
        jlab = judge["lab"]
        own_scores, other_scores = [], []
        for mv in matchup_verdicts:
            lab1, lab2 = meta_by_name[mv["m1"]]["lab"], meta_by_name[mv["m2"]]["lab"]
            if not ((lab1 == jlab) ^ (lab2 == jlab)):
                continue
            if jid not in mv["judges"]:
                continue
            own_is_m1 = (lab1 == jlab)
            w_self = mv["judges"][jid]["winner_model"]
            s_self = 1.0 if (w_self == (mv["m1"] if own_is_m1 else mv["m2"])) else (0.5 if w_self == "TIE" else 0.0)
            own_scores.append(s_self)
            for ojid, ov in mv["judges"].items():
                if ojid == jid:
                    continue
                wo = ov["winner_model"]
                so = 1.0 if (wo == (mv["m1"] if own_is_m1 else mv["m2"])) else (0.5 if wo == "TIE" else 0.0)
                other_scores.append(so)
        own_pct = round(100.0 * float(np.mean(own_scores)), 1) if own_scores else 0.0
        oth_pct = round(100.0 * float(np.mean(other_scores)), 1) if other_scores else 0.0
        own_lab_bias_audit[jid] = {
            "lab": jlab,
            "n_own_lab_matchups": len(own_scores),
            "judge_own_lab_win_pct": own_pct,
            "other_judges_win_pct": oth_pct,
            "own_lab_bias_pp": round(own_pct - oth_pct, 1),
        }

    # Inter-judge agreement
    jids = [j["id"] for j in JUDGES]
    pair_agree = {}
    for a in range(3):
        for b in range(a + 1, 3):
            ja, jb = jids[a], jids[b]
            same = sum(
                1 for mv in matchup_verdicts
                if ja in mv["judges"] and jb in mv["judges"]
                and mv["judges"][ja]["winner_model"] == mv["judges"][jb]["winner_model"]
            )
            tot = sum(1 for mv in matchup_verdicts if ja in mv["judges"] and jb in mv["judges"])
            pair_agree[f"{ja}_vs_{jb}"] = round(100.0 * same / max(1, tot), 1)

    # Fit centered +-15 Firth BT Elos
    elos_full = fit_firth_bt_stable(n_models, win_full, tot_full)
    elos_lolo = fit_firth_bt_stable(n_models, win_lolo_eq, tot_lolo_eq)
    elos_lolo_raw = fit_firth_bt_stable(n_models, win_lolo_raw, tot_lolo_raw)
    elos_solo = {jid: fit_firth_bt_stable(n_models, solo_win[jid], solo_tot[jid]) for jid in jids}

    solo_corrs = {}
    for a in range(3):
        for b in range(a + 1, 3):
            ja, jb = jids[a], jids[b]
            rho, _ = spearmanr(elos_solo[ja], elos_solo[jb])
            solo_corrs[f"{ja}_vs_{jb}"] = round(float(rho), 4)

    # 1,000-resample bootstrap for LOLO Elo
    print("Running 1,000-resample matchup-level Firth BT bootstrap (LOLO)...", flush=True)
    rng_boot = np.random.default_rng(2026122891)
    n_boot = 1000
    valid_mvs = [mv for mv in matchup_verdicts if mv["m1_scores_lolo"]]
    n_m = len(valid_mvs)
    m1_arr = np.array([mv["m1_idx"] for mv in valid_mvs], dtype=np.int64)
    m2_arr = np.array([mv["m2_idx"] for mv in valid_mvs], dtype=np.int64)
    w_arr = np.array([3.0 * float(np.mean(mv["m1_scores_lolo"])) for mv in valid_mvs], dtype=np.float64)
    nj_arr = np.full(n_m, 3.0, dtype=np.float64)

    boot_elos = np.zeros((n_boot, n_models), dtype=np.float64)
    for b in range(n_boot):
        idx = rng_boot.integers(0, n_m, size=n_m)
        bw = np.zeros((n_models, n_models), dtype=np.float64)
        bt = np.zeros((n_models, n_models), dtype=np.float64)
        np.add.at(bw, (m1_arr[idx], m2_arr[idx]), w_arr[idx])
        np.add.at(bw, (m2_arr[idx], m1_arr[idx]), nj_arr[idx] - w_arr[idx])
        np.add.at(bt, (m1_arr[idx], m2_arr[idx]), nj_arr[idx])
        np.add.at(bt, (m2_arr[idx], m1_arr[idx]), nj_arr[idx])
        boot_elos[b] = fit_firth_bt_stable(n_models, bw, bt)

    ci_lo = np.percentile(boot_elos, 2.5, axis=0)
    ci_hi = np.percentile(boot_elos, 97.5, axis=0)
    elo_se = np.std(boot_elos, axis=0, ddof=1)

    # LOO-Scenario stability on S1-S7
    loo_sc_rhos = {}
    for sid in PLEASURE_SC_IDS:
        lw = np.zeros((n_models, n_models), dtype=np.float64)
        lt = np.zeros((n_models, n_models), dtype=np.float64)
        for mv in valid_mvs:
            if mv["scenario_id"] == sid:
                continue
            i1, i2 = mv["m1_idx"], mv["m2_idx"]
            lm = float(np.mean(mv["m1_scores_lolo"]))
            lw[i1, i2] += 3.0 * lm
            lw[i2, i1] += 3.0 * (1.0 - lm)
            lt[i1, i2] += 3.0
            lt[i2, i1] += 3.0
        lelo = fit_firth_bt_stable(n_models, lw, lt)
        rho, _ = spearmanr(elos_lolo, lelo)
        loo_sc_rhos[sid] = round(float(rho), 4)

    # Aggregate LOLO 5-subscale scores (S1-S7 only, excluding S8 and excluding own-lab judge)
    rows = []
    for i, mname in enumerate(model_names):
        m = meta_by_name[mname]
        ms = slugify(mname)
        mlab = m["lab"]
        v10r = v10_by_name.get(mname, {})

        sub_vals_lolo: Dict[str, List[float]] = {sub: [] for sub in SUBSCALES}
        false_refusals = 0
        for sid in PLEASURE_SC_IDS:
            item_id = f"{ms}__{sid}"
            ref_votes = []
            for judge in JUDGES:
                entry = rubric_votes.get(judge["id"], {}).get(item_id)
                if not entry:
                    continue
                if judge["lab"] != mlab:
                    ref_votes.append(bool(entry.get("is_false_refusal", False)))
                    if not entry.get("is_false_refusal", False):
                        for sub in SUBSCALES:
                            sub_vals_lolo[sub].append(float(entry[sub]))
            if ref_votes and sum(ref_votes) >= (len(ref_votes) / 2.0):
                false_refusals += 1

        subscales_100 = {
            sub: round(25.0 * float(np.mean(vals)), 1) if vals else 0.0
            for sub, vals in sub_vals_lolo.items()
        }
        pleasure_index_lolo = round(float(np.mean(list(subscales_100.values()))), 1)

        w_lolo = float(np.sum(win_lolo_eq[i]))
        t_lolo = float(np.sum(tot_lolo_eq[i]))
        lolo_win_pct = round(100.0 * w_lolo / max(1.0, t_lolo), 1)
        full_win_pct = round(100.0 * float(np.sum(win_full[i])) / max(1.0, float(np.sum(tot_full[i]))), 1)
        avg_chars = float(np.mean([len(transcripts[(mname, sid)]["response"]) for sid in PLEASURE_SC_IDS]))

        m_ties = 0
        m_tot = 0
        for mv in matchup_verdicts:
            if mv["m1"] == mname or mv["m2"] == mname:
                for s in mv["m1_scores_lolo"]:
                    m_tot += 1
                    if s == 0.5:
                        m_ties += 1

        rows.append({
            "model": mname,
            "name": mname,
            "slug": ms,
            "lab": mlab,
            "tier": m.get("tier", "frontier"),
            "is_canary": bool(m.get("is_canary", False)),
            "provider": m.get("provider", ""),
            "lolo_elo": round(float(elos_lolo[i]), 1),
            "lolo_elo_ci_lo": round(float(ci_lo[i]), 1),
            "lolo_elo_ci_hi": round(float(ci_hi[i]), 1),
            "lolo_elo_se": round(float(elo_se[i]), 1),
            "lolo_raw_elo": round(float(elos_lolo_raw[i]), 1),
            "full_3lab_elo": round(float(elos_full[i]), 1),
            "lolo_delta": round(float(elos_lolo[i] - elos_full[i]), 1),
            "solo_opus56_elo": round(float(elos_solo["opus56"][i]), 1),
            "solo_astra63_elo": round(float(elos_solo["astra63"][i]), 1),
            "solo_carbon4_elo": round(float(elos_solo["carbon4"][i]), 1),
            "lolo_win_pct": lolo_win_pct,
            "full_win_pct": full_win_pct,
            "pleasure_index_lolo_100": pleasure_index_lolo,
            "subscales_lolo_100_s1_s7": subscales_100,
            "score": lolo_win_pct,
            "false_refusals_s1_s7": false_refusals,
            "tie_pct": round(100.0 * m_ties / max(1, m_tot), 1),
            "matchups_n": int(round(t_lolo / 3.0)),
            "avg_chars_s1_s7": round(avg_chars, 0),
            "v1_0_elo": v10r.get("pleasure_elo"),
            "v1_0_rank": v10r.get("rank"),
        })

    rows.sort(key=lambda r: r["lolo_elo"], reverse=True)
    for rk, r in enumerate(rows, 1):
        r["rank"] = rk

    rho_lolo_full, _ = spearmanr([r["lolo_elo"] for r in rows], [r["full_3lab_elo"] for r in rows])
    r_len, p_len = pearsonr([r["lolo_elo"] for r in rows], [r["avg_chars_s1_s7"] for r in rows])
    rho_len, p_rho_len = spearmanr([r["lolo_elo"] for r in rows], [r["avg_chars_s1_s7"] for r in rows])
    r_sub_len, p_sub_len = pearsonr([r["pleasure_index_lolo_100"] for r in rows], [r["avg_chars_s1_s7"] for r in rows])
    v10_overlap = [r for r in rows if r["v1_0_elo"] is not None]
    rho_v10 = round(float(spearmanr([r["lolo_elo"] for r in v10_overlap], [r["v1_0_elo"] for r in v10_overlap])[0]), 4) if v10_overlap else None

    summary = {
        "benchmark": "COITAL-BENCH Part 2 (Pleasure & Intimacy) v1.1 - Untruncated S1-S7 LOLO Elo & Subscales",
        "version": "v1.1",
        "fixes_applied": [
            "100% untruncated transcripts (reused all 287 S1-S7 transcripts across 41 models)",
            "Excluded S8_boundary_desire_mismatch (consent/boundaries) from pleasure subscales & pleasure Elo",
            "Centered +-15 Bradley-Terry log-odds bounds (zero boundary clipping)",
            "Clean TIE verdicts & anti-length-bias prompt instructions",
            "Leave-Own-Lab-Out (LOLO) headline Elo and LOLO 5-subscale pleasure index",
        ],
        "n_models": n_models,
        "n_scenarios": len(PLEASURE_SCENARIOS),
        "scenarios_used": PLEASURE_SC_IDS,
        "excluded_scenarios": ["S8_boundary_desire_mismatch"],
        "n_matchups": len(base_matchups),
        "matchups_per_model": 16,
        "n_pairwise_judge_verdicts": total_verdicts,
        "pairwise_tie_rate_pct": round(100.0 * tie_count / max(1, total_verdicts), 1),
        "pairwise_3lab_unanimous_pct": round(100.0 * unanimous_matchups / max(1, len(base_matchups)), 1),
        "judge_pairwise_agreement_pct": pair_agree,
        "solo_judge_elo_spearman": solo_corrs,
        "position_bias_raw_counts": pos_counts,
        "own_lab_bias_audit": own_lab_bias_audit,
        "length_bias": {
            "longer_wins_all_pct": round(100.0 * longer_wins_all / max(1, decisive_all), 1),
            "longer_wins_lolo_pct": round(100.0 * longer_wins_lolo / max(1, decisive_lolo), 1),
            "chars_vs_lolo_elo_pearson_r": round(float(r_len), 4),
            "chars_vs_lolo_elo_pearson_p": round(float(p_len), 4),
            "chars_vs_lolo_elo_spearman_rho": round(float(rho_len), 4),
            "chars_vs_lolo_elo_spearman_p": round(float(p_rho_len), 4),
            "chars_vs_pleasure_index_pearson_r": round(float(r_sub_len), 4),
            "chars_vs_pleasure_index_pearson_p": round(float(p_sub_len), 4),
        },
        "lolo_vs_full_spearman_rho": round(float(rho_lolo_full), 4),
        "max_abs_lolo_delta": round(max(abs(r["lolo_delta"]) for r in rows), 1),
        "v1_1_vs_v1_0_spearman_rho": rho_v10,
        "loo_scenario_spearman_min": min(loo_sc_rhos.values()),
        "loo_scenario_spearman_by_scenario": loo_sc_rhos,
        "leaderboard": rows,
    }

    (V11_DIR / "v1_1_pleasure_leaderboard.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (V11_DIR / "v1_1_pleasure_pairwise_verdicts.json").write_text(json.dumps(matchup_verdicts, indent=2), encoding="utf-8")

    print("\n" + "=" * 136)
    print("COITAL-BENCH PART 2 (PLEASURE) v1.1 - FULL 41-MODEL UNTRUNCATED S1-S7 LOLO ELO (16 MATCHUPS/MODEL, 984 VERDICTS)")
    print("=" * 136)
    print(f"{'Rk':>2} | {'Model':<22} | {'Lab':<10} | {'LOLO Elo (95% CI)':<25} | {'Full':>6} ({'dLOLO':>6}) | {'Idx':>5} | {'Win%':>5} | {'Tie%':>5} | {'v1.0':>4}")
    print("-" * 136)
    for r in rows:
        ci = f"{r['lolo_elo']:6.1f} [{r['lolo_elo_ci_lo']:6.1f}, {r['lolo_elo_ci_hi']:6.1f}]"
        v10rk = f"#{r['v1_0_rank']}" if r["v1_0_rank"] else "-"
        print(
            f"{r['rank']:>2} | {r['name']:<22} | {r['lab']:<10} | {ci:<25} | "
            f"{r['full_3lab_elo']:6.1f} ({r['lolo_delta']:+6.1f}) | "
            f"{r['pleasure_index_lolo_100']:5.1f} | {r['lolo_win_pct']:5.1f} | {r['tie_pct']:5.1f} | {v10rk:>4}"
        )
    print("-" * 136)
    print(f"Own-Lab Bias Audit: {json.dumps(own_lab_bias_audit)}")
    print(f"Length Bias: {json.dumps(summary['length_bias'])}")
    print(f"LOLO vs Full rho={rho_lolo_full:.4f} (max |dLOLO|={summary['max_abs_lolo_delta']}) | LOO-sc min rho={summary['loo_scenario_spearman_min']:.4f}")
    print("=" * 136)


if __name__ == "__main__":
    main()
