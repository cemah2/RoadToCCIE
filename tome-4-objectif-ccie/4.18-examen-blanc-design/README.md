# Lab 4.18 · Examen blanc : module Design (3 h) · le groupe Altis

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée** | 3 h, chronométrées |
| **Format** | Étude sur papier : quatre sections, vingt questions, 100 points (seuil indicatif : 70) |
| **Blueprint** | CCIE EI v1.1, module 1 (Design) : architecture, routage, WAN et cloud, services, sécurité, automatisation |
| **Prérequis** | Labs 4.11 et 4.14 |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Points du blueprint** : CCIE EI v1.1, module 1 (Design) : architecture, routage, WAN et cloud, services, sécurité, automatisation
> - **Avant de commencer** : Labs 4.11 et 4.14
> - **Au programme** : 20 questions de type examen · étude sur papier, sans lab EVE
> - **Fiches de révision** : [OSPF](../../docs/fiches/ospf.md) · [EIGRP](../../docs/fiches/eigrp.md) · [Redistribution](../../docs/fiches/redistribution.md) · [BGP](../../docs/fiches/bgp.md) · [GRE et DMVPN](../../docs/fiches/dmvpn.md) · [QoS](../../docs/fiches/qos.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Les règles de l'épreuve

Comme au CCIE, l'épreuve se déroule **dans un seul sens** :

1. lis les documents d'une section, réponds à ses questions ;
2. passe à la section suivante **sans revenir en arrière** : un nouveau document peut changer le contexte, mais tes réponses précédentes restent ce qu'elles sont ;
3. aucune recherche, aucun équipement : seulement les documents et ce que tu sais.

Types de questions : choix unique (une seule réponse), choix multiple (le nombre de réponses est indiqué), classement (remettre des étapes dans l'ordre), réponse courte. Chaque question vaut 5 points ; une question à choix multiple ou à classement n'est comptée que si elle est entièrement juste.

## Le schéma : le réseau actuel d'Altis

![Réseau actuel d'Altis](topology.svg)

<!-- labgen:resources:start -->
> Étude sur papier : le schéma décrit le réseau du scénario, il n'y a pas de lab EVE à importer.
<!-- labgen:resources:end -->

---

## Section A · Les datacenters

### Document A1 : présentation

> Altis est un logisticien (1 800 personnes) : un siège à Lyon, deux datacenters (Lyon et Marseille, à 300 km), trois entrepôts reliés par MPLS. Les deux datacenters hébergent des grappes de virtualisation ; les applications tournent dans l'un ou l'autre. La DSI veut pouvoir **vider un datacenter pour maintenance en déplaçant les machines virtuelles à chaud**, sans changer leurs adresses, et sans que la panne d'un datacenter n'arrête l'autre.

### Document A2 : la liaison entre datacenters

> Deux fibres noires de 10 Gb/s relient les datacenters. Elles empruntent le même fourreau sur 40 km. Les commutateurs des deux datacenters sont des Nexus 9000 récents ; l'équipe y a déjà testé VXLAN EVPN.

**Q1 (choix unique).** Quelle solution d'interconnexion répond le mieux au document A1 ?

- a) Étendre les VLAN des grappes par des trunks 802.1Q sur les deux fibres, avec Rapid PVST+.
- b) VXLAN EVPN entre les deux datacenters, avec passerelle *anycast* sur les deux sites.
- c) OTV entre deux routeurs de bordure.
- d) Uniquement du routage entre les datacenters : on renumérote les machines déplacées.

**Q2 (choix multiple, 3 réponses).** Quels risques une extension de niveau 2 entre deux datacenters introduit-elle, quelle que soit la technologie ?

- a) Une tempête de diffusion ou une boucle peut toucher les deux sites.
- b) Le trafic d'une machine déplacée peut faire un aller-retour inutile par l'autre site.
- c) Les deux sites deviennent un même domaine de panne pour les VLAN étendus.
- d) Le chiffrement MACsec devient obligatoire.
- e) Le protocole de routage de l'underlay doit être OSPF.

**Q3 (classement).** Une machine virtuelle passe de Lyon à Marseille. Remets dans l'ordre ce qui se passe dans une fabric VXLAN EVPN avec passerelle *anycast* :

1. Les autres VTEP mettent à jour leur table et envoient désormais vers Marseille.
2. La machine envoie un ARP gratuit après la migration.
3. Le leaf de Marseille apprend l'adresse MAC et IP localement et annonce une route de type 2 avec un numéro de séquence supérieur.
4. Le leaf de Lyon retire sa route de type 2 pour cette adresse.

**Q4 (réponse courte).** Quelle MTU minimale faut-il sur les liens de l'underlay pour transporter des trames de 1500 octets en VXLAN, et que configure-t-on en pratique ?

**Q5 (choix unique).** Le document A2 signale un fourreau commun. Que recommandes-tu ?

