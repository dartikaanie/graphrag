"""Hitung ulang SEMUA angka laporan dari data mentah (read-only). Tanpa panggilan LLM.
Jalankan dari akar repo:  python3 -I laporan_hasil/hitung_ulang.py
Keluaran: laporan_hasil/csv/*.csv, laporan_hasil/konfirmasi_angka.csv, laporan_hasil/LAPORAN_HASIL.md (via laporan_tulis.py)."""
import csv, json, sys, statistics as st, math, datetime, subprocess, itertools
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / "llm" / "evaluation"), str(ROOT)]
import main_cells_report as mcr, official_report as orp
import secondary_panel as sp
from judge_panel_aggregate import aggregate_labels, panel_category
from judge_binary import is_unusable, category_of
from llm import citations as cit

JUDGES = ("deepseek", "llama", "qwen3-235b")
JNAME = {"deepseek": "DeepSeek-V3.2", "llama": "Llama-3.3-70B", "qwen3-235b": "Qwen3-235B"}
CONDS = ("A", "B", "C-Acc", "C-Acc+Vote")
GENC = ("B", "C-Acc", "C-Acc+Vote")
LABS = ("FAKTUAL", "HALUSINASI_SEBAGIAN", "HALUSINASI_PENUH", "ABSTAIN")
HALU = ("HALUSINASI_SEBAGIAN", "HALUSINASI_PENUH")
TABLES = {}   # name -> (header, rows)

