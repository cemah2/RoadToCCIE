#!/usr/bin/env bash
# Lab 2.32 - LNX2 (Lubuntu) : connexion filaire 802.1X en PEAP-MSCHAPv2 avec NetworkManager
# Le certificat d'ISE n'est pas verifie ici (certificat auto-signe du lab) : en production,
# on fournit le certificat de l'autorite (802-1x.ca-cert) pour ne pas parler a un faux serveur.
set -euo pipefail
sudo nmcli con delete LAB-8021X >/dev/null 2>&1 || true
sudo nmcli con add type ethernet ifname ens3 con-name LAB-8021X \
     802-1x.eap peap 802-1x.phase2-auth mschapv2 \
     802-1x.identity claire 802-1x.password 'Claire!2026' \
     ipv4.method auto ipv6.method ignore connection.autoconnect-priority 10 >/dev/null
sudo nmcli con up LAB-8021X
ip -br addr show ens3
