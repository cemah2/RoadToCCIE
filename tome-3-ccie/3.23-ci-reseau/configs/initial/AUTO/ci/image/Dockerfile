# Lab 3.23 - image des taches d'integration continue : Ansible, Batfish (client), pyATS, outils de controle
FROM python:3.12-slim
RUN apt-get update \
 && apt-get install -y --no-install-recommends git openssh-client iputils-ping \
 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
 && ansible-galaxy collection install -p /usr/share/ansible/collections cisco.ios ansible.netcommon ansible.utils netbox.netbox
