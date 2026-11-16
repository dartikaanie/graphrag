"""Audit latensi A, B, C-Acc, C-Acc+Vote. Read-only terhadap data; menulis hanya ke folder ini.

Jalankan dari root repositori:
    ~/.pyenv/versions/3.10.9/bin/python analysis_latency/analisis_latensi.py
Tidak memanggil LLM / panel juri / Neo4j.
"""
import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats as sps

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent

FILES = {
    "A": "llm/a_pure_llm/results/condition_a_openai_gpt-4o-mini_n384_seed42_v3_24bf2a629b.jsonl",
    "B": "llm/b_rag/results/condition_b_openai_gpt-4o-mini_n384_seed42_grounded_v3_4313f6c578.jsonl",
    "C-Acc": "llm/c_graphrag/results/ablation_cv2_binarytrust_test/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_binarytrust_v3_7048606315.jsonl",
    "C-Acc+Vote": "llm/c_graphrag/results/main_cells/cacc_vote/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_votetrust_v3_b71a886f71.jsonl",
}
LOGS = {
    "A": "llm/a_pure_llm/logs/20261026T081620Z_openai_gpt-4o-mini.log",
    "B": "llm/b_rag/logs/20261026T090807Z_openai_gpt-4o-mini.log",
    "C-Acc": "llm/c_graphrag/logs/20261104T030605Z_openai_gpt-4o-mini.log",
    "C-Acc+Vote": "llm/c_graphrag/logs/20261104T151323Z_openai_gpt-4o-mini.log",
}
HISTORY = {"A": "llm/a_pure_llm/logs/run_history.jsonl", "B": "llm/b_rag/logs/run_history.jsonl",
           "C-Acc": "llm/c_graphrag/logs/run_history.jsonl", "C-Acc+Vote": "llm/c_graphrag/logs/run_history.jsonl"}
HASH = {"A": "24bf2a629b", "B": "4313f6c578", "C-Acc": "7048606315", "C-Acc+Vote": "b71a886f71"}
COND = list(FILES)
COLOR = {"A": "#8a8a8a", "B": "#1f6fb5", "C-Acc": "#f2a65a", "C-Acc+Vote": "#c2500a"}

# Angka yang dilaporkan (detik; total waktu run dalam detik dari m/s)
REPORTED = {
    "retrieval": {"A": None, "B": 1.53, "C-Acc": 1.24, "C-Acc+Vote": 0.99},
    "end_to_end": {"A": 7.55, "B": 5.97, "C-Acc": 5.10, "C-Acc+Vote": 5.93},
    "total_run_sec": {"A": 51 * 60 + 16, "B": 42 * 60 + 15, "C-Acc": 36 * 60 + 1, "C-Acc+Vote": 41 * 60 + 4},
}
STAGES = [("retrieval", "retrieval_latency_sec"), ("generation", "generation_latency_sec"),
          ("end_to_end", "end_to_end_latency_sec")]

D = {k: pd.read_json(ROOT / p, lines=True, dtype=False) for k, p in FILES.items()}
for k, d in D.items():
    d["completion_tokens"] = d["usage_full"].map(lambda u: u.get("completion_tokens"))
    d["prompt_tokens"] = d["usage_full"].map(lambda u: u.get("prompt_tokens"))
    d["seq"] = np.arange(1, len(d) + 1)
    assert d["answer_started_at_utc"].is_monotonic_increasing
assert all((D["A"].question_id.values == D[k].question_id.values).all() for k in COND)


def fmt_hist():
    out = {}
    for k in COND:
        for line in open(ROOT / HISTORY[k]):
            r = json.loads(line)
            if r.get("config_hash") == HASH[k] and r.get("n_processed") == 384 and r.get("status") == "success" \
                    and (k != "C-Acc" or r.get("run_started_at", "").startswith("2026-11-04T03")) \
                    and (k != "C-Acc+Vote" or r.get("vote_trust")):
                out[k] = r
    return out


H = fmt_hist()
assert set(H) == set(COND)

# ---------------------------------------------------------------- 1. inventaris (angka pendukung)
inv_rows = []
for k in COND:
    d = D[k]
    log_text = (ROOT / LOGS[k]).read_text(errors="replace")
    inv_rows.append({
        "kondisi": k, "file_hasil": FILES[k], "baris": len(d),
        "baris_log": log_text.count("\n"), "baris_log_latency": log_text.count("[latency]"),
        "retrieval_null": int(d.retrieval_latency_sec.isna().sum()),
        "generation_null": int(d.generation_latency_sec.isna().sum()),
        "e2e_null": int(d.end_to_end_latency_sec.isna().sum()),
        "run_started_at": H[k]["run_started_at"], "duration_sec": H[k]["duration_sec"],
        "n_processed": H[k]["n_processed"], "status": H[k]["status"],
    })
