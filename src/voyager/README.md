# voyager

Sample Flask microservice for the SRE agent demo (copied from the ai-o11y POC). Simulates a
spacecraft status service — no real astronomy, just the caller half of the
`voyager → pulsar` dependency edge used to demonstrate what a downstream
failure looks like in the observability stack.

## Endpoints

| Method | Path | Notes |
|---|---|---|
| GET | `/health` | Liveness/readiness probe. `{"status":"ok","service":"voyager"}` |
| GET | `/voyager/status` | `{"service":"voyager","state":"cruising"}` |
| GET | `/voyager/destination/<id>` | Static lookup (ids `1`–`3`: Europa/Proxima Centauri b/TRAPPIST-1e). 404 on unknown id. |
| GET | `/voyager/journey` | **The dependency call.** GETs `${PULSAR_URL}/pulsar/pulse` (3s timeout). On success, returns voyager's state plus pulsar's response. On any failure — connection refused, timeout, or pulsar returning a non-2xx — returns `503 {"error":"pulsar unreachable","detail":"..."}`. Note: a pulsar-side `500` is reported with the same "unreachable" label as an actual outage; `detail` is the only way to tell them apart, and it isn't written to the log — only the status code is (see `catalog/voyager.yaml`). |

## Config

| Env var | Default | Effect |
|---|---|---|
| `PULSAR_URL` | `http://localhost:5001` | Base URL `/voyager/journey` calls. In-cluster it's `http://pulsar:5001`, injected via the `voyager-config` ConfigMap (`charts/apps/voyager/templates/configmap.yaml`), sourced from `pulsar.serviceUrl` in `charts/apps/voyager/values.yaml`. |

## Run

- Port: `5050`
- Local: `python app.py` (needs `flask==3.0.3`, `requests==2.32.3`, see `requirements.txt`)
- Container: `docker build -t voyager:latest .`
- Cluster: `charts/apps/voyager` (Deployment + Service + ConfigMap). Assumes
  pulsar is deployed in the same namespace as a Service named `pulsar`;
  override `pulsar.serviceUrl` if it lives elsewhere.
