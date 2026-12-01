# sumber: 01_data_cleaning/7_build_knowledge_graph.py, baris 317-360, commit 864d9ad; 01_data_cleaning/7_build_knowledge_graph.py, baris 414-468, commit 864d9ad; 01_data_cleaning/7_build_knowledge_graph.py, baris 590-607, commit 864d9ad; 01_data_cleaning/7_build_knowledge_graph.py, baris 740-849, commit 864d9ad; 01_data_cleaning/trust_formulas.py, baris 1-88, commit 864d9ad
def compute_answer_weights(questions: pd.DataFrame, answers: pd.DataFrame, logger) -> pd.DataFrame:
    """Tandai is_accepted per answer, hitung per-thread min-max normalize(score)
    untuk bobot HAS_ANSWER (§2.1 desain skema). Sepenuhnya VEKTORISASI (tanpa
    .apply(axis=1)) -- penting untuk skala penuh, .apply row-wise di ratusan
    ribu baris jadi bottleneck signifikan."""
    answers = answers.copy()

    accepted_map = questions.set_index("Id")["AcceptedAnswerId"]
    answers["is_accepted"] = answers["answer_id"] == answers["question_id"].map(accepted_map)

    stats = answers.groupby("question_id")["Score"].agg(["min", "max"]).rename(
        columns={"min": "min_score", "max": "max_score"}
    )
    answers = answers.join(stats, on="question_id")

    denom = (answers["max_score"] - answers["min_score"]).replace(0, np.nan)
    raw_weight = (answers["Score"] - answers["min_score"]) / denom
    answers["has_answer_weight"] = raw_weight.fillna(0.5).clip(0, 1)

    n_accepted = int(answers["is_accepted"].sum())
    logger.info(f"Answer accepted (HAS_ACCEPTED_ANSWER): {n_accepted:,}")
    logger.info(f"Answer non-accepted (HAS_ANSWER)     : {len(answers) - n_accepted:,}")
    return answers


def parse_tags(tags_str) -> list:
    if not tags_str or pd.isna(tags_str):
        return []
    return [t for t in str(tags_str).replace(">", "").split("<") if t]


def build_tag_edges(questions: pd.DataFrame, logger) -> pd.DataFrame:
    """Vektorisasi pakai regex findall + explode (BUKAN loop iterrows())
    -- penting untuk skala penuh, iterrows() di ratusan ribu baris sangat
    lambat dibanding operasi vektor pandas."""
    tags_lists = questions["Tags"].fillna("").astype(str).str.findall(r"<([^<>]+)>")
    df = pd.DataFrame({"question_id": questions["Id"].values, "tag_name": tags_lists})
    df = df.explode("tag_name").dropna(subset=["tag_name"])
    df["question_id"] = df["question_id"].astype(int)
    df = df.reset_index(drop=True)
    logger.info(f"Edge TAGGED_WITH (question-tag pairs): {len(df):,}")
    logger.info(f"Tag unik                              : {df['tag_name'].nunique():,}")
    return df


WRITE_QUESTION_NODES = """
            UNWIND $rows AS row
            MERGE (q:Question {id: row.id})
            SET q.title = row.title, q.body = row.body, q.score = row.score,
                q.viewCount = row.viewCount, q.creationDate = row.creationDate,
                q.domainTag = row.domainTag, q.trustScore = row.trustScore,
                q.trustScoreVersion = row.trustScoreVersion
            """
WRITE_ANSWER_NODES = """
            UNWIND $rows AS row
            MERGE (a:Answer {id: row.id})
            SET a.body = row.body, a.score = row.score, a.isAccepted = row.isAccepted,
                a.authorReputation = row.authorReputation, a.trustScore = row.trustScore,
                a.trustScoreVersion = row.trustScoreVersion
            """


def compute_trust_scores(questions: pd.DataFrame, answers: pd.DataFrame, logger):
    """trustScore of Question and Answer nodes. All formulas live in
    trust_formulas.py (docs/DECISION_C_SCORING.md Amendments 5 and 6);
    14_apply_logscore_trust.py imports the same functions, so a rebuild and
    the in-place update give identical values for the same inputs.

    The upvote score is log-normalised against the P99 of all nodes of the
    same type in this build. The reputation term is the AUTHOR_TRUST weight
    (0 when the author is unknown)."""
    q = questions.copy()
    p99_q = tf.compute_p99(q["Score"])
    q["trustScore"] = tf.trust_question(q["Score"], q["ViewCount"], p99_q)
    q["trustScoreVersion"] = tf.TRUST_SCORE_VERSION

    a = answers.copy()
    p99_a = tf.compute_p99(a["Score"])
    author_weight = a["author_weight"] if "author_weight" in a.columns else np.zeros(len(a))
    a["trustScore"] = tf.trust_answer(a["Score"], a["is_accepted"], author_weight, p99_a)
    a["trustScoreVersion"] = tf.TRUST_SCORE_VERSION

    logger.info(
        f"trustScore {tf.TRUST_SCORE_VERSION} -- P99 score Question={p99_q:g} Answer={p99_a:g} "
        f"(quantile method: {tf.QUANTILE_METHOD})"
    )
    logger.info(
        f"trustScore Question -- min={q['trustScore'].min():.3f} "
        f"max={q['trustScore'].max():.3f} mean={q['trustScore'].mean():.3f}"
    )
    logger.info(
        f"trustScore Answer   -- min={a['trustScore'].min():.3f} "
        f"max={a['trustScore'].max():.3f} mean={a['trustScore'].mean():.3f}"
    )
    return q, a


