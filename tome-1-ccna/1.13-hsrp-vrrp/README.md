# Lab 1.13 · Redondance de passerelle : HSRP et VRRP

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 2 h 30 |
| **Blueprint** | CCNA v2.0 : 3.4 (protocoles de redondance de premier saut) |
| **Prérequis** | Labs 1.02 et 1.06 |
| **Technologies** | HSRPv2 (adresse virtuelle, MAC virtuelle, priorité, préemption, délai de préemption, minuteries, authentification MD5, suivi d'objet), VRRPv3, partage de charge par VLAN, tests de bascule |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : HSRPv2 (adresse virtuelle, MAC virtuelle, priorité, préemption, délai de préemption, minuteries, authentification MD5, suivi d'objet) · VRRPv3 · partage de charge par VLAN · tests de bascule
> - **Points du blueprint** : CCNA v2.0 : 3.4 (protocoles de redondance de premier saut)
> - **Avant de commencer** : Labs 1.02 et 1.06
> - **Au programme** : 11 tâches, 8 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 20 · P2 ≈ 40 min · P3 ≈ 25 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Redondance de passerelle (HSRP/VRRP/GLBP)](../../docs/fiches/fhrp.md) · [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le site a deux routeurs, R1 et R2, mais les postes n'ont qu'une passerelle par défaut. Si elle tombe, tout le VLAN est coupé, même si l'autre routeur fonctionne. Tu vas mettre en place une **adresse de passerelle virtuelle** portée par l'un ou l'autre routeur : HSRP (protocole Cisco) pour le VLAN 10, VRRP (norme ouverte) pour le VLAN 20. Chaque routeur sera actif pour un VLAN, afin que les deux travaillent.

## Objectifs

- Comprendre le principe d'une passerelle virtuelle et de sa MAC virtuelle.
- Configurer HSRP : priorité, préemption, minuteries, authentification.
- Suivre l'état d'un uplink pour éviter un trou noir.
- Configurer VRRPv3 et comparer ses comportements par défaut avec ceux d'HSRP.
- Répartir la charge entre deux routeurs, VLAN par VLAN.
- Mesurer l'interruption pendant une bascule.

## Topologie

![Topologie du lab 1.13](topology.svg)

<!-- labgen:resources:start -->
**6 nœuds** : 3 × Routeur IOL-XE 17.15, 1 × Switch IOL-L2-XE 17.15, 2 × PC virtuel (VPCS)  
**RAM estimée** : ~2.4 Go · Fichier EVE : [`eve/Lab-1-13-HSRP-VRRP.zip`](eve/Lab-1-13-HSRP-VRRP.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **R3** | Ethernet0/1 | `10.1.3.3/24` | R1 e0/1 |
| **R3** | Ethernet0/2 | `10.2.3.3/24` | R2 e0/1 |
| **R3** | Loopback0 | `10.255.0.3/32` | Router-ID |
| **R3** | Loopback1 | `198.51.100.1/24` | Simule Internet |
| **R1** | Ethernet0/0 | - | SW1 e0/0 |
| **R1** | Ethernet0/0.10 | `192.168.10.1/24` | VLAN 10 (VIP .254) |
| **R1** | Ethernet0/0.20 | `192.168.20.1/24` | VLAN 20 (VIP .254) |
| **R1** | Ethernet0/1 | `10.1.3.1/24` | R3 e0/1 |
| **R1** | Loopback0 | `10.255.0.1/32` | Router-ID |
| **R2** | Ethernet0/0 | - | SW1 e0/1 |
| **R2** | Ethernet0/0.10 | `192.168.10.2/24` | VLAN 10 (VIP .254) |
| **R2** | Ethernet0/0.20 | `192.168.20.2/24` | VLAN 20 (VIP .254) |
| **R2** | Ethernet0/1 | `10.2.3.2/24` | R3 e0/2 |
| **R2** | Loopback0 | `10.255.0.2/32` | Router-ID |
| **SW1** | Ethernet0/0 | - | R1 e0/0 |
| **SW1** | Ethernet0/1 | - | R2 e0/0 |
| **SW1** | Ethernet1/0 | - | PC1 eth0 |
| **SW1** | Ethernet1/1 | - | PC2 eth0 |
| **PC1** | eth0 | `192.168.10.10/24` | SW1 e1/0 |
| **PC2** | eth0 | `192.168.20.10/24` | SW1 e1/1 |
<!-- labgen:addressing:end -->

| VLAN | Réseau | R1 | R2 | Passerelle virtuelle | Protocole | Routeur actif voulu |
|---|---|---|---|---|---|---|
| 10 | 192.168.10.0/24 | .1 | .2 | **.254** | HSRPv2, groupe 10 | R1 |
| 20 | 192.168.20.0/24 | .1 | .2 | **.254** | VRRPv3, groupe 20 | R2 |

## Mise en place

1. Importe `eve/Lab-1-13-HSRP-VRRP.zip` et démarre tous les nœuds.
2. R1 et R2 ont leurs sous-interfaces dans les VLAN 10 et 20 et un uplink vers R3. OSPF tourne entre les trois routeurs (les sous-interfaces des LAN sont passives).
3. **R3** simule le cœur de réseau et Internet (`198.51.100.1`).
4. Les PC utilisent la passerelle `.254`, qui n'existe pas encore.

## Règles

- Ne modifie ni les adresses des PC, ni R3, ni SW1.
- **Règle EVE** : pour simuler la coupure d'un lien entre deux routeurs, désactive ses **deux** extrémités. Un `shutdown` d'un seul côté ne fait pas tomber l'interface d'en face.

## Tâches

### Partie 1 : HSRP sur le VLAN 10

**Tâche 1.** Depuis PC1, pingue `198.51.100.1`. Pourquoi cela échoue-t-il ? Quelle serait la limite d'une passerelle `.1` ?

**Tâche 2.** Configure **HSRP version 2**, groupe 10, adresse virtuelle `192.168.10.254`, sur R1 et R2. R1 doit être **actif** (priorité 110) et R2 en **attente** (priorité par défaut). Les deux routeurs reprennent le rôle actif dès qu'ils ont la meilleure priorité. Vérifie :
- l'état des deux routeurs ;
- l'adresse MAC associée à `192.168.10.254` dans le cache ARP de PC1 (`arp`). D'où vient-elle ?

**Tâche 3.** Protège le groupe par une **authentification MD5** (clé `Hsrp!Lab`). Que se passe-t-il pendant quelques secondes si un seul routeur est configuré ?

**Tâche 4.** Teste la bascule. Lance un ping continu de PC1 vers `198.51.100.1` (`ping 198.51.100.1 -t`), puis désactive l'interface **e0/0 de R1**. Combien de pings sont perdus ? Réactive l'interface : que se passe-t-il, et quand ?

**Tâche 5.** Réduis la détection de panne : un *hello* par seconde, déclaration de panne après 3 secondes. Ajoute un **délai de préemption de 30 secondes** sur R1. Refais le test de la tâche 4. Pourquoi ce délai est-il utile au retour de R1 ?

**Tâche 6.** Simule maintenant la panne de **l'uplink de R1** (lien R1–R3, les deux extrémités). R1 reste actif pour le VLAN 10 : que devient le trafic de PC1 ? Configure un **suivi** de l'état de R1 e0/1 qui retire 20 à la priorité HSRP de R1. Refais le test.

### Partie 2 : VRRP sur le VLAN 20

**Tâche 7.** Configure **VRRPv3**, groupe 20, adresse virtuelle `192.168.20.254`, sur R1 et R2. Cette fois, R2 est **maître** (priorité 110). R2 suit l'état de son uplink e0/1 et perd 20 points en cas de panne. Quelle commande faut-il ajouter pour la préemption ? Vérifie l'état des deux routeurs et la MAC virtuelle vue par PC2.

**Tâche 8.** Vérifie le partage de charge avec un `trace` depuis PC1 et depuis PC2 vers `198.51.100.1`. Quel est le premier saut de chacun ?

**Tâche 9.** Simule la panne de l'uplink de R2 (lien R2–R3, les deux extrémités). Vérifie que R1 devient maître du VLAN 20 et que PC2 sort toujours. Rétablis le lien.

### Partie 3 : synthèse

**Tâche 10.** Remplis ce tableau à partir de tes observations et de `show standby` / `show vrrp` :

| | HSRPv2 | VRRPv3 |
|---|---|---|
| États | | |
| Adresse multicast et transport des messages | | |
| MAC virtuelle du groupe | | |
| Préemption par défaut | | |
| L'adresse virtuelle peut-elle être celle d'une interface ? | | |

**Tâche 11.** Sauvegarde les configurations de R1 et R2.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Redondance de passerelle (HSRP/VRRP/GLBP)** ([fiche](../../docs/fiches/fhrp.md))
>   - Sans `preempt`, le routeur de priorité la plus haute ne reprend **pas** la main après son retour : HSRP n'est pas préemptif par défaut (VRRP l'est).
>   - Le `track` doit **décrémenter** la priorité en dessous de celle du secondaire : priorité 110 moins décrément 10 = 100 = priorité par défaut du voisin, égalité résolue par l'adresse IP la plus haute, pas forcément celui que tu veux.
>   - HSRPv1 et HSRPv2 ne se parlent pas (adresses multicast et plages de groupes différentes) : même version des deux côtés.
>   - Si STP ne fait pas racine le même switch que le routeur HSRP actif, le trafic fait un détour par le lien inter-cœurs : aligne racine STP et priorité HSRP par VLAN.
>   - Avec HSRP, l'ARP de la passerelle virtuelle renvoie l'adresse MAC virtuelle `0000.0c07.acXX` : si les hôtes voient une MAC physique, le groupe n'est pas actif sur ce VLAN.
>   - `standby 1 timers msec 200 msec 750` est nécessaire pour une convergence inférieure à la seconde ; les temporisateurs par défaut (3 s / 10 s) donnent 10 s de coupure.
> - **VLAN et trunks** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Un port en `switchport mode dynamic auto` des deux côtés ne formera **jamais** de trunk : au moins un côté doit être `desirable` ou `trunk`. Vérifie avec `show interfaces trunk`, pas seulement `show vlan`.
>   - Le VLAN natif doit être identique aux deux extrémités d'un trunk (`%CDP-4-NATIVE_VLAN_MISMATCH`) ; sinon le trafic non étiqueté change de VLAN en silence.
>   - Un VLAN qui n'existe pas dans la base du switch n'est pas transporté même s'il est autorisé sur le trunk : `show vlan brief` avant `show interfaces trunk`.
>   - `switchport trunk allowed vlan 10` **remplace** la liste ; pour ajouter, c'est `allowed vlan add 10`. Erreur classique qui coupe tous les autres VLAN.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show standby brief` (R1) | `Et0/0.10  10  110 P Active  local  192.168.10.2  192.168.10.254` |
| `show standby brief` (R2) | `Et0/0.10  10  100 P Standby  192.168.10.1  local  192.168.10.254` |
| `arp` sur PC1 | `192.168.10.254` → `00:00:0c:9f:f0:0a` |
| `show vrrp brief` (R2) | Groupe 20 en `MASTER`, priorité 110 |
| `arp` sur PC2 | `192.168.20.254` → `00:00:5e:00:01:14` |
| Tâche 6 : `show standby` (R1) après la panne | Priorité 90, état `Standby` ; R2 `Active` |
| `show track` | Objets 1 (R1) et 2 (R2) : `Interface Ethernet0/1 line-protocol`, état `Up` |
| Bascule avec minuteries réduites | 2 à 4 pings perdus |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show standby brief` (R1) → `Et0/0.10  10  110 P Active  local  192.168.10.2  192.168.10.254`
> - [ ] `show standby brief` (R2) → `Et0/0.10  10  100 P Standby  192.168.10.1  local  192.168.10.254`
> - [ ] `arp` sur PC1 → `192.168.10.254` → `00:00:0c:9f:f0:0a`
> - [ ] `show vrrp brief` (R2) → Groupe 20 en `MASTER`, priorité 110
> - [ ] `arp` sur PC2 → `192.168.20.254` → `00:00:5e:00:01:14`
> - [ ] Tâche 6 : `show standby` (R1) après la panne → Priorité 90, état `Standby` ; R2 `Active`
> - [ ] `show track` → Objets 1 (R1) et 2 (R2) : `Interface Ethernet0/1 line-protocol`, état `Up`
> - [ ] Bascule avec minuteries réduites → 2 à 4 pings perdus
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : HSRPv2 (adresse virtuelle, MAC virtuelle, priorité, préemption, délai de préemption, minuteries, authentification MD5, suivi d'objet) · VRRPv3 · partage de charge par VLAN · tests de bascule.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 2 : préemption</summary>

Par défaut, HSRP **ne préempte pas** : un routeur de meilleure priorité qui arrive après l'élection ne prend pas la main. Il faut `standby 10 preempt` sur chaque routeur qui doit pouvoir reprendre le rôle actif.
</details>

<details>
<summary>Tâche 5 : pourquoi attendre avant de reprendre la main ?</summary>

Au redémarrage d'un routeur, l'interface LAN monte avant que le routage (OSPF, BGP) ait convergé. S'il reprend aussitôt le rôle actif, il reçoit du trafic qu'il ne sait pas encore router.
</details>

<details>
<summary>Tâche 6 : le trou noir</summary>

HSRP ne surveille que les *hellos* sur le LAN. R1 reste actif, reçoit le trafic des postes… et n'a plus de route vers l'extérieur. Il faut lier sa priorité à l'état de son uplink : `track 1 interface Ethernet0/1 line-protocol`, puis `standby 10 track 1 decrement 20`. Pour que R2 reprenne la main, **R2 doit préempter**.
</details>

<details>
<summary>Tâche 7 : la syntaxe VRRPv3</summary>

`fhrp version vrrp v3` (mode global) active la syntaxe VRRPv3. Ensuite, sous la sous-interface : `vrrp 20 address-family ipv4`, puis `address … primary`, `priority …`, `track … decrement …`. Si ta version refuse cette commande, la syntaxe VRRPv2 fonctionne aussi : `vrrp 20 ip 192.168.20.254`, `vrrp 20 priority 110`, `vrrp 20 track 2 decrement 20`.
</details>

## Pour aller plus loin

- Ajoute un groupe HSRP **IPv6** sur le VLAN 10 (`standby 11 ipv6 autoconfig`). Quelle adresse virtuelle les postes utilisent-ils ?
- Remplace le suivi d'interface par un suivi de joignabilité de `198.51.100.1` avec **IP SLA** (lab 2.11).
- Découvre **GLBP**, qui répartit la charge entre plusieurs routeurs dans un même VLAN.
- Capture les messages HSRP (lab 0.03) et retrouve l'adresse multicast, le port UDP et la priorité.

## Questions d'entretien

1. À quoi sert un protocole de redondance de premier saut ?
2. Pourquoi les postes n'ont-ils rien à configurer quand la passerelle bascule ?
3. Quelle est la différence de comportement par défaut entre HSRP et VRRP pour la préemption ?
4. Qu'est-ce qu'un « trou noir » en redondance de passerelle, et comment l'éviter ?
5. Comment répartir la charge entre deux routeurs avec HSRP ou VRRP ?
6. HSRP, VRRP, GLBP : lequel est une norme ouverte ?

## Solution

[SOLUTION.md](SOLUTION.md), [`configs/solution/R1.cfg`](configs/solution/R1.cfg) et [`configs/solution/R2.cfg`](configs/solution/R2.cfg).
