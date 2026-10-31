#!/usr/bin/env python3
"""
check_query_parity.py
=====================
Read-only check of the QUERY used for B's answer search: Condition B encodes build_query_text(Title, parquet Body); C-v2
(v5) uses the cached question embedding (Neo4j title + " " + body[:1000], 11_densify...:34). Same model, same index
(kg_answers_v1_tok400_all-MiniLM-L6-v2). For all 150 dev-large ids and the first 100 frozen test ids it compares the two
query vectors, the two top-10 / top-5 answer lists (leakage mode thread, B's kg.search) and the 3 anchor questions of the
v5 rule. No pipeline change; writes only results/query_parity_report.md (git-ignored).

    python3 llm/evaluation/analysis/check_query_parity.py
"""

from __future__ import annotations

import json
import os
import statistics
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
for _p in (REPO_ROOT, REPO_ROOT / "llm" / "c_graphrag"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

K_ANSWERS, N_ANCHOR = 10, 3
N_DEVLARGE, N_TEST = 150, 100
REPORT = REPO_ROOT / "results" / "query_parity_report.md"


# ---------------------------------------------------------------------------
# Pure functions (tested with mocked vectors)
# ---------------------------------------------------------------------------

def set_overlap(a, b) -> float:
    """|A ∩ B| / max(|A|, |B|) of two id lists; 1.0 when both are empty."""
    sa, sb = set(a), set(b)
    n = max(len(sa), len(sb))
    return 1.0 if n == 0 else len(sa & sb) / n


def anchors_differing(a, b) -> int:
    """Number of anchors of `a` that are not anchors of `b` (same size lists: symmetric)."""
    return len(set(a) - set(b))


def cosine(u, v) -> float:
    import numpy as np

    u, v = np.asarray(u, dtype="float64").ravel(), np.asarray(v, dtype="float64").ravel()
    return float(u @ v / (np.linalg.norm(u) * np.linalg.norm(v)))


def summarize(rows: list[dict]) -> dict:
    """rows: {cos, top10_a, top10_b, anchors_a, anchors_b} per question (a = C path, b = B's vector)."""
    n = len(rows)
    cos = [r["cos"] for r in rows]
    o5 = [set_overlap(r["top10_a"][:5], r["top10_b"][:5]) for r in rows]
    o10 = [set_overlap(r["top10_a"], r["top10_b"]) for r in rows]
    diff = [anchors_differing(r["anchors_a"], r["anchors_b"]) for r in rows]
    return {
        "n": n, "cos_min": min(cos), "cos_median": statistics.median(cos),
        "share_cos_below_0.99": sum(c < 0.99 for c in cos) / n, "share_cos_below_0.95": sum(c < 0.95 for c in cos) / n,
        "top5_overlap_mean": sum(o5) / n, "top5_overlap_min": min(o5), "top5_identical_sets": sum(x == 1 for x in o5) / n,
        "top5_identical_order": sum(r["top10_a"][:5] == r["top10_b"][:5] for r in rows) / n,
        "top10_overlap_mean": sum(o10) / n, "top10_overlap_min": min(o10), "top10_identical_sets": sum(x == 1 for x in o10) / n,
        "share_anchors_differ": sum(d > 0 for d in diff) / n, "mean_anchors_differ": sum(diff) / n,
    }


def verdict(s: dict) -> str:
    if s["top10_identical_sets"] == 1 and s["share_anchors_differ"] == 0:
        return "identical"
    if s["top5_overlap_mean"] >= 0.95 and s["share_anchors_differ"] < 0.05:
        return "minor"
    return "material"


def report_md(summaries: dict, extra: dict | None = None) -> str:
    keys = [("n", "{:d}"), ("cos_min", "{:.4f}"), ("cos_median", "{:.4f}"), ("share_cos_below_0.99", "{:.1%}"),
            ("share_cos_below_0.95", "{:.1%}"), ("top5_overlap_mean", "{:.3f}"), ("top5_overlap_min", "{:.2f}"),
            ("top5_identical_sets", "{:.1%}"), ("top5_identical_order", "{:.1%}"), ("top10_overlap_mean", "{:.3f}"),
            ("top10_overlap_min", "{:.2f}"), ("top10_identical_sets", "{:.1%}"), ("share_anchors_differ", "{:.1%}"),
            ("mean_anchors_differ", "{:.3f}")]
    names = list(summaries)
    L = ["# Query parity: B's query text vs the cached question embedding used by C-v2", "",
         "a = C path (cached embedding), b = B path (encode build_query_text of the parquet Body); B's answer search, "
         f"k = {K_ANSWERS}, leakage thread.", "", "| metric | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for k, f in keys:
        L.append(f"| {k} | " + " | ".join(f.format(summaries[n][k]) for n in names) + " |")
    L += ["", "Verdict: " + ", ".join(f"{n}: **{verdict(summaries[n])}**" for n in names)]
    if extra:
        L += ["", "## What aligning C's query with B's would change (measured in memory, nothing applied)", "",
              json.dumps(extra, indent=1)]
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------------------
# Data run
# ---------------------------------------------------------------------------

def sample_rows():
    import duckdb
    import c_graphrag as cg

    cg.log = lambda *a, **k: None
    con = duckdb.connect()
    con.execute("SET memory_limit='2GB'")
    con.execute("SET threads=2")
    pool = cg.filter_by_token_limit(cg.get_candidate_questions(con, os.environ["QUESTIONS_PARQUET"],
                                                               os.environ["ANSWERS_PARQUET"], 1536, 42))
    big = cg.sample_questions_split(pool, N_DEVLARGE, 42, split="devlarge")
    test = cg.sample_questions_split(pool, N_TEST, 42, split="test")
    from llm.sample_split import assert_frozen_sample
    assert_frozen_sample(list(test["Id"]), "test")
    assert_frozen_sample(list(big["Id"]), "devlarge")
    ids = [int(i) for i in list(big["Id"]) + list(test["Id"])]
    return con, {"devlarge": big, "test": test}, cg.get_all_answer_ids_for_questions(con, os.environ["ANSWERS_PARQUET"], ids)


def run():
    import numpy as np
    from dotenv import load_dotenv

    load_dotenv(REPO_ROOT / ".env")
    import c_graphrag as cg
    from sentence_transformers import SentenceTransformer

    from llm.b_rag.kg_corpus import encode_query, load_kg_answer_index
    from llm.common.anchors import select_answer_level_anchors
    from llm.common.leakage import LeakageContext
    from llm.common.question_index import query_vector
    from llm.common.text import build_query_text

    con, samples, answer_map = sample_rows()
    ws = Path(os.environ["KG_WORKSPACE_DIR"])
    ids_arr = np.load(ws / "question_embeddings_ivf_ids.npy")
    n_total = json.loads((ws / "embed_checkpoint.json").read_text())["next_row"]
    emb = np.memmap(ws / "question_embeddings.f32", dtype="float32", mode="r", shape=(n_total, cg.EMBED_DIM))
    id_to_row = {int(q): i for i, q in enumerate(ids_arr)}
    model = SentenceTransformer("all-MiniLM-L6-v2", device="cpu")
    kg = load_kg_answer_index(os.environ.get("INDEX_CACHE_DIR", REPO_ROOT / "llm" / "b_rag" / "index_cache"), 400,
                              "all-MiniLM-L6-v2", lambda *a, **k: None)
    leakage = LeakageContext.from_mode("thread")
    out, bvecs = {}, {}
    for name, df in samples.items():
        rows = []
        for _, r in df.iterrows():
            qid = int(r["Id"])
            excl = leakage.exclusion_for(qid, answer_map.get(qid, []), r["AcceptedAnswerId"])
            if qid not in id_to_row:
                print(f"[skip] {qid}: not in the question embedding cache")
                continue
            va = query_vector(emb, id_to_row[qid])
            va = va / np.linalg.norm(va)
            vb = encode_query(model, build_query_text(r["Title"], r["Body"]))
            bvecs[qid] = vb
            top = lambda v: [int(kg.answer_ids[row]) for row, _ in kg.search(v, K_ANSWERS, excl)]  # noqa: E731
            anchors = lambda v: [q for q, _ in select_answer_level_anchors(kg, v, N_ANCHOR, excl)[0]]  # noqa: E731
            rows.append({"qid": qid, "cos": cosine(va, vb), "top10_a": top(va), "top10_b": top(vb),
                         "anchors_a": anchors(va), "anchors_b": anchors(vb)})
        out[name] = rows
    return out, bvecs


def main() -> int:
    out, bvecs = run()
    summaries = {name: summarize(rows) for name, rows in out.items()}
    summaries["all"] = summarize([r for rows in out.values() for r in rows])
    print(json.dumps(summaries, indent=1))
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(report_md(summaries))
    (REPO_ROOT / "results" / "query_parity_rows.json").write_text(json.dumps(out))
    print(f"[report] {REPORT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
