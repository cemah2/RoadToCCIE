#!/usr/bin/env bash
# Lab 1.21 - masque les informations sensibles d'une configuration Cisco avant de la partager
# (avec une IA, un forum, un fournisseur). Usage : ./anonymiser.sh config.txt > config-anonyme.txt
# Ce script reduit le risque, il ne le supprime pas : relis toujours le resultat.
set -euo pipefail
sed -E \
  -e 's/(secret|password)( [0-9])? .*/\1 <MASQUE>/' \
  -e 's/(snmp-server community) [^ ]+/\1 <MASQUE>/' \
  -e 's/(snmp-server user [^ ]+ [^ ]+ v3 auth [a-z0-9]+) [^ ]+ (priv [a-z0-9]+( [0-9]+)?) [^ ]+/\1 <MASQUE> \2 <MASQUE>/' \
  -e 's/(key( [0-9])?|key-string|pre-shared-key( [0-9])?) .*/\1 <MASQUE>/' \
  -e 's/(scp|ftp|tftp|https?):\/\/[^@ ]+@/\1:\/\/<MASQUE>@/' \
  -e 's/^(hostname) .*/\1 <EQUIPEMENT>/' \
  "$@"
