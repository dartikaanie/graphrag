#!/usr/bin/env bash
# archive_plan.sh -- daftar `git mv` ke folder archived/ (BELUM dijalankan).
#
# Cara pakai (dari akar repo):
#   bash archive_plan.sh            # DRY-RUN: hanya mencetak perintah, tidak mengubah apa pun
#   APPLY=1 bash archive_plan.sh    # menjalankan git mv (tier 1 dan tier 2)
#   APPLY=1 TIER2=0 bash archive_plan.sh   # hanya tier 1
#
# Struktur di dalam archived/ meniru path asli, jadi mudah dikembalikan:
#   git mv archived/<path-asli> <path-asli>
#
# Tidak ada isi file yang diubah. Setiap item sudah dicek: tidak diimpor/dirujuk
# oleh code Python/TypeScript aktif (lihat catatan per item).
set -euo pipefail
cd "$(dirname "$0")"

APPLY="${APPLY:-0}"
TIER2="${TIER2:-1}"

mv_item() {
  local src="$1" dst="archived/$1"
  if [ ! -e "$src" ]; then echo "SKIP (tidak ada): $src"; return; fi
  if [ "$APPLY" = "1" ]; then
    mkdir -p "$(dirname "$dst")"
    git mv -- "$src" "$dst"
    echo "MOVED: $src -> $dst"
  else
    echo "git mv -- \"$src\" \"$dst\""
  fi
}

echo "### TIER 1 -- aman: tidak ada referensi dari code aktif"

# Log sementara dari watcher (isi: error path hilang, progres 0/384, timestamp)
mv_item "watch_20261104-113816"
mv_item "watch_20261201-184942"

# Skrip root yang tidak diimpor/dirujuk file lain (tidak ada di menu run.py)
mv_item "audit_parquet_usage.py"
mv_item "compare_condition_c_runs.py"   # hanya disebut di docs lama

# JSON lampiran di root; hanya disebut sebagai catatan di report/dashboard_audit.md
mv_item "panel_lampiran.json"
mv_item "panel_lampiran_raw.json"

# Backup registry lama (registry aktif: results/run_registry.json)
mv_item "results/run_registry.backup_20261104T221255.json"
mv_item "results/run_registry.backup_20261118T022627.json"
mv_item "results/run_registry.backup_20261118T034806.json"

# Output stdout smoke test (CSV/JSON smoke/ dan smoke2/ DIBIARKAN, dipakai smoke_vs_smoke2.csv)
mv_item "bench_latency/smoke_stdout.txt"
mv_item "bench_latency/smoke2_stdout.txt"

# Skrip evaluasi tanpa importer maupun test (hanya disebut sebagai rencana di docs)
mv_item "llm/evaluation/judge_sanity_check.py"

# Brief kerja agent di llm_validation/work (folder work/ sendiri DIBIARKAN: packets/ dibaca packet.py & merge.py)
mv_item "llm_validation/work/AGENT_BRIEF.md"
mv_item "llm_validation/work/FIX_BRIEF.md"
mv_item "llm_validation/work/REVIEW_BRIEF.md"
mv_item "llm_validation/work/COMMIT_LIMIT.txt"

if [ "$TIER2" = "1" ]; then
echo
echo "### TIER 2 -- aman untuk code, tapi ada kutipan nama file di komentar/dokumen yang jadi usang"

# Prompt kerja agent (bukan dokumentasi tesis). Beberapa komentar code menyebut
# 'docs/agent_prompt_*.md' sebagai asal fitur; teks komentar tidak diubah.
mv_item "docs/Agent Prompt leakage review and expansion.md"
mv_item "docs/Agent prompt grounding factor ui.md"
mv_item "docs/Agent prompt llm judge.md"
mv_item "docs/agent_prompt_c_amendment6_logscore.md"
mv_item "docs/agent_prompt_c_retrieval_v3_devset.md"
mv_item "docs/agent_prompt_data_leakage.md"
mv_item "docs/agent_prompt_judge_results_export.md"
mv_item "docs/agent_prompt_phase2_judge_ui.md"
mv_item "docs/agent_prompt_ui_process_page.md"

# Instruksi awal validasi judge (dirujuk dari llm_validation/PLAN.md sebagai sumber)
mv_item "llm_as_judge_validation"

# Smoke run 3 pertanyaan (n=3), hanya muncul di log run
mv_item "results/c_v5_devlarge_smoke"
fi

echo
if [ "$APPLY" = "1" ]; then
  echo "Selesai. Tinjau: git status ; commit: git commit -m 'archive unused files'"
else
  echo "DRY-RUN selesai. Jalankan dengan APPLY=1 untuk mengeksekusi."
fi
