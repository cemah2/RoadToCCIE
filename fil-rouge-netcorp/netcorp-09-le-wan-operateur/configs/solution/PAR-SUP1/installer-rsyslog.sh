#!/usr/bin/env bash
# NetCorp 08 - PAR-SUP1 : installation de la reception des journaux (a lancer depuis ce dossier)
set -euo pipefail
sudo install -m 0644 30-reseau-netcorp.conf /etc/rsyslog.d/30-reseau-netcorp.conf
sudo rsyslogd -N1
sudo systemctl restart rsyslog
sudo ss -lunp | grep ':514 '