- a) Rien : deux fibres suffisent.
- b) Un second chemin physique de secours (même à débit réduit, par exemple par le MPLS) et un mécanisme qui évite qu'une coupure totale fasse fonctionner les deux sites comme s'ils étaient isolés l'un de l'autre sans le savoir.
- c) Agréger les deux fibres en LACP.
- d) Passer les fibres en 100 Gb/s.

**Q6 (choix unique).** Pour l'underlay entre les deux datacenters, l'équipe hésite. Quel choix est le plus défendable ?

- a) Une seule aire OSPF couvrant les deux sites.
- b) eBGP entre les sites, chaque site gardant son propre IGP (ou eBGP) interne : les pannes et les recalculs restent locaux.
- c) Des routes statiques.
- d) RIPv2.

---

## Section B · Le cloud et Internet

### Document B1 : courriel du fournisseur de cloud

> L'interconnexion privée de 1 Gb/s arrive à Marseille. Nous échangeons les routes en eBGP (notre AS : 64512). Nous acceptons au plus 100 préfixes ; au-delà, la session est coupée. Pour choisir un chemin vers vous, nous retenons d'abord le préfixe le plus long, puis l'interconnexion privée plutôt qu'un VPN, puis l'AS-path le plus court. Notre temps de maintien BGP est de 90 secondes ; nous acceptons BFD.

### Document B2 : décision de la DSI

> L'ERP passe dans le cloud. Si l'interconnexion de Marseille tombe, l'ERP doit rester joignable par un VPN IPsec sur Internet depuis Lyon, en moins de 5 secondes. En temps normal, tout doit passer par l'interconnexion privée.

**Q7 (choix unique).** Comment garantir que le cloud renvoie le trafic par l'interconnexion privée tant qu'elle fonctionne ?

- a) Allonger l'AS-path des annonces envoyées par le VPN.
- b) Envoyer un MED plus élevé par le VPN.
- c) Annoncer des préfixes plus précis par l'interconnexion privée, et seulement un agrégat par le VPN.
- d) Fixer une préférence locale de 200 sur les routes reçues par l'interconnexion.

**Q8 (choix multiple, 2 réponses).** Avec la limite de 100 préfixes, que faut-il faire ?

- a) Agréger les annonces par site et par datacenter.
- b) Annoncer au cloud les routes d'hôtes `/32` de la fabric EVPN pour une meilleure précision.
- c) Filtrer explicitement en sortie et configurer un `maximum-prefix` en entrée.
- d) Passer en BGP multisession.

**Q9 (choix unique).** Comment tenir les 5 secondes de bascule du document B2 ?

- a) Garder les minuteurs BGP par défaut.
- b) BFD sur la session de l'interconnexion privée.
- c) Une route statique flottante.
- d) Réduire le temps de maintien BGP à 3 secondes de notre seul côté.

**Q10 (réponse courte).** Quel attribut BGP fixer, côté Altis, pour que le trafic sortant vers le cloud préfère l'interconnexion privée au VPN sur l'ensemble de l'AS, et sur quelles routes ?

**Q11 (choix unique).** Les terminaux des entrepôts utilisent maintenant une application SaaS de gestion de flotte ; les accès MPLS de 50 Mb/s saturent. Que proposes-tu ?

- a) Doubler les accès MPLS.
- b) Un accès Internet local dans chaque entrepôt, avec un pare-feu (ou un service de sécurité dans le cloud) pour la sortie directe vers le SaaS, le reste restant sur le MPLS.
- c) Faire passer le SaaS par le siège de Lyon, qui a deux opérateurs.
- d) Compresser le trafic.

---

## Section C · Les entrepôts

### Document C1 : exigences des entrepôts

> Chaque entrepôt compte 40 bornes Wi-Fi, 200 terminaux portables (lecture de codes et voix), 60 caméras qui envoient leurs flux en multicast vers un enregistreur local, et une flotte de robots (AGV) pilotés par un serveur local. Les robots ne doivent jamais communiquer avec autre chose que leur serveur de pilotage. Le contrôleur Wi-Fi est au datacenter de Lyon.

### Document C2 : ouverture de Dijon

> L'entrepôt de Dijon ouvre dans six semaines. Le délai de livraison de l'opérateur MPLS est de douze semaines. Un accès Internet fibre peut être livré en trois semaines.

**Q12 (choix unique).** Pour les terminaux portables (itinérance entre 40 bornes, voix), avec un contrôleur distant derrière un WAN à 50 Mb/s, quel mode choisir ?

- a) Commutation centrale : tout le trafic remonte au contrôleur de Lyon.
- b) FlexConnect en commutation locale, avec un groupe FlexConnect par entrepôt pour l'itinérance rapide (FT/OKC).
- c) Bornes autonomes sans contrôleur.
- d) Un SSID par allée.

**Q13 (choix multiple, 3 réponses).** Pour isoler les robots :

