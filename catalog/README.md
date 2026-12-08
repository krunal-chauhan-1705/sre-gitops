# Service catalog

One file per app: `<app>.yaml`. Add or change it **in the same PR** that adds or changes the
app's chart, ArgoCD Application or dependencies. The SRE agent reads this folder live
(nothing about the apps is built into the agent), so a new app needs no agent change.

Rules:
- Facts the chart already holds (ports, URLs, image, env) are **referenced by key**, not copied:
  the chart is the source of truth, the catalog says where to look.
- `depends_on` lists the services this app **calls**. Callers are not listed: they are the
  reverse of other entries' `depends_on`.
- `source: none` means there is no app code in this repo (only a chart).

Fields: `name`, `description`, `type`, `language`, `source`, `chart`, `argocd_app`, `test`,
`build`, `depends_on[]` (`service`, `call`, `configured_by`, `failure`).
