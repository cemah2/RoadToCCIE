# Glossaire anglais-français

Les énoncés sont en français, la documentation, les commandes et les entretiens sont souvent en anglais. Ce glossaire donne, pour les termes qui reviennent dans le workbook, l'équivalent français d'usage (quand il existe et qu'on l'emploie vraiment), une définition en une phrase et le lab où le terme apparaît pour la première fois. Les termes marqués « (on dit) » sont ceux pour lesquels le milieu professionnel francophone garde le mot anglais.

## Généralités et couche 2

| Anglais | Français d'usage | En une phrase | Premier lab |
|---|---|---|---|
| Broadcast domain | Domaine de diffusion | Ensemble des équipements qui reçoivent une trame de diffusion ; un VLAN en est un. | 1.01 |
| Trunk | Trunk (on dit) | Lien qui transporte plusieurs VLAN, chaque trame étant étiquetée (802.1Q). | 1.01 |
| Native VLAN | VLAN natif | VLAN dont les trames circulent sans étiquette sur un trunk. | 1.01 |
| Access port | Port d'accès | Port qui appartient à un seul VLAN, sans étiquette. | 1.01 |
| Router on a stick | Routeur sur bâton (rare) | Routage inter-VLAN par un routeur raccordé par un trunk unique et des sous-interfaces. | 1.02 |
| SVI (Switched Virtual Interface) | Interface VLAN | Interface de niveau 3 d'un switch pour un VLAN (`interface Vlan10`). | 1.02 |
| Spanning tree | Arbre recouvrant (rare), on dit spanning tree | Protocole qui bloque les boucles de niveau 2 en désactivant des ports. | 1.03 |
| Root bridge | Pont racine | Switch élu au centre de l'arbre ; tous les chemins sont calculés à partir de lui. | 1.03 |
| PortFast, BPDU Guard, Root Guard, Loop Guard | Idem | Protections du spanning tree sur les ports d'accès et contre les BPDU indésirables. | 1.03 |
| EtherChannel, port channel | Agrégat de liens | Plusieurs liens physiques vus comme un seul lien logique (LACP, PAgP ou statique). | 1.04 |
| MAC address table, CAM table | Table MAC | Correspondance adresse MAC → port, apprise par le switch. | 1.01 |
| ARP (Address Resolution Protocol) | ARP | Trouve l'adresse MAC qui correspond à une adresse IPv4. | 0.03 |
| Gratuitous ARP | ARP gratuit | Annonce non sollicitée de sa propre correspondance IP-MAC. | 1.13 |
| DHCP snooping | Surveillance DHCP (rare) | Le switch n'accepte les réponses DHCP que des ports de confiance. | 1.11 |
| DAI (Dynamic ARP Inspection) | Inspection ARP dynamique | Le switch vérifie les paquets ARP contre la base du DHCP snooping. | 1.11 |
| Port security | Sécurité de port | Limite les adresses MAC autorisées sur un port. | 1.11 |
| Storm control | Contrôle des tempêtes | Limite le débit de diffusion ou de multicast sur un port. | 1.11 |
| MST (Multiple Spanning Tree) | MST | Un arbre par groupe de VLAN (instance) au lieu d'un par VLAN. | 2.02 |
| VTP | VTP | Propagation des VLAN entre switchs d'un même domaine. | 2.01 |
| Stacking, StackWise, vPC | Empilement, vPC | Plusieurs switchs vus comme un seul (pile) ou un agrégat réparti sur deux switchs (vPC). | 3.06 |

## Adressage et routage

