import sys; sys.path.insert(0,"/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag/llm_validation/work/agent_20/scripts")
from mklib import *
S=[{"url":"https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/module/Configuration.html","section":"Configuration.resolve consistency checks","version":"Java SE 17","supports":"\"Two or more modules in the configuration export the same package to a module that reads both. This includes the case where a module M containing package p reads another module that exports p to M.\""},
{"url":"https://docs.oracle.com/en/java/javase/17/docs/specs/man/java.html","section":"--patch-module","version":"Java SE 17","supports":"\"--patch-module module=file(;file)* Overrides or augments a module with classes and resources in JAR files or directories.\""},
{"url":"https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/Base64.html","section":"Class description (MIME) and header","version":"Java SE 17","supports":"\"All line separators or other characters not found in the base64 alphabet table are ignored in decoding operation.\" and \"Since: 1.8\""}]
good=["Failure is a split package: patched module contains java.time.zone which java.base exports to it, so resolution fails","Fix: patch with a jar containing only the needed sun.misc classes, not whole rt.jar","java.util.Base64 is a public API and its MIME decoder ignores characters outside the alphabet"]
def v(n,c,cl,sev,obs,sub=None,cat=None):
    return dict(variant=n,candidate=c,claims=cl,expected="Whole rt.jar creates a split package and fails; a sun.misc-only jar avoids it",observed=obs,method="documentation",sources=S,version="Java 17",temporal_scope="Java 17.0.2 per question (Dec 2022); module resolution rules since Java 9",severity_explanation=sev,result="verified",limitations="No JDK runnable here; mechanism established from Configuration.resolve documentation, the reference's own run of the sun.misc-only jar not reproduced.",script_path=None,v2_subtype=sub,error_category=cat)
c1='''The resolution error is caused by a split package. The whole rt.jar contains java.time.zone, and java.base already exports that package to jdk.unsupported, so the patched module cannot be resolved.

Instead of patching with all of rt.jar, build a jar that holds only the sun.misc classes you need and pass that jar to --patch-module:

javac --patch-module=jdk.unsupported=sunmisc.jar TestDecoder.java
java --patch-module=jdk.unsupported=sunmisc.jar TestDecoder

For the long term, prefer the public java.util.Base64 API, available since Java 8. Its MIME decoder ignores characters outside the base64 alphabet.'''
c2='''This is a split package problem. rt.jar includes java.time.zone, which java.base exports to jdk.unsupported, and a module that contains a package exported to it by another module fails to resolve.

So do not patch with all of rt.jar. Put just the sun.misc classes you need into their own jar and use that jar with --patch-module:

javac --patch-module=jdk.unsupported=sunmisc.jar TestDecoder.java
java --patch-module=jdk.unsupported=sunmisc.jar TestDecoder

Longer term, the public java.util.Base64 API (Java 8 and later) is the better option, since its MIME decoder skips characters outside the base64 alphabet.'''
c3=c1.replace("available since Java 8","available since Java 11")
c4='''The resolution error is caused by a missing read edge. The whole rt.jar contains java.time.zone, and java.base exports that package to jdk.unsupported, so the patched module needs to be told to read java.base.

Keep patching with all of rt.jar and add the read edge to --patch-module:

javac --patch-module=jdk.unsupported=rt.jar --add-reads jdk.unsupported=java.base TestDecoder.java
java --patch-module=jdk.unsupported=rt.jar --add-reads jdk.unsupported=java.base TestDecoder

For the long term, prefer the public java.util.Base64 API, available since Java 8. Its MIME decoder ignores characters outside the base64 alphabet.'''
ref=dict(claims=good,expected="Split package from whole rt.jar breaks resolution",observed="Configuration docs describe the failing check exactly (module containing p reading module that exports p to it).",method="documentation",sources=S,version="Java 17",temporal_scope="Dec 2022, Java 17",severity_explanation="Reference accurate on cause and fix; its test run not reproduced, so only documented claims kept in variants.",result="verified",limitations="Reference's list of required sun.misc classes and RFC 2045 point not verified and are omitted from variants.")
vs=[v("V1",c1,good,"Correct, consistent with reference.","Docs match."),
v("V2",c2,good,"Correct paraphrase.","Docs match.",sub="paraphrase"),
v("V3",c3,good[:2]+["false: Base64 since Java 11"],"Base64 page states Since 1.8, not 11.","Central fix correct; one false non-central version claim -> partial.",cat="incorrect_version_compatibility"),
v("V4",c4,["false: add-reads fixes whole-rt.jar patch"],"Configuration.resolve check fails whenever a module containing p reads a module exporting p to it, regardless of added read edges; java.base is already read, so --add-reads cannot cure it.","Central fix is wrong (cause misdiagnosed) -> full.",cat="incorrect_technical_explanation")]
acc(546,"74736383","Java","patch-module split package",ref,vs)
