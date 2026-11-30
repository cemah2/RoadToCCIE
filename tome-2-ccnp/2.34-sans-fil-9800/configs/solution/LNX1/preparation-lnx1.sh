#!/usr/bin/env bash
# Lab 2.34 - preparation de LNX1 (Lubuntu 20.04) : reseau + FreeRADIUS pour les deux controleurs
#   wget https://raw.githubusercontent.com/cemah2/RoadToCCIE/main/tome-2-ccnp/2.34-sans-fil-9800/configs/solution/LNX1/preparation-lnx1.sh
#   bash preparation-lnx1.sh
set -euo pipefail

echo "== 1. Reseau =="
sudo nmcli con delete LAB-ens3 >/dev/null 2>&1 || true
sudo nmcli con add type ethernet ifname ens3 con-name LAB-ens3 \
     ipv4.method manual ipv4.addresses 10.1.30.20/24 \
     ipv4.routes "10.0.0.0/8 10.1.30.254" \
     ipv6.method ignore connection.autoconnect-priority 10 >/dev/null
sudo nmcli con up LAB-ens3 >/dev/null

echo "== 2. FreeRADIUS =="
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq freeradius freeradius-utils
CONF=/etc/freeradius/3.0
if ! sudo grep -q netcorp-wlc "$CONF/clients.conf"; then
  sudo tee -a "$CONF/clients.conf" >/dev/null <<'CLIENTS'

# Lab 2.34 : les deux controleurs emettent depuis leur VLAN 99
client netcorp-wlc-lyon {
	ipaddr = 10.1.99.0/24
	secret = "Radius!2026"
	shortname = wlc1
}
client netcorp-wlc-paris {
	ipaddr = 10.2.99.0/24
	secret = "Radius!2026"
	shortname = wlc2
}
CLIENTS
fi
if ! sudo grep -q '^diane' "$CONF/mods-config/files/authorize"; then
  tmp=$(mktemp)
  cat > "$tmp" <<'USERS'
# Lab 2.34 : alice reste dans le VLAN du profil (20) ; diane (direction) recoit le VLAN 21
alice   Cleartext-Password := "Alice!Wifi"

diane   Cleartext-Password := "Diane!Wifi"
        Tunnel-Type = VLAN,
        Tunnel-Medium-Type = IEEE-802,
        Tunnel-Private-Group-Id = "21"

USERS
  sudo cat "$CONF/mods-config/files/authorize" >> "$tmp"
  sudo install -m 640 -o freerad -g freerad "$tmp" "$CONF/mods-config/files/authorize"
  rm -f "$tmp"
fi
sudo freeradius -XC | tail -1
sudo systemctl restart freeradius
radtest diane 'Diane!Wifi' 127.0.0.1 0 testing123
