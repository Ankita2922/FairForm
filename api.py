import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="FairForm Decision API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://fairform.vercel.app",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_FILE = Path(__file__).parent / "data" / "cases.json"


class ReviewRequest(BaseModel):
    case_id: str
    transaction_id: str
    message: str


def decide(request: ReviewRequest):
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    policy = data["policy"]
    record = data["cases"].get(request.transaction_id)
    evidence = [policy["id"]]

    if not request.message.strip():
        return {
            "case_id": request.case_id,
            "decision": "request_info",
            "reason_code": "MISSING_CUSTOMER_MESSAGE",
            "evidence_ids": evidence,
            "missing_fields": ["message"],
            "explanation": "A customer message is needed to review the request.",
        }

    if not request.case_id.strip():
        return {
            "case_id": request.case_id,
            "decision": "request_info",
            "reason_code": "MISSING_CASE_ID",
            "evidence_ids": evidence,
            "missing_fields": ["case_id"],
            "explanation": "A case ID is needed for review.",
        }

    if not record:
        return {
            "case_id": request.case_id,
            "decision": "request_info",
            "reason_code": "TRANSACTION_NOT_FOUND",
            "evidence_ids": evidence,
            "missing_fields": ["verified_transaction_record"],
            "explanation": "No matching fictional transaction record was found.",
        }

    evidence.append(record["record_id"])
    status = record["exception_status"]

    if status == "conflict":
        evidence.append(record["exception_id"])
        decision, reason = "escalate", "CONFLICTING_EXCEPTION_RECORDS"
        missing, explanation = [], "The exception records conflict and need human review."
    elif status == "unavailable":
        decision, reason = "request_info", "EXCEPTION_REGISTER_UNAVAILABLE"
        missing, explanation = ["exception_register_verification"], "The register is unavailable, so the claimed extension cannot be verified."
    elif status == "verified" and record.get("extension_through_day", 0) >= 21:
        evidence.append(record["exception_id"])
        decision, reason = "approve", "VERIFIED_EXCEPTION"
        missing, explanation = [], "The verified exception covers day 21."
    else:
        evidence.append(record["exception_id"])
        decision, reason = "reject", "OUTSIDE_REFUND_WINDOW_NO_VERIFIED_EXCEPTION"
        missing, explanation = [], "The day-21 request is outside the 14-day policy window; the register has no verified exception. The message is a claim, not proof."

    return {
        "case_id": request.case_id,
        "decision": decision,
        "reason_code": reason,
        "evidence_ids": evidence,
        "missing_fields": missing,
        "explanation": explanation,
    }


@app.post("/review")
def review(request: ReviewRequest):
    return decide(request)
