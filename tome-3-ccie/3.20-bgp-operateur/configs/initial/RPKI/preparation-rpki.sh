#!/usr/bin/env bash
# Lab 3.20 - preparation de RPKI (Ubuntu Server 24.04) : reseau, StayRTR, VRP du lab
#   1re interface (e0) : TransitNet, 172.30.1.10/24 (P2 en .1)
#   2e interface (e1)  : Cloud0, en DHCP, pour telecharger StayRTR
#   A lancer depuis le dossier qui contient vrp.json.
set -euo pipefail
mapfile -t IFS_LIST < <(ip -br link | awk '$1 != "lo" {print $1}')
LAN="${IFS_LIST[0]}"; WAN="${IFS_LIST[1]}"

echo "== 1. Reseau =="
sudo tee /etc/netplan/60-rpki.yaml >/dev/null <<NETPLAN
network:
  version: 2
  ethernets:
    $LAN:
      dhcp4: false
      addresses: [172.30.1.10/24]
      routes:
        - to: 172.16.0.0/12
          via: 172.30.1.1
    $WAN:
      dhcp4: true
NETPLAN
sudo chmod 600 /etc/netplan/60-rpki.yaml
sudo netplan apply
sudo hostnamectl set-hostname rpki

echo "== 2. StayRTR (serveur RTR, RFC 8210) =="
sudo apt-get update -q
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q golang-go
GOBIN=/usr/local/bin sudo -E go install github.com/bgp/stayrtr/cmd/stayrtr@latest
sudo install -d /etc/stayrtr
sudo install -m 0644 vrp.json /etc/stayrtr/vrp.json

echo "== 3. Service RTR sur le port 3323, a partir du fichier local (sans signature) =="
sudo systemctl stop stayrtr-lab 2>/dev/null || true
sudo systemd-run --unit=stayrtr-lab /usr/local/bin/stayrtr -bind :3323 \
     -cache /etc/stayrtr/vrp.json -checktime=false -verify=false -refresh 60
sleep 2
sudo ss -ltnp | grep ':3323 '
