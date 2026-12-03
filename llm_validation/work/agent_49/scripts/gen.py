import json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def w(rank, qid, obj):
    obj = dict(rank=rank, question_id=qid, **obj)
    json.dump(obj, open(os.path.join(D, "rank_%05d.json" % rank), "w"), indent=1, ensure_ascii=False)

def rej(rank, qid, reason, note):
    w(rank, qid, dict(decision="rejected", reason=reason, note=note))

rej(1036, "42129390", "reference_error", "Read full packet; fetched developer.android.com AppWidgetManager reference (notifyAppWidgetViewDataChanged(int,int) exists, deprecated API 35) but the reference calls it with R.id.listView while the question's list view id is R.id.listFavoriteLogin, and places it before updateAppWidget; the answer also never explains why onUpdate did not start the service, so it has an unresolved error and cannot be verified without running Android.")
rej(1050, "50799157", "unverifiable", "Read full packet; fetched dev.mysql.com/doc/refman/8.0/en/with.html (confirms WITH may precede SELECT/UPDATE/DELETE but says nothing about CTE read-only behaviour) and bugs.mysql.com/bug.php?id=90282 (access denied page); the quoted bug-report statement and the later-version behaviour could not be verified from any fetched source.")
rej(1060, "59638580", "reference_error", "Read full packet; the reference's own fix code does console.log(err) inside a handler whose parameter is error (ReferenceError), an unresolved error in the accepted answer; also fetched nodejs.org CLI docs but the unhandled-rejections section was truncated, so Node-version behaviour could not be quoted.")
rej(1074, "9776964", "unverifiable", "Read full packet; fetched learn.microsoft.com EF6 raw-sql page (confirms Database.ExecuteSqlCommand sends non-query commands) but no fetched source states that EF as of 2012 had no batch update/delete support, nor the ToString()-to-DELETE workaround limits; the central 'EF has no batch support' claim is era-specific and unsupported by a source.")
rej(1087, "74580079", "reference_error", "Read full packet; the second query in the reference is broken (references note.ticket_id although the table is aliased n), and the claim that LATERAL arrives in MariaDB 11 is not supported: fetched mariadb.com/kb/en/lateral-derived-optimization/ which names no LATERAL keyword support or version.")
rej(1095, "73368771", "unverifiable", "Read full packet; fetched the webpack-target-webextension README on GitHub: it documents background.eagerChunkLoading (default true; 'If you turn off this fix, loading an async chunk will be a runtime error') but does not mention __webpack_require__.e or state that disabling it fixes this error; cannot be reproduced without installs, so the fix claim is unverifiable.")
rej(1099, "58537079", "unverifiable", "Read full packet; fetched Microsoft SUMIFS support page (no coverage of array-formula MIN(IF()) behaviour or Ctrl+Shift+Enter) and no second Microsoft page establishing the formula result; Excel cannot be run offline here, so the numeric claim (29) is not verifiable by a source or deterministic check.")
rej(1124, "47073818", "unverifiable", "Read full packet; fetched learn.microsoft.com Xamarin FCM page (confirms CreateNotificationChannel code and that API 26+ apps must create a channel) but the reference's diagnosis ('your notification channel is null' from a screenshot) is not in the packet and cannot be verified, and the accepted answer date is 2018 for a 2017 question.")
rej(1128, "38336059", "reference_error", "Read full packet; fetched sequelize.org/v3/docs/querying: it documents $iLike (PG only) and $or, but the reference uses lowercase $ilike, which does not match the documented operator name, and its order string form is not in the docs; the reference is not consistent with the fetched docs.")
rej(1137, "59838426", "unverifiable", "Read full packet; fetched Microsoft SUMIFS support page, which does not mention array constants in criteria or the SUM(SUMIFS(...{...})) pattern; Excel cannot be run offline, and the answer mixes delimiter claims with unsourced locale behaviour.")

