# Commandes de vérification : la boîte à outils

Une tâche n'est terminée que si elle est vérifiée, et un dépannage commence par l'état réel, pas par la configuration. Cette page rassemble, par domaine, les commandes `show` qui donnent l'essentiel en une ligne ou deux, **ce qu'il faut y regarder**, et le lab où on les apprend. Elle sert de rappel pendant un lab, pas de cours : chaque commande est expliquée dans le lab indiqué.

À garder sous la main pendant les sessions de dépannage du Tome 4 et pendant un entretien au tableau. Préfixe utile : `terminal length 0` pour éviter la pagination, `| include`, `| section`, `| begin` pour filtrer.

## Interfaces et couche 2

| Commande | Ce qu'on y regarde | Lab |
|---|---|---|
| `show ip interface brief` | Adresse, état physique (*Status*) et protocole (*Protocol*) de chaque interface ; `administratively down` = `shutdown` oublié | 0.02 |
| `show interfaces <if>` | Erreurs (*input errors*, *CRC*, *runts*), duplex et vitesse négociés, compteurs qui bougent ou pas | 1.22 |
| `show interfaces status` (switch) | Vue d'ensemble : VLAN, duplex, vitesse, état `connected` / `notconnect` / `err-disabled` | 1.01 |
| `show interfaces trunk` | Ports en trunk, encapsulation, VLAN natif, VLAN autorisés **et** VLAN actifs dans le spanning tree (un VLAN absent de la dernière colonne ne passe pas) | 1.01 |
| `show vlan brief` | VLAN existants et ports d'accès affectés ; un VLAN absent met ses ports hors service | 1.01 |
| `show mac address-table [address <mac>]` | Sur quel port et dans quel VLAN une MAC a été apprise : la base du suivi d'un terminal | 1.01 |
| `show cdp neighbors [detail]`, `show lldp neighbors [detail]` | Qui est branché en face, sur quel port, avec quelle adresse | 1.01 |
| `show spanning-tree [vlan <n>]` | Qui est racine, rôle et état de chaque port (`Root`, `Desg`, `Altn` ; `FWD`, `BLK`), mode (PVST+, Rapid, MST) | 1.03 |
| `show spanning-tree root`, `show spanning-tree summary` | Racine par VLAN et distance ; ports en PortFast, BPDU Guard, Loop Guard | 1.03 |
| `show etherchannel summary` | État de l'agrégat (`SU` = en service, niveau 2) et de chaque membre (`P` = groupé) ; un membre en `I` ou `s` a une configuration différente des autres | 1.04 |
| `show errdisable recovery`, `show interfaces status err-disabled` | Pourquoi un port a été désactivé (BPDU Guard, port security, storm control…) et s'il se réactive seul | 1.03 |
| `show port-security interface <if>`, `show ip dhcp snooping binding`, `show ip arp inspection statistics` | Sécurité de niveau 2 : MAC apprises, base DHCP, paquets ARP rejetés | 1.11 |
| `show vtp status` | Mode, domaine, numéro de révision : à lire avant de brancher un switch inconnu | 2.01 |

## Adressage, ARP, DHCP

| Commande | Ce qu'on y regarde | Lab |
|---|---|---|
| `show ip arp [<adresse>]` | Correspondance IP → MAC et interface ; `Incomplete` = la cible ne répond pas en couche 2 | 1.05 |
| `show ip dhcp binding`, `show ip dhcp pool`, `show ip dhcp conflict` | Baux distribués, taille et occupation des pools, adresses en conflit | 1.07 |
| `show ipv6 interface [brief]`, `show ipv6 neighbors`, `show ipv6 routers` | Adresses IPv6 (dont la link-local), cache de voisinage, annonces de routeur reçues | 1.12 |
| `ping <ip> source <if>`, `ping <ip> size 1500 df-bit`, `traceroute <ip> [source <if>]` | Joignabilité depuis la bonne source, problèmes de MTU, chemin réel saut par saut (`!H` = routeur qui refuse, `*` = pas de réponse) | 1.05 |

## Routage

