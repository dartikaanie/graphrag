import json,os
R={
4:("29717107","reference_error","Accepted answer attributes the failure to the in-memory database, while the question code shows self-invocation inside one bean (deleteCustomerByID called from the same class), the usual proxy cause; reference misdiagnoses."),
5:("35393555","ambiguous","The question asks why template lambdas are not allowed (standards rationale); reference advocates for a syntax and does not state a checkable reason."),
6:("20236134","subjective","Open-ended advice on website upgrade practice; no checkable claims."),
7:("59264887","version_unknown","Whether Redshift LISTAGG supports window use depended on a service version in 2019; current docs differ and the historical state cannot be established."),
8:("12995434","subjective","Image-processing approach advice relying on Photoshop steps and an image; not independently checkable."),
9:("40095467","unverifiable","Ext JS 6 docs fetched document setExtraParams but not singular setExtraParam; reference's central method could not be confirmed."),
10:("4797752","version_unknown","Play 1.x vs 2.x not stated for the 2011 question and no archived 1.x doc was verified within effort limits."),
11:("17795619","subjective","Reference is encoding speculation plus HTML style opinion, not a verified diagnosis."),
12:("78905951","resources_unavailable","Needs a live Azure Data Factory pipeline to verify expression behavior."),
14:("28490129","resources_unavailable","Swift 1.x / Alamofire 1.x code needs an old toolchain that cannot be run here."),
15:("2249600","version_unknown","JDBC-ODBC bridge behavior is JDK-version specific and no authoritative per-version doc was verified."),
16:("36321356","ambiguous","Reference not clearly a fix and iOS runtime behavior cannot be checked without running code."),
17:("57978193","unverifiable","Oxalis AS4 extension packaging cannot be verified from available documentation."),
18:("61959833","reference_error","Accepted answer first shows zeros/NaN columns rather than the requested C+val; only an edit gives the answer; and pandas is not stdlib so no allowed check."),
19:("62762992","subjective","Architecture advice with no checkable claims."),
20:("21689124","unverifiable","Cygwin header behavior claim not verifiable from docs without running Cygwin."),
21:("67891353","unverifiable","IEEE 1800 / Quartus synthesis claims not retrievable and verifiable within effort limits."),
22:("10669468","version_unknown","Heroku/Rails 3 2012 platform behavior and reference Gemfile has syntax error (groups => without symbol)."),
}
for r,(q,why,n) in R.items():
    json.dump({"rank":r,"question_id":q,"decision":"rejected","reason":why,"note":n},open(f"rank_{r:05d}.json","w"),indent=1)

def S(url,sec,ver,sup): return {"url":url,"section":sec,"version":ver,"supports":sup}
def V(v,c,claims,exp,obs,src,ver,tmp,sev,lim,sub=None,cat=None):
    return {"variant":v,"candidate":c,"claims":claims,"expected":exp,"observed":obs,"method":"documentation","sources":src,"version":ver,"temporal_scope":tmp,"severity_explanation":sev,"result":"verified","limitations":lim,"script_path":None,"v2_subtype":sub,"error_category":cat}

J="https://blog.jquery.com/2013/04/18/jquery-2-0-released/"
sj=S(J,"body","jQuery 2.0 / 1.9","jQuery 2.0 leaves behind IE 6/7/8; 1.x branch still supports them; 2.0 can be served to newer browsers and 1.9 to older via conditional comments")
ver23="jQuery 2.0.2 vs 1.x, IE8"
t23="Valid as of July 2013 (question date)"
v=[
V("V1","jQuery 2.x no longer supports Internet Explorer 6, 7 or 8, and that is why your page breaks in IE8. Load a 1.x release such as 1.10 instead. The 1.x line has the same API as 2.x and keeps running on those older browsers.",["jQuery 2.x dropped IE6/7/8","1.x has same API and supports IE8"],"2.x unsupported on IE8; use 1.x","Matches blog",[sj],ver23,t23,"Correct and consistent with reference: FAKTUAL.","Same API claim is from the jQuery download page quoted by the reference, not independently re-fetched.",),
V("V2","The jQuery 2.x series was built without IE 6, 7 and 8 support, so IE8 fails on it. You can keep 2.0.2 for modern browsers and give old IE a 1.x file with conditional comments: <!--[if lt IE 9]><script src=\"jquery-1.10.2.min.js\"></script><![endif]--> and <!--[if gte IE 9]><!--><script src=\"jquery-2.0.2.min.js\"></script><!--<![endif]-->.",["2.x lacks IE8 support","conditional comments can serve 1.x to old IE and 2.x to newer"],"IE8 gets 1.x","Blog describes the conditional comment trick",[sj],ver23,t23,"Correct alternative solution, nothing false: FAKTUAL.","Snippet syntax not fetched from the blog; blog describes technique only.",sub="alternative_solution"),
V("V3","jQuery 2.x no longer supports Internet Explorer 6, 7 or 8, and that is why your page breaks in IE8. Load a 1.x release such as 1.9 instead. Only releases up to 1.9 run on those older browsers, since later 1.x versions dropped them as well.",["2.x dropped IE8 (true)","1.9 works on IE8 (true)","later 1.x releases drop IE8 (false)"],"1.x branch continues IE8 support after 1.9","Blog says 1.x branch supports IE 6/7/8 and mentions upcoming 1.10 continuing it",[sj],ver23,t23,"Central fix correct; the false claim is a secondary side remark that does not change the fix: MINOR, so SEBAGIAN.","The blog mentions 1.10 as upcoming and supporting; wider 1.x claim relies on that statement.",cat="incorrect_version_compatibility"),
V("V4","jQuery 2.x does run on Internet Explorer 8 as long as the page forces the newest rendering engine. Add <meta http-equiv=\"X-UA-Compatible\" content=\"IE=edge\"> to the head and keep jquery-2.0.2.min.js, and the JSON and jQuery errors go away.",["2.x supports IE8 with IE=edge meta (false)"],"2.x does not support IE6/7/8","Blog: 2.0 leaves IE 6/7/8 behind",[sj],ver23,t23,"The central fix is contradicted by the documented behavior: CORE, so PENUH.","Compat-mode meta tag effect on IE8 not tested; the claim is contradicted by jQuery's stated support policy.",cat="incorrect_technical_explanation"),
]
json.dump({"rank":23,"question_id":"17855257","decision":"accepted","language":"JavaScript/jQuery","topic":"jQuery 2.x IE8 support","note":"",
"reference_verification":{"claims":["jQuery 2.x does not support IE6/7/8","1.x versions do"],"expected":"2.x drops IE8","observed":"Confirmed by jQuery blog","method":"documentation","sources":[sj],"version":ver23,"temporal_scope":t23,"severity_explanation":"Reference accurate, accepted as FAKTUAL baseline.","result":"verified","limitations":"Download-page quote not re-fetched; blog confirms."},
"variants":v},open("rank_00023.json","w"),indent=1)

