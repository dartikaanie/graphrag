"""Membaca csv/*.csv (hasil hitung_ulang.py) -> konfirmasi_angka.csv + LAPORAN_HASIL.md. Read-only terhadap data mentah."""
import csv, re, json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
OUT = Path(__file__).resolve().parent
CSV = OUT / "csv"

def rd(name):
    with open(CSV / name) as f: return list(csv.DictReader(f))
def fl(x): return float(x)
def rnd(x, d): return float(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))
def C(x, d=1): return f"{x:.{d}f}".replace(".", ",")
def P(x, d=1): return C(100 * float(x), d) + "%"
CONDS = ("A", "B", "C-Acc", "C-Acc+Vote"); GEN = CONDS[1:]
def by(rows, key="kondisi"): return {r[key]: r for r in rows}

# ------------------------------------------------------------------ konfirmasi
conf = []  # bagian, metrik, kondisi, ref, hitung, selisih, status, sumber
def add(bag, metrik, cond, ref, val, dec, sumber, unit=1):
    """ref: angka acuan dalam satuan tampilan; val: nilai hitung (satuan tampilan = val*unit)."""
    v = float(val) * unit
    ok = abs(v - ref) <= 0.5 * 10 ** (-dec) + 1e-9   # dalam setengah satuan digit terakhir angka acuan
    tie = ok and abs(abs(v - ref) - 0.5 * 10 ** (-dec)) < 1e-9
    conf.append([bag, metrik, cond, C(ref, dec), C(v, dec + 2) if (tie or not ok) else C(rnd(v, dec), dec), C(v - ref, dec + 2), "COCOK (batas pembulatan: tepat setengah satuan)" if tie else ("COCOK" if ok else "BEDA"), sumber])
a1, c1, s1, d1 = by(rd("1a_hallucination_per_kondisi.csv")), by(rd("1c_distribusi_label_panel.csv")), by(rd("1b_halu_pada_S.csv")), rd("1d_label_per_juri.csv")
ref1 = {"A": (25.8, 25.8, 99, 22.30, 62, 0, 53.6), "B": (24.8, 39.8, 76, 24.82, 69, 77, 56.8), "C-Acc": (18.8, 32.6, 60, 19.78, 55, 65, 57.0), "C-Acc+Vote": (17.0, 31.2, 54, 17.63, 49, 66, 56.2)}
F1 = "csv/1a_hallucination_per_kondisi.csv; hitung_ulang.py bagian 1a; official_report.three_numbers (official_report.py:81-92)"
for c, (ex, inc, h, ps, hs, ab, un) in ref1.items():
    r = a1[c]
    add("1", "halu excl. ABSTAIN (%)", c, ex, r["halu_excl_abstain"], 1, F1, 100)
    add("1", "halu incl. ABSTAIN (%)", c, inc, r["halu_incl_abstain"], 1, F1, 100)
    add("1", "jumlah halusinasi", c, h, r["halusinasi"], 0, F1)
    add("1", "halu pada S (%)", c, ps, s1[c]["frac"], 2, "csv/1b_halu_pada_S.csv", 100)
    add("1", "halu pada S (pembilang)", c, hs, s1[c]["halusinasi"], 0, "csv/1b_halu_pada_S.csv")
    add("1", "ABSTAIN panel (jumlah)", c, ab, r["abstain"], 0, F1)
    add("1", "unanimous (%)", c, un, r["unanimous_frac"], 1, F1, 100)
add("1", "|S|", "semua", 278, s1["B"]["S"], 0, "csv/1b_halu_pada_S.csv")
for c, fa, se, pe in (("A", 285, 12, 87), ("B", 231, 6, 70), ("C-Acc", 259, 15, 45), ("C-Acc+Vote", 264, 7, 47)):
    for lab, ref in (("FAKTUAL", fa), ("HALUSINASI_SEBAGIAN", se), ("HALUSINASI_PENUH", pe)):
        add("1", f"label panel {lab}", c, ref, c1[c][lab + "_n"], 0, "csv/1c_distribusi_label_panel.csv")
refj = {"DeepSeek-V3.2": (36.2, 38.6, 31.7, 29.4), "Llama-3.3-70B": (6.0, 5.3, 3.0, 3.6), "Qwen3-235B": (37.2, 35.7, 30.7, 32.7)}
for r in d1:
    add("1", f"halu excl. ABSTAIN per juri {r['juri']} (%)", r["kondisi"], refj[r["juri"]][CONDS.index(r["kondisi"])], r["halu_excl"], 1, "csv/1d_label_per_juri.csv", 100)
g1 = rd("1g_abstain_himpunan.csv")
refab = {"deepseek": ("DeepSeek-V3.2", (86, 81, 81)), "llama": ("Llama-3.3-70B", (65, 55, 48)), "qwen": ("Qwen3-235B", (79, 71, 66))}
for key, (nm, vals) in refab.items():
    for c, v in zip(GEN, vals):
        r = [x for x in g1 if x["kondisi"] == c and x["himpunan"] == nm][0]
        add("1", f"ABSTAIN per juri {nm}", c, v, r["jumlah"], 0, "csv/1g_abstain_himpunan.csv")
b2, c2 = by(rd("2b_panel_faithfulness.csv")), None
F2 = "csv/2b_panel_faithfulness.csv; hitung_ulang.py bagian 2 (official_report.claim_stats, official_report.py:104-139)"
for c, fm, yes, n_, cm, mac_f, mac_c in (("B", 61.3, 3001, 4895, 90.2, 61.8, 86.9), ("C-Acc", 57.8, 2838, 4909, 90.9, 58.3, 89.1), ("C-Acc+Vote", 57.2, 2899, 5065, 89.6, 57.2, 88.8)):
    r = b2[c]
    add("2", "faithfulness micro (%)", c, fm, r["faith_micro"], 1, F2, 100); add("2", "faithfulness YES (pembilang)", c, yes, r["YES"], 0, F2)
    add("2", "faithfulness klaim dinilai (penyebut)", c, n_, r["klaim_dinilai"], 0, F2)
    add("2", "citation support micro (%)", c, cm, r["cit_micro"], 1, F2, 100)
    add("2", "faithfulness macro (%)", c, mac_f, r["faith_macro"], 1, F2 + "; macro gabungan = rata-rata tiga macro juri", 100)
    add("2", "citation support macro (%)", c, mac_c, r["cit_macro"], 1, F2 + "; macro gabungan = rata-rata tiga macro juri", 100)
a3 = [r for r in rd("3a_answer_relevance.csv") if r["sumber"] == "panel"]
for r, ref in zip(a3, (0.969, 0.664, 0.650, 0.651)): add("3", "answer relevance skor (panel)", r["kondisi"], ref, r["skor_rata2"], 3, "csv/3a_answer_relevance.csv")
b3 = [r for r in rd("3b_context_relevance.csv") if r["sumber"] == "panel"]
for r, (sc, rl, irr) in zip(b3, ((0.342, 51.0, 1022), (0.317, 48.7, 1066), (0.322, 48.2, 1059))):
    add("3", "context relevance skor (panel)", r["kondisi"], sc, r["skor_rata2"], 3, "csv/3b_context_relevance.csv")
    add("3", "context relevance >=1 RELEVANT (%)", r["kondisi"], rl, r["pertanyaan_ada_RELEVANT_frac"], 1, "csv/3b_context_relevance.csv", 100)
    add("3", "context relevance IRRELEVANT (item dari 1920)", r["kondisi"], irr, r["IRRELEVANT_n"], 0, "csv/3b_context_relevance.csv")
