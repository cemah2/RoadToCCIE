#!/usr/bin/env bash
# Lab 3.04 - preparation de SRV-EXT (Ubuntu Server 24.04) : adresse, pages de test, serveur HTTP
#   A lancer sur SRV-EXT apres l'avoir connecte (identifiants de l'image EVE).
set -euo pipefail
IFACE="$(ip -br link | awk '$1 != "lo" {print $1; exit}')"

echo "== 1. Reseau (netplan) sur $IFACE =="
sudo tee /etc/netplan/60-lab.yaml >/dev/null <<NETPLAN
network:
  version: 2
  ethernets:
    $IFACE:
      dhcp4: false
      addresses: [192.0.2.80/24]
      routes:
        - to: default
          via: 192.0.2.1
      nameservers:
        addresses: [1.1.1.1]
NETPLAN
sudo chmod 600 /etc/netplan/60-lab.yaml
sudo netplan apply
ip -br addr show "$IFACE"

echo "== 2. Pages de test =="
sudo mkdir -p /srv/web/interdit
echo "<h1>SRV-EXT : page publique</h1>" | sudo tee /srv/web/index.html >/dev/null
echo "<h1>Page interdite par le filtrage d'URL de NetCorp</h1>" | sudo tee /srv/web/interdit/page.html >/dev/null
# Fichier de test antivirus EICAR, telecharge depuis le site officiel (inoffensif, reconnu par tous les antivirus)
if sudo curl -fsSL -o /srv/web/eicar.com.txt https://secure.eicar.org/eicar.com.txt; then
    echo "Fichier EICAR telecharge."
else
    echo "Telechargement EICAR impossible : copie le fichier de test depuis https://www.eicar.org dans /srv/web/eicar.com.txt"
fi

echo "== 3. Serveur HTTP sur le port 80 =="
sudo systemctl stop web-lab 2>/dev/null || true
sudo systemd-run --unit=web-lab python3 -m http.server 80 --directory /srv/web
sleep 1
curl -s http://127.0.0.1/ | head -1
