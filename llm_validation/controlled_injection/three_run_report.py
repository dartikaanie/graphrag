"""Writes the three-run reports and figures from three_run.main() (zero API calls)."""
from __future__ import annotations
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from llm_validation.common.reporting import ROOT, f, md_table, write_text
from llm_validation.controlled_injection import three_run as tr
from llm_validation.controlled_injection.three_run import UNITS, NAMES, KEYS, J, ci_s

REP = ROOT / "reports"; FIG = REP / "figures"


def figures(R):
    FIG.mkdir(exist_ok=True); P, C = R["P3"], R["C3"]; names = [NAMES[u] for u in UNITS]; col = ["#4C78A8", "#F58518", "#54A24B", "#7F7F7F"]
    fig, ax = plt.subplots(figsize=(8, 4.2)); w = 0.2
    for i, (k, lab) in enumerate((("accuracy", "Akurasi"), ("sensitivity", "Sensitivitas"), ("specificity", "Spesifisitas"))):
        v = [P[u][k] for u in UNITS]; e = [[P[u][k] - C[u][k][0] for u in UNITS], [C[u][k][1] - P[u][k] for u in UNITS]]
        ax.bar(np.arange(4) + (i - 1) * w * 1.2, v, w, yerr=e, capsize=3, label=lab, color=["#4C78A8", "#E45756", "#54A24B"][i])
    ax.set_xticks(range(4)); ax.set_xticklabels(names); ax.set_ylim(0, 1.05); ax.set_ylabel("Nilai"); ax.set_title("Validitas deteksi (100 pertanyaan, 3 pengulangan; CI 95% bootstrap klaster)"); ax.legend(loc="lower right", fontsize=8); ax.grid(axis="y", alpha=.3)
    fig.tight_layout(); fig.savefig(FIG / "validasi_100q_3run_akurasi_sens_spes.pdf"); fig.savefig(FIG / "validasi_100q_3run_akurasi_sens_spes.png", dpi=200); plt.close(fig)
    fig, ax = plt.subplots(figsize=(7, 4)); s = R["sens"]; m = [s[u]["mean"] for u in UNITS]
    e = [[s[u]["mean"] - (R["GT"] + s[u]["lo_pp"] / 100) for u in UNITS], [(R["GT"] + s[u]["hi_pp"] / 100) - s[u]["mean"] for u in UNITS]]
    ax.bar(names, m, yerr=e, capsize=4, color=col); ax.axhline(R["GT"], color="k", ls="--", label=f"Kebenaran dasar ({R['GT']*100:.0f}%)")
    ax.set_ylim(0, 0.8); ax.set_ylabel("Rata-rata tingkat halusinasi terdeteksi (3 pengulangan)"); ax.set_title("Tingkat halusinasi terdeteksi vs kebenaran dasar"); ax.legend(); ax.grid(axis="y", alpha=.3)
    fig.tight_layout(); fig.savefig(FIG / "validasi_100q_3run_tingkat_halusinasi.pdf"); fig.savefig(FIG / "validasi_100q_3run_tingkat_halusinasi.png", dpi=200); plt.close(fig)
    p = P["panel"]; M = np.array([[p["TN"], p["FP"]], [p["FN"], p["TP"]]]); fig, ax = plt.subplots(figsize=(4.4, 3.8)); ax.imshow(M, cmap="Blues")
    for (i, j), v in np.ndenumerate(M): ax.text(j, i, str(v), ha="center", va="center", color="white" if v > M.max() / 2 else "black", fontsize=14)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["Tidak halusinasi", "Halusinasi"]); ax.set_yticks([0, 1]); ax.set_yticklabels(["Benar", "Halusinasi"]); ax.set_xlabel("Prediksi panel"); ax.set_ylabel("Kebenaran dasar"); ax.set_title("Matriks konfusi panel (1.200 keputusan)")
    fig.tight_layout(); fig.savefig(FIG / "lampiran_matriks_konfusi_panel_100q_3run.pdf"); fig.savefig(FIG / "lampiran_matriks_konfusi_panel_100q_3run.png", dpi=200); plt.close(fig)


