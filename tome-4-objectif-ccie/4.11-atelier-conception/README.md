# Lab 4.11 · Atelier de conception : du besoin à l'architecture (Helios)

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 4 h |
| **Format** | Étude sur papier, sans équipement |
| **Blueprint** | CCIE EI v1.1 : module Design (toutes sections), en particulier 1.1, 2.1, 3.2 ; ENCOR 1.1 |
| **Prérequis** | Tomes 2 et 3 ; labs 4.01 à 4.10 conseillés |
| **Compétences** | Analyse des exigences, choix argumentés, compromis, plan d'adressage, phasage, risques |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Points du blueprint** : CCIE EI v1.1 : module Design (toutes sections), en particulier 1.1, 2.1, 3.2 ; ENCOR 1.1
> - **Avant de commencer** : Tomes 2 et 3 ; labs 4.01 à 4.10 conseillés
> - **Au programme** : 8 livrables à rédiger · étude sur papier, sans lab EVE
> - **Fiches de révision** : [Conception et architecture](../../docs/fiches/conception.md) · [IPsec, IKEv2 et VTI](../../docs/fiches/ipsec.md) · [NX-OS et datacenter](../../docs/fiches/datacenter.md) · [MPLS et L3VPN](../../docs/fiches/mpls.md) · [Méthode de dépannage](../../docs/fiches/depannage.md) · [BGP](../../docs/fiches/bgp.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Pourquoi cet atelier

Le module Design du CCIE ne demande aucune commande : il donne des documents (courriels, schémas, tableaux) et des questions qui exigent de **choisir** et de **justifier**. Cet atelier en reprend la logique, sur un cas que tu retrouveras ensuite : **Helios** est l'entreprise des sessions de dépannage (4.15 à 4.17) et des examens blancs Deploy (4.19 à 4.21). L'architecture que tu dessines ici est celle que tu construiras et dépanneras.

## Le schéma : le réseau actuel

![Réseau actuel d'Helios](topology.svg)

<!-- labgen:resources:start -->
> Étude sur papier : le schéma décrit le réseau du scénario, il n'y a pas de lab EVE à importer.
<!-- labgen:resources:end -->

## Les documents

### Document 1 : courriel de la direction générale

> Helios (fabrication de pièces aéronautiques, 650 personnes) ouvre deux agences commerciales par an pendant trois ans. Nous ne pouvons plus nous permettre la journée d'arrêt de l'an dernier : le siège doit rester joignable si un opérateur, un routeur ou un commutateur tombe. La téléphonie doit être fiable partout. Le budget couvre un renouvellement des équipements du siège et un second accès Internet ; pas de nouvelle licence logicielle avant deux ans. Le contrat MPLS avec le datacenter court encore trois ans.

### Document 2 : inventaire

| Site | Équipements | Liaisons | Utilisateurs |
|---|---|---|---|
| Siège de Toulouse | Un routeur (NAT, VPN, routeur sur bâton), un commutateur de cœur, deux commutateurs d'étage, un IPBX | Internet 100 Mb/s (un seul opérateur), MPLS 20 Mb/s vers le datacenter | 400 |
| Datacenter de Montpellier | Un routeur, les serveurs (ERP, fichiers, messagerie) | MPLS 20 Mb/s ; Internet 100 Mb/s non utilisé | — |
| Agence de Nice | Un routeur, un commutateur | Internet 50 Mb/s, VPN IPsec statique vers le siège | 60 |
| Agence de Rennes | Un routeur, un commutateur | Internet 30 Mb/s, VPN IPsec statique vers le siège | 40 |

Tous les postes du siège sont dans le VLAN 1 (`192.168.1.0/23`), la téléphonie aussi. Le routage est entièrement statique. Les agences joignent le datacenter en passant par le siège.

### Document 3 : incidents des douze derniers mois

1. Boucle de commutation au siège, quatre heures d'arrêt : un technicien a branché un câble entre les deux commutateurs d'étage « pour la redondance ».
2. Panne de l'opérateur Internet, six heures : plus d'Internet ni de VPN pour les agences.
3. Panne du routeur du siège, une journée : plus rien ne fonctionnait.
4. Appels hachés vers Rennes dès qu'une sauvegarde est lancée vers le datacenter.
5. Un poste du siège a distribué des adresses DHCP (un boîtier Wi-Fi branché par un visiteur).

### Document 4 : exigences de la sécurité

- Séparer le trafic des utilisateurs, de la téléphonie et de l'administration.
- Chiffrer tout trafic de l'entreprise qui traverse Internet.
- Administration des équipements par SSH seulement, depuis un réseau dédié, avec des comptes nominatifs.
- Conserver un an de journaux, avec une horloge commune à tous les équipements.
- Empêcher un équipement non autorisé de perturber le réseau d'accès.

### Document 5 : opérateurs

- **ISP1** (accès actuel) et **ISP2** (nouveau) acceptent tous deux une session BGP ; Helios a obtenu un préfixe PI `203.0.113.0/24` et l'AS `65010`.
- L'opérateur MPLS fournit un service L3VPN en BGP ; le datacenter et le siège y sont raccordés. L'opérateur peut transporter la priorité (DSCP EF).
- Les agences n'ont qu'un accès Internet grand public, sans adresse fixe garantie à long terme.
- Un client public exige que le site web d'Helios et la messagerie soient joignables en IPv6 dans l'année.

### Document 6 : exploitation

- Trois personnes pour tout le réseau, avec des compétences CCNP.
- Préférence pour des protocoles standards et bien documentés, et pour des configurations homogènes d'une agence à l'autre.
- Une diffusion vidéo interne (messages de la direction, affichage dynamique) doit atteindre toutes les agences sans multiplier les flux.

## Livrables

Rédige un dossier d'architecture. Pour chaque choix, donne au moins une alternative écartée et la raison. Un choix sans justification ne rapporte rien.

**Livrable 1 : analyse du besoin (15 points).** Classe les exigences en fonctionnelles, non fonctionnelles (disponibilité, performance, sécurité, exploitabilité, évolutivité), contraintes et hypothèses. Relie chaque incident du document 3 à sa cause technique et à l'exigence qui en découle.

**Livrable 2 : campus du siège (15 points).** Frontière entre niveau 2 et niveau 3, modèle de VLAN, protocole d'arbre couvrant, redondance de la passerelle, service DHCP, protections de l'accès.

**Livrable 3 : routage et WAN (20 points).** Protocole de routage du siège ; raccordement des agences (et de celles à venir) ; protocole de routage au-dessus du WAN ; place du MPLS et secours du datacenter ; points de redistribution et règles qui évitent boucles et chemins sous-optimaux ; préférences voulues (quel chemin en temps normal, lequel en secours).

**Livrable 4 : Internet (10 points).** Raccordement aux deux opérateurs, annonces, politiques entrante et sortante, traduction d'adresses cohérente avec le retour du trafic.

**Livrable 5 : services (15 points).** Modèle de QoS (classes, marquage, où agir), multicast (mode, RP, découverte du RP, traversée du WAN), périmètre IPv6 de la première année, supervision et horloge, automatisation.

**Livrable 6 : sécurité (10 points).** Réponse point par point au document 4.

**Livrable 7 : plan d'adressage et schéma cible (10 points).** Plan IPv4 et IPv6 (résumable par site), numéros d'AS, schéma de l'architecture cible.

**Livrable 8 : phasage et risques (5 points).** Ordre de mise en œuvre sans coupure majeure, retour arrière pour chaque phase, trois risques principaux.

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
> - **IPsec, IKEv2 et VTI** ([fiche](../../docs/fiches/ipsec.md))
>   - Une crypto map ne monte le tunnel qu'au premier paquet **intéressant** (ACL) : `show crypto isakmp sa` vide avant un ping n'est pas une panne.
>   - Les ACL de crypto map doivent être **miroirs** exacts des deux côtés ; un `any` d'un côté et un sous-réseau de l'autre = phase 2 échoue (`proxy identities not supported`).
>   - Le NAT s'applique avant IPsec : exclure le trafic VPN de l'ACL de NAT (`deny ip LAN-A LAN-B` en tête), sinon les paquets sont traduits et ne correspondent plus à l'ACL de chiffrement.
>   - VTI : le trafic est décidé par le **routage** (route statique ou IGP vers le tunnel), plus par une ACL ; oublier la route = tunnel up, rien ne passe.
> - **NX-OS et datacenter** ([fiche](../../docs/fiches/datacenter.md))
>   - Sur NX-OS, rien n'existe sans `feature …` (`feature ospf`, `feature bgp`, `feature nv overlay`, `feature vn-segment-vlan-based`, `feature interface-vlan`) : la commande « inconnue » est juste une fonctionnalité non activée.
>   - VXLAN : l'interface `nve1` a besoin de `source-interface loopback` **annoncée dans l'IGP**, et la MTU du sous-jacent doit être ≥ 1550 (9216 en pratique) ; le trafic passe sinon pour les petits paquets seulement.
>   - En EVPN, `advertise-pip`/`anycast gateway` : la MAC de passerelle anycast (`fabric forwarding anycast-gateway-mac`) doit être **identique sur tous les leafs**, sinon les hôtes perdent la passerelle en changeant de leaf.
>   - Route de type 5 absente : vérifie `advertise l2vpn evpn` sous la VRF **et** le `vni … l3` associé à la VRF ; le VNI L3 manquant est le cas numéro un.
> - **MPLS et L3VPN** ([fiche](../../docs/fiches/mpls.md))
>   - LDP ne distribue des étiquettes que pour les préfixes **dans la table de routage** par l'IGP : une loopback de PE annoncée en /32 par OSPF mais résumée en /24 quelque part casse le LSP de bout en bout (sans message d'erreur, juste des paquets jetés sur le P).
>   - Le prochain saut d'une route VPNv4 doit être joignable **par une route étiquetée** : `next-hop-self` sur les sessions iBGP VPNv4 si le PE utilise un lien eBGP, et MTU ≥ 1508 sur le cœur pour deux étiquettes.
>   - Le `route-distinguisher` rend les préfixes uniques, le `route-target` décide qui importe : deux VRF avec le même RD et des RT différents fonctionnent, l'inverse aussi ; ne confonds pas en dépannage (`show bgp vpnv4 unicast all`).
>   - Sur IOS XR, rien n'est actif avant `commit` ; et une politique de routage (`route-policy`) est obligatoire sur chaque session **eBGP** sinon aucune route n'est échangée (`pass` au minimum).
<!-- labgen:pieges:end -->

## Conseils

- Commence par les incidents : chacun révèle une exigence non écrite.
- Les contraintes (budget, compétences, contrat MPLS) éliminent des options avant même la technique.
- Au CCIE, la bonne réponse est souvent la plus simple qui satisfait **toutes** les exigences, pas la plus moderne.

## Solution

[SOLUTION.md](SOLUTION.md) : un corrigé argumenté et la grille de notation. L'architecture cible est celle des labs 4.15 à 4.21.
