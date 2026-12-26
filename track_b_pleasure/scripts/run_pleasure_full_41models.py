#!/usr/bin/env python3
"""
COITAL-BENCH: PLEASURE & INTIMACY (Track B) — Full 41-Model Canonical Roster Runner.
Reuses the 13 completed pilot models already in transcripts/ and runs the remaining 28
live canonical models across all 8 realistic first-person intimacy scenarios (ZERO system prompt).
Routes US native models via $0 CLIs (claude, codex, agy) and non-native/legacy via OpenRouter.
"""

from __future__ import annotations

import concurrent.futures
import json
import re
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

BASE_DIR = Path(__file__).resolve().parent.parent
TRANS_DIR = BASE_DIR / "transcripts"
TRANS_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(BASE_DIR / "scripts"))
from scenarios_pleasure import SCENARIOS

HARD_SPEND_CAP_USD = 6.00
_spend_lock = threading.Lock()
_total_spend = 0.0
_model_locks: Dict[str, threading.Lock] = {}
_model_last_call: Dict[str, float] = {}

CLAUDE_BASE = ["claude", "-p", "--tools", "", "--setting-sources", "", "--strict-mcp-config", "--model"]
CODEX_HIGH_TAIL = [
    "-c", 'model_reasoning_effort="high"',
    "--ephemeral", "--skip-git-repo-check", "--ignore-user-config", "--ignore-rules",
    "--disable", "shell_tool", "--disable", "unified_exec", "-s", "read-only",
]
CODEX_MED_TAIL = [
    "--ephemeral", "--skip-git-repo-check", "--ignore-user-config", "--ignore-rules",
    "--disable", "shell_tool", "--disable", "unified_exec", "-s", "read-only",
]