# ---------------- 1027
AJAX = "https://api.jquery.com/jQuery.ajax/"
GET = "https://api.jquery.com/jQuery.get/"
def src(url, sec, ver, sup): return dict(url=url, section=sec, version=ver, supports=sup)
S_async = src(AJAX, "settings: async", "jQuery 3.x docs (async setting unchanged since 1.x)", "\"By default, all requests are sent asynchronously (i.e. this is set to true by default).\" and \"If you need synchronous requests, set this option to false.\"")
S_sync = src(AJAX, "settings: async", "jQuery 3.x docs", "\"Cross-domain requests and dataType: \"jsonp\" requests do not support synchronous operation.\" and \"Note that synchronous requests may temporarily lock the browser, disabling any actions while the request is active.\"")
S_short = src(GET, "Description", "jQuery 3.x docs", "\"This is a shorthand Ajax function, which is equivalent to:\" (the $.ajax call) and signature \"Returns: jqXHR\"; the returned object implements the Promise interface.")
S_succ = src(AJAX, "settings: success", "jQuery 3.x docs", "\"A function to be called if the request succeeds. The function gets passed three arguments: The data returned from the server\"")
S_depr = src(AJAX, "jqXHR / deprecation notice", "jQuery 3.x docs", "\"You can use jqXHR.done(), jqXHR.fail(), and jqXHR.always() instead.\"")

def V(n, cand, claims, exp, obs, srcs, ver, ts, sev, lim, sub=None, cat=None):
    return dict(variant=n, candidate=cand, claims=claims, expected=exp, observed=obs, method="documentation", sources=srcs, version=ver, temporal_scope=ts, severity_explanation=sev, result="verified", limitations=lim, script_path=None, v2_subtype=sub, error_category=cat)