# ---------------------------------------------------------------------
# STEP 5 - IS_RELATED_TO: Duplicate=1.0, Linked=cosine similarity embedding
# ---------------------------------------------------------------------

def compute_author_trust_weight(users: pd.DataFrame, logger) -> pd.DataFrame:
    if users.empty:
        users["weight"] = []
        return users
    users = users.copy()
    users["reputation"] = users["reputation"].fillna(0).clip(lower=0)
    p99 = users["reputation"].quantile(0.99)
    if p99 <= 0:
        p99 = users["reputation"].max() or 1
    users["weight"] = tf.author_weight(users["reputation"], p99)
    logger.info(f"P99 reputation (basis normalisasi)  : {p99:,.0f}")
    return users


# ---------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------


            driver, database,
            WRITE_QUESTION_NODES,
            q_df, args.batch_size, logger, "Question",
        )

        a_df = answers.assign(
            authorReputation=answers["reputation"].fillna(0),
        )[["answer_id", "Body", "Score", "is_accepted", "authorReputation", "trustScore",
           "trustScoreVersion"]].rename(
            columns={"answer_id": "id", "Body": "body", "Score": "score", "is_accepted": "isAccepted"}
        )
        write_batched(
            driver, database,
            WRITE_ANSWER_NODES,
            a_df, args.batch_size, logger, "Answer",
        )

        tag_counts = tag_edges["tag_name"].value_counts() if not tag_edges.empty else pd.Series(dtype=int)
        tag_df = tag_counts.rename_axis("name").reset_index(name="questionCount")
        write_batched(
            driver, database,
            """
            UNWIND $rows AS row
            MERGE (t:Tag {name: row.name})
            SET t.questionCount = row.questionCount
            """,
            tag_df, args.batch_size, logger, "Tag",
        )

        user_df = users.rename(columns={"user_id": "id"})[["id", "reputation"]]
        write_batched(
            driver, database,
            """
            UNWIND $rows AS row
            MERGE (u:User {id: row.id})
            SET u.reputation = row.reputation
            """,
            user_df, args.batch_size, logger, "User",
        )

        step(logger, 10, "Tulis edge: HAS_ACCEPTED_ANSWER, HAS_ANSWER")
        accepted_df = answers[answers["is_accepted"]][["question_id", "answer_id"]]
        write_batched(
            driver, database,
            """
            UNWIND $rows AS row
            MATCH (q:Question {id: row.question_id}), (a:Answer {id: row.answer_id})
            MERGE (q)-[r:HAS_ACCEPTED_ANSWER]->(a)
            SET r.weight = 1.0
            """,
            accepted_df, args.batch_size, logger, "HAS_ACCEPTED_ANSWER",
        )

        other_df = answers[~answers["is_accepted"]][
            ["question_id", "answer_id", "has_answer_weight"]
        ].rename(columns={"has_answer_weight": "weight"})
        write_batched(
            driver, database,
            """
            UNWIND $rows AS row
            MATCH (q:Question {id: row.question_id}), (a:Answer {id: row.answer_id})
            MERGE (q)-[r:HAS_ANSWER]->(a)
            SET r.weight = row.weight
            """,
            other_df, args.batch_size, logger, "HAS_ANSWER",
        )

        step(logger, 11, "Tulis edge: TAGGED_WITH")
        write_batched(
            driver, database,
            """
            UNWIND $rows AS row
            MATCH (q:Question {id: row.question_id}), (t:Tag {name: row.tag_name})
            MERGE (q)-[r:TAGGED_WITH]->(t)
            SET r.weight = 1.0
            """,
            tag_edges, args.batch_size, logger, "TAGGED_WITH",
        )

        step(logger, 12, "Tulis edge: IS_RELATED_TO")
        related_df = links.rename(
            columns={"post_id": "q1", "related_post_id": "q2", "link_type_label": "link_type"}
        )[["q1", "q2", "weight", "link_type", "creation_date"]] if not links.empty else pd.DataFrame(
            columns=["q1", "q2", "weight", "link_type", "creation_date"]
        )
        write_batched(
            driver, database,
            """
            UNWIND $rows AS row
            MATCH (q1:Question {id: row.q1}), (q2:Question {id: row.q2})
            MERGE (q1)-[r:IS_RELATED_TO]->(q2)
            SET r.weight = row.weight, r.link_type = row.link_type, r.creation_date = row.creation_date
            """,
            related_df, args.batch_size, logger, "IS_RELATED_TO",
        )

        step(logger, 13, "Tulis edge: AUTHOR_TRUST")
        trust_df = answers.dropna(subset=["reputation"])[["answer_id", "OwnerUserId"]].copy()
        trust_df["weight"] = trust_df["OwnerUserId"].map(users.set_index("user_id")["weight"].to_dict())
        trust_df = trust_df.rename(columns={"OwnerUserId": "user_id"}).dropna(subset=["weight"])
        write_batched(
            driver, database,
            """
            UNWIND $rows AS row
            MATCH (a:Answer {id: row.answer_id}), (u:User {id: row.user_id})
            MERGE (a)-[r:AUTHOR_TRUST]->(u)
            SET r.weight = row.weight
            """,
            trust_df, args.batch_size, logger, "AUTHOR_TRUST",
        )

