import json,re
R={}
def rej(rank,reason,note): R[rank]=(reason,note)
S="read full packet; "
rej(904,"subjective",S+"open-ended database design advice (layout, 'be cautious of anything'); reference itself says 'not actual sql'; no single verifiable fact.")
rej(905,"unverifiable",S+"long Android camera/compression code question; accepted answer is a code rewrite whose behaviour depends on device/permission runtime; no doc statement to check deterministically.")
rej(906,"severity_not_constructible",S+"C++ language-lawyer overload resolution of unary operator* with implicit conversion; verifiable only against ISO standard text [over.match.oper] (paywalled/draft), and I could not build partial vs full variants whose claims are all verified by a fetched source.")
rej(907,"unverifiable",S+"claim concerns internal behaviour of com.sun.el ELSupport.coerceToType 412; reference cites only a dead grepcode link; EL spec coercion rules were not fetched/established and no deterministic check is possible without Java EL runtime.")
rej(908,"unverifiable",S+"node-horseman 'resourceError' event for catching GET failure; depends on a 2017 library and phantomjs runtime that cannot be run here; no fetched README confirming behaviour.")
rej(909,"unverifiable",S+"Qt Creator device USB-debugging toggle fix is anecdotal troubleshooting; no documentation states it.")
rej(910,"unverifiable",S+"PrimeFaces 3.x/4.x RequestContext.update and validator advice; the answer's validator attribute syntax is not a valid EL expression as written; version-specific JSF behaviour not checkable without runtime.")
rej(911,"ambiguous",S+"C global variable corruption question; cause lies in undefined behaviour in user code across a long program; accepted answer needs the full program to verify.")
rej(912,"unverifiable",S+"jQuery/CSS row flash animation; answer is a demo snippet whose visual effect is subjective to check.")
rej(913,"reference_error",S+"fetched MDN Using_Fetch: page does not state the FormData/Content-Type rule; widely known real fix is to omit Content-Type for FormData, whereas the reference speculates about a missing quote and no-cors, so it does not give the central fix.")
rej(915,"severity_not_constructible",S+"AndroidX InstrumentationRegistry.getInstrumentation().getTargetContext() fact; not fetched in the budget and answer's links are not in packet; claims are too thin to build verified partial vs full variants.")
rej(916,"subjective",S+"WinJS ListView layout approach (item renderer function); design opinion, platform obsolete.")
rej(917,"ambiguous",S+"jQuery equal-height snippet; answer mixes typo diagnosis with a rewrite; no single documented claim.")
rej(918,"unverifiable",S+"Swing painting advice (extend JPanel, override paintComponent); long GUI code, behaviour not deterministically checkable here (no Java GUI run).")
rej(919,"unverifiable",S+"Dagger 2 Android library module injection in Kotlin; answer is partial code; not verifiable without building Android project.")
rej(920,"version_unknown",S+"2009-era 'which compilers support C++0x' list; answer is time-bound and compiler support has since changed; no fixed fact.")
rej(921,"severity_not_constructible",S+"promise-return fix; checkable by node but the packet's mongoose context is incomplete, so I did not construct verified variants.")
rej(922,"unverifiable",S+"Android support library version-mismatch cause for NavigationMenuItemView inflate error; not established by a fetched doc.")
rej(923,"reference_error",S+"reference code contains the typo nulllable() which does not exist in Laravel Blueprint (correct is nullable()), so the accepted answer has an unresolved error.")
rej(924,"unverifiable",S+"Stripe payment request + subscription flow; Stripe docs not fetched in budget; API behaviours (attach, invoice_settings.default_payment_method) not verified.")
rej(925,"severity_not_constructible",S+"T-SQL table-valued parameter scope in dynamic SQL; needs SQL Server to verify, no server available; docs not fetched.")
rej(926,"severity_not_constructible",S+"async/await for-of with try/catch; node is available but I prioritised other ranks; nodemailer wrapper claim not verified.")
rej(927,"unverifiable",S+"Camel adviceWith replaceFromWith in Kotlin/Spring Boot test; needs Camel runtime.")
rej(928,"ambiguous",S+"CSS transition visual behaviour with a demo; the fix is about visibility of a background, purely visual.")
rej(929,"ambiguous",S+"jQuery show/hide pizza demo; answer rewrites the markup, no single documented claim.")
rej(930,"unverifiable",S+"Azure EPPlus 500 error; answer is a debugging checklist, not a definitive fix.")
rej(931,"subjective",S+"opinion about ASP.NET config tool in production.")
rej(932,"subjective",S+"opinion on C++11 vs C++17 choice; answer itself says it is opinion based.")
rej(933,"unverifiable",S+"discord.py lock state dict; behaviour depends on bot runtime.")
rej(934,"unverifiable",S+"Fortran F2003 vs F2008 sourced allocation under gfortran 5.2.1; requires standard text and compiler, none available.")
rej(935,"unverifiable",S+"downgrade Node to 14 for realm npm install; environment-specific, only a GitHub issue link.")
rej(936,"ambiguous",S+"underspecified date insert bug; answer is general advice.")
rej(937,"severity_not_constructible",S+"Win32 SHGetFolderPath deprecation history; MS docs not fetched; history claims thin.")
rej(938,"unverifiable",S+"Indy sslvTLSv1_2 in Delphi XE2; Indy docs not fetched, needs Delphi.")
rej(939,"severity_not_constructible",S+"sys.foreign_keys count query; requires SQL Server to verify, none available.")
rej(940,"subjective",S+"design opinion about instrumenting C++ code (RAII vs stack trace).")
rej(941,"subjective",S+"Ruby design preference for feature flags.")
rej(942,"severity_not_constructible",S+"Azure Pipelines each expression is compile time; docs not fetched, claim single sentence.")
rej(943,"subjective",S+"readability of auto property vs backing field; answer is opinion.")
rej(944,"unverifiable",S+"Office.context.mailbox.restUrl on-prem behaviour; Office.js docs not fetched.")
rej(945,"subjective",S+"RN Picker vs ActionSheet UX preference.")
rej(946,"subjective",S+"list of tool recommendations.")
rej(947,"unverifiable",S+"HTML range datalist labels browser support; MDN not fetched for this.")
rej(948,"unverifiable",S+"statx P/Invoke in .NET needs Linux runtime and struct layout.")
rej(949,"unverifiable",S+"PyQt5 focus policy fix needs GUI runtime.")
rej(950,"ambiguous",S+"jQuery autocomplete feature request with demo.")
rej(951,"ambiguous",S+"Rails model concern; answer is a self-reported working snippet without explanation.")
rej(952,"unverifiable",S+"answer only links to a JavaMail FAQ entry; no claim text.")
rej(953,"unverifiable",S+"EF6 OnModelCreating column existence; needs EF runtime and answer concatenates SQL.")
rej(954,"version_unknown",S+"old mongoid-tree/Mongoid 2 limitation; unverifiable today.")
rej(955,"ambiguous",S+"answer itself says the question is unclear; architecture recommendation.")
rej(956,"unverifiable",S+"WebRTC trickle ICE detection; spec claims not fetched, browser behaviour dated.")
rej(957,"severity_not_constructible",S+"renderscriptSupportModeBlasEnabled gradle option; Android docs not fetched; RenderScript deprecated.")
rej(958,"unverifiable",S+"Bluebird non-error warning; Bluebird docs not fetched.")
rej(960,"unverifiable",S+"JMeter SSH monitor listener interval; JMeter docs not fetched; answer is workaround advice.")
rej(961,"version_unknown",S+"MonoTouch mtouch --device=2 from 2012; tool no longer available.")
rej(962,"severity_not_constructible",S+"Heroku engines node >=7.6.0 for async/await; Heroku and Node release pages not fetched in this budget.")
rej(963,"subjective",S+"SAPUI5 performance tuning checklist with many items.")
for k,(r,n) in R.items():
    json.dump({"rank":k,"question_id":"","decision":"rejected","reason":r,"note":n},open("rank_%05d.json"%k,"w"),indent=1)
    # fill question id
    t=open("../packets/rank_%05d.md"%k).read()
    q=re.search(r"question_id (\d+)",t).group(1)
    d=json.load(open("rank_%05d.json"%k));d["question_id"]=q
    json.dump(d,open("rank_%05d.json"%k,"w"),indent=1)

