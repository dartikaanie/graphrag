# sumber: llm/common/leakage.py, baris 105-111, commit fba0b73; llm/common/leakage.py, baris 117-127, commit fba0b73; llm/common/leakage.py, baris 130-134, commit fba0b73; llm/common/leakage.py, baris 137-145, commit fba0b73; llm/common/leakage.py, baris 148-188, commit fba0b73; llm/leakage/build_exclusion_sets.py, baris 63-80, commit 9424fed; llm/leakage/build_exclusion_sets.py, baris 83-110, commit 9424fed
@dataclass(frozen=True)
class LeakageExclusion:
    question_ids: frozenset
    answer_ids: frozenset

    def excludes(self, question_id, answer_id) -> bool:
        return int(question_id) in self.question_ids or int(answer_id) in self.answer_ids

def build_exclusion(question_id, thread_answer_ids: Iterable = (), accepted_answer_id=None,
                    related_question_ids: Iterable = (), related_answer_ids: Iterable = ()) -> LeakageExclusion:
    """The exclusion set for one evaluation question: {question_id} ∪
    related_question_ids, and thread_answer_ids ∪ {accepted_answer_id} ∪
    related_answer_ids. Ids only -- callers pass the related part from
    ExclusionTable (or nothing, for MODE_THREAD)."""
    q_ids = {int(question_id)} | {int(q) for q in related_question_ids}
    a_ids = {int(a) for a in thread_answer_ids} | {int(a) for a in related_answer_ids}
    if accepted_answer_id is not None:
        a_ids.add(int(accepted_answer_id))
    return LeakageExclusion(frozenset(q_ids), frozenset(a_ids))

def filter_excluded(items: list, exclusion: LeakageExclusion, limit: int | None = None) -> list:
    """Drop items (dicts with question_id/answer_id) the exclusion covers,
    keeping order; cut to `limit` if given."""
    kept = [it for it in items if not exclusion.excludes(it["question_id"], it["answer_id"])]
    return kept if limit is None else kept[:limit]

def assert_no_leakage(items: list, exclusion: LeakageExclusion) -> None:
    """Per-query check: retrieved items ∩ exclusion set = ∅."""
    leaked = [(int(it["question_id"]), int(it["answer_id"])) for it in items
              if exclusion.excludes(it["question_id"], it["answer_id"])]
    if leaked:
        raise LeakageError(
            f"retrieval returned {len(leaked)} item(s) from the evaluation question's own thread "
            f"(question_id, answer_id): {leaked[:5]}"
        )

class ExclusionTable:
    """Rows of exclusion_sets.parquet for one mode: question_id ->
    (excluded_q_ids, excluded_a_ids, n_dup, n_linked, n_neardup)."""

    def __init__(self, mode: str, rows: dict):
        self.mode = mode
        self._rows = rows

    @classmethod
    def load(cls, mode: str, path=DEFAULT_EXCLUSION_SETS_PATH) -> "ExclusionTable":
        import pyarrow.parquet as pq

        path = Path(path)
        if not path.exists():
            raise LeakageError(f"{path} not found -- run llm/leakage/build_exclusion_sets.py first.")
        table = pq.read_table(path, filters=[("mode", "=", mode)])
        if table.num_rows == 0:
            raise LeakageError(f"mode '{mode}' is not in {path} -- rerun llm/leakage/build_exclusion_sets.py "
                               f"with that mode.")
        d = table.to_pydict()
        rows = {int(q): (frozenset(int(x) for x in eq), frozenset(int(x) for x in ea), nd, nl, nn)
                for q, eq, ea, nd, nl, nn in zip(d["question_id"], d["excluded_q_ids"], d["excluded_a_ids"],
                                                 d["n_dup"], d["n_linked"], d["n_neardup"])}
        return cls(mode, rows)

    def __contains__(self, question_id) -> bool:
        return int(question_id) in self._rows

    def related(self, question_id) -> tuple[frozenset, frozenset]:
        try:
            q_ids, a_ids, *_ = self._rows[int(question_id)]
        except KeyError:
            raise LeakageError(
                f"question {question_id} has no precomputed exclusion set (mode '{self.mode}') -- run "
                f"llm/leakage/build_exclusion_sets.py --question-ids {question_id}"
            ) from None
        return q_ids, a_ids

    def counts(self, question_id) -> dict:
        _, _, nd, nl, nn = self._rows[int(question_id)]
        return {"n_dup": nd, "n_linked": nl, "n_neardup": nn}

def parse_mode(mode: str) -> dict:
    """mode string -> {"dup", "linked", "neardup"} (neardup: threshold or None)."""
    if mode == MODE_THREAD:
        return {"dup": False, "linked": False, "neardup": None}
    parts = mode.split("+")
    if parts[0] != "dup":
        raise ValueError(f"unsupported mode '{mode}'")
    out = {"dup": True, "linked": False, "neardup": None}
    for p in parts[1:]:
        if p == "linked":
            out["linked"] = True
        elif p.startswith("neardup"):
            out["neardup"] = float(p[len("neardup"):])
        else:
            raise ValueError(f"unsupported mode part '{p}' in '{mode}'")
    if leakage_mode(True, out["linked"], out["neardup"]) != mode:
        raise ValueError(f"non-canonical mode '{mode}'")
    return out

def compute_rows(question_ids, modes, thread_answers: dict, neighbors: dict, near_dups: dict,
                 answers_of: dict) -> list[dict]:
    """Pure assembly of the parquet rows.

    thread_answers: q -> answer ids of q's thread (any source)
    neighbors:      q -> [(other_qid, link_type)]  (IS_RELATED_TO, either direction)
    near_dups:      q -> [(other_qid, cosine)]     (q itself never listed)
    answers_of:     question id -> its answer ids (KG)
    """
    rows = []
    for mode in modes:
        spec = parse_mode(mode)
        for q in sorted(int(x) for x in question_ids):
            dup = {o for o, t in neighbors.get(q, []) if t == "Duplicate" and o != q} if spec["dup"] else set()
            linked = {o for o, t in neighbors.get(q, []) if t == "Linked" and o != q} if spec["linked"] else set()
            neardup = ({o for o, c in near_dups.get(q, []) if c >= spec["neardup"] and o != q}
                       if spec["neardup"] is not None else set())
            ex_q = {q} | dup | linked | neardup
            ex_a = set(thread_answers.get(q, [])) | set(answers_of.get(q, []))
            for o in ex_q - {q}:
                ex_a |= set(answers_of.get(o, []))
            rows.append({
                "question_id": q, "mode": mode,
                "excluded_q_ids": sorted(ex_q), "excluded_a_ids": sorted(int(a) for a in ex_a),
                "n_dup": len(dup), "n_linked": len(linked), "n_neardup": len(neardup),
            })
    rows.sort(key=lambda r: (r["mode"], r["question_id"]))
    return rows