def T(name, header, rows):
    TABLES[name] = (header, rows)
    with open(OUT / "csv" / name, "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)

def r4(x): return None if x is None else round(x, 6)
def ratio(a, b): return None if not b else a / b

specs = mcr.specs_from_registry()
D = {}   # raw per condition
for c in CONDS:
    sp_ = specs[c]
    answers = mcr._read(sp_["run_file"])
    target = mcr._canon(sp_["run_file"])
    recs = [r for f in sp_["hall_files"] for r in mcr._read(f)
            if r.get("panel_id") == orp.PANEL_ID and r.get("prompt_version") == orp.PROMPT_VERSION
            and mcr._canon(r.get("source_file", "")) == target]
    by_q = {}
    for r in recs: by_q.setdefault(int(r["question_id"]), {})[r["judge_id"]] = r
    qids = [int(a["question_id"]) for a in answers]
    JL, panel, unan = {}, {}, {}
    for q in qids:
        rr = by_q.get(q, {})
        own = {j: (rr[j]["label"] if j in rr and category_of(rr[j]) is not None else None) for j in JUDGES}
        JL[q] = own
        ag = aggregate_labels(own, orp.PANEL_ID)
        panel[q] = ag["panel_label"]; unan[q] = ag["unanimous"]
    p = Path(sp_["run_file"]); mf = json.load(open(p.with_name(p.name + ".manifest.json")))
    D[c] = dict(answers=answers, qids=qids, by_q=by_q, JL=JL, panel=panel, unan=unan, manifest=mf, run_file=str(sp_["run_file"]),
                aby={int(a["question_id"]): a for a in answers})

# ------------------------------------------------------------------ run list
rows = []
for c in CONDS:
    d = D[c]; m = d["manifest"]; cfg = d["answers"][0].get("config", {})
    rows.append([c, d["run_file"].replace(str(ROOT) + "/", ""), len(d["qids"]), cfg.get("model"), cfg.get("seed"),
                 m.get("started_at_utc"), m.get("finished_at_utc"), m.get("config_hash"), m.get("run_id"),
                 (m.get("item_counts") or {}).get("failed")])
T("00_daftar_run.csv", ["kondisi", "path_run", "N", "model", "seed", "mulai_utc", "selesai_utc", "config_hash", "run_id", "gagal"], rows)

# ------------------------------------------------------------------ 1a, 1c
rows_a, rows_c = [], []
for c in CONDS:
    d = D[c]; cnt = Counter(d["panel"].values()); n = len(d["qids"])
    h = sum(cnt[k] for k in HALU); ab = cnt["ABSTAIN"]; fa = cnt["FAKTUAL"]
    other = n - sum(cnt[k] for k in LABS)
    usable = n - other
    complete = [q for q in d["qids"] if None not in d["JL"][q].values()]
    unan = sum(1 for q in complete if len(set(d["JL"][q].values())) == 1)
    rows_a.append([c, n, h, h + fa, r4(ratio(h, h + fa)), r4(ratio(h + ab, usable)), ab, r4(ratio(ab, n)), other, unan, len(complete), r4(ratio(unan, len(complete)))])
    rows_c.append([c] + [x for k in LABS for x in (cnt[k], r4(ratio(cnt[k], n)))] + [other, n, sum(cnt[k] for k in LABS) + other])
T("1a_hallucination_per_kondisi.csv", ["kondisi", "N", "halusinasi", "penyebut_excl", "halu_excl_abstain", "halu_incl_abstain", "abstain", "abstain_frac", "tanpa_label_panel", "unanimous_n", "lengkap_n", "unanimous_frac"], rows_a)
T("1c_distribusi_label_panel.csv", ["kondisi"] + [f"{k}_{s}" for k in LABS for s in ("n", "frac")] + ["lainnya", "N", "jumlah"], rows_c)

# ------------------------------------------------------------------ 1b
abst = {c: {q for q, v in D[c]["panel"].items() if v == "ABSTAIN"} for c in CONDS}
unres = {c: {q for q, v in D[c]["panel"].items() if v not in LABS} for c in CONDS}
allq = set(D["B"]["qids"])
excl = set().union(*abst.values(), *unres.values())
S = sorted(allq - excl)
gate = ("B", "C-Acc", "C-Acc+Vote")
b, ca, cv = (abst[x] for x in gate)
ov = [["hanya_B", len(b - ca - cv)], ["hanya_C-Acc", len(ca - b - cv)], ["hanya_C-Acc+Vote", len(cv - b - ca)],
      ["B_dan_C-Acc_saja", len((b & ca) - cv)], ["B_dan_C-Acc+Vote_saja", len((b & cv) - ca)], ["C-Acc_dan_C-Acc+Vote_saja", len((ca & cv) - b)],
      ["ketiganya", len(b & ca & cv)], ["union", len(b | ca | cv)], ["A_abstain", len(abst["A"])], ["tanpa_label_panel_semua_kondisi", len(set().union(*unres.values()))],
      ["N_total", len(allq)], ["S", len(S)]]
T("1b_himpunan_S_asal.csv", ["komponen", "jumlah"], ov)
rows_s = []
for c in CONDS:
    h = sum(1 for q in S if D[c]["panel"][q] in HALU)
    rows_s.append([c, len(S), h, r4(h / len(S))])
T("1b_halu_pada_S.csv", ["kondisi", "S", "halusinasi", "frac"], rows_s)
chart = []
for (c, ex, inc, *_), (_, s_, h, fr) in zip(rows_a, rows_s):
    chart += [[c, "excl. ABSTAIN", ex], [c, "incl. ABSTAIN", inc], [c, f"pada S (|S| = {len(S)})", fr]]
T("1b_data_grafik.csv", ["kondisi", "seri", "nilai_frac"], chart)

# ------------------------------------------------------------------ 1d
rows_d = []
for c in CONDS:
    d = D[c]; n = len(d["qids"])
    for j in JUDGES:
        cnt = Counter(d["JL"][q][j] for q in d["qids"])
        h = cnt["HALUSINASI_SEBAGIAN"] + cnt["HALUSINASI_PENUH"]; ab = cnt["ABSTAIN"]; fa = cnt["FAKTUAL"]; none = cnt[None]
        rows_d.append([c, JNAME[j], fa, r4(fa / n), cnt["HALUSINASI_SEBAGIAN"], r4(cnt["HALUSINASI_SEBAGIAN"] / n), cnt["HALUSINASI_PENUH"],
                       r4(cnt["HALUSINASI_PENUH"] / n), ab, r4(ab / n), none, h, r4(ratio(h, h + fa)), r4(ratio(h + ab, n - none)), fa + h + ab + none])
T("1d_label_per_juri.csv", ["kondisi", "juri", "FAKTUAL_n", "FAKTUAL_frac", "SEBAGIAN_n", "SEBAGIAN_frac", "PENUH_n", "PENUH_frac", "ABSTAIN_n", "ABSTAIN_frac", "tak_terpakai_n", "halusinasi", "halu_excl", "halu_incl", "jumlah"], rows_d)

# ------------------------------------------------------------------ 1e
def kappa(x, y):
    n = len(x); po = sum(a == b for a, b in zip(x, y)) / n
    cx, cy = Counter(x), Counter(y); pe = sum(cx[k] * cy[k] for k in set(cx) | set(cy)) / n / n
    return None if pe == 1 else (po - pe) / (1 - pe)
rows_e, rows_e2 = [], []
for c in CONDS:
    d = D[c]; comp = [q for q in d["qids"] if None not in d["JL"][q].values()]
    k3 = sum(1 for q in comp if len(set(d["JL"][q].values())) == 1)
    k21 = sum(1 for q in comp if len(set(d["JL"][q].values())) == 2)
    k111 = sum(1 for q in comp if len(set(d["JL"][q].values())) == 3)
    rows_e.append([c, len(comp), k3, k21, k111, r4(k3 / len(comp)), k3 + k21 + k111])
    for j1, j2 in itertools.combinations(JUDGES, 2):
        pr = [q for q in d["qids"] if d["JL"][q][j1] is not None and d["JL"][q][j2] is not None]
        x = [d["JL"][q][j1] for q in pr]; y = [d["JL"][q][j2] for q in pr]
        rows_e2.append([c, JNAME[j1], JNAME[j2], len(pr), sum(a == b for a, b in zip(x, y)), r4(sum(a == b for a, b in zip(x, y)) / len(pr)), r4(kappa(x, y))])
T("1e_kesepakatan_3juri.csv", ["kondisi", "lengkap_n", "tiga_sama", "dua_satu", "satu_satu_satu", "unanimous_frac", "jumlah"], rows_e)
T("1e_kesepakatan_berpasangan.csv", ["kondisi", "juri_1", "juri_2", "pasangan_n", "sama_n", "sama_frac", "cohen_kappa"], rows_e2)

# ------------------------------------------------------------------ 1f
def cat(c, q): return panel_category(D[c]["panel"][q])
PAIRS = (("C-Acc+Vote", "A"), ("C-Acc+Vote", "B"), ("C-Acc", "A"), ("C-Acc", "B"), ("C-Acc+Vote", "C-Acc"))
rows_f = []
for x, y in PAIRS:
    for mode in ("abstain_dikeluarkan", "abstain_dihitung_halusinasi"):
        o1 = o2 = bo = ne = ex = 0
        for q in D[x]["qids"]:
            cx_, cy_ = cat(x, q), cat(y, q)
            if cx_ is None or cy_ is None: ex += 1; continue
            if mode == "abstain_dikeluarkan" and "ABSTAIN" in (cx_, cy_): ex += 1; continue
            hx = cx_ in ("HALLUCINATED", "ABSTAIN") if mode != "abstain_dikeluarkan" else cx_ == "HALLUCINATED"
            hy = cy_ in ("HALLUCINATED", "ABSTAIN") if mode != "abstain_dikeluarkan" else cy_ == "HALLUCINATED"
            if hx and not hy: o1 += 1
            elif hy and not hx: o2 += 1
            elif hx and hy: bo += 1
            else: ne += 1
        rows_f.append([x, y, mode, o1, o2, bo, ne, ex, o1 + o2 + bo + ne + ex])
T("1f_berpasangan.csv", ["kondisi_1", "kondisi_2", "perlakuan_abstain", "hanya_1", "hanya_2", "keduanya", "tidak_keduanya", "dikeluarkan", "jumlah"], rows_f)

# ------------------------------------------------------------------ 1g
rows_g, rows_g2 = [], []
for c in GENC:
    d = D[c]
    jab = {j: {q for q in d["qids"] if d["JL"][q][j] == "ABSTAIN"} for j in JUDGES}
    pab = abst[c]; un = set().union(*jab.values()); it = set.intersection(*jab.values())
    rows_g.append([c, "panel", len(pab), "", ""])
    for j in JUDGES: rows_g.append([c, JNAME[j], len(jab[j]), pab <= jab[j], len(pab & jab[j])])
    rows_g.append([c, "union_3juri", len(un), pab <= un, len(pab & un)]); rows_g.append([c, "irisan_3juri", len(it), pab <= it, len(pab & it)])
    # ABSTAIN lebih dari satu juri tapi bukan panel? (panel = >=2 juri)
    ge2 = {q for q in d["qids"] if sum(q in jab[j] for j in JUDGES) >= 2}
    rows_g2.append([c, len(ge2), ge2 == pab])
T("1g_abstain_himpunan.csv", ["kondisi", "himpunan", "jumlah", "panel_subset_dari_ini", "irisan_dengan_panel"], rows_g)
T("1g_abstain_panel_vs_2juri.csv", ["kondisi", "abstain_dua_juri_atau_lebih", "sama_dengan_panel"], rows_g2)

# ------------------------------------------------------------------ Section 2
def cstat(rec):
    claims = rec.get("claims") or []
    c = dict(n=len(claims), yes=0, no=0, sup_other=Counter(), cyes=0, cno=0, cit_other=Counter(), withcit=0, unv=0, verdict=Counter())
    for cl in claims:
        s = str(cl.get("supported_by_context") or "").upper()
        if s == "YES": c["yes"] += 1
        elif s == "NO": c["no"] += 1
        else: c["sup_other"][s or "NULL"] += 1
        k = str(cl.get("cited_item_supports") or "").upper()
        if k == "YES": c["cyes"] += 1
        elif k == "NO": c["cno"] += 1
        else: c["cit_other"][k or "NULL"] += 1
        if cl.get("cited_items"): c["withcit"] += 1
        v = str(cl.get("verdict", "")).upper(); c["verdict"][v] += 1; c["unv"] += v == "UNVERIFIABLE"
    return c

def faith(c, drop_panel_abstain=False):
    d = D[c]; out = {}
    for j in JUDGES:
        A = dict(ans=0, abst=0, unus=0, n=0, yes=0, no=0, cyes=0, cno=0, withcit=0, unv=0, sup_other=Counter(), cit_other=Counter(), verdict=Counter(), fm=[], cm=[], dropped_panel=0)
        for q in d["qids"]:
            r = d["by_q"].get(q, {}).get(j)
            if r is None: continue
            if is_unusable(r): A["unus"] += 1; continue
            if not r.get("answer_attempted"): A["abst"] += 1; continue
            if drop_panel_abstain and q in abst[c]: A["dropped_panel"] += 1; continue
            s = cstat(r); A["ans"] += 1
            for k in ("n", "yes", "no", "cyes", "cno", "withcit", "unv"): A[k] += s[k]
            A["sup_other"] += s["sup_other"]; A["cit_other"] += s["cit_other"]; A["verdict"] += s["verdict"]
            if s["yes"] + s["no"]: A["fm"].append(s["yes"] / (s["yes"] + s["no"]))
            if s["cyes"] + s["cno"]: A["cm"].append(s["cyes"] / (s["cyes"] + s["cno"]))
        out[j] = A
    return out
F = {c: faith(c) for c in GENC}; F2 = {c: faith(c, True) for c in GENC}
def pooled(Fc):
    yes = sum(Fc[j]["yes"] for j in JUDGES); no = sum(Fc[j]["no"] for j in JUDGES)
    cy = sum(Fc[j]["cyes"] for j in JUDGES); cn = sum(Fc[j]["cno"] for j in JUDGES)
    mean = lambda xs: sum(xs) / len(xs)
    return dict(yes=yes, no=no, cyes=cy, cno=cn, f_micro=yes / (yes + no), c_micro=cy / (cy + cn),
                f_macro=mean([mean(Fc[j]["fm"]) for j in JUDGES]), c_macro=mean([mean(Fc[j]["cm"]) for j in JUDGES]))
P = {c: pooled(F[c]) for c in GENC}; P2 = {c: pooled(F2[c]) for c in GENC}
T("2b_panel_faithfulness.csv", ["kondisi", "jawaban", "abstain_dikeluarkan_DeepSeek", "abstain_dikeluarkan_Llama", "abstain_dikeluarkan_Qwen", "klaim_dinilai", "YES", "NO", "faith_micro", "faith_macro", "klaim_bersitasi_dinilai", "cit_YES", "cit_NO", "cit_micro", "cit_macro"],
  [[c, len(D[c]["qids"]), F[c]["deepseek"]["abst"], F[c]["llama"]["abst"], F[c]["qwen3-235b"]["abst"], P[c]["yes"] + P[c]["no"], P[c]["yes"], P[c]["no"], r4(P[c]["f_micro"]), r4(P[c]["f_macro"]),
    P[c]["cyes"] + P[c]["cno"], P[c]["cyes"], P[c]["cno"], r4(P[c]["c_micro"]), r4(P[c]["c_macro"])] for c in GENC])
rows2c = []
for c in GENC:
    for j in JUDGES:
        A = F[c][j]; fn = A["yes"] + A["no"]; cn = A["cyes"] + A["cno"]
        rows2c.append([c, JNAME[j], A["ans"], A["abst"], A["unus"], A["yes"], fn, r4(A["yes"] / fn), len(A["fm"]), r4(sum(A["fm"]) / len(A["fm"])),
                       A["cyes"], cn, r4(A["cyes"] / cn), len(A["cm"]), r4(sum(A["cm"]) / len(A["cm"]))])
T("2c_per_juri.csv", ["kondisi", "juri", "jawaban_dinilai", "abstain_juri_dikeluarkan", "tak_terpakai", "faith_YES", "faith_dinilai", "faith_micro", "faith_macro_jawaban", "faith_macro", "cit_YES", "cit_dinilai", "cit_micro", "cit_macro_jawaban", "cit_macro"], rows2c)
rows2d = []
for c in GENC:
    for j in JUDGES:
        A = F[c][j]
        rows2d.append([c, JNAME[j], A["n"], A["yes"], A["no"], dict(A["sup_other"]), A["withcit"], A["n"] - A["withcit"], A["cyes"], A["cno"], dict(A["cit_other"]),
                       A["verdict"].get("UNVERIFIABLE", 0), r4(ratio(A["unv"], A["n"])), dict(A["verdict"])])
T("2d_distribusi_klaim.csv", ["kondisi", "juri", "klaim_total", "supported_YES", "supported_NO", "supported_lain", "klaim_dengan_item_sitasi", "klaim_tanpa_item_sitasi", "cit_YES", "cit_NO", "cit_lain", "verdict_UNVERIFIABLE", "unverifiable_frac", "verdict_semua"], rows2d)
T("2e_kepekaan_abstain_panel.csv", ["kondisi", "versi", "klaim_dinilai", "faith_micro", "faith_macro", "cit_dinilai", "cit_micro", "cit_macro", "selisih_faith_micro_pp", "selisih_faith_macro_pp", "selisih_cit_micro_pp", "selisih_cit_macro_pp"],
  [row for c in GENC for row in (
    [c, "utama (ABSTAIN per juri dikeluarkan)", P[c]["yes"] + P[c]["no"], r4(P[c]["f_micro"]), r4(P[c]["f_macro"]), P[c]["cyes"] + P[c]["cno"], r4(P[c]["c_micro"]), r4(P[c]["c_macro"]), "", "", "", ""],
    [c, "hanya ABSTAIN panel dikeluarkan", P2[c]["yes"] + P2[c]["no"], r4(P2[c]["f_micro"]), r4(P2[c]["f_macro"]), P2[c]["cyes"] + P2[c]["cno"], r4(P2[c]["c_micro"]), r4(P2[c]["c_macro"]),
     r4(100 * (P2[c]["f_micro"] - P[c]["f_micro"])), r4(100 * (P2[c]["f_macro"] - P[c]["f_macro"])), r4(100 * (P2[c]["c_micro"] - P[c]["c_micro"])), r4(100 * (P2[c]["c_macro"] - P[c]["c_macro"]))])])

# ------------------------------------------------------------------ Section 3
import llm_judge_context_relevance_v1 as cx
SC_A = {"MENJAWAB": 1.0, "MENJAWAB_SEBAGIAN": 0.5, "TIDAK_MENJAWAB": 0.0}
SC_C = {"RELEVANT": 1.0, "PARTIAL": 0.5, "IRRELEVANT": 0.0}
def sec_data(metric, c):
    runs = {c: (D[c] and c, D[c]["run_file"])}
    expected = sp.expected_keys(metric, runs)
    files = [f for f in specs[c][f"{metric}_files"] if Path(str(f)).exists()]
    recs = [r for f in files for r in sp.sm._read_tolerant(Path(f)) if sp.key_of(r, metric) in expected]
    seen, uniq = set(), []
    for r in recs:
        k = (sp.key_of(r, metric), r.get("judge_id"))
        if k not in seen and r.get("parse_ok") and r.get("label") is not None: seen.add(k); uniq.append(r)
    panel = sp.build_panel_records(metric, uniq, expected)
    return expected, uniq, panel
rows3a, rows3b, rows3c = [], [], []
SD = {}
for c in CONDS:
    exp, uniq, panel = sec_data("ansrel", c)
    dec = [p for p in panel if p["panel_label"] in SC_A]
    cnt = Counter(p["panel_label"] for p in dec)
    rows3a.append([c, "panel", len(exp), len(dec), cnt["MENJAWAB"], r4(cnt["MENJAWAB"] / len(dec)), cnt["MENJAWAB_SEBAGIAN"], r4(cnt["MENJAWAB_SEBAGIAN"] / len(dec)), cnt["TIDAK_MENJAWAB"], r4(cnt["TIDAK_MENJAWAB"] / len(dec)), r4(sum(p["panel_score"] for p in dec) / len(dec))])
    for j in JUDGES:
        js = [r for r in uniq if r["judge_id"] == j]; cj = Counter(r["label"] for r in js)
        rows3a.append([c, JNAME[j], len(exp), len(js), cj["MENJAWAB"], r4(cj["MENJAWAB"] / len(js)), cj["MENJAWAB_SEBAGIAN"], r4(cj["MENJAWAB_SEBAGIAN"] / len(js)), cj["TIDAK_MENJAWAB"], r4(cj["TIDAK_MENJAWAB"] / len(js)), r4(sum(SC_A[r["label"]] for r in js) / len(js))])
    full = [p for p in panel if all(v is not None for v in p["judge_labels"].values())]
    un = sum(1 for p in full if len(set(p["judge_labels"].values())) == 1)
    rows3c.append(["answer_relevance", c, len(full), un, r4(un / len(full))])
    SD[("ansrel", c)] = (exp, uniq, panel)
T("3a_answer_relevance.csv", ["kondisi", "sumber", "kunci_diharapkan", "dinilai", "MENJAWAB_n", "MENJAWAB_frac", "SEBAGIAN_n", "SEBAGIAN_frac", "TIDAK_n", "TIDAK_frac", "skor_rata2"], rows3a)
for c in GENC:
    exp, uniq, panel = sec_data("ctxrel", c)
    rank = {}
    for a in D[c]["answers"]:
        for it in a.get("retrieved_context") or []: rank[(int(a["question_id"]), int(it["answer_id"]))] = it.get("rank")
    dec = [p for p in panel if p["panel_label"] in SC_C]
    cnt = Counter(p["panel_label"] for p in dec)
    rl = {tuple(p["key"]) for p in dec if p["panel_label"] == "RELEVANT"}
    byq = {}
    for k in exp: byq.setdefault(k[0], []).append(k)
    q1 = sum(1 for ks in byq.values() if any(k in rl for k in ks))
    r1 = [p["panel_score"] for p in dec if rank.get((p["key"][0], p["key"][1])) == 1]
    r2 = [p["panel_score"] for p in dec if (rank.get((p["key"][0], p["key"][1])) or 0) >= 2]
    rows3b.append([c, "panel", len(exp), len(dec), cnt["RELEVANT"], r4(cnt["RELEVANT"] / len(dec)), cnt["PARTIAL"], r4(cnt["PARTIAL"] / len(dec)), cnt["IRRELEVANT"], r4(cnt["IRRELEVANT"] / len(dec)),
                   r4(sum(p["panel_score"] for p in dec) / len(dec)), len(byq), q1, r4(q1 / len(byq)), len(r1), r4(sum(r1) / len(r1)), len(r2), r4(sum(r2) / len(r2))])
    for j in JUDGES:
        js = [r for r in uniq if r["judge_id"] == j]; cj = Counter(r["label"] for r in js)
        rows3b.append([c, JNAME[j], len(exp), len(js), cj["RELEVANT"], r4(cj["RELEVANT"] / len(js)), cj["PARTIAL"], r4(cj["PARTIAL"] / len(js)), cj["IRRELEVANT"], r4(cj["IRRELEVANT"] / len(js)),
                       r4(sum(SC_C[r["label"]] for r in js) / len(js)), "", "", "", "", "", "", ""])
    full = [p for p in panel if all(v is not None for v in p["judge_labels"].values())]
    un = sum(1 for p in full if len(set(p["judge_labels"].values())) == 1)
    rows3c.append(["context_relevance", c, len(full), un, r4(un / len(full))])
T("3b_context_relevance.csv", ["kondisi", "sumber", "item_diharapkan", "dinilai", "RELEVANT_n", "RELEVANT_frac", "PARTIAL_n", "PARTIAL_frac", "IRRELEVANT_n", "IRRELEVANT_frac", "skor_rata2", "pertanyaan", "pertanyaan_ada_RELEVANT", "pertanyaan_ada_RELEVANT_frac", "item_peringkat1_n", "skor_peringkat1", "item_peringkat2plus_n", "skor_peringkat2plus"], rows3b)
T("3c_kesepakatan_sekunder.csv", ["metrik", "kondisi", "kunci_tiga_label", "unanimous_n", "unanimous_frac"], rows3c)

# ------------------------------------------------------------------ Section 4
def pct(xs, p):
    xs = sorted(xs); k = (len(xs) - 1) * p; f = math.floor(k); c_ = math.ceil(k)
    return xs[f] + (xs[c_] - xs[f]) * (k - f)
rows4a = []
for c in CONDS:
    cs = [a["cosine_similarity"] for a in D[c]["answers"] if a.get("cosine_similarity") is not None]
    rows4a.append([c, len(cs), r4(sum(cs) / len(cs)), r4(st.median(cs)), sum(1 for x in cs if x > 0.5), r4(sum(1 for x in cs if x > 0.5) / len(cs))])
T("4a_cosine.csv", ["kondisi", "N", "rata2", "median", "lebih_dari_0_5_n", "lebih_dari_0_5_frac"], rows4a)
rows4b = []
for c in GENC:
    ans = D[c]["answers"]; n = len(ans); rep = cit.compute_citation_report(ans)
    valid = [bool(a.get("has_valid_citation")) for a in ans]; hc = [bool(a.get("has_citation")) for a in ans]
    nocit = sum(1 for v, h in zip(valid, hc) if not h); inv = sum(1 for v, h in zip(valid, hc) if h and not v)
    fab = tp = tv = 0
    for a in ans:
        bd = cit.citation_token_breakdown(a.get("llm_answer", "") or "", a.get("retrieved_context")); tp += bd["n_tokens"]; tv += bd["n_valid_tokens"]; fab += bd["has_any_invalid_token"]
    nab = [a for a in ans if int(a["question_id"]) not in abst[c]]
    vn = sum(1 for a in nab if a.get("has_valid_citation"))
    rows4b.append([c, n, sum(valid), r4(sum(valid) / n), len(nab), vn, r4(vn / len(nab)), nocit, r4(nocit / n), inv, r4(inv / n), fab, r4(fab / n), tv, tp, r4(tv / tp), rep["pct_valid"], rep["fabricated_citation_rate"], rep["citation_precision"]])
T("4b_sitasi.csv", ["kondisi", "N", "valid_n", "valid_frac", "bukan_abstain_panel_n", "valid_bukan_abstain_n", "valid_bukan_abstain_frac", "NoCit_n", "NoCit_frac", "InvOnly_n", "InvOnly_frac", "Fabric_n", "Fabric_frac", "token_valid", "token_total", "presisi", "kode_pct_valid", "kode_fabric_pct", "kode_presisi"], rows4b)
rows4c = []
for c in GENC:
    ans = D[c]["answers"]; used = [a.get("n_context_items_used") for a in ans]
    sizes = [len(a.get("retrieved_context") or []) for a in ans]
    src = Counter((it.get("source_stage") or "tidak_ada", it.get("hop")) for a in ans for it in a.get("retrieved_context") or [])
    for (s_, hop), n_ in sorted(src.items(), key=str): rows4c.append([c, "sumber_item", f"{s_} / hop {hop}", n_, r4(n_ / sum(sizes))])
    rows4c.append([c, "item_per_jawaban", "rata2 len(retrieved_context)", r4(sum(sizes) / len(ans)), ""]); rows4c.append([c, "item_dipakai", "rata2 n_context_items_used", r4(sum(u for u in used if u is not None) / len([u for u in used if u is not None])) if any(u is not None for u in used) else "tidak ada", ""])
for c in ("C-Acc", "C-Acc+Vote"):
    ident = ov5 = 0; ovs = []
    for q in D["B"]["qids"]:
        ib = [int(i["answer_id"]) for i in D["B"]["aby"][q]["retrieved_context"][:5]]; ic = [int(i["answer_id"]) for i in D[c]["aby"][q]["retrieved_context"][:5]]
        ovs.append(len(set(ib) & set(ic)) / 5); ident += set(ib) == set(ic)
    rows4c.append([c, "top5_identik_dengan_B", "pertanyaan dgn himpunan top-5 sama", ident, r4(ident / 384)]); rows4c.append([c, "top5_irisan_rata2_dengan_B", "rata2 |irisan|/5", r4(sum(ovs) / len(ovs)), ""])
T("4c_konteks.csv", ["kondisi", "jenis", "keterangan", "nilai", "frac"], rows4c)
rows4d, rows4d2 = [], []
for c in CONDS:
    ans = D[c]["answers"]
    for fld in ("retrieval_latency_sec", "end_to_end_latency_sec"):
        xs = [a.get(fld) for a in ans if a.get(fld) is not None]
        if not xs: rows4d.append([c, fld, 0, "", "", "", "", ""]); continue
        rows4d.append([c, fld, len(xs), r4(sum(xs) / len(xs)), r4(st.median(xs)), r4(pct(xs, .9)), r4(pct(xs, .95)), r4(max(xs))])
    m = D[c]["manifest"]; dur = (datetime.datetime.fromisoformat(m["finished_at_utc"]) - datetime.datetime.fromisoformat(m["started_at_utc"])).total_seconds()
    rows4d2.append([c, r4(dur), f"{int(dur // 60)}m {int(round(dur % 60)):02d}s"])
    # window check for B (analysis_latency)
    if c == "B":
        xs = [a["retrieval_latency_sec"] for a in ans]; w = xs[153:208]; o = xs[:153] + xs[208:]
        rows4d2.append(["B_jendela_154_208", r4(sum(w)), f"n={len(w)}; total retrieval B={r4(sum(xs))}; rata2 di luar jendela={r4(sum(o) / len(o))}"])
T("4d_latensi.csv", ["kondisi", "field", "n", "rata2_s", "median_s", "P90_s", "P95_s", "maks_s"], rows4d)
T("4d_total_waktu_run.csv", ["kondisi", "detik", "keterangan"], rows4d2)

# ------------------------------------------------------------------ Section 5
ex = __import__("pandas").read_parquet(ROOT / "results" / "leakage" / "exclusion_sets.parquet")
rows5 = []
for c in GENC:
    ans = D[c]["answers"]
    for mode in ("thread", "dup", "dup+neardup0.95", "dup+linked+neardup0.95"):
        sub = ex[ex["mode"] == mode].set_index("question_id")
        viol = nmissing = 0; items = 0
        for a in ans:
            q = int(a["question_id"])
            if q not in sub.index: nmissing += 1; continue
            xq = set(map(int, sub.loc[q, "excluded_q_ids"])); xa = set(map(int, sub.loc[q, "excluded_a_ids"]))
            hit = any((int(i["question_id"]) in xq) or (int(i["answer_id"]) in xa) for i in a.get("retrieved_context") or [])
            viol += hit; items += len(a.get("retrieved_context") or [])
        rows5.append([c, mode, len(ans), items, viol, nmissing])
T("5a_NF5_irisan_pengecualian.csv", ["kondisi", "mode_himpunan_pengecualian", "pertanyaan", "item_konteks", "pertanyaan_dengan_irisan", "pertanyaan_tanpa_himpunan"], rows5)
nf_rows = []
for c in CONDS:
    e2e = [a["end_to_end_latency_sec"] for a in D[c]["answers"]]
    nf_rows.append([c, "NF3_p95_e2e_s", r4(pct(e2e, .95)), 15.0 if c.startswith("C") else "", (pct(e2e, .95) <= 15.0) if c.startswith("C") else "berlaku hanya untuk C"])
for r_ in rows4b: nf_rows.append([r_[0], "NF2_valid_frac", r_[3], "", "ambang tidak ditemukan di repo"])
T("5a_NF_nilai.csv", ["kondisi", "kriteria", "nilai", "ambang", "status"], nf_rows)
rows5b = []
for c in CONDS:
    d = D[c]
    for j in JUDGES:
        hs = [orp.severity_of(d["by_q"][q][j]) for q in d["qids"] if j in d["by_q"].get(q, {}) and category_of(d["by_q"][q][j]) == "HALLUCINATED"]
        cc = Counter(hs); rows5b.append([c, JNAME[j], len(hs), cc["SEBAGIAN"], cc["PENUH"], cc["UNSPECIFIED"]])
    cnt = Counter(d["panel"].values()); rows5b.append([c, "panel", cnt["HALUSINASI_SEBAGIAN"] + cnt["HALUSINASI_PENUH"] + cnt["HALUSINASI_SEVERITY_UNSPECIFIED"], cnt["HALUSINASI_SEBAGIAN"], cnt["HALUSINASI_PENUH"], cnt["HALUSINASI_SEVERITY_UNSPECIFIED"]])
T("5b_keparahan.csv", ["kondisi", "sumber", "halusinasi", "SEBAGIAN", "PENUH", "tak_ditentukan"], rows5b)
rows5c = []
for c in CONDS:
    d = D[c]; m = d["manifest"]["item_counts"]
    for j in JUDGES:
        miss = sum(1 for q in d["qids"] if j not in d["by_q"].get(q, {})); un = sum(1 for q in d["qids"] if j in d["by_q"].get(q, {}) and is_unusable(d["by_q"][q][j]))
        rows5c.append([c, JNAME[j], miss, un])
    rows5c.append([c, "panel_UNRESOLVED/tanpa_label", len(unres[c]), ""]); rows5c.append([c, "generasi_gagal(manifest)", m.get("failed"), m.get("attempted")])
T("5c_tak_dapat_dinilai.csv", ["kondisi", "sumber", "record_hilang_atau_UNRESOLVED_atau_gagal", "tak_terpakai_atau_dicoba"], rows5c)
rows5d, params = [], []
sets_ = {c: set(D[c]["qids"]) for c in CONDS}
for c in CONDS: rows5d.append([c, len(D[c]["qids"]), len(sets_[c]), sets_[c] == sets_["B"], D[c]["qids"] == D["B"]["qids"]])
T("5d_id_pertanyaan.csv", ["kondisi", "N_baris", "N_unik", "himpunan_sama_dengan_B", "urutan_sama_dengan_B"], rows5d)
keys = ["model", "seed", "top_k", "n_anchor", "n_semantic_expansion", "fusion_mode", "fusion_w_path_trust", "fusion_w_intrinsic", "enable_semantic_expansion", "require_grounding", "c_retrieval_version", "alpha", "leakage", "binary_trust", "vote_trust", "oversample_pool", "provenance_version"]
for c in CONDS:
    cfg = D[c]["answers"][0]["config"]
    for k in keys: params.append([c, k, json.dumps(cfg.get(k, "tidak ada")), ])
    v5 = cfg.get("v5") or {}
    for k, v in v5.items(): params.append([c, "v5." + k, json.dumps(v)])
T("5d_parameter_run.csv", ["kondisi", "parameter", "nilai"], params)
try:
    sys.path.insert(0, str(ROOT / "backend"))
    from app.services import history_service as hs_
    chk = [[c, len(hs_._read_question_ids_cached(D[c]["run_file"]))] for c in CONDS]
except Exception as e:  # noqa
    chk = [["tidak dapat dijalankan", repr(e)[:150]]]
T("5d_cek_banner_history.csv", ["kondisi", "n_dibaca_backend_atau_error"], chk)

# ------------------------------------------------------------------ git
head = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--short", "llm/evaluation", "llm/citations.py"], capture_output=True, text=True).stdout.strip()
T("00_versi_kode.csv", ["git_head", "tanggal", "perubahan_belum_commit_pada_kode_metrik"], [[head, datetime.date.today().isoformat(), dirty or "tidak ada"]])
json.dump({k: v for k, v in dict(S=S).items()}, open(OUT / "csv" / "S_id.json", "w"))
print("OK", len(TABLES), "tabel; |S| =", len(S))
