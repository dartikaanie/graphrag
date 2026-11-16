"""Read-only: faithfulness-excluded vs panel ABSTAIN. No LLM call. Run: python3 -I analysis_abstain/analisis_abstain.py"""
import csv, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "llm" / "evaluation"), str(ROOT)]
import main_cells_report as mcr, official_report as orp
from judge_panel_aggregate import aggregate_labels
from judge_binary import is_unusable, category_of
from llm import archive_paths
OUT = Path(__file__).resolve().parent
J = orp.JUDGES
CONDS = ("B", "C-Acc", "C-Acc+Vote")
specs = mcr.specs_from_registry()

def load(spec):
    answers = mcr._read(spec["run_file"]); target = mcr._canon(spec["run_file"])
    recs = [r for f in spec.get("hall_files", []) for r in mcr._read(f)
            if r.get("panel_id") == orp.PANEL_ID and r.get("prompt_version") == orp.PROMPT_VERSION
            and mcr._canon(r.get("source_file", "")) == target]
    by_q = {}
    for r in recs: by_q.setdefault(int(r["question_id"]), {})[r["judge_id"]] = r
    return [int(a["question_id"]) for a in answers], by_q

def cstats(rec):
    fy = fn = cy = cn = 0
    for cl in rec.get("claims") or []:
        s = str(cl.get("supported_by_context") or "").upper()
        if s in ("YES", "NO"): fn += 1; fy += s == "YES"
        c = str(cl.get("cited_item_supports") or "").upper()
        if c in ("YES", "NO"): cn += 1; cy += c == "YES"
    return fy, fn, cy, cn

def agg(items):  # items: list of (fy,fn,cy,cn) per (judge,answer)
    fy = sum(i[0] for i in items); fn = sum(i[1] for i in items); cy = sum(i[2] for i in items); cn = sum(i[3] for i in items)
    fm = [i[0]/i[1] for i in items if i[1]]; cm = [i[2]/i[3] for i in items if i[3]]
    return dict(f_micro=fy/fn if fn else None, f_n=fn, f_macro=sum(fm)/len(fm) if fm else None, f_ans=len(fm),
                c_micro=cy/cn if cn else None, c_n=cn, c_macro=sum(cm)/len(cm) if cm else None, c_ans=len(cm))

sets_rows, diff_rows, rec_rows = [], [], []
for cond in CONDS:
    qids, by_q = load(specs[cond])
    panel, jabs, jusable_att = {}, {j: set() for j in J}, {j: set() for j in J}
    jlab, junus = {}, {j: set() for j in J}
    for q in qids:
        rr = by_q.get(q, {})
        own = {j: (rr[j]["label"] if j in rr and category_of(rr[j]) is not None else None) for j in J}
        jlab[q] = own
        panel[q] = aggregate_labels(own, orp.PANEL_ID)["panel_label"]
        for j in J:
            if j not in rr: continue
            if is_unusable(rr[j]): junus[j].add(q)
            elif not rr[j].get("answer_attempted"): jabs[j].add(q)
    pab = {q for q in qids if panel[q] == "ABSTAIN"}
    # faithfulness-excluded set per judge (claim_stats: unusable or not attempted)
    fexcl = {j: jabs[j] | junus[j] for j in J}
    union = set().union(*jabs.values()); inter = set.intersection(*jabs.values())
    sets = {"panel_ABSTAIN": pab, **{f"ABSTAIN_{j}": jabs[j] for j in J}, **{f"faith_excluded_{j}": fexcl[j] for j in J},
            "union_ABSTAIN_3juri": union, "irisan_ABSTAIN_3juri": inter,
            "union_faith_excluded": set().union(*fexcl.values())}
    for name, s in sets.items():
        sets_rows.append(dict(kondisi=cond, himpunan=name, n=len(s), panel_subset_of_this=pab <= s, ids=" ".join(map(str, sorted(s)))))
    # difference: faithfulness-excluded (per judge) not in panel ABSTAIN
    for j in J:
        for q in sorted(fexcl[j] - pab):
            diff_rows.append(dict(kondisi=cond, juri_sumber=j, question_id=q, label_panel=panel[q],
                                  **{f"label_{k}": jlab[q][k] for k in J}))
    # claim data: per judge, then pooled micro (claims summed) and macro (mean of the three per-judge macros, as the old report)
    def per_judge(drop):
        res = {}
        for j in J:
            res[j] = agg([cstats(by_q[q][j]) for q in qids if q not in drop and j in by_q.get(q, {})
                          and not is_unusable(by_q[q][j]) and by_q[q][j].get("answer_attempted")])
        return res
    def pooled(pj):
        fy = sum(round(pj[j]["f_micro"]*pj[j]["f_n"]) for j in J); fn = sum(pj[j]["f_n"] for j in J)
        cy = sum(round(pj[j]["c_micro"]*pj[j]["c_n"]) for j in J); cn = sum(pj[j]["c_n"] for j in J)
        return dict(f_micro=fy/fn, f_n=fn, f_macro=sum(pj[j]["f_macro"] for j in J)/3,
                    c_micro=cy/cn, c_n=cn, c_macro=sum(pj[j]["c_macro"] for j in J)/3)
    for tag, drop in (("lama (ABSTAIN per juri dikeluarkan)", set()), ("baru (hanya ABSTAIN panel dikeluarkan)", pab)):
        pj = per_judge(drop)
        rec_rows.append(dict(kondisi=cond, versi=tag, juri="gabungan", n_abstain_panel=len(pab), **pooled(pj)))
        for j in J:
            rec_rows.append(dict(kondisi=cond, versi=tag, juri=j, n_abstain_panel=len(pab), **{k: pj[j][k] for k in ("f_micro","f_n","f_macro","c_micro","c_n","c_macro")}))

def w(name, rows):
    with open(OUT / name, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
w("himpunan_id_per_kondisi.csv", sets_rows); w("selisih_bukan_abstain_panel.csv", diff_rows); w("hitung_ulang.csv", rec_rows)
for r in sets_rows: print(r["kondisi"], r["himpunan"], r["n"], r["panel_subset_of_this"])
print(len(diff_rows))
for r in rec_rows: print({k: (round(v,4) if isinstance(v,float) else v) for k,v in r.items()})