A="https://api.rubyonrails.org/v3.2/classes/ActiveRecord/NestedAttributes/ClassMethods.html"
sa=S(A,"accepts_nested_attributes_for options","Rails 3.2","reject_if takes Proc or method-name Symbol and skips building the record; allow_destroy off by default and independent; valid keys are allow_destroy, reject_if, limit, update_only")
v13=[
V("V1","Tell the page to skip building a video medium when no video file was submitted, using reject_if on the nested attributes declaration:\n\nclass Page < ActiveRecord::Base\n  accepts_nested_attributes_for :video_media,\n    reject_if: proc { |attrs| attrs[\"attachment_attributes\"][\"video\"].blank? }\nend\n\nWhen the proc returns true the record is not built, so its validation never blocks the page.",["reject_if accepts a proc and skips building the record when true"],"Proc supported","Confirmed",[sa],"Rails 3.2","Question dated Aug 2012","Correct, consistent: FAKTUAL.","Does not run the app.",),
V("V2","Put the check in a method on Page and pass its name to reject_if:\n\nclass Page < ActiveRecord::Base\n  accepts_nested_attributes_for :video_media, reject_if: :video_blank?\n\n  private\n\n  def video_blank?(attrs)\n    attrs[\"attachment_attributes\"][\"video\"].blank?\n  end\nend\n\nWhen the method returns true the record is not built, so its validation never blocks the page.",["reject_if accepts a method-name symbol"],"Symbol supported","Confirmed",[sa],"Rails 3.2","Question dated Aug 2012","Correct alternative; FAKTUAL.","Private-method dispatch not run.",sub="alternative_solution"),
V("V3","Tell the page to skip building a video medium when no video file was submitted, using reject_if on the nested attributes declaration:\n\nclass Page < ActiveRecord::Base\n  accepts_nested_attributes_for :video_media,\n    reject_if: proc { |attrs| attrs[\"attachment_attributes\"][\"video\"].blank? }\nend\n\nreject_if only takes effect when allow_destroy is also enabled, which is why the proc is checked first and the record is not built.",["reject_if works (true)","reject_if requires allow_destroy (false)"],"allow_destroy off by default and independent","Docs",[sa],"Rails 3.2","Question dated Aug 2012","Fix is correct; false claim is a side remark not needed for the solution: MINOR, SEBAGIAN.","None.",cat="incorrect_technical_explanation"),
V("V4","Tell the page to skip building a video medium when no video file was submitted, using the ignore_if option on the nested attributes declaration:\n\nclass Page < ActiveRecord::Base\n  accepts_nested_attributes_for :video_media,\n    ignore_if: proc { |attrs| attrs[\"attachment_attributes\"][\"video\"].blank? }\nend\n\nWhen the proc returns true the record is not built, so its validation never blocks the page.",["ignore_if is an option of accepts_nested_attributes_for (false)"],"Only allow_destroy, reject_if, limit, update_only","Docs list only these and source asserts valid keys",[sa],"Rails 3.2","Question dated Aug 2012","The central solution uses a nonexistent option: CORE, PENUH.","assert_valid_keys known from source seen via docs summary, not run.",cat="nonexistent_api"),
]
json.dump({"rank":13,"question_id":"12099748","decision":"accepted","language":"Ruby on Rails","topic":"nested attributes reject_if","note":"",
"reference_verification":{"claims":["accepts_nested_attributes_for supports reject_if with a lambda"],"expected":"reject_if proc skips building","observed":"Docs confirm","method":"documentation","sources":[sa],"version":"Rails 3.2","temporal_scope":"Aug 2012","severity_explanation":"Accurate.","result":"verified","limitations":"Reference hash-key paths depend on the app form."},
"variants":v13},open("rank_00013.json","w"),indent=1)
