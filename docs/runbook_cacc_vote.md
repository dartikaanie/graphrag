# Runbook: reclassify C-Acc, generate and judge C-Acc+Vote (Amendment 20)

Nothing in this file has been run. Every command is meant to be pasted from the **repo root**. Where a command must run inside
`llm/c_graphrag` it is wrapped in a subshell `( cd ... && ... )` so your shell stays at the root.
Code state this runbook was written against: HEAD `1c8372a` (gates and registry status `main` from `3fb62b1`, per-cell secondary-panel files, dashboard glob and
`main_cells_report.py` from `1c8372a`).

Run the steps **in order and one at a time**; read "check afterwards" before going on. Stop at the first surprise.

---

## 0. Pre-run checklist

| Check | Command / action | Expected |
|---|---|---|
| Shell in the repo root | `cd "/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag" && pwd` | the repo root |
| Python (no venv in this repo) | `export PY=~/.pyenv/versions/3.10.9/bin/python && $PY --version` | `Python 3.10.9` |
| Git state | `git log --oneline -1 && git status --short` | HEAD `1c8372a` (or a later commit that only adds docs); only `run_history.jsonl`, logs, the dev retrieval-only runs, `docs/*.md` and `watch_*` may be dirty. **Do not commit anything between the start of step 2 and its end**: a test-split resume is refused when HEAD changed. |
| T7 Shield connected | `ls /Volumes` and `df -h /Volumes/* \| grep -i t7` | the T7 Shield volume is listed with free space. The KG/FAISS cache path is `KG_WORKSPACE_DIR` in `.env`: `grep '^KG_WORKSPACE_DIR=' .env` then `ls "<that path>"` must list the cache files. Do not open or edit `.env`. |
| Neo4j `graphrag` running | see snippet below | `Answer nodes: 725795` and no connection error |
| Ollama | not needed (OpenAI generation, DeepInfra judges) | nothing to start |
| Finder closed on `logs/` and `results/` | quit every Finder window showing `logs/`, `results/`, `llm/c_graphrag/results/` | Finder/iCloud preview was probably behind the harmless "file is empty after 384 records" warning (the file size read as 0 while the run was writing); keep those folders closed during step 2 |
| Disk space | `df -h . && du -sh llm/c_graphrag/results results` | at least 5 GB free (this run adds well under 100 MB; the embedding cache `llm/c_graphrag/embedding_cache.sqlite3*` grows a little) |
| Disk monitor (separate terminal, optional) | `while true; do date +%T; df -h . \| tail -1; sleep 60; done` | free space flat |
| OpenAI credit | platform.openai.com > Billing | at least $1 (this run needs about $0.21) |
| DeepInfra credit | deepinfra.com dashboard, and the ledger: `$PY -m llm.run_registry show` | dashboard credit at least $2.5; ledger `remaining` about 3.555 USD (needs about $1.9 for everything below) |
| Prevent sleep | prefix long commands with `caffeinate -i` (used below) | the Mac does not sleep mid-run |

Neo4j check (read-only):

```bash
$PY - <<'EOF'
import sys
sys.path.insert(0, "llm/c_graphrag"); sys.path.insert(0, ".")
from dotenv import load_dotenv; load_dotenv(".env")
import c_graphrag as cg
d, db = cg.connect_neo4j(lambda *a, **k: None)
with d.session(database=db) as s:
    print("database:", db)
    print("Answer nodes:", s.run("MATCH (a:Answer) RETURN count(a) AS n").single()["n"])
    print("Answers without score:", s.run("MATCH (a:Answer) WHERE a.score IS NULL RETURN count(a) AS n").single()["n"])
d.close()
EOF
```

Shared shell variables used below (paste once per terminal):

```bash
export PY=~/.pyenv/versions/3.10.9/bin/python
export RUN_CACC='llm/c_graphrag/results/ablation_cv2_binarytrust_test/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_binarytrust_v3_7048606315.jsonl'
export RUN_CV2='results/c_v2_posthoc_test/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_v3_dc94ff58f6.jsonl'
```

