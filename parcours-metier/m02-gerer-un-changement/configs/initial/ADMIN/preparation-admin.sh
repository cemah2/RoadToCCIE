#!/usr/bin/env bash
# Parcours Metier M.02 a M.04 - preparation du poste ADMIN (Ubuntu Server 24.04) : reseau, outils, Python, Syslog
#   1re interface (e0) : VLAN 99 ADMINISTRATION, 10.10.99.10/24 (passerelle du reseau : SW-COEUR, 10.10.99.1)
#   2e interface (e1)  : Cloud0, en DHCP (paquets, route par defaut)
#   Duree : quelques minutes. Lancer en utilisateur normal (sudo demande).
#   Le meme script sert aux modules M.02, M.03 et M.04 (NetBox n'est installe qu'en M.01).
set -euo pipefail
mapfile -t IFS_LIST < <(ip -br link | awk '$1 != "lo" {print $1}')
LAN="${IFS_LIST[0]}"; WAN="${IFS_LIST[1]}"

echo "== 1. Reseau : $LAN (administration) et $WAN (Cloud0) =="
sudo tee /etc/netplan/60-admin.yaml >/dev/null <<NETPLAN
network:
  version: 2
  ethernets:
    $LAN:
      dhcp4: false
      addresses: [10.10.99.10/24]
      routes:
        - to: 10.0.0.0/8
          via: 10.10.99.1
    $WAN:
      dhcp4: true
NETPLAN
sudo chmod 600 /etc/netplan/60-admin.yaml
sudo netplan apply
sudo hostnamectl set-hostname admin

echo "== 2. Outils =="
sudo apt-get update -q
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q git python3-venv jq telnet nmap rsyslog

echo "== 3. Serveur Syslog : reception UDP 514, un fichier par equipement dans /var/log/reseau/ =="
sudo tee /etc/rsyslog.d/30-reseau.conf >/dev/null <<'RSYSLOG'
module(load="imudp")
input(type="imudp" port="514" ruleset="reseau")
template(name="ParEquipement" type="string" string="/var/log/reseau/%FROMHOST-IP%.log")
ruleset(name="reseau") {
  action(type="omfile" dynaFile="ParEquipement")
}
RSYSLOG
sudo mkdir -p /var/log/reseau
sudo chown syslog:adm /var/log/reseau 2>/dev/null || true
sudo systemctl restart rsyslog

echo "== 4. Environnement Python (Netmiko, PyYAML) =="
python3 -m venv "$HOME/venv"
"$HOME/venv/bin/pip" install -q --upgrade pip
"$HOME/venv/bin/pip" install -q netmiko pyyaml

cat <<FIN

Poste ADMIN pret. Test : ping 10.10.99.1 puis telnet 10.10.99.1
Environnement Python : source ~/venv/bin/activate
Journaux recus des equipements (a partir du module M.04) : /var/log/reseau/<adresse>.log
FIN
