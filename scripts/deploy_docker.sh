#!/usr/bin/env bash
set -euo pipefail

IMAGE_NAME="${IMAGE_NAME:-taskflow}"
SHORT_SHA="${CIRCLE_SHA1:-local}"
SHORT_SHA="${SHORT_SHA:0:7}"

echo "[CD] Construindo imagem Docker ${IMAGE_NAME}:${SHORT_SHA}..."
docker build -t "${IMAGE_NAME}:${SHORT_SHA}" -t "${IMAGE_NAME}:latest" .

echo "[CD] Executando smoke test no container empacotado..."
CONTAINER_ID=$(docker run -d -p 8000:8000 "${IMAGE_NAME}:${SHORT_SHA}")
trap 'docker rm -f "${CONTAINER_ID}" >/dev/null 2>&1 || true' EXIT

for attempt in $(seq 1 15); do
  if docker exec "${CONTAINER_ID}" python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)" >/dev/null 2>&1; then
    echo "[CD] Container saudável na tentativa ${attempt}."
    break
  fi
  if [ "${attempt}" -eq 15 ]; then
    echo "[CD] Falha: container não respondeu em /health."
    docker logs "${CONTAINER_ID}"
    exit 1
  fi
  sleep 1
done

if [ -n "${DOCKERHUB_USERNAME:-}" ] && [ -n "${DOCKERHUB_TOKEN:-}" ]; then
  REPO_TAG="${DOCKERHUB_USERNAME}/${IMAGE_NAME}"
  echo "[CD] Autenticando no Docker Hub como ${DOCKERHUB_USERNAME}..."
  echo "${DOCKERHUB_TOKEN}" | docker login -u "${DOCKERHUB_USERNAME}" --password-stdin

  docker tag "${IMAGE_NAME}:${SHORT_SHA}" "${REPO_TAG}:${SHORT_SHA}"
  docker tag "${IMAGE_NAME}:latest" "${REPO_TAG}:latest"

  echo "[CD] Publicando imagem ${REPO_TAG}:${SHORT_SHA} e ${REPO_TAG}:latest..."
  docker push "${REPO_TAG}:${SHORT_SHA}"
  docker push "${REPO_TAG}:latest"
  echo "[CD] Publicação concluída com sucesso!"
else
  echo "[CD] DOCKERHUB_USERNAME/DOCKERHUB_TOKEN não configurados."
  echo "[CD] Salvando imagem em dist/${IMAGE_NAME}-${SHORT_SHA}.tar como artefato de lançamento..."
  mkdir -p dist
  docker save -o "dist/${IMAGE_NAME}-${SHORT_SHA}.tar" "${IMAGE_NAME}:${SHORT_SHA}" "${IMAGE_NAME}:latest"
fi
