# Week 3 Weekly Assessment - Yoho AI Audit

| Folder | Contents |
|---|---|
| `task1_data_audit/` | `make_raw_data.py`, `tickets_raw.csv` (46 rows), `audit_and_model.py`, `tickets_clean.csv` (38 rows), `tickets_clean_with_clusters.csv`, **`results_task1.md`** (audit, before/after, metrics, confusion matrices, 3 misclassified tickets, KMeans comparison) |
| `task2_semantic_search/` | `semantic_search.py` (own `cosine_similarity`, `semantic_search`, `keyword_search`), **`comparison_table.md/.csv`** |
| `task3_tokens_cost_llm/` | `llm_experiments.py`, **`results_task3.md`** (four results tables) |
| `task4_decision_framework/` | **`decision_table.md/.docx`**, **`proposal_contract_qa.md/.docx`** (1-page proposal), `pitch_3min_and_chatgpt_answer.md` (3-minute script + "Why not just ask ChatGPT?") |

Run everything: `pip install -r requirements.txt` then `bash run_all.sh`.

## Read this before submitting - what was run live vs what needs a re-run
The environment that built this folder had **no internet access to model/vocabulary downloads and no API key**, so:

1. **Task 1 - fully real.** Rows 46 -> 38. Split result: baseline accuracy 0.25, model accuracy 1.0 on only **8 test tickets** (tiny, so optimistic); the 5-fold CV (0.26 vs 0.79 accuracy) is the honest comparison. Numbers differ from the sample "0.38 / 0.88" because the dataset is different; they are what the code actually produced.
2. **Task 2 - backend is a stand-in.** `sentence-transformers` could not be installed/downloaded, so the table was produced by an offline TF-IDF + synonym-lexicon stand-in (clearly labelled in the output). Semantic search beat keyword search on 'I cannot log in' and 'work from home rules'; on 'when is salary credited' the stand-in ranked the right FAQ second (0.437 vs 0.442), so it is marked "Neither". **Re-run on your machine** (`python semantic_search.py`) to regenerate the table with the real `all-MiniLM-L6-v2` embeddings and use that table for submission.
3. **Task 3.**
   - Token counts use a chars/4 **estimate** here; re-run with internet for exact `tiktoken` counts.
   - Cost uses **placeholder prices ($3 / $15 per 1M tokens)** because I do not have your trainer's prices: edit `INPUT_PRICE_PER_M` / `OUTPUT_PRICE_PER_M` at the top of the script. The formula and token volumes are correct (10.8M input + 2.7M output tokens per month).
   - Temperature and hallucination tests need `ANTHROPIC_API_KEY`. Without it the temperature table is a **toy simulation (not an LLM)** and the hallucination table says "NOT RUN". Set the key and re-run to get real results.
4. **Task 4** is written analysis; the proposal is about 500 words (roughly one page at 10-11 pt). You still need to rehearse the 3-minute talk yourself.
