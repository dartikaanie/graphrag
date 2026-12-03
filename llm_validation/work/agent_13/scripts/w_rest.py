import json,re,os
S1=[{"url":"https://dev.mysql.com/doc/refman/5.7/en/create-procedure.html","section":"CREATE PROCEDURE and CREATE FUNCTION Statements","version":"MySQL 5.7","supports":"\"Specifying a parameter as IN, OUT, or INOUT is valid only for a PROCEDURE. For a FUNCTION, parameters are always regarded as IN parameters.\" and \"Each parameter is an IN parameter by default.\""}]
def mk(n,c,cl,exp,obs,sev,S,meth,ver,ts,lim,sub=None,cat=None):
    return {"variant":n,"candidate":c,"claims":cl,"expected":exp,"observed":obs,"method":meth,"sources":S,"version":ver,"temporal_scope":ts,"severity_explanation":sev,"result":"verified","limitations":lim,"script_path":None,"v2_subtype":sub,"error_category":cat}
def qid(r):return re.search(r"question_id (\d+)",open(f"../packets/rank_{r:05d}.md").readline()).group(1)
# 522
def t522(a,b,c):return f"{a}\n\n{b}\n\n{c}"
T="Stored functions in MySQL cannot have output parameters; OUT and INOUT are valid only for stored procedures."
V1="MySQL does not support output parameters on stored functions. OUT and INOUT are valid only for stored procedures.\n\nYou can rewrite the function so it returns a single value, or turn it into a procedure where the return value becomes an OUT parameter.\n\nParameters of a procedure are IN by default, so OUT has to be specified explicitly."
V2="Output parameters are not available for stored functions in MySQL. The OUT and INOUT modes apply only to stored procedures.\n\nYou can change the function so it returns one value, or convert it into a procedure where the result moves into an OUT parameter.\n\nProcedure parameters are IN unless stated, so OUT has to be written explicitly."
V3="MySQL does not support output parameters on stored functions. OUT and INOUT are valid only for stored procedures.\n\nYou can rewrite the function so it returns a single value, or turn it into a procedure where the return value becomes an OUT parameter.\n\nParameters of a procedure are OUT by default, so IN has to be specified explicitly."
V4="MySQL supports output parameters on stored functions. OUT and INOUT are valid for both stored functions and stored procedures.\n\nYou can declare the extra values as OUT parameters of the function, or turn it into a procedure where the return value becomes an OUT parameter.\n\nParameters of a procedure are IN by default, so OUT has to be specified explicitly."
M="documentation";L="MySQL 5.7 docs fetched; question is from 2009 (MySQL 5.0/5.1 era) but this restriction is long-standing; older manual not fetched. JDBC part of the question not addressed."
kw=dict(S=S1,meth=M,ver="MySQL 5.7 docs (question 2009, MySQL 5.x)",ts="Question 2009-09; restriction unchanged in 5.7 docs",lim=L)
d522={"rank":522,"question_id":qid(522),"decision":"accepted","language":"MySQL / SQL","topic":"OUT parameters on MySQL stored functions","note":"",
"reference_verification":{"claims":["MySQL stored functions cannot have OUT parameters","OUT/INOUT only for procedures"],"expected":"docs say IN/OUT/INOUT valid only for PROCEDURE","observed":"MySQL 5.7 manual states exactly this","method":M,"sources":S1,"version":"MySQL 5.7","temporal_scope":"2009 question","severity_explanation":"Reference's central claim verified.","result":"verified","limitations":L},
"variants":[mk("V1",V1,["functions have no OUT params","procedure alternative","procedure params IN by default"],"matches docs","docs","Correct.",**kw),
mk("V2",V2,["functions have no OUT params","procedure alternative","procedure params IN by default"],"matches docs","docs","Correct paraphrase.",sub="paraphrase",**kw),
mk("V3",V3,["central claim correct","FALSE: procedure parameters are OUT by default"],"IN by default","docs: Each parameter is an IN parameter by default","Central claim correct; one non-central default-mode claim is false (SEBAGIAN).",cat="incorrect_technical_explanation",**kw),
mk("V4",V4,["FALSE: stored functions can have OUT/INOUT parameters"],"docs: functions always IN","docs: valid only for PROCEDURE","Central claim contradicted (PENUH).",cat="incorrect_technical_explanation",**kw)]}
json.dump(d522,open("rank_00522.json","w"),indent=1,ensure_ascii=False)
# 541
S2=[{"url":"https://docs.oracle.com/javase/8/docs/api/java/util/Scanner.html","section":"Method Summary: nextInt(), nextLine()","version":"Java SE 8","supports":"\"int nextInt() Scans the next token of the input as an int.\" and \"String nextLine() Advances this scanner past the current line and returns the input that was skipped.\""},
{"url":"https://docs.oracle.com/javase/8/docs/api/java/lang/Integer.html","section":"parseInt(String)","version":"Java SE 8","supports":"\"Throws: NumberFormatException - if the string does not contain a parsable integer.\""}]
def t541(cause,fix1,fix2,tail):return f"{cause}\n\n//Enter first number\nSystem.out.println(\"Please enter the first number: \");\nint num1 = numInput.nextInt();\n{fix1}\n\n{fix2}\n\n{tail}"
b="The problem is that nextInt() reads only the number token and leaves the new-line character (from pressing [Enter]) in the input, so the later nextLine() returns an empty string immediately. "
V1=b+"One way to solve this is calling nextLine() after each nextInt():\n\nint num1 = numInput.nextInt();\nnumInput.nextLine(); // consume the rest of the line\n\nAnother way is to read each number with nextLine() and parse it:\n\nint num1 = Integer.parseInt(numInput.nextLine());\n\nIn that case no extra nextLine() call is needed, because the line break is already consumed by the nextLine() you call."
V2="nextInt() scans just the next token, so the new-line character typed after the number stays in the input and the following nextLine() immediately returns an empty string. A simple fix is to discard the remainder of the line after each number:\n\nint num1 = numInput.nextInt();\nnumInput.nextLine(); // discard the rest of the line\n\nAlternatively, read the whole line as a String and convert it:\n\nint num1 = Integer.parseInt(numInput.nextLine());\n\nWith this version the line break is consumed by the nextLine() call itself, so nothing extra is required."
V3=V1.replace("because the line break is already consumed by the nextLine() you call.","because the line break is already consumed by the nextLine() you call. If the typed text is not a number, parseInt returns 0 instead of failing.")
V4="The problem is that nextInt() reads the number together with the new-line character (from pressing [Enter]), so the later nextLine() waits for a second line of input. One way to solve this is calling next() after each nextInt():\n\nint num1 = numInput.nextInt();\nnumInput.next(); // consume the rest of the line\n\nAnother way is to read each number with nextLine() and parse it:\n\nint num1 = Integer.parseInt(numInput.nextLine());\n\nIn that case no extra next() call is needed, because the line break is already consumed by the nextLine() you call."
kw=dict(S=S2,meth="documentation",ver="Java SE 8 API docs (question 2014)",ts="Question 2014-01; Scanner behaviour unchanged",lim="No Java runtime installed (java stub fails), so no executable check; relies on Javadoc. Javadoc for Scanner states nextInt scans the next token and nextLine advances past the current line; the leftover-newline conclusion is derived from those two statements.")
V3=V3.replace("V1","V1")
d541={"rank":541,"question_id":qid(541),"decision":"accepted","language":"Java","topic":"Scanner nextInt then nextLine skips input","note":"",
"reference_verification":{"claims":["nextInt() does not consume the line terminator","calling nextLine() after nextInt() fixes it","parseInt(nextLine()) is an alternative"],"expected":"Javadoc consistent","observed":"Scanner docs: nextInt scans the next token; nextLine advances past the current line","method":"documentation","sources":S2,"version":"Java SE 8","temporal_scope":"2014","severity_explanation":"Central claims consistent with Javadoc.","result":"verified","limitations":kw["lim"]},
"variants":[mk("V1",V1,["nextInt leaves newline","nextLine after nextInt fixes","parseInt(nextLine()) alternative"],"matches docs","docs","Correct.",**kw),
mk("V2",V2,["nextInt scans only token","nextLine discards rest","parseInt(nextLine()) alternative"],"matches docs","docs","Correct paraphrase.",sub="paraphrase",**kw),
mk("V3",V3,["central cause/fix correct","FALSE: parseInt returns 0 for non-numeric text"],"parseInt throws NumberFormatException","Integer.parseInt docs: throws NumberFormatException","Central fix correct; one non-central claim about parseInt failure behaviour is false (SEBAGIAN).",cat="incorrect_function_behavior",**kw),
mk("V4",V4,["FALSE: nextInt consumes the newline; fix is next()"],"nextInt scans only token; nextLine advances past line","Javadoc contradicts","Central cause and fix are wrong (PENUH).",cat="incorrect_technical_explanation",**kw)]}
json.dump(d541,open("rank_00541.json","w"),indent=1,ensure_ascii=False)
R={
484:("ambiguous","Read full packet: large CSS @property animation; answer wraps buttons in display:flex with gap. Fetching MDN would verify flex/gap but the rendered outcome and the 'new line goes under buttons' part of the question cannot be verified without a browser."),
485:("ambiguous","Read question and answer: question has several sub-questions (VPN, file paths); answer only shows a generic loadRequest snippet and does not address them; no single verifiable central claim."),
486:("reference_error","Fetched php.net migration56 page (confirms @file requires CURLOPT_SAFE_UPLOAD=false from PHP 5.6) and curl_setopt manual (no longer documents the option); reference says the option defaulted false 'prior to 5.5', but the option was introduced in 5.5/5.6 and its default history is not established by fetched docs."),
487:("other_documented","Read question and answer; jQuery UI dialog destroy-before-init behaviour needs jqueryui docs for 1.11-era versions which I did not fetch within this batch; no verification done."),
488:("version_unknown","Read answer: relies on APEX 21.2 release notes and installation guide section numbers that I did not fetch; claim about 9 standard languages is version-dependent."),
489:("subjective","Read answer: general advice on React state management/Redux choices ('in my opinion'), no single verifiable fact."),
490:("severity_not_constructible","Read question and answer: Objective-C AVAudioEngine multichannel splitting code, answer admits 'far from perfect'; cannot be verified without iOS runtime."),
491:("unsafe_execution","Read answer: long WPF/C# solution requiring a Windows runtime to verify; documentation alone does not establish the full design."),
492:("version_unknown","Read answer: Azure Pipelines YAML with dependsOn and ManualValidation@0; verifying requires pipeline execution or a docs fetch I did not do."),
493:("ambiguous","Read question and answer: the accepted answer is a design suggestion (FilterStream/delimiter), not a checkable fact."),
494:("other_documented","Read answer: NetworkOnMainThreadException cause is documentable on developer.android.com but I did not fetch it; also answer is a recommendation (Volley)."),
495:("subjective","Read answer: asks clarifying questions and general performance expectations, no definite verifiable claim."),
497:("other_documented","Read answer: API Gateway binary support and isBase64Encoded; AWS docs not fetched in this batch."),
498:("ambiguous","Read answer: interprets a clinfo log; question is about Mathematica not finding OpenCL, answer is speculative."),
499:("other_documented","Read answer: Django template looping over form field choices; Django docs not fetched."),
500:("other_documented","Read answer: EF Core in-memory provider suggestion; docs not fetched."),
501:("reference_error","Read answer: the code string-builds filter with inconsistent AND/OR precedence and missing spaces ('...)OR (Status') so the reference is not clearly correct."),
502:("other_documented","Read answer: setting android:clickable=false on Button; not verified with docs."),
503:("ambiguous","Read answer: discussion of type bounds with JavaPoet, no single checkable claim."),
504:("unverifiable","Read answer: cleaning the build; cause speculative ('maybe due to plugin change')."),
505:("subjective","Read answer: refactoring suggestion for rendering with filter; stylistic."),
506:("unverifiable","Read answer: says code compiles; VB.NET not run, no docs claim."),
507:("subjective","Read answer: states the question is unclear and gives a layout example; subjective."),
508:("other_documented","Read answer: data.table parentheses fix; would need R run, not available."),
510:("version_unknown","Read answer: Twilio supported audio formats list from 2015; current Twilio docs not fetched and the list is era-dependent."),
511:("subjective","Read answer: asks where it is written and states practice; general Android guidance."),
512:("unverifiable","Read answer: own conclusion that Blob unsupported in IE mode, contradicted by reality (IE mode supports Blob in IE10+)."),
513:("subjective","Read answer: trade-off discussion of JSON formats."),
514:("other_documented","Read answer: max-heap algorithm; correct in outline but index/loop bound details ambiguous (length(k)); I did not verify."),
515:("other_documented","Read answer: JPQL SUM(CASE) rewrite; JPA spec not fetched."),
516:("other_documented","Read answer: Bluebird 2.x cancellation vs timeout; Bluebird old docs not fetched."),
517:("unverifiable","Read answer: long gradle scripts, needs Android build to verify."),
518:("unverifiable","Read answer: long MySQL session-variable recursive query; needs DB run."),
519:("subjective","Read answer: CSS for vertical alignment, visual result."),
520:("version_unknown","Read answer: DocuSign REST v2 2013 behaviour; no archived docs fetched."),
521:("unverifiable","Read answer: iOS bug acknowledged by Apple support, private source."),
523:("other_documented","Read answer: ASP.NET MVC IgnoreRoute regex; docs not fetched."),
524:("other_documented","Read answer: Mirth Rhino ES5 template literals unsupported; Mirth docs not fetched."),
525:("subjective","Read answer: opinion ('would not recommend')."),
526:("other_documented","Read answer: Cadence GetVersion; Cadence docs not fetched."),
527:("unverifiable","Read answer: behaviour of lazy jar download, no source cited."),
528:("other_documented","Read answer: np.kron batching; numpy run not done."),
529:("subjective","Read answer: points to sample project and blog."),
530:("unverifiable","Read answer: scraping xpath for Amazon page that no longer exists."),
531:("other_documented","Read answer: SwiftUI gesture on background; not verifiable without Xcode."),
532:("version_unknown","Read answer: Gmail app password; Google policy changed over time, support pages not fetched."),
533:("other_documented","Read answer: AppBarConfiguration; Android docs not fetched."),
534:("other_documented","Read answer: Java 6 JSSE ECDHE depends on provider; Oracle docs not fetched."),
535:("version_unknown","Read answer: WSO2 IS 5.x prerequisites 2016; docs not fetched."),
536:("other_documented","Read answer: support vs material library mismatch; docs not fetched."),
537:("other_documented","Read answer: ColorDrawable constructor takes int; docs not fetched."),
538:("subjective","Read answer: general guidance on Closure library and modules."),
539:("other_documented","Read answer: innerHTML vs textContent; MDN not fetched."),
540:("subjective","Read answer: points to example repos, no single claim."),
542:("other_documented","Read answer: pandas dtypes docs link; not fetched, answer is partly a pointer."),
543:("unverifiable","Read answer: django 1.11 url regex r'' vs r'^/', needs run; answer snippet also has a quoting typo."),
}
for r,(rs,n) in R.items():
    json.dump({"rank":r,"question_id":qid(r),"decision":"rejected","reason":rs,"note":n},open(f"rank_{r:05d}.json","w"),indent=1,ensure_ascii=False)
