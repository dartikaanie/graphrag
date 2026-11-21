import sys; sys.path.insert(0,"/private/tmp/claude-501/-Users-dartikaanie-SMART-SYSTEM-THESIS-2-project-graphrag/2802eaf8-bde5-46c7-8c90-12f9c8cbac44/scratchpad")
from vcommon import *
import six_cell_table as sct, statistics as st
from collections import Counter
D={c:load(c) for c in ORDER}
cat=lambda c,q:D[c]["per"][q]["cat"]
Q=sorted(D["A"]["per"])
print("== 6 NF2 ==")
for c in ORDER[1:]:
    ans=D[c]["answers"]; nonabs=[a for a in ans if cat(c,int(a["question_id"]))!=ABS]
    nov=[a for a in nonabs if not a.get("has_valid_citation")]
    nocit=[a for a in nonabs if not a.get("has_citation")]
    cited=sum(len(a.get("cited_source_ids") or []) for a in ans); valid=sum(len(a.get("valid_cited_source_ids") or []) for a in ans)
    fake_total=cited-valid; ans_fake=sum(1 for a in ans if set(a.get("cited_source_ids") or [])-set(a.get("valid_cited_source_ids") or []))
    print(c,"nonABS",len(nonabs),"tanpa_kutipan_valid",len(nov),"(tanpa kutipan sama sekali",len(nocit),") | semua jawaban tanpa valid",sum(1 for a in ans if not a.get('has_valid_citation')),"| kutipan total",cited,"valid",valid,"palsu",fake_total,"jawaban_dg_kutipan_palsu",ans_fake,"presisi %.4f"%(valid/cited if cited else float('nan')))
print("== 7 latency ==")
def stats(v):
    v=sorted(v); n=len(v); q1,q3=v[n//4],v[(3*n)//4]; fence=q3+1.5*(q3-q1)
    return f"n={n} mean={st.mean(v):.3f} med={st.median(v):.3f} max={v[-1]:.3f} p95={v[int(.95*n)]:.3f} IQR-pencilan(>Q3+1.5IQR={fence:.2f})={sum(1 for x in v if x>fence)}"
for c in ORDER:
    ans=D[c]["answers"]
    for f in ("retrieval_latency_sec","end_to_end_latency_sec"):
        v=[a[f] for a in ans if a.get(f) is not None]
        print(c,f,stats(v) if v else "TIDAK ADA")
for c in ORDER:
    man=json.load(open(D[c]["spec"]["run_file"]+".manifest.json")); 
    ks=[k for k in json.dumps(man).lower().split('"') if 'cache' in k]; print(c,"cache keys in manifest:",sorted(set(ks))[:8], "| record keys with cache:",[k for k in D[c]["answers"][0] if 'cache' in k.lower()])
print("== 8 ctxrel ==")
CT={}
for c in ["B-Vec","B-Acc","C-Acc","C-Acc+Vote"]:
    spc=dict(cond=D[c]["spec"]["cond"],run_file=D[c]["spec"]["run_file"]); files=[f for f in D[c]["spec"]["ctxrel_files"] if mcr.archive_paths.resolve(f).exists()]
    panel=sct._secondary_panel("ctxrel",spc,files); lab={tuple(p["key"]):p["panel_label"] for p in panel}
    items=mcr.ctx_items_by_question(D[c]["spec"]["run_file"])
    dist=Counter(lab.get(k) for ks in items.values() for k in ks)
    anyrel=sum(1 for q,ks in items.items() if any(lab.get(k)=="RELEVANT" for k in ks))
    nitems=sum(len(ks) for ks in items.values())
    # per question items counted by set (dedupe by text hash) vs retrieved_context len
    rc=sum(len(a["retrieved_context"]) for a in D[c]["answers"])
    print(c,"items(unik)",nitems,"retrieved_context total",rc,dict(dist),"questions",len(items),">=1 RELEVANT",anyrel,"=%.1f%%"%(100*anyrel/len(items)))
    # per question distribution of n RELEVANT
    CT[c]=dict(rel_per_q={q:sum(1 for k in ks if lab.get(k)=="RELEVANT") for q,ks in items.items()})
print("== 8b HR by n accepted items in retrieved_context ==")
for c in ["B-Vec","B-Acc","C-Acc","C-Acc+Vote"]:
    rows=[]
    byn={}
    for a in D[c]["answers"]:
        q=int(a["question_id"]); n=sum(1 for i in a["retrieved_context"] if i.get("is_accepted")); k=cat(c,q)
        d=byn.setdefault(n,Counter()); d[k]+=1
    out=[]
    for n in sorted(byn):
        d=byn[n]; H=d[HAL];A=d[ABS];den=H+d[NOH]
        out.append(f"acc={n}: N={sum(d.values())} H={H} ABS={A} HR(a)={100*H/den:.1f}%" if den else f"acc={n}: N={sum(d.values())} H=0 ABS={A}")
    print(c,"|"," ; ".join(out))