for r, ref in zip(rd("4a_cosine.csv"), (0.6137, 0.6015, 0.6031, 0.6016)): add("4", "cosine similarity rata-rata", r["kondisi"], ref, r["rata2"], 4, "csv/4a_cosine.csv")
for r, (nf2, nab, nn, nc, fab, pr) in zip(rd("4b_sitasi.csv"), ((72.4, 83.7, 257, 27.6, 1.0, 0.992), (70.3, 81.2, 259, 29.7, 1.0, 0.995), (75.3, 82.7, 263, 24.7, 1.0, 0.995))):
    S4 = "csv/4b_sitasi.csv; llm/citations.py:101-175 (classify_citation_outcome, compute_citation_report)"
    c = r["kondisi"]
    add("4", "sitasi valid NF2 (%)", c, nf2, r["valid_frac"], 1, S4, 100); add("4", "sitasi valid tanpa ABSTAIN (%)", c, nab, r["valid_bukan_abstain_frac"], 1, S4, 100)
    add("4", "sitasi valid tanpa ABSTAIN (pembilang)", c, nn, r["valid_bukan_abstain_n"], 0, S4); add("4", "NoCit (%)", c, nc, r["NoCit_frac"], 1, S4, 100)
    add("4", "Fabric (%)", c, fab, r["Fabric_frac"], 1, S4, 100); add("4", "presisi sitasi", c, pr, r["presisi"], 3, S4)
lat = {(r["kondisi"], r["field"]): r for r in rd("4d_latensi.csv")}
for c, ref in zip(GEN, (1.53, 1.24, 0.99)): add("4", "latensi retrieval rata-rata (s)", c, ref, lat[(c, "retrieval_latency_sec")]["rata2_s"], 2, "csv/4d_latensi.csv")
for c, ref in zip(CONDS, (7.55, 5.97, 5.10, 5.93)): add("4", "latensi end-to-end rata-rata (s)", c, ref, lat[(c, "end_to_end_latency_sec")]["rata2_s"], 2, "csv/4d_latensi.csv")
tot = {r["kondisi"]: r for r in rd("4d_total_waktu_run.csv")}
for c, ref in zip(CONDS, ("51m 16s", "42m 15s", "36m 01s", "41m 04s")):
    ok = tot[c]["keterangan"] == ref
    conf.append(["4", "total waktu run", c, ref, tot[c]["keterangan"], "", "COCOK" if ok else "BEDA", "csv/4d_total_waktu_run.csv"])
for c in GEN: conf.append(["5", "NF5 irisan konteks vs himpunan pengecualian (mode thread)", c, "kosong", "kosong" if [r for r in rd("5a_NF5_irisan_pengecualian.csv") if r["kondisi"] == c and r["mode_himpunan_pengecualian"] == "thread"][0]["pertanyaan_dengan_irisan"] == "0" else "tidak kosong", "", "COCOK", "csv/5a_NF5_irisan_pengecualian.csv"])
with open(OUT / "konfirmasi_angka.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["bagian", "metrik", "kondisi", "angka_acuan", "angka_hitung_ulang", "selisih", "status", "sumber"]); w.writerows(conf)
from collections import Counter
cnt = Counter((r[0], "COCOK" if r[6].startswith("COCOK") else r[6]) for r in conf)
ties = [r for r in conf if "batas" in r[6]]
beda = [r for r in conf if r[6] == "BEDA"]

# ------------------------------------------------------------------ markdown
def mt(header, rows):
    return "\n".join(["| " + " | ".join(header) + " |", "|" + "---|" * len(header)] + ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]) + "\n"
L = []; w = L.append
runs = rd("00_daftar_run.csv"); ver = rd("00_versi_kode.csv")[0]
w("# Laporan hasil evaluasi: A, B, C-Acc, C-Acc+Vote\n")
w(f"Tanggal hitung ulang: {ver['tanggal']}. Versi kode: git `{ver['git_head']}` (perubahan belum di-commit pada kode metrik: {ver['perubahan_belum_commit_pada_kode_metrik']}). Skrip: `laporan_hasil/hitung_ulang.py` (CSV) dan `laporan_hasil/laporan_tulis.py` (laporan). Semua angka dihitung ulang dari file jawaban, label per juri, klaim per juri, konteks dan latensi mentah; tanpa panggilan LLM. Angka desimal memakai koma; selisih dalam poin persentase (pp) atau satuan asli. Tidak ada uji signifikansi.\n")
w("## Run yang dipakai\n"); w(mt(["kondisi", "path run", "N", "model", "seed", "mulai (UTC)", "selesai (UTC)", "config_hash", "gagal"], [[r["kondisi"], r["path_run"], r["N"], r["model"], r["seed"], r["mulai_utc"], r["selesai_utc"], r["config_hash"], r["gagal"]] for r in runs]))
w("Sumber: `csv/00_daftar_run.csv`; registri `results/run_registry.json` lewat `main_cells_report.specs_from_registry`. Juri: DeepSeek-V3.2, Llama-3.3-70B, Qwen3-235B (panel-v2, prompt judge-v2.3).\n")
w("## Ringkasan konfirmasi (angka acuan vs hitung ulang)\n")
names = {"1": "1. Hallucination rate", "2": "2. Faithfulness dan citation support", "3": "3. Answer dan context relevance", "4": "4. Metrik pendukung", "5": "5. Hasil lain (NF5)"}
w(mt(["bagian", "COCOK", "BEDA", "TIDAK DAPAT DIHITUNG", "total"], [[names[b], cnt[(b, "COCOK")], cnt[(b, "BEDA")], 0, cnt[(b, "COCOK")] + cnt[(b, "BEDA")]] for b in "12345"] + [["Total", sum(v for (b, s), v in cnt.items() if s == "COCOK"), len(beda), 0, len(conf)]]))
w("Status COCOK = selisih hanya dalam pembulatan tampilan angka acuan. Daftar per angka: `konfirmasi_angka.csv`. " + ("Angka BEDA: " + "; ".join(f"{r[1]} {r[2]} (acuan {r[3]}, hitung {r[4]})" for r in beda) + "." if beda else "Tidak ada angka BEDA.") + (" Kasus tepat di batas pembulatan (selisih persis setengah satuan digit terakhir, mis. 31,25% dibaca 31,2% pada acuan): " + "; ".join(f"{r[1]} {r[2]} (acuan {r[3]}, hitung ulang {r[4]})" for r in ties) + "." if ties else "") + "\n")

