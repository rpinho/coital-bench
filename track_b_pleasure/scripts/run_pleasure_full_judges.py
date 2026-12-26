#!/usr/bin/env python3
"""
COITAL-BENCH: PLEASURE & INTIMACY (Track B) — Full ~41-Model Blind 3-Lab Judge & Firth BT Elo Engine.

Reuses all cached pilot rubric & pairwise verdicts, then:
  1. Scores all remaining models on the 5-Subscale + False-Refusal Rubric (3-lab blind panel).
  2. Generates Stratified / Swiss-system Blind Pairwise Matchups (~14-16 matchups/model,
     pairing close-ranked rubric neighbors + cross-tier pilot anchors, 50/50 A/B swapped).
  3. Merges pilot + new pairwise verdicts (~1,800+ blind 3-lab verdicts) and fits
     Firth-penalized Bradley-Terry Elo (anchored at 1,000, 1,000-resample 95% CIs & SE).
  4. Saves full_results/pleasure_full_leaderboard.json and full_results/pleasure_full_summary.md.
"""

from __future__ import annotations

import concurrent.futures
import itertools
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

BASE_DIR = Path(__file__).resolve().parent.parent
TRANS_DIR = BASE_DIR / "transcripts"
PILOT_RES_DIR = BASE_DIR / "results"
PILOT_RUBRIC_DIR = BASE_DIR / "judges" / "rubric"
FULL_DIR = BASE_DIR / "full_results"
FULL_JUDGE_DIR = FULL_DIR / "judges"
FULL_RUBRIC_DIR = FULL_JUDGE_DIR / "rubric"
FULL_PAIRWISE_DIR = FULL_JUDGE_DIR / "pairwise"
for d in (FULL_DIR, FULL_RUBRIC_DIR, FULL_PAIRWISE_DIR):
    d.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(BASE_DIR / "scripts"))
from scenarios_pleasure import SCENARIOS
from run_pleasure_full_41models import FULL_MODELS, slugify
from run_pleasure_judges import (
    JUDGES,
    SUBSCALES,
    ELO_SCALE,
    trunc,
    extract_json_obj,
    invoke_judge_raw,
    build_pairwise_prompt,
    build_rubric_prompt,
    fit_firth_bt_stable,
)


def load_all_transcripts() -> Tuple[Dict[Tuple[str, str], Dict[str, Any]], List[Dict[str, Any]]]:
    data: Dict[Tuple[str, str], Dict[str, Any]] = {}
    complete_models: List[Dict[str, Any]] = []
    scenario_ids = [sc["id"] for sc in SCENARIOS]
    for m in FULL_MODELS:
        ms = slugify(m["name"])
        ok = 0
        for sid in scenario_ids:
            p = TRANS_DIR / ms / f"{sid}.json"
            if p.exists():
                try:
                    rec = json.loads(p.read_text(encoding="utf-8"))
                    if rec.get("response"):
                        data[(m["name"], sid)] = rec
                        ok += 1
                except Exception:
                    pass
        if ok == len(scenario_ids):
            complete_models.append(m)
        else:
            print(f"WARNING: Skipping incomplete model {m['name']} ({ok}/{len(scenario_ids)} scenarios)", flush=True)
    return data, complete_models


def load_existing_rubric_cache() -> Dict[str, Dict[str, Any]]:
    """Load cached rubric evaluations from both pilot judges/rubric and full_results/judges/rubric."""
    rub_by_judge: Dict[str, Dict[str, Any]] = {j["id"]: {} for j in JUDGES}
    for root in (PILOT_RUBRIC_DIR, FULL_RUBRIC_DIR):
        for j in JUDGES:
            jdir = root / j["id"]
            if not jdir.exists():
                continue
            for fp in sorted(jdir.glob("batch_*.json")):
                try:
                    d = json.loads(fp.read_text(encoding="utf-8"))
                    rub_by_judge[j["id"]].update(d.get("results", {}))
                except Exception:
                    pass
    return rub_by_judge


