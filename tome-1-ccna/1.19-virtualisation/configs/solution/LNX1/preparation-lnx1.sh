#!/usr/bin/env bash
# Lab 1.19 - preparation de LNX1 (Lubuntu) : reseau + Docker
#   wget https://raw.githubusercontent.com/cemah2/RoadToCCIE/main/tome-1-ccna/1.19-virtualisation/configs/solution/LNX1/preparation-lnx1.sh
#   bash preparation-lnx1.sh
set -euo pipefail

echo "== 1. Reseau =="
sudo nmcli con delete LAB-ens3 >/dev/null 2>&1 || true
sudo nmcli con add type ethernet ifname ens3 con-name LAB-ens3 \
     ipv4.method manual ipv4.addresses 192.168.100.10/24 \
     ipv4.routes "192.168.1.0/24 192.168.100.254" \
     ipv6.method ignore connection.autoconnect-priority 10 >/dev/null
sudo nmcli con up LAB-ens3 >/dev/null
ip -br addr

echo "== 2. Installation de Docker =="
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq docker.io bridge-utils
sudo usermod -aG docker "$USER"
echo "Docker installe. Ferme puis rouvre ta session (ou tape : newgrp docker) pour utiliser docker sans sudo."
