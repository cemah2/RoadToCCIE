#!/usr/bin/env bash
# Lab 3.23 (repris du lab 3.22) - preparation de la plateforme AUTO (Ubuntu Server 24.04) : reseau, Docker, NetBox, Python
#   1re interface (e0) : administration 10.0.99.20/24 (R1 en .254)
#   2e interface (e1)  : Cloud0, en DHCP (images Docker, paquets)
#   Duree : 10 a 20 minutes selon la connexion. Lancer en utilisateur normal (sudo demande).
set -euo pipefail
mapfile -t IFS_LIST < <(ip -br link | awk '$1 != "lo" {print $1}')
LAN="${IFS_LIST[0]}"; WAN="${IFS_LIST[1]}"

echo "== 1. Reseau : $LAN (administration) et $WAN (Cloud0) =="
sudo tee /etc/netplan/60-auto.yaml >/dev/null <<NETPLAN
network:
  version: 2
  ethernets:
    $LAN:
      dhcp4: false
      addresses: [10.0.99.20/24]
      routes:
        - to: 10.0.0.0/8
          via: 10.0.99.254
    $WAN:
      dhcp4: true
NETPLAN
sudo chmod 600 /etc/netplan/60-auto.yaml
sudo netplan apply
sudo hostnamectl set-hostname auto

echo "== 2. Docker et outils =="
sudo apt-get update -q
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q docker.io docker-compose-v2 git python3-venv jq
sudo usermod -aG docker "$USER"

echo "== 3. NetBox (netbox-docker), publie sur le port 8000 =="
cd "$HOME"
[ -d netbox-docker ] || git clone -b release --depth 1 https://github.com/netbox-community/netbox-docker.git
cd netbox-docker
cat > docker-compose.override.yml <<'OVERRIDE'
services:
  netbox:
    ports:
      - "8000:8080"
OVERRIDE
sudo docker compose pull -q
sudo docker compose up -d
echo "Attente du demarrage de NetBox (migrations de la base au premier lancement)..."
until curl -fs -o /dev/null http://127.0.0.1:8000/login/; do sleep 10; done

echo "== 4. Environnement Python (pynetbox, Netmiko, TextFSM) =="
python3 -m venv "$HOME/venv"
"$HOME/venv/bin/pip" install -q --upgrade pip
"$HOME/venv/bin/pip" install -q pynetbox netmiko ntc-templates pyyaml ansible-core paramiko ansible-pylibssh netaddr
"$HOME/venv/bin/ansible-galaxy" collection install cisco.ios ansible.netcommon netbox.netbox

cat <<FIN

NetBox repond sur le port 8000 : http://10.0.99.20:8000 depuis le lab, ou http://<adresse DHCP de $WAN>:8000
depuis ton PC si Cloud0 est relie a ton reseau (adresse : ip -br addr show $WAN).
Cree le compte administrateur :
  cd ~/netbox-docker && sudo docker compose exec netbox /opt/netbox/netbox/manage.py createsuperuser
Puis reconnecte-toi (groupe docker) et active l'environnement Python : source ~/venv/bin/activate
FIN
