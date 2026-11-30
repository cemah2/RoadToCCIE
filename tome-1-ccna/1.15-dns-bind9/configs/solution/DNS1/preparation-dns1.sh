#!/usr/bin/env bash
# Lab 1.15 - preparation de DNS1 (Lubuntu) : reseau + installation de bind9
# (la configuration des zones reste a faire : c'est l'objet du lab)
#   wget https://raw.githubusercontent.com/cemah2/RoadToCCIE/main/tome-1-ccna/1.15-dns-bind9/configs/solution/DNS1/preparation-dns1.sh
#   bash preparation-dns1.sh
set -euo pipefail

echo "== 1. Reseau =="
# ens3 : reseau du lab, adresse fixe, routes vers les reseaux du lab uniquement
sudo nmcli con delete LAB-ens3 >/dev/null 2>&1 || true
sudo nmcli con add type ethernet ifname ens3 con-name LAB-ens3 \
     ipv4.method manual ipv4.addresses 192.168.100.53/24 \
     ipv4.routes "10.0.0.0/8 192.168.100.254, 192.168.1.0/24 192.168.100.254, 192.168.2.0/24 192.168.100.254" \
     ipv6.method ignore connection.autoconnect-priority 10 >/dev/null
sudo nmcli con up LAB-ens3 >/dev/null
# ens4 : Cloud0, adresse et route par defaut par DHCP (acces Internet)
ip -br addr

echo "== 2. Installation de bind9 =="
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq bind9 bind9utils dnsutils
systemctl is-active named || systemctl is-active bind9