| Anglais | Français d'usage | En une phrase | Premier lab |
|---|---|---|---|
| Subnet, prefix, mask | Sous-réseau, préfixe, masque | `10.1.2.0/24` : réseau 10.1.2.0, 24 bits de réseau. | 1.05 |
| Default gateway | Passerelle par défaut | Routeur vers lequel un hôte envoie ce qui n'est pas dans son sous-réseau. | 1.05 |
| Default route | Route par défaut | `0.0.0.0/0` : où envoyer ce qu'aucune autre route ne couvre. | 1.05 |
| Longest prefix match | Correspondance du préfixe le plus long | Règle de choix d'une route : le préfixe le plus précis gagne. | 1.05 |
| Administrative distance | Distance administrative | Confiance accordée à une source de routes (statique 1, OSPF 110…). | 1.05 |
| Metric, cost | Métrique, coût | Valeur qui départage les chemins d'un même protocole. | 1.06 |
| Routing table, RIB, FIB | Table de routage, RIB, FIB | La RIB est la table calculée, la FIB sa copie optimisée pour la commutation (CEF). | 1.06 |
| Next hop | Prochain saut | Adresse du routeur suivant sur le chemin. | 1.05 |
| Floating static route | Route statique flottante | Route statique de distance élevée, qui ne sert que si la route principale disparaît. | 1.05 |
| Adjacency, neighbor | Adjacence, voisin | Relation établie entre deux routeurs d'un protocole dynamique. | 1.06 |
| Area, backbone area, ABR, ASBR | Zone (ou aire), zone 0, ABR, ASBR | Découpage d'OSPF ; l'ABR relie des zones, l'ASBR injecte des routes externes. | 2.05 |
| LSA, LSDB | LSA, base de données d'états de liens | Les annonces OSPF et la base qui les contient, identique dans une zone. | 2.05 |
| DR, BDR | Routeur désigné, routeur désigné de secours | Sur un segment multi-accès, routeur qui centralise les échanges OSPF. | 1.06 |
| Stub, totally stubby, NSSA | Zone stub, totalement stub, NSSA | Zones OSPF qui filtrent les routes externes ou inter-zones. | 2.06 |
| Summarization, aggregate | Résumé de routes, agrégat | Annoncer un préfixe court à la place de plusieurs préfixes longs. | 2.05 |
| Redistribution | Redistribution | Injecter les routes d'un protocole dans un autre. | 2.10 |
| Route tag | Étiquette de route | Marque numérique posée sur une route, pour la filtrer ailleurs. | 2.10 |
| Route map, prefix list, distribute list | Route-map, liste de préfixes, liste de distribution | Outils de filtrage et de modification des routes. | 2.07 |
| Feasible successor, variance (EIGRP) | Successeur faisable, variance | Chemin de secours garanti sans boucle ; partage de charge à coût inégal. | 2.09 |
| Split horizon | Horizon partagé | Ne pas réannoncer une route par l'interface où on l'a apprise. | 2.09 |
| Autonomous system (AS) | Système autonome | Ensemble de réseaux sous une même administration, identifié par un numéro (ASN). | 2.13 |
| eBGP, iBGP | eBGP, iBGP | Sessions BGP entre AS différents (eBGP) ou dans le même AS (iBGP). | 2.13 |
| Path attributes (weight, local preference, AS path, MED, origin) | Attributs de chemin | Les critères par lesquels BGP choisit le meilleur chemin. | 2.14 |
| Route reflector | Réflecteur de routes | Routeur iBGP autorisé à réannoncer les routes iBGP, pour éviter le maillage complet. | 2.17 |
| Community | Communauté | Étiquette BGP transportée avec la route, support des politiques entre opérateurs. | 2.15 |
| Peering, transit | Peering (on dit), transit | Échange de trafic entre opérateurs (gratuit, entre pairs) ou acheté (transit). | 3.20 |
| PBR (Policy-Based Routing) | Routage par politique | Choisir le prochain saut selon autre chose que la destination. | 2.11 |
| VRF (Virtual Routing and Forwarding) | VRF | Table de routage virtuelle indépendante sur un même équipement. | 2.12 |
| FHRP (HSRP, VRRP, GLBP) | Redondance de passerelle | Plusieurs routeurs partagent une adresse de passerelle virtuelle. | 1.13 |
| Preemption | Préemption | Le routeur prioritaire reprend son rôle dès qu'il revient. | 1.13 |
| Object tracking, IP SLA | Suivi d'objet, sonde IP SLA | Mesure (ping, HTTP…) dont l'état pilote une route ou une bascule. | 2.11 |
| Convergence | Convergence | Temps pour que tous les routeurs aient de nouveau une vue cohérente après un changement. | 4.13 |
| BFD | BFD | Détection de panne de voisin en quelques dizaines de millisecondes. | 2.04 |
| SLAAC, DHCPv6, RA (Router Advertisement) | SLAAC, DHCPv6, annonce de routeur | Les mécanismes d'attribution d'adresses IPv6. | 1.12 |
| Link-local, EUI-64 | Adresse de lien local, EUI-64 | Adresse IPv6 `fe80::/10` ; identifiant dérivé de la MAC. | 1.12 |

## Services, WAN et VPN

