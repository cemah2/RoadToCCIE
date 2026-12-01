# Lab 1.04 · EtherChannel : LACP, PAgP et statique, en L2 et en L3

| | |
|---|---|
| **Niveau** | ★★☆☆☆ |
| **Durée estimée** | 1 h 30 |
| **Blueprint** | CCNA v2.0 : 2.1.a (interfaces L2/L3), 2.1.c (LACP/EtherChannel) |
| **Prérequis** | Labs 1.01 à 1.03 |
| **Technologies** | EtherChannel L2 et L3, LACP (active/passive), PAgP (desirable/auto), mode statique, répartition de charge, compatibilité des membres |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : EtherChannel L2 et L3 · LACP (active/passive) · PAgP (desirable/auto) · mode statique · répartition de charge · compatibilité des membres
> - **Points du blueprint** : CCNA v2.0 : 2.1.a (interfaces L2/L3), 2.1.c (LACP/EtherChannel)
> - **Avant de commencer** : Labs 1.01 à 1.03
> - **Au programme** : 11 tâches, 8 tests de validation, 5 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 40 min · P2 ≈ 15 min · P3 ≈ 35 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [EtherChannel](../../docs/fiches/etherchannel.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Les liens doublés entre switchs ne servent qu'à moitié : Spanning Tree bloque un câble sur deux. On te demande d'agréger ces liens pour additionner leur bande passante et rendre la perte d'un câble transparente. Le parc mélange des générations d'équipements, donc tu vas pratiquer les trois méthodes d'agrégation. Tu agrégeras aussi les deux câbles qui relient le routeur R1 au switch de distribution SW1, en niveau 3 cette fois.

## Objectifs

- Construire un EtherChannel avec LACP, avec PAgP et en mode statique, et connaître les combinaisons de modes qui fonctionnent.
- Configurer un EtherChannel L2 en trunk et un EtherChannel L3 avec une adresse IP.
- Lire `show etherchannel summary` et ses drapeaux.
- Vérifier l'effet de l'agrégation sur Spanning Tree.
- Choisir une méthode de répartition de charge.
- Diagnostiquer un membre incompatible.

## Topologie

![Topologie du lab 1.04](topology.svg)

<!-- labgen:resources:start -->
**5 nœuds** : 1 × Routeur IOL-XE 17.15, 1 × Switch L3 IOL-L2-XE 17.15, 2 × Switch IOL-L2-XE 17.15, 1 × PC virtuel (VPCS)  
**RAM estimée** : ~2.4 Go · Fichier EVE : [`eve/Lab-1-04-EtherChannel.zip`](eve/Lab-1-04-EtherChannel.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **R1** | Ethernet0/0 | - | SW1 e1/2 |
| **R1** | Ethernet0/1 | - | SW1 e1/3 |
| **R1** | Loopback0 | `10.255.0.1/32` | Simule un serveur distant |
| **R1** | Port-channel10 | `10.0.1.1/30` | EtherChannel L3 vers SW1 |
| **SW1** | Ethernet0/0 | - | SW2 e0/0 |
| **SW1** | Ethernet0/1 | - | SW2 e0/1 |
| **SW1** | Ethernet0/2 | - | SW3 e0/2 |
| **SW1** | Ethernet0/3 | - | SW3 e0/3 |
| **SW1** | Ethernet1/2 | - | R1 e0/0 |
| **SW1** | Ethernet1/3 | - | R1 e0/1 |
| **SW1** | Port-channel10 | `10.0.1.2/30` | EtherChannel L3 vers R1 |
| **SW1** | Vlan10 | `192.168.10.254/24` | Passerelle VLAN 10 |
| **SW2** | Ethernet0/0 | - | SW1 e0/0 |
| **SW2** | Ethernet0/1 | - | SW1 e0/1 |
| **SW2** | Ethernet1/0 | - | SW3 e1/0 |
| **SW2** | Ethernet1/1 | - | SW3 e1/1 |
| **SW2** | Vlan10 | `192.168.10.252/24` | Management |
| **SW3** | Ethernet0/2 | - | SW1 e0/2 |
| **SW3** | Ethernet0/3 | - | SW1 e0/3 |
| **SW3** | Ethernet1/0 | - | SW2 e1/0 |
| **SW3** | Ethernet1/1 | - | SW2 e1/1 |
| **SW3** | Ethernet1/2 | - | PC1 eth0 |
| **SW3** | Vlan10 | `192.168.10.253/24` | Management |
| **PC1** | eth0 | `192.168.10.1/24` | SW3 e1/2 |
<!-- labgen:addressing:end -->

| EtherChannel | Entre | Ports membres | Protocole | Type |
|---|---|---|---|---|
| Po1 | SW1 ↔ SW2 | e0/0, e0/1 des deux côtés | LACP (SW1 actif, SW2 passif) | L2, trunk |
| Po2 | SW1 ↔ SW3 | e0/2, e0/3 des deux côtés | PAgP (SW1 desirable, SW3 auto) | L2, trunk |
| Po3 | SW2 ↔ SW3 | e1/0, e1/1 des deux côtés | Aucun (mode `on`) | L2, trunk |
| Po10 | R1 ↔ SW1 | R1 e0/0, e0/1 ; SW1 e1/2, e1/3 | LACP (actif des deux côtés) | L3, 10.0.1.0/30 |

Tous les trunks : 802.1Q, VLAN natif 999, VLAN autorisé 10 uniquement, DTP désactivé.

## Mise en place

1. Importe `eve/Lab-1-04-EtherChannel.zip` et démarre tous les nœuds.
2. Configuration initiale : VLAN 10 et 999 créés, Rapid PVST+ actif, SVI Vlan10 sur les trois switchs, `ip routing` sur SW1. Les liens entre switchs n'ont aucune configuration, à part leur description. Sur R1, seule la Loopback0 est configurée et e0/0, e0/1 sont désactivées.

## Règles

- Tous les membres d'un même EtherChannel doivent avoir **exactement** la même configuration.
- Pas de protocole de routage dynamique.

## Tâches

### Partie 1 : EtherChannel L2

**Tâche 1.** Crée **Po1** entre SW1 et SW2 avec LACP : SW1 en mode actif, SW2 en mode passif. L'interface Port-channel1 est un trunk conforme aux paramètres ci-dessus.

**Tâche 2.** Crée **Po2** entre SW1 et SW3 avec PAgP : SW1 en `desirable`, SW3 en `auto`.

**Tâche 3.** Crée **Po3** entre SW2 et SW3 en mode statique (`on`).

**Tâche 4.** Vérifie les trois EtherChannel (`show etherchannel summary`) : chaque Port-channel doit porter les drapeaux `SU` et chaque membre le drapeau `P`. Vérifie ensuite avec `show spanning-tree vlan 10` sur SW3 qu'on ne voit plus que **deux** interfaces vers la distribution. Quel est leur coût, comparé à celui d'un port seul ?

**Tâche 5.** Depuis PC1, pingue SW2 (`192.168.10.252`) en continu, puis coupe l'un des membres de Po3 en désactivant **ses deux extrémités** (SW2 e1/1 et SW3 e1/1). Combien de pings perds-tu ? Réactive le membre.

> Dans EVE-NG, un `shutdown` d'un seul côté ne fait pas tomber l'interface d'en face : pour simuler un câble coupé, désactive les deux extrémités.

### Partie 2 : EtherChannel L3

**Tâche 6.** Crée **Po10** entre R1 et SW1 avec LACP actif des deux côtés. C'est un lien **routé** : R1 `10.0.1.1/30`, SW1 `10.0.1.2/30`.

**Tâche 7.** Configure le routage statique :
- SW1 : route par défaut vers R1 ;
- R1 : route vers 192.168.10.0/24 via SW1.

PC1 doit pinguer `10.255.0.1`.

### Partie 3 : répartition de charge et dépannage

**Tâche 8.** Affiche la méthode de répartition de charge des switchs. Remplace-la par un hachage sur les adresses IP source et destination. Pourquoi est-ce plus pertinent ici qu'un hachage sur l'adresse MAC source ?

**Tâche 9.** Combinaisons de modes : sur SW3, passe **un seul** membre de Po3 en `channel-group 3 mode active`, en laissant SW2 en `on`. Observe l'état de ce membre des deux côtés, puis rétablis.

**Tâche 10.** Membre incompatible : sur SW2, configure le VLAN natif 1 directement sur l'interface membre e0/1 de Po1. Quel message apparaît ? Quel drapeau prend le membre ? Rétablis la configuration.

**Tâche 11.** Sauvegarde les configurations.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **EtherChannel** ([fiche](../../docs/fiches/etherchannel.md))
>   - `active`/`active` ou `active`/`passive` pour LACP, `desirable`/`auto` pour PAgP ; `on` des deux côtés seulement, et jamais `on` face à un protocole : le lien monte d'un côté et boucle.
>   - Tous les ports membres doivent être identiques : vitesse, duplex, mode trunk/access, VLAN natif, liste de VLAN autorisés. Un écart suspend le port (`show etherchannel summary`, drapeau `s`).
>   - Configure le `port-channel` (trunk, VLAN) sur l'interface logique **après** sa création ; une configuration posée sur un seul membre avant le `channel-group` crée l'incohérence.
>   - En L3, `no switchport` sur les membres **avant** `channel-group`, puis l'adresse IP sur le port-channel, jamais sur un membre.
>   - La répartition de charge se fait par flux (hachage) : un seul flux iperf n'utilisera jamais plus d'un lien ; ce n'est pas une panne.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show etherchannel summary` (SW1) | `Po1(SU) LACP Et0/0(P) Et0/1(P)`, `Po2(SU) PAgP Et0/2(P) Et0/3(P)`, `Po10(RU) LACP Et1/2(P) Et1/3(P)` |
| `show etherchannel summary` (SW3) | `Po2(SU) PAgP …`, `Po3(SU) - Et1/0(P) Et1/1(P)` (aucun protocole) |
| `show lacp neighbor` (SW1) | Les partenaires de Po1 (SW2) et de Po10 (R1) |
| `show pagp neighbor` (SW1) | SW3 sur Et0/2 et Et0/3 |
| `show interfaces trunk` (SW3) | `Po2` et `Po3` en trunking, natif 999, VLAN 10 |
| `show spanning-tree vlan 10` (SW3) | Les interfaces Po2 et Po3, avec un coût inférieur à celui d'un port seul. L'une est *Root*, l'autre *Altn*. |
| `show etherchannel load-balance` | `src-dst-ip` |
| `ping 10.255.0.1` (PC1) | Succès |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show etherchannel summary` (SW1) → `Po1(SU) LACP Et0/0(P) Et0/1(P)`, `Po2(SU) PAgP Et0/2(P) Et0/3(P)`, `Po10(RU) LACP Et1/2(P) Et1/3(P)`
> - [ ] `show etherchannel summary` (SW3) → `Po2(SU) PAgP …`, `Po3(SU) - Et1/0(P) Et1/1(P)` (aucun protocole)
> - [ ] `show lacp neighbor` (SW1) → Les partenaires de Po1 (SW2) et de Po10 (R1)
> - [ ] `show pagp neighbor` (SW1) → SW3 sur Et0/2 et Et0/3
> - [ ] `show interfaces trunk` (SW3) → `Po2` et `Po3` en trunking, natif 999, VLAN 10
> - [ ] `show spanning-tree vlan 10` (SW3) → Les interfaces Po2 et Po3, avec un coût inférieur à celui d'un port seul. L'une est *Root*, l'autre *Altn*.
> - [ ] `show etherchannel load-balance` → `src-dst-ip`
> - [ ] `ping 10.255.0.1` (PC1) → Succès
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 5 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : EtherChannel L2 et L3 · LACP (active/passive) · PAgP (desirable/auto) · mode statique · répartition de charge · compatibilité des membres.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : dans quel ordre configurer ?</summary>

Une méthode sûre : configurer les paramètres du trunk et `channel-group N mode …` sur les **interfaces membres** avec `interface range`. Le Port-channel est créé automatiquement et hérite de la configuration. Par la suite, on modifie la configuration **sur l'interface Port-channel** : elle est répercutée sur les membres.
</details>

<details>
<summary>Tâche 6 : EtherChannel de niveau 3</summary>

Sur SW1, les membres doivent être des ports routés (`no switchport`) **avant** l'ajout au channel-group. L'adresse IP se met sur l'interface `Port-channel10`, jamais sur les membres. Sur R1, les interfaces sont routées par nature.
</details>

<details>
<summary>Tâche 9 : tableau des combinaisons</summary>

| | active | passive | desirable | auto | on |
|---|---|---|---|---|---|
| **active** | ✅ | ✅ | ❌ | ❌ | ❌ |
| **passive** | ✅ | ❌ | ❌ | ❌ | ❌ |
| **desirable** | ❌ | ❌ | ✅ | ✅ | ❌ |
| **auto** | ❌ | ❌ | ✅ | ❌ | ❌ |
| **on** | ❌ | ❌ | ❌ | ❌ | ✅ |
</details>

## Pour aller plus loin

- `lacp port-priority` et `lacp max-bundle` : construis un Po1 de 2 liens dont 1 seul actif, l'autre en *hot-standby*.
- Pourquoi le mode `on` peut-il créer une boucle si l'un des deux côtés est mal câblé ?
- Que se passe-t-il pour Spanning Tree si un EtherChannel statique est configuré d'un seul côté ? (Indice : *EtherChannel guard*, `spanning-tree etherchannel guard misconfig`.)

## Questions d'entretien

1. Quels paramètres doivent être identiques sur les membres d'un EtherChannel ?
2. LACP ou PAgP : lequel choisir et pourquoi ?
3. Un EtherChannel de 2 liens à 1 Gb/s permet-il à un seul flux d'atteindre 2 Gb/s ?
4. Différence entre EtherChannel L2 et L3 ?
5. Pourquoi le mode `on` est-il déconseillé ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
