# Fiche · Méthode de dépannage et pratiques métier

> Retour à [l'index des fiches](README.md). Cette fiche est la plus courte et la plus rentable : relis-la avant chaque session de tickets et avant les examens blancs.

## La méthode en sept étapes

1. **Qualifier** : qui, quoi, depuis quand, quoi de changé, quelle étendue (un hôte, un VLAN, un site), quelle reproduction. Reformule le symptôme en termes réseau (« le ping de 10.10.30.5 vers 10.20.1.10 échoue, l'inverse aussi »).
2. **Cartographier** le chemin : schéma à jour ou `show cdp neighbors` ; note chaque saut.
3. **Choisir une approche** : *bottom-up* (couche 1 → 7, panne totale), *top-down* (applicatif, une seule appli), *divide and conquer* (ping au milieu : où ça casse ?), *follow the path*, *compare* (avec un équipement qui marche), *swap*. Dis laquelle tu prends.
4. **Observer l'état, pas la configuration** : `show ip interface brief`, `show interfaces` (erreurs, duplex), `show ip route`, `show … neighbor`, `show logging`, `show mac address-table`, `show ip arp`. La configuration dit l'intention ; l'état dit la réalité.
5. **Hypothèse → test → conclusion**, une seule variable à la fois. Note l'heure et l'action. Annule ce qui n'a rien changé.
6. **Corriger** avec le plus petit changement, vérifier avec le **même test** qu'au départ, puis les tests de non-régression (les autres flux).
7. **Documenter** : cause racine, correction, prévention, et ce qui a coûté du temps. Le ticket est fermé quand l'utilisateur confirme.

## Les trente premières secondes sur un équipement

```
terminal length 0
show clock | show logging | include %      ! quoi, quand
show ip interface brief | exclude unassigned
show interfaces | include line protocol|errors|duplex
show cdp neighbors
show ip route | begin Gateway
show ip protocols | include Routing Protocol|Routing for
show ip ospf neighbor / show ip eigrp neighbors / show bgp summary
show standby brief / show spanning-tree root
show ip arp | show mac address-table dynamic
show running-config | section <ce que l'énoncé pointe>
```

## Outils par couche

| Couche | Symptôme | Commandes |
|---|---|---|
| 1 | down/down, erreurs, CRC, duplex | `show interfaces`, `show interfaces status`, `show interfaces counters errors`, `show controllers` |
| 2 | up/up mais rien, MAC flapping, VLAN | `show vlan brief`, `show interfaces trunk`, `show mac address-table`, `show spanning-tree`, `show etherchannel summary`, `show port-security` |
| 3 | pas de route, mauvais chemin, ARP | `show ip route X`, `show ip cef X`, `show ip arp`, `ping`/`traceroute` (avec `source`), `show ip protocols` |
| 4 | port filtré, MTU, sessions | `telnet X port`, `show access-lists`, `show ip nat translations`, `ping … size 1500 df-bit`, `show policy-map interface` |
| 5–7 | DNS, NTP, AAA, appli | `nslookup`, `show ntp status`, `test aaa`, `debug` ciblé, capture |

## Règles d'or

- **Debug** : `debug condition interface`/`ip`, ACL dans le debug, `logging buffered`, jamais `debug all` ; `undebug all` sous la main.
- Avant tout changement : `show running-config | section` sauvegardé, `archive` ou `configure terminal revert timer 5` (annulation automatique si tu perds la main).
- Un ticket « le réseau est lent » = mesure : `ping` long, `iperf`, `show interfaces` (drops), QoS, duplex, Wi-Fi.
- Deux changements qui semblent sans rapport dans la même nuit : ce sont rarement deux pannes.
- Quand ça remarche sans que tu saches pourquoi, ce n'est pas réparé.

## Pratiques métier (Parcours Métier)

- **MOP** : objectif, périmètre, prérequis, étapes horodatées, tests de succès, point de non-retour, retour arrière, contacts. Fenêtre de maintenance communiquée.
- **Documentation** : schémas L1/L2/L3 datés, plan d'adressage, inventaire (NetBox comme source de vérité), configurations en Git, procédures d'exploitation.
- **Conformité** : sauvegardes testées (restauration !), audit de configuration automatisé (règles explicites), durcissement (fiche AAA), journalisation centralisée, gestion des versions.
- **Communication** : un statut court et factuel toutes les 30 min pendant un incident ; post-mortem sans blâme ; actions avec propriétaire et date.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [1.08 · NAT statique, NAT dynamique et PAT](../../tome-1-ccna/1.08-nat-pat/)
- [1.14 · VPN IPsec site à site : crypto map et VTI](../../tome-1-ccna/1.14-vpn-ipsec/)
- [1.22 · Dépannage des interfaces et de la couche 2](../../tome-1-ccna/1.22-depannage-l2/)
- [1.23 · Tickets de dépannage CCNA](../../tome-1-ccna/1.23-tickets-ccna/)
- [1.24 · Examen blanc pratique CCNA : l'agence de Bordeaux](../../tome-1-ccna/1.24-examen-blanc-ccna/)
- [1.25 · Réflexes de dépannage : dix mini-pannes en cinq minutes](../../tome-1-ccna/1.25-reflexes-depannage/)
- [NC.10 · NetCorp 10 : l'automatisation et l'épreuve finale](../../fil-rouge-netcorp/netcorp-10-l-automatisation/)
- [2.03 · Spanning tree : optimisation, protections et dépannage](../../tome-2-ccnp/2.03-protections-stp/)
- [2.23 · Dépannage des VPN : DMVPN, NHRP, IKEv2 et IPsec](../../tome-2-ccnp/2.23-depannage-vpn/)
- [2.32 · Contrôle d'accès au réseau : 802.1X, MAB et VLAN dynamiques avec ISE](../../tome-2-ccnp/2.32-dot1x-mab-ise/)
- [2.37 · Python et Netmiko : inventaire, sauvegarde, déploiement et conformité](../../tome-2-ccnp/2.37-python-netmiko/)
- [2.41 · Tickets de dépannage ENARSI](../../tome-2-ccnp/2.41-tickets-enarsi/)
- [2.42 · Examen blanc pratique CCNP : la clinique Saint-Éloi](../../tome-2-ccnp/2.42-examen-blanc-ccnp/)
- [M.01 · Documenter un réseau : schémas, plans d'adressage, NetBox](../../parcours-metier/m01-documenter-un-reseau/)
- [M.02 · Gérer un changement : MOP, fenêtre de maintenance, retour arrière](../../parcours-metier/m02-gerer-un-changement/)
- [M.03 · Méthodologie de dépannage et gestion des tickets](../../parcours-metier/m03-methodologie-depannage/)
- [M.04 · Exploitation et conformité : sauvegardes, audits, durcissement](../../parcours-metier/m04-exploitation-conformite/)
- [M.05 · Préparer un entretien technique d'ingénieur réseau](../../parcours-metier/m05-entretien-technique/)
- [3.05 · Interopérabilité : IPsec et BGP entre Cisco, FortiGate et VyOS](../../tome-3-ccie/3.05-interop-ipsec-bgp/)
- [3.11 · SD-WAN Cisco : contrôleurs, autorité de certification et plan de contrôle](../../tome-3-ccie/3.11-sdwan-controleurs/)
- [4.11 · Atelier de conception : du besoin à l'architecture (Helios)](../../tome-4-objectif-ccie/4.11-atelier-conception/)
- [4.12 · Migration sans coupure : EIGRP vers OSPF, retrait d'un cœur et procédure écrite](../../tome-4-objectif-ccie/4.12-migration-sans-coupure/)
- [4.15 · Session de dépannage 1 (Helios) : campus, OSPF et agences](../../tome-4-objectif-ccie/4.15-depannage-1/)
- [4.16 · Session de dépannage 2 (Helios) : Internet, MPLS et services](../../tome-4-objectif-ccie/4.16-depannage-2/)
- [4.17 · Session de dépannage 3 (Helios) : pannes croisées](../../tome-4-objectif-ccie/4.17-depannage-3/)
- [4.19 · Examen blanc : Deploy, partie 1 (Helios) : campus, OSPF, DMVPN et EIGRP](../../tome-4-objectif-ccie/4.19-examen-blanc-deploy-1/)
- [4.20 · Examen blanc : Deploy, partie 2 (Helios) : BGP, MPLS, multicast, IPv6, QoS et services](../../tome-4-objectif-ccie/4.20-examen-blanc-deploy-2/)
<!-- labgen:fiche-labs:end -->
