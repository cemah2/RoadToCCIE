# Fiche · Services IP et supervision (DHCP, DNS, NTP, Syslog, SNMP, NetFlow)

> Retour à [l'index des fiches](README.md).

## L'essentiel

- **DHCP** : Discover → Offer → Request → Ack (DORA), broadcast côté client ; un routeur ne relaie pas les broadcasts sauf `ip helper-address` (il met son adresse d'interface en *giaddr*, ce qui permet au serveur de choisir le pool). Bail par défaut 1 jour ; option 150/66 pour la téléphonie, 43 pour les AP.
- **DNS** : le routeur comme client (`ip name-server`, `ip domain-lookup`) ou résolveur minimal ; un vrai serveur = bind9/unbound. Enregistrements A/AAAA/PTR/CNAME/MX/SRV/NS/SOA ; le serial de la SOA pilote les transferts.
- **NTP** : hiérarchie en strates ; `ntp server` (client), `ntp master` (source locale), `ntp peer`, authentification par clé MD5/SHA (`ntp authenticate` + `ntp trusted-key`). Sync visible au `*` dans `show ntp associations` ; compte plusieurs minutes.
- **Syslog** : niveaux 0 emergencies … 7 debugging ; `logging buffered 64000 informational`, `logging host`, `logging trap`, `logging source-interface` ; horodatage `service timestamps log datetime msec localtime show-timezone` ; `logging synchronous` sur la console.
- **SNMP** : v2c (communautés, clair), **v3** (utilisateur, auth SHA + priv AES) ; `snmp-server host` pour les traps/informs ; OID/MIB ; restreindre par ACL et vues.
- **NetFlow / IPFIX** : Flexible NetFlow = record + exporter + monitor, appliqué par interface et sens ; v9/IPFIX ; `show flow monitor … cache`.
- **SPAN / RSPAN / ERSPAN** : copie du trafic vers un port, un VLAN `remote-span`, ou un tunnel GRE ; une session = une destination.
- **Sauvegarde** : `archive` (`path`, `write-memory`, `time-period`), `copy running-config scp:`, `configure replace` pour revenir en arrière ; `show archive config differences`.
- **VRF de gestion** : chaque service doit être lié à la VRF (`logging host … vrf`, `ntp server … vrf`, `snmp-server host … vrf`, `ip ssh source-interface`, `ip tftp source-interface`).

## Commandes de référence

```
ip dhcp excluded-address 10.10.10.1 10.10.10.20
ip dhcp pool LAN
 network 10.10.10.0 255.255.255.0
 default-router 10.10.10.1
 dns-server 10.10.99.53
 lease 0 8
interface e0/1
 ip helper-address 10.10.99.67
ntp authentication-key 1 hmac-sha2-256 <secret>   ! md5 sur IOS ancien
ntp authenticate
ntp trusted-key 1
ntp server 10.10.99.123 key 1 prefer
clock timezone CET 1 0
clock summer-time CEST recurring last Sun Mar 2:00 last Sun Oct 3:00
service timestamps log datetime msec localtime show-timezone
logging buffered 64000 informational
logging host 10.10.99.50
logging trap informational
logging source-interface Loopback0
snmp-server view V-LECTURE iso included
snmp-server group G-SUPERVISION v3 priv read V-LECTURE access ACL-SNMP
snmp-server user supervision G-SUPERVISION v3 auth sha <secret> priv aes 128 <secret>
snmp-server host 10.10.99.50 version 3 priv supervision
flow record R1 / flow exporter E1 / flow monitor M1 ; interface : ip flow monitor M1 input
archive
 path scp://sauvegarde@10.10.99.60/configs/$h-$t
 write-memory
```

## Vérifier

| Commande | Bon signe |
|---|---|
| `show ip dhcp binding` / `show ip dhcp pool` / `show ip dhcp conflict` | baux attribués, pas de conflits |
| `show ip dhcp server statistics` | `BOOTREQUEST` et `DHCPDISCOVER` qui montent quand un client demande |
| `show ntp status` / `show ntp associations [detail]` | `Clock is synchronized, stratum N` ; `*` devant le serveur ; `authenticated` si clé |
| `show clock detail` | source `NTP`, fuseau juste |
| `show logging` | serveur configuré, niveau trap, compteur de messages envoyés |
| `show snmp` / `show snmp user` / `show snmp group` | compteurs d'entrée, utilisateur v3 avec les bons protocoles |
| `show flow monitor M1 cache` / `show flow exporter statistics` | flux listés, exports sans erreur |
| `show monitor session all` | source/destination SPAN |
| `show archive` | dernière sauvegarde, chemin |

## Dépanner en cinq questions

1. **Client sans adresse ?** Relais manquant sur l'interface des clients, serveur sans route de retour vers le sous-réseau, pool dont le `network` ne correspond à aucune interface/giaddr, adresses exclues, DHCP snooping sans port de confiance.
2. **NTP jamais synchronisé ?** Patience (5–10 min), joignabilité UDP 123, clé différente, `ntp master` absent sur la source, décalage initial énorme (`ntp update-calendar`, `clock set` proche).
3. **Pas de journaux sur le serveur ?** `logging trap` trop bas, source-interface/VRF, UDP 514 filtré ; teste avec `send log` ou un `shutdown` d'interface de test.
4. **SNMP timeout ?** ACL, VRF, communauté/utilisateur, niveau `priv` demandé par le collecteur vs `auth` configuré, horloge (v3 utilise un *engine time*).
5. **Horodatages faux dans les journaux ?** Pas de NTP, pas de `localtime`, fuseau non configuré : corrige avant toute corrélation d'incident.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [0.03 · Analyser le trafic avec Wireshark](../../tome-0-fondations/0.03-wireshark/)
- [1.03 · Spanning Tree : Rapid PVST+ et protections](../../tome-1-ccna/1.03-rapid-pvst/)
- [1.07 · Services IP : DHCP et relais, DNS, NTP, Syslog](../../tome-1-ccna/1.07-services-ip/)
- [1.11 · Sécurité L2 : DHCP snooping, DAI et port-security](../../tome-1-ccna/1.11-securite-l2/)
- [1.12 · IPv6 : EUI-64, SLAAC, DHCPv6 et OSPFv3](../../tome-1-ccna/1.12-ipv6/)
- [1.15 · Un vrai serveur DNS : bind9](../../tome-1-ccna/1.15-dns-bind9/)
- [1.16 · Supervision : Syslog, SNMP et sauvegarde des configurations](../../tome-1-ccna/1.16-supervision/)
- [1.17 · Ports d'extrémité et téléphonie IP](../../tome-1-ccna/1.17-ports-telephonie/)
- [1.25 · Réflexes de dépannage : dix mini-pannes en cinq minutes](../../tome-1-ccna/1.25-reflexes-depannage/)
- [NC.01 · NetCorp 01 : le premier bureau de Lyon](../../fil-rouge-netcorp/netcorp-01-premier-bureau/)
- [NC.02 · NetCorp 02 : la croissance](../../fil-rouge-netcorp/netcorp-02-la-croissance/)
- [NC.03 · NetCorp 03 : le siège de Paris](../../fil-rouge-netcorp/netcorp-03-le-siege/)
- [NC.04 · NetCorp 04 : deux opérateurs](../../fil-rouge-netcorp/netcorp-04-deux-operateurs/)
- [NC.05 · NetCorp 05 : les agences](../../fil-rouge-netcorp/netcorp-05-les-agences/)
- [NC.06 · NetCorp 06 : la sécurisation](../../fil-rouge-netcorp/netcorp-06-la-securisation/)
- [NC.07 · NetCorp 07 : le rachat](../../fil-rouge-netcorp/netcorp-07-le-rachat/)
- [NC.08 · NetCorp 08 : le datacenter](../../fil-rouge-netcorp/netcorp-08-le-datacenter/)
- [2.03 · Spanning tree : optimisation, protections et dépannage](../../tome-2-ccnp/2.03-protections-stp/)
- [2.04 · Campus : HSRP avec suivi IP SLA, VRRPv3 et GLBP](../../tome-2-ccnp/2.04-campus-fhrp/)
- [2.26 · Observer le trafic : SPAN, RSPAN, ERSPAN, Flexible NetFlow et debug conditionnel](../../tome-2-ccnp/2.26-span-netflow/)
- [2.27 · Gestion sécurisée : VRF de gestion, SSH, NTP authentifié, Syslog et SNMPv3 avancés](../../tome-2-ccnp/2.27-gestion-securisee/)
- [2.31 · Cisco ISE : déploiement et administration des équipements (TACACS+)](../../tome-2-ccnp/2.31-ise-premiers-pas/)
- [2.37 · Python et Netmiko : inventaire, sauvegarde, déploiement et conformité](../../tome-2-ccnp/2.37-python-netmiko/)
- [2.40 · Automatisation embarquée : EEM, Guest Shell et télémétrie](../../tome-2-ccnp/2.40-eem-guestshell-telemetrie/)
- [M.04 · Exploitation et conformité : sauvegardes, audits, durcissement](../../parcours-metier/m04-exploitation-conformite/)
- [3.06 · NX-OS : prise en main et vPC](../../tome-3-ccie/3.06-nxos-vpc/)
- [3.24 · Télémétrie : gNMI, MDT, Telegraf, InfluxDB et Grafana](../../tome-3-ccie/3.24-telemetrie-gnmi/)
- [3.26 · Supervision : LibreNMS, SNMPv3, Syslog et alertes](../../tome-3-ccie/3.26-supervision-librenms/)
<!-- labgen:fiche-labs:end -->