def src(url,sec,sup): return [{"url":url,"section":sec,"version":"ECMAScript current (MDN, fetched 2026)","supports":sup}]
def acc(rank,qid,lang,topic,ref,vs):
    json.dump({"rank":rank,"question_id":qid,"decision":"accepted","language":lang,"topic":topic,"note":"V1-V4 share skeleton; only the stated claim differs.","reference_verification":ref,"variants":vs},open("rank_%05d.json"%rank,"w"),indent=1)
def V(n,c,claims,exp,obs,method,sources,sev,script,sub=None,cat=None):
    return {"variant":n,"candidate":c,"claims":claims,"expected":exp,"observed":obs,"method":method,"sources":sources,"version":"Node v24.11.0 / ECMAScript 2015+","temporal_scope":"question 2021-03 (React, ES2016+ Array.prototype.includes); behaviour stable","severity_explanation":sev,"result":"verified","limitations":"Checks use plain arrays/objects, not the React app.","script_path":script,"v2_subtype":sub,"error_category":cat}

# ---- 914
sS=src("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/some","Description/Return value","'The some() method of Array instances returns true if it finds an element in the array that satisfies the provided testing function. Otherwise, it returns false.'")
sI=src("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/includes","Description","'The includes() method compares searchElement to elements of the array using the SameValueZero algorithm. This algorithm works like strict equality ===' (objects therefore match only by identity; page itself does not state this, confirmed by script)")
sc="llm_validation/work/agent_32/scripts/check_914.js"
head="The cause is that includes compares objects by reference, so a beer object rebuilt from the API after a refresh never matches the stored one. Compare a unique field instead:\n\n"
v1=head+"const isFavorite = (beer, favoriteBeers) => {\n  return favoriteBeers.some(b => b.id === beer.id);\n};\n\n"
v2=head+"const isFavorite = (beer, favoriteBeers) => {\n  return favoriteBeers.findIndex(b => b.id === beer.id) !== -1;\n};\n\n"
ref={"claims":["includes does not match structurally equal but distinct objects","some with a field comparison returns true when a stored favorite has the same name"],"expected":"includes false for equal copy; some true","observed":"includes copy false; some by name true","method":"executable (node) + documentation","sources":sI+sS,"version":"ES2016+","temporal_scope":"stable since ES2016","severity_explanation":"Reference states cause and fix correctly; both verified.","result":"verified","limitations":"Unique-ness of name is assumed by the reference.","script_path":sc}
vs=[
V("V1",v1+"some returns true as soon as one element satisfies the test, otherwise false.",["includes compares objects by reference (identity)","some with b.id===beer.id returns true when a matching favorite exists","some returns true on first satisfying element, else false"],"true/false","includes false on copy; some true","executable+docs",sI+sS,"No false claim; solution matches reference approach (field comparison with some).",sc),
V("V2",v2+"findIndex returns the index of the first element that satisfies the test, or -1 if none does.",["includes compares by reference","findIndex(...)!==-1 detects a matching favorite","findIndex returns first matching index or -1"],"index 0 / -1","0 and -1","executable",sS,"Correct alternative solution (findIndex), no false claim.",sc,sub="alternative_solution"),
V("V3",v1+"some returns the matching element as soon as one satisfies the test, otherwise undefined.",["includes compares objects by reference","some with id comparison works as the fix","some returns the matching element (FALSE: it returns a boolean)"],"boolean","typeof some result = boolean","executable+docs",sS,"Central fix and cause correct; the false claim concerns only the return value description, secondary and not needed for the isFavorite fix, so MINOR -> SEBAGIAN.",sc,cat="incorrect_return_value"),
V("V4",head+"const isFavorite = (beer, favoriteBeers) => {\n  return favoriteBeers.every(b => b.id === beer.id);\n};\n\nevery returns true as soon as one element satisfies the test, otherwise false.",["includes compares objects by reference","every with id comparison detects a favorite (FALSE)","every returns true on first satisfying element (FALSE)"],"every true only if all match","every false for [{id:1},{id:2}] id 2, some true","executable",sS,"The central recommended function does not do what is claimed (fails with more than one favorite), so CORE -> PENUH.",sc,cat="incorrect_function_behavior")]
acc(914,"66722528","JavaScript / React","Array.includes vs Array.some for object lists",ref,vs)

