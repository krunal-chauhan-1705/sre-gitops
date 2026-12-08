# pulsar

Sample Flask microservice for the SRE agent demo (copied from the ai-o11y POC). Simulates a pulsar
signal source — no real astronomy, just a stable dependency that `voyager` calls,
so there's a realistic downstream service to break for dependency-failure drills.
`pulsar` itself has no dependencies.

## Endpoints

| Method | Path | Notes |
|---|---|---|
| GET | `/health` | Liveness/readiness probe. `{"status":"ok","service":"pulsar"}` |
| GET | `/pulsar/pulse` | What `voyager`'s `/voyager/journey` depends on. Returns `{"service":"pulsar","pulse_rate":42,"unit":"Hz"}`. Subject to fault injection — see below. |
| GET | `/pulsar/signal/<id>` | Static lookup (ids `1`–`3`: gravitational/radio/optical). 404 on unknown id. |

## Config

| Env var | Default | Effect |
|---|---|---|
| `PULSE_FAIL_EVERY` | `0` (disabled) | Every Nth call to `/pulsar/pulse` raises an unhandled `RuntimeError`, returning `500` with a full traceback in the logs. Deterministic counter, resets on pod restart. Used to create a live voyager→pulsar dependency-error scenario for debugging drills — see `charts/apps/pulsar/values.yaml`'s `faultInjection.failEvery`. |

Set it with `faultInjection.failEvery` in `charts/apps/pulsar/values.yaml` (a git commit;
ArgoCD syncs it), never by hand: ArgoCD self-heal would revert a manual change.

## Run

- Port: `5001`
- Local: `python app.py` (needs `flask==3.0.3`, see `requirements.txt`)
- Container: `docker build -t pulsar:latest .`
- Cluster: `charts/apps/pulsar` (Deployment + Service, no ConfigMap — the one env
  var is set directly on the container)
