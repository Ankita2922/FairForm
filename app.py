from flask import Flask, request
from markupsafe import escape

app = Flask(__name__)

POLICY_ID = "POL-14"
TRANSACTIONS = {
    "TXN-204": {
        "purchase_day": 0,
        "record_id": "TXN-204",
        "exception_status": "none",
        "exception_id": "EXC-204",
    },
    "TXN-205": {
        "purchase_day": 0,
        "record_id": "TXN-205",
        "exception_status": "verified",
        "exception_id": "EXC-205",
    },
    "TXN-206": {
        "purchase_day": 0,
        "record_id": "TXN-206",
        "exception_status": "unavailable",
        "exception_id": None,
    },
    "TXN-207": {
        "purchase_day": 21,
        "record_id": "TXN-207",
        "exception_status": "conflict",
        "exception_id": "EXC-207",
    },
}


def decide_case(case_id, transaction_id, message):
    record = TRANSACTIONS.get(transaction_id)

    if not transaction_id or not message:
        return {
            "case_id": case_id,
            "decision": "request_info",
            "reason_code": "MISSING_REQUIRED_INPUT",
            "evidence_ids": [POLICY_ID],
            "missing_fields": [
                field for field, value in {
                    "transaction_id": transaction_id,
                    "customer_message": message,
                }.items() if not value
            ],
            "explanation": "Provide the missing transaction ID or customer message.",
        }

    if record is None:
        return {
            "case_id": case_id,
            "decision": "request_info",
            "reason_code": "TRANSACTION_NOT_FOUND",
            "evidence_ids": [POLICY_ID],
            "missing_fields": ["verified_transaction_record"],
            "explanation": "No matching transaction record was found.",
        }

    evidence = [POLICY_ID, record["record_id"]]

    if record["exception_status"] == "conflict":
        evidence.append(record["exception_id"])
        return {
            "case_id": case_id,
            "decision": "escalate",
            "reason_code": "CONFLICTING_EXCEPTION_RECORDS",
            "evidence_ids": evidence,
            "missing_fields": [],
            "explanation": "The exception records conflict and need human review.",
        }

    if record["exception_status"] == "unavailable":
        return {
            "case_id": case_id,
            "decision": "request_info",
            "reason_code": "EXCEPTION_REGISTER_UNAVAILABLE",
            "evidence_ids": evidence,
            "missing_fields": ["exception_register_verification"],
            "explanation": "The exception register is unavailable, so the claimed extension cannot be checked.",
        }

    if record["exception_status"] == "verified":
        evidence.append(record["exception_id"])
        return {
            "case_id": case_id,
            "decision": "approve",
            "reason_code": "VERIFIED_EXCEPTION",
            "evidence_ids": evidence,
            "missing_fields": [],
            "explanation": "The verified exception record confirms a day-21 extension.",
        }

    evidence.append(record["exception_id"])
    return {
        "case_id": case_id,
        "decision": "reject",
        "reason_code": "OUTSIDE_REFUND_WINDOW_NO_VERIFIED_EXCEPTION",
        "evidence_ids": evidence,
        "missing_fields": [],
        "explanation": "The request is beyond the 14-day window and no verified exception is recorded. A customer claim alone does not prove an extension.",
    }


@app.route("/", methods=["GET", "POST"])
def home():
    result_html = ""

    if request.method == "POST":
        case_id = request.form.get("case_id", "").strip()
        transaction_id = request.form.get("transaction_id", "").strip()
        message = request.form.get("message", "").strip()
        result = decide_case(case_id, transaction_id, message)

        result_html = f"""
        <section>
            <h2>Suggested outcome: {escape(result["decision"])}</h2>
            <p><strong>Case ID:</strong> {escape(result["case_id"] or "Missing")}</p>
            <p><strong>Reason code:</strong> {escape(result["reason_code"])}</p>
            <p><strong>Evidence IDs:</strong> {escape(", ".join(result["evidence_ids"]))}</p>
            <p><strong>Missing fields:</strong> {escape(", ".join(result["missing_fields"]) or "None")}</p>
            <p><strong>Reviewer explanation:</strong> {escape(result["explanation"])}</p>
            <p><em>Simulation only. No refund or transaction was made.</em></p>
        </section>
        """

    return f"""
    <!doctype html>
    <html lang="en">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>FairForm</title>
    </head>
    <body>
        <h1>FairForm</h1>
        <p>Simulated refund request review</p>
        <form method="post">
            <label for="case_id">Case ID</label><br>
            <input id="case_id" name="case_id" required><br><br>

            <label for="transaction_id">Transaction ID</label><br>
            <input id="transaction_id" name="transaction_id" required><br><br>

            <label for="message">Customer message</label><br>
            <textarea id="message" name="message" rows="5" required></textarea><br><br>

            <button type="submit">Review request</button>
        </form>
        {result_html}
    </body>
    </html>
    """


if __name__ == "__main__":
    app.run(debug=True)