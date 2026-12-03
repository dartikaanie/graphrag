"""Cache and resume for validation judge calls. One JSONL file per (run, judge): resume reads ONLY that file, so a
Run 1 response can never serve Run 2. Key = sha256 over sample id, judge model, run id, prompt version, input hash and
model configuration."""
from __future__ import annotations
import hashlib, json
from pathlib import Path


def input_hash(messages) -> str:
    return hashlib.sha256(json.dumps(messages, sort_keys=True, ensure_ascii=True).encode()).hexdigest()


def cache_key(sample_id, judge_model, run_id, prompt_version, in_hash, model_config) -> str:
    blob = json.dumps([sample_id, judge_model, run_id, prompt_version, in_hash, model_config], sort_keys=True, default=str)
    return hashlib.sha256(blob.encode()).hexdigest()


def run_file(root: Path, run_id: int, judge_id: str) -> Path:
    return Path(root) / f"run_{run_id:02d}" / f"{judge_id}.jsonl"


def load_done(path: Path) -> dict:
    """{cache_key: record} of usable records (call succeeded and parsed). Failed records stay in the file for the
    failure report but are retried on resume (a new attempt is a new, separately counted retry call)."""
    done = {}
    if Path(path).exists():
        for line in open(path, encoding="utf-8"):
            if line.strip():
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue            # torn last line
                if r.get("parse_ok") and not r.get("call_failed"):
                    done[r["cache_key"]] = r
    return done