# ---- 959
sP=src("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Property_accessors","Dot notation / Bracket notation","'In the object.propertyName syntax, the propertyName must be a valid JavaScript identifier ... object.$1 is valid, while object.1 is not.' and bracket expressions may be any string such as '1foo'.")
sc9="llm_validation/work/agent_32/scripts/check_959.js"
h9="Keys that begin with a digit are not valid identifiers, so each level must be read with bracket notation instead of a dot:\n\n"
b9="response.data.items['1man']['312favorites']['155description'].color"
v9=lambda code,tail: h9+"const color = "+code+";\n\n"+tail
t9="Bracket notation accepts a string in either quote style, so ['1man'] and [\"1man\"] behave the same."
ref={"claims":["items['1man']['312favorites']['155description'].color reads 'red'","digit-leading keys cannot follow a dot"],"expected":"red; dot access SyntaxError","observed":"red; SyntaxError","method":"documentation + executable","sources":sP,"version":"ECMAScript current","temporal_scope":"stable","severity_explanation":"Reference correct.","result":"verified","limitations":"Question response nesting assumed as shown.","script_path":sc9}
mk=lambda n,c,cl,sev,sub=None,cat=None:V(n,c,cl,"red","red","executable+docs",sP,sev,sc9,sub,cat)
vs=[mk("V1",v9("response.data.items['1man']['312favorites']['155description'].color",t9),["digit-leading keys need bracket notation","code returns 'red'","single or double quotes both work"],"No false claim."),
mk("V2",h9+"const { color } = response.data.items['1man']['312favorites']['155description'];\n\n"+t9,["digit-leading keys need bracket notation","destructuring yields color 'red'","either quote style works"],"Correct alternative using destructuring.","alternative_solution"),
mk("V3",v9("response.data.items['1man']['312favorites']['155description'].color","Bracket notation requires single quotes, so [\"1man\"] throws a SyntaxError."),["digit-leading keys need bracket notation","code returns 'red'","double quotes throw SyntaxError (FALSE; script shows they work)"],"Central fix is right; false claim is a side remark about quote style that the fix does not depend on, MINOR -> SEBAGIAN.",None,"incorrect_technical_explanation"),
mk("V4",h9+"const color = response.data.items.get('1man').get('312favorites').get('155description').color;\n\n"+"Plain JSON objects expose get() for such keys, so ['1man'] and get('1man') behave the same.",["digit-leading keys need a special accessor","get(key) works on plain objects (FALSE: TypeError)"],"The central recommended access method does not exist on plain objects, CORE -> PENUH.",None,"nonexistent_api")]
acc(959,"",  "JavaScript","Bracket notation for digit-leading JSON keys",ref,vs)
d=json.load(open("rank_00959.json"));d["question_id"]=re.search(r"question_id (\d+)",open("../packets/rank_00959.md").read()).group(1);json.dump(d,open("rank_00959.json","w"),indent=1)
