# Lab 2.02 · MST : région, instances et interopérabilité avec Rapid PVST+

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 3 h |
| **Blueprint** | ENCOR v1.2 3.1.c (RSTP, MST et protections) ; CCIE EI 1.1.e (PVST+, Rapid PVST+, MST) |
| **Prérequis** | Lab 1.05 (Rapid PVST+), lab 2.01 |
| **Technologies** | MST (802.1s) : région, nom, révision, instances, IST et CIST, priorités par instance, coûts par instance, ports de frontière, simulation PVST, incohérence `PVST_Inc` |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : MST (802.1s) : région · nom · révision · instances · IST et CIST · priorités par instance · coûts par instance · ports de frontière · simulation PVST · incohérence `PVST_Inc`
> - **Points du blueprint** : ENCOR v1.2 3.1.c (RSTP, MST et protections) ; CCIE EI 1.1.e (PVST+, Rapid PVST+, MST)
> - **Avant de commencer** : Lab 1.05 (Rapid PVST+), lab 2.01
> - **Au programme** : 12 tâches, 8 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 30 min · P2 ≈ 1 h 00 · P3 ≈ 30 min · P4 ≈ 45 min · P5 ≈ 15 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Spanning Tree](../../docs/fiches/spanning-tree.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le campus de Lyon compte six VLAN, bientôt une trentaine. Avec Rapid PVST+, chaque VLAN fait tourner sa propre instance de spanning tree : autant de calculs, de BPDU et de ressources processeur. L'équipe veut passer en **MST** avec deux instances, une par switch de distribution, pour garder le partage de charge. Un vieux switch d'un prestataire, **LEGACY**, ne peut pas être migré : il restera en Rapid PVST+, et il faudra cohabiter avec lui.

## Objectifs

- Mesurer le coût de Rapid PVST+ et comprendre ce que MST apporte.
- Construire une région MST cohérente : nom, révision et table de correspondance identiques.
- Placer la racine de chaque instance pour partager la charge entre DS1 et DS2.
- Observer ce qui se passe quand un switch sort de la région.
- Faire cohabiter MST et Rapid PVST+, et provoquer une incohérence de simulation PVST.
- Ajuster un coût par instance.

## Topologie

![Topologie du lab 2.02](topology.svg)

<!-- labgen:resources:start -->
**9 nœuds** : 5 × Switch IOL-L2-XE 17.15, 4 × PC virtuel (VPCS)  
**RAM estimée** : ~3.0 Go · Fichier EVE : [`eve/Lab-2-02-MST.zip`](eve/Lab-2-02-MST.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **DS1** | Ethernet0/0 | - | DS2 e0/0 |
| **DS1** | Ethernet0/1 | - | AS1 e0/1 |
| **DS1** | Ethernet0/2 | - | AS2 e0/1 |
| **DS2** | Ethernet0/0 | - | DS1 e0/0 |
| **DS2** | Ethernet0/1 | - | AS1 e0/2 |
| **DS2** | Ethernet0/2 | - | AS2 e0/2 |
| **DS2** | Ethernet0/3 | - | LEGACY e0/1 |
| **AS1** | Ethernet0/1 | - | DS1 e0/1 |
| **AS1** | Ethernet0/2 | - | DS2 e0/1 |
| **AS1** | Ethernet1/0 | - | PC1 eth0 |
| **AS1** | Ethernet1/1 | - | PC2 eth0 |
| **AS2** | Ethernet0/1 | - | DS1 e0/2 |
| **AS2** | Ethernet0/2 | - | DS2 e0/2 |
| **AS2** | Ethernet0/3 | - | LEGACY e0/2 |
| **AS2** | Ethernet1/0 | - | PC3 eth0 |
| **LEGACY** | Ethernet0/1 | - | DS2 e0/3 |
| **LEGACY** | Ethernet0/2 | - | AS2 e0/3 |
| **LEGACY** | Ethernet1/0 | - | PC4 eth0 |
| **PC1** | eth0 | `192.168.10.1/24` | AS1 e1/0 |
| **PC2** | eth0 | `192.168.30.2/24` | AS1 e1/1 |
| **PC3** | eth0 | `192.168.10.3/24` | AS2 e1/0 |
| **PC4** | eth0 | `192.168.30.4/24` | LEGACY e1/0 |
<!-- labgen:addressing:end -->

| VLAN | Nom | Instance MST visée | Racine visée |
|---|---|---|---|
| 10, 20 | COMPTA, RH | MST 1 | DS1 (DS2 en secours) |
| 30, 40 | PROD, LABO | MST 2 | DS2 (DS1 en secours) |
| 1, 99, 999 | défaut, MGMT, NATIF | MST 0 (IST) | DS1 (DS2 en secours) |

## Mise en place

1. Importe `eve/Lab-2-02-MST.zip` et démarre tous les nœuds.
2. Tous les switchs sont en VTP transparent, avec les VLAN créés, des trunks statiques (natif 999) et **Rapid PVST+** avec les priorités par défaut.
3. Le VLAN 1 est volontairement autorisé sur les trunks : c'est dans ses BPDU que passe l'essentiel du dialogue entre MST et PVST+.

## Règles

- Région : nom `NETCORP`, révision `1`.
- Les priorités se règlent avec des valeurs explicites (4096 pour la racine, 8192 pour le secours), pas avec la macro `root primary`.
- LEGACY reste en Rapid PVST+ jusqu'à la fin du lab.

## Tâches

### Partie 1 : l'état de départ

**Tâche 1.** Sur DS1, combien d'instances de spanning tree tournent ? Qui est la racine de chaque VLAN, et pourquoi ? Combien de BPDU DS1 envoie-t-il toutes les 2 secondes sur chacun de ses trunks ?

**Tâche 2.** Sur AS1, quel port est bloqué pour le VLAN 10 ? Et pour le VLAN 30 ? Le lien AS1–DS2 transporte-t-il du trafic ?

### Partie 2 : la région MST

**Tâche 3.** Configure la région MST sur DS1, DS2, AS1 et AS2 : nom `NETCORP`, révision 1, VLAN 10 et 20 dans l'instance 1, VLAN 30 et 40 dans l'instance 2. Les autres VLAN restent dans l'instance 0. Passe ensuite ces quatre switchs en mode MST.

**Tâche 4.** Règle les priorités : DS1 racine des instances 0 et 1 (4096) et secours de l'instance 2 (8192) ; DS2 racine de l'instance 2 et secours des instances 0 et 1.

**Tâche 5.** Vérifie sur les quatre switchs que la région est cohérente (nom, révision, condensé de la table). Sur AS1, quel port est racine pour l'instance 1 ? Pour l'instance 2 ? Le lien AS1–DS2 sert-il, désormais ?

**Tâche 6.** Combien d'instances tournent maintenant sur DS1 ? Combien de BPDU envoie-t-il par trunk toutes les 2 secondes ?

### Partie 3 : sortir de la région

**Tâche 7.** Sur AS2, passe la révision à 2. Que montrent `show spanning-tree mst` sur AS2 et `show spanning-tree mst 2` sur DS2 ? Par quel port AS2 envoie-t-il maintenant le trafic du VLAN 30 vers DS2 ? Explique.

**Tâche 8.** Remets la révision à 1. Dans quel ordre modifier la table de correspondance sur une vraie production pour limiter la casse ?

### Partie 4 : cohabitation avec Rapid PVST+

**Tâche 9.** Observe les ports DS2 e0/3 et AS2 e0/3. Quel est leur type ? Qui LEGACY voit-il comme racine pour le VLAN 10 ? Pour le VLAN 30 ? Lequel de ses deux trunks bloque-t-il ?

**Tâche 10.** Sur LEGACY, donne la priorité 0 au VLAN 30 (le prestataire veut « être racine de son VLAN »). Que se passe-t-il sur DS2 et AS2 ? PC4 joint-il encore PC2 ? Explique la règle qui a été violée, puis annule la modification.

**Tâche 11.** *(Papier)* Si l'on voulait que la racine soit **hors** de la région (sur LEGACY), quelles conditions faudrait-il respecter sur les priorités PVST+ de LEGACY ?

### Partie 5 : réglage fin

**Tâche 12.** Sur AS2, fais passer le trafic de l'instance 0 par e0/2 (vers DS2) plutôt que par e0/1, **sans toucher aux priorités** et sans modifier les instances 1 et 2. Vérifie que l'instance 1 utilise toujours e0/1.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Spanning Tree** ([fiche](../../docs/fiches/spanning-tree.md))
>   - `spanning-tree portfast` sur un port vers un autre switch crée une boucle temporaire ; associe toujours PortFast à BPDU Guard (`spanning-tree portfast bpduguard default`).
>   - Un port mis en `err-disabled` par BPDU Guard ne revient pas seul : `shutdown` / `no shutdown` ou `errdisable recovery cause bpduguard`.
>   - La priorité de pont se règle par multiples de 4096 ; `spanning-tree vlan 10 root primary` recalcule la priorité **à l'instant t** et ne protège pas contre un futur switch de priorité plus basse : préfère Root Guard sur les ports vers l'accès.
>   - En MST, région = nom + révision + **table VLAN→instance** identiques ; une seule différence (même un VLAN non utilisé) crée deux régions. Vérifie `show spanning-tree mst configuration` et son *digest*.
>   - Une frontière MST / Rapid PVST+ : la racine CIST doit être dans la région MST, sinon les ports de frontière passent en `root inconsistent` (PVST Simulation).
>   - Rapid PVST+ ne converge vite que sur les liens point à point full-duplex ; un lien half-duplex est traité en `shared` et attend les temporisateurs classiques.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show spanning-tree mst configuration` (4 switchs de la région) | `Name [NETCORP]`, `Revision 1`, instances 1 et 2 identiques |
| `show spanning-tree mst configuration digest` | Le même condensé partout |
| `show spanning-tree mst 1` (DS1) | `This bridge is the root` |
| `show spanning-tree mst 2` (DS2) | `This bridge is the root` |
| `show spanning-tree mst 2` (AS1) | Racine par e0/2, e0/1 en `Altn BLK` |
| `show spanning-tree mst` (DS2) | e0/3 de type `P2p Bound(PVST)` |
| `show spanning-tree mst 0` (AS2) | Racine par e0/2, e0/1 en `Altn` |
| PC1 → PC3, PC2 → PC4 | Ping OK |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show spanning-tree mst configuration` (4 switchs de la région) → `Name [NETCORP]`, `Revision 1`, instances 1 et 2 identiques
> - [ ] `show spanning-tree mst configuration digest` → Le même condensé partout
> - [ ] `show spanning-tree mst 1` (DS1) → `This bridge is the root`
> - [ ] `show spanning-tree mst 2` (DS2) → `This bridge is the root`
> - [ ] `show spanning-tree mst 2` (AS1) → Racine par e0/2, e0/1 en `Altn BLK`
> - [ ] `show spanning-tree mst` (DS2) → e0/3 de type `P2p Bound(PVST)`
> - [ ] `show spanning-tree mst 0` (AS2) → Racine par e0/2, e0/1 en `Altn`
> - [ ] PC1 → PC3, PC2 → PC4 → Ping OK
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : MST (802.1s) : région · nom · révision · instances · IST et CIST · priorités par instance · coûts par instance · ports de frontière · simulation PVST · incohérence `PVST_Inc`.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 3 : la table de correspondance</summary>

Tout se fait dans le sous-mode `spanning-tree mst configuration`. Les changements ne sont appliqués qu'à la sortie du sous-mode : `show pending` montre ce qui va être appliqué. Deux switchs font partie de la même région seulement si le **nom**, la **révision** et la **table de correspondance** sont strictement identiques.
</details>

<details>
<summary>Tâche 7 : une région à un seul switch</summary>

Pour les autres, AS2 forme maintenant une région à lui tout seul. Entre deux régions, seul le **CIST** (instance 0 étendue à tout le réseau) existe. Toutes les instances d'un port de frontière suivent le rôle de l'instance 0.
</details>

<details>
<summary>Tâche 10 : la simulation PVST</summary>

Vue depuis LEGACY, la région se comporte comme un seul gros switch qui envoie, sur chaque VLAN, une copie des BPDU de l'instance 0. Si la racine est dans la région, elle doit être racine de **tous** les VLAN.
</details>

<details>
<summary>Tâche 12 : un coût par instance</summary>

`spanning-tree mst <instance> cost <valeur>`. En MST, les coûts sont en mode *long* : regarde la valeur actuelle avec `show spanning-tree mst 0 interface Ethernet0/1` avant de choisir.
</details>

## Pour aller plus loin

- Ajoute un troisième switch d'accès dans la région et observe le compteur de sauts (`max-hops`) dans `show spanning-tree mst`.
- Avec VTPv3 (lab 2.01), distribue la configuration MST depuis un serveur primaire : `vtp primary mst`.
- Migre LEGACY en MST et supprime la frontière : un seul domaine MST est toujours plus simple à exploiter.

## Questions d'entretien

1. Pourquoi passer de Rapid PVST+ à MST ? Quels inconvénients ?
2. Quelles sont les trois conditions pour que deux switchs soient dans la même région MST ?
3. Quelle différence entre IST, CIST et MSTI ?
4. Que se passe-t-il sur un port de frontière pour les instances autres que 0 ?
5. Qu'est-ce qu'une incohérence de simulation PVST, et comment la corriger ?
6. Pourquoi faut-il modifier la table de correspondance MST le même jour sur tous les switchs ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [DS1](configs/solution/DS1.cfg), [DS2](configs/solution/DS2.cfg), [AS1](configs/solution/AS1.cfg), [AS2](configs/solution/AS2.cfg) et [LEGACY](configs/solution/LEGACY.cfg).