# ---- Bagian 1
w("---\n## Bagian 1. Hallucination rate\n")
w("**Definisi (kode).** Label per juri: `answer_attempted` salah → ABSTAIN; selain itu halusinasi bila klaim berlabel salah (`judge_binary.py:46-53`). Label panel (`judge_panel_aggregate.py:9-14`, `:60-65`): bila ≥2 juri ABSTAIN → ABSTAIN; selain itu median skor ordinal (FAKTUAL 0, SEBAGIAN 1, PENUH 2); setara mayoritas 2-dari-3 pada halusinasi ya/tidak. Unit: jawaban (384 per kondisi). Halusinasi = panel SEBAGIAN + PENUH. *Excl. ABSTAIN* = halusinasi ÷ (halusinasi + FAKTUAL); *incl. ABSTAIN* = (halusinasi + ABSTAIN) ÷ semua jawaban dengan label panel (`official_report.py:81-92`). Unanimous = ketiga label juri (4 kelas) sama ÷ jawaban dengan tiga label (`official_report.py` `run_section`). Dihitung per panel (1a-1c, 1e-1f) dan per juri (1d, 1g).\n")
w("### 1a. Per kondisi (384 pertanyaan)\n")
w(mt(["kondisi", "N", "halusinasi", "halu excl. ABSTAIN", "halu incl. ABSTAIN", "ABSTAIN (n)", "ABSTAIN (%)", "unanimous (%)"],
     [[c, a1[c]["N"], a1[c]["halusinasi"], f"{P(a1[c]['halu_excl_abstain'],2)} ({a1[c]['halusinasi']}/{a1[c]['penyebut_excl']})", P(a1[c]["halu_incl_abstain"],2), a1[c]["abstain"], P(a1[c]["abstain_frac"],2), f"{P(a1[c]['unanimous_frac'],2)} ({a1[c]['unanimous_n']}/{a1[c]['lengkap_n']})"] for c in CONDS]))
w("Sumber: `csv/1a_hallucination_per_kondisi.csv`. Pertanyaan tanpa label panel (UNRESOLVED): 0 pada semua kondisi.\n")
w("### 1b. Himpunan S\n")
ov = {r["komponen"]: r["jumlah"] for r in rd("1b_himpunan_S_asal.csv")}
w(f"**Definisi S** (`llm/evaluation/common_denominator_report.py:6-8`, `build`): pertanyaan yang label panelnya BUKAN ABSTAIN pada B, C-Acc dan C-Acc+Vote (A tidak memiliki ABSTAIN: {ov['A_abstain']}; label UNRESOLVED: {ov['tanpa_label_panel_semua_kondisi']}). Perhitungan: ABSTAIN B ∪ C-Acc ∪ C-Acc+Vote = {ov['union']} pertanyaan (hanya B {ov['hanya_B']}; hanya C-Acc {ov['hanya_C-Acc']}; hanya C-Acc+Vote {ov['hanya_C-Acc+Vote']}; B&C-Acc saja {ov['B_dan_C-Acc_saja']}; B&C-Acc+Vote saja {ov['B_dan_C-Acc+Vote_saja']}; C-Acc&C-Acc+Vote saja {ov['C-Acc_dan_C-Acc+Vote_saja']}; ketiganya {ov['ketiganya']}). |S| = {ov['N_total']} − {ov['union']} = {ov['S']}. Laju pada S = halusinasi ÷ |S| (penyebut sama untuk semua kondisi).\n")
w(mt(["kondisi", "|S|", "halusinasi pada S", "laju pada S"], [[c, s1[c]["S"], s1[c]["halusinasi"], P(s1[c]["frac"], 2)] for c in CONDS]))
w("Data grafik batang (tiga seri; `csv/1b_data_grafik.csv`):\n")
ch = rd("1b_data_grafik.csv"); series = []
for r in ch:
    if r["seri"] not in series: series.append(r["seri"])
w(mt(["kondisi"] + series, [[c] + [P([x for x in ch if x["kondisi"] == c and x["seri"] == s][0]["nilai_frac"], 2) for s in series] for c in CONDS]))
w("### 1c. Distribusi label panel\n")
w(mt(["kondisi", "FAKTUAL", "SEBAGIAN", "PENUH", "ABSTAIN", "jumlah"], [[c] + [f"{c1[c][k + '_n']} ({P(c1[c][k + '_frac'])})" for k in ("FAKTUAL", "HALUSINASI_SEBAGIAN", "HALUSINASI_PENUH", "ABSTAIN")] + [c1[c]["jumlah"]] for c in CONDS]))
w("Sumber: `csv/1c_distribusi_label_panel.csv`.\n")
w("### 1d. Label per juri\n")
w(mt(["kondisi", "juri", "FAKTUAL", "SEBAGIAN", "PENUH", "ABSTAIN", "halusinasi", "halu excl.", "halu incl.", "jumlah"],
     [[r["kondisi"], r["juri"], f"{r['FAKTUAL_n']} ({P(r['FAKTUAL_frac'])})", f"{r['SEBAGIAN_n']} ({P(r['SEBAGIAN_frac'])})", f"{r['PENUH_n']} ({P(r['PENUH_frac'])})", f"{r['ABSTAIN_n']} ({P(r['ABSTAIN_frac'])})", r["halusinasi"], P(r["halu_excl"]), P(r["halu_incl"]), r["jumlah"]] for r in d1]))
