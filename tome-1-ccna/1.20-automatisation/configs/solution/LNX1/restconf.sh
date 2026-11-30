#!/usr/bin/env bash
# Lab 1.20 - requetes RESTCONF vers R1 (Catalyst 8000V), a lancer une par une
R1=https://192.168.100.254/restconf
AUTH='admin:Cisco!Lab'
J='application/yang-data+json'

# Lire le nom d'hote (modele natif Cisco)
curl -sk -u "$AUTH" -H "Accept: $J" "$R1/data/Cisco-IOS-XE-native:native/hostname"

# Lire les interfaces (modele standard IETF), puis extraire noms et descriptions avec jq
curl -sk -u "$AUTH" -H "Accept: $J" "$R1/data/ietf-interfaces:interfaces" \
  | jq -r '."ietf-interfaces:interfaces".interface[] | "\(.name) : \(.description // "-")"'

# Modifier la description de GigabitEthernet2 (PATCH = fusion avec l'existant)
curl -sk -u "$AUTH" -X PATCH -H "Content-Type: $J" -H "Accept: $J" -w "HTTP %{http_code}\n" \
  "$R1/data/ietf-interfaces:interfaces/interface=GigabitEthernet2" \
  -d '{"ietf-interfaces:interface": {"name": "GigabitEthernet2", "description": "Lien vers R2 (modifie par RESTCONF)"}}'

# Lire une ressource qui n'existe pas
curl -sk -u "$AUTH" -H "Accept: $J" -w "HTTP %{http_code}\n" "$R1/data/ietf-interfaces:interfaces/interface=GigabitEthernet9"
