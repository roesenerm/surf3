from flask import Flask, jsonify, Response
import requests

BUOY_URL = "https://www.ndbc.noaa.gov/data/realtime2/51101.txt"

app = Flask(__name__)

def fetch_and_parse_first_datapoint(url=BUOY_URL):
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    text = resp.text.splitlines()

    # Find header line (starts with #YY) and the next non-comment data line
    header_line = None
    data_line = None
    for i, line in enumerate(text):
        line = line.strip()
        if not line:
            continue
        if line.startswith("#YY"):
            header_line = line.lstrip("#").strip()
            # look for next non-comment line after header
            for j in range(i+1, len(text)):
                candidate = text[j].strip()
                if candidate and not candidate.startswith("#"):
                    data_line = candidate
                    break
            break

    if header_line is None or data_line is None:
        raise ValueError("Header or first data line not found")

    # Normalize whitespace and split
    headers = header_line.split()
    values = data_line.split()

    # If values length differs from headers, pad or truncate
    if len(values) < len(headers):
        values += ["MM"] * (len(headers) - len(values))
    if len(values) > len(headers):
        values = values[:len(headers)]

    # Map headers to values, convert MM to None
    parsed = {}
    for h, v in zip(headers, values):
        parsed[h] = None if v == "MM" else v

    return parsed

@app.route("/latest")
def latest():
    try:
        parsed = fetch_and_parse_first_datapoint()
    except requests.RequestException as e:
        return Response(f"Failed to fetch source: {e}", status=502)
    except Exception as e:
        return Response(f"Parse error: {e}", status=500)
    return jsonify(parsed)

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
