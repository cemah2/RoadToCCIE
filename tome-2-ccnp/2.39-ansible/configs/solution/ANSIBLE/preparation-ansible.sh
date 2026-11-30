#!/usr/bin/env bash
# Lab 2.39 - preparation du controleur ANSIBLE (Ubuntu Server 24.04) : reseau + Ansible
#   ens3 : administration 10.0.99.20/24 ; ens4 : Internet (DHCP)
#   wget https://raw.githubusercontent.com/cemah2/RoadToCCIE/main/tome-2-ccnp/2.39-ansible/configs/solution/ANSIBLE/preparation-ansible.sh
#   bash preparation-ansible.sh
set -euo pipefail

echo "== 1. Reseau (netplan) =="
sudo tee /etc/netplan/60-lab.yaml >/dev/null <<'NETPLAN'
network:
  version: 2
  ethernets:
    ens3:
      dhcp4: false
      addresses: [10.0.99.20/24]
      routes:
        - to: 10.0.0.0/8
          via: 10.0.99.254
    ens4:
      dhcp4: true
NETPLAN
sudo chmod 600 /etc/netplan/60-lab.yaml
sudo netplan apply
ip -br addr

echo "== 2. Ansible et collections =="
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ansible python3-paramiko git
ansible --version | head -1
ansible-galaxy collection list 2>/dev/null | grep -E "cisco.ios|ansible.netcommon" || \
  ansible-galaxy collection install cisco.ios ansible.netcommon