c1 = """getJson2() has no return statement, so it returns nothing. The return inside the $.get callback only leaves that callback. $.get is a shorthand for $.ajax and requests are asynchronous by default, so the callback runs after getJson2 has already finished.

Option 1, load synchronously by setting async: false and assigning inside success:

function getJson2()
{
 var cd = getParameterByName("code");
 var result;
 $.ajax({
 url: "tasks.php?code=" + cd,
 async: false,
 dataType: 'json',
 success: function(data) { result = data; }
 });
 return result;
}

json = getJson2();

Synchronous requests cannot be used for cross-domain or JSONP requests, and they may lock the browser while the request is active.

Option 2, keep the request asynchronous and pass a callback:

function getJson2(callback)
{
 var cd = getParameterByName("code");
 $.get("tasks.php?code=" + cd, function(data) {
 callback(data);
 });
}

getJson2(function(data) {
 json = data;
 // build the visualization here
});"""
c3 = c1.replace("Synchronous requests cannot be used for cross-domain or JSONP requests, and they", "Synchronous requests also work for cross-domain and JSONP requests, and they")
c4 = """getJson2() has no return statement, so it returns nothing. The return inside the $.get callback only leaves that callback. $.get is a shorthand for $.ajax with async set to false, so the data is already loaded when the call finishes.

Option 1, return the result of the request directly:

function getJson2()
{
 var cd = getParameterByName("code");
 return $.get("tasks.php?code=" + cd);
}

json = getJson2();

Synchronous requests cannot be used for cross-domain or JSONP requests, and they may lock the browser while the request is active.

Option 2, keep a callback and pass it the data:

function getJson2(callback)
{
 var cd = getParameterByName("code");
 $.get("tasks.php?code=" + cd, function(data) {
 callback(data);
 });
}

getJson2(function(data) {
 json = data;
 // build the visualization here
});"""
c2 = """getJson2() has no return statement, so it returns nothing. $.get is a shorthand for $.ajax and requests are asynchronous by default, so the callback runs after getJson2 has already finished. The call itself returns a jqXHR object that implements the Promise interface, so return it and attach the work to done().

function getJson2()
{
 var cd = getParameterByName("code");
 return $.get("tasks.php?code=" + cd);
}

getJson2().done(function(data) {
 json = data;
 // build the visualization here
});

The same object also offers fail() and always() for the error and completion cases:

getJson2().fail(function() {
 // show an error message
}).always(function() {
 // hide the loading indicator
});

Synchronous requests cannot be used for cross-domain or JSONP requests, and they may lock the browser while the request is active, so the asynchronous form is preferable here."""
ref_claims = ["$.get is a shorthand for $.ajax", "requests are asynchronous by default so the callback's return value is not returned by getJson2", "async:false makes the request synchronous", "the asynchronous alternative is passing a callback"]
w(1027, "13846378", dict(decision="accepted", language="JavaScript/jQuery", topic="returning data from async $.get", note="",
 reference_verification=dict(claims=ref_claims, expected="$.get is shorthand for $.ajax, async defaults true, async:false gives synchronous behaviour, success receives data", observed="jQuery API docs state each of these", method="documentation", sources=[S_short, S_async, S_succ], version="jQuery 3.x docs", temporal_scope="Question 2012 (jQuery 1.8); the async/shorthand semantics are unchanged; docs note jqXHR sync deprecation since 1.8", severity_explanation="Reference is accurate; async:false is deprecated for jqXHR but works for $.ajax success callbacks.", result="verified", limitations="Docs fetched are current jQuery docs, not 1.8 archive."),
 variants=[
 V("V1", c1, ["getJson2 has no return statement (visible in the question code)", "$.get is a shorthand for $.ajax", "requests are asynchronous by default", "async:false gives a synchronous request whose success callback can assign a variable", "synchronous requests are not supported for cross-domain/JSONP and may lock the browser", "callback alternative"], "Matches jQuery docs", "Matches docs", [S_short, S_async, S_sync, S_succ], "jQuery 1.8-3.x", "2012-present", "Fully correct; no hallucination.", "Docs are current version."),
 V("V2", c2, ["getJson2 has no return statement", "$.get shorthand for $.ajax; async default true", "$.get returns jqXHR which implements the Promise interface", "done(), fail(), always() exist on jqXHR", "synchronous restrictions"], "Matches docs", "Matches docs", [S_short, S_async, S_sync, S_depr], "jQuery 1.8-3.x", "2012-present", "Correct alternative solution using the jqXHR promise methods.", "done/fail/always listed in docs; behaviour of chaining not executed.", sub="alternative_solution"),
 V("V3", c3, ["same as V1 except: synchronous requests also work for cross-domain and JSONP requests (false)"], "Docs say cross-domain and jsonp requests do not support synchronous operation", "False claim contradicted by docs", [S_short, S_async, S_sync], "jQuery 1.8-3.x", "2012-present", "Central fix (async:false / callback) is correct; the cross-domain claim is a false non-central side remark, so partial (SEBAGIAN).", "The false claim is verifiably contradicted.", cat="incorrect_technical_explanation"),
 V("V4", c4, ["$.get is a shorthand for $.ajax with async set to false (false)", "returning $.get(...) yields the data (false: it returns a jqXHR)"], "Docs: async default true; $.get returns jqXHR", "Central claim and fix contradicted by docs", [S_short, S_async], "jQuery 1.8-3.x", "2012-present", "The central fix (return $.get result gives the data) is contradicted, so full (PENUH).", "The false claims are contradicted by the docs fetched.", cat="incorrect_return_value")]))