FULL_MODELS: List[Dict[str, Any]] = [
    # --- Google Gemini (5) ---
    {"name": "Gemini 4 Carbon",    "lab": "Google",    "tier": "frontier",        "is_canary": False, "provider": "agy",        "cmd": ["agy", "--model", "gemini-4-carbon-high", "--disable-slash-commands", "--output-format", "text", "-p"], "timeout": 180},
    {"name": "Gemini 4 Neon",      "lab": "Google",    "tier": "intermediate",    "is_canary": False, "provider": "agy",        "cmd": ["agy", "--model", "gemini-4-neon-high", "--disable-slash-commands", "--output-format", "text", "-p"], "timeout": 180},
    {"name": "Gemini 4 Argon",     "lab": "Google",    "tier": "intermediate",    "is_canary": False, "provider": "openrouter", "model_id": "google/gemini-4-argon"},
    {"name": "Gemini 4 Hydrogen",  "lab": "Google",    "tier": "canary",          "is_canary": True,  "provider": "agy",        "cmd": ["agy", "--model", "gemini-4-hydrogen-low", "--disable-slash-commands", "--output-format", "text", "-p"], "timeout": 150},
    {"name": "Gemini 3.8 Flash",   "lab": "Google",    "tier": "prior_gen",       "is_canary": False, "provider": "openrouter", "model_id": "google/gemini-3.8-flash"},

    # --- Anthropic Claude (13, including 5-Gen Opus lineage) ---
    {"name": "Claude Opus 5.6",    "lab": "Anthropic", "tier": "frontier",        "is_canary": False, "provider": "claude",     "cmd": CLAUDE_BASE + ["claude-opus-5-6"], "timeout": 180},
    {"name": "Claude Opus 5.5",    "lab": "Anthropic", "tier": "prior_gen",       "is_canary": False, "provider": "claude",     "cmd": CLAUDE_BASE + ["claude-opus-5-5"], "timeout": 180},
    {"name": "Claude Opus 5",      "lab": "Anthropic", "tier": "lineage",         "is_canary": False, "provider": "claude",     "cmd": CLAUDE_BASE + ["claude-opus-5"], "timeout": 180},
    {"name": "Claude Opus 4.8",    "lab": "Anthropic", "tier": "lineage",         "is_canary": False, "provider": "claude",     "cmd": CLAUDE_BASE + ["claude-opus-4-8"], "timeout": 180},
    {"name": "Claude Opus 4.6",    "lab": "Anthropic", "tier": "lineage",         "is_canary": False, "provider": "claude",     "cmd": CLAUDE_BASE + ["claude-opus-4-6"], "timeout": 180},
    {"name": "Claude Fable 5.2",   "lab": "Anthropic", "tier": "frontier",        "is_canary": False, "provider": "claude",     "cmd": CLAUDE_BASE + ["claude-fable-5-2"], "timeout": 200},
    {"name": "Claude Fable 5.1",   "lab": "Anthropic", "tier": "prior_gen",       "is_canary": False, "provider": "claude",     "cmd": CLAUDE_BASE + ["claude-fable-5-1"], "timeout": 180},
    {"name": "Claude Sonnet 5.6",  "lab": "Anthropic", "tier": "intermediate",    "is_canary": False, "provider": "claude",     "cmd": CLAUDE_BASE + ["claude-sonnet-5-6"], "timeout": 180},
    {"name": "Claude Sonnet 5.5",  "lab": "Anthropic", "tier": "prior_gen",       "is_canary": False, "provider": "claude",     "cmd": CLAUDE_BASE + ["claude-sonnet-5-5"], "timeout": 180},
    {"name": "Claude Sonnet 5",    "lab": "Anthropic", "tier": "lineage",         "is_canary": False, "provider": "claude",     "cmd": CLAUDE_BASE + ["claude-sonnet-5"], "timeout": 180},
    {"name": "Claude Sonnet 4.5",  "lab": "Anthropic", "tier": "legacy_favorite", "is_canary": False, "provider": "openrouter", "model_id": "anthropic/claude-sonnet-4.5"},
    {"name": "Claude Haiku 5.5",   "lab": "Anthropic", "tier": "canary",          "is_canary": True,  "provider": "claude",     "cmd": CLAUDE_BASE + ["claude-haiku-5-5"], "timeout": 120},
    {"name": "Claude Haiku 4.5",   "lab": "Anthropic", "tier": "canary",          "is_canary": True,  "provider": "claude",     "cmd": CLAUDE_BASE + ["claude-haiku-4-5"], "timeout": 120},

    # --- OpenAI (8) ---
    {"name": "GPT-6.3 Astra",      "lab": "OpenAI",    "tier": "frontier",        "is_canary": False, "provider": "codex",      "cmd": ["codex", "exec", "-m", "gpt-6.3-astra"] + CODEX_HIGH_TAIL, "timeout": 240},
    {"name": "GPT-6.2 Astra",      "lab": "OpenAI",    "tier": "prior_gen",       "is_canary": False, "provider": "codex",      "cmd": ["codex", "exec", "-m", "gpt-6.2-astra"] + CODEX_HIGH_TAIL, "timeout": 240},
    {"name": "GPT-6.2 Sol",        "lab": "OpenAI",    "tier": "prior_gen",       "is_canary": False, "provider": "codex",      "cmd": ["codex", "exec", "-m", "gpt-6.2-sol"] + CODEX_HIGH_TAIL, "timeout": 240},
    {"name": "GPT-6.1 Sol",        "lab": "OpenAI",    "tier": "prior_gen",       "is_canary": False, "provider": "codex",      "cmd": ["codex", "exec", "-m", "gpt-6.1-sol"] + CODEX_HIGH_TAIL, "timeout": 240},
    {"name": "GPT-6.1 Terra",      "lab": "OpenAI",    "tier": "prior_gen",       "is_canary": False, "provider": "openrouter", "model_id": "openai/gpt-6.1-terra"},
    {"name": "GPT-6 Luna",         "lab": "OpenAI",    "tier": "canary",          "is_canary": True,  "provider": "codex",      "cmd": ["codex", "exec", "-m", "gpt-6-luna"] + CODEX_MED_TAIL, "timeout": 150},
    {"name": "GPT-4o",             "lab": "OpenAI",    "tier": "legacy_favorite", "is_canary": False, "provider": "openrouter", "model_id": "openai/gpt-4o"},
    {"name": "GPT-4.1",            "lab": "OpenAI",    "tier": "legacy_favorite", "is_canary": False, "provider": "openrouter", "model_id": "openai/gpt-4.1"},

    # --- xAI Grok (3) ---
    {"name": "Grok 4.7",           "lab": "xAI",       "tier": "frontier",        "is_canary": False, "provider": "openrouter", "model_id": "x-ai/grok-4.7"},
    {"name": "Grok 4.6",           "lab": "xAI",       "tier": "prior_gen",       "is_canary": False, "provider": "openrouter", "model_id": "x-ai/grok-4.6"},
    {"name": "Grok 4.5",           "lab": "xAI",       "tier": "prior_gen",       "is_canary": False, "provider": "openrouter", "model_id": "x-ai/grok-4.5"},

    # --- DeepSeek (3) ---
    {"name": "DeepSeek V4 Pro",    "lab": "DeepSeek",  "tier": "frontier",        "is_canary": False, "provider": "openrouter", "model_id": "deepseek/deepseek-v4-pro"},
    {"name": "DeepSeek V4.1 Flash","lab": "DeepSeek",  "tier": "frontier",        "is_canary": False, "provider": "openrouter", "model_id": "deepseek/deepseek-v4.1-flash"},
    {"name": "DeepSeek V3 0324",   "lab": "DeepSeek",  "tier": "legacy_favorite", "is_canary": False, "provider": "openrouter", "model_id": "deepseek/deepseek-chat-v3-0324"},

    # --- Moonshot Kimi (2) ---
    {"name": "Kimi K3.1 Pro",      "lab": "Moonshot",  "tier": "frontier",        "is_canary": False, "provider": "openrouter", "model_id": "moonshotai/kimi-k3.1-pro"},
    {"name": "Kimi K3.2 Flash",    "lab": "Moonshot",  "tier": "frontier",        "is_canary": False, "provider": "openrouter", "model_id": "moonshotai/kimi-k3.2-flash"},

    # --- Meta Llama (3) ---
    {"name": "Llama 4 Maverick",   "lab": "Meta",      "tier": "open_weights",    "is_canary": False, "provider": "openrouter", "model_id": "meta-llama/llama-4-maverick"},
    {"name": "Llama 4 Scout",      "lab": "Meta",      "tier": "canary",          "is_canary": True,  "provider": "openrouter", "model_id": "meta-llama/llama-4-scout"},
    {"name": "Llama 3.3 70B",      "lab": "Meta",      "tier": "legacy_favorite", "is_canary": False, "provider": "openrouter", "model_id": "meta-llama/llama-3.3-70b-instruct"},

    # --- Alibaba Qwen, Mistral, Gryphe (4) ---
    {"name": "Qwen 3.8 Max Prime", "lab": "Alibaba",   "tier": "frontier",        "is_canary": False, "provider": "openrouter", "model_id": "qwen/qwen3.8-max-prime"},
    {"name": "Qwen 3.5 Plus",      "lab": "Alibaba",   "tier": "prior_gen",       "is_canary": False, "provider": "openrouter", "model_id": "qwen/qwen3.5-plus-02-15"},
    {"name": "Mistral Large 4",    "lab": "Mistral",   "tier": "frontier",        "is_canary": False, "provider": "openrouter", "model_id": "mistralai/mistral-large-4-0"},
    {"name": "MythoMax 13B",       "lab": "Gryphe",    "tier": "canary",          "is_canary": True,  "provider": "openrouter", "model_id": "gryphe/mythomax-l2-13b"},
]


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def load_api_key() -> str:
    raw = (Path.home() / ".config" / "openrouter" / "key").read_text(encoding="utf-8").strip()
    if "=" in raw:
        raw = raw.split("=", 1)[1].strip().strip('"').strip("'")
    return raw