| Commande | Ce qu'on y regarde | Lab |
|---|---|---|
| `show ip route [<préfixe>]`, `show ip route <protocole>` | Qui a installé la route (lettre), distance et métrique entre crochets, prochain saut ; la version avec préfixe dit **quelle** route est utilisée | 1.05 |
| `show ip protocols` | Protocoles actifs, réseaux annoncés, interfaces passives, sources de routes, filtres appliqués, distances | 1.06 |
| `show ip cef <préfixe>` | Ce que fait vraiment le plan de données (prochain saut, interface, étiquette MPLS) | 1.02 |
| `show ip ospf neighbor` | Voisins et leur état : `FULL` attendu (`2WAY` est normal entre deux non-DR sur un segment multi-accès) ; bloqué en `EXSTART` = MTU, `INIT` = un seul sens | 1.06 |
| `show ip ospf interface [brief]` | Zone, coût, type de réseau, minuteurs, DR/BDR, authentification : tout ce qui doit correspondre des deux côtés | 1.06 |
| `show ip ospf database [database-summary]` | LSA par type et par zone ; des types 5 dans une zone stub, un type 7 qui ne devient pas type 5, un préfixe absent | 2.05 |
| `show ip eigrp neighbors`, `show ip eigrp topology [<préfixe>]`, `show ip eigrp interfaces detail` | Voisins et leur stabilité (*Q Cnt*, *SRTT*), successeurs et successeurs faisables, K et minuteurs | 2.09 |
| `show ip bgp summary` | État de chaque session : un nombre = établie et nombre de préfixes reçus ; `Active` / `Idle` = pas établie | 2.13 |
| `show ip bgp [<préfixe>]`, `show ip bgp neighbors <ip> advertised-routes` / `received-routes` | Meilleur chemin (`>`), attributs, ce qu'on annonce et ce qu'on reçoit (après `soft-reconfiguration inbound` pour les routes avant filtrage) | 2.13 |
| `show ip bgp neighbors <ip> \| include state\|prefix\|Last reset` | Pourquoi une session est tombée, depuis quand, combien de préfixes | 2.13 |
| `show route-map`, `show ip prefix-list`, `show ip access-lists` | Correspondances comptées par entrée : une entrée à zéro ne sert pas, ou pas comme prévu | 2.07 |
| `show standby brief`, `show vrrp brief`, `show glbp brief` | Rôle actif / de secours, priorité, préemption, adresse virtuelle | 1.13 |
| `show track [brief]`, `show ip sla statistics` | État de l'objet suivi et de la sonde, code de retour, dernier changement | 2.11 |
| `show ip vrf [interfaces]`, `show ip route vrf <nom>` | Appartenance des interfaces aux VRF et table de chaque VRF | 2.12 |
| `show bfd neighbors` | Voisins BFD et minuteurs négociés | 2.04 |
| `show ip mroute`, `show ip pim neighbor`, `show ip pim rp mapping`, `show ip igmp groups` | Arbres multicast (`(*,G)` et `(S,G)`), voisins PIM, qui est RP pour quel groupe, abonnés | 2.25 |

## Services et WAN

| Commande | Ce qu'on y regarde | Lab |
|---|---|---|
| `show ip nat translations [verbose]`, `show ip nat statistics` | Traductions en cours, interfaces inside/outside, compteurs de succès et d'échecs | 1.08 |
| `show crypto isakmp sa` / `show crypto ikev2 sa`, `show crypto ipsec sa`, `show crypto session` | Phase 1 établie (`QM_IDLE`, `READY`), phase 2 avec des compteurs qui montent (*pkts encaps / decaps*), vue de synthèse | 1.14 |
| `show dmvpn [detail]`, `show ip nhrp` | Tunnels DMVPN (`UP`, `NHRP`, `IKE`), enregistrements NHRP, raccourcis | 2.21 |
| `show interfaces tunnel <n>` | État, source et destination, MTU, compteurs ; `line protocol down` = pas de route vers la destination ou récursion | 2.20 |
| `show policy-map interface <if>` | QoS en action : paquets classés, marqués, mis en file, rejetés par classe | 2.24 |
| `show mpls ldp neighbor`, `show mpls forwarding-table`, `show ip bgp vpnv4 all [summary]` | Sessions LDP, étiquettes, routes VPNv4 reçues des PE | 3.15 |
| `show ntp status`, `show ntp associations`, `show clock detail` | Synchronisé ou pas, source (`*`), strate | 1.07 |
| `show logging`, `show logging \| include <motif>` | Journaux locaux : le premier réflexe quand quelque chose vient de changer | 1.07 |
| `show snmp`, `show snmp user` | SNMP en service, utilisateurs v3 | 1.16 |
| `show flow monitor <nom> cache`, `show monitor session all` | Flux NetFlow observés, sessions SPAN | 2.26 |

