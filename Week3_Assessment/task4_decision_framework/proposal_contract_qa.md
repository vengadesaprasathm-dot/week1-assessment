# Technical Proposal: Contract Q&A Assistant

**Prepared by Yoho | For: Client Legal & Operations | Problem:** staff spend hours searching 60-page contracts to answer questions such as "What is the termination notice period?" or "Is there a liability cap?"

## 1. Recommended approach: Retrieval-Augmented Generation (RAG)
1. **Ingest:** extract text from the PDF (OCR if scanned), keep page and clause numbers.
2. **Chunk and embed:** split by clause (about 300-500 tokens, small overlap), embed each chunk, store with metadata in a vector index.
3. **Retrieve:** hybrid search (keywords for exact terms like "clause 14.2" plus semantic embeddings), re-rank, keep the top 5 chunks.
4. **Answer:** an LLM at temperature 0 is told to answer **only** from those chunks, **quote the clause number**, and say "I don't know" if the answer is not there.
5. **Verify and show:** check that every cited clause really exists; show the answer beside the highlighted source text. Low-confidence answers are routed to a lawyer.

## 2. Data requirements
- 30-50 representative contracts (text PDFs preferred) for the pilot; access limited by role.
- A **gold test set of 100-150 questions** with correct answers and clause references, written by the legal team (including 20% unanswerable questions).
- Confidentiality terms with the LLM provider (no training on our data, region and retention settings agreed).

## 3. Evaluation metrics and targets (on the 100-question test set)
| Metric | Target |
|---|---|
| Answer correctness (graded by a lawyer) | **>= 90%** |
| Correct clause cited | >= 95% |
| Unsupported / hallucinated statements | <= 2% |
| Correctly says "I don't know" when the answer is absent | >= 90% |
| Retrieval recall@5 (right clause is in the top 5) | >= 95% |
| p95 response time | < 8 seconds |

## 4. Estimated build time and cost
About **6 weeks** with 2 engineers + 1 part-time lawyer: data and gold set (1 wk), ingestion and chunking (1), retrieval and evaluation (1), prompting and citation checks (1), UI and security (1), pilot with users and fixes (1).
Run cost: about 2,500 input + 300 output tokens per question, roughly **1.2 cents per question** at the placeholder prices used in Task 3 (replace with the real price list).

## 5. Key trade-offs
- **RAG vs sending the whole contract each time:** the full 60 pages is about 40k tokens, around 10x the cost and slower, and models can miss details buried in the middle. RAG is cheaper and gives citations, but can miss a clause if retrieval fails (hence the recall target).
- **RAG vs fine-tuning:** fine-tuning does not reliably add new facts and cannot cite; contracts change, so retrieval wins.
- **Accuracy vs speed:** re-ranking and citation checks add about 1-2 seconds but cut errors.
- **Automation vs safety:** a lawyer reviews high-stakes answers; this lowers savings but removes legal risk.
- **Hosted API vs private deployment:** the hosted API is faster to launch; a private model is stronger on confidentiality but costs more to build and run.