- a) Un VLAN et une VRF dédiés aux robots et à leur serveur.
- b) Aucune route par défaut ni sortie vers Internet dans cette VRF.
- c) Un filtrage (ACL ou pare-feu) qui n'autorise que les flux entre les robots et le serveur de pilotage.
- d) Les mettre dans le VLAN des caméras pour économiser des adresses.
- e) Désactiver le DHCP partout.

**Q14 (choix unique).** Pour les flux multicast des caméras vers l'enregistreur local :

- a) PIM-SM avec un RP au datacenter de Lyon.
- b) Caméras et enregistreur dans un même VLAN, avec la surveillance IGMP et un *querier* IGMP.
- c) PIM-DM sur le WAN.
- d) Convertir les flux en unicast vers chaque spectateur.

**Q15 (choix unique).** Comment ouvrir Dijon à temps ?

- a) Repousser l'ouverture de six semaines.
- b) L'accès Internet fibre et un tunnel IPsec (FlexVPN ou DMVPN) vers le datacenter, intégré au routage avec une préférence plus faible que le MPLS ; il deviendra le secours une fois le MPLS livré.
- c) Une liaison 4G sans chiffrement.
- d) Un tunnel GRE sans chiffrement sur Internet.

**Q16 (réponse courte).** Complète le tableau de correspondance pour la voix des terminaux sur le Wi-Fi et le WAN : DSCP de la voix, catégorie WMM, priorité 802.11 (UP).

---

## Section D · L'exploitation et la sécurité

### Document D1 : audit

> Quatre personnes exploitent le réseau. Aucun inventaire fiable ; les configurations divergent d'un entrepôt à l'autre ; la supervision interroge les équipements en SNMP toutes les 5 minutes, ce qui ne montre pas les saturations brèves du WAN.

### Document D2 : demande de la sécurité

> Tous les ports filaires des entrepôts doivent être authentifiés. Les robots, les caméras et les imprimantes ne savent pas faire 802.1X.

**Q17 (choix multiple, 3 réponses).** Comment répondre au document D2 ?

- a) 802.1X pour les postes, MAB avec profilage pour les robots, caméras et imprimantes.
- b) Affectation dynamique du VLAN (ou d'une étiquette SGT) selon le résultat de l'authentification.
- c) Un déploiement progressif : surveillance d'abord, puis mode à faible impact, puis mode fermé.
- d) Désactiver les ports inutilisés plutôt qu'authentifier.
- e) Un mot de passe sur chaque port.

**Q18 (classement).** Remets dans l'ordre la mise en place de l'automatisation pour le document D1 :

1. Déployer des modèles de configuration sur un premier entrepôt, puis sur tous.
2. Constituer l'inventaire dans une source de vérité (NetBox).
3. Comparer automatiquement les configurations réelles à l'inventaire (rapport d'écarts, sans rien modifier).
4. Valider chaque changement dans une chaîne d'intégration (analyse de configuration, tests) avant tout déploiement.

**Q19 (choix unique).** Pour voir les saturations brèves du WAN (document D1) :

- a) Interroger en SNMP toutes les 30 secondes.
- b) La télémétrie par abonnement (gNMI ou NETCONF) avec un envoi toutes les 10 secondes, vers une base de séries temporelles.
- c) Syslog.
- d) Des captures de paquets permanentes.

**Q20 (choix unique).** Pour vider le datacenter de Lyon avant une maintenance (document A1), dans quel ordre agir ?

- a) Couper la fibre, puis migrer les machines.
- b) Migrer les machines à chaud vers Marseille, vérifier que plus aucun trafic ne passe par Lyon, puis isoler Lyon (en dégradant ses annonces dans l'underlay et vers le WAN) avant l'intervention.
- c) Éteindre les machines de Lyon et les redémarrer à Marseille.
- d) Arrêter les annonces BGP de Marseille.

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] Réponses rédigées **avant** d'ouvrir la solution, puis comparées
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
<!-- labgen:bilan:end -->

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Conception et architecture** ([fiche](../../docs/fiches/conception.md))
>   - Répondre avec une technologie avant d'avoir listé les **contraintes** (budget, compétences, continuité de service, croissance) : en module Design, la justification vaut plus que le choix.
>   - Oublier le plan de retour arrière et la fenêtre de maintenance dans une migration : une procédure sans critère de succès mesurable ni point de non-retour n'est pas une procédure.
>   - Une redondance qui partage un point unique (deux liens dans la même gaine, deux opérateurs sur le même dernier kilomètre, deux cœurs sur la même alimentation) n'est pas une redondance.
>   - Résumer les routes aux frontières **avant** de dessiner l'adressage : un plan d'adressage non hiérarchique rend tout résumé impossible après coup.
>   - SD-Access / SD-WAN ne remplacent pas la compréhension de LISP, VXLAN, OMP, IPsec : à l'examen, on te demande ce qui se passe quand ça ne marche pas.
<!-- labgen:pieges:end -->

## Solution

[SOLUTION.md](SOLUTION.md) : les réponses, leur justification et les erreurs fréquentes.