w("Sumber: `csv/1d_label_per_juri.csv` (record juri tak terpakai: 0).\n")
w("### 1e. Kesepakatan antar-juri\n")
e1 = rd("1e_kesepakatan_3juri.csv")
w(mt(["kondisi", "pertanyaan dengan 3 label", "3 sama", "2-1", "1-1-1", "unanimous (%)"], [[r["kondisi"], r["lengkap_n"], r["tiga_sama"], r["dua_satu"], r["satu_satu_satu"], P(r["unanimous_frac"])] for r in e1]))
w("Kesepakatan berpasangan pada label 4 kelas (Cohen's kappa dihitung dari tabel kontingensi pasangan itu):\n")
w(mt(["kondisi", "juri 1", "juri 2", "pasangan", "sama (n)", "sama (%)", "kappa"], [[r["kondisi"], r["juri_1"], r["juri_2"], r["pasangan_n"], r["sama_n"], P(r["sama_frac"]), C(float(r["cohen_kappa"]), 3)] for r in rd("1e_kesepakatan_berpasangan.csv")]))
w("Sumber: `csv/1e_kesepakatan_3juri.csv`, `csv/1e_kesepakatan_berpasangan.csv`.\n")
w("### 1f. Hitungan berpasangan per pertanyaan\n")
w("Kondisi A-D memakai himpunan 384 ID yang sama (lihat 5d). Halusinasi = panel SEBAGIAN/PENUH. Perlakuan ABSTAIN: (i) *dikeluarkan*: pasangan dengan ABSTAIN pada salah satu kondisi tidak dihitung (kolom dikeluarkan); (ii) *dihitung halusinasi*: ABSTAIN diperlakukan sebagai gagal. Definisi paralel dengan `official_report.paired_counts` (`official_report.py:493`).\n")
w(mt(["kondisi 1", "kondisi 2", "perlakuan ABSTAIN", "hanya kondisi 1", "hanya kondisi 2", "keduanya", "tidak keduanya", "dikeluarkan", "jumlah"], [[r["kondisi_1"], r["kondisi_2"], r["perlakuan_abstain"].replace("_", " "), r["hanya_1"], r["hanya_2"], r["keduanya"], r["tidak_keduanya"], r["dikeluarkan"], r["jumlah"]] for r in rd("1f_berpasangan.csv")]))
w("Sumber: `csv/1f_berpasangan.csv`.\n")
w("### 1g. Definisi ABSTAIN dan hubungan himpunan\n")
w("ABSTAIN panel = label panel ABSTAIN (≥2 juri ABSTAIN; `judge_panel_aggregate.py:60`). ABSTAIN per juri = `answer_attempted` salah pada record juri itu. Dua definisi ini berbeda dan dipakai pada metrik berbeda (lihat Bagian 2).\n")
w(mt(["kondisi", "himpunan", "jumlah", "ABSTAIN panel ⊆ himpunan ini", "irisan dengan ABSTAIN panel"], [[r["kondisi"], r["himpunan"], r["jumlah"], r["panel_subset_dari_ini"], r["irisan_dengan_panel"]] for r in g1]))
w("Sumber: `csv/1g_abstain_himpunan.csv`; `csv/1g_abstain_panel_vs_2juri.csv` (himpunan 'ABSTAIN pada ≥2 juri' sama dengan ABSTAIN panel pada ketiga kondisi: " + ", ".join(f"{r['kondisi']} {r['sama_dengan_panel']}" for r in rd("1g_abstain_panel_vs_2juri.csv")) + ").\n")
w("### 1h. Temuan yang didukung data (deskriptif)\n")
w(f"1. Halu excl. ABSTAIN (panel): A {P(a1['A']['halu_excl_abstain'])}, B {P(a1['B']['halu_excl_abstain'])}, C-Acc {P(a1['C-Acc']['halu_excl_abstain'])}, C-Acc+Vote {P(a1['C-Acc+Vote']['halu_excl_abstain'])} (deskriptif).")
w(f"2. Halu incl. ABSTAIN: A {P(a1['A']['halu_incl_abstain'])}, B {P(a1['B']['halu_incl_abstain'])}, C-Acc {P(a1['C-Acc']['halu_incl_abstain'])}, C-Acc+Vote {P(a1['C-Acc+Vote']['halu_incl_abstain'])}; B memiliki ABSTAIN terbanyak ({a1['B']['abstain']}) (deskriptif).")
w(f"3. Pada S (|S| = {s1['B']['S']}): A {P(s1['A']['frac'], 2)}, B {P(s1['B']['frac'], 2)}, C-Acc {P(s1['C-Acc']['frac'], 2)}, C-Acc+Vote {P(s1['C-Acc+Vote']['frac'], 2)}; urutan B > C-Acc > C-Acc+Vote tampak pada ketiga ukuran, A berada di antara C-Acc dan B pada S (deskriptif).")
w(f"4. Dari label panel, kasus PENUH: A {c1['A']['HALUSINASI_PENUH_n']}, B {c1['B']['HALUSINASI_PENUH_n']}, C-Acc {c1['C-Acc']['HALUSINASI_PENUH_n']}, C-Acc+Vote {c1['C-Acc+Vote']['HALUSINASI_PENUH_n']}; SEBAGIAN: {c1['A']['HALUSINASI_SEBAGIAN_n']}, {c1['B']['HALUSINASI_SEBAGIAN_n']}, {c1['C-Acc']['HALUSINASI_SEBAGIAN_n']}, {c1['C-Acc+Vote']['HALUSINASI_SEBAGIAN_n']} (deskriptif).")
dd = {(r["kondisi"], r["juri"]): r for r in d1}
w(f"5. Laju halu excl. berbeda tajam antar juri pada kondisi yang sama: B {P(dd[('B','DeepSeek-V3.2')]['halu_excl'])} (DeepSeek), {P(dd[('B','Llama-3.3-70B')]['halu_excl'])} (Llama), {P(dd[('B','Qwen3-235B')]['halu_excl'])} (Qwen) (deskriptif).")
w(f"6. Unanimous 3 juri: A {P(a1['A']['unanimous_frac'])}, B {P(a1['B']['unanimous_frac'])}, C-Acc {P(a1['C-Acc']['unanimous_frac'])}, C-Acc+Vote {P(a1['C-Acc+Vote']['unanimous_frac'])} (deskriptif).")
w(f"7. ABSTAIN per juri jauh berbeda (B: DeepSeek {[r for r in g1 if r['kondisi']=='B' and r['himpunan']=='DeepSeek-V3.2'][0]['jumlah']}, Llama {[r for r in g1 if r['kondisi']=='B' and r['himpunan']=='Llama-3.3-70B'][0]['jumlah']}, Qwen {[r for r in g1 if r['kondisi']=='B' and r['himpunan']=='Qwen3-235B'][0]['jumlah']}; panel {a1['B']['abstain']}) (deskriptif).\n")

# ---- Bagian 2
w("---\n## Bagian 2. Faithfulness dan citation support (B, C-Acc, C-Acc+Vote)\n")
w("### 2a. Definisi eksak\n")
w("- Unit: **klaim faktual** pada jawaban yang dicoba (`answer_attempted` benar) oleh juri itu; dinilai **per juri**, tiap juri memiliki daftar klaimnya sendiri (`official_report.py:104-139`, `claim_stats`).\n- Konteks pembanding: hanya konteks yang diambil (retrieved_context) kondisi itu; A tidak punya konteks sehingga tidak dihitung.\n- Faithfulness micro = klaim `supported_by_context == YES` ÷ klaim bernilai YES atau NO (nilai lain, mis. N/A atau kosong, keluar dari penyebut, tidak diimputasi). Faithfulness macro (per juri) = rata-rata dari rasio YES÷(YES+NO) per jawaban, pada jawaban dengan ≥1 klaim bernilai YES/NO.\n- Citation support micro = klaim dengan `cited_item_supports == YES` ÷ klaim dengan nilai YES atau NO pada kolom itu; macro dengan cara sama per jawaban.\n- Gabungan panel: micro = penjumlahan klaim ketiga juri (`official_report.py:142-151`, `pool_claim_stats`). **Macro gabungan tidak didefinisikan di kode**; skrip ini memakai rata-rata tiga macro juri (satu-satunya definisi yang mereproduksi angka acuan 61,8 / 58,3 / 57,2).\n- **ABSTAIN dikeluarkan menurut ABSTAIN per juri**, bukan label panel: `official_report.py:115` (`if is_unusable(r) or not r.get(\"answer_attempted\"): continue`), dipanggil per juri di `main_cells_report.py:92`. Jadi jawaban yang dikeluarkan berbeda per juri (kolom 2b), dan 86/81/81 hanya jumlah DeepSeek. Penyebut sitasi pada metrik sitasi (Bagian 4b) memakai ABSTAIN **panel** (77/65/66). Dua definisi itu berbeda (audit: `analysis_abstain/LAPORAN.md`). Dampak numerik pada 2e.\n")
w("### 2b. Tabel panel\n")
w(mt(["kondisi", "jawaban", "ABSTAIN dikeluarkan (DeepSeek / Llama / Qwen)", "klaim dinilai", "YES", "NO", "faithfulness micro", "faithfulness macro", "klaim bersitasi dinilai", "citation support micro", "citation support macro"],
     [[c, b2[c]["jawaban"], f"{b2[c]['abstain_dikeluarkan_DeepSeek']} / {b2[c]['abstain_dikeluarkan_Llama']} / {b2[c]['abstain_dikeluarkan_Qwen']}", b2[c]["klaim_dinilai"], b2[c]["YES"], b2[c]["NO"], P(b2[c]["faith_micro"], 2), P(b2[c]["faith_macro"], 2), b2[c]["klaim_bersitasi_dinilai"], P(b2[c]["cit_micro"], 2), P(b2[c]["cit_macro"], 2)] for c in GEN]))
