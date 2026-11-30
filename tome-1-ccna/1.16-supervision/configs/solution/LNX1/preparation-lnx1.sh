#!/usr/bin/env bash
# Lab 1.16 - preparation de LNX1 (Lubuntu) : reseau + outils de supervision
# (la configuration de rsyslog, de snmptrapd et du compte de sauvegarde reste a faire)
#   wget https://raw.githubusercontent.com/cemah2/RoadToCCIE/main/tome-1-ccna/1.16-supervision/configs/solution/LNX1/preparation-lnx1.sh
#   bash preparation-lnx1.sh
set -euo pipefail

echo "== 1. Reseau =="
sudo nmcli con delete LAB-ens3 >/dev/null 2>&1 || true
sudo nmcli con add type ethernet ifname ens3 con-name LAB-ens3 \
     ipv4.method manual ipv4.addresses 192.168.100.20/24 \
     ipv4.routes "10.0.0.0/8 192.168.100.254, 192.168.2.0/24 192.168.100.254" \
     ipv6.method ignore connection.autoconnect-priority 10 >/dev/null
sudo nmcli con up LAB-ens3 >/dev/null
ip -br addr

echo "== 2. Installation des outils =="
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq snmp snmptrapd openssh-server tcpdump
echo "Outils installes : snmpwalk, snmpget, snmptrapd, serveur SSH (pour SCP), tcpdump."
