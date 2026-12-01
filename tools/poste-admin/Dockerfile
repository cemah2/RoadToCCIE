# Poste d'administration RoadToCCIE : tout l'outillage des labs dans un conteneur.
#   docker build -t roadtoccie/poste-admin tools/poste-admin
#   docker run -it --rm --network host -v "$PWD:/workbook" roadtoccie/poste-admin
# --network host : pour joindre les consoles Telnet d'EVE et les adresses de management des labs
# depuis la machine qui a accès au réseau du lab (le serveur EVE lui-même, ou un poste sur le même réseau).
FROM python:3.12-slim

LABEL org.opencontainers.image.title="RoadToCCIE poste d'administration" \
      org.opencontainers.image.description="Netmiko, NAPALM, pyATS, Ansible, pynetbox, ncclient, outils réseau"

ENV DEBIAN_FRONTEND=noninteractive PIP_NO_CACHE_DIR=1 PYTHONDONTWRITEBYTECODE=1 \
    ANSIBLE_HOST_KEY_CHECKING=False LANG=C.UTF-8

RUN apt-get update && apt-get install -y --no-install-recommends \
        openssh-client telnet iputils-ping traceroute mtr-tiny tcpdump nmap dnsutils curl jq git \
        iproute2 net-tools snmp sshpass vim-tiny less ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt \
    && ansible-galaxy collection install cisco.ios cisco.nxos cisco.iosxr fortinet.fortios netbox.netbox ansible.netcommon

# Clients SSH des équipements de lab : algorithmes anciens tolérés (IOL, images de lab), jamais en production.
RUN mkdir -p /root/.ssh && printf 'Host *\n  StrictHostKeyChecking no\n  UserKnownHostsFile /dev/null\n  LogLevel ERROR\n  KexAlgorithms +diffie-hellman-group14-sha1,diffie-hellman-group-exchange-sha1\n  HostKeyAlgorithms +ssh-rsa\n  PubkeyAcceptedAlgorithms +ssh-rsa\n  Ciphers +aes128-cbc,aes256-cbc\n' > /root/.ssh/config \
    && chmod 600 /root/.ssh/config

WORKDIR /workbook
CMD ["/bin/bash"]