Snapshot of the existing files, to prove afterwards that nothing else was touched:

```bash
shasum -a 256 "$RUN_CACC" "$RUN_CV2" \
  results/ablation_cv2_panel/panel_ablation_cv2_binarytrust.jsonl results/posthoc_cv2_panel/panel_posthoc_cv2.jsonl \
  > results/main_cells_snapshot_before.sha256 && cat results/main_cells_snapshot_before.sha256
```

Expected: four lines; the first starts `158cb12415c6147c...6586`. (`results/` is gitignored; the file stays local.)

---

## 1. Back up the registry, reclassify C-Acc (`C-92b3dad87c`)

Runtime: seconds. Cost: none. This edits only `results/run_registry.json`; no run file is touched.

```bash
cp results/run_registry.json results/run_registry.backup_$(date +%Y%m%dT%H%M%S).json && ls -l results/run_registry.backup_*
```

```bash
$PY -m llm.run_registry reclassify \
  condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_binarytrust_v3_7048606315 \
  'panel_ablation_cv2_binarytrust@2026-11-04T04:01:45' \
  'panel_ablation_cv2_binarytrust@2026-11-04T07:09:41' \
  --note 'chosen after the C-v2 test results, post-hoc; same run, same file, same hash 7048606315'
```

Expected output (three lines):

```
[reclassified] condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_binarytrust_v3_7048606315 ablation -> main
[reclassified] panel_ablation_cv2_binarytrust@2026-11-04T04:01:45 ablation -> main
[reclassified] panel_ablation_cv2_binarytrust@2026-11-04T07:09:41 ablation -> main
```

(The two `@...` entries are the registered hallucination-panel judge runs of C-Acc, the original and the one-call resume.)
A `[REFUSED]` line means nothing was changed (the command is all-or-nothing).

Verify:

```bash
$PY - <<'EOF'
import json, hashlib
reg = json.load(open("results/run_registry.json"))
for e in reg["runs"]:
    if "binarytrust" in json.dumps(e.get("files")):
        print(e["status"], "|", e["kind"], "|", e["run_id"], "|", (e.get("reclassified") or {}).get("note"))
f = "llm/c_graphrag/results/ablation_cv2_binarytrust_test/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_binarytrust_v3_7048606315.jsonl"
m = json.load(open(f + ".manifest.json"))
print("config_hash:", m["config_hash"], "| sha256:", hashlib.sha256(open(f, "rb").read()).hexdigest())
EOF
$PY -m llm.run_registry show
```

Expected: three lines with status `main` and the note; `config_hash: 7048606315`; sha256 `158cb12415c6147ca0cc3b04df73904047edb638158721d2a8b15754ad356586`;
`show` lists `'main': 3` and `'ablation': 0`.
Dashboard: History still lists the run (variant badge "C-Acc").

---

## 2. Generate C-Acc+Vote (n = 384)

Runtime: about 35-40 minutes (C-Acc took 36 min). Cost: about $0.21 on OpenAI. Output goes to `llm/c_graphrag/results/main_cells/cacc_vote/`.
It is launched from `llm/c_graphrag` because the output path is stored relative to that folder, which is how the History page finds it.

```bash
( cd llm/c_graphrag && caffeinate -i $PY c_graphrag.py \
    --provider openai --model gpt-4o-mini --sample-split test --n-sample 384 --seed 42 \
    --c-retrieval-version v5 --alpha 0.25 --require-grounding \
    --vote-trust --allow-main-cell \
    --output-dir results/main_cells/cacc_vote )
```

Leakage is the default `thread` (from `.env`/`LeakageSettings`); the gate refuses any other mode, so no flag is needed.

