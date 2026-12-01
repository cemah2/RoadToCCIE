# Lab 2.12 · VRF-Lite : tables de routage séparées et fuite de routes

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 2 h 30 |
| **Blueprint** | ENCOR v1.2 2.2.a (VRF) ; ENARSI v1.2 1.7 (VRF-Lite) ; CCIE EI 1.2.d (VRF-Lite) |
| **Prérequis** | Labs 1.02 (sous-interfaces), 2.05 |
| **Technologies** | `vrf definition`, `vrf forwarding`, sous-interfaces 802.1Q par VRF, OSPF par VRF, adresses qui se chevauchent, commandes `vrf` (`ping`, `show ip route`, `show ip arp`), fuite de routes par routes statiques entre VRF |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : `vrf definition` · `vrf forwarding` · sous-interfaces 802.1Q par VRF · OSPF par VRF · adresses qui se chevauchent · commandes `vrf` (`ping`, `show ip route`, `show ip arp`) · fuite de routes par routes statiques entre VRF
> - **Points du blueprint** : ENCOR v1.2 2.2.a (VRF) ; ENARSI v1.2 1.7 (VRF-Lite) ; CCIE EI 1.2.d (VRF-Lite)
> - **Avant de commencer** : Labs 1.02 (sous-interfaces), 2.05
> - **Au programme** : 9 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 15 min · P2 ≈ 50 min · P3 ≈ 35 min · P4 ≈ 50 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

NetCorp héberge sur son réseau étendu la filiale rachetée au lab 2.10. Problème : la filiale utilise **exactement les mêmes adresses** que NetCorp (`10.1.1.0/24` et `10.1.2.0/24`), et la direction exige que les deux réseaux restent étanches. Plutôt que de doubler les routeurs et les liens, on va découper chaque routeur en plusieurs routeurs virtuels : les **VRF**. La production NetCorp (VRF ROUGE) devra en plus accéder à des services partagés (VRF SERVICES), mais pas la filiale (VRF BLEU).

## Objectifs

- Créer des VRF et y placer des interfaces.
- Faire coexister des adresses identiques sur un même routeur.
- Faire tourner un processus OSPF par VRF au-dessus d'un seul lien physique.
- Tester et dépanner dans une VRF.
- Faire fuiter des routes entre deux VRF, et comprendre pourquoi c'est impossible avec des adresses qui se chevauchent.

## Topologie

