# Day 5 – Task 3: Webhook Receiver

A FastAPI webhook receiver that verifies customer-event payloads with HMAC-SHA256 before accepting them. Valid events are passed to FastAPI `BackgroundTasks` for background processing.

## Features

- `POST /webhooks/customer-events`
- Reads the exact raw request body and the `X-Signature` header
- Verifies HMAC-SHA256 using `WEBHOOK_SECRET` from `.env`
- Uses `hmac.compare_digest` for signature comparison
- Returns HTTP 401 for missing or invalid signatures
- Returns HTTP 200 with `{"status":"accepted"}` for valid signatures
- Logs accepted event payloads in a background task
- Includes a sender script for valid and tampered requests
- Includes automated tests

## 1. Create and activate a virtual environment (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

## 2. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

## 3. Configure the webhook secret

```powershell
Copy-Item .env.example .env
notepad .env
```

Replace the placeholder with a private random secret:

```env
WEBHOOK_SECRET=your-private-webhook-secret
```

Do not share the secret or include `.env` in the submission ZIP. The sender script reads the same secret from `.env` automatically.

## 4. Start the API

```powershell
python -m uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000/docs> if you want to view the endpoint documentation.

## 5. Send valid and tampered webhook requests

Open a second PowerShell window, navigate to this project folder, activate `.venv`, and run:

```powershell
python scripts/send_webhook.py
```

The script sends a valid signed payload and then a changed payload using the original signature. Expected results:

- Valid payload: `200` and `{"status":"accepted"}`
- Tampered payload: `401` and `{"detail":"Invalid signature"}`

## 6. Test a missing signature

In the second PowerShell window, run:

```powershell
Invoke-RestMethod -Uri http://127.0.0.1:8000/webhooks/customer-events -Method Post -ContentType "application/json" -Body '{"event":"customer.created"}'
```

Expected: HTTP `401` with `{"detail":"Missing signature"}`. PowerShell may display the 401 as a web exception; that is expected for this test.

## 7. Run automated tests

```powershell
python -m pytest -v
```

## Expected results

| Scenario | Expected result |
|---|---|
| Valid signature | `200 {"status":"accepted"}` |
| Tampered payload | `401 {"detail":"Invalid signature"}` |
| Missing signature | `401` |

## Project structure

```text
Day5_Task3_Webhook_Receiver/
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── main.py
│   └── webhook.py
├── scripts/
│   └── send_webhook.py
├── tests/
│   ├── __init__.py
│   └── test_webhook.py
├── .env.example
├── .gitignore
├── README.md
├── pyproject.toml
└── requirements.txt
```