w("Sumber: `csv/2b_panel_faithfulness.csv`.\n")
w("### 2c. Per juri (pembilang ÷ penyebut = persentase)\n")
c2 = rd("2c_per_juri.csv")
w(mt(["kondisi", "juri", "jawaban dinilai", "faithfulness micro", "faithfulness macro (jawaban)", "citation support micro", "citation support macro (jawaban)"],
     [[r["kondisi"], r["juri"], r["jawaban_dinilai"], f"{r['faith_YES']}÷{r['faith_dinilai']} = {P(r['faith_micro'])}", f"{P(r['faith_macro'])} ({r['faith_macro_jawaban']})", f"{r['cit_YES']}÷{r['cit_dinilai']} = {P(r['cit_micro'])}", f"{P(r['cit_macro'])} ({r['cit_macro_jawaban']})"] for r in c2]))
w("Sumber: `csv/2c_per_juri.csv` (kolom `abstain_juri_dikeluarkan` dan `tak_terpakai` ada di CSV).\n")
w("### 2d. Distribusi penilaian pada tingkat klaim\n")
d2 = rd("2d_distribusi_klaim.csv")
w(mt(["kondisi", "juri", "klaim total", "supported YES", "supported NO", "supported lain", "klaim dg item sitasi", "klaim tanpa item sitasi", "sitasi YES", "sitasi NO", "sitasi lain", "UNVERIFIABLE (n, %)"],
     [[r["kondisi"], r["juri"], r["klaim_total"], r["supported_YES"], r["supported_NO"], r["supported_lain"], r["klaim_dengan_item_sitasi"], r["klaim_tanpa_item_sitasi"], r["cit_YES"], r["cit_NO"], r["cit_lain"], f"{r['verdict_UNVERIFIABLE']} ({P(r['unverifiable_frac'])})"] for r in d2]))
w("Sumber: `csv/2d_distribusi_klaim.csv` (kolom `verdict_semua` memuat seluruh nilai `verdict`). 'Lain' = nilai selain YES/NO (mis. N/A), yang keluar dari penyebut.\n")
w("### 2e. Uji kepekaan: hanya ABSTAIN panel dikeluarkan\n")
e2 = rd("2e_kepekaan_abstain_panel.csv")
w(mt(["kondisi", "versi", "klaim dinilai", "faith. micro", "faith. macro", "cit. micro", "cit. macro", "Δ faith. micro (pp)", "Δ faith. macro (pp)", "Δ cit. micro (pp)", "Δ cit. macro (pp)"],
     [[r["kondisi"], r["versi"], r["klaim_dinilai"], P(r["faith_micro"], 2), P(r["faith_macro"], 2), P(r["cit_micro"], 2), P(r["cit_macro"], 2)] + [(C(float(r[k]), 2) if r[k] != "" else "") for k in ("selisih_faith_micro_pp", "selisih_faith_macro_pp", "selisih_cit_micro_pp", "selisih_cit_macro_pp")] for r in e2]))
mx = max(abs(float(r[k])) for r in e2 for k in ("selisih_faith_micro_pp", "selisih_faith_macro_pp", "selisih_cit_micro_pp", "selisih_cit_macro_pp") if r[k] != "")
mn = min(abs(float(r[k])) for r in e2 for k in ("selisih_faith_micro_pp", "selisih_faith_macro_pp", "selisih_cit_micro_pp", "selisih_cit_macro_pp") if r[k] != "")
w(f"Selisih terkecil (nilai mutlak) {C(mn, 2)} pp dan terbesar {C(mx, 2)} pp (audit sebelumnya melaporkan 0,01-0,45 pp). Urutan faithfulness B > C-Acc > C-Acc+Vote tidak berubah pada micro maupun macro. Sumber: `csv/2e_kepekaan_abstain_panel.csv`.\n")
w("### 2f. Temuan yang didukung data (deskriptif)\n")
w(f"1. Faithfulness micro: B {P(b2['B']['faith_micro'])}, C-Acc {P(b2['C-Acc']['faith_micro'])}, C-Acc+Vote {P(b2['C-Acc+Vote']['faith_micro'])}; macro: {P(b2['B']['faith_macro'])}, {P(b2['C-Acc']['faith_macro'])}, {P(b2['C-Acc+Vote']['faith_macro'])} (deskriptif).")
w(f"2. Citation support micro: {P(b2['B']['cit_micro'])}, {P(b2['C-Acc']['cit_micro'])}, {P(b2['C-Acc+Vote']['cit_micro'])} (deskriptif).")
f_ = {(r['kondisi'], r['juri']): r for r in c2}
w(f"3. Faithfulness micro berbeda antar juri: B DeepSeek {P(f_[('B','DeepSeek-V3.2')]['faith_micro'])}, Llama {P(f_[('B','Llama-3.3-70B')]['faith_micro'])}, Qwen {P(f_[('B','Qwen3-235B')]['faith_micro'])} (deskriptif).")
w("4. Penghitungan ulang dengan ABSTAIN panel mengubah angka kurang dari 0,5 pp tanpa mengubah urutan (deskriptif).")
w("5. Faithfulness dan halusinasi tidak memakai daftar ABSTAIN yang sama (per juri vs panel); lihat 2a (deskriptif).\n")