Expected: a line `[config] MAIN C cell C-Acc+Vote (alpha=0.25, n=384, Amendment 20): post-hoc evidence, not an official run; register it with ...`,
then `[1/384] ... [384/384]` progress lines with `anchors=3 context=5`, and at the end the summary block (`Total pertanyaan diproses : 384`, citation
rates, retrieval latency about 1.2-2 s) and
`Hasil lengkap tersimpan -> results/main_cells/cacc_vote/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_votetrust_v3_<hash>.jsonl`.
Any `[ERROR]` from the gate (exit code 2) means nothing ran; read it, do not work around it.
A line `[WARN] ... is empty after 384 records -- rewriting them from memory` is the known harmless warning (see the check below).

**If it stops** (Ctrl-C, sleep, network, API error): run the **identical command again**. The run resumes by itself: it keeps the existing file, cuts a torn
last line and skips question ids that are already present (`[resume] N pertanyaan sudah diproses sebelumnya`). Conditions: the **same HEAD commit and
the same frozen-parameter hash** as the first invocation (do not commit or pull in between), the same `--output-dir`. If it answers
`ResumeRefused`, do not edit anything: go to Rollback > "generation stopped and cannot resume".

Locate the file and check it:

```bash
export RUN_VOTE=$(ls llm/c_graphrag/results/main_cells/cacc_vote/condition_c_*_votetrust_v3_*.jsonl | grep -v -e invocations -e manifest)
echo "$RUN_VOTE"
$PY - "$RUN_VOTE" <<'EOF'
import json, sys, collections
R = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
print("records:", len(R), "| unique question ids:", len({r["question_id"] for r in R}))
c = R[0]["config"]
print("config:", {k: c.get(k) for k in ("vote_trust", "binary_trust", "alpha", "c_retrieval_version", "leakage", "n_sample", "require_grounding")}, c["v5"])
print("config_hash:", {r["config_hash"] for r in R})
print("leakage.mode per record:", dict(collections.Counter((r.get("leakage") or {}).get("mode") for r in R)))
print("records with eval question or accepted answer in the context:",
      sum(any(int(i["question_id"]) == int(r["question_id"]) or int(i["answer_id"]) == int(r["accepted_answer_id"])
              for i in r["retrieved_context"]) for r in R))
print("records with excluded questions >= 1 and excluded answers >= 1:",
      sum(((r.get("leakage") or {}).get("n_excluded_q", 0) >= 1 and (r.get("leakage") or {}).get("n_excluded_a", 0) >= 1) for r in R))
print("finish_reason:", dict(collections.Counter(r.get("finish_reason") for r in R)), "| empty answers:", sum(not (r.get("llm_answer") or "").strip() for r in R))
print("context items per record:", dict(collections.Counter(len(r["retrieved_context"]) for r in R)))
EOF
```

Expected: `records: 384 | unique question ids: 384`; `vote_trust True`, `binary_trust None`, `alpha 0.25`, `v5` with
`'answer_weight': '0.7*accepted+0.3*norm_log(score;P99_A=46.0)'` and `'filter': 'none'`; one config hash; `leakage.mode: {'thread': 384}`;
**0** records with the evaluation question or its accepted answer in the context; 384 records with excluded counts >= 1;
`finish_reason {'stop': 384}`, 0 empty answers, context items `{5: 384}` (a few records with fewer than 5 are possible and not an error).
The per-query leakage assertion (`assert_no_leakage`, `llm/common/leakage.py`) runs inside the loop and **aborts the run with `LeakageError`** if
it ever fails, so a completed 384-record file means it passed for every query; the 0 above is the independent re-check from the stored contexts.
The "empty after N records" warning is harmless if this check shows 384 parseable records (it was for C-Acc).

---

## 3. Register the run and verify

Registration is **not automatic**. Runtime: seconds. Cost: none.

```bash
$PY -m llm.run_registry register --status main "$RUN_VOTE"
```

Expected: `[registered] condition_c_..._votetrust_v3_<hash> (main, C, grounding True, alpha 0.25, n 384, $0.2...)`.
A `[REFUSED]` line lists which frozen value differs (it checks exactly one weight switch, filter `none`, alpha 0.25, n 384, grounded, leakage thread,
test split, per-answer timing).

Verify and prove that no other cell's file changed:

