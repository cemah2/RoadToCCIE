#!/usr/bin/env bash
# Lab 2.27 - preparation de LNX1 (Lubuntu) : reseau + outils (sans configuration des services)
#   ens3 : reseau de gestion hors bande 10.0.99.20/24
#   ens4 : Internet (DHCP, Cloud0)
#   wget https://raw.githubusercontent.com/cemah2/RoadToCCIE/main/tome-2-ccnp/2.27-gestion-securisee/configs/solution/LNX1/preparation-lnx1.sh
#   bash preparation-lnx1.sh
set -euo pipefail

echo "== 1. Reseau =="
sudo nmcli con delete LAB-ens3 >/dev/null 2>&1 || true
sudo nmcli con add type ethernet ifname ens3 con-name LAB-ens3 \
     ipv4.method manual ipv4.addresses 10.0.99.20/24 \
     ipv6.method ignore connection.autoconnect-priority 10 >/dev/null
sudo nmcli con up LAB-ens3 >/dev/null
ip -br addr

echo "== 2. Installation des outils =="
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq chrony snmp snmptrapd openssh-client tcpdump
echo "Installes : chrony (remplace systemd-timesyncd), snmpwalk/snmpset, snmptrapd, ssh/scp, tcpdump."
echo "La configuration de chrony, rsyslog et snmptrapd fait partie du lab."
