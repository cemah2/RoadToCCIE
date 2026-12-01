#!/usr/bin/env bash
# Lab 3.11 - autorite de certification de l'entreprise, creee dans le shell de VMANAGE
#   VMANAGE# vshell
#   vmanage:~$ bash creer-ca.sh          (fichier copie-colle avec 'cat > creer-ca.sh')
set -euo pipefail
cd ~
if [ ! -f ROOTCA.key ]; then
  openssl genrsa -out ROOTCA.key 2048
  openssl req -x509 -new -nodes -key ROOTCA.key -sha256 -days 3650 \
      -subj "/C=FR/ST=Rhone/L=Lyon/O=NETCORP-SDWAN/CN=ca.netcorp.lab" -out ROOTCA.pem
fi
openssl x509 -in ROOTCA.pem -noout -subject -enddate
echo "== Certificat racine a coller dans Administration > Settings > Controller Certificate Authorization =="
cat ROOTCA.pem
