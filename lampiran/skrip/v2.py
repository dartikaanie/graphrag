import sys; sys.path.insert(0,"/private/tmp/claude-501/-Users-dartikaanie-SMART-SYSTEM-THESIS-2-project-graphrag/2802eaf8-bde5-46c7-8c90-12f9c8cbac44/scratchpad")
from vcommon import *
import six_cell_table as sct, statistics as st, random
from collections import Counter, defaultdict
D={c:load(c) for c in ORDER}
cat=lambda c,q:D[c]["per"][q]["cat"]
Q=sorted(D["A"]["per"])
# S sets
S3=[q for q in Q if all(cat(c,q)!=ABS for c in ("B-Vec","C-Acc","C-Acc+Vote"))]
S4=[q for q in S3 if cat("B-Acc",q)!=ABS]
print("|S3|",len(S3),"|S4|",len(S4))
# units
U={c:{q:(int(cat(c,q)==HAL),int(cat(c,q) in (HAL,NOH))) for q in Q} for c in ORDER}
Ub={c:{q:(int(cat(c,q) in (HAL,ABS)),1) for q in Q} for c in ORDER}
def bs(x,y,qs,units,n=10000,seed=42):
    r=sct.paired_bootstrap({q:units[x][q] for q in qs},{q:units[y][q] for q in qs},n,seed); 
    return f"{x} vs {y} n={r['n']}: {100*r['value']:.1f}% vs {100*r['base']:.1f}% diff {100*r['diff']:+.1f} CI95 [{100*r['ci_low']:+.1f},{100*r['ci_high']:+.1f}] (n_boot={r['n_boot']}, seed={seed})"
print("== 4 bootstrap HR(a), rasio-jumlah, 384 ==")
for x,y in [("C-Acc","A"),("C-Acc+Vote","A"),("C-Acc+Vote","C-Acc")]: print(bs(x,y,Q,U))
print("== HR(b) 384 =="); 
for x,y in [("C-Acc","A"),("C-Acc+Vote","A"),("C-Acc+Vote","C-Acc")]: print(bs(x,y,Q,Ub))
print("== on S3 =="); 
for x,y in [("C-Acc+Vote","C-Acc"),("C-Acc","B-Acc")]: print(bs(x,y,S3,U))
print("== on S4 (incl. B-Acc non-abstain) =="); 
for x,y in [("C-Acc+Vote","C-Acc"),("C-Acc","B-Acc"),("C-Acc","A")]: print(bs(x,y,S4,U))
print("== C-Acc vs B-Acc on 384 (HR a / b) =="); print(bs("C-Acc","B-Acc",Q,U)); print(bs("C-Acc","B-Acc",Q,Ub))
# 5 answer relevance
print("== 5 ansrel ==")
AR={}
for c in ["B-Vec","B-Acc","C-Acc","C-Acc+Vote"]:
    panel=sct._secondary_panel("ansrel",dict(cond=D[c]["spec"]["cond"],run_file=D[c]["spec"]["run_file"]),[f for f in D[c]["spec"]["ansrel_files"] if mcr.archive_paths.resolve(f).exists()])
    AR[c]={int(p["key"][1]):(p["panel_label"],p["panel_score"]) for p in panel}
    for nm,qs in (("semua",Q),("tanpa_ABSTAIN",[q for q in Q if cat(c,q)!=ABS])):
        labs=Counter(AR[c].get(q,(None,None))[0] for q in qs); sc=[AR[c][q][1] for q in qs if q in AR[c] and AR[c][q][1] is not None]
        print(c,nm,"n",len(qs),dict(labs),"mean score",round(sum(sc)/len(sc),4),"n_scored",len(sc))
json.dump({c:{str(q):v for q,v in AR[c].items()} for c in AR},open(sys.path[0]+"/ansrel.json","w"))
