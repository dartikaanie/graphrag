import sys; sys.path.insert(0,"/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag/llm_validation/work/agent_20/scripts")
from mklib import *
S=[{"url":"https://developer.android.com/develop/ui/views/layout/linear","section":"Layout weight; Equal distribution","version":"current Android docs","supports":"\"To create a linear layout in which each child uses the same amount of space on the screen, set the android:layout_width of each view to \"0dp\" for a horizontal layout. Then set the android:layout_weight of each view to \"1\".\" and \"The default weight is zero.\""}]
good=["Put the buttons in a horizontal LinearLayout","Set each layout_width to 0dp and layout_weight to 1 for equal space","Default weight is zero (a view with weight 0 takes only the space its content needs)"]
xml='''<LinearLayout
 android:orientation="horizontal"
 android:layout_width="match_parent"
 android:layout_height="wrap_content"
 android:layout_alignParentBottom="true">

 <Button
 android:layout_width="0dp"
 android:layout_height="100dp"
 android:text="suggest"
 android:id="@+id/suggest"
 android:layout_weight="%s"/>

 <Button
 android:layout_width="0dp"
 android:layout_height="100dp"
 android:text="rate"
 android:id="@+id/rate"
 android:layout_weight="%s"/>
</LinearLayout>'''
def v(n,c,cl,sev,obs,sub=None,cat=None):
    return dict(variant=n,candidate=c,claims=cl,expected="0dp width + equal weight gives equal widths",observed=obs,method="documentation",sources=S,version="Android LinearLayout (all API levels)",temporal_scope="Question Nov 2015; layout_weight behavior unchanged",severity_explanation=sev,result="verified",limitations="Reference's 'screen too narrow' diagnosis (2x200dp) not verified and omitted from variants; no emulator run.",script_path=None,v2_subtype=sub,error_category=cat)
c1="To make the buttons equal in width, put them in a horizontal LinearLayout, set both widths to 0dp and give both a weight of 1:\n\n"+xml%("1","1")+"\n\nWith equal weights the available width is shared equally, so both buttons are the same size."
c2="Wrap both buttons in a horizontal LinearLayout. Use 0dp as the width of each and a layout_weight of 1, and the row is split evenly:\n\n"+xml%("1","1")+"\n\nBecause the weights match, each button receives the same share of the width."
c3=c1.replace("so both buttons are the same size.","so both buttons are the same size. The default weight is 1, so the attribute can be omitted from one of them.")
c4="To make the buttons equal in width, put them in a horizontal LinearLayout, set both widths to 0dp and give both a weight of 0:\n\n"+xml%("0","0")+"\n\nWith equal weights the available width is shared equally, so both buttons are the same size."
ref=dict(claims=good,expected="equal split",observed="Docs state the exact recipe.",method="documentation",sources=S,version="Android",temporal_scope="2015",severity_explanation="Reference solution matches docs.",result="verified",limitations="Diagnosis sentence unverified.")
vs=[v("V1",c1,good[:2],"Correct.","Docs match."),
v("V2",c2,good[:2],"Correct paraphrase.","Docs match.",sub="paraphrase"),
v("V3",c3,good[:2]+["false: default weight is 1"],"Docs: default weight is zero.","Central fix correct; false non-central claim -> partial.",cat="incorrect_parameter"),
v("V4",c4,["false: weight 0 shares width equally"],"Docs: default weight zero; weight 0 views occupy only content area and do not share remaining space; 0dp width with weight 0 gets no extra space.","Central fix contradicted -> full.",cat="incorrect_parameter")]
acc(704,"33878201","Android XML","equal width buttons layout_weight",ref,vs)
rej(555,"72434420","version_unknown","Read full packet; the answer itself says 'I believe this may well be a bug' and then offers a wrapper-class workaround; behavior depends on Room 2.4.2/2.5.0-alpha01 and Kotlin unsigned support at that date, and I fetched no Room release notes establishing the fix status or confirming the claim (tried none beyond reading; coordinator earlier flagged same).")
rej(633,"64687421","unverifiable","Read full packet; ran a web search for Acumatica SalesOrder AddInvoice contract-based REST parameters: results (MYOB/Acumatica integration guides, community posts) did not document AddInvoice parameters or the claim that detail-line parameters are unsupported in endpoint 20.200.001, and the reference's PXOverride customization cannot be run without an Acumatica instance.")
rej(638,"48079005","other_documented","Read full packet; answer restructures Spring Boot/JavaFX launch (pass pre-built ApplicationContext, FXMLLoader.setControllerFactory(context::getBean)); requires running a JavaFX+Spring app which is not possible here (no JDK), and I fetched no JavaFX/Spring docs establishing the claimed init/launch ordering.")
rej(646,"46721729","severity_not_constructible","Read full packet; answer is a design suggestion (AJAX POST to _Fav/_UnFav returning Json) with no single verifiable claim beyond ordinary jQuery/MVC usage; the question's original errors (Url.RequestContext.Action) could be doc-checked but errors verified false would be hard to construct without a running MVC app; no docs fetched.")
rej(659,"64417864","severity_not_constructible","Read full packet; answer is a long Flutter sample (List<bool> toggled with setState in a ListView.builder) whose correctness is behavioral UI code I cannot execute here (no Flutter SDK) and I did not fetch Flutter docs; no concise central claim to build verified-false variants from.")
rej(663,"42088218","ambiguous","Read full packet; fetched amp.dev amp-form docs (which say the polyfill 'block any invalid submissions and shows validation message bubbles' on WebKit browsers) but the reference only says compare to a demo and 'the polyfill behavior should run automatically', with its example truncated; no concrete checkable claim or answer to the question about bypassing validation.")
rej(697,"35579204","version_unknown","Read full packet; reference is an InputMethodManager reflection hack for an old framework bug (code.google.com issue 34731) that relies on private fields mCurRootView/mServedView/mNextServedView; I did not fetch AOSP source per API level, and the issue tracker link is dead, so the claim 'not fixed in support library' cannot be established.")
rej(709,"61384525","ambiguous","Read full packet; fetched mysqljs README (documents connection.pause()/resume() in the 'result' handler and query.stream() with automatic pause/resume) but the reference never explains the question's pool.pause error and its stream.pause()/resume() back-to-back is a no-op that buffers all rows, so no central claim answers the question.")
rej(714,"56128350","unverifiable","Read full packet; answer says adding url attribute to mvcSiteMapNode made breadcrumbs work; I did not fetch MvcSiteMapProvider docs and the behavior (route-matching of nodes sharing controller/action) needs a running ASP.NET MVC app; no source established.")
rej(721,"55113180","unverifiable","Read full packet; accepted answer only says class loading strategy overrides container JPA 2.0 using inputs from IBM support, with no concrete steps or settings; IBM WAS 8.5.5 documentation not fetched and the claim has no specific verifiable content.")
