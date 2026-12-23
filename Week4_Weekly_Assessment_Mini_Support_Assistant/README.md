# Week 4 Weekly Assessment — Mini Support Assistant

A complete four-task assessment project with a FastAPI backend, prompt evaluation, Pydantic structured extraction, safe customer/order tools, and PDF-grounded RAG.

## Important note about the PDF

The task description refers to a provided product manual PDF, but no trainer-supplied PDF was available in the supplied materials. To keep all four tasks runnable, this project includes `data/supportdesk_pro_manual.pdf`, a clearly labelled **synthetic manual for the fictional product SupportDesk Pro**. The manual is the only knowledge source used by the RAG task. Replace it with the trainer's PDF if one is later provided, then rerun the index and tests.

## Project structure

- `prompts/` — classifier prompt versions v1 and v2.
- `data/golden.jsonl` — 12 labelled ticket examples; `sample_tickets.json` — extraction examples.
- `data/supportdesk_pro_manual.pdf` — synthetic product manual used for RAG.
- `src/task1_classifier.py` — classifier and `run_eval(version)`.
- `src/task2_extraction.py` — Pydantic extraction with up to 3 validation attempts.
- `src/task3_tools.py` — mock CRM and SQLite order tools.
- `src/task4_rag.py` — PDF parsing, 512/50 chunking, Chroma indexing, top-3 retrieval, grounded answers.
- `src/api.py` — `/ask`, `/classify`, `/extract`, `/chat`, `/health`.
- `tests/` — automated tests.

## Setup (Windows PowerShell)

Run these commands from the project root:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

`.env` is optional. The project runs in offline/demo mode when `OPENAI_API_KEY` is blank. To use the OpenAI model, put your own key in `.env` and ensure your account has API credits. Never commit `.env`.

## Run the tests

```powershell
pytest -q
```

## Task 1 — Prompt engineering and golden set

Run:

```powershell
python -m src.run_eval
```

The script evaluates both prompt versions at temperature 0 when the OpenAI API is configured. It writes detailed JSON reports to `outputs/eval_v1.json` and `outputs/eval_v2.json`.

**Interpretation:** when no usable API key/credits are available, the classifier uses a deterministic offline fallback. The report explicitly identifies the mode. Offline accuracy is a local rule-based baseline, not an LLM evaluation. Do not claim the assignment's illustrative 8/12 and 11/12 results unless those results are actually measured with the model. The two prompt files are separate and ready for separate Git commits.

## Task 2 — Structured output

`TicketInfo` is a Pydantic v2 model with customer_name, product, issue_type, urgency (1–5), and summary. `extract_ticket()` validates the JSON using `model_validate` and retries up to three times, including validation errors in the next model request. When no model is configured it creates a deterministic offline extraction payload and still validates it.

Run a quick example:

```powershell
python -c "from src.task2_extraction import extract_ticket; print(extract_ticket('Ravi Kumar reports that the invoice has a duplicate charge.'))"
```

## Task 3 — Tool calling

Available tools:
- `get_customer(customer_id)` — mock CRM dictionary.
- `get_order_status(order_id)` — SQLite database in `outputs/orders.db`.

Example:

```powershell
python -c "from src.task3_tools import answer_tool_question; print(answer_tool_question('Which plan is customer 2 on and where is order 1042?'))"
```

Expected seeded data: customer 2 is on Premium; order 1042 is Out for delivery. Unknown IDs and unknown tool names return safe error objects. When an OpenAI key is configured, the model receives both function schemas and chooses one or both tools; the application executes only these allow-listed functions and returns the tool results to the model for a final response. The offline dispatcher supports both tool calls in one message.

## Task 4 — RAG and API

The PDF pipeline uses `pypdf`, `RecursiveCharacterTextSplitter(chunk_size=512, chunk_overlap=50)`, a Chroma persistent collection, page metadata, and top-3 retrieval. It uses deterministic local embeddings for repeatable offline indexing. If Chroma is unavailable, the code falls back to local lexical retrieval and reports this in the index result.

Run the API:

```powershell
uvicorn src.api:app --reload
```

Open `http://127.0.0.1:8000/docs`.

Endpoints:
- `POST /ask` — body: `{"question":"What are the default business hours?"}`
- `POST /classify` — body: `{"ticket":"I was charged twice","version":"v2"}`
- `POST /extract` — body: `{"question":"Ravi Kumar reports an invoice problem"}`
- `POST /chat` — body: `{"message":"Which plan is customer 2 on and where is order 1042?","session_id":"demo"}`
- `GET /health`

Run the six answerable and four unanswerable questions:

```powershell
python -m src.run_rag_tests
```

Results are saved to `outputs/rag_test_results.json`. Unanswerable questions are expected to return `I don't know.`. The API's `/chat` first checks the allow-listed customer/order tools; if no IDs are present, it uses RAG. No retrieved context means it fails closed with `I don't know.`.

## RAG failure analysis and applied fix

The ten-question suite is saved in `data/rag_questions.json`. The main failure risks are:
1. **Retrieval failure:** a query uses different wording from the manual, so the top three chunks do not contain the needed policy.
2. **Generation failure:** a model may add plausible details not supported by retrieved passages.

Fixes applied:
- PDF page numbers are attached to every chunk and returned as source page numbers.
- Chunk size and overlap are fixed to the assignment's 512/50 settings.
- The answer prompt explicitly restricts responses to retrieved context.
- The offline path is extractive rather than generative.
- A fail-closed guard returns `I don't know.` when there is no adequate lexical support.
- The unanswerable regression test checks an unsupported contract-price question.

Review `outputs/rag_test_results.json` after running the suite. If an answerable question fails, inspect its retrieved chunks and page number first (retrieval failure); if the supporting chunk is present but the answer is wrong, it is a generation failure. This is a reproducible diagnostic procedure rather than a fabricated claim that every question passed.

## Git workflow (do not commit secrets or environment folders)

From the project root:

```powershell
git init
git switch -c feature/week4-mini-support-assistant
git add prompts/classifier_v1.txt
git commit -m "Add classifier prompt v1"
git add prompts/classifier_v2.txt
git commit -m "Improve classifier prompt with six-part structure"
git add .
git reset -- .env .venv
git status
git commit -m "Complete Week 4 mini support assistant tasks"
```

If your repository already exists, create the branch from your intended base instead of running `git init`. Then connect/push using your repository's remote:

```powershell
git remote -v
git remote add origin <YOUR_REPOSITORY_URL>
git push -u origin feature/week4-mini-support-assistant
```

If `origin` already exists, do not add it again; use `git remote set-url origin <YOUR_REPOSITORY_URL>` only if you intend to change it.

## Submission contents

The ZIP intentionally excludes `.env`, `.venv`, `.git`, `__pycache__`, pytest cache, and generated Chroma database files. It includes `.env.example`, source code, test data, the synthetic manual PDF, tests, and documentation.
