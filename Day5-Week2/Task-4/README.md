\# Day 5 Task 4 – Integration Tests and Demo



\## Project Overview



This project integrates a Customer Management API with API-key authentication, PostgreSQL database support, Alembic migrations, and secure webhook handling.



\## Features



\- Customer CRUD operations.

\- API-key authentication using `X-API-Key`.

\- Pagination for customer listing.

\- Duplicate email validation.

\- PostgreSQL database integration using SQLAlchemy.

\- Database migrations using Alembic.

\- HMAC-SHA256 webhook signature verification.

\- Background processing of valid webhook events.

\- Integration testing using pytest and FastAPI TestClient.

\- Separate in-memory SQLite database for automated tests.



\## Project Structure



```text

Day5\_Task4\_Integration\_Demo/

│

├── src/

│   ├── \_\_init\_\_.py

│   ├── auth.py

│   ├── config.py

│   ├── database.py

│   ├── main.py

│   ├── models.py

│   ├── schemas.py

│   └── webhook.py

│

├── tests/

│   ├── conftest.py

│   ├── test\_customers.py

│   └── test\_webhooks.py

│

├── scripts/

│   └── send\_webhook.py

│

├── migrations/

│   ├── versions/

│   └── env.py

│

├── .env.example

├── .gitignore

├── alembic.ini

├── requirements.txt

└── README.md

```



\## Technologies Used



\- Python

\- FastAPI

\- PostgreSQL

\- SQLAlchemy

\- Alembic

\- Pydantic

\- Pytest

\- pytest-cov

\- Requests

\- HMAC-SHA256



\## Setup Instructions



\### 1. Create and activate virtual environment



```powershell

python -m venv .venv

.\\.venv\\Scripts\\Activate.ps1

```



\### 2. Install dependencies



```powershell

python -m pip install -r requirements.txt

```



\### 3. Configure environment variables



Create a `.env` file using `.env.example` as a template.



Configure:

\- DATABASE\_URL

\- API\_KEY

\- WEBHOOK\_SECRET



Do not commit `.env` to GitHub.



\### 4. Run database migrations



```powershell

python -m alembic upgrade head

```



\### 5. Start FastAPI



```powershell

uvicorn src.main:app --reload --port 8002

```



Open Swagger UI:



http://127.0.0.1:8002/docs



\## API Endpoints



| Method | Endpoint | Description |

|---|---|---|

| GET | `/health` | Health check |

| POST | `/customers` | Create customer |

| GET | `/customers` | List customers with pagination |

| GET | `/customers/{customer\_id}` | Get customer |

| PUT | `/customers/{customer\_id}` | Update customer |

| DELETE | `/customers/{customer\_id}` | Delete customer |

| POST | `/webhooks/customer-events` | Receive customer webhook |



Customer endpoints require the `X-API-Key` header.



\## Integration Test Coverage



Run all tests:



```powershell

python -m pytest -v

```



Run tests with coverage:



```powershell

python -m pytest --cov=src --cov-report=term-missing

```



\### Test Results



\- Total tests: 15

\- Passed: 15

\- Failed: 0

\- Overall code coverage: 89%



\### Coverage Summary



| Module | Coverage |

|---|---:|

| auth.py | 100% |

| config.py | 100% |

| main.py | 88% |

| webhook.py | 93% |

| database.py | 64% |

| models.py | 100% |

| schemas.py | 100% |

| Total | 89% |



\## Webhook Demonstration



Start the FastAPI server:



```powershell

uvicorn src.main:app --reload

```



Open another PowerShell window, activate the virtual environment, navigate to the project folder, and run:



```powershell

python scripts/send\_webhook.py

```



The script sends:

\- A valid signed webhook, expected to return HTTP 200.

\- A tampered webhook, expected to return HTTP 401.



\## HTTP Status Codes Tested



\- 200 – Successful request.

\- 201 – Customer created.

\- 204 – Customer deleted.

\- 401 – Missing or invalid API key/signature.

\- 404 – Customer not found.

\- 409 – Duplicate customer email.

\- 422 – Invalid request data or pagination.



\## Test Report



The test coverage screenshot is saved as `test\_coverage\_report.png` in the project folder.



\## Conclusion



The integrated Customer API and webhook application was tested using pytest and FastAPI TestClient. All 15 integration tests passed, with an overall code coverage of 89%.

