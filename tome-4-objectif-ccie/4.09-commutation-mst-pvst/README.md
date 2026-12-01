# Lab 4.09 · Commutation en profondeur : région MST, frontière avec Rapid PVST+, EtherChannel et protections

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 4 h |
| **Blueprint** | CCIE EI v1.1 1.1 (commutation), ENCOR 3.1.b, ENCOR 3.1.c |
| **Prérequis** | Labs 2.01 à 2.03 |
| **Technologies** | Région MST (nom, révision, table VLAN-instance, *digest*), IST et CIST, ports de frontière, simulation PVST+ et incohérence `PVST_Inc`, priorités et `sys-id-ext`, coût de chemin externe et interne, LACP et garde contre les mauvaises configurations d'EtherChannel, `errdisable`, Root Guard, BPDU Guard, Loop Guard |

## Contexte

Le campus a été migré en MST… en partie. Le bâtiment A (SW1, SW2, SW3) est en MST, le bâtiment B (SW4, SW5) est resté en Rapid PVST+, géré par une équipe locale. Depuis la migration, le bâtiment B est coupé du reste, le lien entre les deux commutateurs de distribution ne monte pas, et la téléphonie du bâtiment A fait un détour. À toi de rétablir le service, puis de rendre la conception robuste.

## Règles

- **SW4** et **SW5** appartiennent à l'équipe du bâtiment B : tu peux les consulter, pas les modifier.
- Pas de `spanning-tree pvst-simulation disable`, pas de `bpdufilter`.
- Le bâtiment B reste en Rapid PVST+.

## Topologie

![Topologie du lab 4.09](topology.svg)

