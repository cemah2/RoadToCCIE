#!/usr/bin/env bash
# Lab 0.04 - commandes de la solution, a executer sur LNX1 (Lubuntu)
# Adapter le nom de la connexion et de l'interface (nmcli con show / ip -br link)

# Tache 2 : adresse persistante
sudo nmcli con mod "Wired connection 1" ipv4.method manual \
     ipv4.addresses 192.168.10.10/24 ipv4.gateway 192.168.10.254
sudo nmcli con up "Wired connection 1"

# Tache 8 : noms locaux
echo "192.168.10.254 r1 r1.lab.local" | sudo tee -a /etc/hosts
echo "10.255.0.2     r2 r2.lab.local" | sudo tee -a /etc/hosts

# Tache 9 : verification rapide de joignabilite
for ip in 192.168.10.254 10.1.2.1 10.1.2.2 10.255.0.2; do
  if ping -c1 -W1 "$ip" >/dev/null; then echo "$ip OK"; else echo "$ip KO"; fi
done

# Tache 10 : le port SSH de R1 est-il ouvert ?
python3 - <<'PY'
import socket
for host in ("192.168.10.254", "10.255.0.2"):
    s = socket.socket(); s.settimeout(2)
    try:
        s.connect((host, 22)); print(host, "port 22 ouvert")
    except OSError as e:
        print(host, "port 22 ferme ou filtre :", e)
    finally:
        s.close()
PY