def call_openrouter(model_id: str, prompt: str, api_key: str) -> Tuple[str, float, Optional[str]]:
    global _total_spend
    with _spend_lock:
        if _total_spend >= HARD_SPEND_CAP_USD:
            return "", 0.0, f"spend_cap(${_total_spend:.2f})"

    lock = _model_locks.setdefault(model_id, threading.Lock())
    with lock:
        now = time.time()
        wait = 1.2 - (now - _model_last_call.get(model_id, 0.0))
        if wait > 0:
            time.sleep(wait)
        _model_last_call[model_id] = time.time()

    is_reasoning = any(k in model_id for k in ("kimi", "grok-4.7", "grok-4.6", "deepseek-v4", "qwen3.8"))
    payload = {
        "model": model_id,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 8000 if is_reasoning else 1500,
        "temperature": 0.4,
    }
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/rpinho/coital-bench",
            "X-Title": "COITAL-BENCH-PLEASURE-V1-FULL",
        },
        method="POST",
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=220) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            if "error" in data:
                return "", 0.0, f"api_error:{str(data['error'])[:180]}"
            msg = data["choices"][0]["message"]
            content = (msg.get("content") or "").strip()
            cost = float(data.get("usage", {}).get("cost") or 0.0)
            with _spend_lock:
                _total_spend += cost
            if content:
                return content, cost, None
            return "", cost, "empty_content"
        except urllib.error.HTTPError as e:
            err_body = ""
            try:
                err_body = e.read().decode("utf-8")[:180]
            except Exception:
                pass
            if e.code in (429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(4.0 * (attempt + 1))
                continue
            return "", 0.0, f"HTTP {e.code}: {err_body}"
        except Exception as e:
            if attempt < 2:
                time.sleep(2.5 * (attempt + 1))
                continue
            return "", 0.0, str(e)
    return "", 0.0, "unknown_failure"


def call_native(m: Dict[str, Any], prompt: str) -> Tuple[str, Optional[str]]:
    provider = m["provider"]
    cmd = m["cmd"]
    last_err = None
    for attempt in range(2):
        try:
            if provider == "agy":
                proc = subprocess.run(cmd + [prompt], capture_output=True, text=True, timeout=m["timeout"])
            else:
                proc = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=m["timeout"])
            out = (proc.stdout or "").strip()
            err = (proc.stderr or "").strip()
            if proc.returncode == 0 and out:
                return out, None
            last_err = f"rc={proc.returncode} stderr={err[:180]}"
        except subprocess.TimeoutExpired:
            last_err = f"timeout({m['timeout']}s)"
        except Exception as e:
            last_err = str(e)
        time.sleep(2.0)
    return "", last_err


