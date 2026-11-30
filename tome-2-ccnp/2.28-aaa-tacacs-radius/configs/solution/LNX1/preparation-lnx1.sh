#!/usr/bin/env bash
# Lab 2.28 - preparation de LNX1 (Lubuntu 20.04) : reseau + serveurs AAA (sans configuration)
#   ens3 : reseau des serveurs 10.0.50.20/24 (routes du lab par R1)
#   ens4 : Internet (DHCP, Cloud0)
#   wget https://raw.githubusercontent.com/cemah2/RoadToCCIE/main/tome-2-ccnp/2.28-aaa-tacacs-radius/configs/solution/LNX1/preparation-lnx1.sh
#   bash preparation-lnx1.sh
set -euo pipefail

echo "== 1. Reseau =="
sudo nmcli con delete LAB-ens3 >/dev/null 2>&1 || true
sudo nmcli con add type ethernet ifname ens3 con-name LAB-ens3 \
     ipv4.method manual ipv4.addresses 10.0.50.20/24 \
     ipv4.routes "10.0.0.0/8 10.0.50.254" \
     ipv6.method ignore connection.autoconnect-priority 10 >/dev/null
sudo nmcli con up LAB-ens3 >/dev/null
ip -br addr

echo "== 2. Installation =="
sudo apt-get update -qq
# tacacs+ (tac_plus) est dans le depot universe d'Ubuntu 20.04
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq tacacs+ freeradius freeradius-utils openssh-client tcpdump
systemctl --no-pager --type=service | grep -Ei "tac|radius" || true
echo "Installes : tac_plus (service tacacs_plus), FreeRADIUS 3 (service freeradius), radtest, tcpdump."