```bash
$PY -m llm.run_registry show
$PY - "$RUN_VOTE" <<'EOF'
import json, sys
reg = json.load(open("results/run_registry.json"))
f = sys.argv[1]
m = json.load(open(f + ".manifest.json"))
print("manifest config_hash:", m["config_hash"], "| commit:", m["git"]["commit_sha"][:7], "| dirty:", m["git"]["dirty"], m["git"].get("changed_paths"))
print("graph trustScoreVersion:", (m.get("graph") or {}).get("trustScoreVersion"))
for e in reg["runs"]:
    if e["run_id"].endswith(m["config_hash"]):
        print(e["status"], e["kind"], e["condition"], e["alpha"], e["n"], e["run_id"])
EOF
shasum -a 256 -c results/main_cells_snapshot_before.sha256
```

Expected: `show` lists `'main': 4`; the manifest hash equals the hash in the filename and differs from `7048606315`, `dc94ff58f6` and `a1c5494fee`;
the registry line says `main C 0.25 384`; **every line of the `shasum -c` prints `OK`**.

---

## 4. Hallucination + faithfulness panel for C-Acc+Vote

One panel run produces both metrics (faithfulness and citation support come from the same judge records). Output
`results/main_cells_panel/panel_main_cacc_vote.jsonl` (+ `_panel.jsonl`, `_failures.jsonl`).

**4a. Dry run (no API call)** shows the exact projection:

```bash
$PY llm/evaluation/judge_panel.py --run-files "$RUN_VOTE" --out results/main_cells_panel/panel_main_cacc_vote.jsonl \
  --panel panel-v2 --judge-version judge-v2.3 --allow-main-cell --concurrency 6 --max-cost-usd 2.5 --dry-run
```

