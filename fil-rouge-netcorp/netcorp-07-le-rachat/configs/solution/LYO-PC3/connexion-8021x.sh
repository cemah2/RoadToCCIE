#!/usr/bin/env bash
# NetCorp 06 - LYO-PC3 (Lubuntu) : connexion filaire 802.1X (PEAP-MSCHAPv2) avec NetworkManager
# Usage : ./connexion-8021x.sh [utilisateur] [mot de passe]   (par defaut : claire, VLAN 20)
# Le certificat d'ISE n'est pas verifie (certificat auto-signe du lab) : en production,
# fournir le certificat de l'autorite (802-1x.ca-cert) pour ne pas parler a un faux serveur.
set -euo pipefail
UTILISATEUR="${1:-claire}"
MOTDEPASSE="${2:-Claire!2026}"
IFACE="$(ip -br link | awk '$1 != "lo" {print $1; exit}')"
sudo nmcli con delete NETCORP-8021X >/dev/null 2>&1 || true
sudo nmcli con add type ethernet ifname "$IFACE" con-name NETCORP-8021X \
     802-1x.eap peap 802-1x.phase2-auth mschapv2 \
     802-1x.identity "$UTILISATEUR" 802-1x.password "$MOTDEPASSE" \
     ipv4.method auto ipv6.method auto connection.autoconnect-priority 10 >/dev/null
sudo nmcli con up NETCORP-8021X
ip -br addr show "$IFACE"