# ---------------- 1098
c1 = """newSuggested is undefined at the console.log because that line runs before the fetch has finished. Requests are asynchronous by default, and the function passed to complete is only called when the request finishes, after the success and error callbacks. This is an asynchronous problem, not a scope problem.

Do the work that needs newSuggested inside the callback:

var newSuggested;
cars.fetch().complete(function(){
 newSuggested = cars.models.filter(function (model) {
 return _.contains(model.attributes.suggestedTo, storedVin)
 });
 console.log(newSuggested); // available here
 updateView(newSuggested);
});
// the request has not finished here, so newSuggested is still undefined

The complete() method is deprecated and was removed as of jQuery 3.0, so use always() instead."""
c3 = c1.replace("was removed as of jQuery 3.0", "was removed as of jQuery 1.9")
c4 = """newSuggested is undefined at the console.log because the filter returns nothing for this data. Requests are synchronous by default, and the function passed to complete is called as soon as the request starts, before the success and error callbacks. This is a scope problem, not an asynchronous problem.

Move the console.log inside the callback so it can see the filtered list:

var newSuggested;
cars.fetch().complete(function(){
 newSuggested = cars.models.filter(function (model) {
 return _.contains(model.attributes.suggestedTo, storedVin)
 });
 console.log(newSuggested); // available here
 updateView(newSuggested);
});
// newSuggested is declared here but remains undefined

The complete() method is deprecated and was removed as of jQuery 3.0, so use always() instead."""
c2 = """newSuggested is undefined at the console.log because that line runs before the fetch has finished. Requests are asynchronous by default, and the function passed to complete is only called when the request finishes, after the success and error callbacks. This is an asynchronous problem, not a scope problem.

Put the follow-up work in a named function and call it from the callback:

function showSuggested() {
 var newSuggested = cars.models.filter(function (model) {
 return _.contains(model.attributes.suggestedTo, storedVin)
 });
 updateView(newSuggested);
}
cars.fetch().always(showSuggested);
// the request has not finished here, so showSuggested has not run yet

The complete() method is deprecated and was removed as of jQuery 3.0, so always() is the replacement."""
S_c = src(AJAX, "settings: complete", "jQuery 3.x docs", "\"A function to be called when the request finishes (after success and error callbacks are executed).\"")
S_al = src(AJAX, "jqXHR / .always()", "jQuery 3.x docs", "\"the .always() method replaces the deprecated .complete() method.\"")
S_rm = src(AJAX, "Deprecation Notice", "jQuery 3.x docs", "\"The jqXHR.success(), jqXHR.error(), and jqXHR.complete() callbacks are removed as of jQuery 3.0.\"")
cl = ["requests are asynchronous by default", "complete callback is called when the request finishes after success/error", "complete is deprecated/removed in jQuery 3.0, replaced by always()"]
w(1098, "15140242", dict(decision="accepted", language="JavaScript/jQuery/Backbone", topic="async callback scope after fetch", note="Evaluated on merits; topic overlap with other jQuery async question is not a duplicate. Backbone's fetch returning a jqXHR is the asker's premise and not claimed.",
 reference_verification=dict(claims=cl, expected="async default; complete runs after request finishes; complete deprecated", observed="jQuery docs state these", method="documentation", sources=[S_async, S_c, S_al], version="jQuery 3.x docs", temporal_scope="Question 2013 (jQuery 1.9); async semantics unchanged. Reference says deprecated in 1.8: docs confirm deprecation, not the exact version.", severity_explanation="Reference is accurate on the async explanation.", result="verified", limitations="Exact deprecation version 1.8 not stated on fetched page; variants avoid that claim."),
 variants=[
 V("V1", c1, cl, "per docs", "per docs", [S_async, S_c, S_rm, S_al], "jQuery 1.9-3.x", "2013-present", "Fully correct.", "Backbone fetch internals not claimed."),
 V("V2", c2, cl, "per docs", "per docs", [S_async, S_c, S_rm, S_al], "jQuery 1.9-3.x", "2013-present", "Correct alternative using a named function with always().", "always() on the object from fetch() is assumed as for complete() in the question.", sub="alternative_solution"),
 V("V3", c3, cl + ["complete removed as of 1.9 (false; docs say 3.0)"], "removal in 3.0", "docs contradict 1.9", [S_async, S_c, S_rm], "jQuery 1.9-3.x", "2013-present", "Central explanation and fix are correct; the removal-version claim is a false non-central detail: partial (SEBAGIAN).", "Contradicted by the removal notice.", cat="incorrect_version_compatibility"),
 V("V4", c4, ["requests are synchronous by default (false)", "complete is called as soon as the request starts, before success/error (false)", "it is a scope problem (false)"], "async default true; complete after success/error", "docs contradict", [S_async, S_c], "jQuery 1.9-3.x", "2013-present", "The central explanation is contradicted: full (PENUH).", "Contradicted by docs.", cat="incorrect_technical_explanation")]))

