import sys; sys.path.insert(0,"/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag/llm_validation/work/agent_20/scripts")
from mklib import *
S=[{"url":"https://github.com/npm/npm/releases/tag/v3.0.0","section":"npm v3.0.0 release notes","version":"npm 3.0.0","supports":"\"Your dependencies will now be installed maximally flat.\" and \"You'll only see modules nested underneath one another when two (or more) modules have conflicting dependencies.\""},
{"url":"https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/robocopy","section":"Syntax; Copy options /purge","version":"current (updated 2026)","supports":"Syntax \"robocopy <source> <destination> [<file>[ ...]] [<options>]\" and \"/purge | Deletes destination files and directories that no longer exist in the source.\""},
{"url":"https://github.com/isaacs/rimraf","section":"README","version":"current","supports":"\"The UNIX command rm -rf for node in a cross-platform implementation.\" and \"Deletes all files and folders at \"path\", recursively.\""}]
good=["npm 3+ installs dependencies maximally flat, nesting only on conflicts","robocopy <source> <destination> /purge deletes destination items missing from source, so an empty source clears node_modules","rimraf deletes a path recursively like rm -rf"]
def v(n,c,cl,sev,obs,sub=None,cat=None):
    return dict(variant=n,candidate=c,claims=cl,expected="/purge with empty source empties destination; npm >=3 is flat",observed=obs,method="documentation",sources=S,version="npm >=3.0.0; Windows robocopy",temporal_scope="Question May 2016 (npm 3 current since 2015)",severity_explanation=sev,result="verified",limitations="Commands not executed (Windows only); long-path success of robocopy rests on docs describing /purge semantics and the /256 option.",script_path=None,v2_subtype=sub,error_category=cat)
c1='''Newer versions of npm install dependencies maximally flat and only nest modules when there is a version conflict, so paths like this no longer appear in fresh installs.

To remove the existing nested directories, mirror an empty directory over node_modules with robocopy:

D:\\vms\\fe> robocopy d:\\path\\to\\empty\\dir node_modules /purge

Another option is the rimraf utility, which deletes recursively like rm -rf:

> npm install -g rimraf
> rimraf node_modules'''
c2='''From npm 3 onward the dependency tree is installed as flat as possible, with nesting only for conflicting versions, which avoids such long paths in new installs.

For the tree you already have, point robocopy at an empty folder as the source and node_modules as the destination with /purge:

D:\\vms\\fe> robocopy d:\\path\\to\\empty\\dir node_modules /purge

You can also use rimraf, a cross-platform rm -rf:

> npm install -g rimraf
> rimraf node_modules'''
c3=c1.replace("Newer versions of npm install","npm 5 and later install")
c4='''Newer versions of npm install dependencies maximally flat and only nest modules when there is a version conflict, so paths like this no longer appear in fresh installs.

To remove the existing nested directories, run robocopy with node_modules as the source and an empty directory as the destination, since /purge deletes source items that are missing from the destination:

D:\\vms\\fe> robocopy node_modules d:\\path\\to\\empty\\dir /purge

Another option is the rimraf utility, which deletes recursively like rm -rf:

> npm install -g rimraf
> rimraf node_modules'''
ref=dict(claims=good,expected="empty-source robocopy /purge clears node_modules",observed="Docs confirm syntax order and /purge semantics; npm 3 flat per release notes.",method="documentation",sources=S,version="npm 3+",temporal_scope="2016",severity_explanation="Reference accurate per docs; issue-link claim not separately fetched but release note covers it.",result="verified",limitations="Not executed.")
vs=[v("V1",c1,good,"Correct.","Docs match."),
v("V2",c2,good,"Correct paraphrase.","Docs match.",sub="paraphrase"),
v("V3",c3,good[1:]+["false: flat install began in npm 5"],"v3.0.0 release notes already say installed maximally flat, so npm 5 attribution is false.","Central removal fix correct; false non-central version claim -> partial.",cat="incorrect_version_compatibility"),
v("V4",c4,["false: /purge deletes source items missing from destination"],"Docs: /purge deletes destination files and directories that no longer exist in the source; the answer reverses it and would empty the wrong folder (or nothing).","Central fix contradicted -> full.",cat="incorrect_parameter")]
acc(677,"37145805","Windows shell / Node.js","delete deep node_modules",ref,vs)
rej(686,"46260520","reference_error","Read full packet; fetched Oracle String javadoc (equals: 'true if and only if the argument is not null and is a String object that represents the same sequence of characters') and JLS 15 page (section text not returned). The reference's refactored if/else-if code still compares stress == \"HeadAce\" with ==, which compares references for Scanner-read strings and never matches, so the 'fixed' code still prints nothing; reference incomplete/inaccurate.")
