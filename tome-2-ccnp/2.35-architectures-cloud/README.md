# Lab 2.35 · Architectures : conception, SD-Access, SD-WAN et raccordement au cloud

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 4 h : 2 h d'atelier de conception, 2 h de pratique |
| **Blueprint** | ENCOR v1.2 1.1 (principes de conception, haute disponibilité), 1.2 (SD-WAN), 1.3 (SD-Access), 4.5 (Catalyst Center) ; 2.2.b (IPsec) pour la partie pratique |
| **Prérequis** | Labs 2.13 à 2.16 (BGP), lab 2.22 (IKEv2 et VTI) |
| **Technologies** | Architectures à deux et trois niveaux, *fabric*, haute disponibilité (redondance, FHRP, SSO/NSF), SD-Access (LISP, VXLAN, SGT), SD-WAN (Manager, Controller, Validator, WAN Edge, OMP, TLOC), Catalyst Center, modèles de cloud ; en pratique : VPN IPsec double tunnel vers un fournisseur cloud, BGP sur les tunnels, actif/secours par *local preference* et *AS-path prepend* |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Architectures à deux et trois niveaux · *fabric* · haute disponibilité (redondance, FHRP, SSO/NSF) · SD-Access (LISP, VXLAN, SGT) · SD-WAN (Manager, Controller, Validator, WAN Edge, OMP, TLOC) · Catalyst Center · modèles de cloud ; en pratique : VPN IPsec double tunnel vers un fournisseur cloud · BGP sur les tunnels · actif/secours par *local preference* et *AS-path prepend*
> - **Points du blueprint** : ENCOR v1.2 1.1 (principes de conception, haute disponibilité), 1.2 (SD-WAN), 1.3 (SD-Access), 4.5 (Catalyst Center) ; 2.2.b (IPsec) pour la partie pratique
> - **Avant de commencer** : Labs 2.13 à 2.16 (BGP), lab 2.22 (IKEv2 et VTI)
> - **Au programme** : 11 tâches, 6 tests de validation, 6 questions d'entretien
> - **Fiches de révision** : [Conception et architecture](../../docs/fiches/conception.md) · [SD-WAN](../../docs/fiches/sdwan.md) · [BGP](../../docs/fiches/bgp.md) · [IPsec, IKEv2 et VTI](../../docs/fiches/ipsec.md) · [NX-OS et datacenter](../../docs/fiches/datacenter.md) · [Redondance de passerelle (HSRP/VRRP/GLBP)](../../docs/fiches/fhrp.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

La direction de NetCorp prépare son plan à cinq ans : un campus qui va tripler à Paris, une trentaine d'agences, et des applications qui partent chez un fournisseur de cloud public. On te demande deux choses :

1. un **atelier de conception** : comprendre les architectures proposées par les fournisseurs (SD-Access, SD-WAN, Catalyst Center) et préparer des recommandations argumentées ;
2. une **réalisation immédiate** : raccorder le siège au premier réseau virtuel (VPC) de NetCorp chez le fournisseur de cloud, avec la configuration type que ce dernier fournit : deux tunnels IPsec et BGP.

## Objectifs

- Expliquer les choix d'architecture d'un campus et d'un WAN modernes, et leurs limites.
- Décrire les plans de contrôle, de données et de politique de SD-Access et de SD-WAN.
- Raccorder un site à un cloud public par VPN, avec BGP et un fonctionnement actif/secours.

## Topologie (partie pratique)

![Topologie du lab 2.35](topology.svg)

<!-- labgen:resources:start -->
**5 nœuds** : 1 × PC virtuel (VPCS), 2 × Routeur IOL-XE 17.15, 1 × Routeur opérateur (IOL-XE), 1 × Serveur simulé (IOL-XE)  
**RAM estimée** : ~2.4 Go · Fichier EVE : [`eve/Lab-2-35-Architectures-cloud.zip`](eve/Lab-2-35-Architectures-cloud.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **PC-HQ** | eth0 | `10.2.20.10/24` | EDGE e0/0 |
| **EDGE** | Ethernet0/0 | `10.2.20.254/24` | PC-HQ eth0 |
| **EDGE** | Ethernet0/1 | `203.0.113.6/30` | INET e0/0 |
| **EDGE** | Loopback0 | `10.2.255.10/32` | Router-ID |
| **EDGE** | Tunnel1 | `169.254.10.2/30` | Tunnel 1 (actif) |
| **EDGE** | Tunnel2 | `169.254.11.2/30` | Tunnel 2 (secours) |
| **INET** | Ethernet0/0 | `203.0.113.5/30` | EDGE e0/1 |
| **INET** | Ethernet0/1 | `198.51.100.1/30` | CLOUD e0/0 |
| **INET** | Ethernet0/2 | `198.51.100.5/30` | CLOUD e0/1 |
| **CLOUD** | Ethernet0/0 | `198.51.100.2/30` | INET e0/1 |
| **CLOUD** | Ethernet0/1 | `198.51.100.6/30` | INET e0/2 |
| **CLOUD** | Ethernet0/2 | `172.31.0.1/24` | VM1 e0/0 |
| **CLOUD** | Tunnel1 | `169.254.10.1/30` | Tunnel 1 |
| **CLOUD** | Tunnel2 | `169.254.11.1/30` | Tunnel 2 |
| **VM1** | Ethernet0/0 | `172.31.0.10/24` | CLOUD e0/2 |
<!-- labgen:addressing:end -->

## Partie A : atelier de conception (papier)

**Tâche 1. Le campus.** Le campus de Paris passera de 800 à 2 500 postes sur quatre bâtiments.

1. Compare les architectures à deux niveaux (cœur fusionné), à trois niveaux et *fabric*. Laquelle recommandes-tu pour Paris, et pourquoi ?
2. Pour chaque niveau, quels mécanismes de haute disponibilité (liens et équipements redondants, EtherChannel, FHRP, SSO/NSF, empilement) ?
3. Où placer la frontière entre couche 2 et couche 3 ? Pourquoi les architectures modernes poussent-elles le routage jusqu'à l'accès ?

**Tâche 2. SD-Access.** Un intégrateur propose SD-Access pour le nouveau campus.

1. Décris les trois plans : contrôle (LISP), données (VXLAN), politique (TrustSec). Quel rôle joue chacun ?
2. Associe chaque rôle à sa fonction : *control plane node*, *border node*, *edge node*, *intermediate node*, contrôleur sans fil de la *fabric*.
3. Comment la *fabric* communique-t-elle avec le reste du réseau traditionnel (centre de données, Internet, anciens bâtiments) ? Où retrouves-tu le routeur de fusion du lab 2.33 ?
4. Qu'apporte Catalyst Center à SD-Access ? Peut-on faire du SD-Access sans lui ?

**Tâche 3. SD-WAN.** Les trente agences sont aujourd'hui en DMVPN (lab 2.21).

1. Décris les éléments d'une architecture SD-WAN Cisco : SD-WAN Manager, Controller, Validator, WAN Edge. Lesquels sont dans le plan de contrôle, de données, d'administration, d'orchestration ?
2. Que transportent OMP, les TLOC et les tunnels IPsec entre WAN Edges ?
3. Quels avantages par rapport au DMVPN ? Quelles limites (coûts, dépendance au contrôleur, compétences) ?

**Tâche 4. Catalyst Center et assurance.** Que font les flux de travail « traditionnels » (PnP, gestion des images, modèles de configuration) et les fonctions d'assurance assistées par IA (lignes de base apprises, détection d'anomalies, analyse de la cause) ? Que gagne une équipe de trois personnes ? Que risque-t-elle ?

**Tâche 5. Le cloud.**

1. Différence entre IaaS, PaaS et SaaS. Qui est responsable de quoi (modèle de responsabilité partagée) ?
2. Compare les raccordements possibles : VPN par Internet, liaison dédiée (type Direct Connect ou ExpressRoute), SD-WAN avec rampes d'accès vers le cloud, SASE. Pour quels besoins ?

**Tâche 6. La recommandation.** En une page, propose l'architecture cible de NetCorp (campus de Paris, agences, cloud) et un ordre de migration en trois étapes, avec les risques de chacune.

## Partie B : raccordement au cloud (pratique)

### Mise en place

1. Importe `eve/Lab-2-35-Architectures-cloud.zip` et démarre tous les nœuds.
2. CLOUD représente la passerelle VPN du fournisseur (deux extrémités publiques). Elle est déjà configurée : ne la modifie pas, sauf pour simuler une panne.
3. EDGE a son accès Internet et la PAT pour le LAN.

### La fiche du fournisseur

| Paramètre | Tunnel 1 | Tunnel 2 |
|---|---|---|
| Extrémité du fournisseur | `198.51.100.2` | `198.51.100.6` |
| Extrémité de NetCorp | `203.0.113.6` | `203.0.113.6` |
| Clé partagée | `Cloud!Tunnel1` | `Cloud!Tunnel2` |
| Adresse interne du fournisseur | `169.254.10.1/30` | `169.254.11.1/30` |
| Adresse interne de NetCorp | `169.254.10.2/30` | `169.254.11.2/30` |
| IKE | IKEv2, AES-CBC 256, SHA-256, groupe DH 14 | Idem |
| IPsec | ESP AES 256, HMAC SHA-256, mode tunnel, PFS groupe 14, durée 3 600 s | Idem |
| DPD | 10 s, 3 essais | Idem |
| BGP | AS du fournisseur 64512 ; *keepalive* 10 s, *hold* 30 s ; au plus 100 préfixes reçus du client | Idem |
| Préfixe du VPC | `172.31.0.0/16` | |

### Règles

- NetCorp (AS 65001) annonce seulement `10.2.0.0/16`, par une route d'ancrage.
- Le tunnel 1 est **actif**, le tunnel 2 **de secours**, dans les deux sens.
- MTU des tunnels 1 400 octets, MSS 1 360.

### Tâches

**Tâche 7.** Configure IKEv2 et les deux tunnels sur EDGE. Vérifie les deux SA IKEv2 et les compteurs IPsec. Pingue `169.254.10.1` et `169.254.11.1`.

**Tâche 8.** Configure BGP sur les deux tunnels. Quels préfixes EDGE reçoit-il, et lesquels annonce-t-il ? Depuis PC-HQ, pingue VM1 (`172.31.0.10`).

**Tâche 9.** Rends le tunnel 1 actif dans les deux sens : *local preference* en entrée, *AS-path prepend* en sortie vers le tunnel 2. Vérifie sur EDGE **et** sur CLOUD (`show ip bgp`). Pourquoi faut-il agir dans les deux sens ?

**Tâche 10.** Lance un *ping* continu de PC-HQ vers VM1, puis éteins `Ethernet0/0` de CLOUD (panne de l'extrémité 1). Combien de paquets perds-tu ? Quel mécanisme détecte la panne en premier ? Rallume l'interface : le trafic revient-il sur le tunnel 1 ?

**Tâche 11.** *(Papier)* Pourquoi BGP plutôt que des routes statiques ? Pourquoi des adresses `169.254.0.0/16` dans les tunnels ? Que se passe-t-il si NetCorp annonce plus de 100 préfixes ? Pourquoi les deux tunnels n'utilisent-ils pas, ici, l'ECMP ?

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
> - **SD-WAN** ([fiche](../../docs/fiches/sdwan.md))
>   - Un WAN Edge ne joint rien sans **heure juste** et certificat valide : la première vérification est `show clock` et `show sdwan control connections` (colonne *state* et *error* : `CRTVERFL`, `DCONFAIL`, `BIDNTVRFD`).
>   - Le `system-ip` est une identité, pas une adresse routée ; le `site-id` doit être le même sur tous les routeurs d'un site (sinon pas de tunnel IPsec entre eux… ce qui est voulu) et différent entre sites.
>   - Une couleur **privée** suppose une connectivité directe entre les TLOC ; derrière un NAT, utilise une couleur publique ou `restrict` ; sinon les BFD restent `down` (`show sdwan bfd sessions`).
>   - Une politique centralisée s'applique à une **liste de sites** et ne fait rien sans activation (`activate`) ; et une politique de contrôle (vSmart) qui filtre les TLOC coupe le plan de données en silence.
> - **BGP** ([fiche](../../docs/fiches/bgp.md))
>   - Session eBGP entre loopbacks : `ebgp-multihop` (ou `ttl-security hops`) **et** une route vers la loopback du voisin, sinon la session reste `Idle`/`Active`.
>   - Session iBGP : les deux routeurs doivent se joindre par l'IGP et `update-source Loopback0` doit être des **deux** côtés ; sinon le TCP arrive d'une autre adresse et est refusé.
>   - Une route iBGP sans `next-hop-self` garde le prochain saut eBGP : apparaît dans `show ip bgp` avec `r` ou sans `>`, invalide tant que le prochain saut n'est pas joignable.
>   - Règle de *split horizon* iBGP : une route apprise d'un pair iBGP n'est pas renvoyée aux autres pairs iBGP ; il faut un maillage complet, des réflecteurs ou une confédération.
> - **IPsec, IKEv2 et VTI** ([fiche](../../docs/fiches/ipsec.md))
>   - Une crypto map ne monte le tunnel qu'au premier paquet **intéressant** (ACL) : `show crypto isakmp sa` vide avant un ping n'est pas une panne.
>   - Les ACL de crypto map doivent être **miroirs** exacts des deux côtés ; un `any` d'un côté et un sous-réseau de l'autre = phase 2 échoue (`proxy identities not supported`).
>   - Le NAT s'applique avant IPsec : exclure le trafic VPN de l'ACL de NAT (`deny ip LAN-A LAN-B` en tête), sinon les paquets sont traduits et ne correspondent plus à l'ACL de chiffrement.
>   - VTI : le trafic est décidé par le **routage** (route statique ou IGP vers le tunnel), plus par une ACL ; oublier la route = tunnel up, rien ne passe.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus (partie B)

| Commande | Résultat attendu |
|---|---|
| `show crypto ikev2 sa` (EDGE) | Deux SA `READY`, vers `198.51.100.2` et `198.51.100.6` |
| `show ip bgp summary` (EDGE) | Deux voisins établis, 1 préfixe reçu de chacun |
| `show ip bgp 172.31.0.0` (EDGE) | Meilleur chemin par `169.254.10.1` (*local preference* 200) |
| `show ip bgp 10.2.0.0` (CLOUD) | Deux chemins ; meilleur par `169.254.10.2` (chemin d'AS le plus court) |
| `ping 172.31.0.10` (PC-HQ) | OK ; `trace` par `169.254.10.1` |
| Panne de l'extrémité 1 | Bascule sur le tunnel 2 en moins de 40 s ; retour au tunnel 1 après le rétablissement |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show crypto ikev2 sa` (EDGE) → Deux SA `READY`, vers `198.51.100.2` et `198.51.100.6`
> - [ ] `show ip bgp summary` (EDGE) → Deux voisins établis, 1 préfixe reçu de chacun
> - [ ] `show ip bgp 172.31.0.0` (EDGE) → Meilleur chemin par `169.254.10.1` (*local preference* 200)
> - [ ] `show ip bgp 10.2.0.0` (CLOUD) → Deux chemins ; meilleur par `169.254.10.2` (chemin d'AS le plus court)
> - [ ] `ping 172.31.0.10` (PC-HQ) → OK ; `trace` par `169.254.10.1`
> - [ ] Panne de l'extrémité 1 → Bascule sur le tunnel 2 en moins de 40 s ; retour au tunnel 1 après le rétablissement
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Architectures à deux et trois niveaux · *fabric* · haute disponibilité (redondance, FHRP, SSO/NSF) · SD-Access (LISP, VXLAN, SGT) · SD-WAN (Manager, Controller, Validator, WAN Edge, OMP, TLOC) · Catalyst Center · modèles de cloud ; en pratique : VPN IPsec double tunnel vers un fournisseur cloud · BGP sur les tunnels · actif/secours par *local preference* et *AS-path prepend*.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 7 : deux tunnels, une seule adresse locale</summary>

Les deux tunnels partent de la même adresse (`203.0.113.6`) vers deux extrémités différentes : un seul *keyring* avec deux pairs (deux clés), et un profil IKEv2 qui reconnaît les deux identités.
</details>

<details>
<summary>Tâche 9 : dans quel sens agit chaque attribut</summary>

La *local preference* choisit le chemin **sortant** d'EDGE (vers le cloud). Pour influencer le chemin **entrant** (du cloud vers NetCorp), il faut modifier ce que le fournisseur reçoit : le chemin d'AS.
</details>

## Pour aller plus loin

- Ajoute un second site (Lyon) raccordé au même VPC, et observe le transit entre les sites par le cloud : est-ce souhaitable ?
- Remplace les deux tunnels par une liaison dédiée simulée, avec BFD, en gardant les tunnels en secours.
- Le Tome 3 construit SD-WAN (labs 3.11 à 3.14) et une *fabric* LISP/VXLAN (lab 3.27).

## Questions d'entretien

1. Différence entre une architecture à deux et à trois niveaux ?
2. Quels sont les plans de SD-Access, et quels protocoles les portent ?
3. Quels sont les composants de SD-WAN Cisco ?
4. Comment raccorder un site à un cloud public ? Avantages et limites de chaque solution ?
5. Comment rendre un lien actif et l'autre de secours avec BGP, dans les deux sens ?
6. Qu'est-ce que le modèle de responsabilité partagée ?

## Solution

[SOLUTION.md](SOLUTION.md) et la configuration d'[EDGE](configs/solution/EDGE.cfg).