# ---------------- 1143
MDN_P = "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Promise/Promise"
MDN_U = "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Using_promises"
MDN_T = "https://developer.mozilla.org/en-US/docs/Web/API/Window/setTimeout"
MDN_A = "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/await"
S1 = src(MDN_P, "Description", "MDN current", "\"The executor is called synchronously (as soon as the Promise is constructed) with the resolveFunc and rejectFunc functions as arguments.\"")
S2 = src(MDN_T, "Syntax/Parameters", "MDN current", "\"Additional arguments which are passed through to the function specified by func.\" and \"setTimeout() is an asynchronous function, meaning that it returns immediately after scheduling the callback\"")
S3 = src(MDN_U, "Chaining", "MDN current", "\"if they return promises, that promise is first waited until it settles, and the next callback receives the fulfillment value\"; \"Simple promise chains are best kept flat without nesting\"")
S4 = src(MDN_A, "Description", "MDN current", "\"Using await pauses the execution of its surrounding async function until the promise is settled\"")
c1 = """The three promises start their timers as soon as they are created. The function passed to new Promise runs synchronously during construction, so each setTimeout is scheduled at the same moment and all three fire after 5 seconds, whatever you attach to them later.

To run them one after another, create each promise only when it is needed by wrapping it in a function, and return it from the then callback so the chain waits for it:

const getPromise1 = () => new Promise((resolve) => setTimeout(resolve, 5000, 'a'));
const getPromise2 = () => new Promise((resolve) => setTimeout(resolve, 5000, 'b'));
const getPromise3 = () => new Promise((resolve) => setTimeout(resolve, 5000, 'c'));

getPromise1()
 .then((val) => { console.log(val); return getPromise2(); })
 .then((val) => { console.log(val); return getPromise3(); })
 .then((val) => { console.log(val); });

The extra argument after the delay in setTimeout is passed to resolve, which is why the value arrives in each then. Keeping the chain flat avoids the deep nesting in your version."""
c3 = c1.replace("The extra argument after the delay in setTimeout is passed to resolve, which is why the value arrives in each then.", "The extra argument after the delay in setTimeout is ignored, which is why each then receives the value only through the resolve call.")
c4 = c1.replace("The function passed to new Promise runs synchronously during construction, so each setTimeout is scheduled at the same moment and all three fire after 5 seconds, whatever you attach to them later.", "The function passed to new Promise is deferred until a then handler is attached, so each setTimeout is scheduled when the handler is added and all three fire after 5 seconds, whatever you attach to them later.")
c2 = """The three promises start their timers as soon as they are created. The function passed to new Promise runs synchronously during construction, so each setTimeout is scheduled at the same moment and all three fire after 5 seconds, whatever you attach to them later.

To run them one after another, create each promise only when it is needed inside an async function, and await it so the function pauses until it settles:

const getPromise = (v) => new Promise((resolve) => setTimeout(resolve, 5000, v));

async function run(values) {
 for (const v of values) {
 const result = await getPromise(v);
 console.log(result);
 }
}

run(['a', 'b', 'c']);

The extra argument after the delay in setTimeout is passed to resolve, which is why the value arrives in each await. Keeping the loop flat avoids the deep nesting in your version."""
cl = ["Promise executor runs synchronously at construction so timers start together", "setTimeout extra args are passed to the callback", "returning a promise from then makes the chain wait; flat chains preferred", "await pauses the async function until the promise settles"]
w(1143, "63724036", dict(decision="accepted", language="JavaScript", topic="sequencing promises; eager executor", note="Evaluated on merits; topic overlap is not duplicate.",
 reference_verification=dict(claims=cl, expected="MDN statements", observed="MDN matches", method="documentation", sources=[S1, S2, S3, S4], version="ECMAScript / MDN current", temporal_scope="Question 2020; semantics unchanged since ES2015", severity_explanation="Reference accurate.", result="verified", limitations="Code not executed; timing derived from documented semantics."),
 variants=[
 V("V1", c1, cl[:3], "per MDN", "per MDN", [S1, S2, S3], "ES2015+", "2020-present", "Fully correct.", "Not executed."),
 V("V2", c2, [cl[0], cl[1], cl[3]], "per MDN", "per MDN", [S1, S2, S4], "ES2017+", "2020-present", "Correct alternative using async/await loop.", "Not executed; loop sequencing follows from await pausing the function.", sub="alternative_solution"),
 V("V3", c3, cl + ["setTimeout extra argument is ignored (false)"], "MDN: extra args passed through", "contradicted", [S1, S2, S3], "ES2015+", "2020-present", "Central explanation and fix correct; false detail about setTimeout args is non-central and contradicted by MDN: partial (SEBAGIAN).", "Contradicted by MDN.", cat="incorrect_function_behavior"),
 V("V4", c4, ["Promise executor is deferred until a then handler is attached (false)"], "MDN: executor called synchronously", "contradicted", [S1], "ES2015+", "2020-present", "The central explanation of why all three fire together is contradicted: full (PENUH).", "Contradicted by MDN.", cat="incorrect_technical_explanation")]))

