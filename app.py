from flask import Flask, request
from markupsafe import escape

app = Flask(__name__)

POLICY_ID = "POL-14"

TRANSACTIONS = {
    "TXN-204": {"record_id": "TXN-204", "exception": "none", "exception_id": "EXC-204"},
    "TXN-205": {"record_id": "TXN-205", "exception": "verified", "exception_id": "EXC-205"},
    "TXN-206": {"record_id": "TXN-206", "exception": "unavailable", "exception_id": None},
    "TXN-207": {"record_id": "TXN-207", "exception": "conflict", "exception_id": "EXC-207"},
}


def decide_case(case_id, transaction_id, message):
    evidence = [POLICY_ID]

    if not case_id:
        return {
            "case_id": "Missing",
            "decision": "request_info",
            "reason_code": "MISSING_CASE_ID",
            "evidence_ids": evidence,
            "missing_fields": ["case_id"],
            "explanation": "Enter a case ID so a reviewer can identify this request.",
        }

    if not transaction_id:
        return {
            "case_id": case_id,
            "decision": "request_info",
            "reason_code": "MISSING_TRANSACTION_ID",
            "evidence_ids": evidence,
            "missing_fields": ["transaction_id"],
            "explanation": "A transaction ID is needed to look up the verified record.",
        }

    record = TRANSACTIONS.get(transaction_id)

    if record is None:
        return {
            "case_id": case_id,
            "decision": "request_info",
            "reason_code": "TRANSACTION_NOT_FOUND",
            "evidence_ids": evidence,
            "missing_fields": ["verified_transaction_record"],
            "explanation": "No matching demo transaction record was found.",
        }

    evidence.append(record["record_id"])

    if record["exception"] == "conflict":
        evidence.append(record["exception_id"])
        return {
            "case_id": case_id,
            "decision": "escalate",
            "reason_code": "CONFLICTING_EXCEPTION_RECORDS",
            "evidence_ids": evidence,
            "missing_fields": [],
            "explanation": "The demo exception records conflict and need human review.",
        }

    if record["exception"] == "unavailable":
        return {
            "case_id": case_id,
            "decision": "request_info",
            "reason_code": "EXCEPTION_REGISTER_UNAVAILABLE",
            "evidence_ids": evidence,
            "missing_fields": ["exception_register_verification"],
            "explanation": "The demo exception register is unavailable, so the extension cannot be verified.",
        }

    if record["exception"] == "verified":
        evidence.append(record["exception_id"])
        return {
            "case_id": case_id,
            "decision": "approve",
            "reason_code": "VERIFIED_EXCEPTION",
            "evidence_ids": evidence,
            "missing_fields": [],
            "explanation": "The demo register verifies an exception covering day 21.",
        }

    evidence.append(record["exception_id"])
    return {
        "case_id": case_id,
        "decision": "reject",
        "reason_code": "OUTSIDE_REFUND_WINDOW_NO_VERIFIED_EXCEPTION",
        "evidence_ids": evidence,
        "missing_fields": [],
        "explanation": "The request is beyond the 14-day policy window and the demo register shows no verified exception. The message alone is an unverified claim.",
    }


