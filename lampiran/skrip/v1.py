import sys; sys.path.insert(0,"/private/tmp/claude-501/-Users-dartikaanie-SMART-SYSTEM-THESIS-2-project-graphrag/2802eaf8-bde5-46c7-8c90-12f9c8cbac44/scratchpad")
from vcommon import *
from collections import Counter
D={c:load(c) for c in ORDER}
print("== 1. hitungan ==")
for c in ORDER:
    d=D[c]; labs=Counter(v["label"] for v in d["per"].values()); cats=Counter(v["cat"] for v in d["per"].values())
    N=len(d["per"]); H=cats[HAL]; A=cats[ABS]; U=N-H-A-cats[NOH]; F=cats[NOH]
    print(c,"N",N,"labels",dict(labs),"H",H,"A",A,"U",U,"F",F,"HRa=%.2f HRb=%.2f"%(100*H/(N-A-U),100*(H+A)/(N-U)),"judge_recs",d["n_judge_rec"],"file",d["spec"]["run_file"].split('/')[-1][-40:])
print("== 2. per judge HR(a)/(b) ==")
for c in ORDER:
    row=[]
    for j in JUDGES:
        cs=Counter(D[c]["per"][q]["jcat"][j] for q in D[c]["per"]); H=cs[HAL];A=cs[ABS];U=cs[None];N=384
        row.append((j,H,A,U,round(100*H/(N-A-U),1),round(100*(H+A)/(N-U),1)))
    print(c,row)
print("direction vs B-Vec (HRa):")
for j in JUDGES:
    def hra(c):
        cs=Counter(D[c]["per"][q]["jcat"][j] for q in D[c]["per"]);return 100*cs[HAL]/(384-cs[ABS]-cs[None])
    print(j,{c:round(hra(c)-hra("B-Vec"),1) for c in ORDER})
def hrp(c):
    cs=Counter(v["cat"] for v in D[c]["per"].values());return 100*cs[HAL]/(384-cs[ABS])
print("panel",{c:round(hrp(c)-hrp("B-Vec"),1) for c in ORDER})
print("== 3. keparahan ==")
for c in ORDER:
    sev=Counter(v["label"] for v in D[c]["per"].values() if v["cat"]==HAL); print(c,dict(sev))
