# Lab 3.14 · SD-WAN Cisco : groupes de configuration, accès Internet local et QoS

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 5 h |
| **Blueprint** | CCIE EI v1.1 2.2.d (modèles de configuration), 2.2.f (politiques localisées, QoS) ; ENCOR v1.2 1.2 |
| **Prérequis** | Lab 3.13 (dans le **même** lab EVE), lab 2.24 (QoS) |
| **Technologies** | Groupes de configuration (profils système, transport et service, variables par équipement), déploiement et dérive de configuration ; accès Internet direct (DIA) : NAT sur le transport, route de service vers le VPN 0, `ip nat route vrf` ; politique localisée de QoS : classes de transfert, files, LLQ, lissage, classification par DSCP, API REST de SD-WAN Manager (session, jeton XSRF, état contre intention, tâches asynchrones) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Groupes de configuration (profils système, transport et service, variables par équipement) · déploiement et dérive de configuration ; accès Internet direct (DIA) : NAT sur le transport · route de service vers le VPN 0 · `ip nat route vrf` ; politique localisée de QoS : classes de transfert · files · LLQ · lissage · classification par DSCP · API REST de SD-WAN Manager (session, jeton XSRF, état contre intention, tâches asynchrones)
> - **Points du blueprint** : CCIE EI v1.1 2.2.d (modèles de configuration), 2.2.f (politiques localisées, QoS) ; ENCOR v1.2 1.2
> - **Avant de commencer** : Lab 3.13 (dans le **même** lab EVE), lab 2.24 (QoS)
> - **Au programme** : 11 tâches, 8 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 20 · P2 ≈ 1 h 20 · P3 ≈ 1 h 20 · P4 ≈ 55 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [QoS](../../docs/fiches/qos.md) · [SD-WAN](../../docs/fiches/sdwan.md) · [NAT / PAT](../../docs/fiches/nat.md) · [IPsec, IKEv2 et VTI](../../docs/fiches/ipsec.md) · [VRF-Lite et segmentation](../../docs/fiches/vrf.md) · [Automatisation](../../docs/fiches/automatisation.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Bordeaux est la première d'une longue série d'agences : NetCorp ne veut plus configurer ses routeurs un par un, ni même modèle par modèle, mais avec les **groupes de configuration** de SD-WAN Manager, où une agence se décrit une fois et ne diffère des autres que par quelques variables.

Deux besoins arrivent avec : l'agence doit sortir sur **Internet directement** (sans remonter à Paris), et la voix doit rester prioritaire sur son unique lien de 20 Mbit/s.

## Objectifs

- Décrire un type de site par un groupe de configuration et le déployer.
- Mettre en place l'accès Internet local d'un VPN de service.
- Construire une QoS de bout en bout : classification au LAN, files sur le WAN, lissage.
- Lire la configuration générée et repérer une dérive.

## Topologie

Celle du [lab 3.12](../3.12-sdwan-wan-edges/) : continue dans le même lab EVE.

![Topologie du lab 3.14](topology.svg)

<!-- labgen:resources:start -->
**13 nœuds** : 1 × Linux Lubuntu 20.04 (bureau), 1 × SD-WAN Manager 20.9, 1 × SD-WAN Validator 20.9, 1 × SD-WAN Controller 20.9, 1 × Routeur IOL-XE 17.15, 2 × Routeur opérateur (IOL-XE), 3 × Catalyst 8000V 17.9.4a, 3 × PC virtuel (VPCS)  
**RAM estimée** : ~37.3 Go · Fichier EVE : [`eve/Lab-3-14-SDWAN-ConfigGroups.zip`](eve/Lab-3-14-SDWAN-ConfigGroups.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

Celui du lab 3.12. `198.51.100.1` (Loopback1 d'INET) représente Internet.

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **ADM** | e0 | `192.168.255.100/24` | VPN512 (réseau) |
| **VMANAGE** | eth0 | `172.16.0.1/24` | VPN0 (réseau) |
| **VMANAGE** | eth1 | `192.168.255.1/24` | VPN512 (réseau) |
| **VBOND** | eth0 | `192.168.255.2/24` | VPN512 (réseau) |
| **VBOND** | ge0/0 | `172.16.0.2/24` | VPN0 (réseau) |
| **VSMART** | eth0 | `172.16.0.3/24` | VPN0 (réseau) |
| **VSMART** | eth1 | `192.168.255.3/24` | VPN512 (réseau) |
| **DC-RTR** | Ethernet0/0 | `172.16.0.254/24` | VPN0 (réseau) |
| **DC-RTR** | Ethernet0/1 | `100.64.0.2/30` | INET e0/0 |
| **DC-RTR** | Ethernet0/2 | `10.200.0.2/30` | MPLS e0/0 |
| **INET** | Ethernet0/0 | `100.64.0.1/30` | DC-RTR e0/1 |
| **INET** | Ethernet0/1 | `100.64.1.1/30` | EDGE-LYO Gi1 |
| **INET** | Ethernet0/2 | `100.64.2.1/30` | EDGE-PAR Gi1 |
| **INET** | Ethernet0/3 | `100.64.11.1/30` | EDGE-BDX Gi1 |
| **MPLS** | Ethernet0/0 | `10.200.0.1/30` | DC-RTR e0/2 |
| **MPLS** | Ethernet0/1 | `10.200.1.1/30` | EDGE-LYO Gi2 |
| **MPLS** | Ethernet0/2 | `10.200.2.1/30` | EDGE-PAR Gi2 |
| **EDGE-LYO** | GigabitEthernet1 | `100.64.1.2/30` | INET e0/1 |
| **EDGE-LYO** | GigabitEthernet2 | `10.200.1.2/30` | MPLS e0/1 |
| **EDGE-LYO** | GigabitEthernet3 | `10.101.10.1/24` | PC-LYO eth0 |
| **EDGE-PAR** | GigabitEthernet1 | `100.64.2.2/30` | INET e0/2 |
| **EDGE-PAR** | GigabitEthernet2 | `10.200.2.2/30` | MPLS e0/2 |
| **EDGE-PAR** | GigabitEthernet3 | `10.102.10.1/24` | PC-PAR eth0 |
| **EDGE-BDX** | GigabitEthernet1 | `100.64.11.2/30` | INET e0/3 |
| **EDGE-BDX** | GigabitEthernet3 | `10.111.10.1/24` | PC-BDX eth0 |
| **PC-LYO** | eth0 | `10.101.10.10/24` | EDGE-LYO Gi3 |
| **PC-PAR** | eth0 | `10.102.10.10/24` | EDGE-PAR Gi3 |
| **PC-BDX** | eth0 | `10.111.10.10/24` | EDGE-BDX Gi3 |
<!-- labgen:addressing:end -->

| Classe | DSCP | File | Traitement sur le WAN de Bordeaux |
|---|---|---|---|
| VOIX | EF (46) | 0 | Prioritaire (LLQ), limitée à 20 % |
| CRITIQUE | AF31 (26) | 1 | 30 % de la bande restante |
| DEFAUT | le reste | 2 | 70 % de la bande restante, WRED |
| Lissage | | | 20 Mbit/s sur Gi1 |

## Mise en place

1. Reprends le lab EVE du 3.13 dans son état final.
2. Détache le modèle CLI d'EDGE-BDX (lab 3.12, tâche 9) : un routeur ne peut pas être géré à la fois par un modèle et par un groupe de configuration.

## Tâches

### Partie 1 : le groupe de configuration

**Tâche 1.** Dans **Configuration > Configuration Groups**, crée le groupe `AGENCES` (assistant *Create Configuration Group*) : profil système (organisation, Validator, NTP), profil de transport (Gi1 en `biz-internet`, route par défaut), profil de service (VPN 10, Gi3). Paramètre en **variables** tout ce qui change d'une agence à l'autre. Lesquelles ?

**Tâche 2.** Associe EDGE-BDX au groupe, renseigne ses variables et déploie. Compare `show running-config` avant et après : qu'a généré SD-WAN Manager ? Vérifie que BFD, OMP et le VPN 10 fonctionnent toujours.

**Tâche 3.** Modifie à la main la description de Gi3 sur EDGE-BDX. Que signale SD-WAN Manager ? Que devient la modification au prochain déploiement ?

### Partie 2 : l'accès Internet local

**Tâche 4.** Depuis PC-BDX, `ping 198.51.100.1`. Échec : pourquoi ?

**Tâche 5.** Dans le groupe : NAT sur l'interface de transport, et dans le VPN 10 une route `0.0.0.0/0` vers le VPN 0 (NAT). Redéploie. Refais le *ping*, puis lis `show ip nat translations` et `show ip route vrf 10` sur EDGE-BDX. Le trafic vers `10.101.10.10` part-il aussi en local ?

**Tâche 6.** *(Papier)* Avec la politique hub-and-spoke du lab 3.13, que faudrait-il pour que le trafic Internet de Bordeaux passe **par Paris** (pare-feu central) au lieu de sortir en local ? Avantages et risques de chaque choix ?

### Partie 3 : la QoS

**Tâche 7.** Crée une politique localisée : trois classes de transfert (VOIX en file 0, CRITIQUE en file 1, DEFAUT en file 2), une carte QoS (*QoS map*) avec les pourcentages du tableau, et une classification par DSCP. Applique-la à EDGE-BDX (QoS map sur Gi1, classification en entrée de Gi3), avec un lissage de 20 Mbit/s sur Gi1.

**Tâche 8.** Depuis EDGE-PAR, envoie du trafic marqué vers Bordeaux (`ping vrf 10 10.111.10.10 tos 184 repeat 100`). Sur EDGE-BDX, lis `show policy-map interface GigabitEthernet1` et `show sdwan policy qos-map-info`. Pourquoi les compteurs de la file 0 n'augmentent-ils pas avec ce *ping* ? Comment le faire apparaître dans la file 0 de Bordeaux ?

**Tâche 9.** *(Papier)* Le DSCP du paquet d'origine est-il visible par les routeurs de l'opérateur entre deux sites ? Que fait le SD-WAN de l'en-tête externe ?

### Partie 4 : l'API de SD-WAN Manager (complément CCIE EI 5.3.a)

**Tâche 10.** Depuis ADM, sans l'interface graphique : authentifie-toi auprès de SD-WAN Manager (`POST /j_security_check`, puis le jeton XSRF de `GET /dataservice/client/token`), et liste les équipements (`GET /dataservice/device`), les sessions BFD d'EDGE-BDX (`/dataservice/device/bfd/sessions`) et ses interfaces (`/dataservice/device/interface`). Fais-le une fois avec Postman ou `curl` (en gardant le cookie de session), puis avec le script [`sdwan_api.py`](configs/solution/ADM/sdwan_api.py). Pourquoi deux étapes d'authentification ? Que se passe-t-il si tu oublies l'en-tête `X-XSRF-TOKEN` sur un `GET` ? Et sur un `POST` ?

**Tâche 11.** Modifie la description de `GigabitEthernet3` d'EDGE-BDX **par l'API**, à travers le groupe de configuration (profil *service*, parcelle d'interface Ethernet : `GET` de la parcelle, `PUT` avec la description modifiée, puis déploiement du groupe). Vérifie sur EDGE-BDX. Quelle différence entre les points d'entrée `/dataservice/device/...` (lecture d'état) et `/dataservice/v1/config-group/...` (configuration) ? Que renvoie l'API quand le déploiement est encore en cours, et comment suit-on une tâche asynchrone ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **QoS** ([fiche](../../docs/fiches/qos.md))
>   - `priority` (LLQ) **police** la classe à la bande passante indiquée en cas de congestion : une voix dimensionnée trop juste perd des paquets en pointe ; `bandwidth` ne limite pas.
>   - La QoS en sortie d'un routeur n'agit qu'en **congestion** : sur une interface Gigabit reliée à un lien opérateur de 20 Mb/s, il faut un `shape average 20000000` parent, puis la politique d'ordonnancement en enfant (QoS hiérarchique).
>   - `match dscp ef` dans une classe ne sert à rien si rien ne **marque** à la frontière de confiance ; et un switch d'accès remet souvent DSCP à 0 (`mls qos` non configuré ou `trust` absent).
>   - L'ordre des classes dans la `policy-map` compte pour la classification (première correspondance) ; `class-default` reçoit tout le reste et ne doit pas être oubliée dans le partage (`bandwidth remaining percent`).
>   - Le marquage d'un tunnel GRE/IPsec copie le ToS vers l'en-tête externe par défaut (`qos pre-classify` pour classer sur l'en-tête interne après chiffrement).
>   - `police` avec `conform-action transmit exceed-action drop` sans `violate-action` : en mode à deux couleurs (seau unique), tout ce qui dépasse le CIR + Bc est jeté ; dimensionne Bc à CIR/8 au moins pour TCP.
> - **SD-WAN** ([fiche](../../docs/fiches/sdwan.md))
>   - Un WAN Edge ne joint rien sans **heure juste** et certificat valide : la première vérification est `show clock` et `show sdwan control connections` (colonne *state* et *error* : `CRTVERFL`, `DCONFAIL`, `BIDNTVRFD`).
>   - Le `system-ip` est une identité, pas une adresse routée ; le `site-id` doit être le même sur tous les routeurs d'un site (sinon pas de tunnel IPsec entre eux… ce qui est voulu) et différent entre sites.
>   - Une couleur **privée** suppose une connectivité directe entre les TLOC ; derrière un NAT, utilise une couleur publique ou `restrict` ; sinon les BFD restent `down` (`show sdwan bfd sessions`).
>   - Une politique centralisée s'applique à une **liste de sites** et ne fait rien sans activation (`activate`) ; et une politique de contrôle (vSmart) qui filtre les TLOC coupe le plan de données en silence.
> - **NAT / PAT** ([fiche](../../docs/fiches/nat.md))
>   - Sans `ip nat inside` **et** `ip nat outside` sur les bonnes interfaces, la règle existe mais rien n'est traduit : `show ip nat statistics` montre les interfaces.
>   - L'ACL du NAT décrit le trafic à traduire : avec `permit ip any any`, le trafic entre LAN internes passe aussi par le NAT ; exclure les réseaux internes (`deny`) avant le `permit`.
>   - `ip nat inside source list 1 interface e0/0 overload` : sans `overload`, un seul hôte à la fois sort (NAT dynamique un pour un sur une adresse).
>   - Une traduction en cours bloque la suppression de la règle (`%Dynamic mapping in use`) : `clear ip nat translation *` d'abord.
> - **IPsec, IKEv2 et VTI** ([fiche](../../docs/fiches/ipsec.md))
>   - Une crypto map ne monte le tunnel qu'au premier paquet **intéressant** (ACL) : `show crypto isakmp sa` vide avant un ping n'est pas une panne.
>   - Les ACL de crypto map doivent être **miroirs** exacts des deux côtés ; un `any` d'un côté et un sous-réseau de l'autre = phase 2 échoue (`proxy identities not supported`).
>   - Le NAT s'applique avant IPsec : exclure le trafic VPN de l'ACL de NAT (`deny ip LAN-A LAN-B` en tête), sinon les paquets sont traduits et ne correspondent plus à l'ACL de chiffrement.
>   - VTI : le trafic est décidé par le **routage** (route statique ou IGP vers le tunnel), plus par une ACL ; oublier la route = tunnel up, rien ne passe.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| Configuration Groups > AGENCES | EDGE-BDX `Deployed`, `In Sync` |
| `ping 198.51.100.1` (PC-BDX) | OK |
| `show ip nat translations` (EDGE-BDX) | `10.111.10.10` traduit en `100.64.11.2` |
| `show ip route vrf 10` (EDGE-BDX) | `0.0.0.0/0` en `n` (NAT) vers la table globale ; réseaux des sites en `m` (OMP) |
| `show policy-map interface GigabitEthernet1` (EDGE-BDX) | Lissage à 20 Mbit/s, classes VOIX, CRITIQUE et DEFAUT |
| `python3 sdwan_api.py devices` (ADM) | Les trois WAN Edges et les contrôleurs, `reachable` |
| `python3 sdwan_api.py bfd EDGE-BDX` | Les sessions BFD par couleur, état `up` |
| `show interfaces description` (EDGE-BDX, après la tâche 11) | La description poussée par l'API |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] Configuration Groups > AGENCES → EDGE-BDX `Deployed`, `In Sync`
> - [ ] `ping 198.51.100.1` (PC-BDX) → OK
> - [ ] `show ip nat translations` (EDGE-BDX) → `10.111.10.10` traduit en `100.64.11.2`
> - [ ] `show ip route vrf 10` (EDGE-BDX) → `0.0.0.0/0` en `n` (NAT) vers la table globale ; réseaux des sites en `m` (OMP)
> - [ ] `show policy-map interface GigabitEthernet1` (EDGE-BDX) → Lissage à 20 Mbit/s, classes VOIX, CRITIQUE et DEFAUT
> - [ ] `python3 sdwan_api.py devices` (ADM) → Les trois WAN Edges et les contrôleurs, `reachable`
> - [ ] `python3 sdwan_api.py bfd EDGE-BDX` → Les sessions BFD par couleur, état `up`
> - [ ] `show interfaces description` (EDGE-BDX, après la tâche 11) → La description poussée par l'API
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Groupes de configuration (profils système, transport et service, variables par équipement) · déploiement et dérive de configuration ; accès Internet direct (DIA) : NAT sur le transport · route de service vers le VPN 0 · `ip nat route vrf` ; politique localisée de QoS : classes de transfert · files · LLQ · lissage · classification par DSCP · API REST de SD-WAN Manager (session, jeton XSRF, état contre intention, tâches asynchrones).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 8 : dans quel sens ?</summary>

La QoS de sortie s'applique au trafic qui **quitte** EDGE-BDX par Gi1. Les *pings* reçus de Paris entrent par Gi1 ; ce sont les **réponses** de PC-BDX qui en sortent, avec le marquage que leur donne PC-BDX… ou la classification de Gi3.
</details>

## Pour aller plus loin

- Ajoute un second site au groupe `AGENCES` (un nouveau C8000V) : combien de temps pour le raccorder ?
- Remplace l'accès direct par une politique de données centralisée `nat use-vpn 0` restreinte à certaines applications.
- Ajoute un pare-feu de site (politique de sécurité SD-WAN : *zone-based firewall*) devant l'accès Internet de Bordeaux.

## Questions d'entretien

1. Modèles de fonctions, modèles d'équipement, groupes de configuration : quelles différences ?
2. Qu'est-ce qu'une variable d'équipement, et pourquoi en limiter le nombre ?
3. Comment fonctionne l'accès Internet direct sur un routeur SD-WAN ?
4. Que deviennent les marquages DSCP dans les tunnels IPsec du SD-WAN ?
5. Pourquoi lisser l'interface WAN d'une agence ?
6. Qu'est-ce qu'une dérive de configuration, et comment SD-WAN Manager la traite-t-il ?

## Solution

[SOLUTION.md](SOLUTION.md) et la [configuration générée d'EDGE-BDX](configs/solution/EDGE-BDX.cfg).
