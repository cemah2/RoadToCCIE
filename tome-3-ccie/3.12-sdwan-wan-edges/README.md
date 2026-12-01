# Lab 3.12 · SD-WAN Cisco : raccordement des WAN Edges (Catalyst 8000V)

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 5 h |
| **Blueprint** | CCIE EI v1.1 2.2.b (déploiement des WAN Edges), 2.2.c (OMP, TLOC, BFD) ; ENCOR v1.2 1.2 |
| **Prérequis** | Lab 3.11 |
| **Technologies** | Liste des WAN Edges (portail Plug and Play), mode contrôleur du Catalyst 8000V, amorçage (`system`, interfaces de tunnel, couleurs, `restrict`), installation de la racine, activation par numéro de châssis et jeton, signature automatique des certificats des routeurs ; TLOC, BFD entre TLOC, OMP, VPN de service ; mode CLI et mode géré par SD-WAN Manager |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Liste des WAN Edges (portail Plug and Play) · mode contrôleur du Catalyst 8000V · amorçage (`system`, interfaces de tunnel, couleurs, `restrict`) · installation de la racine · activation par numéro de châssis et jeton · signature automatique des certificats des routeurs ; TLOC · BFD entre TLOC · OMP · VPN de service ; mode CLI et mode géré par SD-WAN Manager
> - **Points du blueprint** : CCIE EI v1.1 2.2.b (déploiement des WAN Edges), 2.2.c (OMP, TLOC, BFD) ; ENCOR v1.2 1.2
> - **Avant de commencer** : Lab 3.11
> - **Au programme** : 9 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 05 · P2 ≈ 1 h 40 · P3 ≈ 1 h 05 · P4 ≈ 1 h 05 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [SD-WAN](../../docs/fiches/sdwan.md) · [IPsec, IKEv2 et VTI](../../docs/fiches/ipsec.md) · [Haute disponibilité et convergence](../../docs/fiches/fhrp.md) · [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le plan de contrôle du lab 3.11 est prêt. NetCorp raccorde trois sites : Lyon et Paris ont deux transports (Internet et MPLS), Bordeaux n'a qu'un accès Internet. Chaque routeur doit être **connu** de SD-WAN Manager avant de pouvoir rejoindre le réseau : on n'ajoute pas un routeur au SD-WAN en le branchant, il faut l'autoriser.

## Objectifs

- Charger la liste des routeurs autorisés et activer des Catalyst 8000V.
- Amorcer un routeur : identité, transports, couleurs.
- Comprendre et vérifier les TLOC, les sessions BFD et OMP.
- Transporter un VPN de service entre les sites.

## Topologie

![Topologie du lab 3.12](topology.svg)

<!-- labgen:resources:start -->
**13 nœuds** : 1 × Linux Lubuntu 20.04 (bureau), 1 × SD-WAN Manager 20.9, 1 × SD-WAN Validator 20.9, 1 × SD-WAN Controller 20.9, 1 × Routeur IOL-XE 17.15, 2 × Routeur opérateur (IOL-XE), 3 × Catalyst 8000V 17.9.4a, 3 × PC virtuel (VPCS)  
**RAM estimée** : ~37.3 Go · Fichier EVE : [`eve/Lab-3-12-SDWAN-Edges.zip`](eve/Lab-3-12-SDWAN-Edges.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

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

| Routeur | `system-ip` | Site | biz-internet (Gi1) | mpls (Gi2) | VPN 10 (Gi3) |
|---|---|---|---|---|---|
| EDGE-LYO | `10.255.1.1` | 1 | `100.64.1.2/30` | `10.200.1.2/30` | `10.101.10.1/24` |
| EDGE-PAR | `10.255.1.2` | 2 | `100.64.2.2/30` | `10.200.2.2/30` | `10.102.10.1/24` |
| EDGE-BDX | `10.255.1.11` | 11 | `100.64.11.2/30` | - | `10.111.10.1/24` |

Les transports ne se joignent pas entre eux : un TLOC `mpls` ne peut parler qu'à un autre TLOC `mpls`. Les contrôleurs sont joignables par les deux.

## Mise en place

1. **Conseil** : fais le lab 3.11 directement dans ce lab EVE (routeurs éteints), puis enchaîne 3.12 à 3.14 sans rien refaire. Sinon, importe `eve/Lab-3-12-SDWAN-Edges.zip` et refais l'amorçage et la PKI des contrôleurs ([configurations](configs/solution/), [scripts](configs/solution/PKI/)). VMANAGE autorise ici SSH sur son VPN 0, pour la copie de la racine vers les routeurs.
2. RAM : environ 40 Go (contrôleurs 22 Go, trois Catalyst 8000V à 4 Go, le reste en IOL).
3. Il faut un **compte Cisco** (gratuit) avec accès au portail **Plug and Play Connect** de Cisco Software Central (*Smart Account* gratuit, aucune licence payante) pour obtenir la liste des routeurs autorisés.

## Tâches

### Partie 1 : autoriser les routeurs

**Tâche 1.** Dans Plug and Play Connect : crée un profil de contrôleur (organisation `NETCORP-SDWAN`, Validator `172.16.0.2`), ajoute trois appareils virtuels **C8000V** et télécharge le fichier de provisionnement. Dans SD-WAN Manager : **Configuration > Devices > WAN Edge List > Upload WAN Edge List**, avec validation et envoi aux contrôleurs. Vérifie `show orchestrator valid-vedges` sur VBOND.

**Tâche 2.** Dans **Administration > Settings**, vérifie que *WAN Edge Cloud Certificate Authorization* est en mode automatique. Qui signera les certificats des routeurs ?

### Partie 2 : amorcer les routeurs

**Tâche 3.** Sur EDGE-PAR : `controller-mode enable` (le routeur redémarre en mode SD-WAN). Puis, dans `config-transaction`, configure l'identité (`system`), les deux interfaces de transport, les interfaces `Tunnel` et les couleurs (`biz-internet`, `mpls restrict`), les routes par défaut et NTP. `commit`.

**Tâche 4.** Copie `ROOTCA.pem` depuis VMANAGE (`copy scp://admin@172.16.0.1/ROOTCA.pem bootflash:`) et installe-la (`request platform software sdwan root-cert-chain install bootflash:ROOTCA.pem`). Dans SD-WAN Manager, relève le numéro de châssis et le jeton (*Generate Bootstrap Configuration*) de l'un des C8000V, puis active le routeur : `request platform software sdwan vedge_cloud activate chassis-number … token …`.

**Tâche 5.** Vérifie `show sdwan control connections` et `show sdwan control local-properties`. Combien de connexions de contrôle, par quels transports ? Raccorde de même EDGE-LYO et EDGE-BDX.

### Partie 3 : le plan de données

**Tâche 6.** Lis `show sdwan omp tlocs` et `show sdwan bfd sessions` sur EDGE-PAR. Combien de TLOC dans le réseau ? Combien de sessions BFD, et pourquoi pas plus ? Quelles sessions EDGE-BDX a-t-il ?

**Tâche 7.** *(Ticket)* Sur EDGE-LYO, retire `restrict` de la couleur `mpls`. Que deviennent les sessions BFD ? Pourquoi ? Rétablis.

### Partie 4 : le VPN de service

**Tâche 8.** Sur les trois routeurs : VRF `10`, interface Gi3 dans le VPN 10, annonce des réseaux connectés dans OMP. Vérifie `show sdwan omp routes vrf 10` et, depuis PC-BDX, `ping 10.101.10.10`. Par quel TLOC le trafic sort-il de EDGE-BDX ?

**Tâche 9.** Dans SD-WAN Manager, **Configuration > Devices** : les routeurs sont en mode *CLI*. Crée un modèle CLI à partir de la configuration d'EDGE-BDX et attache-le. Qu'est-ce qui change pour la suite ? *(Les labs 3.13 et 3.14 s'appuient sur des routeurs gérés par SD-WAN Manager.)*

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
> - **Haute disponibilité et convergence** ([fiche](../../docs/fiches/fhrp.md))
>   - BFD doit être activé dans le protocole (`bfd all-interfaces` ou `neighbor … fall-over bfd`) **en plus** de `bfd interval` sur l'interface : l'un sans l'autre ne crée aucune session (`show bfd neighbors` vide).
>   - BFD en mode écho a besoin que le voisin réponde aux paquets dont la source est l'adresse locale : `no ip redirects` sur l'interface, et uRPF strict le casse.
>   - Les temporisateurs rapides (OSPF `hello 1 dead 3`, HSRP msec) ne servent à rien si le **lien physique** met 5 s à être détecté down (`carrier-delay`), ou si le switch intermédiaire masque la coupure : BFD existe pour ça.
>   - LFA ne protège que si une **alternative sans boucle** existe topologiquement (triangle, pas carré) ; `show ip ospf rib` / `show ip route … repair-paths` le dit, pas la configuration.
> - **Linux, Wireshark et virtualisation** ([fiche](../../docs/fiches/outils.md))
>   - Dans EVE-NG, un nœud redémarré **perd** sa configuration si tu n'as pas fait `write memory` (startup-config) ; et *Export CFG* ne capture que la startup : les deux étapes sont nécessaires.
>   - Un filtre d'affichage Wireshark (`ip.addr==`) n'est pas un filtre de capture (`host`) : le premier masque, le second ne capture pas ; en dépannage de volume, capture tout puis filtre.
>   - `ip addr add` et `ip route add` sous Linux ne survivent pas au redémarrage ; passe par Netplan/NetworkManager/`/etc/network/interfaces` dès que c'est définitif.
>   - Un conteneur Docker en réseau `bridge` est derrière un NAT : il sort mais n'est joignable qu'avec `-p` ; en `host`, il partage la pile réseau de la VM (et ses ports).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show orchestrator valid-vedges` (VBOND) | Les numéros de châssis des C8000V |
| `show sdwan control connections` (EDGE-PAR) | `vbond`, `vmanage`, `vsmart` en `up`, sur les deux couleurs pour le Controller |
| `show sdwan omp tlocs` (EDGE-PAR) | 5 TLOC : deux par site à deux transports, un pour Bordeaux |
| `show sdwan bfd sessions` (EDGE-PAR) | 3 sessions `up` : vers Lyon en `biz-internet` et en `mpls`, vers Bordeaux en `biz-internet` |
| `show sdwan omp routes vrf 10` (EDGE-BDX) | `10.101.10.0/24` et `10.102.10.0/24`, statut `C,I,R` |
| `ping 10.101.10.10` (PC-BDX) | OK |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show orchestrator valid-vedges` (VBOND) → Les numéros de châssis des C8000V
> - [ ] `show sdwan control connections` (EDGE-PAR) → `vbond`, `vmanage`, `vsmart` en `up`, sur les deux couleurs pour le Controller
> - [ ] `show sdwan omp tlocs` (EDGE-PAR) → 5 TLOC : deux par site à deux transports, un pour Bordeaux
> - [ ] `show sdwan bfd sessions` (EDGE-PAR) → 3 sessions `up` : vers Lyon en `biz-internet` et en `mpls`, vers Bordeaux en `biz-internet`
> - [ ] `show sdwan omp routes vrf 10` (EDGE-BDX) → `10.101.10.0/24` et `10.102.10.0/24`, statut `C,I,R`
> - [ ] `ping 10.101.10.10` (PC-BDX) → OK
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Liste des WAN Edges (portail Plug and Play) · mode contrôleur du Catalyst 8000V · amorçage (`system`, interfaces de tunnel, couleurs, `restrict`) · installation de la racine · activation par numéro de châssis et jeton · signature automatique des certificats des routeurs ; TLOC · BFD entre TLOC · OMP · VPN de service ; mode CLI et mode géré par SD-WAN Manager.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 6 : compter les sessions</summary>

Une session BFD par paire de TLOC compatibles entre deux sites : `biz-internet` avec `biz-internet` (couleurs publiques), `mpls` avec `mpls` seulement (`restrict`).
</details>

## Pour aller plus loin

- Construis les modèles de fonctions (*feature templates*) et un modèle d'équipement complet au lieu du modèle CLI.
- Ajoute un second Controller : chaque routeur ouvre alors une connexion OMP vers chacun.
- Lis `show sdwan tunnel statistics` et `show sdwan ipsec outbound-connections` : où voit-on le chiffrement ?

## Questions d'entretien

1. Pourquoi un routeur doit-il figurer dans une liste autorisée avant de rejoindre le SD-WAN ?
2. Qu'est-ce qu'un TLOC ? Qu'est-ce qui le compose ?
3. À quoi sert une couleur, et que fait `restrict` ?
4. Combien de sessions BFD dans un maillage complet de N sites à deux transports ?
5. Que transporte OMP ?
6. Mode CLI ou mode géré : quelles conséquences pour l'exploitation ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations d'[EDGE-LYO](configs/solution/EDGE-LYO.cfg), d'[EDGE-PAR](configs/solution/EDGE-PAR.cfg) et d'[EDGE-BDX](configs/solution/EDGE-BDX.cfg).
