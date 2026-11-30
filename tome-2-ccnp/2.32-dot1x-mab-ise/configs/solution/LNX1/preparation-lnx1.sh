#!/usr/bin/env bash
# Lab 2.32 (identique au lab 2.31) - preparation de LNX1 (Lubuntu 20.04) : poste d'administration et services
# indispensables a ISE (DNS direct et inverse, NTP), plus un depot SFTP pour les sauvegardes.
#   ens3 : VLAN 99 de gestion 10.0.99.20/24
#   ens4 : Internet (DHCP, Cloud0)
#   wget https://raw.githubusercontent.com/cemah2/RoadToCCIE/main/tome-2-ccnp/2.32-dot1x-mab-ise/configs/solution/LNX1/preparation-lnx1.sh
#   bash preparation-lnx1.sh
set -euo pipefail

echo "== 1. Reseau =="
sudo nmcli con delete LAB-ens3 >/dev/null 2>&1 || true
sudo nmcli con add type ethernet ifname ens3 con-name LAB-ens3 \
     ipv4.method manual ipv4.addresses 10.0.99.20/24 \
     ipv4.routes "10.0.0.0/8 10.0.99.1" \
     ipv6.method ignore connection.autoconnect-priority 10 >/dev/null
sudo nmcli con up LAB-ens3 >/dev/null

echo "== 2. Paquets =="
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq dnsmasq chrony openssh-server dnsutils

echo "== 3. DNS (dnsmasq) : zone netcorp.lab, enregistrements directs et inverses =="
sudo tee /etc/dnsmasq.d/netcorp.conf >/dev/null <<'CONF'
# Lab 2.31 - DNS du lab (ne repond que sur le reseau de gestion)
interface=ens3
bind-interfaces
listen-address=10.0.99.20
no-resolv
domain=netcorp.lab
local=/netcorp.lab/
# host-record cree l'enregistrement A et l'enregistrement PTR
host-record=lnx1.netcorp.lab,10.0.99.20
host-record=ise1.netcorp.lab,10.0.99.30
host-record=r1.netcorp.lab,10.0.99.1
host-record=sw1.netcorp.lab,10.0.99.11
CONF
sudo systemctl restart dnsmasq

echo "== 4. NTP (chrony) : sert l'heure au reseau de gestion =="
if ! grep -q "Lab 2.31" /etc/chrony/chrony.conf; then
  printf '\n# Lab 2.31\nallow 10.0.99.0/24\nlocal stratum 8\n' | sudo tee -a /etc/chrony/chrony.conf >/dev/null
fi
sudo systemctl restart chrony

echo "== 5. Depot SFTP pour les sauvegardes d'ISE =="
if ! id sauvegarde >/dev/null 2>&1; then
  sudo useradd -m -s /bin/bash sauvegarde
  echo 'sauvegarde:Sauvegarde!2026' | sudo chpasswd
fi
sudo -u sauvegarde mkdir -p /home/sauvegarde/ise

echo "== Verifications =="
dig +short @10.0.99.20 ise1.netcorp.lab
dig +short @10.0.99.20 -x 10.0.99.30
chronyc tracking | head -3
