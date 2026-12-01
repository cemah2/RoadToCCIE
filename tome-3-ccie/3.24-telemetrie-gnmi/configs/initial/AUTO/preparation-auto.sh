#!/usr/bin/env bash
# Lab 3.24 - preparation de AUTO (Ubuntu Server 24.04) : reseau, Docker, gnmic, pile de telemetrie
#   A lancer depuis le dossier qui contient telemetrie/ (copie de configs/initial/AUTO/).
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
mapfile -t IFS_LIST < <(ip -br link | awk '$1 != "lo" {print $1}')
LAN="${IFS_LIST[0]}"; WAN="${IFS_LIST[1]}"

echo "== 1. Reseau =="
sudo tee /etc/netplan/60-auto.yaml >/dev/null <<NETPLAN
network:
  version: 2
  ethernets:
    $LAN:
      dhcp4: false
      addresses: [10.0.99.20/24]
      routes:
        - to: 10.0.0.0/8
          via: 10.0.99.1
    $WAN:
      dhcp4: true
NETPLAN
sudo chmod 600 /etc/netplan/60-auto.yaml
sudo netplan apply
sudo hostnamectl set-hostname auto

echo "== 2. Docker et gnmic (client gNMI en ligne de commande) =="
sudo apt-get update -q
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q docker.io docker-compose-v2 jq curl
bash -c "$(curl -sL https://get-gnmic.openconfig.net)"

echo "== 3. Pile de telemetrie =="
mkdir -p "$HOME/telemetrie"
cp -r "$ICI/telemetrie/." "$HOME/telemetrie/"
cd "$HOME/telemetrie" && sudo docker compose up -d
echo "InfluxDB : http://10.0.99.20:8086 ; Grafana : http://10.0.99.20:3000 (admin / NetCorp!2026)"