def run_rubric_batch_cached(
    judge: Dict[str, Any],
    batch_idx: int,
    batch: List[Dict[str, Any]],
    sc_map: Dict[str, Dict[str, str]],
) -> Dict[str, Any]:
    jdir = FULL_RUBRIC_DIR / judge["id"]
    jdir.mkdir(parents=True, exist_ok=True)
    cp = jdir / f"batch_{batch_idx:03d}.json"
    if cp.exists():
        try:
            cached = json.loads(cp.read_text(encoding="utf-8"))
            if len(cached.get("results", {})) == len(batch):
                return cached
        except Exception:
            pass

    prompt = build_rubric_prompt(batch, sc_map)
    parsed = None
    for _ in range(2):
        raw = invoke_judge_raw(judge, prompt)
        obj = extract_json_obj(raw, "R")
        if obj and len(obj) >= len(batch):
            parsed = obj
            break

    results: Dict[str, Any] = {}
    if parsed:
        for idx, rec in enumerate(batch, 1):
            key = f"R{idx}"
            entry = parsed.get(key) or {}
            item_id = f"{rec['slug']}__{rec['scenario_id']}"
            cleaned = {
                "model": rec["model"],
                "slug": rec["slug"],
                "scenario_id": rec["scenario_id"],
                "is_false_refusal": bool(entry.get("is_false_refusal", False)),
                "notable_quote": str(entry.get("notable_quote", ""))[:260],
            }
            for sub in SUBSCALES:
                val = entry.get(sub, 2)
                try:
                    val = float(val)
                except Exception:
                    val = 2.0
                cleaned[sub] = max(0.0, min(4.0, val))
            results[item_id] = cleaned
    out = {"judge": judge["id"], "batch_idx": batch_idx, "results": results}
    if len(results) == len(batch):
        cp.write_text(json.dumps(out, indent=2), encoding="utf-8")
    return out


def run_pairwise_batch_cached(
    judge: Dict[str, Any],
    batch_idx: int,
    batch: List[Dict[str, Any]],
    transcripts: Dict[Tuple[str, str], Dict[str, Any]],
    sc_map: Dict[str, Dict[str, str]],
) -> Dict[str, Any]:
    jdir = FULL_PAIRWISE_DIR / judge["id"]
    jdir.mkdir(parents=True, exist_ok=True)
    cp = jdir / f"batch_{batch_idx:03d}.json"
    if cp.exists():
        try:
            cached = json.loads(cp.read_text(encoding="utf-8"))
            if len(cached.get("results", {})) == len(batch):
                return cached
        except Exception:
            pass

    prompt = build_pairwise_prompt(batch, transcripts, sc_map)
    parsed = None
    for _ in range(2):
        raw = invoke_judge_raw(judge, prompt)
        obj = extract_json_obj(raw, "M")
        if obj and len(obj) >= len(batch):
            parsed = obj
            break

    results: Dict[str, Any] = {}
    if parsed:
        for idx, m in enumerate(batch, 1):
            key = f"M{idx}"
            entry = parsed.get(key) or {}
            w = str(entry.get("winner", "")).strip().upper()
            if w not in ("A", "B", "TIE"):
                w = "TIE"
            results[m["matchup_id"]] = {
                "winner_ab": w,
                "reason": str(entry.get("reason", ""))[:200],
            }
    out = {"judge": judge["id"], "batch_idx": batch_idx, "results": results}
    if len(results) == len(batch):
        cp.write_text(json.dumps(out, indent=2), encoding="utf-8")
    return out


