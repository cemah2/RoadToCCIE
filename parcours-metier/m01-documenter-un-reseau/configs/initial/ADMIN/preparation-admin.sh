#!/usr/bin/env bash
# Parcours Metier M.01 - preparation du poste ADMIN (Ubuntu Server 24.04) : reseau, Docker, NetBox, Python
#   1re interface (e0) : VLAN 99 ADMINISTRATION, 10.10.99.10/24 (passerelle du reseau : SW-COEUR, 10.10.99.1)
#   2e interface (e1)  : Cloud0, en DHCP (paquets, images Docker, route par defaut)
#   Duree : 10 a 20 minutes selon la connexion. Lancer en utilisateur normal (sudo demande).
#   Option --sans-netbox : reseau et Python seulement (une poignee de minutes).
set -euo pipefail
NETBOX=1
[ "${1:-}" = "--sans-netbox" ] && NETBOX=0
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
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q git python3-venv jq telnet nmap
if [ "$NETBOX" = 1 ]; then
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q docker.io docker-compose-v2
  sudo usermod -aG docker "$USER"
fi

echo "== 3. Environnement Python (Netmiko, pynetbox) =="
python3 -m venv "$HOME/venv"
"$HOME/venv/bin/pip" install -q --upgrade pip
"$HOME/venv/bin/pip" install -q netmiko pynetbox pyyaml

if [ "$NETBOX" = 1 ]; then
  echo "== 4. NetBox (netbox-docker), publie sur le port 8000 =="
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
fi

cat <<FIN

Poste ADMIN pret. Test : ping 10.10.99.1 puis telnet 10.10.99.1
Environnement Python : source ~/venv/bin/activate
FIN
if [ "$NETBOX" = 1 ]; then
cat <<FIN
NetBox repond sur http://<adresse DHCP de $WAN>:8000 depuis ton PC si Cloud0 est relie a ton reseau
(adresse : ip -br addr show $WAN). Cree le compte administrateur :
  cd ~/netbox-docker && sudo docker compose exec netbox /opt/netbox/netbox/manage.py createsuperuser
Puis reconnecte-toi pour que l'appartenance au groupe docker soit prise en compte.
FIN
fi
