# Fiche · Outils : EVE-NG, Wireshark, Linux, Docker, bind9

> Retour à [l'index des fiches](README.md).

## EVE-NG en cinq réflexes

- Importer un lab : *Import* du `.zip` ; les configurations de base sont incluses dans le `.unl` (`configs/initial/` du dépôt). Démarrer tout avec *Start all nodes* ; console par telnet (`telnet <EVE> <port>`), ou wrapper local.
- Sauvegarder : `write memory` sur chaque nœud **puis** *More actions → Export all CFGs* ; sans les deux, un *Wipe* ou un redémarrage perd le travail. *Set nodes startup-cfg to exported* pour redémarrer sur l'état sauvé.
- Réseau de management : nœud *Network* de type `Management(Cloud0)` relié au pont de l'hôte EVE ; adresse dans le même sous-réseau que l'interface de EVE (le workbook utilise `ADMIN` et des adresses `10.10.99.x` ou `192.168.x.x` selon le lab).
- Captures : clic droit sur un lien → *Capture* (ouvre Wireshark via le plugin/ssh) ou `tcpdump -i vunl0_X_Y -w fichier.pcap` sur l'hôte EVE.
- Problèmes classiques : image IOL qui boucle (licence, `iourc`), QEMU sans KVM (vérifier la virtualisation imbriquée sur Proxmox), nœud qui ne démarre pas (RAM), console figée (`Ctrl+]` puis `quit`), lab verrouillé (*Unlock*). Voir [installation-eve.md](../installation-eve.md) §6.

## Wireshark

- **Filtre de capture** (BPF, avant) : `host 10.1.1.1`, `port 53`, `not arp`. **Filtre d'affichage** (après) : `ip.addr==10.1.1.1 && tcp.port==443`, `ospf`, `bgp.type==2`, `eigrp.opcode==5`, `stp`, `dhcp`, `icmpv6.type==134`, `vlan.id==10`, `gre`, `esp`, `isakmp`, `vxlan`, `mpls`, `wlan.fc.type_subtype==8` (beacon).
- Lire : *Follow TCP stream*, *Statistics → Conversations / Protocol Hierarchy / I-O Graph*, *Expert Info* (retransmissions, RST, *dup ack*), *Edit → Preferences → Protocols* (décoder un port non standard : *Decode As*).
- Ce qu'on cherche souvent : poignée de main TCP (SYN, SYN/ACK, ACK), Hello OSPF (masque, zone, timers, options), *Capabilities* BGP dans l'OPEN, DORA DHCP, requête/réponse DNS, RA/RS, 4-way handshake WPA2 (EAPOL), étiquette 802.1Q, TTL décrémenté.
- En ligne de commande : `tshark -r f.pcap -Y "ospf" -T fields -e ip.src -e ospf.msg`, `capinfos`, `editcap`, `mergecap`.

## Linux pour le réseau

```
ip addr | ip -br addr | ip link set eth1 up
ip route | ip route add 10.0.0.0/8 via 192.168.1.1 | ip -6 route
ip neigh | arp -n
ss -tulpn | ss -tn state established
ping -c 3 -I eth1 10.1.1.1 | ping -M do -s 1472 10.1.1.1   (MTU)
traceroute -n / mtr -n 8.8.8.8 | tracepath
dig @10.10.99.53 www.netcorp.lab A +short | dig -x 10.10.30.10 | nslookup
curl -vk https://10.10.30.10 | nc -vz 10.10.30.10 443 | nmap -sT -p 22,443 10.10.30.0/24
tcpdump -ni eth0 'port 67 or port 68' -vv | tcpdump -ni eth0 -w cap.pcap
iperf3 -s / iperf3 -c 10.1.1.1 -P 4 -t 20
sudo sysctl -w net.ipv4.ip_forward=1 | nft list ruleset | iptables -t nat -L -n -v
nmcli / netplan apply / /etc/network/interfaces   (persistance)
journalctl -u named -f | systemctl status chrony | chronyc sources
```

- VLAN sur Linux : `ip link add link eth0 name eth0.10 type vlan id 10` ; pont : `ip link add br0 type bridge` ; espaces de noms (`ip netns`) pour simuler plusieurs hôtes.
- Serveurs utiles en lab : `dnsmasq` (DHCP/DNS rapide), `bind9` (DNS complet), `chrony` (NTP), `rsyslog`/`syslog-ng`, `freeradius`, `tac_plus`, `snmpd`, `tftpd-hpa`/`atftpd`, `openssh-server` (SCP), `nginx` (web de test).

## Docker

- Image vs conteneur ; `docker run -d --name web -p 8080:80 nginx` ; `docker exec -it web sh` ; `docker logs -f` ; `docker compose up -d` pour plusieurs services (NetBox, Grafana, LibreNMS, ISE n'est pas un conteneur).
- Réseaux : `bridge` (NAT par défaut, `-p` pour exposer), `host` (pile de l'hôte), `macvlan` (le conteneur a sa propre MAC/IP sur le LAN : pratique pour un serveur RADIUS/DHCP vu du lab), `none`. `docker network inspect bridge`.
- Volumes pour la persistance (`-v ./data:/var/lib/...`) ; secrets via variables d'environnement ou fichiers montés, jamais dans l'image.
- Le [poste d'administration](../../tools/poste-admin/) du workbook est un conteneur : Netmiko, pyATS, Ansible, pynetbox et les scripts prêts à l'emploi.

## bind9 en bref

- Fichiers : `named.conf.options` (écoute, récursion, *forwarders*, ACL), `named.conf.local` (zones), fichiers de zone (SOA avec **serial** à incrémenter, NS, A/AAAA/CNAME/MX/PTR), zone inverse `30.10.10.in-addr.arpa`.
- Vérifier : `named-checkconf`, `named-checkzone netcorp.lab db.netcorp.lab`, `rndc reload`, `rndc status`, `dig @127.0.0.1 … +norecurse`, journaux `journalctl -u named`.
- Pièges : récursion ouverte sur Internet, serial non incrémenté (secondaires jamais à jour), CNAME à l'apex, oubli du point final dans les FQDN des fichiers de zone, PTR manquants.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [0.01 · Prise en main d'EVE-NG et réseau de management](../../tome-0-fondations/0.01-prise-en-main-eve/)
- [0.02 · La CLI Cisco IOS-XE](../../tome-0-fondations/0.02-cli-ios-xe/)
- [0.03 · Analyser le trafic avec Wireshark](../../tome-0-fondations/0.03-wireshark/)
- [0.04 · Linux pour l'ingénieur réseau](../../tome-0-fondations/0.04-linux-reseau/)
- [1.07 · Services IP : DHCP et relais, DNS, NTP, Syslog](../../tome-1-ccna/1.07-services-ip/)
- [1.10 · Accès sécurisé : SSH, AAA local et RADIUS](../../tome-1-ccna/1.10-aaa-radius/)
- [1.15 · Un vrai serveur DNS : bind9](../../tome-1-ccna/1.15-dns-bind9/)
- [1.19 · Virtualisation et conteneurs : VM, Docker et réseaux virtuels](../../tome-1-ccna/1.19-virtualisation/)
- [2.01 · Trunks et VTP : DTP, VTPv3 et VLAN étendus](../../tome-2-ccnp/2.01-trunks-vtp/)
- [2.09 · EIGRP classique puis nommé : DUAL, partage inégal, stub et résumés](../../tome-2-ccnp/2.09-eigrp/)
- [2.17 · BGP : réflecteurs de routes et MP-BGP IPv6](../../tome-2-ccnp/2.17-bgp-rr-ipv6/)
- [2.19 · IPv6 avancé : délégation de préfixe, options DHCPv6 et tunnel 6in4](../../tome-2-ccnp/2.19-ipv6-avance/)
- [2.28 · AAA avancé : TACACS+ et RADIUS avec des serveurs Linux](../../tome-2-ccnp/2.28-aaa-tacacs-radius/)
- [2.36 · Virtualisation du réseau : LISP et VXLAN](../../tome-2-ccnp/2.36-lisp-vxlan/)
- [2.38 · NETCONF, RESTCONF et YANG](../../tome-2-ccnp/2.38-netconf-restconf-yang/)
- [2.39 · Ansible pour le réseau : inventaire, coffre-fort, modules de ressources et idempotence](../../tome-2-ccnp/2.39-ansible/)
- [2.40 · Automatisation embarquée : EEM, Guest Shell et télémétrie](../../tome-2-ccnp/2.40-eem-guestshell-telemetrie/)
- [3.05 · Interopérabilité : IPsec et BGP entre Cisco, FortiGate et VyOS](../../tome-3-ccie/3.05-interop-ipsec-bgp/)
- [3.12 · SD-WAN Cisco : raccordement des WAN Edges (Catalyst 8000V)](../../tome-3-ccie/3.12-sdwan-wan-edges/)
- [3.17 · L3VPN avancé : hub and spoke, extranet et Internet en VRF](../../tome-3-ccie/3.17-l3vpn-avance/)
- [3.20 · BGP opérateur : réflecteurs hiérarchiques, communautés et RPKI](../../tome-3-ccie/3.20-bgp-operateur/)
- [3.21 · NetBox, source de vérité du réseau](../../tome-3-ccie/3.21-netbox-source-de-verite/)
- [3.25 · Programmabilité à l'échelle : transactions NETCONF et RESTCONF en parallèle](../../tome-3-ccie/3.25-netconf-restconf-echelle/)
- [3.26 · Supervision : LibreNMS, SNMPv3, Syslog et alertes](../../tome-3-ccie/3.26-supervision-librenms/)
- [4.02 · EIGRP en profondeur : mode nommé, stub et leak-map, variance, résumés et filtrage par étiquette](../../tome-4-objectif-ccie/4.02-eigrp-profondeur/)
- [4.10 · Sécurité de l'infrastructure en profondeur : couche 2, plan de gestion, CoPP, iACL et uRPF](../../tome-4-objectif-ccie/4.10-securite-infrastructure/)
<!-- labgen:fiche-labs:end -->
