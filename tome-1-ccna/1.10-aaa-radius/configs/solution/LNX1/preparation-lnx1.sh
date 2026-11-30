#!/usr/bin/env bash
# Lab 1.10 - preparation de LNX1 (Lubuntu) : reseau + serveur FreeRADIUS
# A lancer depuis LNX1, une fois l'acces Internet (ens4, Cloud0) fonctionnel :
#   wget https://raw.githubusercontent.com/cemah2/RoadToCCIE/main/tome-1-ccna/1.10-aaa-radius/configs/solution/LNX1/preparation-lnx1.sh
#   bash preparation-lnx1.sh
set -euo pipefail
BASE="https://raw.githubusercontent.com/cemah2/RoadToCCIE/main/tome-1-ccna/1.10-aaa-radius/configs/solution/LNX1"

echo "== 1. Reseau =="
# ens3 : reseau du lab, adresse fixe, routes vers les reseaux du lab uniquement
sudo nmcli con delete LAB-ens3 >/dev/null 2>&1 || true
sudo nmcli con add type ethernet ifname ens3 con-name LAB-ens3 \
     ipv4.method manual ipv4.addresses 192.168.100.10/24 \
     ipv4.routes "10.0.0.0/8 192.168.100.254, 192.168.0.0/16 192.168.100.254" \
     ipv6.method ignore connection.autoconnect-priority 10 >/dev/null
sudo nmcli con up LAB-ens3 >/dev/null
# ens4 : Cloud0, adresse et route par defaut obtenues par DHCP (acces Internet)
ip -br addr show ens3 ens4

echo "== 2. Installation de FreeRADIUS =="
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq freeradius freeradius-utils curl

echo "== 3. Configuration =="
CONF=/etc/freeradius/3.0
if ! sudo grep -q netcorp-loopbacks "$CONF/clients.conf"; then
  curl -fsSL "$BASE/clients-netcorp.conf" | sudo tee -a "$CONF/clients.conf" >/dev/null
fi
if ! sudo grep -q '^netadmin' "$CONF/mods-config/files/authorize"; then
  tmp=$(mktemp)
  curl -fsSL "$BASE/users-netcorp" > "$tmp"
  sudo cat "$CONF/mods-config/files/authorize" >> "$tmp"
  sudo install -m 640 -o freerad -g freerad "$tmp" "$CONF/mods-config/files/authorize"
  rm -f "$tmp"
fi
sudo freeradius -XC | tail -1          # "Configuration appears to be OK"
sudo systemctl restart freeradius

echo "== 4. Test local =="
radtest netadmin 'Admin!Radius' 127.0.0.1 0 testing123