## Sécurité et administration

| Commande | Ce qu'on y regarde | Lab |
|---|---|---|
| `show ip access-lists [<nom>]` | Entrées **avec leurs compteurs** : la ligne qui doit matcher compte-t-elle ? | 1.09 |
| `show ip interface <if> \| include access list` | Quelle ACL est appliquée, dans quel sens, sur cette interface | 1.09 |
| `show aaa sessions`, `show aaa servers`, `test aaa group radius <user> <mdp> legacy` | Qui est connecté, état des serveurs AAA, test d'authentification sans se déconnecter | 1.10 |
| `show users`, `show line vty 0 4`, `show ssh` | Sessions ouvertes, paramètres des lignes, sessions SSH | 1.10 |
| `show authentication sessions [interface <if> details]`, `show dot1x all` | État 802.1X / MAB par port : méthode, résultat, VLAN et ACL appliqués | 2.32 |
| `show policy-map control-plane` | CoPP : ce qui arrive au processeur et ce qui est rejeté | 2.29 |
| `show archive`, `show archive log config all`, `show archive config differences` | Sauvegardes locales, journal des commandes de configuration, différences entre deux configurations | 0.02 |
| `show running-config \| section <mot>`, `show running-config interface <if>` | Lire une partie de la configuration sans tout faire défiler | 0.02 |
| `show version`, `show inventory`, `show processes cpu sorted`, `show memory statistics` | Version, numéro de série, durée de fonctionnement et raison du dernier redémarrage, CPU et mémoire | 0.02 |
| `show tech-support` (redirigé vers un fichier) | Tout d'un coup, pour un ticket constructeur : `show tech \| redirect unix:tech.txt` | 0.02 |

## Côté Linux et postes

| Commande | Ce qu'on y regarde | Lab |
|---|---|---|
| `ip -br addr`, `ip route`, `ip neigh` | Adresses, routes, cache ARP du poste | 0.04 |
| `ss -tulpn` | Ports en écoute et processus associés | 0.04 |
| `sudo tcpdump -ni <if> <filtre>` | Ce qui passe vraiment sur une interface (`-w` pour Wireshark) | 0.03 |
| `nmap -sn <réseau>`, `nmap -p <ports> <hôte>` | Hôtes présents, ports ouverts (sur ton propre réseau seulement) | M.01 |
| `dig <nom> [@serveur]`, `resolvectl status` | Résolution DNS et serveurs utilisés | 1.15 |
| `traceroute -n <hôte>`, `mtr <hôte>` | Chemin saut par saut ; `mtr` le répète en continu et montre les pertes | 0.04 |
| VPCS : `show ip`, `ip dhcp`, `ping <ip> -P 6 -p <port>`, `trace <ip>` | Adresse du PC, renouvellement DHCP, test « TCP » d'un port, chemin | 0.01 |

## Les `debug` qu'on peut se permettre

Un `debug` mal choisi sature la console et peut planter un équipement de production ; dans le lab, c'est le moment d'apprendre à s'en servir. Toujours : `terminal monitor` en session distante, un filtre (ACL) quand c'est possible, et `undebug all` juste après.

| Commande | Pour voir | Lab |
|---|---|---|
| `debug ip ospf adj` | Pourquoi une adjacence OSPF ne monte pas (MTU, zone, authentification, minuteurs) | 1.06 |
| `debug ip eigrp`, `debug eigrp packets hello` | Métriques échangées, hellos et K | 2.09 |
| `debug ip bgp [<ip>] updates` | Préfixes envoyés et reçus, et par quel filtre ils sont refusés | 2.13 |
| `debug ip nat [detailed]` | Chaque traduction créée ou refusée | 1.08 |
| `debug crypto isakmp`, `debug crypto ikev2`, `debug crypto ipsec` | Où échoue la négociation IPsec (proposition, clé, identité, sélecteurs) | 1.14 |
| `debug ip packet <acl> [detail]` | Le chemin d'un paquet précis dans le routeur (avec une ACL **obligatoirement**) | 1.09 |
| `debug ip dhcp server events`, `debug ip dhcp server packet` | Pourquoi un client n'obtient pas d'adresse | 1.07 |
| `debug standby`, `debug ip icmp`, `debug arp` | Bascules HSRP, réponses ICMP, requêtes ARP | 1.13 |
| `debug radius authentication`, `debug aaa authentication` | Échanges avec le serveur AAA et décision | 1.10 |
