Project overview

- This repository is a minimal Flask service (single-file entrypoint `app.py`) that fetches and
  parses a NOAA NDBC buoy text feed and exposes the first datapoint as JSON at `/latest`.

Key files

- `app.py`: main application. Key functions:
  - `fetch_and_parse_first_datapoint(url=BUOY_URL)` — fetches `BUOY_URL`, finds the header line
    that starts with `#YY`, reads the next non-comment data line, maps header columns to values,
    and converts `MM` (missing) to `null` (Python `None`).
  - Flask route `@app.route('/latest')` — returns parsed JSON; returns HTTP 502 on fetch errors
    and HTTP 500 on parse errors.

Architecture & data flow (short)

- Single-process web app. Data flow: HTTP request -> `fetch_and_parse_first_datapoint()` ->
  parse NOAA text table -> JSON response. External integration point is the NOAA NDBC text
  feed (`BUOY_URL`). There are no background workers, databases, or additional services.

Developer workflows (how to run locally)

- Activate the included virtual environment (Windows PowerShell):
  ```powershell
  .\surfenv\Scripts\Activate.ps1
  ```
- In cmd.exe use: `surfenv\Scripts\activate.bat`.
- Start the app (development server):
  ```powershell
  python app.py
  ```
- Test the endpoint (PowerShell):
  ```powershell
  Invoke-RestMethod http://localhost:5000/latest
  # or
  curl http://localhost:5000/latest
  ```

Project-specific conventions and patterns

- Parsing: `#YY` marks the header; the header is normalized with `lstrip('#').split()` and
  values are split by whitespace. If the values list is shorter than headers, missing values are
  padded with the string `MM` and then converted to `None` in the returned mapping.
- Error handling: network errors raise `requests.RequestException` and are surfaced as HTTP 502.
  Parsing or unexpected structure returns HTTP 500. Follow this pattern when adding new routes.
- Avoid changing the virtualenv directory (`surfenv/`) — it's an environment, not a source tree.

Integration points and external dependencies

- External: `BUOY_URL` (NOAA NDBC realtime text feed) is the single external integration. Tests
  or CI should mock `requests.get` for deterministic behavior.
- Dependencies observed in the workspace virtualenv: `flask`, `requests` (no `requirements.txt`
  file present). If you add dependencies, update a `requirements.txt` at repo root for clarity.

Guidance for AI agents editing this repo

- Keep changes small and focused. Typical edits are to `app.py` (API behavior) or adding tests.
- Preserve the live behavior: the app is intended to run via `python app.py` (it uses the
  `if __name__ == '__main__'` guard with `app.run(debug=True, host='0.0.0.0', port=5000)`).
- When adding features that call the NOAA feed, reuse `fetch_and_parse_first_datapoint()` and
  follow its header/data-line discovery approach to remain compatible with the feed format.
- When making network calls in tests or CI, mock `requests.get` and test both success and
  `requests.RequestException` branches (to verify 502 behavior).

If this file already exists

- Merge guidance: prefer existing repository-specific notes; preserve examples and local
  run commands. If there is a conflict, keep any project-specific instructions and merge
  generic suggestions into the "Guidance for AI agents" section.

What I couldn't discover automatically

- No `README.md` or CI config were found to document build/test commands — please tell me if you use a different workflow (Docker, Make, or a CI provider).

Tests

- A minimal pytest suite is added at `tests/test_app.py`. Tests mock `requests.get` (via pytest's `monkeypatch`) and validate:
  - successful fetch + parse of the first data row
  - `/latest` returns HTTP 200 with JSON
  - network failures raise `requests.RequestException` -> `/latest` returns HTTP 502
  - parse errors -> `/latest` returns HTTP 500
- To run tests locally (PowerShell):
  ```powershell
  .\surfenv\Scripts\Activate.ps1
  pip install -r requirements.txt
  pytest -q
  ```

Next steps

- Tell me if you'd like CI config (GitHub Actions) to run the tests and linting on push.
- I can also add a `README.md` and expand tests to cover edge cases (headers with variable spacing, extra columns, etc.).