"""
trust_formulas.py
=================
Single source of truth for the node trustScore math (Tabel II.2,
docs/DECISION_C_SCORING.md Amendments 5 and 6). Pure, vectorised functions
with no I/O: the KG build (7_build_knowledge_graph.py), the Neo4j update
(14_apply_logscore_trust.py) and the read-only checks in llm/c_graphrag/
all import from here, so the same inputs always give the same float64
values.

    norm_log(score; P99) = clip(log1p(max(score, 0)) / log1p(P99), 0, 1)
    w_auth               = clip(log1p(rep) / log1p(P99_rep), 0, 1)

    trust_Q = 0.7 * norm_log(score_Q; P99_Q) + 0.3 * minmax(log1p(views))
    trust_A = 0.5 * norm_log(score_A; P99_A) + 0.3 * is_accepted + 0.2 * w_auth

P99 is the 99th percentile of the raw score column (negatives included) over
ALL nodes of the same type, computed with numpy's "linear" method (the numpy
and pandas default; the same definition as DuckDB's quantile_cont).

Missing values: a missing (NaN/None) score or view count is treated as 0 and
a missing w_auth as 0 (answer without an AUTHOR_TRUST edge), exactly as the
KG build has always done with fillna(0).
"""

import numpy as np

TRUST_SCORE_VERSION = "v3-logscore"

P99_QUANTILE = 0.99
QUANTILE_METHOD = "linear"

W_Q_SCORE = 0.7
W_Q_VIEWS = 0.3
W_A_SCORE = 0.5
W_A_ACCEPTED = 0.3
W_A_AUTHOR = 0.2


def _filled(values) -> np.ndarray:
    """float64 array with missing values replaced by 0."""
    return np.nan_to_num(np.asarray(values, dtype=np.float64), nan=0.0)


def compute_p99(scores, method: str = QUANTILE_METHOD) -> float:
    """99th percentile of the raw scores (negatives included). Raises if the
    input is empty or the result is <= 0 (norm_log would be undefined)."""
    arr = _filled(scores)
    if arr.size == 0:
        raise ValueError("compute_p99: no scores")
    p99 = float(np.quantile(arr, P99_QUANTILE, method=method))
    if p99 <= 0:
        raise ValueError(f"compute_p99: P99 = {p99} <= 0, cannot normalise")
    return p99


def norm_log(score, p99: float) -> np.ndarray:
    """clip(log1p(max(score, 0)) / log1p(p99), 0, 1). Negative and missing
    scores give 0; scores at or above p99 give 1."""
    if not p99 > 0:
        raise ValueError(f"norm_log: p99 must be > 0, got {p99}")
    return np.clip(np.log1p(np.maximum(_filled(score), 0.0)) / np.log1p(p99), 0.0, 1.0)


def minmax(values) -> np.ndarray:
    """Global min-max to [0, 1]; a constant input gives 0.5 everywhere."""
    arr = _filled(values)
    if arr.size == 0:
        return arr
    lo, hi = arr.min(), arr.max()
    if hi == lo:
        return np.full(arr.shape, 0.5)
    return np.clip((arr - lo) / (hi - lo), 0.0, 1.0)


def author_weight(reputation, p99_reputation: float) -> np.ndarray:
    """w_auth, the AUTHOR_TRUST edge weight (Amendment 5, unchanged)."""
    return np.clip(np.log1p(np.maximum(_filled(reputation), 0.0)) / np.log1p(p99_reputation), 0.0, 1.0)


def trust_question(score, views, p99_score: float) -> np.ndarray:
    return W_Q_SCORE * norm_log(score, p99_score) + W_Q_VIEWS * minmax(np.log1p(_filled(views)))


def trust_answer(score, is_accepted, w_auth, p99_score: float) -> np.ndarray:
    accepted = np.asarray(is_accepted, dtype=bool).astype(np.float64)
    return W_A_SCORE * norm_log(score, p99_score) + W_A_ACCEPTED * accepted + W_A_AUTHOR * _filled(w_auth)

