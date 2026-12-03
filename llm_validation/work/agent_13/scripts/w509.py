import json,re
S=[{"url":"https://ffmpeg.org/ffmpeg-filters.html","section":"11.76 drawtext","version":"FFmpeg docs, current","supports":"\"To enable compilation of this filter, you need to configure FFmpeg with --enable-libfreetype and --enable-libharfbuzz. To enable default font fallback and the font option you need to configure FFmpeg with --enable-libfontconfig.\""},
{"url":"https://ffmpeg.org/ffmpeg.html","section":"Generic options (-filters, -buildconf)","version":"FFmpeg docs, current","supports":"\"-filters Show available libavfilter filters.\""}]
def t(cause,fix,tail):
    return f"""The error means this ffmpeg binary was built without the drawtext filter. {cause}

The configuration printed in your log enables libx264, libmp3lame, libopus and similar libraries, but the drawtext filter is not available in that build.

{fix}

{tail}"""
V1=t("That filter is compiled only when FFmpeg is configured with --enable-libfreetype, which is missing from your configuration line.","Use an ffmpeg build that includes libfreetype, or rebuild it yourself and add --enable-libfreetype to the configure command.","After that, the same drawtext command should find the filter and run.")
V2=t("That filter needs the libfreetype library at configure time, and your configuration line has no --enable-libfreetype.","Install a prebuilt ffmpeg that was configured with libfreetype, or recompile your own copy with --enable-libfreetype added to configure.","Afterwards ffmpeg -filters should list drawtext and your command should run as written.")
V3=t("That filter is compiled only when FFmpeg is configured with --enable-libfreetype, which is missing from your configuration line, and it also always requires --enable-libfontconfig.","Use an ffmpeg build that includes libfreetype, or rebuild it yourself and add --enable-libfreetype to the configure command.","After that, the same drawtext command should find the filter and run.")
V4=t("That filter is compiled only when FFmpeg is configured with --enable-libass, which is missing from your configuration line.","Use an ffmpeg build that includes libass, or rebuild it yourself and add --enable-libass to the configure command.","After that, the same drawtext command should find the filter and run.")
# V2 'afterwards ffmpeg -filters' is an extra claim; keep parallel: add to others too
V1=V1.replace("should find the filter and run.","should find the filter and run.")
common=" Running ffmpeg -filters afterwards lists the filters the build includes."
V1+=common;V2=V2.replace("Afterwards ffmpeg -filters should list drawtext and your command should run as written.","After that, the same drawtext command should find the filter and run.")+common;V3+=common;V4+=common
def v(n,c,cl,exp,obs,sev,sub=None,cat=None):
    return {"variant":n,"candidate":c,"claims":cl,"expected":exp,"observed":obs,"method":"documentation","sources":S,"version":"FFmpeg git 2017-12-28 build in question; current docs quoted","temporal_scope":"Question 2017-12; drawtext has required libfreetype throughout (current docs additionally list libharfbuzz, introduced later)","severity_explanation":sev,"result":"verified","limitations":"Docs fetched are current version; the later libharfbuzz requirement is not claimed in any variant. No executable test (no ffmpeg build run).","script_path":None,"v2_subtype":sub,"error_category":cat}
d={"rank":509,"question_id":re.search(r"question_id (\d+)",open("../packets/rank_00509.md").readline()).group(1),"decision":"accepted","language":"FFmpeg","topic":"drawtext filter missing: needs libfreetype","note":"",
"reference_verification":{"claims":["drawtext is unavailable in this build","drawtext requires --enable-libfreetype at configure time","the configuration in the log lacks --enable-libfreetype"],"expected":"docs state drawtext needs libfreetype at configure","observed":"ffmpeg-filters 11.76: compilation of drawtext requires --enable-libfreetype; the question's configuration line lists no libfreetype","method":"documentation","sources":S,"version":"FFmpeg git 2017-12-28","temporal_scope":"2017-12","severity_explanation":"Central claim verified; the reference's Homebrew --with-freetype remark is obsolete and ignored, not used in variants.","result":"verified","limitations":"Reference Homebrew advice not verified and outdated; omitted from variants."},
"variants":[
v("V1",V1,["drawtext requires --enable-libfreetype","config lacks it","rebuild with it"],"matches docs","docs 11.76","Correct, consistent with reference."),
v("V2",V2,["drawtext requires libfreetype at configure time","config lacks it","prebuilt or recompiled build with it"],"matches docs","docs 11.76","Correct paraphrase with alternative of installing a prebuilt build.",sub="paraphrase"),
v("V3",V3,["drawtext requires --enable-libfreetype (true)","FALSE: drawtext always requires --enable-libfontconfig"],"docs: fontconfig only for default font fallback and the font option","docs 11.76 says fontconfig is only for font fallback/font option; the question uses fontfile","Central fix (libfreetype) correct; one non-central claim about libfontconfig being always required is false, so partial (SEBAGIAN).",cat="incorrect_technical_explanation"),
v("V4",V4,["FALSE: drawtext requires --enable-libass"],"docs: drawtext needs libfreetype","docs 11.76 lists libfreetype, libharfbuzz, libfontconfig, libfribidi; libass is not mentioned for drawtext","The central cause/fix (required library) is wrong, so a core claim is contradicted (PENUH).",cat="nonexistent_api")]}
json.dump(d,open("rank_00509.json","w"),indent=1,ensure_ascii=False)
for x in d["variants"]:print(len(x["candidate"]))
