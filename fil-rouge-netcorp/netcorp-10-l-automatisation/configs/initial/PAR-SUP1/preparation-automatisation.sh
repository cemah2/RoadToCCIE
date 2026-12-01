#!/usr/bin/env bash
# NetCorp 10 - plateforme d'automatisation sur PAR-SUP1 (apres preparation-par-sup1.sh de NetCorp 08)
#   Docker, NetBox (port 8000), Ansible et collections, client SNMP. La pile Telegraf, InfluxDB et
#   Grafana (exigence A3) est a construire par toi (voir le lab 3.24).
set -euo pipefail

echo "== 1. Docker et outils =="
sudo apt-get update -q
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q docker.io docker-compose-v2 git python3-venv jq snmp
sudo usermod -aG docker "$USER"

echo "== 2. NetBox =="
cd "$HOME"
[ -d netbox-docker ] || git clone -b release --depth 1 https://github.com/netbox-community/netbox-docker.git
cd netbox-docker
printf 'services:\n  netbox:\n    ports:\n      - "8000:8080"\n' > docker-compose.override.yml
sudo docker compose pull -q
sudo docker compose up -d
until curl -fs -o /dev/null http://127.0.0.1:8000/login/; do sleep 10; done

echo "== 3. Python, Ansible et collections =="
python3 -m venv "$HOME/venv"
"$HOME/venv/bin/pip" install -q --upgrade pip
"$HOME/venv/bin/pip" install -q pynetbox pyyaml ansible-core paramiko ansible-pylibssh netaddr
"$HOME/venv/bin/ansible-galaxy" collection install cisco.ios ansible.netcommon ansible.utils netbox.netbox

cat <<FIN

NetBox : http://10.2.100.10:8000 (ou par l'adresse Cloud0 de PAR-SUP1). Compte administrateur :
  cd ~/netbox-docker && sudo docker compose exec netbox /opt/netbox/netbox/manage.py createsuperuser
Le rsyslog de NetCorp 08 occupe toujours le port 514 : c'est voulu (journaux centralises).
FIN
