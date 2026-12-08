import os

from flask import Flask, jsonify

app = Flask(__name__)

SIGNALS = {
    "1": {"id": "1", "kind": "gravitational", "strength": 87},
    "2": {"id": "2", "kind": "radio", "strength": 42},
    "3": {"id": "3", "kind": "optical", "strength": 63},
}

# ponytail: deliberate fault injection for the voyager->pulsar dependency-error
# debugging scenario. 0 = disabled. Toggle via PULSE_FAIL_EVERY, not code, so the
# scenario can be turned on/off with a helm value instead of a rebuild.
PULSE_FAIL_EVERY = int(os.environ.get("PULSE_FAIL_EVERY", "0"))
_pulse_calls = 0


@app.get("/health")
def health():
    return jsonify(status="ok", service="pulsar")


@app.get("/pulsar/pulse")
def pulse():
    global _pulse_calls
    _pulse_calls += 1
    if PULSE_FAIL_EVERY and _pulse_calls % PULSE_FAIL_EVERY == 0:
        raise RuntimeError("pulse sensor read timeout")
    return jsonify(service="pulsar", pulse_rate=42, unit="Hz")


@app.get("/pulsar/signal/<signal_id>")
def signal(signal_id):
    record = SIGNALS.get(signal_id)
    if record is None:
        return jsonify(error="unknown signal", signal_id=signal_id), 404
    return jsonify(record)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