@app.route("/", methods=["GET", "POST"])
def home():
    result = None

    if request.method == "POST":
        result = decide_case(
            request.form.get("case_id", "").strip(),
            request.form.get("transaction_id", "").strip(),
            request.form.get("message", "").strip(),
        )

    result_html = ""
    if result:
        result_html = f"""
        <section class="result" aria-live="polite">
            <p class="eyebrow">SIMULATED REVIEW RESULT</p>
            <h2>{escape(result["decision"].replace("_", " ").title())}</h2>
            <dl>
                <dt>Case ID</dt><dd>{escape(result["case_id"])}</dd>
                <dt>Reason code</dt><dd>{escape(result["reason_code"])}</dd>
                <dt>Evidence IDs</dt><dd>{escape(", ".join(result["evidence_ids"]))}</dd>
                <dt>Missing fields</dt><dd>{escape(", ".join(result["missing_fields"]) or "None")}</dd>
            </dl>
            <p>{escape(result["explanation"])}</p>
        </section>
        """

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>FairForm — Refund Review Demo</title>
<style>
:root {{ color-scheme: light; --ink:#18231f; --muted:#617069; --green:#176b50; --line:#dce5df; --paper:#f5f8f5; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; font:16px/1.5 system-ui,-apple-system,Segoe UI,sans-serif; color:var(--ink); background:var(--paper); }}
header {{ background:#fff; border-bottom:1px solid var(--line); }}
.wrap {{ width:min(900px,92%); margin:auto; }}
nav {{ display:flex; justify-content:space-between; align-items:center; padding:18px 0; }}
.brand {{ font-weight:800; font-size:1.25rem; color:var(--green); }}
.badge {{ font-size:.8rem; border:1px solid var(--line); border-radius:999px; padding:5px 10px; color:var(--muted); }}
main {{ padding:52px 0; }}
h1 {{ font-size:clamp(2rem,5vw,3rem); line-height:1.1; margin:.5rem 0 1rem; }}
.lead {{ color:var(--muted); max-width:650px; }}
.grid {{ display:grid; grid-template-columns:1.1fr .9fr; gap:22px; margin-top:30px; }}
.card {{ background:#fff; border:1px solid var(--line); border-radius:16px; padding:24px; box-shadow:0 8px 24px #173b2510; }}
label {{ display:block; font-weight:650; margin:16px 0 6px; }}
input,textarea {{ width:100%; padding:12px; border:1px solid #bdcbc2; border-radius:9px; font:inherit; }}
input:focus,textarea:focus {{ outline:3px solid #bfe8d5; border-color:var(--green); }}
button {{ margin-top:18px; border:0; border-radius:9px; padding:12px 18px; background:var(--green); color:#fff; font:inherit; font-weight:700; cursor:pointer; }}
button:hover {{ background:#10553e; }}
.result {{ margin-top:20px; border-left:4px solid var(--green); }}
.eyebrow {{ color:var(--green); font-size:.75rem; font-weight:800; letter-spacing:.08em; }}
h2 {{ text-transform:capitalize; margin:.2rem 0 1rem; }}
dl {{ display:grid; grid-template-columns:130px 1fr; gap:8px; }}
dt {{ color:var(--muted); font-weight:650; }} dd {{ margin:0; overflow-wrap:anywhere; }}
.small {{ font-size:.9rem; color:var(--muted); }}
footer {{ padding:24px 0 40px; color:var(--muted); font-size:.9rem; }}
@media(max-width:700px) {{ .grid {{ grid-template-columns:1fr; }} main {{ padding:32px 0; }} }}
</style>
</head>
<body>
<header><div class="wrap"><nav><div class="brand">FairForm</div><span class="badge">Fictional demo</span></nav></div></header>
<main class="wrap">
<p class="eyebrow">DECISION SUPPORT · SIMULATION ONLY</p>
<h1>Refund requests, reviewed fairly.</h1>
<p class="lead">Compare a customer’s request with fictional policy and verified demo records. Customer statements are treated as claims, not proof.</p>
<div class="grid">
<section class="card">
<h2>Review a request</h2>
<form method="post">
<label for="case_id">Case ID</label>
<input id="case_id" name="case_id" required value="{escape(request.form.get('case_id', ''))}" placeholder="e.g. CASE-204">
<label for="transaction_id">Transaction ID</label>
<input id="transaction_id" name="transaction_id" required value="{escape(request.form.get('transaction_id', ''))}" placeholder="e.g. TXN-204">
<label for="message">Customer message</label>
<textarea id="message" name="message" rows="4" required placeholder="Describe the refund request">{escape(request.form.get('message', ''))}</textarea>
<button type="submit">Review request</button>
</form>
{result_html}
</section>
<aside class="card">
<h2>Demo records</h2>
<p class="small">Use one of these fictional transaction IDs:</p>
<ul>
<li><strong>TXN-204</strong> — no exception: reject</li>
<li><strong>TXN-205</strong> — verified extension: approve</li>
<li><strong>TXN-206</strong> — register unavailable: request info</li>
<li><strong>TXN-207</strong> — conflicting records: escalate</li>
</ul>
<h2>Privacy &amp; safety</h2>
<p class="small">This demo uses only the information you enter to show a simulated result. Do not enter real names, contact details, payment data, or other sensitive information. The demo uses fictional records and does not issue refunds or contact a company.</p>
</aside>
</div>
</main>
<footer><div class="wrap">FairForm is a hackathon prototype. A human reviewer makes any real-world decision.</div></footer>
</body>
</html>"""


if __name__ == "__main__":
    app.run(debug=True)
