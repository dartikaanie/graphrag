import sys; sys.path.insert(0,"/private/tmp/claude-501/-Users-dartikaanie-SMART-SYSTEM-THESIS-2-project-graphrag/2802eaf8-bde5-46c7-8c90-12f9c8cbac44/scratchpad")
from vcommon import *
from collections import Counter
D={c:load(c) for c in ("B-Vec","C-Acc+Vote")}
Q=sorted(D["B-Vec"]["per"])
cat=lambda c,q:D[c]["per"][q]["cat"]
X=[q for q in Q if cat("C-Acc+Vote",q)==NOH and cat("B-Vec",q)==HAL]
Y=[q for q in Q if cat("C-Acc+Vote",q)==HAL and cat("B-Vec",q)==NOH]
Yabs=[q for q in Q if cat("C-Acc+Vote",q)==HAL and cat("B-Vec",q)==ABS]
Xabs=[q for q in Q if cat("C-Acc+Vote",q)==NOH and cat("B-Vec",q)==ABS]
print("X: Vote FAKTUAL & B-Vec HAL:",len(X),"| Y: Vote HAL & B-Vec FAKTUAL:",len(Y),"| (Vote HAL & B-Vec ABSTAIN)",len(Yabs),"| (Vote FAKTUAL & B-Vec ABSTAIN)",len(Xabs))
print("X ids",X); print("Y ids",Y)
def show(q):
    for c in ("C-Acc+Vote","B-Vec"):
        a=D[c]["ans_by_q"][q]; print(f"-- {c} q={q} panel={D[c]['per'][q]['label']} judges={D[c]['per'][q]['jlab']} title={a['title']!r}")
        for i in a["retrieved_context"]:
            path="->".join([p['node_type'][0]+str(p['node_id'])+(f"[{p['edge_type_to_next']}]" if p['edge_type_to_next'] else "") for p in i['path']])
            print(f"   r{i['rank']} ans={i['answer_id']} ownerQ={i.get('owner_question_id', i.get('question_id'))} acc={i.get('is_accepted')} stage={i.get('source_stage')} hop={i.get('hop')} rel={i.get('rel_type')} w={i.get('trust_weight')} sim_norm={i.get('sim_norm')} final={i.get('final_score')} path={path}")
print("#### smallest X");show(min(X)); print("#### smallest Y");show(min(Y))
# aggregate characteristics of contexts in X and Y (Vote side)
for nm,g in (("X",X),("Y",Y)):
    st=Counter(); acc=0
    for q in g:
        for i in D["C-Acc+Vote"]["ans_by_q"][q]["retrieved_context"]:
            st[(i["source_stage"],str(i["hop"]))]+=1; acc+=bool(i["is_accepted"])
    print(nm,"Vote context items by (stage,hop):",dict(st),"accepted/item %.2f"%(acc/(5*len(g))))
print("== set-identical context B-Vec vs Vote ==")
for nm,g in (("X",X),("Y",Y)):
    same=sum(1 for q in g if {i["answer_id"] for i in D["B-Vec"]["ans_by_q"][q]["retrieved_context"]}=={i["answer_id"] for i in D["C-Acc+Vote"]["ans_by_q"][q]["retrieved_context"]})
    same_ord=sum(1 for q in g if [i["answer_id"] for i in D["B-Vec"]["ans_by_q"][q]["retrieved_context"]]==[i["answer_id"] for i in D["C-Acc+Vote"]["ans_by_q"][q]["retrieved_context"]])
    print(nm,len(g),"same set",same,"same order",same_ord, "mean overlap", round(sum(len({i["answer_id"] for i in D["B-Vec"]["ans_by_q"][q]["retrieved_context"]}&{i["answer_id"] for i in D["C-Acc+Vote"]["ans_by_q"][q]["retrieved_context"]})/5 for q in g)/len(g),3))
