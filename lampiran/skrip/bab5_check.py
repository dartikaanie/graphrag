import json, statistics as st
from dotenv import dotenv_values
from neo4j import GraphDatabase
R="/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag/llm/c_graphrag/results/"
FA=R+"ablation_cv2_binarytrust_test/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_binarytrust_v3_7048606315.jsonl"
FA0=R+"ablation_cv2_binarytrust_retrieval/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_binarytrust_v3_7048606315.jsonl"
FV=R+"main_cells/cacc_vote/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_votetrust_v3_b71a886f71.jsonl"
L=lambda f:{r['question_id']:r for r in map(json.loads,open(f))}
A,A0,V=L(FA),L(FA0),L(FV)
print("n",len(A),len(A0),len(V))
for nm,X in [("C-Acc(test)",A),("C-Acc(retrieval)",A0),("C-Acc+Vote",V)]:
    print(nm,"mean candidate_pool_size",round(st.mean(r['candidate_pool_size'] for r in X.values()),4))
def diff(X,Y,f): return sum(1 for q in X if f(X[q])!=f(Y[q]))
for nm,Y in [("test",A),("retrieval",A0)]:
    print(f"vs C-Acc({nm}): pool_size differs",diff(Y,V,lambda r:r['candidate_pool_size']),
      "| n_graph_candidates differs",diff(Y,V,lambda r:r['n_graph_candidates']),
      "| final-5 answer set differs",diff(Y,V,lambda r:frozenset(c['answer_id'] for c in r['retrieved_context'])),
      "| final-5 ordered differs",diff(Y,V,lambda r:tuple(c['answer_id'] for c in r['retrieved_context'])),
      "| not_selected answer set differs",diff(Y,V,lambda r:frozenset(r['not_selected']['answer_ids'])))
env=dotenv_values("/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag/.env")
d=GraphDatabase.driver(env["NEO4J_URI"],auth=(env["NEO4J_USER"],env["NEO4J_PASSWORD"]))
def q(c,**p):
    with d.session(database=env.get("NEO4J_DATABASE","neo4j"),default_access_mode="READ") as s:
        return [r.data() for r in s.run(c,**p)]
H1="UNWIND $an AS anchor_id MATCH (:Question {id: anchor_id})-[r:HAS_ACCEPTED_ANSWER|HAS_ANSWER]->(a:Answer) WHERE NOT a.id IN $ea RETURN count(*) AS n"
H2="""UNWIND $an AS anchor_id MATCH (anchor:Question {id: anchor_id})-[r2:IS_RELATED_TO|TAG_COOCCUR|EMBED_SIM]->(q2:Question) WHERE NOT q2.id IN $eq
MATCH (q2)-[r3:HAS_ACCEPTED_ANSWER|HAS_ANSWER]->(a:Answer) WHERE NOT a.id IN $ea
WITH r2, r3, a RETURN count(*) AS n, sum(CASE WHEN type(r3)='HAS_ACCEPTED_ANSWER' AND r2.weight>0 THEN 1 ELSE 0 END) AS nacc,
 sum(CASE WHEN a.score>0 AND r2.weight>0 THEN 1 ELSE 0 END) AS nvotepos"""
res={}
for qid,r in A.items():
    an=[a['question_id'] for a in r['anchor_question_ids']]
    ea=[x['a'] for x in q("MATCH (:Question {id:$i})-[:HAS_ANSWER|HAS_ACCEPTED_ANSWER]->(a:Answer) RETURN a.id AS a",i=qid)] or [-1]
    h1=q(H1,an=an,ea=ea)[0]['n']; h2=q(H2,an=an,eq=[qid],ea=ea)[0]
    res[qid]=dict(h1=h1,h2=h2['n'],nacc=h2['nacc'],ng=r['n_graph_candidates'])
json.dump(res,open("/private/tmp/claude-501/-Users-dartikaanie-SMART-SYSTEM-THESIS-2-project-graphrag/2802eaf8-bde5-46c7-8c90-12f9c8cbac44/scratchpad/bab5_res.json","w"))
ok=sum(1 for v in res.values() if v['h1']+min(v['h2'],50)==v['ng']); print("validasi h1+min(h2,50)==n_graph_candidates:",ok,"/384")
print("(ii) N_trav (h2>=50) binds on:",sum(1 for v in res.values() if v['h2']>=50),"| h2>50:",sum(1 for v in res.values() if v['h2']>50))
print("(i) h2>0 and no accepted (w=0):",sum(1 for v in res.values() if v['h2']>0 and v['nacc']==0),"| h2==0:",sum(1 for v in res.values() if v['h2']==0),"| nacc==0 incl h2==0:",sum(1 for v in res.values() if v['nacc']==0))