pd.DataFrame(inv_rows).to_csv(OUT / "00_inventaris_angka.csv", index=False)

# ---------------------------------------------------------------- 2. rekonstruksi
LINE = re.compile(r"\[latency\] cond=[ABCD] Id=(\d+) retrieval_sec=(\S+) total_sec=(\S+)")
rec = []
for k in COND:
    d = D[k]
    first = pd.Timestamp(d.answer_started_at_utc.iloc[0])
    last = pd.Timestamp(d.answer_finished_at_utc.iloc[-1])
    span = (last - first).total_seconds()
    logs = {}
    for line in (ROOT / LOGS[k]).read_text(errors="replace").splitlines():
        m = LINE.search(line)
        if m:
            logs[int(m[1])] = (None if m[2] == "NA" else float(m[2]), float(m[3]))
    lg_e2e = np.array([logs[q][1] for q in d.question_id])
    lg_ret = [logs[q][0] for q in d.question_id]
    ret_match = True if k == "A" else bool(np.allclose(np.array(lg_ret, dtype=float), d.retrieval_latency_sec, atol=1e-3))
    items = [
        ("retrieval_mean_sec", d.retrieval_latency_sec.mean() if k != "A" else np.nan, REPORTED["retrieval"][k]),
        ("end_to_end_mean_sec (field end_to_end_latency_sec)", d.end_to_end_latency_sec.mean(), REPORTED["end_to_end"][k]),
        ("total_run_sec (duration_sec run_history)", H[k]["duration_sec"], REPORTED["total_run_sec"][k]),
    ]
    for name, val, rep in items:
        rec.append({"kondisi": k, "metrik": name, "hitung_ulang": val, "dilaporkan": rep,
                    "selisih_hitung_minus_lapor": (val - rep) if rep is not None and not np.isnan(val) else np.nan,
                    "n": len(d)})
    rec += [
        {"kondisi": k, "metrik": "pembanding: total_latency_sec mean (termasuk sitasi+cosine)", "hitung_ulang": d.total_latency_sec.mean(), "dilaporkan": np.nan, "selisih_hitung_minus_lapor": np.nan, "n": len(d)},
        {"kondisi": k, "metrik": "pembanding: generation_latency_sec mean", "hitung_ulang": d.generation_latency_sec.mean(), "dilaporkan": np.nan, "selisih_hitung_minus_lapor": np.nan, "n": len(d)},
        {"kondisi": k, "metrik": "pembanding: rentang timestamp (akhir jawaban terakhir - awal jawaban pertama), sec", "hitung_ulang": span, "dilaporkan": np.nan, "selisih_hitung_minus_lapor": np.nan, "n": len(d)},
        {"kondisi": k, "metrik": "pembanding: jumlah end_to_end_latency_sec, sec", "hitung_ulang": d.end_to_end_latency_sec.sum(), "dilaporkan": np.nan, "selisih_hitung_minus_lapor": np.nan, "n": len(d)},
        {"kondisi": k, "metrik": "pembanding: e2e mean dari baris [latency] di log (total_sec)", "hitung_ulang": lg_e2e.mean(), "dilaporkan": np.nan, "selisih_hitung_minus_lapor": np.nan, "n": len(d)},
        {"kondisi": k, "metrik": "pembanding: log == record (retrieval, atol 0,001)", "hitung_ulang": float(ret_match), "dilaporkan": np.nan, "selisih_hitung_minus_lapor": np.nan, "n": len(d)},
        {"kondisi": k, "metrik": "pembanding: log e2e == record e2e (atol 0,001)", "hitung_ulang": float(np.allclose(lg_e2e, d.end_to_end_latency_sec, atol=1e-3)), "dilaporkan": np.nan, "selisih_hitung_minus_lapor": np.nan, "n": len(d)},
    ]
pd.DataFrame(rec).to_csv(OUT / "01_rekonstruksi.csv", index=False)

# ---------------------------------------------------------------- 3. sebaran
def describe(x):
    x = np.asarray(x, dtype=float)
    q1, q3 = np.percentile(x, [25, 75])
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    med = np.median(x)
    return {"n": len(x), "mean": x.mean(), "median": med, "sd": x.std(ddof=1),
            "p90": np.percentile(x, 90), "p95": np.percentile(x, 95), "min": x.min(), "max": x.max(),
            "pencilan_total": int(((x < lo) | (x > hi)).sum()), "pencilan_atas": int((x > hi).sum()),
            "batas_atas_1.5IQR": hi, "rasio_mean_per_median": x.mean() / med,
            "trimmed_mean_5pct": sps.trim_mean(x, 0.05)}