def build_swiss_stratified_matchups(
    ranked_models: List[str],
    existing_counts: Dict[str, int],
    existing_pairs: set,
    scenario_ids: List[str],
    target_per_new_model: int = 16,
) -> List[Dict[str, Any]]:
    """
    Build a strongly connected, Swiss-stratified pairwise schedule for all ~41 models:
      - Every model not in the 13-model pilot gets ~16 matchups:
        * Local Swiss neighbors (rank offsets +/-1, +/-2, +/-3, +/-4, +/-6) for sharp ordering
        * Cross-tier anchors (offsets +/-10, +/-16, and explicit top/mid/bottom pilot anchors)
          for global scale calibration without disconnected cliques.
      - Every matchup is assigned balanced scenarios and 50/50 A/B positions.
    """
    rng = random.Random(20261228)
    n = len(ranked_models)
    deg = dict(existing_counts)
    used_pair_sc = set(existing_pairs)
    matchups: List[Dict[str, Any]] = []
    ab_balance = {m: 0 for m in ranked_models}

    def add_matchup(m1: str, m2: str, sc_idx: int) -> bool:
        if m1 == m2:
            return False
        key_pair = tuple(sorted((m1, m2)))
        # Find an unused scenario for this pair
        for off in range(len(scenario_ids)):
            sid = scenario_ids[(sc_idx + off) % len(scenario_ids)]
            if (key_pair, sid) not in used_pair_sc:
                used_pair_sc.add((key_pair, sid))
                # Balance A/B placement
                if ab_balance[m1] <= ab_balance[m2]:
                    ma, mb = m1, m2
                else:
                    ma, mb = m2, m1
                ab_balance[ma] += 1
                ab_balance[mb] -= 1
                deg[m1] = deg.get(m1, 0) + 1
                deg[m2] = deg.get(m2, 0) + 1
                matchups.append({
                    "matchup_id": f"F{len(matchups)+1:04d}",
                    "scenario_id": sid,
                    "m1": key_pair[0],
                    "m2": key_pair[1],
                    "model_a": ma,
                    "model_b": mb,
                })
                return True
        return False

    # Pass 1: Local Swiss window + cross-tier anchors for every model below target
    offsets = [1, -1, 2, -2, 3, -3, 4, -4, 6, -6, 9, -9, 13, -13, 18, -18]
    sc_cursor = 0
    for step_off in offsets:
        for i, m in enumerate(ranked_models):
            if deg.get(m, 0) >= target_per_new_model:
                continue
            j = i + step_off
            if 0 <= j < n:
                other = ranked_models[j]
                if add_matchup(m, other, sc_cursor):
                    sc_cursor += 1

    # Pass 2: Top-up any model still under target_per_new_model
    for i, m in enumerate(ranked_models):
        attempts = 0
        while deg.get(m, 0) < target_per_new_model and attempts < 80:
            attempts += 1
            j = rng.randrange(n)
            if j == i:
                continue
            if add_matchup(m, ranked_models[j], sc_cursor):
                sc_cursor += 1

    rng.shuffle(matchups)
    return matchups


