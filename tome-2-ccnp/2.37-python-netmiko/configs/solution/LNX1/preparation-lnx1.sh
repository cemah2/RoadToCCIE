#!/usr/bin/env bash
# Lab 2.37 - preparation de LNX1 (Lubuntu 20.04) : reseau + environnement Python
#   wget https://raw.githubusercontent.com/cemah2/RoadToCCIE/main/tome-2-ccnp/2.37-python-netmiko/configs/solution/LNX1/preparation-lnx1.sh
#   bash preparation-lnx1.sh
set -euo pipefail

echo "== 1. Reseau =="
sudo nmcli con delete LAB-ens3 >/dev/null 2>&1 || true
sudo nmcli con add type ethernet ifname ens3 con-name LAB-ens3 \
     ipv4.method manual ipv4.addresses 10.0.99.20/24 \
     ipv4.routes "10.0.0.0/8 10.0.99.254" \
     ipv6.method ignore connection.autoconnect-priority 10 >/dev/null
sudo nmcli con up LAB-ens3 >/dev/null

echo "== 2. Python et environnement virtuel =="
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq python3-pip python3-venv git
python3 -m venv ~/netcorp-auto
# shellcheck disable=SC1090
source ~/netcorp-auto/bin/activate
pip install --quiet --upgrade pip
pip install --quiet netmiko jinja2 pyyaml
python -c "import netmiko, jinja2, yaml; print('netmiko', netmiko.__version__)"
echo "Pour la suite : source ~/netcorp-auto/bin/activate"