rows = []
for k in COND:
    for st, col in STAGES:
        if k == "A" and st == "retrieval":
            continue
        rows.append({"kondisi": k, "tahap": st, **describe(D[k][col])})
sebaran = pd.DataFrame(rows)
sebaran.to_csv(OUT / "02_sebaran.csv", index=False)

# ---------------------------------------------------------------- 4. urutan / pemanasan
w_rows = []
for k in COND:
    for st, col in STAGES:
        if k == "A" and st == "retrieval":
            continue
        x = D[k][col].values
        w_rows.append({"kondisi": k, "tahap": st, "mean_20_pertama": x[:20].mean(), "mean_364_sisa": x[20:].mean(),
                       "median_20_pertama": np.median(x[:20]), "median_364_sisa": np.median(x[20:]),
                       "selisih_mean_20_minus_sisa": x[:20].mean() - x[20:].mean()})
pd.DataFrame(w_rows).to_csv(OUT / "03_pemanasan_20_pertama.csv", index=False)

blk = []
for k in COND:
    for st, col in STAGES:
        if k == "A" and st == "retrieval":
            continue
        x = D[k][col].values
        for b in range(6):
            blk.append({"kondisi": k, "tahap": st, "blok": f"{b*64+1}-{b*64+64}", "mean": x[b*64:(b+1)*64].mean(),
                        "median": np.median(x[b*64:(b+1)*64])})
pd.DataFrame(blk).to_csv(OUT / "03_blok_64_pertanyaan.csv", index=False)

# selisih retrieval tanpa 20 pertama + trimmed ordering
tr = []
pairs = [("B", "C-Acc"), ("B", "C-Acc+Vote"), ("C-Acc", "C-Acc+Vote")]
for a, b in pairs:
    for st, col in STAGES:
        xa, xb = D[a][col].values, D[b][col].values
        tr.append({"pasangan": f"{a} - {b}", "tahap": st,
                   "selisih_mean_semua": xa.mean() - xb.mean(),
                   "selisih_mean_tanpa_20_pertama": xa[20:].mean() - xb[20:].mean(),
                   "selisih_median_semua": np.median(xa) - np.median(xb),
                   "selisih_trimmed_5pct": sps.trim_mean(xa, .05) - sps.trim_mean(xb, .05)})
pd.DataFrame(tr).to_csv(OUT / "04_selisih_pasangan.csv", index=False)

# figure
fig, axes = plt.subplots(2, 1, figsize=(10, 8.2), sharex=True)
for ax, (st, col, ttl) in zip(axes, [("retrieval", "retrieval_latency_sec", "Latensi retrieval per pertanyaan (detik)"),
                                     ("end_to_end", "end_to_end_latency_sec", "Latensi end-to-end per pertanyaan (detik)")]):
    for k in COND:
        if k == "A" and st == "retrieval":
            continue
        s = D[k][col]
        ax.plot(D[k].seq, s, color=COLOR[k], alpha=0.18, lw=0.6)
        roll = s.rolling(20, min_periods=20).mean()
        ax.plot(D[k].seq, roll, color=COLOR[k], lw=2, label=f"{k} (rata-rata bergulir 20)")
    ax.set_title(ttl, loc="left", fontsize=11)
    ax.set_ylabel("detik")
    ax.axvline(20.5, color="#555", lw=0.8, ls=":")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#ddd", lw=0.6)
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")
axes[0].set_ylim(0, 6)
axes[1].set_ylim(0, 25)
axes[0].text(0.01, 0.93, "A tidak punya retrieval; garis tipis = nilai per pertanyaan, titik-titik di atas batas sumbu dipotong",
             transform=axes[0].transAxes, fontsize=8, color="#555", va="top")
axes[1].set_xlabel("urutan pertanyaan dalam run (1..384); garis titik-titik = batas 20 pertama")
fig.tight_layout()
fig.savefig(OUT / "03_urutan.png", dpi=160)

# ---------------------------------------------------------------- kronologi
allruns = []
for hp in ["llm/a_pure_llm", "llm/b_rag", "llm/c_graphrag", "llm/d_lightrag"]:
    for line in open(ROOT / hp / "logs/run_history.jsonl"):
        r = json.loads(line)
        if r.get("run_started_at") and r.get("duration_sec") is not None:
            s = pd.Timestamp(r["run_started_at"])
            allruns.append((s, s + pd.Timedelta(seconds=r["duration_sec"]), hp, r.get("condition"), r.get("config_hash"), r.get("n_processed"), r.get("run_id")))