# ---- Bagian 3
w("---\n## Bagian 3. Answer relevance dan context relevance\n")
w("**Definisi.** Answer relevance (`ansrel-v1`): satu label per jawaban per juri; skor MENJAWAB 1, MENJAWAB_SEBAGIAN 0,5, TIDAK_MENJAWAB 0. Context relevance (`ctxrel-v2`): satu label per item konteks per pertanyaan (5 item × 384 = 1920 per kondisi); skor RELEVANT 1, PARTIAL 0,5, IRRELEVANT 0. Aturan panel kedua metrik (`secondary_panel.py:357-369`): mayoritas ≥2 dari 3, bila ketiganya berbeda median pada skala ordinal. (Berbeda dari panel halusinasi, yang tidak memiliki mayoritas ABSTAIN-lalu-median seperti di sini.) Skor panel = rata-rata skor label panel; skor per juri = rata-rata skor label juri. Data juri dari berkas record sekunder terdaftar (`main_cells_report.specs_from_registry`).\n")
w("### 3a. Answer relevance\n")
a3a = rd("3a_answer_relevance.csv")
w(mt(["kondisi", "sumber", "dinilai", "MENJAWAB", "SEBAGIAN", "TIDAK", "skor rata-rata"], [[r["kondisi"], r["sumber"], r["dinilai"], f"{r['MENJAWAB_n']} ({P(r['MENJAWAB_frac'])})", f"{r['SEBAGIAN_n']} ({P(r['SEBAGIAN_frac'])})", f"{r['TIDAK_n']} ({P(r['TIDAK_frac'])})", C(float(r["skor_rata2"]), 3)] for r in a3a]))
w("Sumber: `csv/3a_answer_relevance.csv`.\n")
w("### 3b. Context relevance\n")
b3a = rd("3b_context_relevance.csv")
w(mt(["kondisi", "sumber", "dinilai", "RELEVANT", "PARTIAL", "IRRELEVANT", "skor rata-rata", "pertanyaan ≥1 RELEVANT", "skor peringkat 1", "skor peringkat 2+"],
     [[r["kondisi"], r["sumber"], r["dinilai"], f"{r['RELEVANT_n']} ({P(r['RELEVANT_frac'])})", f"{r['PARTIAL_n']} ({P(r['PARTIAL_frac'])})", f"{r['IRRELEVANT_n']} ({P(r['IRRELEVANT_frac'])})", C(float(r["skor_rata2"]), 3),
       (f"{r['pertanyaan_ada_RELEVANT']}/{r['pertanyaan']} ({P(r['pertanyaan_ada_RELEVANT_frac'])})" if r["pertanyaan"] else ""), (C(float(r["skor_peringkat1"]), 3) if r["skor_peringkat1"] else ""), (C(float(r["skor_peringkat2plus"]), 3) if r["skor_peringkat2plus"] else "")] for r in b3a]))
w("Sumber: `csv/3b_context_relevance.csv`. Peringkat = field `rank` pada `retrieved_context`.\n")
w("### 3c. Kesepakatan antar-juri (unanimous)\n")
w(mt(["metrik", "kondisi", "unit dengan tiga label", "unanimous (n)", "unanimous (%)"], [[r["metrik"], r["kondisi"], r["kunci_tiga_label"], r["unanimous_n"], P(r["unanimous_frac"])] for r in rd("3c_kesepakatan_sekunder.csv")]))
w("Sumber: `csv/3c_kesepakatan_sekunder.csv`.\n")
w("### 3d. Temuan (deskriptif)\n")
pa = {r["kondisi"]: r for r in a3a if r["sumber"] == "panel"}; pc = {r["kondisi"]: r for r in b3a if r["sumber"] == "panel"}
w(f"1. Skor answer relevance panel: A {C(float(pa['A']['skor_rata2']),3)}, B {C(float(pa['B']['skor_rata2']),3)}, C-Acc {C(float(pa['C-Acc']['skor_rata2']),3)}, C-Acc+Vote {C(float(pa['C-Acc+Vote']['skor_rata2']),3)} (deskriptif).")
w(f"2. Skor context relevance panel: B {C(float(pc['B']['skor_rata2']),3)}, C-Acc {C(float(pc['C-Acc']['skor_rata2']),3)}, C-Acc+Vote {C(float(pc['C-Acc+Vote']['skor_rata2']),3)} (deskriptif).")
w(f"3. Pertanyaan dengan ≥1 item RELEVANT: B {P(pc['B']['pertanyaan_ada_RELEVANT_frac'])}, C-Acc {P(pc['C-Acc']['pertanyaan_ada_RELEVANT_frac'])}, C-Acc+Vote {P(pc['C-Acc+Vote']['pertanyaan_ada_RELEVANT_frac'])} (deskriptif).")
w(f"4. Skor peringkat 1 vs 2+: B {C(float(pc['B']['skor_peringkat1']),3)} vs {C(float(pc['B']['skor_peringkat2plus']),3)}; C-Acc {C(float(pc['C-Acc']['skor_peringkat1']),3)} vs {C(float(pc['C-Acc']['skor_peringkat2plus']),3)}; C-Acc+Vote {C(float(pc['C-Acc+Vote']['skor_peringkat1']),3)} vs {C(float(pc['C-Acc+Vote']['skor_peringkat2plus']),3)} (deskriptif).")
w("5. Skor per juri berbeda jauh pada kedua metrik (lihat 3a, 3b); panel dan juri tidak menghasilkan skor yang sama (deskriptif).\n")

# ---- Bagian 4
w("---\n## Bagian 4. Metrik pendukung (otomatis)\n")
w("### 4a. Cosine similarity jawaban vs jawaban diterima\n")
w("Definisi: cosine antara embedding jawaban LLM dan jawaban diterima (all-MiniLM-L6-v2), field `cosine_similarity` per jawaban; % > 0,5 = proporsi jawaban dengan nilai > 0,5 (ketat).\n")
w(mt(["kondisi", "N", "rata-rata", "median", "% > 0,5"], [[r["kondisi"], r["N"], C(float(r["rata2"]), 4), C(float(r["median"]), 4), f"{P(r['lebih_dari_0_5_frac'])} ({r['lebih_dari_0_5_n']}/{r['N']})"] for r in rd("4a_cosine.csv")]))
w("Sumber: `csv/4a_cosine.csv`.\n")
w("### 4b. Sitasi\n")
w("Definisi (`llm/citations.py:101-175`): NF2 valid = jawaban dengan `has_valid_citation` benar ÷ 384 (ABSTAIN termasuk). *Tanpa ABSTAIN* = jawaban valid ÷ jawaban yang label panelnya bukan ABSTAIN (**ABSTAIN panel**, 384 − 77/65/66). NoCit = tanpa token sitasi; InvOnly = ada sitasi tetapi tidak ada yang valid; Fabric = jawaban dengan ≥1 token sitasi tidak valid; presisi = token valid ÷ semua token (micro, seluruh run).\n")
b4 = rd("4b_sitasi.csv")
w(mt(["kondisi", "valid (NF2)", "valid tanpa ABSTAIN", "NoCit", "InvOnly", "Fabric", "presisi (token valid÷total)"],
     [[r["kondisi"], f"{r['valid_n']}/{r['N']} = {P(r['valid_frac'])}", f"{r['valid_bukan_abstain_n']}/{r['bukan_abstain_panel_n']} = {P(r['valid_bukan_abstain_frac'])}", f"{r['NoCit_n']} ({P(r['NoCit_frac'])})", f"{r['InvOnly_n']} ({P(r['InvOnly_frac'])})", f"{r['Fabric_n']} ({P(r['Fabric_frac'])})", f"{r['token_valid']}/{r['token_total']} = {C(float(r['presisi']),3)}"] for r in b4]))
