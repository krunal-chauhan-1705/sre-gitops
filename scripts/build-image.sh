#!/bin/sh
# Build src/<app> (or images/<name>) into minikube's Docker and push it to the in-cluster registry
# (localhost:5000 on the node). Then set the printed tag in the chart's values.yaml.
#   scripts/build-image.sh <app>          tag = git sha of the last commit that touched the dir
#                                         (the dir must be committed)
#   scripts/build-image.sh <app> <tag>    your tag; builds the dir as it is now, committed or not
# ponytail: local builds instead of CI; replace with a GitHub Action + registry when needed.
set -eu
app=${1:?usage: scripts/build-image.sh <app or image name> [tag]}
tag=${2:-}
cd "$(git rev-parse --show-toplevel)"
dir=src/$app; [ -d "$dir" ] || dir=images/$app
[ -d "$dir" ] || { echo "no src/$app or images/$app" >&2; exit 1; }
if [ -z "$tag" ]; then
  [ -z "$(git status --porcelain -- "$dir")" ] || { echo "$dir has uncommitted changes: commit first, or pass a tag" >&2; exit 1; }
  tag=$(git log -1 --format=%h -- "$dir")
elif [ -n "$(git status --porcelain -- "$dir")" ]; then
  echo "note: $dir has uncommitted changes; they are in the image but not in git history" >&2
fi
eval "$(minikube -p minikube docker-env)"
docker build -q -t "$app:$tag" "$dir" >/dev/null
docker tag "$app:$tag" "localhost:5000/$app:$tag"
docker push -q "localhost:5000/$app:$tag" >/dev/null
echo "localhost:5000/$app:$tag"
