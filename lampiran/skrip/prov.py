import os, json, glob, math
from dotenv import dotenv_values
from neo4j import GraphDatabase
env = dotenv_values("/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag/.env")
d = GraphDatabase.driver(env.get("NEO4J_URI","bolt://localhost:7687"), auth=(env.get("NEO4J_USER","neo4j"), env["NEO4J_PASSWORD"]))
DB = env.get("NEO4J_DATABASE","neo4j")
def q(c, **p):
    with d.session(database=DB, default_access_mode="READ") as s:
        return [r.data() for r in s.run(c, **p)]
f = glob.glob('/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag/llm/c_graphrag/results/main_cells/cacc_vote/*b71a886f71.jsonl')[0]
rec = next(json.loads(l) for l in open(f) if json.loads(l)['question_id']==29901703)
out = {}
t = q("MATCH (q:Question {id:29901703}) RETURN q.title AS title, q.tags AS tags, q.body AS body")[0]
b = t['body'] or ''
out['A'] = dict(title=t['title'], tags=t['tags'], body_200=b[:200], body_total=len(b))
acc = q("MATCH (q:Question {id:29901703})-[r]->(a:Answer {id:29902000}) RETURN type(r) AS rel, a.score AS score, a.isAccepted AS acc, a.trustScore AS ts, a.body AS body")
out['C'] = [dict(rel=x['rel'], score=x['score'], acc=x['acc'], ts=x['ts'], body_200=(x['body'] or '')[:200]) for x in acc]
def norm(s):
    if s is None or s<=0: return 0.0
    return min(1.0, math.log1p(s)/math.log1p(46.0))
items=[]
for c in rec['retrieved_context']:
    aid, oid, sid = c['answer_id'], c['owner_question_id'], c['anchor_id']
    a = q("MATCH (a:Answer {id:$a}) RETURN a.body AS body, a.score AS score, a.isAccepted AS acc, a.trustScore AS ts", a=aid)[0]
    o = q("MATCH (o:Question {id:$o}) RETURN o.title AS title, o.body AS body", o=oid)[0]
    s = q("MATCH (s:Question {id:$s}) RETURN s.title AS title", s=sid)[0]
    edges = q("MATCH (s:Question {id:$s})-[r]-(o:Question {id:$o}) RETURN type(r) AS t, properties(r) AS p, startNode(r).id AS st", s=sid, o=oid) if sid!=oid else []
    body = a['body'] or ''
    wans = 0.7*(1.0 if a['acc'] else 0.0)+0.3*norm(a['score'])
    items.append(dict(rank=c['rank'], answer_id=aid, owner_question_id=oid, owner_title=o['title'], owner_body_200=(o['body'] or '')[:200],
        seed_id=sid, seed_title=s['title'], answer_body_350=body[:350], answer_body_truncated=len(body)>350, answer_total_chars=len(body),
        has_code=('<code>' in body or '<pre>' in body), score=a['score'], is_accepted=a['acc'], trust_A_stored=a['ts'],
        edges_db=edges, path_edges=[p['edge_type_to_next'] for p in c['path']], hop=c['hop'], stage=c['source_stage'],
        w_ans_recomputed=round(wans,4), w_path_recorded=c['trust_weight'], seed_similarity=c['seed_similarity'],
        sim=c['sim'], sim_norm=c['sim_norm'], final_score=c['final_score']))
out['B']=items
print(json.dumps(out, ensure_ascii=False, indent=1, default=str))
