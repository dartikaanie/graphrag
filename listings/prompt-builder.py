# sumber: llm/prompts.py, baris 153-164, commit 405d0cd; llm/prompts.py, baris 167-188, commit 405d0cd; llm/prompts.py, baris 215-231, commit 405d0cd; llm/prompts.py, baris 234-299, commit 405d0cd; llm/prompts.py, baris 356-425, commit 405d0cd; llm/client_factory.py, baris 40-55, commit 405d0cd
def _format_context_block(retrieved: list) -> str:
    """Shared context formatter -- label + chunk text ONLY, no
    trust_weight/hop/source_stage annotation. That metadata stays in the
    stored result record for post-hoc analysis (see each condition's own
    retrieved_context field) but is deliberately never shown to the model
    -- showing it risked the model's citation behavior being influenced by
    which retrieval METHOD produced an item (e.g. trusting a high
    trust_weight item more), rather than purely by what the item's text
    actually says. It's also the reason B/C/D's prompts can now be
    byte-identical: B never had this metadata to begin with, so stripping
    it from C/D removes the last retrieval-method-specific text."""
    return "\n\n".join(f"[SO-{r['question_id']}] {r['chunk_text']}" for r in retrieved)

def _grounded_context_section(context_block: str) -> str:
    """Byte-identical grounded (dual-constraint) instruction block,
    shared by B (require_citation=True, require_grounding=True)/
    C/D (require_grounding=True)."""
    return (
        f"Here is context retrieved from the Stack Overflow community that may "
        f"help you answer, each labeled with its own source thread id in square "
        f"brackets (format: the letters SO, a hyphen, then the thread's numeric "
        f"id -- no colon, no space, and not the word 'thread'):\n\n{context_block}\n\n"
        f"IMPORTANT -- follow these constraints strictly:\n"
        f"1. Ground your answer ONLY in the context above. Do not introduce facts, "
        f"APIs, or claims that are not supported by the given context.\n"
        f"2. For EVERY factual claim or piece of advice in your answer, cite the "
        f"source thread it came from using the EXACT label shown next to that "
        f"context item above, immediately after the claim. If a claim draws on "
        f"multiple sources, cite each one, back to back.\n"
        f"3. If the context does not support a claim needed to answer, do not make "
        f"that claim; instead briefly state that the retrieved sources do not "
        f"cover that part. Only cite a label literally present in the context "
        f"above that actually supports the claim. Never invent or output a "
        f"placeholder label.\n\n"
    )

def build_base_messages(title: str, body: str, tags: str) -> list[dict]:
    """Replikasi persis get_base_message() (repo asli chat-stack):
    system (persona umum) -> user (persona spesifik dari tags) ->
    assistant (priming/konfirmasi persona) -> user (pertanyaan + deskripsi).
    Dipakai LANGSUNG oleh Kondisi A (LLM murni, tanpa retrieval)."""
    tag_list = _clean_tags(tags)
    return [
        {"role": "system",
         "content": "You are an expert in software engineering with much experience on programming."},
        {"role": "user",
         "content": f"Please, act as you have solid experience on these topics: {tag_list} ."},
        {"role": "assistant",
         "content": f"Okay, I have a solid background on {tag_list} ."},
        {"role": "user",
         "content": f"Please, explain how to fix the problem below. {title}. "
                    f"Below, you can find more details. {body}."},
    ]

def build_graphrag_messages(title: str, body: str, tags: str, retrieved: list,
                             require_grounding: bool = True) -> list[dict]:
    """Struktur 4-turn SAMA PERSIS dengan build_base_messages()/build_rag_messages()
    (system persona umum -> user persona dari tags -> assistant priming -> user
    pertanyaan+deskripsi), DITAMBAH konteks hasil hybrid retrieval (vector search +
    graph traversal berbobot trust) di turn user terakhir.

    Sejak prompt-parity v3 (docs/PROMPT_PARITY_V3.md), instruksi dan
    formatting konteksnya PERSIS SAMA dengan build_rag_messages() Kondisi B
    (require_citation=True) dan build_lightrag_messages() Kondisi D, lewat
    helper bersama _format_context_block()/_grounded_context_section()/
    _non_grounded_context_section() -- satu-satunya yang membedakan prompt
    ketiga kondisi ini sekarang ADALAH RETRIEVAL ITU SENDIRI (item apa yang
    terambil), bukan cara memformat/menginstruksikannya. trust_weight/hop
    pada item `retrieved` TIDAK LAGI ditampilkan di teks prompt (tetap
    tersimpan di record hasil utk analisis).

    `require_grounding` (default True) -- ablation switch, HANYA mengganti
    blok instruksi teks, TIDAK mengubah bagaimana `retrieved` diformat:
      - True : dual-constraint (grounding + citation), perilaku asli.
      - False: HANYA instruksi citation -- TANPA instruksi grounding "jangan
        mengarang di luar konteks". Dipakai utk mengisolasi kontribusi
        constraint grounding itu sendiri terhadap constraint sitasi.

    `retrieved`: list of dict dengan key WAJIB 'question_id' (SO thread id
    utk label sitasi) dan 'chunk_text' (isi konteks). Key lain (trust_weight,
    hop, dst.) boleh ada (dipakai evaluator/analisis lain) tapi diabaikan
    oleh fungsi ini -- tidak pernah masuk ke teks prompt.
    """
    tag_list = _clean_tags(tags)

    if retrieved:
        context_block = _format_context_block(retrieved)
        context_section = (_grounded_context_section(context_block) if require_grounding
                            else _non_grounded_context_section(context_block))
    else:
        # Tidak ada konteks ditemukan (retrieval gagal/graf terlalu jarang utk
        # pertanyaan ini) -- TETAP diberi instruksi eksplisit supaya perilaku
        # LLM konsisten (tidak diam-diam berperilaku seperti Kondisi A tanpa
        # disadari) dan supaya has_citation=False di output bisa diinterpretasi
        # sbg limitation retrieval, bukan limitation generation.
        context_section = GROUNDED_EMPTY_CONTEXT if require_grounding else ""

    system_content = BASE_SYSTEM_CONTENT
    if require_grounding:
        system_content += GROUNDED_SYSTEM_ADDITION
    elif retrieved:
        system_content += NON_GROUNDED_SYSTEM_ADDITION

    reminder = ""
    if retrieved:
        reminder = GROUNDED_REMINDER if require_grounding else NON_GROUNDED_REMINDER

    return [
        {"role": "system",
         "content": system_content},
        {"role": "user",
         "content": f"Please, act as you have solid experience on these topics: {tag_list} ."},
        {"role": "assistant",
         "content": f"Okay, I have a solid background on {tag_list} ."},
        {"role": "user",
         "content": f"{context_section}"
                    f"Please, explain how to fix the problem below. {title}. "
                    f"Below, you can find more details. {body}."
                    + reminder},
    ]