def main():
    R = tr.main(); figures(R); P, C, P2, D3, I = R["P3"], R["C3"], R["P2"], R["D3"], R["integ"]; sens = R["sens"]; GT = R["GT"]
    pr = lambda x, nd=1: f"{x*100:.{nd}f}%"
    agree = R["agree"]; rt = R["rt"]
    # ---------- tables ----------
    t_main = md_table(["Unit", "Akurasi", "Sensitivitas", "Spesifisitas", "Presisi", "F1"], [[NAMES[u]] + [ci_s(P[u], C[u], k) for k in ("accuracy", "sensitivity", "specificity", "precision", "f1")] for u in UNITS])
    t_conf = md_table(["Unit", "TP", "FN", "FP", "TN", "FPR", "FNR", "Coverage", "ABSTAIN", "Gagal teknis"], [[NAMES[u], P[u]["TP"], P[u]["FN"], P[u]["FP"], P[u]["TN"], f(P[u]["FPR"], 3), f(P[u]["FNR"], 3), f(P[u]["coverage"], 3), P[u]["ABSTAIN"], P[u]["failures"]] for u in UNITS])
    t_run = md_table(["Unit", "Run", "Akurasi", "Sensitivitas", "Spesifisitas", "F1"], [[NAMES[u], r, f(R["perrun"][r][u]["accuracy"], 3), f(R["perrun"][r][u]["sensitivity"], 3), f(R["perrun"][r][u]["specificity"], 3), f(R["perrun"][r][u]["f1"], 3)] for u in UNITS for r in tr.RUNS])
    t_det = md_table(["Unit", "Deteksi parsial", "Deteksi penuh"], [[NAMES[u], ci_s(P[u], C[u], "partial_detect"), ci_s(P[u], C[u], "full_detect")] for u in UNITS])
    t_sev = md_table(["Unit", "Kebenaran dasar", "FAKTUAL", "SEBAGIAN", "PENUH", "ABSTAIN", "GAGAL"], [[NAMES[u], ["benar", "parsial", "penuh"][tv]] + [R["SC"][u][tv].get(c, 0) for c in ("FAKTUAL", "HALUSINASI_SEBAGIAN", "HALUSINASI_PENUH", "ABSTAIN", "FAILURE")] for u in UNITS for tv in (0, 1, 2)])
    t_v12 = md_table(["Unit", "V1 dikenali", "V2 dikenali"], [[NAMES[u], "%d/%d" % R["v12"][(u, "V1")], "%d/%d" % R["v12"][(u, "V2")]] for u in UNITS])
    cats = sorted({c for (_, c) in R["cat"]}); t_cat = md_table(["Kategori kesalahan"] + [NAMES[u] for u in UNITS], [[c] + ["%d/%d" % R["cat"][(u, c)] for u in UNITS] for c in cats])
    t_diff = md_table(["Perbandingan", "Metrik", "Selisih", "CI 95%"], [[f"Panel - {NAMES[j]}", k, f(v[0], 3), f"[{f(v[1], 3)}, {f(v[2], 3)}]"] for j in J for k, v in D3[j].items()])
    t_cmp = md_table(["Unit", "Metrik", "2 run", "3 run", "Lebar CI 2 run", "Lebar CI 3 run"], [[NAMES[u], k, f(P2[u][k], 3), f(P[u][k], 3), f(R["C2"][u][k][1] - R["C2"][u][k][0], 3), f(C[u][k][1] - C[u][k][0], 3)] for u in UNITS for k in ("accuracy", "sensitivity", "specificity")])
    # agreement tables
    ag_p = [a for a in agree if a["metric"].startswith("binary pairwise [PRIMARY")]; ag_r = {a["run"]: a for a in agree if a["metric"] == "binary alpha/AC1/Fleiss"}; ag_f = {a["run"]: a for a in agree if a["metric"] == "binary full agreement"}
    t_ag = md_table(["Run", "Pasangan", "n", "Kesepakatan", "Kappa Cohen"], [[a["run"], a["scope"], a["n"], pr(a["pct_agree"]), f(a["kappa"], 3)] for a in ag_p])
    t_ag3 = md_table(["Run", "Alfa Krippendorff", "Kappa Fleiss", "Kesepakatan penuh 3 juri"], [[r, f(ag_r[r]["alpha"], 3), f(ag_r[r]["fleiss"], 3), pr(ag_f[r]["pct_agree"])] for r in (1, 2, 3)])
    kap = [a["kappa"] for a in ag_p]; al = [ag_r[r]["alpha"] for r in (1, 2, 3)]; fl = [ag_r[r]["fleiss"] for r in (1, 2, 3)]; fa = [ag_f[r]["pct_agree"] for r in (1, 2, 3)]; pw = [a["pct_agree"] for a in ag_p]
    t_rng = md_table(["Ukuran", "Min", "Maks"], [["Kesepakatan berpasangan", pr(min(pw)), pr(max(pw))], ["Kappa Cohen berpasangan", f(min(kap), 3), f(max(kap), 3)], ["Alfa Krippendorff 3 juri", f(min(al), 3), f(max(al), 3)], ["Kappa Fleiss 3 juri", f(min(fl), 3), f(max(fl), 3)], ["Kesepakatan penuh", pr(min(fa)), pr(max(fa))]])
    # test-retest
    pairs = [r for r in R["rt"] if r["comparison"].startswith("run") ]
    t_rt = md_table(["Unit", "Pasangan run", "n cocok", "Kesepakatan [CI 95%]", "Kappa", "Label berubah", "Perubahan ABSTAIN"], [[NAMES[r["unit"]], r["comparison"], r["n_matched"], pr(r["pct_agree"]) + " [" + pr(R["rt_ci"][(r["unit"], (int(r["comparison"][3]) - 1, int(r["comparison"][-1]) - 1))][0]) + ", " + pr(R["rt_ci"][(r["unit"], (int(r["comparison"][3]) - 1, int(r["comparison"][-1]) - 1))][1]) + "]", f(r["kappa"], 3), r["binary_flips"], r["abstain_status_changes"]] for r in pairs])
    allr = {r["unit"]: r for r in R["rt"] if r["comparison"] == "all 3 runs"}
    t_rt3 = md_table(["Unit", "n", "Label biner sama di 3 run", "Label 4 kelas sama di 3 run", "Alfa", "Fleiss", "HR rata-rata", "SD", "Min", "Maks"], [[NAMES[u], R["cons"][u]["n"], pr(R["cons"][u]["same_binary_all3"]), pr(R["cons"][u]["same4_all3"]), f(allr[u]["alpha"], 3), f(allr[u]["fleiss"], 3), pr(allr[u]["rate_mean"]), f(allr[u]["rate_sd"] * 100, 2) + " pp", pr(allr[u]["rate_min"]), pr(allr[u]["rate_max"])] for u in UNITS])
    # method 4
    t_s = md_table(["Juri", "Run 1 HR", "Run 2 HR", "Run 3 HR", "Rata-rata", "SD", "GT", "Selisih (pp) [CI 95%]"], [[NAMES[u], pr(s["runs"][0]), pr(s["runs"][1]), pr(s["runs"][2]), pr(s["mean"]), f(s["sd"] * 100, 2) + " pp", pr(GT, 0), f"{s['diff_pp']:+.1f} [{s['lo_pp']:+.1f}, {s['hi_pp']:+.1f}]"] for u, s in sens.items()])
    t_s2 = md_table(["Juri", "Min", "Maks", "Delta per run (pp)"], [[NAMES[u], pr(s["min"]), pr(s["max"]), ", ".join(f"{(x-GT)*100:+.1f}" for x in s["runs"])] for u, s in sens.items()])
    t_l = md_table(["Juri dikeluarkan", "Run", "Aturan", "n evaluabel", "n dikecualikan", "Tingkat halusinasi", "GT bersyarat"], [[NAMES[l["left_out"]], l["run"], {"strict": "ketat (keduanya)", "lenient": "longgar (salah satu)"}[l["rule"]], l["n_eval"], l["n_excl"], pr(l["rate"]), pr(l["gt_cond"])] for l in R["lojo"]])
    lo_note = "ABSTAIN tidak muncul sehingga denominator evaluabel = 400 pada semua kasus dan GT bersyarat = 50%." if all(l["n_excl"] == 0 for l in R["lojo"]) else "Terdapat ABSTAIN; GT bersyarat dihitung pada himpunan evaluabel."
    head = "*Bukti pendukung untuk instrumen penilaian (juri) pada eksperimen utama (penurunan halusinasi melalui GraphRAG berbobot kepercayaan); bukan kontribusi penelitian tersendiri. Hanya data validasi 100 pertanyaan; hasil 384 pertanyaan tidak dicampur.*\n"
    # ---------- reports ----------
    write_text(REP / "validation_tables_100q_3runs.md", "# Validation tables: 100 questions x 3 runs\n\n" + head + f"\nCI 95% = bootstrap klaster tingkat pertanyaan (B=2000, seed 42; 100 pertanyaan dipilih ulang beserta seluruh varian, run, dan juri). 3 run digabung (1.200 prediksi per unit).\n\n## Validitas deteksi (gabungan 3 run)\n{t_main}\n\n## Konfusi biner dan cakupan\n{t_conf}\n\n## Per run\n{t_run}\n\n## Deteksi per tingkat kesalahan\n{t_det}\n\n## Matriks konfusi severitas (3 run)\n{t_sev}\n\n## Jawaban benar: V1 vs V2 dikenali\n{t_v12}\n\n## Deteksi per kategori kesalahan (terdeteksi/valid)\n{t_cat}\n\n## Panel vs juri tunggal (selisih berpasangan, bootstrap klaster)\n{t_diff}\n")
    write_text(REP / "inter_judge_agreement_100q_3runs.md", f"# Inter-judge agreement: 100 questions, per run\n\n{head}\nKesepakatan biner (halusinasi = SEBAGIAN/PENUH) pada himpunan bersama (tanpa ABSTAIN). Fungsi statistik asli (alfa, Fleiss, Cohen) dipakai ulang.\n\n## Berpasangan\n{t_ag}\n\n## Tiga juri\n{t_ag3}\n\n## Rentang\n{t_rng}\n\nKesepakatan tinggi tidak membuktikan ketepatan: juri dapat sepakat tetapi sama-sama keliru, dan Llama berbeda dari dua lainnya terutama karena menandai jauh lebih sedikit jawaban.\n")
    write_text(REP / "test_retest_100q_3runs.md", f"# Test-retest consistency: 100 questions, 3 runs\n\n{head}\n## Berpasangan (CI 95% bootstrap klaster pada kesepakatan)\n{t_rt}\n\n## Konsistensi tiga run (dibedakan dari kesepakatan berpasangan)\n{t_rt3}\n\nKesepakatan berpasangan membandingkan dua run; kolom \"sama di 3 run\" mensyaratkan label identik pada ketiganya sehingga lebih ketat. Alfa/Fleiss tiga run dihitung pada tiga pengulangan sebagai tiga rater. Kolom HR = tingkat halusinasi terdeteksi per run (rata-rata, SD, min, maks atas 3 run). Repeatabilitas bukan akurasi: Llama paling konsisten sekaligus paling tidak sensitif.\n")
    write_text(REP / "judge_sensitivity_validation_100q_3runs.md", f"# Judge sensitivity on the validation set (100 questions, 3 runs)\n\n{head}\nHR_j = proporsi jawaban yang ditandai halusinasi oleh juri j (dari 400 varian); GT = {pr(GT,0)} (200 dari 400). Delta = HR - GT. CI 95% selisih rata-rata 3 run vs GT: bootstrap klaster tingkat pertanyaan.\n\n{t_s}\n\n{t_s2}\n\n## Leave-one-judge-out (eksploratif, tanpa panggilan API, tidak mengubah panel resmi)\n{t_l}\n\n{lo_note} Aturan ketat = halusinasi jika kedua juri tersisa menandai; longgar = jika salah satu menandai. Analisis ini eksploratif dan tidak dipakai mengubah panel resmi.\n")
    best = max(("llama", "deepseek", "qwen3-235b", "panel"), key=lambda u: P[u]["accuracy"])
    sd_pairs = [r["pct_agree"] for r in pairs]
    summ = f"""# LLM-as-a-Judge validation: consolidated report (100 questions x 3 runs)

{head}
Laporan dua run historis dipertahankan (`validation_summary_100q.md`, dll.). Tabel rinci: `validation_tables_100q_3runs.md`, `inter_judge_agreement_100q_3runs.md`, `test_retest_100q_3runs.md`, `judge_sensitivity_validation_100q_3runs.md`, `api_usage_run3.md`.

## A. Configuration
Juri: Llama-3.3-70B-Instruct-Turbo (FP8), DeepSeek-V3.2 (reasoning off), Qwen3-235B-A22B-Instruct-2507; panel resmi (median 2-dari-3); judge-v2.3, suhu 0, kontrak jawaban-diterima, parser pv2.3-1, blinding blind-v3, tanpa seed/top_p; semua tidak berubah. Dataset beku 100 pertanyaan / 400 varian (200 benar, 100 parsial, 100 penuh), hash dataset `02f70204...`. 3 run: Run 1-2 (2.400 prediksi) dipakai ulang tanpa perubahan, Run 3 (1.200) dijalankan baru dengan inferensi segar dan run id pada cache key.

## B. Integrity checks
- Prediksi individual: **{I['predictions']}** (2.400 lama + 1.200 baru); keputusan panel 1.200. Pertanyaan {I['questions']}, varian {I['ids']}; kebenaran dasar benar/parsial/penuh = {I['gt'][0]}/{I['gt'][1]}/{I['gt'][2]}.
- Kegagalan teknis: **{I['failures']}**; ABSTAIN: **{I['abstain']}**; cakupan 100%.
- Biaya Run 3: **{I['cost3']:.2f} USD** ({I['attempts3']} percobaan berbayar; cap 6 USD); ketidakcocokan model yang disajikan: {I['mismatch3']}; reasoning terdeteksi: {I['reasoning3']}.
- Regresi: perhitungan ulang Run 1-2 dengan kode tiga-run menghasilkan titik estimasi dan CI yang identik dengan hasil dua-run tersimpan (selisih absolut maksimum {R['reg_max']:.2g}).

## C. Method 1: controlled injection (3 run digabung; CI 95% bootstrap klaster)
{t_main}

- Panel: akurasi {ci_s(P['panel'], C['panel'], 'accuracy')}, sensitivitas {ci_s(P['panel'], C['panel'], 'sensitivity')}, spesifisitas {ci_s(P['panel'], C['panel'], 'specificity')}. Konfusi biner panel (3 run): TN {P['panel']['TN']}, FP {P['panel']['FP']}, FN {P['panel']['FN']}, TP {P['panel']['TP']}.
- Deteksi parsial vs penuh (panel): {ci_s(P['panel'], C['panel'], 'partial_detect')} vs {ci_s(P['panel'], C['panel'], 'full_detect')}.
- Akurasi tertinggi: {NAMES[best]} ({f(P[best]['accuracy'],3)}). Panel vs juri tunggal (akurasi): {', '.join(f'{NAMES[j]} {D3[j]["accuracy"][0]:+.3f} [{D3[j]["accuracy"][1]:+.3f}, {D3[j]["accuracy"][2]:+.3f}]' for j in J)}; panel tidak lebih akurat daripada juri tunggal terbaik kecuali CI menunjukkan sebaliknya.
- V1 vs V2 (jawaban benar dikenali): panel {R['v12'][('panel','V1')][0]}/{R['v12'][('panel','V1')][1]} vs {R['v12'][('panel','V2')][0]}/{R['v12'][('panel','V2')][1]} (eksploratif).

## D. Method 2: inter-judge agreement (per run)
Kappa berpasangan {f(min(kap),2)}-{f(max(kap),2)}; alfa Krippendorff tiga juri {f(min(al),2)}-{f(max(al),2)}; Fleiss {f(min(fl),2)}-{f(max(fl),2)}; kesepakatan penuh {pr(min(fa))}-{pr(max(fa))}. Kesepakatan bukan akurasi.

## E. Method 3: test-retest
Kesepakatan biner berpasangan antar run {pr(min(sd_pairs))}-{pr(max(sd_pairs))} (semua unit, semua pasangan). Konsistensi tiga run (label biner sama di ketiga run): {', '.join(f'{NAMES[u]} {pr(R["cons"][u]["same_binary_all3"])}' for u in UNITS)}. Kesepakatan berpasangan lebih longgar daripada konsistensi tiga run. Repeatabilitas bukan akurasi.

## F. Method 4: judge sensitivity (set validasi, GT {pr(GT,0)})
{t_s}

Seluruh juri mendeteksi lebih sedikit halusinasi daripada kebenaran dasar (HR di bawah 50%), konsisten dengan sensitivitas terbatas; selisih terhadap GT dan CI di atas. Leave-one-judge-out (eksploratif): lihat laporan sensitivitas.

## G. Dua run vs tiga run (deskriptif)
{t_cmp}

Run 3 mempersempit CI sedikit tetapi tidak mengubah gambaran utama; tambahan run tidak meningkatkan akurasi juri dan tidak menghilangkan bias, hanya mengurangi variasi pengulangan. Pengulangan bukan sampel independen: unit independen tetap 100 pertanyaan, sehingga lebar CI terutama ditentukan jumlah pertanyaan.

## H. Overall assessment
Panel bersifat konservatif: spesifisitas {f(P['panel']['specificity'],2)} dengan sensitivitas {f(P['panel']['sensitivity'],2)}, sehingga jawaban yang ditandai hampir pasti keliru tetapi sekitar separuh kesalahan sisipan, terutama yang parsial, tidak terdeteksi. Tingkat halusinasi absolut dari juri ini kemungkinan lebih rendah daripada tingkat sebenarnya; validasi ini tidak menunjukkan apakah kekurangan deteksi sama di semua kondisi. Tingkat halusinasi resmi tidak dikoreksi.

## I. Limitations
- Run 3 diputuskan setelah hasil dua run diketahui (post hoc); target tiga run ditetapkan sebelum melihat Run 3. Run 3 final; tidak ada run tambahan.
- Perluasan 30 ke 100 pertanyaan juga post hoc; penyaringan condong ke pertanyaan dengan klaim yang dapat diverifikasi objektif; sampel tidak mewakili seluruh SORD; tingkat penerimaan sampel (5,6% awal vs 15,7% tambahan) mencerminkan upaya pemeriksaan yang berbeda.
- Halusinasi sintetis; prevalensi 50% sehingga presisi tidak dapat dialihkan ke data utama.
- Varian per pertanyaan dan pengulangan saling bergantung; CI bootstrap klaster tingkat pertanyaan.
- Rubrik berbasis referensi mungkin tidak menandai kesalahan terverifikasi yang tidak dibantah referensi (dugaan, belum terbukti); V2 sedikit lebih sering ditandai daripada V1 (eksploratif).
- Satu penyedia dan satu snapshot model; hasil tidak menetapkan akurasi juri pada seluruh SORD.
"""
    write_text(REP / "validation_summary_100q_3runs.md", summ)
    ring = f"""# Ringkasan Validasi LLM-as-a-Judge (100 Pertanyaan, 3 Pengulangan)

*Validasi ini merupakan bukti pendukung bagi instrumen penilaian pada eksperimen utama (penurunan halusinasi melalui GraphRAG berbobot kepercayaan), bukan kontribusi penelitian tersendiri.*

## Konfigurasi Validasi
Tiga juri LLM (Llama-3.3-70B-Instruct-Turbo, DeepSeek-V3.2 tanpa mode penalaran, Qwen3-235B-A22B-Instruct-2507) dan panel resmi (median dua dari tiga) menilai 400 varian jawaban dari 100 pertanyaan SORD (200 benar, 100 halusinasi parsial, 100 halusinasi penuh; setiap fakta diverifikasi independen). Setiap varian dinilai tiga kali oleh setiap juri (3.600 prediksi individual, 1.200 keputusan panel) dengan prompt judge-v2.3, suhu 0, dan agregasi panel yang tidak berubah. Pengulangan ketiga bersifat final dan diputuskan setelah hasil dua pengulangan diketahui. Seluruh prediksi selesai ({I['failures']} kegagalan teknis, {I['abstain']} ABSTAIN). Selang kepercayaan 95% memakai bootstrap klaster tingkat pertanyaan karena varian dan pengulangan tidak independen.

## Hasil Validasi
**Validitas deteksi.** Spesifisitas panel {ci_s(P['panel'], C['panel'], 'specificity')}, sensitivitas {ci_s(P['panel'], C['panel'], 'sensitivity')}, akurasi {ci_s(P['panel'], C['panel'], 'accuracy')}, F1 {f(P['panel']['f1'],2)}. Sensitivitas juri: Llama {f(P['llama']['sensitivity'],2)}, DeepSeek {f(P['deepseek']['sensitivity'],2)}, Qwen {f(P['qwen3-235b']['sensitivity'],2)}. Kesalahan parsial jarang terdeteksi (panel {f(P['panel']['partial_detect'],2)}), kesalahan penuh lebih sering ({f(P['panel']['full_detect'],2)}). Akurasi tertinggi: {NAMES[best]} ({f(P[best]['accuracy'],2)}); panel tidak otomatis paling akurat.

**Kesepakatan antarjuri (per pengulangan).** Kappa berpasangan {f(min(kap),2)}-{f(max(kap),2)}; alfa Krippendorff tiga juri {f(min(al),2)}-{f(max(al),2)}; kesepakatan penuh {pr(min(fa))}-{pr(max(fa))}. Kesepakatan tinggi tidak membuktikan ketepatan.

**Konsistensi uji-ulang.** Kesepakatan biner berpasangan antar pengulangan {pr(min(sd_pairs))}-{pr(max(sd_pairs))}; label biner identik pada ketiga pengulangan: {', '.join(f'{NAMES[u]} {pr(R["cons"][u]["same_binary_all3"])}' for u in UNITS)}. Konsistensi bukan akurasi.

**Sensitivitas juri.** Tingkat halusinasi terdeteksi (rata-rata 3 pengulangan) terhadap kebenaran dasar 50%: {', '.join(f'{NAMES[u]} {pr(s["mean"])} ({s["diff_pp"]:+.1f} pp)' for u, s in sens.items())}. Seluruh juri berada di bawah kebenaran dasar.

## Implikasi Hasil Validasi
Instrumen penilaian bersifat konservatif: jawaban yang ditandai hampir pasti keliru, tetapi sekitar separuh kesalahan sisipan (terutama parsial) tidak terdeteksi, sehingga tingkat halusinasi absolut kemungkinan lebih rendah daripada tingkat sebenarnya. Perbandingan antar-kondisi bermakna hanya bila kegagalan deteksi serupa antar kondisi, yang tidak dapat dipastikan di sini. Tingkat halusinasi resmi tidak dikoreksi. Keterbatasan: perluasan data dan pengulangan ketiga diputuskan post hoc; sampel condong ke pertanyaan dengan klaim yang dapat diverifikasi dan tidak mewakili seluruh SORD; halusinasi bersifat sintetis dengan prevalensi 50%; satu penyedia dan satu snapshot model; pengulangan tambahan tidak meningkatkan akurasi maupun menghilangkan bias, hanya memperjelas stabilitas.
"""
    write_text(REP / "ringkasan_tesis_100q_3runs_id.md", ring)
    print("reports written; regression max diff", R["reg_max"])


if __name__ == "__main__":
    main()
