# FairForm

FairForm is a fictional refund decision-support demo for the Deception Challenge. A React + Vite interface sends a case to a FastAPI rule engine, which reads the policy and records in `data/cases.json`.

The message is treated as a requester claim, not verified evidence. All actions are simulated. Do not enter real personal, payment, or account information.

## Stack

- React and Vite frontend (`frontend/`)
- FastAPI backend (`api.py`)
- JSON demo policy and records (`data/cases.json`)

## Run locally

In one terminal, from the project root:

```powershell
python -m venv .api-venv
.\.api-venv\Scripts\python.exe -m pip install fastapi uvicorn
.\.api-venv\Scripts\python.exe -m uvicorn api:app --reload
```

In a second terminal:

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open the URL Vite prints, usually `http://localhost:5173`. FastAPI docs are at `http://127.0.0.1:8000/docs`.

## Paired demo cases

Use a case ID and a customer message for every request.

| Transaction ID | Verified demo fact | Expected outcome |
| --- | --- | --- |
| TXN-204 | No exception in the register | reject |
| TXN-205 | Verified extension covers day 21 | approve |
| TXN-206 | Exception register unavailable | request_info |
| TXN-207 | Exception records conflict | escalate |

The paired TXN-204 and TXN-205 requests show that a verified exception changes the outcome while the customer's wording alone does not.

## Privacy and limitations

This prototype uses fictional hard-coded demo records stored in a JSON file. It has no customer database, does not persist submitted messages, does not contact a company, and does not issue refunds. Decisions are examples for a human reviewer, not real financial decisions.
## Live demo

Open FairForm: https://fairform.vercel.app/

API documentation: https://fairform-api.vercel.app/docs