Expected: `[main] main C cell accepted without --official ...`, `384 items x 3 judges: 1152 calls to make, 0 cached`,
`[registry] 1 main run(s); DeepInfra budget remaining $3.55..., projected $2.39...` and exit 0. The projected figure is a **conservative bound** (maximum
output tokens, lengths estimated from text); the C-Acc panel projected $2.3954 and actually cost **$1.3637**. Report the exact printed number to me
before going on. `[ABORT]` / `[ERROR]` means the guard refused (the projection must be at most `--max-cost-usd` and at most the ledger's remaining budget).

**4b. Real run:** the same command without `--dry-run`.

```bash
caffeinate -i $PY llm/evaluation/judge_panel.py --run-files "$RUN_VOTE" --out results/main_cells_panel/panel_main_cacc_vote.jsonl \
  --panel panel-v2 --judge-version judge-v2.3 --allow-main-cell --concurrency 6 --max-cost-usd 2.5
```

Runtime: about 3-4 hours for 1152 calls (the C-Acc panel was about 70 % done after 2.5 h); the output file grows during the run, the terminal stays
quiet until the end. Cost: about **$1.36** (hard cap $2.5; calls that could exceed it are not made).

Check afterwards:
- end of the log: `[ledger] ... added $1.3...`, `[registry] judge run panel_main_cacc_vote@... registered (main)`, and
  `[identity][main] {... "records": 1152, "unique_question_judge_pairs": 1152, "expected_records": 1152, "ids_equal_test_list": true, ... "ok": true}` then `[identity][main] OK`.
- If it says `MISMATCH` with `records: 1151` (a judge call timed out, as happened once for C-Acc): run the **same command again**; it makes only the missing
  call(s) (`1 calls to make, 1151 cached`) and the identity line becomes OK. The failures file may keep the old failed attempt; that is expected.
- `wc -l results/main_cells_panel/panel_main_cacc_vote.jsonl` is 1152 and `..._panel.jsonl` is 384.
- `$PY -m llm.run_registry show`: `remaining` dropped by about 1.36.

---

## 5. Answer relevance and context relevance

`secondary_panel.py` is a dry run unless `--run` is given. Each main cell now writes its **own files** in `results/main_cells_panel/` (the cell name comes from
the run file's own config), so no `--out-dir` is needed:

| cell | answer relevance | context relevance |
|---|---|---|
| C-Acc+Vote | `ansrel_panel_main_cacc_vote.jsonl` (+ `_panel`, `_failures`) | `ctxrel_panel_main_cacc_vote.jsonl` (+ `_panel`, `_failures`) |
| C-Acc | `ansrel_panel_main_cacc.jsonl` | `ctxrel_panel_main_cacc.jsonl` |

Reclassification (step 1) and registration (step 3) must be done first. Triples already judged in the official, the earlier post-hoc or the **other main
cell's** context-relevance file are reused at cost 0 (so run C-Acc+Vote first, then C-Acc: its 53 missing triples may already be covered).

### 5.1 C-Acc+Vote

```bash
# answer relevance: dry run, then real
$PY llm/evaluation/secondary_panel.py --metric ansrel --run-files "C=$RUN_VOTE" --allow-main-cell
caffeinate -i $PY llm/evaluation/secondary_panel.py --metric ansrel --run-files "C=$RUN_VOTE" --allow-main-cell --run --max-cost-usd 0.40

# context relevance: dry run, then real (already-judged triples are reused)
$PY llm/evaluation/secondary_panel.py --metric ctxrel --run-files "C=$RUN_VOTE" --allow-main-cell
caffeinate -i $PY llm/evaluation/secondary_panel.py --metric ctxrel --run-files "C=$RUN_VOTE" --allow-main-cell --run --max-cost-usd 0.40
```

Expected: ansrel plan = 384 x 3 = 1152 calls, about **$0.20**, about 30-60 min. ctxrel prints
`[cache] N triple(s) already judged by the official / post-hoc / other main-cell ctxrel panel: reused` and plans only the new triples x 3 judges, about **$0.10**
(roughly 150-200 new triples; if the dry run projects more than about $0.30, stop and tell me; the worst case, every triple new, is about $1.05).
Check afterwards: `[identity][main] OK` for each stage; `results/main_cells_panel/ansrel_panel_main_cacc_vote.jsonl` and `ctxrel_panel_main_cacc_vote.jsonl` (+ `_panel.jsonl`)
exist; cached records carry `cached_from` and cost 0; `show` lists the extra judge runs under `main`; the dashboard (History > the run > evaluation) shows both metrics.

### 5.2 C-Acc (`C-92b3dad87c`): answer relevance and the 53 missing context-relevance triples only

```bash
$PY llm/evaluation/secondary_panel.py --metric ansrel --run-files "C=$RUN_CACC" --allow-main-cell
caffeinate -i $PY llm/evaluation/secondary_panel.py --metric ansrel --run-files "C=$RUN_CACC" --allow-main-cell --run --max-cost-usd 0.40

$PY llm/evaluation/secondary_panel.py --metric ctxrel --run-files "C=$RUN_CACC" --allow-main-cell
caffeinate -i $PY llm/evaluation/secondary_panel.py --metric ctxrel --run-files "C=$RUN_CACC" --allow-main-cell --run --max-cost-usd 0.10
```

Expected: ansrel about **$0.20** (1152 calls). ctxrel: `[cache] ... triple(s) ... reused` (1867 from the earlier panels, more if C-Acc+Vote already judged some of the 53) and
the plan shows **at most the 53 missing triples** (at most about 159 calls, about **$0.03**); anything much larger means the cache sources were not found: stop.
Check afterwards: `[identity][main] OK`; the ctxrel panel file has 1920 panel keys, all labelled.

---

## 6. Comparison output

### 6a. Top-5 context overlap, C-Acc vs C-Acc+Vote, 384 test questions (read-only; can be run as soon as step 2 is done)

```bash
$PY - "$RUN_CACC" "$RUN_VOTE" <<'EOF'
import json, sys, statistics as st
rd = lambda p: {r["question_id"]: r for r in (json.loads(l) for l in open(p) if l.strip())}
a, v = rd(sys.argv[1]), rd(sys.argv[2])
assert set(a) == set(v) and len(a) == 384
ids = lambda r: [i["answer_id"] for i in r["retrieved_context"]]
ov = [len(set(ids(a[q])) & set(ids(v[q]))) / 5 for q in a]
print("mean top-5 overlap:", round(st.mean(ov), 4))
print("identical ordered:", sum(ids(a[q]) == ids(v[q]) for q in a), "| identical as set:", sum(set(ids(a[q])) == set(ids(v[q])) for q in a),
      "| different:", sum(set(ids(a[q])) != set(ids(v[q])) for q in a))
EOF
```

Expected: a single overlap number (on the 50 dev questions at alpha 0.25 it was 0.92; test numbers are not known beforehand) and the three counts summing sensibly to 384.

### 6b. A / B / C-Acc / C-Acc+Vote run-comparison markdown (`main_cells_report.py`, read-only, no API call)

Run it once all of steps 2-5 are done (before that it lists the missing parts as "not available" with `--allow-missing`):

```bash
$PY llm/evaluation/main_cells_report.py                 # stops if one of the four runs cannot be found
$PY llm/evaluation/main_cells_report.py --allow-missing  # partial report while parts are still to come
```

It writes `results/main_cells_report.md` and `results/main_cells_report.json` and prints the markdown. Content: for A, B, C-Acc and C-Acc+Vote only, raw
counts and rates per panel label for hallucination (excluding ABSTAIN and with ABSTAIN as failure), ABSTAIN rate, faithfulness and citation support (micro,
pooled and per judge), answer relevance and context relevance, a per-judge table, and for C-Acc vs C-Acc+Vote the number of questions whose
hallucination-panel label changed, split by identical vs different retrieved context (with the transitions and question ids). There are no tests, intervals or p-values,
and no D and no C-v2 column.
Expected: the A and B columns equal `results/official_report.md` (A: 0.2578 excluding ABSTAIN; B: 0.2476, faithfulness 0.6131); the C-Acc column shows
259 FAKTUAL / 15 SEBAGIAN / 45 PENUH / 65 ABSTAIN and faithfulness 57.8 % (known values); `--allow-missing` is not needed once everything exists.

---

## Rollback

Nothing below deletes data; files are moved aside with a timestamp.

1. **Registry (any step 1-5):** `cp results/run_registry.backup_<timestamp>.json results/run_registry.json`, then
   `$PY -m llm.run_registry show` (C-Acc back to `ablation`, the new entries gone). Ledger spend entries are part of this file: restoring it also drops
   the spend booked after the backup, so afterwards run `reconcile_ledger` by repeating the judging command (it re-books stored records) or tell me.
2. **Generation stopped and cannot resume (`ResumeRefused`, wrong flags, corrupted file):**
   `mkdir -p results/_aborted/$(date +%Y%m%dT%H%M%S) && mv llm/c_graphrag/results/main_cells/cacc_vote results/_aborted/<that folder>/` then start step 2 again.
   `llm/c_graphrag/logs/run_history.jsonl` is append-only; the aborted run's line stays and is marked in the dashboard as a partial run (leave it).
3. **Wrong run registered:** restore the registry backup (1.); the run file stays on disk.
4. **Judge panel stopped:** just re-run the same command (resume); only missing calls are made. To abandon: move `results/main_cells_panel/` aside the same way and restore the registry.
5. **Nothing in the code changes during these steps**, so no `git` rollback is needed. The C-v2 run (`C-086646808d`) is not touched or archived at any step.
6. **Budget guard stops a run:** it never exceeds `--max-cost-usd`; check `$PY -m llm.run_registry show` and the dashboards, then raise the cap only after looking at the projection.

---

## Resolved since the first version of this runbook

The secondary panel used one shared output file name for every main cell, which made the second cell fail the foreign-records check, and the dashboard
did not read per-cell files. Fixed in `1c8372a`: one file per cell in one folder, the dashboard glob is `*_panel_main*.jsonl` (aggregated `_panel` and
`_failures` files excluded), and the run-comparison script exists.
