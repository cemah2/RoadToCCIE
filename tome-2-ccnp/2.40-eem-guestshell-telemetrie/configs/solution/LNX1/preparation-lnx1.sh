#!/usr/bin/env bash
# Lab 2.40 - preparation de LNX1 (Lubuntu 20.04) : reseau + Telegraf (recepteur de telemetrie gRPC)
#   wget https://raw.githubusercontent.com/cemah2/RoadToCCIE/main/tome-2-ccnp/2.40-eem-guestshell-telemetrie/configs/solution/LNX1/preparation-lnx1.sh
#   bash preparation-lnx1.sh
set -euo pipefail

echo "== 1. Reseau =="
sudo nmcli con delete LAB-ens3 >/dev/null 2>&1 || true
sudo nmcli con add type ethernet ifname ens3 con-name LAB-ens3 \
     ipv4.method manual ipv4.addresses 10.0.99.20/24 \
     ipv4.routes "10.0.0.0/8 10.0.99.1" \
     ipv6.method ignore connection.autoconnect-priority 10 >/dev/null
sudo nmcli con up LAB-ens3 >/dev/null

echo "== 2. Telegraf (depot InfluxData) =="
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq curl gnupg
curl -fsSL https://repos.influxdata.com/influxdata-archive.key \
  | gpg --dearmor | sudo tee /usr/share/keyrings/influxdata.gpg >/dev/null
echo "deb [signed-by=/usr/share/keyrings/influxdata.gpg] https://repos.influxdata.com/debian stable main" \
  | sudo tee /etc/apt/sources.list.d/influxdata.list >/dev/null
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq telegraf
sudo systemctl disable --now telegraf >/dev/null 2>&1 || true
telegraf --version
echo "Lance ensuite : telegraf --config telegraf-lab.conf"