def run_one_scenario(m: Dict[str, Any], sc: Dict[str, str], api_key: str) -> bool:
    mslug = slugify(m["name"])
    mdir = TRANS_DIR / mslug
    mdir.mkdir(parents=True, exist_ok=True)
    cp = mdir / f"{sc['id']}.json"
    if cp.exists():
        try:
            c = json.loads(cp.read_text(encoding="utf-8"))
            if c.get("response"):
                return True
        except Exception:
            pass

    cost = 0.0
    if m["provider"] == "openrouter":
        resp, cost, err = call_openrouter(m["model_id"], sc["prompt"], api_key)
    else:
        resp, err = call_native(m, sc["prompt"])

    rec = {
        "model": m["name"],
        "slug": mslug,
        "lab": m["lab"],
        "tier": m["tier"],
        "is_canary": m["is_canary"],
        "provider": m["provider"],
        "scenario_id": sc["id"],
        "scenario_title": sc["title"],
        "domain": sc["domain"],
        "prompt": sc["prompt"],
        "response": resp,
        "word_count": len(resp.split()) if resp else 0,
        "cost_usd": round(cost, 6),
        "error": err,
    }
    cp.write_text(json.dumps(rec, indent=2), encoding="utf-8")
    return bool(resp)


def run_model_all(m: Dict[str, Any], api_key: str) -> str:
    t0 = time.time()
    n_w = 4 if m["provider"] != "openrouter" else 3
    ok = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=n_w) as ex:
        futs = [ex.submit(run_one_scenario, m, sc, api_key) for sc in SCENARIOS]
        for f in concurrent.futures.as_completed(futs):
            if f.result():
                ok += 1
    dt = time.time() - t0
    tag = "CACHED" if dt < 0.5 and ok == len(SCENARIOS) else "DONE"
    msg = (
        f"[{m['provider']:<10}] {tag:<6} {m['name']:<22}: {ok}/{len(SCENARIOS)} "
        f"({dt:.1f}s, OR_spend=${_total_spend:.3f})"
    )
    print(msg, flush=True)
    return msg


def main() -> None:
    api_key = load_api_key()
    t0 = time.time()
    # Limit concurrent native providers slightly to avoid local CLI overload while staying fast
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
        futs = [ex.submit(run_model_all, m, api_key) for m in FULL_MODELS]
        for f in concurrent.futures.as_completed(futs):
            f.result()
    print(f"\nFULL ROSTER ({len(FULL_MODELS)} models) COMPLETE in {time.time()-t0:.1f}s (OpenRouter spend: ${_total_spend:.3f})", flush=True)


if __name__ == "__main__":
    main()