| Anglais | Français d'usage | En une phrase | Premier lab |
|---|---|---|---|
| NAT, PAT, overload | NAT, PAT (ou NAT à surcharge) | Traduction d'adresses ; PAT partage une adresse publique entre plusieurs hôtes grâce aux ports. | 1.08 |
| Inside / outside, local / global | Intérieur / extérieur, local / global | Les quatre adresses d'une traduction NAT dans le vocabulaire Cisco. | 1.08 |
| DHCP relay, helper address | Relais DHCP | Le routeur transmet les requêtes DHCP d'un LAN vers un serveur distant. | 1.07 |
| Lease, binding, pool | Bail, attribution, pool (on dit) | Durée d'une adresse DHCP, son enregistrement, la plage distribuée. | 1.07 |
| Syslog, trap, severity | Syslog, trap, sévérité | Journaux envoyés à un serveur ; niveaux 0 (urgence) à 7 (débogage). | 1.07 |
| NTP, stratum | NTP, strate | Synchronisation d'horloge ; la strate mesure la distance à la source de référence. | 1.07 |
| SNMP, MIB, OID, community | SNMP, MIB, OID, communauté | Supervision ; SNMPv3 ajoute authentification et chiffrement. | 1.16 |
| NetFlow, IPFIX | NetFlow | Export de statistiques de flux (qui parle à qui, combien). | 2.26 |
| SPAN, RSPAN, ERSPAN | Miroir de port | Copie du trafic d'un port vers un analyseur. | 2.26 |
| GRE | GRE | Tunnel qui encapsule des paquets IP dans IP, sans chiffrement. | 2.20 |
| IPsec, IKE, phase 1 / phase 2, SA | IPsec, IKE, association de sécurité | Chiffrement et authentification des paquets ; IKE négocie les clés. | 1.14 |
| Pre-shared key (PSK) | Clé partagée | Secret commun aux deux extrémités d'un VPN. | 1.14 |
| Crypto map, VTI, FlexVPN | Crypto map, interface de tunnel virtuelle, FlexVPN | Trois façons de configurer IPsec sur IOS, de la plus ancienne à la plus récente. | 1.14 |
| DMVPN, NHRP, hub and spoke | DMVPN, NHRP, en étoile | VPN multipoint dynamique : les agences (spokes) joignent un concentrateur (hub) puis entre elles. | 2.21 |
| Front-door VRF (FVRF) | VRF d'entrée | VRF qui porte l'interface Internet d'un routeur VPN, séparée du réseau interne. | 4.08 |
| MTU, MSS, fragmentation, PMTUD | MTU, MSS, fragmentation, découverte de MTU | Taille maximale d'un paquet ; les tunnels la réduisent. | 2.20 |
| QoS, marking, DSCP, CoS | QoS, marquage, DSCP, CoS | Priorisation du trafic ; le marquage étiquette les paquets. | 2.24 |
| Trust boundary | Frontière de confiance | Point à partir duquel on accepte le marquage des paquets entrants. | 2.24 |
| Policing, shaping | Policing (on dit), lissage | Jeter ce qui dépasse un débit (policing) ou le mettre en file d'attente (shaping). | 2.24 |
| LLQ, CBWFQ, priority queue | File prioritaire, files pondérées | Files d'attente ; la voix a une file à faible latence. | 2.24 |
| Multicast, PIM, RP, IGMP | Multicast, PIM, point de rendez-vous, IGMP | Diffusion un vers plusieurs ; PIM construit les arbres, le RP les amorce. | 2.25 |
| MPLS, label, LDP, PE / P / CE | MPLS, étiquette, LDP, PE / P / CE | Commutation par étiquettes ; routeurs de bordure (PE), de cœur (P) et du client (CE). | 3.15 |
| L3VPN, VRF, RD, RT | VPN de niveau 3, RD, RT | VPN d'opérateur : le RD rend les routes uniques, les RT les importent et exportent. | 3.16 |
| SD-WAN, overlay, underlay | SD-WAN, réseau superposé, réseau sous-jacent | Tunnels pilotés par un contrôleur (overlay) au-dessus des liens physiques (underlay). | 3.11 |
| VXLAN, VTEP, VNI, EVPN | VXLAN, VTEP, VNI, EVPN | Niveau 2 transporté dans UDP au-dessus d'un réseau routé ; EVPN en est le plan de contrôle. | 3.08 |
| Spine and leaf | Épine et feuilles (rare), on dit spine-leaf | Architecture de data center à deux étages, tous les leafs reliés à tous les spines. | 3.08 |

## Sécurité

