"""Duplicate screening applied at COMMIT time (ranks never change). Sources: PostLinks Duplicate (question_links.parquet),
Neo4j IS_RELATED_TO Duplicate (read-only query), normalized-title token Jaccard. Linked-type relations are not used.
Question embeddings: none exist for questions (Neo4j Question nodes carry no embedding property; the FAISS caches index
answer chunks of a different pool), so no embedding check is possible - documented limitation."""
from __future__ import annotations
import json, os
from pathlib import Path
import duckdb
from llm_validation.controlled_injection.candidate_selector import env, norm_title, REPO
from llm_validation.controlled_injection.dataset_builder import DS

JACCARD = 0.8


def build():
    e = env(); links = str(Path(e["QUESTIONS_PARQUET"]).with_name("question_links.parquet")); adj = {}
    for p, r in duckdb.connect().execute(f"select post_id, related_post_id from read_parquet('{links}') where link_type=3").fetchall():
        adj.setdefault(p, set()).add(r); adj.setdefault(r, set()).add(p)
    n_pl = sum(len(v) for v in adj.values()) // 2; n_neo = 0
    try:
        from dotenv import load_dotenv; from neo4j import GraphDatabase
        load_dotenv(REPO / ".env")
        d = GraphDatabase.driver(os.getenv("NEO4J_URI"), auth=(os.getenv("NEO4J_USER"), os.getenv("NEO4J_PASSWORD")))
        with d.session(database=os.getenv("NEO4J_DATABASE")) as s:
            for r in s.run("MATCH (a:Question)-[r:IS_RELATED_TO]->(b:Question) WHERE r.link_type='Duplicate' RETURN a.id AS a, b.id AS b"):
                adj.setdefault(int(r["a"]), set()).add(int(r["b"])); adj.setdefault(int(r["b"]), set()).add(int(r["a"])); n_neo += 1
        neo = "ok"
    except Exception as ex:
        neo = f"unavailable: {type(ex).__name__}"
    (DS / "duplicate_graph.json").write_text(json.dumps({"postlinks_duplicate_pairs": n_pl, "neo4j_duplicate_pairs_read": n_neo, "neo4j": neo,
                                                        "adjacency": {str(k): sorted(v) for k, v in adj.items()}}))
    return n_pl, n_neo, neo


def load():
    return {int(k): set(v) for k, v in json.load(open(DS / "duplicate_graph.json"))["adjacency"].items()}


def tokens(t): return set(norm_title(t).split())


def is_duplicate(qid, title, adj, protected_ids: set, protected_titles: list):
    """protected = excluded ids + already accepted ids. Returns a reason string or None."""
    hit = adj.get(int(qid), set()) & protected_ids
    if hit: return f"Duplicate link to protected question(s) {sorted(hit)[:3]}"
    a = tokens(title)
    for t in protected_titles:
        b = tokens(t)
        if a and b and len(a & b) / len(a | b) >= JACCARD: return f"title Jaccard >= {JACCARD} with '{t[:60]}'"
    return None


if __name__ == "__main__":
    print(build())