![Topologie du lab 2.12](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 5 × PC virtuel (VPCS), 2 × Routeur IOL-XE 17.15  
**RAM estimée** : ~1.2 Go · Fichier EVE : [`eve/Lab-2-12-VRF-Lite.zip`](eve/Lab-2-12-VRF-Lite.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **PC-R1** | eth0 | `10.1.1.10/24` | R1 e0/1 |
| **PC-B1** | eth0 | `10.1.1.10/24` | R1 e0/2 |
| **R1** | Ethernet0/0 | - | R2 e0/0 |
| **R1** | Ethernet0/0.10 | `10.0.10.1/30` | VRF ROUGE, VLAN 10 |
| **R1** | Ethernet0/0.20 | `10.0.10.1/30` | VRF BLEU, VLAN 20 (même adresse !) |
| **R1** | Ethernet0/0.99 | `10.0.99.1/30` | Table globale, VLAN 99 |
| **R1** | Ethernet0/1 | `10.1.1.254/24` | PC-R1 eth0 |
| **R1** | Ethernet0/2 | `10.1.1.254/24` | PC-B1 eth0 |
| **R1** | Loopback0 | `10.255.0.1/32` | Table globale (management) |
| **R2** | Ethernet0/0 | - | R1 e0/0 |
| **R2** | Ethernet0/0.10 | `10.0.10.2/30` | VRF ROUGE, VLAN 10 |
| **R2** | Ethernet0/0.20 | `10.0.10.2/30` | VRF BLEU, VLAN 20 |
| **R2** | Ethernet0/0.99 | `10.0.99.2/30` | Table globale, VLAN 99 |
| **R2** | Ethernet0/1 | `10.1.2.254/24` | PC-R2 eth0 |
| **R2** | Ethernet0/2 | `10.1.2.254/24` | PC-B2 eth0 |
| **R2** | Ethernet0/3 | `10.99.0.254/24` | SRV eth0 |
| **R2** | Loopback0 | `10.255.0.2/32` | Table globale (management) |
| **PC-R2** | eth0 | `10.1.2.10/24` | R2 e0/1 |
| **PC-B2** | eth0 | `10.1.2.10/24` | R2 e0/2 |
| **SRV** | eth0 | `10.99.0.10/24` | R2 e0/3 |
<!-- labgen:addressing:end -->

| VRF | VLAN sur le trunk | Lien R1–R2 | LAN site A | LAN site B | OSPF |
|---|---|---|---|---|---|
| *(globale)* | 99 | `10.0.99.0/30` | - | - | processus 1, déjà en place |
| ROUGE | 10 | `10.0.10.0/30` | `10.1.1.0/24` | `10.1.2.0/24` | processus 10, router-ID `10.255.10.X` |
| BLEU | 20 | `10.0.10.0/30` | `10.1.1.0/24` | `10.1.2.0/24` | processus 20, router-ID `10.255.20.X` |
| SERVICES | - | - | - | `10.99.0.0/24` (R2 e0/3) | aucun |

## Mise en place

1. Importe `eve/Lab-2-12-VRF-Lite.zip` et démarre tous les nœuds.
2. Seule la table globale est configurée : sous-interface e0/0.99 et OSPF 1 entre les Loopback0. Les ports des LAN sont éteints et sans adresse. Les PC et SRV sont adressés.

## Règles

- La table globale ne sert qu'au management des routeurs.
- ROUGE et BLEU ne doivent jamais pouvoir communiquer.
- ROUGE (les deux sites) doit joindre SRV ; BLEU, non.

## Tâches

### Partie 1 : pourquoi des VRF ?

**Tâche 1.** Sur R1, configure `10.1.1.254/24` sur e0/1, puis la même adresse sur e0/2, dans la table globale. Que répond le routeur ? Supprime ensuite ces deux adresses.

### Partie 2 : les VRF

**Tâche 2.** Crée les VRF ROUGE et BLEU sur R1 et R2, et SERVICES sur R2 seulement (famille IPv4). Place les interfaces dans leur VRF selon le plan. Que se passe-t-il si tu configures l'adresse **avant** `vrf forwarding` ?

**Tâche 3.** Crée les sous-interfaces e0/0.10 et e0/0.20, chacune dans sa VRF, avec **la même** adresse. Vérifie avec `show vrf` et `show ip vrf interfaces`.

**Tâche 4.** Depuis R1, pingue `10.0.10.2`. Que se passe-t-il ? Puis pingue-le dans chaque VRF. Compare `show ip route` et `show ip route vrf ROUGE`.

### Partie 3 : le routage par VRF

**Tâche 5.** Configure OSPF dans chaque VRF selon le plan. Vérifie les voisins (`show ip ospf 10 neighbor`, `show ip ospf 20 neighbor`) et les tables de routage des deux VRF.

**Tâche 6.** PC-R1 et PC-B1 pinguent tous les deux `10.1.2.10`. Chacun joint-il « son » PC ? Prouve-le de deux façons : avec la table ARP du bon VRF sur R2, puis en éteignant e0/1 de R2.

### Partie 4 : les services partagés

**Tâche 7.** Fais fuiter les routes pour que les deux sites de ROUGE joignent SRV, avec des routes statiques sur R2 uniquement. R1 doit apprendre la route vers SRV par OSPF. Vérifie depuis PC-R1 et PC-R2, puis depuis PC-B1 (échec attendu).

**Tâche 8.** *(Papier)* Pourquoi ne peut-on pas, en l'état, donner aussi l'accès à SRV à la VRF BLEU ? Quelle technique le permettrait ?

**Tâche 9.** *(Papier)* Quelles sont les limites de VRF-Lite quand le réseau grandit ? Quelle technologie prend le relais ?

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show vrf` (R1) | ROUGE : Et0/0.10, Et0/1 ; BLEU : Et0/0.20, Et0/2 |
| `show ip route vrf ROUGE` (R1) | `C 10.1.1.0/24`, `O 10.1.2.0/24`, `O E2 10.99.0.0/24` |
| `show ip route vrf BLEU` (R1) | `C 10.1.1.0/24`, `O 10.1.2.0/24`, pas de `10.99.0.0` |
| `show ip route` (R1, globale) | Loopback0 de R2 et lien `10.0.99.0/30` seulement |
| PC-R1 → `10.99.0.10` ; PC-B1 → `10.99.0.10` | OK ; échec |
| `show ip arp vrf ROUGE` et `show ip arp vrf BLEU` (R2) | Deux adresses MAC différentes pour `10.1.2.10` |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show vrf` (R1) → ROUGE : Et0/0.10, Et0/1 ; BLEU : Et0/0.20, Et0/2
> - [ ] `show ip route vrf ROUGE` (R1) → `C 10.1.1.0/24`, `O 10.1.2.0/24`, `O E2 10.99.0.0/24`
> - [ ] `show ip route vrf BLEU` (R1) → `C 10.1.1.0/24`, `O 10.1.2.0/24`, pas de `10.99.0.0`
> - [ ] `show ip route` (R1, globale) → Loopback0 de R2 et lien `10.0.99.0/30` seulement
> - [ ] PC-R1 → `10.99.0.10` ; PC-B1 → `10.99.0.10` → OK ; échec
> - [ ] `show ip arp vrf ROUGE` et `show ip arp vrf BLEU` (R2) → Deux adresses MAC différentes pour `10.1.2.10`
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : `vrf definition` · `vrf forwarding` · sous-interfaces 802.1Q par VRF · OSPF par VRF · adresses qui se chevauchent · commandes `vrf` (`ping`, `show ip route`, `show ip arp`) · fuite de routes par routes statiques entre VRF.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 2 : l'ordre des commandes</summary>

`vrf forwarding` efface toutes les adresses IP de l'interface : on place d'abord l'interface dans la VRF, puis on configure l'adresse.
</details>

<details>
<summary>Tâche 7 : une route statique peut traverser les VRF</summary>

Dans une VRF, une route statique peut désigner une **interface de sortie** qui appartient à une autre VRF : `ip route vrf ROUGE <préfixe> <masque> <interface de SERVICES> <prochain saut>`. Il faut une route dans chaque sens, et une route vers chaque LAN de ROUGE dans SERVICES.
</details>

## Pour aller plus loin

- Mets le management des routeurs dans une VRF `MGMT` dédiée, et fais passer SSH, Syslog et NTP par elle (`logging host … vrf MGMT`).
- Remplace les routes statiques par une fuite contrôlée par BGP local avec des *route targets* (après le lab 2.13).
- Donne l'accès à SRV à BLEU grâce au NAT dans les VRF (lab 2.18).

## Questions d'entretien

1. Qu'est-ce qu'une VRF ? Qu'est-ce que VRF-Lite par rapport à MPLS L3VPN ?
2. Pourquoi `vrf forwarding` efface-t-il les adresses de l'interface ?
3. Comment tester la connectivité dans une VRF ?
4. Comment faire communiquer deux VRF ?
5. Peut-on faire fuiter des routes entre deux VRF dont les adresses se chevauchent ?
6. Quel est l'intérêt d'une VRF de management ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [R1](configs/solution/R1.cfg) et [R2](configs/solution/R2.cfg).
