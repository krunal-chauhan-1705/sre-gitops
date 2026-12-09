#!/bin/sh
# Build src/<app> (or images/<name>) into minikube's Docker, tagged with the git sha of the
# last commit that touched that directory, and push it to the in-cluster registry
# (localhost:5000 on the node). Then set that tag in the chart's values.yaml.
# ponytail: local builds instead of CI; replace with a GitHub Action + registry when needed.
set -eu
app=${1:?usage: scripts/build-image.sh <app or image name>}
cd "$(git rev-parse --show-toplevel)"
dir=src/$app; [ -d "$dir" ] || dir=images/$app
[ -z "$(git status --porcelain -- "$dir")" ] || { echo "$dir has uncommitted changes: commit first" >&2; exit 1; }
sha=$(git log -1 --format=%h -- "$dir")
eval "$(minikube -p minikube docker-env)"
docker build -q -t "$app:$sha" "$dir" >/dev/null
docker tag "$app:$sha" "localhost:5000/$app:$sha"
docker push -q "localhost:5000/$app:$sha" >/dev/null
echo "localhost:5000/$app:$sha"
