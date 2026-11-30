#!/usr/bin/env bash
# Lab 1.18 - preparation de LNX1 (Lubuntu) : reseau + FreeRADIUS pour le Wi-Fi
#   wget https://raw.githubusercontent.com/cemah2/RoadToCCIE/main/tome-1-ccna/1.18-sans-fil/configs/solution/LNX1/preparation-lnx1.sh
#   bash preparation-lnx1.sh
set -euo pipefail

echo "== 1. Reseau =="
sudo nmcli con delete LAB-ens3 >/dev/null 2>&1 || true
sudo nmcli con add type ethernet ifname ens3 con-name LAB-ens3 \
     ipv4.method manual ipv4.addresses 192.168.100.10/24 \
     ipv4.routes "192.168.10.0/24 192.168.100.254, 192.168.30.0/24 192.168.100.254, 192.168.99.0/24 192.168.100.254" \
     ipv6.method ignore connection.autoconnect-priority 10 >/dev/null
sudo nmcli con up LAB-ens3 >/dev/null
ip -br addr

echo "== 2. Installation de FreeRADIUS =="
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq freeradius freeradius-utils

echo "== 3. Configuration =="
CONF=/etc/freeradius/3.0
if ! sudo grep -q netcorp-wifi "$CONF/clients.conf"; then
  sudo tee -a "$CONF/clients.conf" >/dev/null <<'CLIENTS'

# Lab 1.18 : le controleur Wi-Fi emet depuis son interface de gestion (VLAN 99)
client netcorp-wifi {
	ipaddr = 192.168.99.0/24
	secret = "Radius!Lab"
	shortname = wlc
}
CLIENTS
fi
if ! sudo grep -q '^alice' "$CONF/mods-config/files/authorize"; then
  tmp=$(mktemp)
  cat > "$tmp" <<'USERS'
# Lab 1.18 : comptes Wi-Fi (authentification EAP-PEAP / MSCHAPv2 en 802.1X)
alice   Cleartext-Password := "Alice!Wifi"
bob     Cleartext-Password := "Bob!Wifi"

USERS
  sudo cat "$CONF/mods-config/files/authorize" >> "$tmp"
  sudo install -m 640 -o freerad -g freerad "$tmp" "$CONF/mods-config/files/authorize"
  rm -f "$tmp"
fi
sudo freeradius -XC | tail -1
sudo systemctl restart freeradius

echo "== 4. Test local =="
radtest alice 'Alice!Wifi' 127.0.0.1 0 testing123
