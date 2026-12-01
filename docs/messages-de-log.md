# Lexique des messages de log IOS / IOS XE

Ce que la console dit quand ça casse, et quoi faire. Classés par domaine. Format : `%FACILITÉ-GRAVITÉ-MNÉMONIQUE` ; gravité 0 (urgence) à 7 (debug). Pour la plupart, la première commande à taper est indiquée. Complète le [glossaire](glossaire.md), les [commandes de vérification](commandes-de-verification.md) et les [fiches](fiches/README.md).

> Les textes exacts varient légèrement selon la version ; le mnémonique, lui, est stable. NX-OS et IOS XR ont leurs propres facilités (`%ETHPORT-5-IF_DOWN_LINK_FAILURE`, `%VPC-2-PEER_KEEP_ALIVE_RECV_FAIL`, `%ROUTING-BGP-5-ADJCHANGE`) de même esprit.

## Interfaces et couche 2

| Message | Cause probable | Vérifier |
|---|---|---|
| `%LINK-3-UPDOWN: Interface e0/0, changed state to down` | Câble, port distant `shutdown`, négociation | `show interfaces e0/0`, `show cdp neighbors` |
| `%LINEPROTO-5-UPDOWN: Line protocol on Interface …, changed state to down` | Couche 2 : encapsulation, keepalive, STP, lien unidirectionnel | `show interfaces`, `show spanning-tree interface`, UDLD |
| `%LINK-5-CHANGED: Interface …, changed state to administratively down` | `shutdown` tapé (ou err-disable récupéré puis shutdown) | `show running-config interface` |
| `%CDP-4-DUPLEX_MISMATCH` | Duplex différent des deux côtés | `show interfaces | include duplex` ; forcer ou remettre en auto **des deux côtés** |
| `%CDP-4-NATIVE_VLAN_MISMATCH: Native VLAN mismatch discovered on …` | VLAN natif différent sur un trunk | `show interfaces trunk` ; aligner `switchport trunk native vlan` |
| `%SW_MATM-4-MACFLAP_NOTIF: Host aabb.cc00.0100 is flapping between port Gi1/0/1 and port Gi1/0/2` | **Boucle** L2, ou hôte dupliqué/HSRP mal formé | `show spanning-tree`, `show etherchannel summary`, débrancher le port suspect |
| `%PM-4-ERR_DISABLE: bpduguard error detected on Gi1/0/5, putting Gi1/0/5 in err-disable state` | BPDU reçue sur un port PortFast : switch ou boucle derrière | `show interfaces status err-disabled` ; corriger puis `shut`/`no shut` |
| `%PM-4-ERR_DISABLE: psecure-violation …` | Port-security : MAC de trop | `show port-security interface`, `maximum`, `sticky` |
| `%PM-4-ERR_DISABLE: udld …` / `%UDLD-4-UDLD_PORT_DISABLED` | Lien unidirectionnel (fibre) | `show udld`, vérifier la fibre |
| `%PM-4-ERR_DISABLE: channel-misconfig (STP) …` | EtherChannel incohérent (`on` d'un côté) | `show etherchannel summary` |
| `%PM-4-ERR_RECOVER: Attempting to recover from … err-disable state` | Récupération automatique en cours | `show errdisable recovery` |
| `%SPANTREE-2-BLOCK_BPDUGUARD: Received BPDU on port …, disabled` | Idem BPDU Guard | voir ci-dessus |
| `%SPANTREE-2-ROOTGUARD_BLOCK: Root guard blocking port … on VLAN0010` | Un switch tente de devenir racine derrière ce port | `show spanning-tree inconsistentports` ; priorité du switch distant |
| `%SPANTREE-2-LOOPGUARD_BLOCK: Loop guard blocking port …` | Plus de BPDU reçues sur un port non désigné | lien unidirectionnel, voisin figé |
| `%SPANTREE-7-RECV_1Q_NON_TRUNK` / `%SPANTREE-7-BLOCK_PORT_TYPE` | Trunk d'un côté, access de l'autre | `show interfaces trunk` des deux côtés |
| `%SPANTREE-2-PVSTSIM_FAIL: Blocking designated port … Inconsistent …` | Frontière MST/PVST+ : racine CIST hors région | `show spanning-tree mst`, priorités |
| `%EC-5-CANNOT_BUNDLE2: Gi1/0/2 is not compatible with Po1 and will be suspended (…)` | Membre différent (VLAN, mode, vitesse) | `show etherchannel detail`, aligner |
| `%EC-5-L3DONTBNDL2: Gi1/0/2 suspended: LACP currently not enabled on the remote port` | L'autre côté n'est pas en LACP | mode du voisin |
| `%STORM_CONTROL-3-FILTERED: A Broadcast storm detected on Gi1/0/3` | Tempête ou seuil trop bas | `show storm-control`, source du broadcast |
| `%DHCP_SNOOPING-5-DHCP_SNOOPING_UNTRUSTED_PORT: DHCP_SNOOPING drop message on untrusted port` | Offre DHCP depuis un port non fiable : faux serveur **ou** uplink non `trust` | `show ip dhcp snooping` |
| `%SW_DAI-4-DHCP_SNOOPING_DENY: 1 Invalid ARPs (Req) on Gi1/0/3, vlan 10.([aabb… / 10.10.10.5 …])` | ARP non conforme à la table de snooping (IP statique ou attaque) | `show ip dhcp snooping binding`, `arp access-list` |
| `%PORT_SECURITY-2-PSECURE_VIOLATION: Security violation occurred, caused by MAC address … on port …` | Violation port-security (mode restrict) | `show port-security address` |

## Routage

| Message | Cause probable | Vérifier |
|---|---|---|
| `%OSPF-5-ADJCHG: Process 1, Nbr 10.0.0.2 on e0/0 from FULL to DOWN, Neighbor Down: Dead timer expired` | Hello plus reçus : lien, filtrage, timers, voisin planté | `show ip ospf neighbor`, `show interfaces`, ACL |
| `… from LOADING to FULL, Loading Done` | Adjacence établie (normal) | — |
| `… from EXSTART to DOWN` / voisins bloqués en EXSTART | **MTU** différente | `show ip ospf interface`, `ip mtu` |
| `%OSPF-4-ERRRCV: Received invalid packet: mismatched area ID from 10.0.0.2` | Zones différentes sur le lien | `show ip ospf interface brief` des deux côtés |
| `%OSPF-4-ERRRCV: … Bad Checksum` / `… Authentication` | Authentification ou clé différente | `ip ospf authentication`, key chain |
| `%OSPF-4-DUP_RTRID_AREA: Detected router with duplicate router ID 10.0.0.1 in area 0` | Deux routeurs avec le même RID (routes qui battent) | `router-id` explicite, `clear ip ospf process` |
| `%OSPF-4-NONEIGHBOR: Received database description from unknown neighbor` | Voisin qui redémarre / Hello asymétriques | timers, `passive-interface` |
| `%OSPF-4-FLOOD_WAR: Process 1 re-originates LSA ID 10.1.1.0 type-5 adv-rtr 10.0.0.1 in area 0` | Deux routeurs annoncent/suppriment le même LSA : RID dupliqué ou redistribution en boucle | RID, étiquettes de redistribution |
| `%OSPF-5-ADJCHG … Interface down or detached` | `shutdown`, interface retirée de l'OSPF | `show ip ospf interface` |
| `%DUAL-5-NBRCHANGE: EIGRP-IPv4 100: Neighbor 10.0.0.2 (e0/0) is down: holding time expired` | Hello plus reçus | lien, filtrage 224.0.0.10, Hold |
| `… is down: K-value mismatch` | Valeurs K différentes | `show ip protocols` |
| `… is down: Interface PEER-TERMINATION received` | Le voisin a été arrêté proprement (`shutdown`, `clear ip eigrp neighbors`) | côté voisin |
| `… is down: authentication mode changed` / `… Auth failure` | Authentification | key chain, lifetimes |
| `… is down: retry limit exceeded` | Unicast cassé vers le voisin (MTU, lien à demi mort) | `show ip eigrp neighbors` (Q Cnt), MTU |
| `… is down: stuck in active` / `%DUAL-3-SIA: Route 10.1.1.0/24 stuck-in-active state in IP-EIGRP 100. Cleaning up` | Requête sans réponse (3 min) | `show ip eigrp topology active`, résumés, stub |
| `%DUAL-6-NBRINFO: … is blocked: not on common subnet` | Sous-réseau différent | adresses |
| `%BGP-5-ADJCHANGE: neighbor 10.0.0.2 Up` / `… Down Peer closed the session` | Session établie / fermée par le pair | `show bgp summary`, côté pair |
| `%BGP-5-ADJCHANGE: neighbor … Down BGP Notification sent` + `%BGP-3-NOTIFICATION: sent to neighbor … 2/2 (peer in wrong AS) 2 bytes …` | `remote-as` ne correspond pas | `show bgp neighbors` |
| `%BGP-3-NOTIFICATION: … 4/0 (hold time expired)` | Keepalives perdus : lien saturé, MTU avec `path-mtu-discovery`, CPU | `show bgp neighbors | include hold`, lien |
| `%BGP-3-NOTIFICATION: … 6/1 (cease) … Maximum Number of Prefixes Reached` / `%BGP-4-MAXPFX` / `%BGP-3-MAXPFXEXCEED` | `maximum-prefix` dépassé : session coupée (`Idle (PfxCt)`) | filtrer côté pair, `clear ip bgp X` |
| `%BGP-3-BGP_NO_REMOTE_READ` / `%TCP-6-BADAUTH: No MD5 digest from …` | Mot de passe d'un seul côté ou différent | `neighbor … password` |
| `%BGP-4-NORTRID: BGP could not pick a router-id` | Aucune adresse IP / loopback au démarrage de BGP | `bgp router-id` |
| `%BGP-6-NEXTHOP: Invalid next hop …` | Prochain saut non routable | `next-hop-self`, IGP |
| `%BFD-6-BFD_SESS_DESTROYED` / `%BFDFSM-6-BFD_SESS_DOWN: BFD-SYSLOG: BFD session ld:1 handle:1,is going Down Reason: ECHO FAILURE` | Détection BFD : lien ou écho cassé (`ip redirects`, uRPF) | `show bfd neighbors details` |
| `%TRACK-6-STATE: 1 ip sla 1 reachability Up -> Down` | Sonde IP SLA en échec : lien opérateur, cible, source | `show ip sla statistics`, `show track` |
| `%HSRP-5-STATECHANGE: Vlan10 Grp 10 state Standby -> Active` | Bascule HSRP : perte de l'actif ou préemption | `show standby brief`, cause sur l'autre routeur |
| `%HSRP-4-DUPADDR: Duplicate address 10.10.10.1 on Vlan10, sourced by 0000.0c07.ac0a` | Deux actifs (ils ne se voient pas) ou boucle | VLAN entre les routeurs, filtrage 224.0.0.2 |
| `%HSRP-4-BADAUTH: Bad authentication from …` | Authentification HSRP différente | `standby authentication` |
| `%VRRP-6-STATECHANGE: Vl20 Grp 20 state Backup -> Master` | Idem VRRP | `show vrrp` |
| `%IP-4-DUPADDR: Duplicate address 10.1.1.1 on Ethernet0/0, sourced by aabb.cc00.0200` | Adresse IP dupliquée sur le segment | `show ip arp`, l'autre équipement |
| `%PIM-5-NBRCHG: neighbor 10.0.0.2 DOWN on interface e0/0` / `%PIM-6-INVALID_RP_JOIN` | Voisin PIM perdu / join vers un RP que je ne reconnais pas (RP incohérent) | `show ip pim neighbor`, `show ip pim rp mapping` |
| `%MROUTE-4-ROUTELIMIT` | Trop d'entrées mroute | `ip multicast route-limit` |
| `%TUN-5-RECURDOWN: Tunnel0 temporarily disabled due to recursive routing` | La destination du tunnel est apprise **par** le tunnel | route vers le pair par le WAN, filtrage, FVRF |
| `%NHRP-3-PAKREPLY: Receive Registration Reply packet with error - unique address registered already(14)` | Spoke réenregistré avec une autre NBMA (changement d'IP) avant expiration | `clear ip nhrp` sur le hub, `ip nhrp registration no-unique` |
| `%NHRP-4-QUOTA` / `%NHRP-3-NAKPAKREPLY` | NHS indisponible / limite | `show ip nhrp nhs detail` |

## Sécurité, VPN, gestion

| Message | Cause probable | Vérifier |
|---|---|---|
| `%SEC_LOGIN-4-LOGIN_FAILED: Login failed [user: admin] [Source: 10.10.99.10] [localport: 22] [Reason: Login Authentication Failed]` | Mot de passe faux / AAA | `show aaa servers`, `test aaa` |
| `%SEC_LOGIN-1-QUIET_MODE_ON: Still timeleft for watching failures is 60 secs` | `login block-for` déclenché | attendre ou `login quiet-mode access-class` |
| `%SEC_LOGIN-5-LOGIN_SUCCESS` | Connexion réussie | — |
| `%SSH-5-ENABLED: SSH 2.0 has been enabled` / `%SSH-5-DISABLED` | Clés générées / supprimées | `show ip ssh` |
| `%SYS-5-CONFIG_I: Configured from console by admin on vty0 (10.10.99.10)` | Quelqu'un a modifié la configuration (qui, d'où) | `show archive log config all` |
| `%SYS-6-LOGOUT` / `%SYS-5-RELOAD: Reload requested by admin` | Déconnexion / redémarrage demandé | — |
| `%SYS-2-MALLOCFAIL` / `%SYS-3-CPUHOG` | Mémoire / CPU : boucle, debug, bug | `show processes cpu sorted`, `show memory` |
| `%SYS-4-CONFIG_RESOLVE_FAILURE` | Résolution DNS d'un hôte dans la config impossible | `ip name-server` |
| `%RADIUS-4-RADIUS_DEAD: RADIUS server 10.10.99.20:1812,1813 is not responding` / `%RADIUS-4-RADIUS_ALIVE` | Serveur injoignable / revenu : route, secret, pare-feu | `show aaa servers`, `debug radius` |
| `%TACACS-3-TACACS_ERROR_SERVER`… | Idem TACACS+ (TCP 49) | `show tacacs` |
| `%DOT1X-5-FAIL: Authentication failed for client (aabb.cc00.0300) on Interface Gi1/0/5 AuditSessionID …` | 802.1X refusé : identifiants, méthode EAP, politique ISE | `show authentication sessions interface … details`, journaux ISE |
| `%MAB-5-FAIL` / `%MAB-5-SUCCESS` | MAB refusé/accepté : MAC inconnue du serveur | base des endpoints |
| `%AUTHMGR-5-FAIL` / `%AUTHMGR-7-RESULT` / `%AUTHMGR-5-VLANASSIGN: VLAN 10 assigned to Interface …` | Résultat global / VLAN attribué | `show authentication sessions` |
| `%EPM-6-POLICY_APP_SUCCESS` / `%EPM-4-POLICY_APP_FAILURE` | dACL appliquée / échec (ACL inexistante, syntaxe) | `show ip access-lists`, politique ISE |
| `%CRYPTO-6-IKMP_MODE_FAILURE: Processing of Main mode failed with peer at 203.0.113.2` | IKEv1 phase 1 : politique/PSK | `debug crypto isakmp`, `show crypto isakmp sa` |
| `%CRYPTO-4-RECVD_PKT_NOT_IPSEC: Rec'd packet not an IPSEC packet` | Trafic clair reçu alors qu'il devrait être chiffré : crypto map/ACL d'un seul côté | ACL crypto miroir, NAT |
| `%CRYPTO-4-IKMP_NO_SA: IKE message from 203.0.113.2 has no SA and is not an initialization offer` | SA perdue d'un côté (reboot) | `clear crypto session`, DPD |
| `%IKEV2-3-NEG_ABORT: Negotiation aborted due to ERROR: Failed to find a matching policy` / `… Auth exchange failed` | Proposition / authentification IKEv2 | `show crypto ikev2 sa`, PSK, identités |
| `%IKEV2-5-SA_UP` / `%IKEV2-5-SA_DOWN` / `%CRYPTO-5-IKEV2_SESSION_STATUS: Crypto tunnel v2 is UP` | Cycle de vie normal | — |
| `%CRYPTO-6-ISAKMP_ON_OFF: ISAKMP is ON` | Première crypto map appliquée | — |
| `%IOSXE-3-PLATFORM: … CPP_FM: …` | Erreurs de programmation de la fast-path (ACL trop grande, bug) | `show platform hardware qfp active statistics drop` |
| `%FMANFP-6-IPACCESSLOGP: list ACL-ENTREE denied tcp 10.10.10.5(51234) -> 10.10.30.10(445), 1 packet` | ACL avec `log` : trafic refusé (IOS XE) ; `%SEC-6-IPACCESSLOGP` sur IOS | normal si voulu ; sinon ajuster l'ACL |
| `%NTP-6-PEERREACH: Peer 10.10.99.123 is reachable` / `%NTP-4-PEERUNREACH` / `%NTP-6-STRATUM_CHANGE` | Synchronisation NTP (dé)gagnée | `show ntp associations` |
| `%CLOCK-6-TIME_UPDATED` / `%SYS-6-CLOCKUPDATE` | Horloge mise à jour par NTP (bon signe) | — |
| `%SNMP-3-AUTHFAIL: Authentication failure for SNMP req from host 10.10.99.50` | Communauté/utilisateur SNMP faux, ou scan | `show snmp`, ACL |
| `%SNMP-5-COLDSTART` | Redémarrage | — |
| `%ARCHIVE-4-ARCHIVE_FAILED` | Sauvegarde automatique en échec (serveur, chemin) | `archive` path, SCP |
| `%HA_EM-6-LOG: APPLET-NOM: …` | Message émis par un applet EEM (`action … syslog`) | `show event manager policy registered` |
| `%LINEPROTO-5-UPDOWN: … Tunnel0 … up` après `%CRYPTO-5-IKEV2_SESSION_STATUS` | VTI montée après IPsec | — |
| `%DMVPN-5-CRYPTO_SS: Tunnel0: local address … remote address … socket is UP` / `%DMVPN-5-NHRP_NHS: … NHS … is UP` | DMVPN : IPsec puis NHRP établis (ordre normal) | `show dmvpn` |
| `%DMVPN-3-NHRP_ERROR: Tunnel0: Registration Request failed for … Reason: Unique Address Registered Already` | Idem NHRP ci-dessus | `clear ip nhrp` |

## IPv6 et services

| Message | Cause probable | Vérifier |
|---|---|---|
| `%IPV6_ND-4-DUPLICATE: Duplicate address FE80::1 on e0/0` / `%IPV6_ND-6-DUPLICATE_OPT` | Adresse IPv6 dupliquée (DAD) : deux `fe80::1` sur le même lien | adresses lien-local manuelles |
| `%IPV6_ND-4-RA_GUARD` / `%SISF-4-RA_GUARD` | RA bloqué par RA Guard (faux routeur ou politique mal placée) | `show ipv6 nd raguard policy`, port |
| `%SISF-4-IP_THEFT: IP Theft A=FE80::… V=10 I=Gi1/0/3 P=0005 M=aabb…` | IPv6 snooping : adresse revendiquée par une autre MAC (mobilité, VM, attaque) | `show ipv6 neighbors binding` |
| `%DHCPD-4-PING_CONFLICT: DHCP address conflict: server pinged 10.10.10.50` | Adresse du pool déjà utilisée (statique) | `show ip dhcp conflict`, `excluded-address` |
| `%DHCPD-4-DECLINE_CONFLICT` | Le client a refusé l'adresse (doublon) | idem |
| `%DHCP-6-ADDRESS_ASSIGN: Interface … assigned DHCP address …` | Interface cliente DHCP configurée | — |
| `%DHCPV6-6-…` / `%IPV6_DHCP-…` | Serveur/relais DHCPv6 | `show ipv6 dhcp binding` |
| `%IPNAT-6-ADDR_ALLOC_FAILURE` / `%NAT-6-LOG_TRANSLATION` | Pool NAT épuisé / journal des traductions (si `ip nat log translations syslog`) | `show ip nat statistics` |
| `%FLOW_MONITOR-…` / `%FNF-…` | Flexible NetFlow : exporteur injoignable | `show flow exporter statistics` |
| `%PLATFORM-4-ELEMENT_WARNING` / `%IOSXE-4-PLATFORM` | Ressources plateforme (TCAM, mémoire) | `show platform resources` |
| `%LICENSE-…` / `%SMART_LIC-…` | Licences Smart (pas bloquant en lab, bloquant pour certaines fonctions comme le throughput) | `show license status` |

## Lire efficacement

- `show logging | include %` pour ne voir que les messages ; `| include OSPF|DUAL|BGP` par domaine ; `show logging | begin <heure>` pour une fenêtre.
- Horodatage utile seulement avec `service timestamps log datetime msec localtime show-timezone` et NTP.
- `logging buffered 64000 debugging` (ou plus) ; `terminal monitor` sur une session VTY pour voir les messages en direct ; `logging synchronous` sur la console pour qu'ils ne coupent pas ta frappe.
- Un message **seul** n'est pas un diagnostic : cherche le premier de la série (la cause), pas le dernier (la conséquence).
