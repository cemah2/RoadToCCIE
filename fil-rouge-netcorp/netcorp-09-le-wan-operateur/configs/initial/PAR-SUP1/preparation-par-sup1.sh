#!/usr/bin/env bash
# NetCorp 08 - preparation de PAR-SUP1 (Ubuntu Server 24.04) : reseau et paquets
#   1re interface (e0) : VLAN 100 SUPERVISION du datacenter, 10.2.100.10/24
#   2e interface (e1)  : Cloud0, en DHCP, seulement pour installer les paquets
set -euo pipefail
mapfile -t IFS_LIST < <(ip -br link | awk '$1 != "lo" {print $1}')
LAN="${IFS_LIST[0]}"; WAN="${IFS_LIST[1]}"

echo "== 1. Reseau : $LAN (datacenter) et $WAN (Cloud0) =="
sudo tee /etc/netplan/60-netcorp.yaml >/dev/null <<NETPLAN
network:
  version: 2
  ethernets:
    $LAN:
      dhcp4: false
      addresses: [10.2.100.10/24]
      routes:
        - to: 10.0.0.0/8
          via: 10.2.100.254
        - to: 192.0.2.0/24
          via: 10.2.100.254
    $WAN:
      dhcp4: true
NETPLAN
sudo chmod 600 /etc/netplan/60-netcorp.yaml
sudo netplan apply
sudo hostnamectl set-hostname par-sup1
ip -br addr

echo "== 2. Paquets : client SNMP (snmpwalk), rsyslog deja present =="
sudo apt-get update -q
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q snmp
sudo install -d -o syslog -g adm -m 0750 /var/log/reseau
echo "Pret. La reception des journaux reste a configurer (exigence C1)."
