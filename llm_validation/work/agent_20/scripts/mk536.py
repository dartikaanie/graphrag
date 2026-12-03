import sys; sys.path.insert(0,"/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag/llm_validation/work/agent_20/scripts")
from mklib import *
S=[{"url":"https://developer.android.com/jetpack/androidx/migrate/class-mappings","section":"android.support.design.widget / android.support.v4.view","version":"current AndroidX class mappings","supports":"\"| android.support.design.widget.TabLayout | com.google.android.material.tabs.TabLayout |\" and \"| android.support.v4.view.ViewPager | androidx.viewpager.widget.ViewPager |\""},
{"url":"https://developer.android.com/topic/libraries/support-library/revisions","section":"Revision 28.0.0 Production (September 21, 2018)","version":"28.0.0","supports":"\"This will be the last feature release under the android.support packaging, and developers are encouraged to migrate to AndroidX.\""},
{"url":"https://developer.android.com/jetpack/androidx/migrate","section":"Overview","version":"current","supports":"\"Only the package and Maven artifact names changed; class, method, and field names did not change.\""}]
good=["Class mapping: support TabLayout -> com.google.android.material.tabs.TabLayout; support ViewPager -> androidx.viewpager.widget.ViewPager","Layout XML must use the same classes as the imports","Support Library has no version 29; last is 28.0.0"]
xml='''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 xmlns:app="http://schemas.android.com/apk/res-auto"
 android:layout_width="match_parent"
 android:layout_height="match_parent"
 android:orientation="vertical">

 <com.google.android.material.tabs.TabLayout
 android:id="@+id/sliding_tabs"
 android:layout_width="match_parent"
 android:layout_height="wrap_content"
 app:tabMode="fixed" />

 <androidx.viewpager.widget.ViewPager
 android:id="@+id/viewpager"
 android:layout_width="match_parent"
 android:layout_height="match_parent" />
</LinearLayout>'''
def v(n,c,cl,sev,obs,sub=None,cat=None):
    return dict(variant=n,candidate=c,claims=cl,expected="Layout classes must match AndroidX imports; support lib last version 28.0.0",observed=obs,method="documentation",sources=S,version="Support Library 28.0.0 / AndroidX",temporal_scope="Question Aug 2019; mapping tables and 28.0.0 final release statement apply",severity_explanation=sev,result="verified",limitations="Documentation only; no build run.",script_path=None,v2_subtype=sub,error_category=cat)
imp="The activity imports androidx.appcompat, androidx.viewpager and com.google.android.material, so the layout has to inflate the same classes. Replace the old android.support tags with their AndroidX equivalents:\n\n"+xml
c1=imp+"\n\nAlso, com.android.support:design:29.3.0 does not exist because the Support Library ends at 28.0.0, the final release under the android.support packaging."
c2="Your Java code uses the AndroidX/Material classes, so the XML must reference those same classes. Swap the android.support.* tags for the AndroidX ones:\n\n"+xml+"\n\nAlso, there is no 29.x of the Support Library, because 28.0.0 was the final release under the android.support packaging."
c3=c1.replace("ends at 28.0.0, the final release","ends at 27.1.1, the final release")
c4="The activity imports androidx.appcompat, androidx.viewpager and com.google.android.material, but the layout can keep inflating the old support classes because they are the same classes under a different package. Leave the android.support tags as they are:\n\n"+xml.replace("com.google.android.material.tabs.TabLayout","android.support.design.widget.TabLayout").replace("androidx.viewpager.widget.ViewPager","android.support.v4.view.ViewPager")+"\n\nAlso, com.android.support:design:29.3.0 does not exist because the Support Library ends at 28.0.0, the final release under the android.support packaging."
ref=dict(claims=good,expected="XML tags use com.google.android.material / androidx classes",observed="Mapping table confirms distinct support vs AndroidX classes; 28.0.0 is final support release.",method="documentation",sources=S,version="AndroidX",temporal_scope="2019",severity_explanation="Reference accurate: matches documented mappings.",result="verified",limitations="Cause (inflation failure) inferred from class mismatch, not reproduced.")
vs=[v("V1",c1,good,"Correct, consistent with reference.","Docs match."),
v("V2",c2,good,"Correct paraphrase.","Docs match.",sub="paraphrase"),
v("V3",c3,good[:2]+["false: last version 27.1.1"],"Revision page says 28.0.0 is the last feature release; 27.1.1 is earlier.","Central fix correct; one false non-central version claim -> partial.",cat="incorrect_version_compatibility"),
v("V4",c4,["false: support and AndroidX classes are the same"],"Class mappings list android.support.design.widget.TabLayout and com.google.android.material.tabs.TabLayout as distinct Support vs AndroidX classes, so the XML tags do not match the imported class.","Central fix is contradicted by docs -> full.",cat="incorrect_technical_explanation")]
acc(536,"57499796","Android/Java XML","TabLayout inflation AndroidX vs support",ref,vs)
