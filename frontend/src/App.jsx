import { useState } from "react";
import "./App.css";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

function App() {
  const [caseId, setCaseId] = useState("");
  const [transactionId, setTransactionId] = useState("");
  const [message, setMessage] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  async function reviewRequest(event) {
    event.preventDefault();
    setLoading(true);
    setResult(null);

    try {
      const response = await fetch(`${API_BASE_URL}/review`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          case_id: caseId,
          transaction_id: transactionId.trim(),
          message,
        }),
      });

      if (!response.ok) throw new Error("API request failed");
      setResult(await response.json());
    } catch {
      setResult({
        case_id: caseId,
        decision: "error",
        reason_code: "API_UNAVAILABLE",
        evidence_ids: [],
        missing_fields: [],
        explanation: "Could not reach the local FastAPI server. Check that it is running.",
      });
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="page">
      <header className="topbar">
        <a className="brand" href="/">FairForm</a>
        <span className="tag">Fictional demo</span>
      </header>

      <section className="intro">
        <p className="eyebrow">DECISION SUPPORT · SIMULATION ONLY</p>
        <h1>Refund requests, reviewed fairly.</h1>
        <p className="lead">
          Compare a customer request with fictional policy and demo records.
          Customer statements are claims, not verified evidence.
        </p>
      </section>

      <div className="columns">
        <section className="card">
          <h2>Review a request</h2>
          <form onSubmit={reviewRequest}>
            <label htmlFor="caseId">Case ID</label>
            <input
              id="caseId"
              required
              value={caseId}
              onChange={(event) => setCaseId(event.target.value)}
              placeholder="e.g. CASE-204"
            />

            <label htmlFor="transactionId">Transaction ID</label>
            <input
              id="transactionId"
              required
              value={transactionId}
              onChange={(event) => setTransactionId(event.target.value)}
              placeholder="e.g. TXN-204"
            />

            <label htmlFor="message">Customer message</label>
            <textarea
              id="message"
              required
              rows="4"
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              placeholder="Describe the refund request"
            />

            <button type="submit" disabled={loading}>
              {loading ? "Reviewing..." : "Review request"}
            </button>
          </form>

          {result && (
            <section className="result" aria-live="polite">
              <p className="eyebrow">SIMULATED REVIEW RESULT</p>
              <h2>{result.decision.replaceAll("_", " ")}</h2>
              <p><strong>Case ID:</strong> {result.case_id}</p>
              <p><strong>Reason code:</strong> {result.reason_code}</p>
              <p><strong>Evidence IDs:</strong> {result.evidence_ids.join(", ") || "None"}</p>
              <p><strong>Missing fields:</strong> {result.missing_fields.join(", ") || "None"}</p>
              <p>{result.explanation}</p>
            </section>
          )}
        </section>

        <aside className="card">
          <h2>Demo records</h2>
          <ul>
            <li><strong>TXN-204</strong> — no exception: reject</li>
            <li><strong>TXN-205</strong> — verified exception: approve</li>
            <li><strong>TXN-206</strong> — register unavailable: request info</li>
            <li><strong>TXN-207</strong> — conflicting records: escalate</li>
          </ul>

          <h2>Privacy &amp; safety</h2>
          <p className="small">
            This demo uses fictional records. Do not enter real names, contact
            details, payment data, or other sensitive information. No refund is
            issued and no company is contacted.
          </p>
        </aside>
      </div>

      <footer>
        FairForm is a hackathon prototype. A human reviewer makes real-world decisions.
      </footer>
    </main>
  );
}

export default App;
