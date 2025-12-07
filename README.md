# surf3 — Minimal NOAA Buoy JSON service

Overview

- `surf3` is a tiny Flask service with a single entrypoint `app.py`. It fetches a NOAA NDBC
  realtime text feed (configured by `BUOY_URL`), parses the header row that starts with
  `#YY`, reads the first non-comment data row, and exposes the parsed first datapoint as JSON
  at the HTTP endpoint `/latest`.

Quickstart (Windows PowerShell)

1. Activate the included virtualenv:

```powershell
.\surfenv\Scripts\Activate.ps1
```

2. Install dependencies (only necessary if you add or change packages):

```powershell
pip install -r requirements.txt
```

3. Run the app (development):

```powershell
python app.py
```

4. Query the endpoint:

```powershell
Invoke-RestMethod http://localhost:5000/latest
# or
curl http://localhost:5000/latest
```

Architecture & behavior

- Single-process Flask app. Request handling is synchronous — each `/latest` request fetches
  the external text feed and parses the first valid datapoint before returning JSON.
- Parsing rules are implemented in `fetch_and_parse_first_datapoint()`:
  - Find the header line that starts with `#YY` and normalize it with `lstrip('#').split()`.
  - Find the next non-comment line and split values by whitespace.
  - Pad missing columns with the literal `MM`, then convert `MM` to `null` (`None`) in the
    returned mapping.
- Error handling:
  - Network / fetch errors (requests exceptions) produce an HTTP 502 response.
  - Parsing errors or unexpected feed structure produce an HTTP 500 response.

Testing

- A minimal pytest suite is included at `tests/test_app.py`. Tests mock `requests.get`
  (via pytest's `monkeypatch`) to make tests deterministic.
- To run tests locally (PowerShell):

```powershell
.\surfenv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest -q
```

CI

- A GitHub Actions workflow is provided at `.github/workflows/ci.yml`. On push or pull
  request to `main`, it checks out the repo, sets up Python (3.10/3.11), installs
  `requirements.txt` if present, and runs `pytest`.

Contributing / agent guidance

- Keep edits small and focused. Typical changes are improvements to parsing robustness,
  endpoint behavior, or tests.
- When adding features that call the NOAA feed, reuse `fetch_and_parse_first_datapoint()`
  to preserve compatibility with the existing feed parsing approach.
- When writing tests or CI, mock `requests.get` to avoid hitting the external service.

Notes and next steps

- If you add dependencies, update `requirements.txt`.
- Consider adding more unit tests for edge cases (headers with irregular spacing, extra
  columns, or timestamp parsing) and a `README` expansion describing env variables.