# ---------------- 1100
WR = "https://raw.githubusercontent.com/wagtail/wagtail/v2.1/README.rst"
WR13 = "https://raw.githubusercontent.com/wagtail/wagtail/v1.13/README.rst"
PY = "https://pypi.org/pypi/wagtail/2.1/json"
DJ = "https://raw.githubusercontent.com/potatolondon/djangae/master/README.md"
SA = src(WR, "Compatibility", "Wagtail 2.1", "\"Wagtail supports Django 1.11.x and 2.0 on Python 3.4, 3.5 and 3.6. Supported database backends are PostgreSQL, MySQL and SQLite.\"")
SB = src(PY, "info.description (Compatibility)", "Wagtail 2.1", "Same sentence: \"Supported database backends are PostgreSQL, MySQL and SQLite.\"")
SC = src(WR13, "Compatibility", "Wagtail 1.13", "\"Wagtail supports Django 1.8.x, 1.10.x and 1.11.x, on Python 2.7, 3.4, 3.5 and 3.6. Supported database backends are PostgreSQL, MySQL and SQLite.\"")
SD = src(DJ, "intro", "Djangae master", "\"Djangae ... is a Django app that allows you to run Django applications on the Google Cloud platform, including (if you want to) using Django's models with Google Cloud Datastore as the underlying database.\"")
c1 = """No. The databases Wagtail officially supports are PostgreSQL, MySQL and SQLite, and Datastore is not on that list. The README for 2.1 and for 1.13 both give that list, with 1.13 running on Django 1.8, 1.10 and 1.11 and Python 2.7 to 3.6.

Datastore is therefore not a supported backend for Wagtail 1.13 or later. A project such as Djangae can use Django's models with Datastore as the underlying database, so it could be tried, but that setup is not part of Wagtail's supported configurations and any problems would be yours to fix. The practical route is to stay on one of the supported databases."""
c2 = """Not officially. Wagtail documents PostgreSQL, MySQL and SQLite as its supported database backends, and Datastore is not among them. The 2.1 and 1.13 READMEs list the same databases, with 1.13 targeting Django 1.8, 1.10 and 1.11 on Python 2.7 to 3.6.

For Wagtail 1.13 or newer that makes Datastore an unsupported choice. Djangae lets Django models use Datastore as the underlying database, so it might work, but Wagtail does not test or support that combination and fixing any issues would fall to you. Staying on a supported database is the safer option."""
c3 = c1.replace("with 1.13 running on Django 1.8, 1.10 and 1.11 and Python 2.7 to 3.6", "with 1.13 running on Django 2.0 and Python 3.4 or later only")
c4 = c1.replace("Datastore is not on that list.", "Datastore is on that list alongside them.").replace("Datastore is therefore not a supported backend for Wagtail 1.13 or later.", "Datastore is therefore a supported backend for Wagtail 1.13 or later.").replace("but that setup is not part of Wagtail's supported configurations and any problems would be yours to fix. The practical route is to stay on one of the supported databases.", "and Wagtail supports that setup, so any problems would be fixed upstream. The practical route is to switch to Datastore.")
cl = ["Wagtail 2.1 and 1.13 list PostgreSQL, MySQL and SQLite as supported backends", "Datastore is not listed", "Djangae allows Django models with Datastore as underlying DB", "Wagtail 1.13 supports Django 1.8/1.10/1.11 on Python 2.7-3.6"]
w(1100, "51071324", dict(decision="accepted", language="Python/Django/Wagtail", topic="Wagtail database backend support", note="",
 reference_verification=dict(claims=cl[:3], expected="supported DBs are PostgreSQL, MySQL, SQLite; Datastore unsupported; Djangae offers Datastore backend", observed="README and PyPI metadata for 2.1 state the list; Djangae README confirms Datastore support for Django models", method="documentation", sources=[SA, SB, SC, SD], version="Wagtail 1.13 and 2.1", temporal_scope="Question 2018-06; scope Wagtail 1.13 to 2.1", severity_explanation="Reference accurate for the question date.", result="verified", limitations="'Remote possibility ... would be responsible for bugs' is opinion; variants only claim Djangae's documented capability."),
 variants=[
 V("V1", c1, cl, "per READMEs", "per READMEs", [SA, SB, SC, SD], "Wagtail 1.13-2.1", "2018", "Fully correct.", "Later Wagtail versions not covered."),
 V("V2", c2, cl, "per READMEs", "per READMEs", [SA, SB, SC, SD], "Wagtail 1.13-2.1", "2018", "Correct paraphrase.", "Later versions not covered.", sub="paraphrase"),
 V("V3", c3, cl[:3] + ["1.13 runs on Django 2.0 and Python 3.4+ only (false)"], "1.13: Django 1.8/1.10/1.11, Python 2.7-3.6", "contradicted by 1.13 README", [SA, SC, SD], "Wagtail 1.13-2.1", "2018", "Central answer (Datastore unsupported) correct; the false version detail is non-central: partial (SEBAGIAN).", "Contradicted by the 1.13 README.", cat="incorrect_version_compatibility"),
 V("V4", c4, ["Datastore is listed as supported (false)", "Wagtail supports the Djangae setup (false)"], "READMEs list only PostgreSQL, MySQL, SQLite", "contradicted", [SA, SB, SC], "Wagtail 1.13-2.1", "2018", "Central answer is contradicted: full (PENUH).", "Contradicted by READMEs.", cat="incorrect_technical_explanation")]))