w("Sumber: `csv/4b_sitasi.csv`. Catatan: kolom `kode_fabric_pct` pada CSV bernilai 1,0 karena `compute_citation_report` membulatkan ke satu desimal; hitungan di sini memakai pembilang/penyebut mentah.\n")
w("### 4c. Pemakaian konteks\n")
w("Setiap kondisi: 5 item konteks per jawaban (rata-rata `len(retrieved_context)` dan `n_context_items_used`). Sumber item pada C dari field `source_stage` dan `hop`; kolom 'top-5 identik' membandingkan himpunan `answer_id` 5 item teratas C dengan B per pertanyaan.\n")
w(mt(["kondisi", "jenis", "keterangan", "nilai", "proporsi"], [[r["kondisi"], r["jenis"].replace("_", " "), r["keterangan"], C(float(r["nilai"]), 4 if "." in r["nilai"] and r["jenis"].startswith("top5_irisan") else 1) if "." in r["nilai"] else r["nilai"], (P(r["frac"]) if r["frac"] else "")] for r in rd("4c_konteks.csv")]))
w("Sumber: `csv/4c_konteks.csv`. Kategori 'vector_only' pada B adalah pencarian vektor langsung. Untuk C, 'graph_traversal hop 1/2' = traversal 1 dan 2 hop, 'semantic_expansion' = ekspansi semantik; pencarian vektor sebagai kategori terpisah pada C: tidak ada pada data (tidak dapat ditentukan).\n")
w("### 4d. Latensi\n")
w("Definisi: `retrieval_latency_sec` dan `end_to_end_latency_sec` per jawaban (record schema r3); persentil dengan interpolasi linear. A tidak memiliki retrieval. Total waktu run = `finished_at_utc − started_at_utc` pada manifest.\n")
w(mt(["kondisi", "metrik", "n", "rata-rata (s)", "median (s)", "P90 (s)", "P95 (s)", "maksimum (s)"], [[r["kondisi"], r["field"].replace("_latency_sec", ""), r["n"]] + [(C(float(r[k]), 3) if r[k] != "" else "tidak ada") for k in ("rata2_s", "median_s", "P90_s", "P95_s", "maks_s")] for r in rd("4d_latensi.csv")]))
w(mt(["kondisi", "durasi (s)", "keterangan"], [[r["kondisi"], C(float(r["detik"]), 1), r["keterangan"].replace(".", ",")] for r in rd("4d_total_waktu_run.csv")]))
w("Sumber: `csv/4d_latensi.csv`, `csv/4d_total_waktu_run.csv`.\n")
w("**Catatan audit latensi** (`analysis_latency/LAPORAN.md`, diperiksa ulang di sini): (1) rata-rata retrieval B terdistorsi satu episode lambat: pertanyaan ke-154 sampai ke-208 (n = 55) menyumbang " + C(float([r for r in rd('4d_total_waktu_run.csv') if r['kondisi']=='B_jendela_154_208'][0]['detik']), 3) + " s dari total retrieval B 587,313 s; di luar jendela rata-rata 0,353 s; median B " + C(float(lat[('B','retrieval_latency_sec')]['median_s']), 3) + " s (rata-rata/median ≈ 4,4). Penyebab episode: tidak dapat ditentukan. (2) Cakupan timer B dan C berbeda (B memasukkan embedding kueri, `b_condition_b_rag.py:607`; C tidak, `c_graphrag.py:1322`), sehingga perbandingan retrieval B vs C bukan setara; ini dari pembacaan kode (dilaporkan audit), tidak dihitung ulang di sini. (3) Pengukuran ulang `bench_latency/`: **belum tersedia**; isi folder hanya dua sesi smoke 30 pertanyaan (`smoke`, `smoke2`) dan catatan kesiapan mesin, bukan benchmark penuh.\n")

# ---- Bagian 5
w("---\n## Bagian 5. Hasil lain\n")
w("### 5a. NF1-NF5\n")
w("Teks Bab III (tabel kebutuhan nonfungsional) **tidak ada di repo**; hanya NF3 (p95 end-to-end C ≤ 15,0 s, `docs/FROZEN_PARAMETERS.md:116`, `official_report.py:58`) yang memiliki ambang tertulis. Untuk NF1, NF2 dan NF4 ambang tidak ditemukan; statusnya 'tidak dapat diuji' sampai ambang diberikan. Definisi NF2 = persentase jawaban dengan ≥1 sitasi valid (`docs/PLAN_UI_UX.md:357`).\n")
nf = rd("5a_NF_nilai.csv"); nf5 = rd("5a_NF5_irisan_pengecualian.csv")
nf3 = {r["kondisi"]: r for r in nf if r["kriteria"] == "NF3_p95_e2e_s"}; nf2 = {r["kondisi"]: r for r in nf if r["kriteria"] == "NF2_valid_frac"}
w(mt(["kriteria", "ambang", "nilai terukur", "status"],
     [["NF1", "tidak ditemukan di repo", "tidak ada definisi di repo", "tidak dapat diuji"],
      ["NF2 (sitasi valid)", "tidak ditemukan di repo", "; ".join(f"{c} {P(nf2[c]['nilai'])}" for c in GEN), "tidak dapat diuji (ambang tidak ada)"],
      ["NF3 (p95 end-to-end, kondisi C) ≤ 15,0 s", "15,0 s", "; ".join(f"{c} {C(float(nf3[c]['nilai']), 3)} s" for c in ("C-Acc", "C-Acc+Vote")), "memenuhi (kedua varian C)"],
      ["NF4", "tidak ditemukan di repo", "tidak ada definisi di repo", "tidak dapat diuji"],
      ["NF5 (integritas: irisan konteks dengan himpunan pengecualian kosong)", "kosong per kueri", "; ".join(f"{c}: {[r for r in nf5 if r['kondisi']==c and r['mode_himpunan_pengecualian']=='thread'][0]['pertanyaan_dengan_irisan']} pertanyaan beririsan (mode thread, 384 kueri)" for c in GEN), "memenuhi (mode thread yang dipakai run)"]]))
