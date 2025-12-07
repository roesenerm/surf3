import pytest
import requests
from types import SimpleNamespace

from app import fetch_and_parse_first_datapoint, app as flask_app


def make_resp(text):
    return SimpleNamespace(status_code=200, text=text, raise_for_status=lambda: None)


# Shared sample feed text with header starting with #YY and a data line
SAMPLE_TEXT = """
#YY  MM DD hh mm WDIR WSPD
# comment
2025 12 07 12 00 180 5.2
"""


def test_fetch_and_parse_success(monkeypatch):
    monkeypatch.setattr('requests.get', lambda url, timeout=10: make_resp(SAMPLE_TEXT))
    parsed = fetch_and_parse_first_datapoint()
    assert parsed['YY'] == '2025'
    assert parsed['WSPD'] == '5.2'


def test_latest_endpoint_success(monkeypatch):
    monkeypatch.setattr('requests.get', lambda url, timeout=10: make_resp(SAMPLE_TEXT))
    client = flask_app.test_client()
    rv = client.get('/latest')
    assert rv.status_code == 200
    data = rv.get_json()
    assert data['YY'] == '2025'


def test_fetch_raises_request_exception(monkeypatch):
    def raise_exc(url, timeout=10):
        raise requests.RequestException('network error')

    monkeypatch.setattr('requests.get', raise_exc)
    client = flask_app.test_client()
    rv = client.get('/latest')
    assert rv.status_code == 502


def test_parse_error_missing_header(monkeypatch):
    # Response without a header line should cause a parse error -> HTTP 500
    monkeypatch.setattr('requests.get', lambda url, timeout=10: make_resp("no header\n# comment\n"))
    client = flask_app.test_client()
    rv = client.get('/latest')
    assert rv.status_code == 500
