#!/usr/bin/env bash
# Lab 2.26 - preparation de LNX1 (Lubuntu) : reseau + outils de capture et NetFlow
#   ens3 : port d'analyse (SPAN/RSPAN), sans adresse
#   ens4 : Internet (DHCP, Cloud0)
#   ens5 : reseau de supervision 10.0.100.20/24 (NetFlow, ERSPAN)
#   wget https://raw.githubusercontent.com/cemah2/RoadToCCIE/main/tome-2-ccnp/2.26-span-netflow/configs/solution/LNX1/preparation-lnx1.sh
#   bash preparation-lnx1.sh
set -euo pipefail

echo "== 1. Reseau =="
sudo nmcli con delete LAB-ens3 LAB-ens5 >/dev/null 2>&1 || true
sudo nmcli con add type ethernet ifname ens3 con-name LAB-ens3 \
     ipv4.method disabled ipv6.method ignore >/dev/null
sudo nmcli con add type ethernet ifname ens5 con-name LAB-ens5 \
     ipv4.method manual ipv4.addresses 10.0.100.20/24 \
     ipv4.routes "10.0.0.0/8 10.0.100.254, 203.0.113.0/30 10.0.100.254" \
     ipv6.method ignore connection.autoconnect-priority 10 >/dev/null
sudo nmcli con up LAB-ens3 >/dev/null
sudo nmcli con up LAB-ens5 >/dev/null
ip -br addr

echo "== 2. Installation des outils =="
sudo apt-get update -qq
echo "wireshark-common wireshark-common/install-setuid boolean true" | sudo debconf-set-selections
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq tcpdump tshark wireshark nfdump
# Le paquet nfdump demarre un collecteur sur le port 2055 : on l'arrete, le lab lance le sien.
sudo systemctl disable --now nfdump >/dev/null 2>&1 || true
sudo usermod -aG wireshark "$USER"
echo "Outils installes : tcpdump, tshark, Wireshark, nfcapd/nfdump."
echo "Deconnecte-toi puis reconnecte-toi pour capturer avec Wireshark sans sudo."
