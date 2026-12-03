"""Simple metadata pre-filter for objective-verifiability (proposal; the frozen dataset is untouched).
Conditions on SORD metadata only (no judge output, no language/framework/domain restriction):
  1. accepted answer present (already required);  2. not in any excluded split (already applied);
  3. substantive answer: >= 200 chars of text after stripping HTML (not a bare link);
  4. technical content: the accepted answer contains a code snippet (<code>/<pre>) OR a documentation/reference link;
  5. not clearly subjective: title/tags do not match a short list of recommendation/opinion patterns;
  6. size fits the judge's 6000-char cut: question body and answer body <= 6000 chars of text.
"""
from __future__ import annotations
import json
import duckdb
from llm_validation.controlled_injection.candidate_selector import env, REPO

DOCLINK = r'href="https?://[^"]*(docs?\.|documentation|developer\.|/docs?/|manual|reference|/api|rfc|\.mozilla\.org|learn\.microsoft|readthedocs|github\.io|/spec|specification)'
SUBJ = r"(best (way|practice|practices|tool|tools|library|libraries|framework|approach|language|ide|editor)|recommend|opinion|which (is|one is) better|should i (use|learn|choose|go)|pros and cons|what do you think|favou?rite|good (book|tutorial|resource)s?|worth (learning|it))"
SUBJ_TAGS = r"<(discussion|best-practices|recommendation|recommendations|opinion|career-development|project-management|software-engineering)>"


def sql_conditions(q="q", a="a"):
    txt = lambda c: f"regexp_replace(coalesce({c},''), '<[^>]+>', '', 'g')"
    return f"""length({txt(a+'.Body')}) >= 200 AND length({txt(a+'.Body')}) <= 6000 AND length({txt(q+'.Body')}) <= 6000
      AND ({a}.Body ILIKE '%<code>%' OR {a}.Body ILIKE '%<pre%' OR regexp_matches({a}.Body, '{DOCLINK}', 'i'))
      AND NOT regexp_matches(lower({q}.Title), '{SUBJ}') AND NOT regexp_matches(lower(coalesce({q}.Tags,'')), '{SUBJ_TAGS}')"""


def passes(ids):
    """{question_id: bool} for the given ids."""
    e = env(); con = duckdb.connect(); idl = ",".join(str(int(i)) for i in ids)
    rows = con.execute(f"""select q.Id, {sql_conditions()} as ok from read_parquet('{e['QUESTIONS_PARQUET']}') q
        join read_parquet('{e['ANSWERS_PARQUET']}') a on a.Id=q.AcceptedAnswerId where q.Id in ({idl})""").fetchall()
    return {int(i): bool(ok) for i, ok in rows}


def pool_size(excluded_ids):
    e = env(); con = duckdb.connect()
    con.execute("create table ex(id bigint)"); con.executemany("insert into ex values (?)", [(i,) for i in sorted(excluded_ids)])
    tot = con.execute(f"""select count(*), sum(case when {sql_conditions()} then 1 else 0 end) from read_parquet('{e['QUESTIONS_PARQUET']}') q
        join read_parquet('{e['ANSWERS_PARQUET']}') a on a.Id=q.AcceptedAnswerId where q.Id not in (select id from ex) and q.AcceptedAnswerId!=0""").fetchone()
    return int(tot[0]), int(tot[1])


def sql_conditions_v2(q="q", a="a"):
    """v2 = v1 + two metadata conditions suggested by the 534 labelled ranks: the question contains a code snippet, and the
    accepted answer has a positive score; answer text 200-1500 chars. No language/framework/domain condition."""
    txt = lambda c: f"regexp_replace(coalesce({c},''), '<[^>]+>', '', 'g')"
    return f"""length({txt(a+'.Body')}) BETWEEN 200 AND 1500 AND length({txt(q+'.Body')}) <= 6000
      AND ({q}.Body ILIKE '%<code>%' OR {q}.Body ILIKE '%<pre%') AND coalesce({a}.Score,0) >= 1
      AND ({a}.Body ILIKE '%<code>%' OR {a}.Body ILIKE '%<pre%' OR regexp_matches({a}.Body, '{DOCLINK}', 'i'))
      AND NOT regexp_matches(lower({q}.Title), '{SUBJ}') AND NOT regexp_matches(lower(coalesce({q}.Tags,'')), '{SUBJ_TAGS}')"""


def passes_v2(ids):
    e = env(); con = duckdb.connect(); idl = ",".join(str(int(i)) for i in ids)
    rows = con.execute(f"""select q.Id, {sql_conditions_v2()} from read_parquet('{e['QUESTIONS_PARQUET']}') q
        join read_parquet('{e['ANSWERS_PARQUET']}') a on a.Id=q.AcceptedAnswerId where q.Id in ({idl})""").fetchall()
    return {int(i): bool(ok) for i, ok in rows}