<!-- labgen:resources:start -->
**9 nœuds** : 5 × Switch IOL-L2-XE 17.15, 4 × PC virtuel (VPCS)  
**RAM estimée** : ~3.0 Go · Fichier EVE : [`eve/Lab-4-09-MST-PVST.zip`](eve/Lab-4-09-MST-PVST.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **SW1** | Ethernet0/0 | - | SW2 e0/0 |
| **SW1** | Ethernet0/1 | - | SW2 e0/1 |
| **SW1** | Ethernet0/2 | - | SW3 e0/0 |
| **SW1** | Ethernet0/3 | - | SW4 e0/0 |
| **SW2** | Ethernet0/0 | - | SW1 e0/0 |
| **SW2** | Ethernet0/1 | - | SW1 e0/1 |
| **SW2** | Ethernet0/2 | - | SW3 e0/1 |
| **SW2** | Ethernet0/3 | - | SW5 e0/0 |
| **SW3** | Ethernet0/0 | - | SW1 e0/2 |
| **SW3** | Ethernet0/1 | - | SW2 e0/2 |
| **SW3** | Ethernet0/2 | - | PC1 eth0 |
| **SW3** | Ethernet0/3 | - | PC3 eth0 |
| **SW4** | Ethernet0/0 | - | SW1 e0/3 |
| **SW4** | Ethernet0/1 | - | SW5 e0/1 |
| **SW4** | Ethernet0/2 | - | PC2 eth0 |
| **SW5** | Ethernet0/0 | - | SW2 e0/3 |
| **SW5** | Ethernet0/1 | - | SW4 e0/1 |
| **SW5** | Ethernet0/2 | - | PC4 eth0 |
| **PC1** | eth0 | - | SW3 e0/2 |
| **PC1** | eth0 | `10.10.10.1/24` | Poste de test |
| **PC3** | eth0 | - | SW3 e0/3 |
| **PC3** | eth0 | `10.10.20.3/24` | Poste de test |
| **PC2** | eth0 | - | SW4 e0/2 |
| **PC2** | eth0 | `10.10.10.2/24` | Poste de test |
| **PC4** | eth0 | - | SW5 e0/2 |
| **PC4** | eth0 | `10.10.20.4/24` | Poste de test |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| Région MST | Nom `CAMPUS`, révision 1, instance 1 = VLAN 10, instance 2 = VLAN 20, le reste dans l'instance 0 |
| Racines voulues | CIST et MST1 : SW1 (secours SW2) ; MST2 : SW2 (secours SW1) |
| EtherChannel | `Port-channel1` entre SW1 et SW2 (e0/0 et e0/1), LACP |
| VLAN | 10 UTILISATEURS (`10.10.10.0/24`), 20 TELEPHONIE (`10.10.20.0/24`) |

Pour tester : `ping` entre les PC d'un même VLAN (PC1 ↔ PC2 dans le VLAN 10, PC3 ↔ PC4 dans le VLAN 20).

## Mise en place

Importe `eve/Lab-4-09-MST-PVST.zip` et démarre tout. L'état initial est dans [`configs/initial/`](configs/initial/).

## Tâches

### Partie 1 : rétablir le service

**Tâche 1.** PC2 ne joint pas PC1, PC4 ne joint pas PC3. Montre l'état des ports de frontière sur SW1 et SW2 et les messages associés. Explique le mécanisme de simulation PVST+ et la règle qu'enfreint le bâtiment B. Corrige sans toucher à SW4 ni à SW5, et de façon à ce que la correction tienne si SW1 tombe.

**Tâche 2.** Le `Port-channel1` ne monte pas. Que montre chaque côté ? Corrige en LACP, et explique le mécanisme qui a protégé le réseau d'une boucle.

**Tâche 3.** Le trafic du VLAN 20 entre SW3 et SW2 passe par SW1. Pourquoi ? Trouve la cause en comparant ce que chaque commutateur pense de la région, et corrige.

### Partie 2 : une conception robuste

**Tâche 4.** Fixe les priorités selon le tableau, avec des valeurs qui garantissent qu'aucune annonce du bâtiment B ne peut jamais rendre la frontière incohérente, même si SW1 tombe. Vérifie les racines de chaque instance, puis coupe SW1 et vérifie de nouveau.

**Tâche 5.** Le bâtiment B ne doit jamais devenir racine de quoi que ce soit, même si son équipe change ses priorités ; aucun port d'accès ne doit accepter de BPDU ; et un lien devenu unidirectionnel ne doit pas créer de boucle. Mets en place les protections adaptées, chacune au bon endroit.

**Tâche 6.** L'équipe du bâtiment B voudrait que le VLAN 10 entre dans la région par SW1 et le VLAN 20 par SW2. Montre les rôles des ports de frontière pour chaque VLAN. Est-ce possible tant que le bâtiment B reste en Rapid PVST+ ? Que faudrait-il ?

**Tâche 7.** *(Papier)* Pourquoi faut-il, dans une région MST, préparer l'affectation des VLAN à l'avance ? Que se passe-t-il au moment où l'on ajoute `instance 3 vlan 30` sur un commutateur, puis sur les autres ?

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show spanning-tree mst 0` (SW3) | Racine CIST : SW1 (priorité 0) |
| `show spanning-tree mst 2` (SW3) | Racine : SW2 ; `Ethernet0/1` en `Root FWD` |
| `show spanning-tree mst configuration digest` (SW1, SW2, SW3) | Même *digest* |
| `show etherchannel summary` (SW1, SW2) | `Po1(SU)`, deux ports `(P)` |
| `show spanning-tree inconsistentports` (SW1, SW2) | Aucun port |
| `ping 10.10.10.1` (PC2), `ping 10.10.20.3` (PC4) | OK |

## Indices

<details>
<summary>Tâche 1</summary>

Quand la racine CIST est dans la région, chaque BPDU PVST+ reçu sur un port de frontière, pour **chaque** VLAN, doit être inférieur aux informations de la racine CIST. Compare `show spanning-tree vlan 20` sur SW4 avec la priorité de la CIST.
</details>

<details>
<summary>Tâche 3</summary>

Deux commutateurs n'appartiennent à la même région que si le nom, la révision et la table VLAN-instance sont identiques.
</details>

## Pour aller plus loin

- Migre SW4 et SW5 dans la région `CAMPUS` sans interruption, puis répartis le trafic du bâtiment B par instance.
- Ajoute `lacp rate fast` et `port-channel min-links 2` et observe la bascule.
- Remplace la frontière par un lien routé (L3) entre les deux bâtiments, et compare.

## Questions d'entretien

1. Qu'est-ce qui définit une région MST ?
2. Qu'est-ce que l'IST, la CIST, et un port de frontière ?
3. Comment MST interagit-il avec PVST+, et pourquoi la racine doit-elle se trouver dans la région ?
4. Quelle différence entre Root Guard, Loop Guard et BPDU Guard ?
5. Que fait la garde contre les mauvaises configurations d'EtherChannel ?
6. Pourquoi ne peut-on pas répartir les VLAN à la frontière d'une région ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
