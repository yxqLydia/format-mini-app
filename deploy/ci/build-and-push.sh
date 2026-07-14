#!/usr/bin/env sh
set -eu

: "${ACR_REGISTRY:?ACR_REGISTRY is required}"
: "${ACR_NAMESPACE:?ACR_NAMESPACE is required}"
: "${ACR_USERNAME:?ACR_USERNAME is required}"
: "${ACR_PASSWORD:?ACR_PASSWORD is required}"
: "${IMAGE_TAG:?IMAGE_TAG is required}"

IMAGE_REPOSITORY="${ACR_REGISTRY}/${ACR_NAMESPACE}/format-conversion"

printf '%s' "$ACR_PASSWORD" | docker login "$ACR_REGISTRY" --username "$ACR_USERNAME" --password-stdin
docker build --pull -t "${IMAGE_REPOSITORY}:${IMAGE_TAG}" ./backend
docker push "${IMAGE_REPOSITORY}:${IMAGE_TAG}"
