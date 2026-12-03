import json
G="https://git-scm.com/docs/git-rev-list"
srcs=[{"url":G,"section":"Commit Limiting (--skip=<number>)","version":"Git docs, current","supports":"\"--skip=<number> Skip number commits before starting to show the commit output.\""},
{"url":"https://git-scm.com/docs/git-log","section":"-g, --walk-reflogs","version":"Git docs, current","supports":"\"Instead of walking the commit ancestry chain, walk reflog entries from the most recent one to older ones.\""}]
def tmpl(count_cmd,skip_out,oldest_cmd,oldest_out,last):
    return f"""With three stashes in the repository, the number of stash entries comes from a reflog walk:

> git rev-list --walk-reflogs --count refs/stash
3

The index of the last entry is one less, which --skip handles without shell arithmetic:

> git rev-list --walk-reflogs --count --skip 1 refs/stash
{skip_out}

The oldest stash can also be read directly from the reflog listing:

> {oldest_cmd}
{oldest_out}

{last}"""
TRUE_LAST="This works because git stash apply accepts either a plain number or stash@{N} as the identifier of a stash."
V1=tmpl(0,"2",'git log --walk-reflogs --pretty="%gd" refs/stash | tail -1',"stash@{2}",TRUE_LAST)
V2="""With three stashes in the repository, the number of stash entries comes from the stash listing:

> git stash list | wc -l
3

The index of the last entry is one less, which the shell can compute for you:

> echo $(( $(git stash list | wc -l) - 1 ))
2

The oldest stash can also be read directly from the formatted listing:

> git stash list --format="%gd" | tail -1
stash@{2}

"""+TRUE_LAST
V3=tmpl(0,"2",'git log --walk-reflogs --pretty="%gd" refs/stash | tail -1',"stash@{2}","This works because git stash apply accepts either stash@{N} or a plain number, although a plain number additionally requires the --index option.")
V4=tmpl(0,"2",'git log --walk-reflogs --pretty="%gd" refs/stash | head -1',"stash@{0}",TRUE_LAST)
def v(name,c,claims,exp,obs,sev,sub=None,cat=None,res="verified",lim="Checked on a throwaway local repository with three stashes; behaviour assumed stable across modern Git versions."):
    return {"variant":name,"candidate":c,"claims":claims,"expected":exp,"observed":obs,"method":"executable (stdlib-only script running git in a temp repo) plus documentation","sources":srcs,"version":"Git 2.x (script run with locally installed git)","temporal_scope":"Question 2018-12; commands unchanged in current Git docs","severity_explanation":sev,"result":res,"limitations":lim,"script_path":"llm_validation/work/agent_13/scripts/check_stash.py","v2_subtype":sub,"error_category":cat}
ref={"claims":["git rev-list --walk-reflogs --ignore-missing --count refs/stash prints the number of stashes","--skip 1 reduces the count by one","git log --walk-reflogs --pretty=%gd refs/stash | tail -1 prints the oldest stash ref","git stash apply accepts a plain number or stash@{N}"],"expected":"counts 3,2 and oldest stash@{2} for three stashes","observed":"script output: count 3, count skip1 2, oldest stash@{2}, apply plain number 2 returned 0 and restored the oldest stash content","method":"executable (stdlib-only script running git in a temp repo) plus documentation","sources":srcs,"version":"Git 2.x","temporal_scope":"Question 2018-12; same behaviour in current docs","severity_explanation":"All central claims reproduce; reference accepted.","result":"verified","limitations":"Git version of the script run is local; --ignore-missing is harmless and not needed in a clean repo."}
d={"rank":496,"question_id":"","decision":"accepted","language":"Git / shell","topic":"count and apply the oldest git stash","note":"","reference_verification":ref,"variants":[
v("V1",V1,["count via rev-list --walk-reflogs --count","--skip 1 gives count-1","log --walk-reflogs | tail -1 gives oldest","apply accepts number or stash@{N}"],"3, 2, stash@{2}","script printed 3, 2, stash@{2}","Correct and consistent with reference; label correct."),
v("V2",V2,["git stash list | wc -l gives 3","shell arithmetic gives 2","git stash list --format=%gd | tail -1 gives stash@{2}","apply accepts number or stash@{N}"],"3, 2, stash@{2}","script printed wc 3, last of formatted list stash@{2}","Different verified approach (stash list instead of reflog walk); correct.",sub="alternative_solution"),
v("V3",V3,["count and oldest-ref commands correct","FALSE: a plain number for git stash apply requires --index"],"plain number accepted without --index","script: git stash apply 2 returned 0 with no --index","Central fix (count and oldest-ref commands) is correct; one non-central side claim about a required option is false, so partial (SEBAGIAN).",cat="incorrect_parameter"),
v("V4",V4,["FALSE: log --walk-reflogs --pretty=%gd | head -1 prints the oldest stash"],"head -1 prints newest stash@{0}","script: head1 printed stash@{0} (newest), oldest is stash@{2}","The central solution (command printing oldest stash) is wrong: it returns the newest stash, so a core claim is contradicted (PENUH).",cat="incorrect_return_value")]}
d["question_id"]="78264466"
import re
d["question_id"]=re.search(r"question_id (\d+)",open("../packets/rank_00496.md").readline()).group(1)
json.dump(d,open("rank_00496.json","w"),indent=1,ensure_ascii=False)
for x in d["variants"]:print(x["variant"],len(x["candidate"]))
