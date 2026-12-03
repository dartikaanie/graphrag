import json
D="/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag/llm_validation/work/agent_20/"
def rej(rank,qid,reason,note):
    json.dump(dict(rank=rank,question_id=qid,decision="rejected",reason=reason,note=note),open(D+"rank_%05d.json"%rank,"w"),indent=1)
def acc(rank,qid,lang,topic,ref,variants):
    json.dump(dict(rank=rank,question_id=qid,decision="accepted",language=lang,topic=topic,note="",reference_verification=ref,variants=variants),open(D+"rank_%05d.json"%rank,"w"),indent=1)
