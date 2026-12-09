import os

import requests
from flask import Flask, jsonify

app = Flask(__name__)

PULSAR_URL = os.environ.get("PULSAR_URL", "http://localhost:5001")

DESTINATIONS = {
    "1": {"id": "1", "name": "Europa", "distance_ly": 0.00006},
    "2": {"id": "2", "name": "Proxima Centauri b", "distance_ly": 4.24},
    "3": {"id": "3", "name": "TRAPPIST-1e", "distance_ly": 40.7},
}


@app.get("/health")
def health():
    return jsonify(status="ok", service="voyager")


@app.get("/voyager/status")
def status():
    return jsonify(service="voyager", state="cruising")


@app.get("/voyager/destination/<destination_id>")
def destination(destination_id):
    record = DESTINATIONS.get(destination_id)
    if record is None:
        return jsonify(error="unknown destination", destination_id=destination_id), 404
    return jsonify(record)


@app.get("/voyager/journey")
def journey():
    """Depends on pulsar for a live pulse reading to plot the journey against."""
    try:
        response = requests.get(f"{PULSAR_URL}/pulsar/pulse", timeout=3)
        response.raise_for_status()
    except requests.RequestException as exc:
        return jsonify(error="pulsar unreachable", detail=str(exc)), 503

    return jsonify(service="voyager", state="cruising", pulse=response.json()["pulse"])


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050)
