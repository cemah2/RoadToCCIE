# Lab 3.13 · SD-WAN Cisco : politiques centralisées (contrôle, données, routage applicatif)

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 4 h |
| **Blueprint** | CCIE EI v1.1 2.2.e (politiques centralisées : contrôle, données, routage selon l'application) ; ENCOR v1.2 1.2 |
| **Prérequis** | Lab 3.12 (dans le **même** lab EVE) |
| **Technologies** | Politique centralisée de SD-WAN Manager : listes (VPN, sites, TLOC, préfixes), politique de topologie *hub-and-spoke* (politique de contrôle `out`), politique de données `from-service` (filtrage), routage applicatif (AAR) avec classe de SLA et couleur préférée ; activation sur le Controller ; vérifications `show sdwan policy`, `service-path`, `app-route stats` |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Politique centralisée de SD-WAN Manager : listes (VPN, sites, TLOC, préfixes) · politique de topologie *hub-and-spoke* (politique de contrôle `out`) · politique de données `from-service` (filtrage) · routage applicatif (AAR) avec classe de SLA et couleur préférée ; activation sur le Controller ; vérifications `show sdwan policy` · `service-path` · `app-route stats`
> - **Points du blueprint** : CCIE EI v1.1 2.2.e (politiques centralisées : contrôle, données, routage selon l'application) ; ENCOR v1.2 1.2
> - **Avant de commencer** : Lab 3.12 (dans le **même** lab EVE)
> - **Au programme** : 8 tâches, 5 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 30 · P2 ≈ 1 h 00 · P3 ≈ 1 h 30 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [SD-WAN](../../docs/fiches/sdwan.md) · [IPsec, IKEv2 et VTI](../../docs/fiches/ipsec.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Les trois sites communiquent en maillage complet (lab 3.12). NetCorp veut maintenant **piloter** son WAN depuis SD-WAN Manager, sans toucher aux routeurs :

- les agences (Lyon, Bordeaux) ne se parlent que **par Paris**, où sera bientôt le pare-feu central ;
- Bordeaux n'a pas le droit de lancer des *pings* vers Lyon (règle d'exemple : un filtrage par la fabric) ;
- entre Lyon et Paris, le trafic sensible (ici ICMP, faute d'application réelle dans le lab) passe par **MPLS** tant que MPLS respecte un SLA, et bascule sur Internet sinon.

## Objectifs

- Construire une politique centralisée et l'activer sur le Controller.
- Distinguer politique de **contrôle** (ce que voient les routeurs) et politique de **données** (ce que font les paquets).
- Mettre en place un routage applicatif fondé sur les mesures BFD, et le voir basculer.

## Topologie

Celle du [lab 3.12](../3.12-sdwan-wan-edges/) : continue dans le même lab EVE.

![Topologie du lab 3.13](topology.svg)

<!-- labgen:resources:start -->
**13 nœuds** : 1 × Linux Lubuntu 20.04 (bureau), 1 × SD-WAN Manager 20.9, 1 × SD-WAN Validator 20.9, 1 × SD-WAN Controller 20.9, 1 × Routeur IOL-XE 17.15, 2 × Routeur opérateur (IOL-XE), 3 × Catalyst 8000V 17.9.4a, 3 × PC virtuel (VPCS)  
**RAM estimée** : ~37.3 Go · Fichier EVE : [`eve/Lab-3-13-SDWAN-Politiques.zip`](eve/Lab-3-13-SDWAN-Politiques.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

Celui du lab 3.12.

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

| Élément de la politique | Valeur |
|---|---|
| Hub | Site 2 (Paris) ; TLOC `10.255.1.2` en `biz-internet` et `mpls` |
| Spokes | Sites 1 (Lyon) et 11 (Bordeaux) |
| Classe de SLA `SLA-CRITIQUE` | Pertes 2 %, latence 150 ms, gigue 30 ms |
| AAR | ICMP du VPN 10, couleur préférée `mpls`, sur les sites 1 et 2 |
| Filtrage | ICMP de `10.111.10.0/24` (Bordeaux) vers `10.101.10.0/24` (Lyon) : refusé et compté |

## Mise en place

1. Reprends le lab EVE du 3.12 dans son état final.
2. Les politiques centralisées sont appliquées par le **Controller** : il doit être géré par SD-WAN Manager. Crée un modèle CLI à partir de la configuration de VSMART et attache-le (comme EDGE-BDX à la tâche 9 du lab 3.12).

## Tâches

### Partie 1 : la topologie

**Tâche 1.** Relève l'état de départ sur EDGE-LYO : `show sdwan bfd sessions`, `show sdwan omp routes vrf 10`, puis `trace 10.111.10.10` depuis PC-LYO.

**Tâche 2.** Dans **Configuration > Policies > Centralized Policy**, crée les listes (VPN 10, sites, TLOC du hub), puis une politique de **topologie hub-and-spoke** pour le VPN 10. Ajoute-la à une politique centralisée `NETCORP-CENTRALE` et active-la. Refais les relevés de la tâche 1. Qu'est-ce qui a changé, et sur quel équipement la politique agit-elle ?

**Tâche 3.** Sur VSMART : `show running-config policy` et `show running-config apply-policy`. Pourquoi la politique est-elle appliquée en `out` sur les spokes, et pourquoi Paris n'est-il pas concerné ?

### Partie 2 : le filtrage

**Tâche 4.** Ajoute une politique de **données** qui refuse et compte l'ICMP de Bordeaux vers Lyon, appliquée au site 11 en `from-service`. Vérifie depuis PC-BDX (`ping 10.101.10.10`, `ping 10.102.10.10`), puis `show sdwan policy from-vsmart` et `show sdwan policy data-policy-filter` sur EDGE-BDX.

**Tâche 5.** Où s'exécute une politique de données centralisée : sur le Controller ou sur le routeur ? Que se passerait-il pour ce filtrage si le Controller tombait ?

### Partie 3 : le routage applicatif

**Tâche 6.** Crée la classe de SLA `SLA-CRITIQUE` et une politique AAR qui envoie l'ICMP du VPN 10 sur `mpls` tant que le SLA est respecté, appliquée aux sites 1 et 2. Vérifie avec `show sdwan policy service-path vpn 10 interface GigabitEthernet3 source-ip 10.101.10.10 dest-ip 10.102.10.10 protocol 1 all` sur EDGE-LYO, et `show sdwan app-route stats`.

**Tâche 7.** *(EVE-NG Pro)* Sur le lien EDGE-LYO–MPLS, ajoute 10 % de pertes (qualité de lien). Combien de temps avant que l'ICMP bascule sur `biz-internet` ? Pourquoi ce délai ? Retire les pertes : combien de temps pour revenir ?

**Tâche 8.** *(Papier)* Différences entre politique centralisée et politique localisée ? Que changerait une politique de topologie **par région** (régions et sous-régions de 20.7 et suivantes) ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **SD-WAN** ([fiche](../../docs/fiches/sdwan.md))
>   - Un WAN Edge ne joint rien sans **heure juste** et certificat valide : la première vérification est `show clock` et `show sdwan control connections` (colonne *state* et *error* : `CRTVERFL`, `DCONFAIL`, `BIDNTVRFD`).
>   - Le `system-ip` est une identité, pas une adresse routée ; le `site-id` doit être le même sur tous les routeurs d'un site (sinon pas de tunnel IPsec entre eux… ce qui est voulu) et différent entre sites.
>   - Une couleur **privée** suppose une connectivité directe entre les TLOC ; derrière un NAT, utilise une couleur publique ou `restrict` ; sinon les BFD restent `down` (`show sdwan bfd sessions`).
>   - Une politique centralisée s'applique à une **liste de sites** et ne fait rien sans activation (`activate`) ; et une politique de contrôle (vSmart) qui filtre les TLOC coupe le plan de données en silence.
>   - DIA : NAT sur l'interface transport **et** une route par défaut dans la VPN de service vers VPN 0 (`ip route vrf 1 0.0.0.0 0.0.0.0 vpn 0`) ; l'un sans l'autre = pas d'Internet local.
> - **IPsec, IKEv2 et VTI** ([fiche](../../docs/fiches/ipsec.md))
>   - Une crypto map ne monte le tunnel qu'au premier paquet **intéressant** (ACL) : `show crypto isakmp sa` vide avant un ping n'est pas une panne.
>   - Les ACL de crypto map doivent être **miroirs** exacts des deux côtés ; un `any` d'un côté et un sous-réseau de l'autre = phase 2 échoue (`proxy identities not supported`).
>   - Le NAT s'applique avant IPsec : exclure le trafic VPN de l'ACL de NAT (`deny ip LAN-A LAN-B` en tête), sinon les paquets sont traduits et ne correspondent plus à l'ACL de chiffrement.
>   - VTI : le trafic est décidé par le **routage** (route statique ou IGP vers le tunnel), plus par une ACL ; oublier la route = tunnel up, rien ne passe.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show sdwan bfd sessions` (EDGE-LYO), après la tâche 2 | Sessions vers Paris seulement |
| `show sdwan omp routes vrf 10` (EDGE-LYO) | `10.111.10.0/24` avec les TLOC de `10.255.1.2` |
| `trace 10.111.10.10` (PC-LYO) | Passe par `10.102.10.1` (EDGE-PAR) |
| `ping 10.101.10.10` (PC-BDX) | Échec ; compteur `ICMP-BDX-LYO` qui augmente |
| `show sdwan policy service-path …` (EDGE-LYO) | `Remote: 10.255.1.2 mpls` ; `biz-internet` après dégradation |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show sdwan bfd sessions` (EDGE-LYO), après la tâche 2 → Sessions vers Paris seulement
> - [ ] `show sdwan omp routes vrf 10` (EDGE-LYO) → `10.111.10.0/24` avec les TLOC de `10.255.1.2`
> - [ ] `trace 10.111.10.10` (PC-LYO) → Passe par `10.102.10.1` (EDGE-PAR)
> - [ ] `ping 10.101.10.10` (PC-BDX) → Échec ; compteur `ICMP-BDX-LYO` qui augmente
> - [ ] `show sdwan policy service-path …` (EDGE-LYO) → `Remote: 10.255.1.2 mpls` ; `biz-internet` après dégradation
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Politique centralisée de SD-WAN Manager : listes (VPN, sites, TLOC, préfixes) · politique de topologie *hub-and-spoke* (politique de contrôle `out`) · politique de données `from-service` (filtrage) · routage applicatif (AAR) avec classe de SLA et couleur préférée ; activation sur le Controller ; vérifications `show sdwan policy` · `service-path` · `app-route stats`.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 2 : qui reçoit quoi</summary>

Une politique de contrôle centralisée ne touche **jamais** les routeurs : le Controller modifie ce qu'il **annonce** (routes, TLOC). Si un spoke ne reçoit que les TLOC du hub, il ne monte plus de tunnel vers les autres spokes.
</details>

## Pour aller plus loin

- Remplace le hub-and-spoke global par une topologie **par VPN** : le VPN 10 en hub-and-spoke, un VPN 20 en maillage.
- Ajoute une politique de données qui envoie le trafic Internet de Bordeaux vers Paris (*service chaining* ou TLOC du hub) : prélude au lab 3.14.
- Écris la même politique AAR avec une liste d'applications (reconnaissance NBAR) au lieu du protocole.

## Questions d'entretien

1. Différence entre politique de contrôle et politique de données ?
2. Pourquoi une politique de contrôle centralisée s'applique-t-elle en `in` ou `out` sur le Controller ?
3. Que mesure BFD, et comment l'AAR s'en sert-il ?
4. Que fait l'AAR quand aucun transport ne respecte le SLA ?
5. Où s'exécutent les politiques de données centralisées ?
6. Qu'est-ce qu'une politique localisée ?

## Solution

[SOLUTION.md](SOLUTION.md) et la [politique vue par VSMART](configs/solution/VSMART-politique.cfg).
