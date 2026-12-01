#!/usr/bin/env bash
# Lab 3.11 - signature d'une demande de certificat (CSR) par l'autorite de l'entreprise
#   Usage, dans le shell de VMANAGE : bash signer.sh vbond.csr   ->  vbond.crt
set -euo pipefail
cd ~
CSR="$1"
CRT="${CSR%.csr}.crt"
openssl x509 -req -in "$CSR" -CA ROOTCA.pem -CAkey ROOTCA.key -CAcreateserial \
    -out "$CRT" -days 1000 -sha256
openssl x509 -in "$CRT" -noout -subject -issuer -enddate
echo "== Certificat a installer (Configuration > Certificates > Install Certificate) =="
cat "$CRT"