kr = []
for k in COND:
    s = pd.Timestamp(H[k]["run_started_at"])
    e = s + pd.Timedelta(seconds=H[k]["duration_sec"])
    ov = [x for x in allruns if x[6] and x[0] < e and x[1] > s and x[6] != None and x[-1] != H[k]["run_id"]]
    kr.append({"kondisi": k, "run_started_at_utc": s.isoformat(), "run_selesai_utc_(mulai+duration_sec)": e.isoformat(),
               "duration_sec": H[k]["duration_sec"], "jumlah_run_lain_di_run_history_yang_tumpang_tindih": len(ov),
               "run_tumpang_tindih": "; ".join(f"{o[2].split('/')[-1]}:{o[4]}:n{o[5]}" for o in ov)})
kr = pd.DataFrame(kr)
kr["jeda_dari_run_sebelumnya_sec"] = [np.nan] + [
    (pd.Timestamp(kr.run_started_at_utc[i]) - pd.Timestamp(kr["run_selesai_utc_(mulai+duration_sec)"][i - 1])).total_seconds()
    for i in range(1, 4)]
kr.to_csv(OUT / "06_kronologi.csv", index=False)

# run C-family lain (n=384) sebagai pembanding kebisingan, retrieval saja
EXTRA = {
    "C-v2 (dc94ff58f6, 2026-10-31, tanpa binary trust)": "results/c_v2_posthoc_test/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_v3_dc94ff58f6.jsonl",
    "C-Acc retrieval-saja (7048606315, 2026-11-03 16:54)": "llm/c_graphrag/results/ablation_cv2_binarytrust_retrieval/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_binarytrust_v3_7048606315.jsonl",
    "C-Acc+filter diagnostik retrieval-saja (3a1de71feb, 2026-11-03 17:04)": "llm/c_graphrag/results/ablation_cv2_binarytrust_filter_diagnostic_retrieval/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_binarytrust-filter_v3_3a1de71feb.jsonl",
    "C-Acc dengan LLM (7048606315, 2026-11-04 03:06) = C-Acc utama": FILES["C-Acc"],
    "C-Acc+Vote dengan LLM (b71a886f71, 2026-11-04 15:13) = utama": FILES["C-Acc+Vote"],
}
ex = []
for name, p in EXTRA.items():
    d = pd.read_json(ROOT / p, lines=True, dtype=False)
    x = d.retrieval_latency_sec
    ex.append({"run": name, "n": len(d), "mean_retrieval_sec": x.mean(), "median_retrieval_sec": x.median(), "p95_retrieval_sec": x.quantile(.95),
               "file": p})
pd.DataFrame(ex).to_csv(OUT / "07_run_c_lain_retrieval.csv", index=False)

# ---------------------------------------------------------------- 5/6. generasi & token, kebisingan
g = []
for k in COND:
    d = D[k]
    r_p, p_p = sps.pearsonr(d.generation_latency_sec, d.completion_tokens)
    r_s, p_s = sps.spearmanr(d.generation_latency_sec, d.completion_tokens)
    sl, ic, *_ = sps.linregress(d.completion_tokens, d.generation_latency_sec)
    row = {"kondisi": k, "gen_mean_sec": d.generation_latency_sec.mean(), "gen_median_sec": d.generation_latency_sec.median(),
           "completion_tokens_mean": d.completion_tokens.mean(), "completion_tokens_median": d.completion_tokens.median(),
           "prompt_tokens_mean": d.prompt_tokens.mean(),
           "pearson_gen_vs_completion_tokens": r_p, "spearman_gen_vs_completion_tokens": r_s,
           "slope_sec_per_token": sl, "intercept_sec": ic,
           "sec_per_completion_token_(mean_gen/mean_tokens)": d.generation_latency_sec.mean() / d.completion_tokens.mean()}
    if k != "A":
        row["spearman_retrieval_vs_n_tokens_pertanyaan"] = sps.spearmanr(d.retrieval_latency_sec, d.n_tokens)[0]
        row["slope_retrieval_sec_per_100_n_tokens"] = sps.linregress(d.n_tokens, d.retrieval_latency_sec)[0] * 100
    g.append(row)
pd.DataFrame(g).to_csv(OUT / "08_generasi_token.csv", index=False)

