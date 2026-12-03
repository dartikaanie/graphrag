"""Exclusion set + candidate pool for controlled injection. Zero API calls; reads SORD parquet (path from .env)."""
from __future__ import annotations
import hashlib, json, os, re, sys
from pathlib import Path
import duckdb

REPO = Path(__file__).resolve().parents[2]
DS = REPO / "llm_validation" / "datasets" / "controlled_injection"
REPORTS = REPO / "llm_validation" / "reports"
SEED = 42
SPLITS = ["test", "dev", "devlarge", "confirm"]


def env():
    return dict(l.strip().split("=", 1) for l in open(REPO / ".env") if "=" in l and not l.startswith("#"))


def norm_title(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def main():
    e = env(); q, a = e["QUESTIONS_PARQUET"], e["ANSWERS_PARQUET"]
    links = str(Path(q).with_name("question_links.parquet"))
    ids = {s: [int(i) for i in json.load(open(REPO / f"llm/sample_ids/{s}_ids_v1.json"))["ids"]] for s in SPLITS}
    stats = {s: {"count": len(v), "unique": len(set(v))} for s, v in ids.items()}
    overlaps = {f"{x}&{y}": len(set(ids[x]) & set(ids[y])) for i, x in enumerate(SPLITS) for y in SPLITS[i + 1:]}
    excl = set().union(*map(set, ids.values()))
    # calibration: registry is a sample of the dev split (n_dev=50, 60 annotation items); record that it is within dev
    cal = json.load(open(REPO / "llm/evaluation/calibration/calibration_runs.json"))
    cal_note = {"sample_split": cal["sample_split"], "n_dev": cal["n_dev"], "n_annotation_items": cal["n_annotation_items"]}
    con = duckdb.connect()
    con.execute("create table ex(id bigint)"); con.executemany("insert into ex values (?)", [(i,) for i in sorted(excl)])
    base = f"""select Id,Title,Body,Tags,AcceptedAnswerId,Score,ViewCount,CreationDate from read_parquet('{q}')
               where AcceptedAnswerId is not null and AcceptedAnswerId!=0
                 and AcceptedAnswerId in (select Id from read_parquet('{a}'))"""
    n_accepted = con.execute(f"select count(*) from ({base})").fetchone()[0]
    n_outside = con.execute(f"select count(*) from ({base}) where Id not in (select id from ex)").fetchone()[0]
    # duplicate-type links (link_type=3) touching any excluded question, in either direction
    have_links = Path(links).exists()
    dup_ids = set()
    if have_links:
        r = con.execute(f"select post_id, related_post_id from read_parquet('{links}') where link_type=3").fetchall()
        n_dup_links = len(r)
        for p, rel in r:
            if p in excl: dup_ids.add(rel)
            if rel in excl: dup_ids.add(p)
        n_link_all = con.execute(f"select count(*) from read_parquet('{links}')").fetchone()[0]
    else:
        n_dup_links = n_link_all = 0
    con.execute("create table dup(id bigint)"); con.executemany("insert into dup values (?)", [(i,) for i in sorted(dup_ids)])
    # exact normalized-title duplicates of excluded questions
    ex_titles = {norm_title(t) for (t,) in con.execute(
        f"select Title from read_parquet('{q}') where Id in (select id from ex)").fetchall()}
    # candidate extract: python tag, short, moderate score; seeded sample of 1500 for authoring
    cand = con.execute(f"""select * from (select * from ({base}) where Id not in (select id from ex)
          and Id not in (select id from dup) and Tags ilike '%<python>%' and length(Body) < 1500 and Score >= 5)
          using sample 1500 rows (reservoir, {SEED})""").df()
    before = len(cand)
    cand = cand[~cand["Title"].map(norm_title).isin(ex_titles)]
    n_title_dup = before - len(cand)
    cand = cand.drop_duplicates(subset=["Id"]).sort_values("Id").reset_index(drop=True)
    DS.mkdir(parents=True, exist_ok=True)
    with open(DS / "excluded_questions.jsonl", "w") as f:
        for s in SPLITS:
            for i in ids[s]: f.write(json.dumps({"question_id": i, "split": s}) + "\n")
    cand[["Id", "Title", "Tags", "Score", "ViewCount", "AcceptedAnswerId"]].to_json(DS / "candidate_questions.jsonl", orient="records", lines=True)
    h = hashlib.sha256(",".join(map(str, sorted(excl))).encode()).hexdigest()
    rep = {"stats_per_split": stats, "pairwise_overlaps": overlaps, "unique_excluded_ids": len(excl), "excluded_ids_sha256": h,
           "calibration": cal_note, "sord_with_accepted_answer": n_accepted, "outside_all_splits": n_outside,
           "links_file": have_links, "link_rows_total": n_link_all, "duplicate_link_rows": n_dup_links,
           "duplicate_linked_to_excluded": len(dup_ids), "title_duplicates_dropped_from_sample": n_title_dup,
           "authoring_candidate_pool": len(cand), "seed": SEED,
           "caveats": ["near-duplicate detection by Duplicate links + normalized-title match only; embeddings not yet used",
                       "authoring pool is Python-tagged by construction, a verification-feasibility restriction"]}
    (DS / "candidate_report.json").write_text(json.dumps(rep, indent=2))
    print(json.dumps(rep, indent=1))

if __name__ == "__main__":
    main()
