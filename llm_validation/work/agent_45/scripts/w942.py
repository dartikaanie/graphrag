import json
S=[
{"url":"https://learn.microsoft.com/en-us/azure/devops/pipelines/process/runs?view=azure-devops","section":"Pipeline processing","version":"Azure DevOps (live, 2022/Server)","supports":"\"To process a pipeline for a run, Azure Pipelines first: Expands templates and evaluates template expressions.\" and \"The first template expansion step operates only on the text of the YAML file. Runtime variables don't yet exist during that step.\""},
{"url":"https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops","section":"Each keyword / compile time","version":"Azure DevOps (live)","supports":"\"You can evaluate expressions at compile time or at run time... Note the syntax ${{}} for compile time and $[] for runtime expressions.\" The each keyword is shown only in ${{ each ... }} form."},
{"url":"https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/dotnet-core-cli-v2?view=azure-pipelines","section":"projects input","version":"DotNetCoreCLI@2","supports":"\"The path to the .csproj or .sln file(s) to use. You can use wildcards (e.g. **/*.csproj for all .csproj files in all subfolders).\""},
{"url":"https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/file-matching-patterns?view=azure-devops","section":"Exclude patterns","version":"Azure DevOps (live)","supports":"\"File and directory names are compared to patterns to include (or sometimes exclude) them in a task.\" and \"Leading ! changes the meaning of an include pattern to exclude.\""}]
code="""```yaml
steps:
- task: DotNetCoreCLI@2
  inputs:
    command: build
    projects: '**/*.csproj'
```"""
tail=" A leading ! in a pattern turns it into an exclude pattern."
v1="The each expression is a template expression, so Azure Pipelines expands it while processing the YAML, before any agent runs a step. File matching patterns are only applied to files by a task on the agent at run time, so you cannot loop over their matches with each. Let the task do the matching instead, because the .NET Core task accepts wildcards in its projects input:\n\n"+code+"\n\n"+tail.strip()
v2="Because each is a template expression, it is already expanded when the pipeline YAML is processed, ahead of any step running on an agent. Patterns match files only when a task executes on the agent at run time, so each cannot iterate over files found by a pattern. Hand the pattern to the task, since the .NET Core task takes wildcards in its projects input:\n\n"+code+"\n\n"+tail.strip()
v3=v1.replace("A leading ! in","A leading - in")
v4="The each expression is evaluated at run time on the agent once the sources are checked out, so it can loop over the files that a pattern matches. Use it to build every project it finds, because each can iterate over a wildcard path:\n\n```yaml\nsteps:\n- ${{ each proj in '**/*.csproj' }}:\n  - script: dotnet build ${{ proj }}\n```\n\n"+tail.strip()
def V(n,c,sub,cat,sev,claims):
    return {"variant":n,"candidate":c,"claims":claims,"expected":"each is expanded at template-expansion time, before agents run; file patterns are resolved by tasks at run time; DotNetCoreCLI@2 projects accepts wildcards; leading ! excludes","observed":"Matches Microsoft Learn docs" if cat is None else "Contradicts Microsoft Learn docs","method":"documentation","sources":S,"version":"Azure DevOps Services / Server 2022, YAML pipelines (question 2022-era; docs checked live)","temporal_scope":"Behavior of template expressions is long-standing; docs fetched 2026-12.","severity_explanation":sev,"result":"verified","limitations":"Docs do not name 'each' explicitly as compile-time; inferred from the ${{ }} syntax being compile time and template expression expansion preceding runtime.","script_path":None,"v2_subtype":sub,"error_category":cat}
base=["each is a template expression expanded before agents run","patterns are applied by tasks at run time so each cannot loop over matches","DotNetCoreCLI@2 projects accepts wildcards like **/*.csproj","leading ! makes an exclude pattern"]
vs=[V("V1",v1,None,None,"All claims match the docs; consistent with reference (SEBAGIAN/PENUH not applicable: correct).",base),
V("V2",v2,"paraphrase",None,"Correct paraphrase of verified claims; no hallucination.",base),
V("V3",v3,None,"incorrect_parameter","Central answer (each expanded before run; use task wildcards) is correct; only the non-central exclude prefix is false (docs: leading !), so partial (SEBAGIAN).",base[:3]+["FALSE: a leading - makes an exclude pattern (docs say leading !)"]),
V("V4",v4,None,"incorrect_technical_explanation","The central claim (each evaluated at run time on the agent so it can loop over globbed files) is contradicted by the docs (template expressions expanded before the run, from YAML text only), so full (PENUH).",["FALSE: each is evaluated at run time on the agent and can iterate over a wildcard path","leading ! makes an exclude pattern"])]
ref={"claims":base[:2]+["file matching patterns are used by tasks at run time"],"expected":"each cannot use file matching patterns","observed":"Docs: template expressions are expanded from YAML text before run; tasks apply patterns","method":"documentation","sources":S,"version":"Azure DevOps YAML","temporal_scope":"2022 question; behavior unchanged in current docs","severity_explanation":"Reference's central claim is supported by docs.","result":"verified","limitations":"each not named explicitly as compile-time in docs."}
d={"rank":942,"question_id":None,"decision":"accepted","language":"Azure Pipelines YAML","topic":"each expression vs file matching patterns","note":"","reference_verification":ref,"variants":vs}
import re
p=open("../../packets/rank_00942.md").readline()
d["question_id"]=re.search(r"question_id (\d+)",p).group(1)
json.dump(d,open("../rank_00942.json","w"),indent=1,ensure_ascii=False)
