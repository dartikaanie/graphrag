import sys, json
from pathlib import Path
R=Path("/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag")
for p in (R/"llm"/"evaluation", R): sys.path.insert(0,str(p))
import os; os.chdir(R)
import main_cells_report as mcr, official_report as orp, secondary_panel as sp
from judge_binary import category_of, severity_of, CATEGORY_ABSTAIN as ABS, CATEGORY_HALLUCINATED as HAL, CATEGORY_NOT_HALLUCINATED as NOH
from judge_panel_aggregate import aggregate_labels, panel_category
JUDGES=orp.JUDGES
specs=mcr.specs_from_registry()
specs["B-Vec"]=specs.pop("B")
specs["B-Acc"]=json.load(open(R/"results/six_cell_table/specs_bacc.json"))["B-Acc"]
for k in ("B-Acc",): specs[k]["hall_files"]=specs[k]["hall_files"]
ORDER=["A","B-Vec","B-Acc","C-Acc","C-Acc+Vote"]
def load(label):
    sp_=specs[label]; answers=mcr._read(sp_["run_file"]); target=mcr._canon(sp_["run_file"])
    hall=[r for f in sp_["hall_files"] for r in mcr._read(f) if r.get("panel_id")==orp.PANEL_ID and r.get("prompt_version")==orp.PROMPT_VERSION and mcr._canon(r.get("source_file",""))==target]
    by_q={}
    for r in hall: by_q.setdefault(int(r["question_id"]),{})[r["judge_id"]]=r
    per={}
    for a in answers:
        q=int(a["question_id"]); recs=by_q.get(q,{})
        labels={j:(recs[j]["label"] if j in recs and category_of(recs[j]) is not None else None) for j in JUDGES}
        agg=aggregate_labels(labels,orp.PANEL_ID)
        per[q]=dict(label=agg["panel_label"],cat=panel_category(agg["panel_label"]),jcat={j:(category_of(recs[j]) if j in recs else None) for j in JUDGES},jlab=labels,recs=recs)
    return dict(spec=sp_,answers=answers,by_q=by_q,per=per,ans_by_q={int(a["question_id"]):a for a in answers},n_judge_rec=len(hall))