def build_rag_messages(title: str, body: str, tags: str, retrieved: list,
                        require_citation: bool = False, require_grounding: bool = False) -> list[dict]:
    """Struktur 4-turn SAMA PERSIS dengan build_base_messages(), DITAMBAH
    konteks komunitas hasil retrieval yang disisipkan di AWAL turn user
    terakhir, sebelum pertanyaan. Dipakai oleh Kondisi B.

    `require_citation` (default False, opsional -- lihat
    CONDITION_B_REQUIRE_CITATION di .env / --require-citation CLI flag
    Kondisi B): kalau True, tiap item konteks diberi label eksplisit
    "[SO-{question_id}]" (persis format Kondisi C/D, BUKAN "[Referensi N]"
    generik) dan model diminta mengutip label itu per klaim. Kalau False,
    `require_grounding` diabaikan -- RAG konvensional tanpa instruksi
    sitasi sama sekali ("[Referensi N]" generik), varian ketiga yang sudah
    ada sejak awal, tidak disentuh oleh prompt-parity v3.

    `require_grounding` (default False, HANYA berlaku kalau
    require_citation=True juga True -- lihat --require-grounding CLI flag
    Kondisi B): kalau True ("B-grounded"), pakai instruksi dual-constraint
    (grounding + citation) yang BYTE-IDENTICAL dengan Kondisi C/D
    (require_grounding=True) lewat helper bersama _grounded_context_section()
    dkk -- lihat docs/PROMPT_PARITY_V3.md. Kalau False ("B-plain", default,
    perilaku SEBELUM prompt-parity v3), instruksi citation-only TANPA
    constraint grounding -- mengukur apakah instruksi sitasi saja (tanpa
    constraint retrieval-method apa pun) sudah cukup menghasilkan sitasi
    valid pada RAG datar, sebagai baseline pembanding NF2 terhadap Kondisi
    C/D. run_label ("B-plain"/"B-grounded") membedakan kedua varian ini di
    run_history.jsonl, sama seperti "C-uniform"/"C-trust_weighted" --
    lihat llm/evaluation/_run_metadata.py.
    """
    tag_list = _clean_tags(tags)

    if retrieved and require_citation:
        context_block = _format_context_block(retrieved)
        context_section = (_grounded_context_section(context_block) if require_grounding
                            else _non_grounded_context_section(context_block))
    elif retrieved:
        context_block = "\n\n".join(
            f"[Referensi {i+1}] {r['chunk_text']}" for i, r in enumerate(retrieved)
        )
        context_section = (
            f"Here is some potentially relevant context from the Stack Overflow "
            f"community that may help you answer (use your own judgment; not all "
            f"references may be directly applicable):\n\n{context_block}\n\n"
        )
    else:
        context_section = GROUNDED_EMPTY_CONTEXT if (require_citation and require_grounding) else ""

    system_content = BASE_SYSTEM_CONTENT
    if require_citation and require_grounding:
        system_content += GROUNDED_SYSTEM_ADDITION
    elif require_citation and retrieved:
        system_content += NON_GROUNDED_SYSTEM_ADDITION

    reminder = ""
    if retrieved and require_citation:
        reminder = GROUNDED_REMINDER if require_grounding else NON_GROUNDED_REMINDER

    return [
        {"role": "system",
         "content": system_content},
        {"role": "user",
         "content": f"Please, act as you have solid experience on these topics: {tag_list} ."},
        {"role": "assistant",
         "content": f"Okay, I have a solid background on {tag_list} ."},
        {"role": "user",
         "content": f"{context_section}"
                    f"Please, explain how to fix the problem below. {title}. "
                    f"Below, you can find more details. {body}."
                    + reminder},
    ]

def call_llm_openai_with_meta(client, messages: list[dict], model: str, temperature: float | None = None) -> dict:
    kwargs = {"model": model, "messages": messages}
    if temperature is not None:
        kwargs["temperature"] = temperature
    response = client.chat.completions.create(**kwargs)
    usage = response.usage
    return {
        "content": response.choices[0].message.content,
        "response_id": response.id,
        "response_model": response.model,
        "response_created": response.created,
        "system_fingerprint": getattr(response, "system_fingerprint", None),
        "finish_reason": response.choices[0].finish_reason,
        "usage_full": usage.model_dump() if usage else None,
        "request_params": {"model": model, "temperature": temperature},
    }
