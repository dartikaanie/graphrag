import sys; sys.path.insert(0,"/private/tmp/claude-501/-Users-dartikaanie-SMART-SYSTEM-THESIS-2-project-graphrag/2802eaf8-bde5-46c7-8c90-12f9c8cbac44/scratchpad")
from vcommon import *
import inspect, hashlib, subprocess
import judge_prompt_v2_3 as v23, judge_prompt_v2_2 as v22, judge_prompt_v2_1 as v21, ctxrel_prompt_v2 as cx, llm_judge_answer_relevance as ar, judge_panel_aggregate as pa, judge_binary as jb
h=lambda s:hashlib.sha256(s.encode()).hexdigest()
commit=subprocess.run(["git","rev-parse","--short","HEAD"],capture_output=True,text=True).stdout.strip()
msgs_c=cx.build_messages("{title}","{body}","{tags}","{chunk_text}")
msgs_a=ar.build_answer_relevance_prompt("{title}","{body}","{llm_answer}")
m23=v23.build_messages("{title}","{body}","{tags}","{reference}","{candidate}",None,False)
out=[]
w=out.append
w(f"# Prompt judge (verbatim dari objek Python) dan aturan penurunan label\n\nDibuat baca-saja pada commit repo `{commit}` (working tree dirty; berkas prompt tidak diubah). Teks di bawah di-dump langsung dari objek/kode, bukan diketik ulang. Placeholder `{{...}}` hanya diisi agar template terlihat.\n")
w("| Teks | SHA-256 | Sumber |\n|---|---|---|")
w(f"| halusinasi/klaim/faithfulness/citation-support: SYSTEM_PROMPT judge-v2.3 | `{h(v23.SYSTEM_PROMPT)}` | llm/evaluation/judge_prompt_v2_3.py (disusun dari judge_prompt_v2_2.SYSTEM_PROMPT dengan 5 penggantian) |")
w(f"| USER_TEMPLATE (v2.2, dipakai v2.3) | `{h(v22.USER_TEMPLATE)}` | llm/evaluation/judge_prompt_v2_2.py |")
w(f"| context relevance ctxrel-v2 system | `{h(msgs_c[0]['content'])}` | llm/evaluation/ctxrel_prompt_v2.py |")
w(f"| context relevance ctxrel-v2 user (template terisi placeholder) | `{h(msgs_c[1]['content'])}` | idem |")
w(f"| answer relevance system | `{h(msgs_a[0]['content'])}` | llm/evaluation/llm_judge_answer_relevance.py:123 |")
w(f"| answer relevance user (placeholder) | `{h(msgs_a[1]['content'])}` | idem |")
w(f"\nParameter permintaan: temperature={v23.REQUEST_TEMPERATURE}, max_tokens={v23.REQUEST_MAX_TOKENS}, response_format={v23.REQUEST_RESPONSE_FORMAT}, versi prompt={v23.PROMPT_VERSION}, parser={v23.PARSE_VERSION}, blinding={v23.BLINDING_VERSION}, ctxrel={cx.PROMPT_VERSION}.\n")
w("## 1. Halusinasi + klaim (+ sumber faithfulness dan citation support): SYSTEM_PROMPT judge-v2.3\n\nFaithfulness dan citation support tidak punya prompt terpisah: keduanya dibaca dari bidang `supported_by_context` dan `cited_item_supports` tiap klaim yang dikeluarkan prompt ini (bagian 'Step 2b').\n\n````text\n"+v23.SYSTEM_PROMPT+"\n````\n")
w("## 2. USER_TEMPLATE halusinasi\n\n````text\n"+v22.USER_TEMPLATE+"\n````\n")
w("## 3. Context relevance (ctxrel-v2), pesan lengkap per item\n\n### system\n````text\n"+msgs_c[0]["content"]+"\n````\n### user\n````text\n"+msgs_c[1]["content"]+"\n````\n")
w("## 4. Answer relevance, pesan lengkap\n\n### system\n````text\n"+msgs_a[0]["content"]+"\n````\n### user\n````text\n"+msgs_a[1]["content"]+"\n````\n")
w("## 5. Aturan penurunan label (kode, verbatim)\n")
for title,obj in (("derive_label_v2_1 (klaim -> label per judge)",v21.derive_label_v2_1),("judge_binary.category_of / severity_of",None)):
    if obj: w(f"### {title} - {inspect.getsourcefile(obj).split('/')[-1]}\n````python\n"+inspect.getsource(obj)+"\n````\n")
w("### judge_binary.category_of, hallucinated_of, severity_of\n````python\n"+"\n".join(inspect.getsource(f) for f in (jb.hallucinated_of,jb.category_of,jb.severity_of))+"\n````\n")
w("### Agregasi panel 2-dari-3 (docstring judge_panel_aggregate.py, verbatim)\n````text\n"+pa.__doc__+"\n````\n")
w("### judge_panel_aggregate._aggregate_three / _aggregate_two / aggregate_labels\n````python\n"+"\n".join(inspect.getsource(f) for f in (pa._aggregate_three,pa._aggregate_two,pa.aggregate_labels))+"\n````\n")
w("### panel_category\n````python\n"+inspect.getsource(pa.panel_category)+"\n````\n")
w("### Statistik klaim (faithfulness, citation support): official_report.claim_stats\n````python\n"+inspect.getsource(orp.claim_stats)+"\n````\n")
sec=[n for n in dir(sp) if 'label' in n.lower() or 'panel' in n.lower()]
w("### Agregasi panel metrik sekunder (ctxrel/ansrel): secondary_panel.build_panel_records\n````python\n"+inspect.getsource(sp.build_panel_records)+"\n````\n")
open(sys.path[0]+"/judge_prompts_verbatim.md","w").write("\n".join(out))
print(len("\n".join(out)),"chars")
# compare to existing doc
doc=open("docs/judge_prompts_panel-v2_judge-v2.3.md").read()
print("existing doc contains SYSTEM_PROMPT verbatim:",v23.SYSTEM_PROMPT in doc,"| USER_TEMPLATE:",v22.USER_TEMPLATE in doc, "| ctxrel system:", msgs_c[0]['content'] in doc, "| ansrel system:", msgs_a[0]['content'] in doc)
