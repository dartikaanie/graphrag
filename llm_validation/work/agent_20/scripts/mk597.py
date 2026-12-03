import sys; sys.path.insert(0,"/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag/llm_validation/work/agent_20/scripts")
from mklib import *
S=[{"url":"https://www.nuget.org/packages/Microsoft.Bcl.Async/","section":"Description and Supported Frameworks","version":"1.0.168","supports":"Description: \"enables Visual Studio 2012 projects to use the new 'async' and 'await' keywords\"; frameworks listed include Windows Phone Silverlight 7.5 and .NET Framework 4; also states \"This package has been deprecated as it is legacy and is no longer maintained.\""},
{"url":"https://learn.microsoft.com/en-us/archive/msdn-magazine/2013/march/async-await-best-practices-in-asynchronous-programming","section":"Avoid Async Void","version":"MSDN Magazine March 2013","supports":"\"you should prefer async Task to async void ... The exception to this guideline is asynchronous event handlers, which must return void.\" and \"any exceptions thrown out of an async void method will be raised directly on the SynchronizationContext\" (there is no Task object)"}]
good=["Microsoft.Bcl.Async adds async/await support targeting Windows Phone 7.5","Run blocking work inside Task.Run from an async Task/void event handler","Prefer async Task over async void except for event handlers"]
code='''private async void btnStart_Click(object sender, EventArgs e)
{
 await Task.Run(() => MyMethod());
}

private void MyMethod()
{
 Thread.Sleep(5000);
}'''
def v(n,c,cl,sev,obs,sub=None,cat=None):
    return dict(variant=n,candidate=c,claims=cl,expected="Bcl.Async package supports WP 7.5; async void reserved for event handlers",observed=obs,method="documentation",sources=S,version="Microsoft.Bcl.Async 1.0.x; Windows Phone 7.5/8",temporal_scope="Question June 2013, when the package was current; it is now deprecated per NuGet",severity_explanation=sev,result="verified",limitations="BackgroundWorker-for-WP7.0 claim and the Task.Run-in-libraries guideline were not verified and are left out of all variants.",script_path=None,v2_subtype=sub,error_category=cat)
c1="You can install the Microsoft.Bcl.Async NuGet package to get async/await and Task support on Windows Phone 7.5.\n\nYour WinForms example would be better written as:\n\n"+code+"\n\nPrefer async Task over async void; async void is meant for event handlers."
c2="Add the Microsoft.Bcl.Async package from NuGet and async/await together with the Task types will work on Windows Phone 7.5.\n\nA better way to write your example:\n\n"+code+"\n\nUse async Task for methods in general and keep async void for event handlers only."
c3=c1.replace("Prefer async Task over async void; async void is meant for event handlers.","Prefer async Task over async void; async void is meant for event handlers, and exceptions from it are captured on the returned Task.")
c4="You can install the Microsoft.Bcl.Async NuGet package to get async/await and Task support, but only from Windows Phone 8 upward, because the package does not target Windows Phone 7.5.\n\nYour WinForms example would be better written as:\n\n"+code+"\n\nPrefer async Task over async void; async void is meant for event handlers."
ref=dict(claims=good,expected="package supports WP7.5",observed="NuGet lists Windows Phone Silverlight 7.5; MSDN article confirms async void guidance.",method="documentation",sources=S,version="Bcl.Async 1.0.168",temporal_scope="2013",severity_explanation="Reference accurate for documented claims; WP7.0/BackgroundWorker and library Task.Run guidance not verified.",result="verified",limitations="Package now deprecated; question 2013.")
vs=[v("V1",c1,good,"Correct.","Docs match."),
v("V2",c2,good,"Correct paraphrase.","Docs match.",sub="paraphrase"),
v("V3",c3,good+["false: async void exceptions captured on returned Task"],"Article: async void has no Task object; exceptions are raised on the SynchronizationContext.","Central package advice correct; one false non-central claim -> partial.",cat="incorrect_technical_explanation"),
v("V4",c4,["false: package does not target WP 7.5"],"NuGet lists Windows Phone Silverlight 7.5 as a supported framework.","Central answer (can't use package on WP7.5) contradicted -> full.",cat="incorrect_version_compatibility")]
acc(597,"17379681","C# / Windows Phone","async support on WP7 via Bcl.Async",ref,vs)
rej(652,"60303518","version_unknown","Fetched unpkg ng2-file-upload@12.0.0 README (says allowedFileType takes classes image, video, audio, pdf, compress, doc, xls, ppt, application) but the question is Feb 2020 (ng2-file-upload 1.x); GitHub source paths for file-type.class.ts / file-uploader.class.ts returned 404, so the 2020 behavior and whether adding 'image' fixes the IE11 'png' case (question lists other extensions as working) could not be established.")
rej(693,"76691168","unverifiable","Fetched clang-tidy docs (clang.llvm.org/extra/clang-tidy): it says only that input paths 'are looked up in the compile command database' and describes header-filter; it does not state headers lack entries or that no -I flags are used (clang's JSON database can also infer commands for headers), and the reference's CMake 3.15.3 reproduction was not repeatable here (no clang-tidy/cmake run).")
rej(619,"28364630","version_unknown","Fetched the MPI-3.0 report PDF but the tool returned unreadable compressed text, so error handler (MPI_ERRORS_ARE_FATAL/RETURN) quotes could not be obtained; the reference's claims that failed ranks never return and collectives are unusable are standard-version and implementation dependent (question 2015, MPI-4 FT not yet defined) and no readable source was obtained.")
