# FairForm

FairForm is a demo decision-support app for simulated refund requests. It compares a transaction ID with fictional policy and record data, then suggests an outcome for a human reviewer.

No real refunds or transactions are made.

## Run locally

1. Install Python 3.
2. In the FairForm project folder, install Flask:

   ```powershell
   .\.venv\Scripts\python.exe -m pip install flask
   ```

3. Start the app:

   ```powershell
   .\.venv\Scripts\python.exe app.py
   ```

4. Open http://127.0.0.1:5000 in your browser.

## Demo cases

| Transaction ID | Expected outcome |
|---|---|
| TXN-204 | reject |
| TXN-205 | approve |
| TXN-206 | request_info |
| TXN-207 | escalate |

The customer message is a requester claim. It does not by itself verify an exception.

## Limitations

This demo uses fictional records built into the app. It is not connected to company systems and does not make real refund decisions.
