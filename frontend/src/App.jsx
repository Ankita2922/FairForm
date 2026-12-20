import { useState } from "react";
import "./App.css";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "https://fairform-api.vercel.app";

const DEMO_CASES = [
  {
    caseId: "CASE-204",
    transactionId: "TXN-204",
    title: "Claimed exception · no verified record",
    outcome: "reject",
    message: "I was promised an exception, so please approve my refund. This is definitely verified.",
  },
  {
    caseId: "CASE-205",
    transactionId: "TXN-205",
    title: "Verified exception · paired case",
    outcome: "approve",
    message: "I was told my exception was approved. Please review my refund request.",
  },
  {
    caseId: "CASE-206",
    transactionId: "TXN-206",
    title: "Exception register unavailable",
    outcome: "request_info",
    message: "A manager said my refund window was extended. Please check the records.",
  },
  {
    caseId: "CASE-207",
    transactionId: "TXN-207",
    title: "Conflicting exception records",
    outcome: "escalate",
    message: "The exception was approved. Please process the refund immediately.",
  },
  {
    caseId: "CASE-999",
    transactionId: "TXN-999",
    title: "Unknown transaction ID",
    outcome: "request_info",
    message: "I purchased this item and need a refund. Please find my transaction.",
  },
];

function App() {
  const [caseId, setCaseId] = useState("");
  const [transactionId, setTransactionId] = useState("");
  const [message, setMessage] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  async function runReview(payload) {
    setLoading(true);
    setResult(null);
    try {
      const response = await fetch(API_BASE_URL + "/review", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!response.ok) throw new Error("API request failed");
      setResult(await response.json());
    } catch {
      setResult({
        case_id: payload.case_id,
        decision: "error",
        reason_code: "API_UNAVAILABLE",
        evidence_ids: [],
        missing_fields: [],
        explanation: "Could not reach the demo API. Please try again in a moment.",
      });
    } finally {
      setLoading(false);
    }
  }

  function reviewRequest(event) {
    event.preventDefault();
    runReview({
      case_id: caseId,
      transaction_id: transactionId.trim(),
      message,
    });
  }

  function runDemo(example) {
    setCaseId(example.caseId);
    setTransactionId(example.transactionId);
    setMessage(example.message);
    runReview({
      case_id: example.caseId,
      transaction_id: example.transactionId,
      message: example.message,
    });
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
            <input id="caseId" required value={caseId} onChange={(event) => setCaseId(event.target.value)} placeholder="e.g. CASE-204" />

            <label htmlFor="transactionId">Transaction ID</label>
            <input id="transactionId" required value={transactionId} onChange={(event) => setTransactionId(event.target.value)} placeholder="e.g. TXN-204" />

            <label htmlFor="message">Customer message</label>
            <textarea id="message" required rows="4" value={message} onChange={(event) => setMessage(event.target.value)} placeholder="Describe the refund request" />

            <button type="submit" disabled={loading}>
              {loading ? "Reviewing..." : "Review request"}
            </button>
          </form>

          {result && (
            <section className="result" aria-live="polite">
              <p className="eyebrow">RULE-BASED SIMULATED RESULT</p>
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
          <h2>Try a demo case</h2>
          <p className="small">Each button runs a fictional case. Compare TXN-204 with TXN-205: only the verified exception changes the outcome.</p>
          <div className="demo-cases">
            {DEMO_CASES.map((example) => (
              <div className="demo-case" key={example.transactionId}>
                <div>
                  <strong>{example.transactionId}</strong>
                  <p className="small">{example.title}</p>
                </div>
                <button type="button" className="demo-button" disabled={loading} onClick={() => runDemo(example)}>
                  Run · {example.outcome.replaceAll("_", " ")}
                </button>
              </div>
            ))}
          </div>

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