| Anglais | Français d'usage | En une phrase | Premier lab |
|---|---|---|---|
| ACL (standard, extended, named) | Liste de contrôle d'accès | Filtre de paquets, appliqué en entrée ou en sortie d'une interface. | 1.09 |
| Implicit deny | Refus implicite | Ce qu'une ACL n'autorise pas est refusé. | 1.09 |
| Stateful firewall, zone-based | Pare-feu à états, par zones | Suit les connexions et autorise les retours automatiquement. | 3.01 |
| AAA (authentication, authorization, accounting) | AAA | Qui es-tu, qu'as-tu le droit de faire, qu'as-tu fait. | 1.10 |
| RADIUS, TACACS+ | RADIUS, TACACS+ | Protocoles entre l'équipement et le serveur AAA ; TACACS+ pour l'administration, RADIUS pour l'accès réseau. | 1.10 |
| 802.1X, supplicant, authenticator, MAB | 802.1X, demandeur, authentificateur, MAB | Contrôle d'accès par port ; MAB authentifie par l'adresse MAC. | 2.32 |
| NAC, posture, profiling | Contrôle d'accès au réseau, conformité du poste, profilage | Ce qu'ajoute une plateforme comme ISE au-dessus de 802.1X. | 2.31 |
| Hardening | Durcissement | Réduire la surface d'attaque d'un équipement (services, accès, mots de passe). | 2.27 |
| Control plane, data plane, management plane | Plan de contrôle, plan de données, plan de gestion | Ce qui calcule (protocoles), ce qui commute (trafic), ce qui administre (SSH, SNMP). | 2.29 |
| CoPP (Control Plane Policing) | Protection du plan de contrôle | Limiter le trafic destiné au processeur de l'équipement. | 2.29 |
| uRPF | uRPF | Rejeter les paquets dont l'adresse source n'est pas joignable par l'interface d'arrivée. | 2.29 |
| First-hop security (RA Guard, DHCPv6 Guard) | Sécurité du premier saut | Protections IPv6 équivalentes au DHCP snooping et à DAI. | 2.30 |
| Segmentation, micro-segmentation, SGT | Segmentation | Cloisonner le réseau par VLAN, VRF ou étiquettes de groupe (TrustSec). | 2.33 |
| Zero trust | Zéro confiance (rare), on dit zero trust | Aucune confiance implicite liée à l'emplacement : tout accès est vérifié. | M.05 |
| CVE, PSIRT, advisory | CVE, avis de sécurité | Identifiant d'une vulnérabilité ; bulletins du constructeur. | M.04 |

## Automatisation et exploitation

| Anglais | Français d'usage | En une phrase | Premier lab |
|---|---|---|---|
| API, REST, JSON, YAML | Idem | Interfaces programmables et formats de données. | 1.20 |
| NETCONF, RESTCONF, YANG | Idem | Configuration par données structurées, décrites par des modèles YANG. | 2.38 |
| Idempotent | Idempotent | Une opération qu'on peut répéter sans changer le résultat. | 2.39 |
| Playbook, inventory, module (Ansible) | Playbook (on dit), inventaire, module | Les briques d'Ansible. | 2.39 |
| Source of truth | Source de vérité | Référence unique de l'état voulu du réseau (NetBox). | 3.21 |
| CI/CD, pipeline | Intégration et déploiement continus, chaîne | Tests et déploiement automatiques à chaque modification. | 3.23 |
| Telemetry, streaming telemetry, gNMI | Télémétrie | L'équipement pousse ses mesures au lieu d'être interrogé. | 3.24 |
| EEM (Embedded Event Manager) | EEM | Scripts déclenchés par des événements sur IOS. | 2.40 |
| Config drift | Dérive de configuration | Écart entre la configuration réelle et la référence. | M.03 |
| Backup, restore, archive | Sauvegarde, restauration, archive | Copier les configurations, savoir les remettre, garder l'historique. | 1.16 |
| Change, MOP, rollback, maintenance window | Changement, procédure, retour arrière, fenêtre de maintenance | Le vocabulaire de la gestion du changement. | M.02 |
| Incident, problem, ticket, escalation, SLA | Incident, problème, ticket, escalade, SLA | Le vocabulaire du support (ITIL). | M.03 |
| Root cause analysis (RCA), post-mortem | Analyse de cause racine, retour d'expérience | Comprendre pourquoi, après avoir rétabli. | M.03 |
| Compliance, audit, baseline | Conformité, audit, socle | Vérifier qu'on respecte une politique ; le socle est la configuration minimale imposée. | M.04 |
| Out-of-band (OOB) management | Administration hors bande | Accès aux équipements par un réseau ou une console séparés de la production. | 0.01 |
| Uptime, availability, SPOF | Disponibilité, point unique de panne | Temps de bon fonctionnement ; élément dont la panne arrête tout. | 1.13 |
| High availability (HA), redundancy, failover | Haute disponibilité, redondance, bascule | Continuer à fonctionner malgré une panne. | 3.02 |
| Lab, topology, wipe (EVE-NG) | Lab, topologie, remise à zéro | Le vocabulaire d'EVE-NG. | 0.01 |

## Vocabulaire de l'épreuve CCIE

| Anglais | Sens dans l'épreuve |
|---|---|
| Design module | Module de conception sur documents, sans accès aux équipements (3 h). |
| Deploy, Operate and Optimize | Module pratique : configuration, dépannage, optimisation (5 h). |
| Ticket, trouble ticket | Un incident à résoudre, avec des contraintes. |
| Constraint | Restriction imposée par l'énoncé (« sans route statique », « sans modifier R3 »). |
| Out of scope | Hors périmètre : équipement qu'on n'a pas le droit de toucher. |
| Survive a reload | La configuration doit persister après redémarrage (`write memory`). |
| Blueprint | Programme officiel de l'examen, par points numérotés (voir l'[index](index-blueprint.md)). |
