import importlib

import pytest

import app as pulsar


@pytest.fixture
def client(monkeypatch):
    def make(fail_every="0"):
        monkeypatch.setenv("PULSE_FAIL_EVERY", fail_every)
        mod = importlib.reload(pulsar)  # PULSE_FAIL_EVERY is read at import time
        mod.app.config["PROPAGATE_EXCEPTIONS"] = False  # unhandled errors become 500s, as in production
        return mod.app.test_client()
    return make


def test_pulse_returns_rate(client):
    resp = client().get("/pulsar/pulse")
    assert resp.status_code == 200
    assert resp.get_json()["pulse_rate"] == 42


def test_fault_injection_fails_every_nth_call(client):
    c = client("3")
    codes = [c.get("/pulsar/pulse").status_code for _ in range(6)]
    assert codes == [200, 200, 500, 200, 200, 500]


def test_unknown_signal_is_404(client):
    c = client()
    assert c.get("/pulsar/signal/1").status_code == 200
    assert c.get("/pulsar/signal/99").status_code == 404
