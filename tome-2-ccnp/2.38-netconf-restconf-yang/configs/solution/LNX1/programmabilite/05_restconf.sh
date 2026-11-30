#!/usr/bin/env bash
# Lab 2.38, taches 8 a 12 : RESTCONF avec curl (certificat auto-signe : -k)
# Utilisation : NETCORP_USER=admin NETCORP_PASS='...' bash 05_restconf.sh
set -euo pipefail
R="https://${NETCORP_ROUTEUR:-10.0.99.1}/restconf"
AUTH="${NETCORP_USER:-admin}:${NETCORP_PASS:?definir NETCORP_PASS}"
H=(-H "Accept: application/yang-data+json" -H "Content-Type: application/yang-data+json")
c() { curl -sk -u "$AUTH" "${H[@]}" -w '\n-> HTTP %{http_code}\n' "$@"; }

echo "== Racine de l'API (decouverte)"
c "$R"
echo "== Tache 8 : lire une interface (modele ietf-interfaces)"
c "$R/data/ietf-interfaces:interfaces/interface=GigabitEthernet2"
echo "== Tache 9 : la meme chose dans le modele natif Cisco"
c "$R/data/Cisco-IOS-XE-native:native/interface/GigabitEthernet=2"
echo "== Tache 10 : PATCH (modifier un seul champ)"
c -X PATCH "$R/data/ietf-interfaces:interfaces/interface=Loopback100" \
  -d '{"ietf-interfaces:interface": {"name": "Loopback100", "description": "Modifie par RESTCONF"}}'
echo "== Tache 11 : PUT (remplacer toute la ressource)"
c -X PUT "$R/data/ietf-interfaces:interfaces/interface=Loopback100" -d '{
  "ietf-interfaces:interface": {
    "name": "Loopback100",
    "description": "Cree par RESTCONF puis modifie",
    "type": "iana-if-type:softwareLoopback",
    "enabled": true,
    "ietf-ip:ipv4": {"address": [{"ip": "10.100.0.1", "netmask": "255.255.255.255"}]}
  }}'
echo "== Tache 12 : erreurs volontaires"
c "$R/data/ietf-interfaces:interfaces/interface=Loopback999"
c -X POST "$R/data/ietf-interfaces:interfaces" \
  -d '{"ietf-interfaces:interface": {"name": "Loopback100", "type": "iana-if-type:softwareLoopback"}}'
curl -sk -u "admin:mauvais" -o /dev/null -w 'Mauvais mot de passe -> HTTP %{http_code}\n' "$R/data/ietf-interfaces:interfaces"
echo "== Tache 13 : donnees operationnelles (compteurs)"
c "$R/data/Cisco-IOS-XE-interfaces-oper:interfaces/interface=GigabitEthernet2/statistics" | head -20
