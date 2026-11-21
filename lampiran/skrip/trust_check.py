import numpy as np, random
from dotenv import dotenv_values
from neo4j import GraphDatabase
env = dotenv_values("/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag/.env")
d = GraphDatabase.driver(env["NEO4J_URI"], auth=(env["NEO4J_USER"], env["NEO4J_PASSWORD"]))
def q(c, **p):
    with d.session(database=env.get("NEO4J_DATABASE","neo4j"), default_access_mode="READ") as s:
        return [r.data() for r in s.run(c, **p)]
print(q("MATCH (a:Answer) RETURN count(a) AS n, collect(DISTINCT a.trustScoreVersion) AS v"))
print(q("CALL db.relationshipTypes() YIELD relationshipType RETURN collect(relationshipType) AS t"))
sc = np.array([r['s'] if r['s'] is not None else 0 for r in q("MATCH (a:Answer) RETURN a.score AS s")], float)
p99 = np.quantile(sc, .99, method='linear'); print("P99 Answer score", p99, "n", len(sc), "max", sc.max(), "frac score<=0", (sc<=0).mean())
rows = q("MATCH (a:Answer) WITH a, rand() AS r ORDER BY r LIMIT 1000 OPTIONAL MATCH (:User)-[t:AUTHOR_TRUST]->(a) RETURN a.id AS id, a.score AS s, a.isAccepted AS acc, a.trustScore AS ts, t.weight AS wa")
if all(r['wa'] is None for r in rows):
    rows = q("MATCH (a:Answer) WITH a, rand() AS r ORDER BY r LIMIT 1000 OPTIONAL MATCH (a)-[t:AUTHOR_TRUST]-() RETURN a.id AS id, a.score AS s, a.isAccepted AS acc, a.trustScore AS ts, t.weight AS wa")
s = np.array([r['s'] or 0 for r in rows], float); ts=np.array([r['ts'] for r in rows]); acc=np.array([bool(r['acc']) for r in rows]); wa=np.array([r['wa'] or 0 for r in rows], float)
nl = np.clip(np.log1p(np.maximum(s,0))/np.log1p(46.0),0,1)
th = nl  # thesis formula
v3 = 0.5*nl+0.3*acc+0.2*wa
vote = 0.7*acc+0.3*nl
def rep(n,x):
    dd=ts-x; print(f"{n}: pearson={np.corrcoef(ts,x)[0,1]:.4f} mean|diff|={np.abs(dd).mean():.4f} max|diff|={np.abs(dd).max():.4f} mean diff={dd.mean():.4f}")
rep("stored vs thesis trust_A (norm_log only)", th); rep("stored vs v3 (0.5nl+0.3acc+0.2w_auth)", v3); rep("stored vs vote 0.7acc+0.3nl", vote)
print("n with AUTHOR_TRUST edge", int((wa>0).sum()), "accepted", int(acc.sum()), "stored min/max", ts.min(), ts.max())
print("HAS_ANSWER weight sample", q("MATCH ()-[r:HAS_ANSWER]->() RETURN r.weight AS w LIMIT 3"))
print("HAS_ACCEPTED_ANSWER weight sample", q("MATCH ()-[r:HAS_ACCEPTED_ANSWER]->() RETURN r.weight AS w LIMIT 3"))
print("edge weights by type", q("MATCH ()-[r]->() WHERE type(r) IN ['TAG_COOCCUR','EMBED_SIM','DUPLICATE_OF','LINKED_TO','IS_RELATED_TO','SEMANTIC_SIM','RELATED_TO'] RETURN type(r) AS t, min(r.weight) AS mn, max(r.weight) AS mx, count(*) AS n"))