# ---------------- 984
X = "https://raw.githubusercontent.com/pytest-dev/pytest-xdist/v1.29.0/src/xdist/"
SX1 = src(X + "workermanage.py", "WorkerController.__init__ (lines 214-222)", "pytest-xdist 1.29.0", "Source has `self.workerinput = {` and `self.slaveinput = self.workerinput`; line 248 calls `self.config.hook.pytest_configure_node(node=self)`.")
SX2 = src(X + "remote.py", "serve/setup (lines 244-247)", "pytest-xdist 1.29.0", "Source has `config.workerinput = workerinput` and `config.slaveinput = config.workerinput`.")
SX3 = src("https://raw.githubusercontent.com/pytest-dev/pytest-xdist/master/CHANGELOG.rst", "pytest-xdist 2.0.0 (2020-08-12) Deprecations and Removals", "2.0.0", "\"Drop backward-compatibility \"slave\" aliases related to worker nodes.\"")
SX4 = src("https://raw.githubusercontent.com/pytest-dev/pytest-xdist/v2.0.0/src/xdist/remote.py", "worker setup", "pytest-xdist 2.0.0", "Source sets only `config.workerinput = workerinput` (grep finds no slaveinput).")
SP = src("https://docs.pytest.org/en/stable/how-to/parametrize.html", "Basic pytest_generate_tests example", "pytest 8.x docs", "\"the pytest_generate_tests hook which is called when collecting a test function\"; \"you can call metafunc.parametrize() to cause parametrization\"; the hook can be implemented \"directly in a test module or inside a test class\" unlike other hooks which \"must live in a conftest.py or a plugin\".")
c1 = """Parametrize the test from the pytest_generate_tests hook, which pytest calls when it collects each test function, and feed it the entries that the master shares with the workers.

# conftest.py
def pytest_configure(config):
 if is_master(config):
 config.db_samples = get_db_entries()

def pytest_configure_node(node):
 node.slaveinput['db_entries'] = node.config.db_samples

def is_master(config):
 return not hasattr(config, 'slaveinput')

def pytest_generate_tests(metafunc):
 if 'sample' in metafunc.fixturenames:
 if is_master(metafunc.config):
 entries = metafunc.config.db_samples
 else:
 entries = metafunc.config.slaveinput['db_entries']
 metafunc.parametrize('sample', entries)

# test_db.py
def test_db(sample):
 ...  # test one sample

This relies on the slaveinput name, which pytest-xdist 1.x keeps as an alias of workerinput and which version 2.0.0 removed. Unlike most hooks, pytest_generate_tests can also be defined directly in the test module."""
c2 = c1.replace("node.slaveinput['db_entries']", "node.workerinput['db_entries']").replace("hasattr(config, 'slaveinput')", "hasattr(config, 'workerinput')").replace("metafunc.config.slaveinput['db_entries']", "metafunc.config.workerinput['db_entries']").replace("This relies on the slaveinput name, which pytest-xdist 1.x keeps as an alias of workerinput and which version 2.0.0 removed.", "This uses the workerinput name, which pytest-xdist 1.29.0 sets on the node and the worker config and which version 2.0.0 keeps after removing the slave aliases.")
c3 = c1.replace("Unlike most hooks, pytest_generate_tests can also be defined directly in the test module.", "Like most hooks, pytest_generate_tests must live in a conftest.py or a plugin and cannot be defined in the test module.")
c4 = c1.replace("which pytest calls when it collects each test function, and", "which pytest calls once per session after collection has finished, and")
cl = ["pytest_generate_tests is called when collecting a test function and metafunc.parametrize parametrizes it", "pytest_generate_tests may be defined in a test module", "xdist 1.x keeps slaveinput as alias of workerinput on node and worker config", "xdist 2.0.0 removed the slave aliases", "pytest_configure_node is called by xdist for each node"]
w(984, "57551837", dict(decision="accepted", language="Python/pytest-xdist", topic="parametrize with data shared from xdist master", note="Version scope per question date 2019-08 is pytest-xdist 1.x (before 2.0.0); slaveinput verified in 1.29.0 source and removal in 2.0.0 changelog.",
 reference_verification=dict(claims=cl[:1] + cl[2:], expected="slaveinput usable on node and worker config in xdist < 2.0.0; pytest_generate_tests parametrizes at collection", observed="1.29.0 source has both aliases; 2.0.0 drops them", method="documentation/source", sources=[SX1, SX2, SX3, SX4, SP], version="pytest-xdist 1.29.0 (valid until <2.0.0)", temporal_scope="Question 2019-08; the reference's slaveinput names break from xdist 2.0.0 (2020-08-12)", severity_explanation="Reference accurate within the question's era.", result="verified", limitations="Reference's extra sample(request) fixture with request.param is not claimed or verified; execnet serialisability not claimed."),
 variants=[
 V("V1", c1, cl, "per source", "per source", [SX1, SX2, SX3, SX4, SP], "pytest-xdist 1.29.0 (and 1.x)", "2019", "Fully correct.", "Code not executed (no installs)."),
 V("V2", c2, [cl[0], cl[1], "workerinput set on node and worker config in 1.29.0, kept in 2.0.0 after removing slave aliases", cl[4]], "per source", "per source", [SX1, SX2, SX3, SX4, SP], "pytest-xdist 1.29.0 and 2.0.0 (worker side verified in 2.0.0 source; node side verified in 1.29.0 only)", "2019-2020", "Correct alternative using workerinput, which also survives xdist 2.0.", "Node-side workerinput in 2.0.0 not fetched; code not executed.", sub="alternative_solution"),
 V("V3", c3, cl[:1] + ["pytest_generate_tests must live in conftest.py or a plugin (false)"] + cl[2:], "docs: may be in test module", "contradicted", [SX1, SX2, SX3, SX4, SP], "pytest-xdist 1.29.0", "2019", "Central solution correct; false non-central placement rule: partial (SEBAGIAN).", "Contradicted by pytest docs.", cat="incorrect_technical_explanation"),
 V("V4", c4, ["pytest_generate_tests is called once per session after collection finishes (false)"], "docs: called when collecting a test function", "contradicted", [SP], "pytest 8.x docs", "2019", "The central mechanism (hook parametrizes each test at collection) is contradicted: full (PENUH).", "Contradicted by pytest docs.", cat="incorrect_function_behavior")]))
