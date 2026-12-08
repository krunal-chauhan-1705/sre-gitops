#!/bin/sh
# Build an app image from src/<app> into minikube's Docker, tagged with the git sha of the
# last commit that touched src/<app>. Then set that tag in charts/apps/<app>/values.yaml.
# ponytail: local builds instead of CI; replace with a GitHub Action + registry when needed.
set -eu
app=${1:?usage: scripts/build-image.sh <app>}
cd "$(git rev-parse --show-toplevel)"
[ -z "$(git status --porcelain -- "src/$app")" ] || { echo "src/$app has uncommitted changes: commit first" >&2; exit 1; }
sha=$(git log -1 --format=%h -- "src/$app")
eval "$(minikube -p minikube docker-env)"
docker build -q -t "$app:$sha" "src/$app" >/dev/null
echo "$app:$sha"