# ---------------------------------------------------------------- bootstrap (seed 42, 1000)
def boot(a, b, paired, seed=42, n=1000):
    rng = np.random.default_rng(seed)
    m = len(a)
    res = np.empty(n)
    for i in range(n):
        if paired:
            idx = rng.integers(0, m, m)
            res[i] = a[idx].mean() - b[idx].mean()
        else:
            res[i] = a[rng.integers(0, m, m)].mean() - b[rng.integers(0, m, m)].mean()
    return res


br = []
for a, b in pairs + [("B", "A")]:
    for st, col in STAGES:
        if "A" in (a, b) and st == "retrieval":
            continue
        xa, xb = D[a][col].values, D[b][col].values
        for paired in (True, False):
            r = boot(xa, xb, paired)
            br.append({"pasangan": f"{a} - {b}", "tahap": st, "metode": "berpasangan (indeks pertanyaan sama)" if paired else "tak berpasangan",
                       "selisih_mean_sec": xa.mean() - xb.mean(), "ci95_bawah": np.percentile(r, 2.5), "ci95_atas": np.percentile(r, 97.5),
                       "n_resample": 1000, "seed": 42})
pd.DataFrame(br).to_csv(OUT / "05_bootstrap.csv", index=False)

pd.set_option("display.width", 250, "display.max_columns", 30, "display.float_format", lambda v: f"{v:.4f}")
for name in ["01_rekonstruksi", "02_sebaran", "03_pemanasan_20_pertama", "04_selisih_pasangan", "05_bootstrap", "06_kronologi",
             "07_run_c_lain_retrieval", "08_generasi_token", "03_blok_64_pertanyaan", "00_inventaris_angka"]:
    print("\n=====", name)
    print(pd.read_csv(OUT / f"{name}.csv").to_string())

# ---------------------------------------------------------------- jendela lonjakan B (ditentukan post-hoc dari data, bukan hipotesis awal)
W0, W1 = 154, 208  # urutan pertanyaan 1-indeks, terlihat di 03_blok_64_pertanyaan.csv dan 03_urutan.png
wrows = []
inw = lambda d: (d.seq >= W0) & (d.seq <= W1)
for k in COND:
    d = D[k]
    for st, col in STAGES:
        if k == "A" and st == "retrieval":
            continue
        x = d[col]
        wrows.append({"kondisi": k, "tahap": st, "mean_seluruh": x.mean(), "mean_dalam_jendela_154_208": x[inw(d)].mean(),
                      "mean_di_luar_jendela": x[~inw(d)].mean(), "median_di_luar_jendela": x[~inw(d)].median(),
                      "n_di_luar_jendela": int((~inw(d)).sum()), "jumlah_detik_dalam_jendela": x[inw(d)].sum()})
pd.DataFrame(wrows).to_csv(OUT / "09_jendela_lonjakan_B.csv", index=False)
bw = D["B"][inw(D["B"])]
extra = {"B_jendela_awal": bw.answer_started_at_utc.iloc[0], "B_jendela_akhir": bw.answer_finished_at_utc.iloc[-1],
         "B_n_retrieval_gt_1.5s": int((D["B"].retrieval_latency_sec > 1.5).sum()),
         "B_sum_retrieval_gt_1.5s": float(D["B"].retrieval_latency_sec[D["B"].retrieval_latency_sec > 1.5].sum()),
         "B_sum_retrieval_all": float(D["B"].retrieval_latency_sec.sum()),
         "B_mean_retrieval_lt_eq_1.5s": float(D["B"].retrieval_latency_sec[D["B"].retrieval_latency_sec <= 1.5].mean()),
         "B_n_retrieval_lt_eq_1.5s": int((D["B"].retrieval_latency_sec <= 1.5).sum()),
         "B_retrieval_pertanyaan_1": float(D["B"].retrieval_latency_sec.iloc[0])}
# selisih berpasangan di luar jendela
for a, b in pairs:
    for st, col in STAGES:
        m = ~inw(D[a])
        extra[f"selisih_{a}_-_{b}_{st}_di_luar_jendela"] = float(D[a][col][m].mean() - D[b][col][m].mean())
pd.DataFrame([extra]).T.rename(columns={0: "nilai"}).to_csv(OUT / "09b_jendela_B_ringkas.csv")
print("\n===== 09"); print(pd.read_csv(OUT / "09_jendela_lonjakan_B.csv").to_string())
print(pd.read_csv(OUT / "09b_jendela_B_ringkas.csv").to_string())
print(pd.read_csv(OUT / "08_generasi_token.csv").iloc[:, [0,10,11,12]].to_string())
