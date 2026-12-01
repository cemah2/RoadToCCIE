#!/usr/bin/env bash
# Lab 3.26 - preparation de AUTO (Ubuntu Server 24.04) : reseau, Docker, LibreNMS, Mailpit
#   LibreNMS : projet officiel librenms/docker (exemple "compose" : base, cache, interface,
#   ordonnanceur, reception Syslog et interruptions SNMP) ; Mailpit recoit les courriels d'alerte.
set -euo pipefail
mapfile -t IFS_LIST < <(ip -br link | awk '$1 != "lo" {print $1}')
LAN="${IFS_LIST[0]}"; WAN="${IFS_LIST[1]}"

echo "== 1. Reseau =="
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

echo "== 2. Docker et outils SNMP =="
sudo apt-get update -q
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q docker.io docker-compose-v2 git snmp
sudo systemctl disable --now rsyslog 2>/dev/null || true   # libere le port 514 pour LibreNMS

echo "== 3. LibreNMS (exemple compose du projet librenms/docker) =="
cd "$HOME"
[ -d librenms-docker ] || git clone --depth 1 https://github.com/librenms/docker.git librenms-docker
cd librenms-docker/examples/compose
sed -i 's/^TZ=.*/TZ=Europe\/Paris/' .env
sudo docker compose up -d
echo "Attente de l'interface (premiere installation de la base : plusieurs minutes)..."
until curl -fs -o /dev/null http://127.0.0.1:8000/login; do sleep 10; done

echo "== 4. Mailpit (recoit les courriels d'alerte, interface sur le port 8025) =="
sudo docker run -d --name mailpit --restart unless-stopped -p 1025:1025 -p 8025:8025 axllent/mailpit

cat <<FIN

LibreNMS : http://10.0.99.20:8000 ; Mailpit : http://10.0.99.20:8025 (ou par l'adresse Cloud0 de AUTO).
Cree le compte administrateur :
  cd ~/librenms-docker/examples/compose && sudo docker compose exec --user librenms librenms lnms user:add -r admin -p 'NetCorp!2026' admin
FIN