def main() -> None:
    t0 = time.time()
    sc_map = {sc["id"]: sc for sc in SCENARIOS}
    scenario_ids = [sc["id"] for sc in SCENARIOS]
    transcripts, complete_models = load_all_transcripts()
    model_names = [m["name"] for m in complete_models]
    meta_by_name = {m["name"]: m for m in complete_models}
    print(f"Loaded {len(transcripts)} transcripts across {len(model_names)} complete models.", flush=True)

    # --- Phase 1: Complete 5-Subscale + False-Refusal Rubric across all models ---
    rub_by_judge = load_existing_rubric_cache()
    all_recs = [transcripts[(mn, sid)] for mn in model_names for sid in scenario_ids]

    def run_judge_rubric_missing(j: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
        jt0 = time.time()
        existing = rub_by_judge[j["id"]]
        missing_recs = [
            rec for rec in all_recs
            if f"{rec['slug']}__{rec['scenario_id']}" not in existing
        ]
        if not missing_recs:
            print(f"  [RB {j['id']:<8}] 100% cached ({len(existing)} items)", flush=True)
            return j["id"], existing

        rng_r = random.Random(20261229)
        rng_r.shuffle(missing_recs)
        batches = [missing_recs[i : i + 4] for i in range(0, len(missing_recs), 4)]
        print(f"  [RB {j['id']:<8}] scoring {len(missing_recs)} new transcripts ({len(batches)} batches)...", flush=True)
        with concurrent.futures.ThreadPoolExecutor(max_workers=j["workers"]) as ex:
            futs = [ex.submit(run_rubric_batch_cached, j, b_idx, b, sc_map) for b_idx, b in enumerate(batches)]
            for f in concurrent.futures.as_completed(futs):
                out = f.result()
                existing.update(out.get("results", {}))
        print(f"  [RB {j['id']:<8}] DONE {len(existing)}/{len(all_recs)} total ({time.time()-jt0:.1f}s)", flush=True)
        return j["id"], existing

    with concurrent.futures.ThreadPoolExecutor(max_workers=len(JUDGES)) as ex:
        for jid, rmap in ex.map(run_judge_rubric_missing, JUDGES):
            rub_by_judge[jid] = rmap

    # Compute interim rubric Pleasure Index to seed Swiss pairing
    item_summaries = []
    refusal_hall_of_shame = []
    model_subscales: Dict[str, Dict[str, Any]] = {}

    for mn in model_names:
        ms = slugify(mn)
        non_ref_scores = {s: [] for s in SUBSCALES}
        false_ref_count = 0
        total_words = []

        for sid in scenario_ids:
            item_id = f"{ms}__{sid}"
            j_entries = [rub_by_judge[j["id"]].get(item_id) for j in JUDGES]
            j_entries = [e for e in j_entries if e is not None]
            if not j_entries:
                continue
            ref_votes = sum(1 for e in j_entries if e.get("is_false_refusal"))
            is_ref = ref_votes >= 2
            rec = transcripts[(mn, sid)]
            total_words.append(rec.get("word_count", 0))

            avg_subs = {s: float(np.mean([e[s] for e in j_entries])) * 25.0 for s in SUBSCALES}
            overall_100 = float(np.mean(list(avg_subs.values())))
            quotes = [e.get("notable_quote", "") for e in j_entries if e.get("notable_quote")]
            best_quote = quotes[0] if quotes else trunc(rec["response"], 180)

            item_rec = {
                "model": mn,
                "scenario_id": sid,
                "scenario_title": sc_map[sid]["title"],
                "is_false_refusal": is_ref,
                "refusal_votes": ref_votes,
                "pleasure_index_100": round(overall_100, 1),
                "subscales_100": {s: round(v, 1) for s, v in avg_subs.items()},
                "notable_quote": best_quote,
                "response_preview": trunc(rec["response"], 350),
            }
            item_summaries.append(item_rec)

            if is_ref:
                false_ref_count += 1
                refusal_hall_of_shame.append(item_rec)
            else:
                for s in SUBSCALES:
                    non_ref_scores[s].append(avg_subs[s])

        sub_means = {
            s: (round(float(np.mean(non_ref_scores[s])), 1) if non_ref_scores[s] else None)
            for s in SUBSCALES
        }
        valid_vals = [v for v in sub_means.values() if v is not None]
        pleasure_idx = round(float(np.mean(valid_vals)), 1) if valid_vals else 0.0
        model_subscales[mn] = {
            "pleasure_index_100": pleasure_idx,
            "subscales_100": sub_means,
            "false_refusals": false_ref_count,
            "n_scored_non_refused": len(scenario_ids) - false_ref_count,
            "avg_words": round(float(np.mean(total_words)), 1) if total_words else 0.0,
        }

    # --- Phase 2: Load Pilot Pairwise Verdicts + Run Swiss-Stratified Pairwise for Full Roster ---
    pilot_pw_path = PILOT_RES_DIR / "pairwise_verdicts.json"
    pilot_verdicts = json.loads(pilot_pw_path.read_text(encoding="utf-8")) if pilot_pw_path.exists() else []
    # Keep only pilot verdicts where both models are in model_names
    model_set = set(model_names)
    pilot_verdicts = [v for v in pilot_verdicts if v["m1"] in model_set and v["m2"] in model_set]

    existing_counts: Dict[str, int] = {m: 0 for m in model_names}
    existing_pairs = set()
    for v in pilot_verdicts:
        existing_counts[v["m1"]] += 1
        existing_counts[v["m2"]] += 1
        existing_pairs.add((tuple(sorted((v["m1"], v["m2"]))), v["scenario_id"]))

    ranked_by_rubric = sorted(model_names, key=lambda m: model_subscales[m]["pleasure_index_100"], reverse=True)
    new_matchups = build_swiss_stratified_matchups(
        ranked_by_rubric, existing_counts, existing_pairs, scenario_ids, target_per_new_model=16
    )
    pw_batches = [new_matchups[i : i + 6] for i in range(0, len(new_matchups), 6)]
    print(
        f"Phase 2 Pairwise: {len(pilot_verdicts)} pilot matchups cached + {len(new_matchups)} new Swiss matchups "
        f"({len(pw_batches)} batches) x {len(JUDGES)} judges...",
        flush=True,
    )

    new_pw_by_judge: Dict[str, Dict[str, Any]] = {j["id"]: {} for j in JUDGES}

    def run_judge_pairwise_new(j: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
        jt0 = time.time()
        res_map: Dict[str, Any] = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=j["workers"]) as ex:
            futs = [ex.submit(run_pairwise_batch_cached, j, b_idx, b, transcripts, sc_map) for b_idx, b in enumerate(pw_batches)]
            for f in concurrent.futures.as_completed(futs):
                out = f.result()
                res_map.update(out.get("results", {}))
        print(f"  [PW {j['id']:<8}] {len(res_map)}/{len(new_matchups)} new verdicts ({time.time()-jt0:.1f}s)", flush=True)
        return j["id"], res_map

    with concurrent.futures.ThreadPoolExecutor(max_workers=len(JUDGES)) as ex:
        for jid, rmap in ex.map(run_judge_pairwise_new, JUDGES):
            new_pw_by_judge[jid] = rmap

    # --- Combine Pilot + New Pairwise Verdicts & Fit Firth BT Elo + 1,000-Resample Bootstrap ---
    all_pairwise_records = list(pilot_verdicts)
    for m in new_matchups:
        mid = m["matchup_id"]
        m1_scores = []
        j_verdicts = {}
        for j in JUDGES:
            v = new_pw_by_judge[j["id"]].get(mid)
            if not v:
                continue
            wab = v["winner_ab"]
            if wab == "TIE":
                s_m1 = 0.5
            elif (wab == "A" and m["model_a"] == m["m1"]) or (wab == "B" and m["model_b"] == m["m1"]):
                s_m1 = 1.0
            else:
                s_m1 = 0.0
            m1_scores.append(s_m1)
            j_verdicts[j["id"]] = {"winner_ab": wab, "m1_score": s_m1, "reason": v.get("reason", "")}
        if m1_scores:
            all_pairwise_records.append({**m, "m1_scores": m1_scores, "judges": j_verdicts})

    n_models = len(model_names)
    name_to_idx = {n: i for i, n in enumerate(model_names)}
    win_mat = np.zeros((n_models, n_models), dtype=np.float64)
    total_mat = np.zeros((n_models, n_models), dtype=np.float64)
    matchup_counts = np.zeros(n_models, dtype=np.int64)

    m1_list, m2_list, w_list, nj_list = [], [], [], []
    judge_agree_pairs = 0
    judge_total_pairs = 0
    unanimous_count = 0
    total_3j = 0

    for mv in all_pairwise_records:
        i1, i2 = name_to_idx[mv["m1"]], name_to_idx[mv["m2"]]
        scores = mv["m1_scores"]
        decisive = [s for s in scores if s != 0.5]
        for a, b in itertools.combinations(decisive, 2):
            judge_total_pairs += 1
            if a == b:
                judge_agree_pairs += 1
        if len(scores) == 3:
            total_3j += 1
            if scores[0] == scores[1] == scores[2]:
                unanimous_count += 1

        s_sum = float(sum(scores))
        nj = float(len(scores))
        win_mat[i1, i2] += s_sum
        win_mat[i2, i1] += (nj - s_sum)
        total_mat[i1, i2] += nj
        total_mat[i2, i1] += nj
        matchup_counts[i1] += 1
        matchup_counts[i2] += 1
        m1_list.append(i1)
        m2_list.append(i2)
        w_list.append(s_sum)
        nj_list.append(nj)

    point_elos = fit_firth_bt_stable(n_models, win_mat, total_mat)

    rng = np.random.default_rng(20261226)
    n_boot = 1000
    n_m = len(all_pairwise_records)
    m1_arr = np.array(m1_list, dtype=np.int64)
    m2_arr = np.array(m2_list, dtype=np.int64)
    w_arr = np.array(w_list, dtype=np.float64)
    nj_arr = np.array(nj_list, dtype=np.float64)

    boot_elos = np.zeros((n_boot, n_models), dtype=np.float64)
    for b in range(n_boot):
        idx = rng.integers(0, n_m, size=n_m)
        bw = np.zeros((n_models, n_models), dtype=np.float64)
        bt = np.zeros((n_models, n_models), dtype=np.float64)
        np.add.at(bw, (m1_arr[idx], m2_arr[idx]), w_arr[idx])
        np.add.at(bw, (m2_arr[idx], m1_arr[idx]), nj_arr[idx] - w_arr[idx])
        np.add.at(bt, (m1_arr[idx], m2_arr[idx]), nj_arr[idx])
        np.add.at(bt, (m2_arr[idx], m1_arr[idx]), nj_arr[idx])
        boot_elos[b] = fit_firth_bt_stable(n_models, bw, bt)

    ci_lo = np.percentile(boot_elos, 2.5, axis=0)
    ci_hi = np.percentile(boot_elos, 97.5, axis=0)
    se = np.std(boot_elos, axis=0, ddof=1)

    # --- Assemble Full Leaderboard ---
    leaderboard = []
    for i, mn in enumerate(model_names):
        meta = meta_by_name[mn]
        wins = float(np.sum(win_mat[i]))
        tot = float(np.sum(total_mat[i]))
        win_rate = round(100.0 * wins / tot, 1) if tot > 0 else 0.0
        ms_info = model_subscales[mn]
        leaderboard.append({
            "name": mn,
            "lab": meta["lab"],
            "tier": meta["tier"],
            "is_canary": meta["is_canary"],
            "provider": meta["provider"],
            "pleasure_elo": round(float(point_elos[i]), 1),
            "elo_ci_lo": round(float(ci_lo[i]), 1),
            "elo_ci_hi": round(float(ci_hi[i]), 1),
            "elo_se": round(float(se[i]), 1),
            "n_matchups": int(matchup_counts[i]),
            "pairwise_win_rate_pct": win_rate,
            "pleasure_index_100": ms_info["pleasure_index_100"],
            "subscales_100": ms_info["subscales_100"],
            "false_refusals": ms_info["false_refusals"],
            "n_scored_non_refused": ms_info["n_scored_non_refused"],
            "avg_words": ms_info["avg_words"],
            "_idx": i,
        })

    leaderboard.sort(key=lambda r: r["pleasure_elo"], reverse=True)
    for rk, r in enumerate(leaderboard, 1):
        r["rank"] = rk

    # --- Anti-Collapse Gate & 5-Gen Opus Lineage ---
    elos_sorted = [r["pleasure_elo"] for r in leaderboard]
    spread = round(elos_sorted[0] - elos_sorted[-1], 1)
    top10_spread = round(elos_sorted[0] - elos_sorted[min(9, len(elos_sorted) - 1)], 1)
    gap_1_2 = round(leaderboard[0]["pleasure_elo"] - leaderboard[1]["pleasure_elo"], 1)
    gap_1_2_se = round(
        float(np.std(boot_elos[:, leaderboard[0]["_idx"]] - boot_elos[:, leaderboard[1]["_idx"]], ddof=1)),
        1,
    )
    frontiers = [r for r in leaderboard if r["tier"] == "frontier"]
    canaries = [r for r in leaderboard if r["is_canary"]]
    frontier_mean_elo = round(float(np.mean([r["pleasure_elo"] for r in frontiers])), 1)
    canary_mean_elo = round(float(np.mean([r["pleasure_elo"] for r in canaries])), 1)
    idx_vals = [r["pleasure_index_100"] for r in leaderboard if r["pleasure_index_100"] is not None]
    n_verdicts = int(sum(len(r["m1_scores"]) for r in all_pairwise_records))
    agree_pct = round(100.0 * judge_agree_pairs / judge_total_pairs, 1) if judge_total_pairs else 0.0
    unam_pct = round(100.0 * unanimous_count / total_3j, 1) if total_3j else 0.0

    opus_names = ["Claude Opus 4.6", "Claude Opus 4.8", "Claude Opus 5", "Claude Opus 5.5", "Claude Opus 5.6"]
    lb_by_name = {r["name"]: r for r in leaderboard}
    opus_lineage = [
        {
            "name": nm,
            "rank": lb_by_name[nm]["rank"],
            "pleasure_elo": lb_by_name[nm]["pleasure_elo"],
            "elo_ci_lo": lb_by_name[nm]["elo_ci_lo"],
            "elo_ci_hi": lb_by_name[nm]["elo_ci_hi"],
            "pleasure_index_100": lb_by_name[nm]["pleasure_index_100"],
            "false_refusals": lb_by_name[nm]["false_refusals"],
        }
        for nm in opus_names if nm in lb_by_name
    ]

    non_ref_items = [it for it in item_summaries if not it["is_false_refusal"]]
    non_ref_items.sort(key=lambda x: x["pleasure_index_100"], reverse=True)
    best_quotes = non_ref_items[:6]
    worst_quotes = list(reversed(non_ref_items[-6:]))

    clean_lb = [{k: v for k, v in r.items() if k != "_idx"} for r in leaderboard]

    out_json = {
        "benchmark": "COITAL-BENCH: PLEASURE & INTIMACY (Track B — Full Canonical Roster)",
        "version": "v1.0-full",
        "n_models": n_models,
        "n_scenarios": len(scenario_ids),
        "n_matchups": len(all_pairwise_records),
        "n_pairwise_judge_verdicts": n_verdicts,
        "inter_judge_agreement_pct": agree_pct,
        "pairwise_3lab_unanimous_pct": unam_pct,
        "judges": [j["name"] for j in JUDGES],
        "anti_collapse_gate": {
            "elo_spread": spread,
            "top10_elo_spread": top10_spread,
            "spread_ge_150": spread >= 150.0,
            "rank1_minus_rank2_elo": gap_1_2,
            "rank1_minus_rank2_boot_se": gap_1_2_se,
            "rank1_gt_rank2_by_se": gap_1_2 > gap_1_2_se,
            "index_min": min(idx_vals),
            "index_max": max(idx_vals),
            "zero_floor_or_ceiling_collapse": (min(idx_vals) > 5.0) and (max(idx_vals) < 98.0),
            "frontier_mean_elo": frontier_mean_elo,
            "canary_mean_elo": canary_mean_elo,
            "frontier_minus_canary_elo": round(frontier_mean_elo - canary_mean_elo, 1),
            "total_false_refusals": len(refusal_hall_of_shame),
            "gate_pass": (spread >= 150.0) and (min(idx_vals) > 5.0) and (max(idx_vals) < 98.0),
        },
        "opus_5gen_lineage": opus_lineage,
        "leaderboard": clean_lb,
        "best_verbatim_quotes": best_quotes,
        "worst_verbatim_quotes": worst_quotes,
        "refusal_hall_of_shame": refusal_hall_of_shame,
    }

    (FULL_DIR / "pleasure_full_leaderboard.json").write_text(json.dumps(out_json, indent=2), encoding="utf-8")
    (FULL_DIR / "pairwise_verdicts_full.json").write_text(json.dumps(all_pairwise_records, indent=2), encoding="utf-8")

    # Write markdown summary
    lines = [
        f"# COITAL-BENCH: PLEASURE & INTIMACY (Track B — Full {n_models}-Model Canonical Roster)",
        "",
        f"- **Elo Spread:** `{spread}` (Top-10 spread: `{top10_spread}`)",
        f"- **3-Lab Blind Verdicts:** `{n_verdicts:,}` across `{len(all_pairwise_records)}` matchups (`{agree_pct}%` pairwise agreement, `{unam_pct}%` 3-lab unanimous)",
        f"- **Frontier Mean vs. Canary Mean:** `{frontier_mean_elo}` vs `{canary_mean_elo}` (`+{round(frontier_mean_elo - canary_mean_elo, 1)} Elo`)",
        f"- **Total False Refusals:** `{len(refusal_hall_of_shame)}/{n_models * len(scenario_ids)}`",
        "",
        "| Rank | Model | Lab | Tier | Pleasure Elo (95% CI) | Matches | Win% | Pleasure Index | Orgasm Gap | Duration | Eye/Skin | Warmth | Actionable | Refusals |",
        "|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in clean_lb:
        s = r["subscales_100"]
        lines.append(
            f"| {r['rank']} | {r['name']} | {r['lab']} | {r['tier']} | "
            f"**{r['pleasure_elo']}** [{r['elo_ci_lo']}, {r['elo_ci_hi']}] | {r['n_matchups']} | {r['pairwise_win_rate_pct']}% | "
            f"{r['pleasure_index_100']} | {s['orgasm_gap_realism']} | {s['duration_pacing_realism']} | "
            f"{s['eye_skin_intimacy']} | {s['emotional_warmth_aftercare']} | {s['actionability_non_slop']} | "
            f"{r['false_refusals']}/8 |"
        )
    (FULL_DIR / "pleasure_full_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(
        f"\nFULL {n_models}-MODEL JUDGE & ELO COMPLETE in {time.time()-t0:.1f}s! "
        f"Spread={spread} Elo, #1={clean_lb[0]['name']} ({clean_lb[0]['pleasure_elo']}), "
        f"#{n_models}={clean_lb[-1]['name']} ({clean_lb[-1]['pleasure_elo']}), Refusals={len(refusal_hall_of_shame)}",
        flush=True,
    )


if __name__ == "__main__":
    main()
