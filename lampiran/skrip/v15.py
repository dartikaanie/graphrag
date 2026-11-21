import sys; sys.path.insert(0,"/private/tmp/claude-501/-Users-dartikaanie-SMART-SYSTEM-THESIS-2-project-graphrag/2802eaf8-bde5-46c7-8c90-12f9c8cbac44/scratchpad")
from vcommon import *
from dotenv import dotenv_values
from neo4j import GraphDatabase
from collections import Counter
from llm.common.leakage import build_exclusion
env=dotenv_values(".env"); d=GraphDatabase.driver(env["NEO4J_URI"],auth=(env["NEO4J_USER"],env["NEO4J_PASSWORD"]))
D={c:load(c) for c in ORDER}
Q=sorted(D["A"]["per"])
with d.session(database=env.get("NEO4J_DATABASE","neo4j"),default_access_mode="READ") as s:
    thread={r["q"]:set(r["a"]) for r in s.run("UNWIND $qs AS q OPTIONAL MATCH (:Question {id:q})-[:HAS_ANSWER|HAS_ACCEPTED_ANSWER]->(a:Answer) RETURN q, collect(a.id) AS a",qs=Q)}
sizes=[len(v) for v in thread.values()]
print("thread answers per eval question: total",sum(sizes),"mean",round(sum(sizes)/384,2),"max",max(sizes),"zero",sum(1 for x in sizes if x==0))
for c in ORDER[1:]:
    leaked_q=0; leaked_items=0; ex_q=0; ex_a=0; hits=0; nrec=0
    for q in Q:
        a=D[c]["ans_by_q"][q]; ex=build_exclusion(q,thread[q],a.get("accepted_answer_id"))
        bad=[i for i in a["retrieved_context"] if ex.excludes(i["question_id"],i["answer_id"]) or int(i.get("owner_question_id") or -1)==q or int(i.get("via_question_id") or -1)==q or int(i.get("anchor_id") or -1)==q]
        leaked_items+=len(bad); leaked_q+=bool(bad); ex_q+=len(ex.question_ids) if hasattr(ex,'question_ids') else 0
        lk=a.get("leakage") or {}; ex_a+=lk.get("n_excluded_a",0) or 0; hits+=lk.get("n_hits_filtered",0) or 0; nrec+=1
        # anchors too
        assert all(int(x["question_id"])!=q for x in a.get("anchor_question_ids") or [])
    print(c,"pertanyaan dgn kebocoran",leaked_q,"/384; item bocor",leaked_items,"/1920 | recorded n_excluded_a total",ex_a,"mean %.2f"%(ex_a/384),"| n_hits_filtered total",hits)
print("sample record leakage keys:",D["C-Acc+Vote"]["answers"][0].get("leakage"),D["B-Vec"]["answers"][0].get("leakage"))