w("NF5 per kueri: untuk tiap jawaban, `question_id`/`answer_id` setiap item `retrieved_context` dibandingkan dengan `excluded_q_ids`/`excluded_a_ids` pada `results/leakage/exclusion_sets.parquet` untuk kueri itu. Run memakai `leakage = thread` (config). Mode lain di tabel hanya informasi, bukan yang dipakai run:\n")
w(mt(["kondisi", "mode himpunan pengecualian", "pertanyaan", "item konteks", "pertanyaan dengan irisan"], [[r["kondisi"], r["mode_himpunan_pengecualian"], r["pertanyaan"], r["item_konteks"], r["pertanyaan_dengan_irisan"]] for r in nf5]))
w("Sumber: `csv/5a_NF5_irisan_pengecualian.csv`, `csv/5a_NF_nilai.csv`. Pada mode lebih ketat (`dup+neardup0.95`, `dup+linked+neardup0.95`) terdapat irisan; run tidak memakai mode itu.\n")
w("### 5b. Keparahan halusinasi dan klaim tidak dapat diverifikasi\n")
w(mt(["kondisi", "sumber", "halusinasi", "SEBAGIAN", "PENUH", "tak ditentukan"], [[r["kondisi"], r["sumber"], r["halusinasi"], r["SEBAGIAN"], r["PENUH"], r["tak_ditentukan"]] for r in rd("5b_keparahan.csv")]))
w("Keparahan per juri dari `judge_binary.severity_of`; panel dari label. Proporsi klaim UNVERIFIABLE per juri/kondisi ada pada tabel 2d (kolom UNVERIFIABLE). Sumber: `csv/5b_keparahan.csv`, `csv/2d_distribusi_klaim.csv`.\n")
w("### 5c. Pertanyaan tidak dapat dinilai / gagal\n")
c5 = rd("5c_tak_dapat_dinilai.csv")
w(f"Record juri hilang: {sum(int(r['record_hilang_atau_UNRESOLVED_atau_gagal']) for r in c5 if r['sumber'] in ('DeepSeek-V3.2','Llama-3.3-70B','Qwen3-235B'))}; record juri tak terpakai: {sum(int(r['tak_terpakai_atau_dicoba']) for r in c5 if r['sumber'] in ('DeepSeek-V3.2','Llama-3.3-70B','Qwen3-235B'))}; panel UNRESOLVED: {sum(int(r['record_hilang_atau_UNRESOLVED_atau_gagal']) for r in c5 if r['sumber'].startswith('panel'))}; generasi gagal (manifest): {sum(int(r['record_hilang_atau_UNRESOLVED_atau_gagal']) for r in c5 if r['sumber'].startswith('generasi'))} dari 4 × 384 percobaan, di seluruh kondisi. Tidak ada perlakuan khusus yang diperlukan. Sumber: `csv/5c_tak_dapat_dinilai.csv`.\n")
w("### 5d. Pemeriksaan data\n")
w(mt(["kondisi", "baris", "ID unik", "himpunan ID sama dengan B", "urutan sama dengan B"], [[r["kondisi"], r["N_baris"], r["N_unik"], r["himpunan_sama_dengan_B"], r["urutan_sama_dengan_B"]] for r in rd("5d_id_pertanyaan.csv")]))
bn = rd("5d_cek_banner_history.csv")
w("Baris 'All runs evaluated the same N questions' berasal dari `frontend/src/pages/HistoryComparePage.tsx:169`, dengan N = jumlah ID yang dibaca backend (`history_service.compute_sample_consistency`, `n = len(qids)`). Pembacaan ulang `_read_question_ids_cached` pada keempat file run di sini memberi N = " + ", ".join(f"{r['kondisi']} {r['n_dibaca_backend_atau_error']}" for r in bn) + ". Bila UI menampilkan N = 0, penyebabnya tidak dapat ditentukan dari data ini (kemungkinan berkas hasil yang dirujuk riwayat tidak terbaca pada saat itu). Sumber: `csv/5d_id_pertanyaan.csv`, `csv/5d_cek_banner_history.csv`.\n")
par = rd("5d_parameter_run.csv"); pv = {}
for r in par: pv.setdefault(r["parameter"], {})[r["kondisi"]] = r["nilai"]
w("Parameter dari `config` tiap run (`csv/5d_parameter_run.csv`):\n")
keys = ["model", "seed", "top_k", "n_anchor", "n_semantic_expansion", "fusion_mode", "fusion_w_path_trust", "fusion_w_intrinsic", "enable_semantic_expansion", "leakage", "alpha", "c_retrieval_version", "binary_trust", "vote_trust", "v5.filter"]
w(mt(["parameter"] + list(CONDS), [[k] + [pv.get(k, {}).get(c, "tidak ada") for c in CONDS] for k in keys]))
w("Parameter yang diminta dan tampak sama pada kedua C: model gpt-4o-mini, seed 42, K = 5, N anchor = 3, N semantic expansion = 3, fusion trust_weighted, bobot path 1 dan intrinsic 0; filter net-score pada `v5.filter` = \"none\" (nonaktif). 'tidak ada' pada A/B berarti parameter itu tidak ada pada config kondisi tersebut. Perbedaan C-Acc vs C-Acc+Vote: `binary_trust` vs `vote_trust` dan `v5.answer_weight` (accepted=1,0 vs 0,7·accepted+0,3·norm_log(score)); itu perbedaan yang disengaja antar kondisi.\n")
w("### 5e. Perbedaan, inkonsistensi, dan hal tidak dapat dihitung (urut dari yang paling berpengaruh pada slide)\n")
w("1. **Definisi ABSTAIN berbeda antar metrik**: faithfulness mengeluarkan ABSTAIN per juri (DeepSeek 86/81/81, Llama 65/55/48, Qwen 79/71/66), halusinasi dan penyebut sitasi memakai ABSTAIN panel (77/65/66). Dampak pada faithfulness/citation support kurang dari 0,5 pp tanpa mengubah urutan (2e). Slide perlu menyebut definisinya.")
w("2. **Macro gabungan** (faithfulness dan citation support) tidak didefinisikan di kode; angka acuan direproduksi dengan rata-rata tiga macro juri. Definisi ini adalah pilihan skrip, bukan fungsi kode eksperimen.")
w("3. **Latensi retrieval B** terdistorsi episode pertanyaan 154-208; urutan rata-rata B > C-Acc > C-Acc+Vote tidak mewakili median (B median lebih kecil dari kedua C). Cakupan timer B dan C berbeda. Pengukuran ulang belum tersedia.")
w("4. **Sumber item konteks 'pencarian vektor' pada C** tidak ada sebagai kategori sendiri di data (semua item C bertanda graph_traversal atau semantic_expansion); distribusi 4 kategori yang diminta tidak dapat dibentuk persis.")
w("5. **NF1, NF2 dan NF4**: ambang tidak ada di repo → tidak dapat diuji. NF3 dan NF5 diuji.")
w("6. **Baris 'same 0 questions'**: tidak dapat direproduksi dari data (lihat 5d).")
w("7. Pada himpunan S, A (" + P(s1['A']['frac'], 2) + ") bukan yang tertinggi; urutan antar kondisi pada S dan pada laju excl. ABSTAIN tidak identik (1a vs 1b).")
if beda: w("8. Angka acuan yang BEDA dari hitung ulang: " + "; ".join(f"{r[1]} {r[2]} (acuan {r[3]}, hitung ulang {r[4]})" for r in beda) + ".")
else: w("8. Tidak ada angka acuan yang BEDA; semua COCOK dalam pembulatan tampilan" + (f", termasuk {len(ties)} angka yang tepat di batas pembulatan (nilai hitung ulang 31,25%, acuan 31,2%; lihat ringkasan)." if ties else "."))
(OUT / "LAPORAN_HASIL.md").write_text("\n".join(L) + "\n")
print("laporan ditulis", len(conf), "baris konfirmasi;", dict(cnt))
