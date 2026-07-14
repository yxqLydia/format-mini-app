#!/usr/bin/env sh
set -eu

: "${IMAGE_REPOSITORY:?IMAGE_REPOSITORY is required}"
: "${IMAGE_TAG:?IMAGE_TAG is required}"

cd /opt/format-conversion
export IMAGE_REPOSITORY IMAGE_TAG
docker compose pull api
docker compose up -d --remove-orphans
docker image prune -f
curl --fail --silent --show-error http://127.0.0.1:8000/health
