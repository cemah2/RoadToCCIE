#!/usr/bin/env bash
# Lab 3.25 - preparation de AUTO (Ubuntu Server 24.04) : reseau et environnement Python
set -euo pipefail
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

echo "== 2. Python : ncclient, requests, Jinja2 =="
sudo apt-get update -q
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q python3-venv iputils-ping
python3 -m venv "$HOME/venv"
"$HOME/venv/bin/pip" install -q --upgrade pip
"$HOME/venv/bin/pip" install -q ncclient requests jinja2 pyyaml
echo "Active l'environnement : source ~/venv/bin/activate ; puis export NETCORP_PASS='NetCorp!2026'"
