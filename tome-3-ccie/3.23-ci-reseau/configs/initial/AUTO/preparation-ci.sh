#!/usr/bin/env bash
# Lab 3.23 - plateforme d'integration continue sur AUTO, apres preparation-auto.sh
#   A lancer depuis le dossier qui contient ci/ (copie de configs/initial/AUTO/).
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"

echo "== 1. Image des taches (netcorp-ci) : quelques minutes =="
sudo docker build -t netcorp-ci:latest "$ICI/ci/image"

echo "== 2. Gitea et Batfish =="
mkdir -p "$HOME/ci"
cp "$ICI/ci/docker-compose.yml" "$ICI/ci/runner-config.yaml" "$HOME/ci/"
cd "$HOME/ci"
sudo docker compose up -d gitea batfish
until curl -fs -o /dev/null http://127.0.0.1:3000/; do sleep 5; done

echo "== 3. pyATS et client Batfish sur l'hote (essais a la main) =="
"$HOME/venv/bin/pip" install -q pybatfish pytest "pyats[library]"

cat <<FIN

Gitea : http://10.0.99.20:3000 (ou par l'adresse Cloud0 de AUTO). Termine l'installation dans le navigateur
(base SQLite, compte administrateur), puis :
  Administration du site > Actions > Runners > Creer un runner : copie le jeton, et
  echo "RUNNER_TOKEN=<jeton>" > ~/ci/.env && cd ~/ci && sudo docker compose up -d runner
Batfish ecoute sur 127.0.0.1:9996.
FIN
