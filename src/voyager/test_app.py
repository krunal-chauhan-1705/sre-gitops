from unittest.mock import patch

import requests

from app import app


def test_journey_combines_pulsar_response():
    fake_response = requests.Response()
    fake_response.status_code = 200
    fake_response._content = b'{"pulse_rate": 42}'
    with patch("app.requests.get", return_value=fake_response):
        client = app.test_client()
        resp = client.get("/voyager/journey")
    assert resp.status_code == 200
    assert resp.get_json()["pulsar"]["pulse_rate"] == 42


def test_journey_returns_503_when_pulsar_unreachable():
    with patch("app.requests.get", side_effect=requests.ConnectionError("boom")):
        client = app.test_client()
        resp = client.get("/voyager/journey")
    assert resp.status_code == 503


if __name__ == "__main__":
    test_journey_combines_pulsar_response()
    test_journey_returns_503_when_pulsar_unreachable()
    print("ok")
