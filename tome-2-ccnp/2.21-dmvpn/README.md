# Lab 2.21 · DMVPN : phases 1, 2 et 3, protégé par IPsec

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h |
| **Blueprint** | ENARSI v1.2 2.3 (DMVPN à un hub : mGRE, NHRP, IPsec, communications entre agences) ; ENCOR v1.2 2.2.b ; CCIE EI 3.3 (DMVPN) |
| **Prérequis** | Lab 2.09 (EIGRP), lab 2.20 (GRE) |
| **Technologies** | mGRE, NHRP (enregistrement, résolution, redirection, raccourci), EIGRP dans le DMVPN (*split horizon*, prochain saut), phases 1, 2 et 3, résumé sur le hub, IPsec en mode transport avec IKEv2 et clé partagée générique |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : mGRE · NHRP (enregistrement, résolution, redirection, raccourci) · EIGRP dans le DMVPN (*split horizon*, prochain saut) · phases 1 · 2 et 3 · résumé sur le hub · IPsec en mode transport avec IKEv2 et clé partagée générique
> - **Points du blueprint** : ENARSI v1.2 2.3 (DMVPN à un hub : mGRE, NHRP, IPsec, communications entre agences) ; ENCOR v1.2 2.2.b ; CCIE EI 3.3 (DMVPN)
> - **Avant de commencer** : Lab 2.09 (EIGRP), lab 2.20 (GRE)
> - **Au programme** : 10 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 10 · P2 ≈ 1 h 10 · P3 ≈ 50 min · P4 ≈ 50 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

NetCorp ouvre trois agences, chacune avec un simple accès Internet. Un tunnel GRE par agence, configuré à la main sur le siège, ne passe pas à l'échelle : on veut un **DMVPN**. Le siège (hub) n'a qu'une interface tunnel, chaque agence (spoke) s'enregistre dynamiquement, et les agences doivent pouvoir se parler **directement** (pour la voix entre agences), sans passer par le siège.

## Objectifs

- Construire un DMVPN en phase 1, puis le faire évoluer en phase 2, puis en phase 3.
- Comprendre ce que fait NHRP à chaque phase.
- Adapter le protocole de routage à chaque phase.
- Protéger l'ensemble avec IPsec, y compris les tunnels dynamiques entre agences.

## Topologie

![Topologie du lab 2.21](topology.svg)

<!-- labgen:resources:start -->
**5 nœuds** : 4 × Routeur IOL-XE 17.15, 1 × Routeur opérateur (IOL-XE)  
**RAM estimée** : ~2.9 Go · Fichier EVE : [`eve/Lab-2-21-DMVPN.zip`](eve/Lab-2-21-DMVPN.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **HUB** | Ethernet0/1 | `100.64.0.2/30` | INET e0/0 |
| **HUB** | Loopback1 | `192.168.0.1/24` | LAN du siège |
| **HUB** | Tunnel0 | `10.100.0.1/24` | DMVPN (NHS) |
| **INET** | Ethernet0/0 | `100.64.0.1/30` | HUB e0/1 |
| **INET** | Ethernet0/1 | `100.64.1.1/30` | SP1 e0/1 |
| **INET** | Ethernet0/2 | `100.64.2.1/30` | SP2 e0/1 |
| **INET** | Ethernet0/3 | `100.64.3.1/30` | SP3 e0/1 |
| **SP1** | Ethernet0/1 | `100.64.1.2/30` | INET e0/1 |
| **SP1** | Loopback1 | `192.168.1.1/24` | LAN de l'agence 1 |
| **SP1** | Tunnel0 | `10.100.0.11/24` | DMVPN |
| **SP2** | Ethernet0/1 | `100.64.2.2/30` | INET e0/2 |
| **SP2** | Loopback1 | `192.168.2.1/24` | LAN de l'agence 2 |
| **SP2** | Tunnel0 | `10.100.0.12/24` | DMVPN |
| **SP3** | Ethernet0/1 | `100.64.3.2/30` | INET e0/3 |
| **SP3** | Loopback1 | `192.168.3.1/24` | LAN de l'agence 3 |
| **SP3** | Tunnel0 | `10.100.0.13/24` | DMVPN |
<!-- labgen:addressing:end -->

Réseau DMVPN (Tunnel0, non dessiné) : `10.100.0.0/24`. Le hub est le serveur NHRP (NHS) ; son adresse publique (NBMA) est `100.64.0.2`.

## Mise en place

1. Importe `eve/Lab-2-21-DMVPN.zip` et démarre tous les nœuds.
2. Seul le réseau de transport (*underlay*) est configuré : adresses publiques et routes par défaut vers INET, qui ne connaît que les adresses publiques. Les LAN sont simulés par des loopbacks.

## Règles

- NHRP : identifiant de réseau 100, authentification `Dmvpn!26`, durée de validité 300 s.
- Tunnel : MTU IP 1400, MSS 1360, source Ethernet0/1.
- Routage : EIGRP 100 sur le tunnel et les LAN.
- IPsec : IKEv2, clé partagée `Dmvpn!Lab2026` valable pour toute adresse, AES 256 et SHA-256, mode transport.

## Tâches

### Partie 1 : phase 1

**Tâche 1.** Configure le hub en mGRE et les agences en GRE **point à point** vers le hub. Les agences s'enregistrent auprès du hub. Vérifie avec `show dmvpn` et `show ip nhrp` sur le hub.

**Tâche 2.** Active EIGRP. SP1 apprend-il le LAN de SP2 ? Corrige sur le hub, et explique pourquoi c'est nécessaire.

**Tâche 3.** `traceroute 192.168.2.1 source Loopback1` depuis SP1. Par où passe le trafic ? Pourquoi ne peut-il pas en être autrement en phase 1 ?

### Partie 2 : phase 2

**Tâche 4.** Passe les agences en mGRE. Que faut-il changer côté EIGRP sur le hub pour que SP1 apprenne le LAN de SP2 avec SP2 comme prochain saut ?

**Tâche 5.** Lance deux `traceroute` successifs de SP1 vers `192.168.2.1`. Compare. Affiche `show dmvpn` et `show ip nhrp` sur SP1 : qu'est-ce qui est apparu ?

**Tâche 6.** *(Papier)* Pourquoi ne peut-on pas résumer les routes des agences sur le hub en phase 2 ?

### Partie 3 : phase 3

**Tâche 7.** Passe en phase 3 : redirection sur le hub, raccourcis sur les agences. Remets le prochain saut et le *split horizon* par défaut sur le hub, et fais-lui annoncer un seul résumé `192.168.0.0/22`.

**Tâche 8.** Sur SP1, regarde la table de routage, puis lance deux `traceroute` vers `192.168.2.1`. Que contient la table de routage après ? Quel est le rôle du hub dans l'établissement du raccourci ?

### Partie 4 : IPsec

**Tâche 9.** Protège le tunnel avec IPsec. Pourquoi le mode transport ? Pourquoi une clé « pour toute adresse » ? Vérifie les SA vers le hub, puis après un échange SP1–SP3, entre agences.

**Tâche 10.** *(Papier)* Compare les trois phases (routage, résumé, trafic entre agences, passage à l'échelle). Pourquoi la phase 3 est-elle aujourd'hui la norme ?

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show dmvpn` (HUB) | Trois agences `UP`, entrées dynamiques (`D`) |
| `show ip route eigrp` (SP1, phase 3) | `D 192.168.0.0/22` via `10.100.0.1` |
| `show ip route nhrp` (SP1, après un échange avec SP2) | `H 192.168.2.0/24` via `10.100.0.12` |
| `traceroute 192.168.2.1 source Loopback1` (SP1, 2e essai) | Un seul saut : `10.100.0.12` |
| `show crypto ikev2 sa` (SP1) | SA avec `100.64.0.2` (hub), et avec `100.64.2.2` ou `100.64.3.2` après un échange |
| `show crypto ipsec sa \| include pkts` | Compteurs qui augmentent |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show dmvpn` (HUB) → Trois agences `UP`, entrées dynamiques (`D`)
> - [ ] `show ip route eigrp` (SP1, phase 3) → `D 192.168.0.0/22` via `10.100.0.1`
> - [ ] `show ip route nhrp` (SP1, après un échange avec SP2) → `H 192.168.2.0/24` via `10.100.0.12`
> - [ ] `traceroute 192.168.2.1 source Loopback1` (SP1, 2e essai) → Un seul saut : `10.100.0.12`
> - [ ] `show crypto ikev2 sa` (SP1) → SA avec `100.64.0.2` (hub), et avec `100.64.2.2` ou `100.64.3.2` après un échange
> - [ ] include pkts` → Compteurs qui augmentent
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : mGRE · NHRP (enregistrement, résolution, redirection, raccourci) · EIGRP dans le DMVPN (*split horizon*, prochain saut) · phases 1 · 2 et 3 · résumé sur le hub · IPsec en mode transport avec IKEv2 et clé partagée générique.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : les commandes NHRP d'une agence</summary>

Sur IOS-XE, une seule ligne déclare le serveur, son adresse publique et l'envoi du multicast vers lui : `ip nhrp nhs 10.100.0.1 nbma 100.64.0.2 multicast`. Le hub, lui, a besoin de `ip nhrp map multicast dynamic` pour envoyer les *hellos* EIGRP à chaque agence enregistrée.
</details>

<details>
<summary>Tâche 2 : une seule interface pour tout le monde</summary>

Le hub apprend le LAN de SP1 par Tunnel0 et devrait l'annoncer à SP2… par Tunnel0. Le *split horizon* d'EIGRP l'interdit.
</details>

<details>
<summary>Tâche 8 : la route NHRP</summary>

`show ip route nhrp`, ou le code `H` dans la table de routage. Ces routes ont une distance administrative de 250.
</details>

## Pour aller plus loin

- Ajoute un second hub (double cloud ou double hub sur le même réseau NHRP).
- Remplace EIGRP par BGP (iBGP avec le hub en réflecteur, ou eBGP avec un AS par agence).
- Fais passer IPv6 dans le DMVPN (`ipv6 nhrp`).

## Questions d'entretien

1. Que sont mGRE et NHRP ? Quel est le rôle de chacun ?
2. Différences entre les phases 1, 2 et 3 du DMVPN ?
3. Pourquoi faut-il désactiver le *split horizon* sur le hub avec EIGRP ?
4. Comment se crée un tunnel entre deux agences en phase 3 ?
5. Pourquoi IPsec en mode transport dans un DMVPN ?
6. Que se passe-t-il si le hub tombe ?

## Solution

[SOLUTION.md](SOLUTION.md) (configurations de chaque phase) et les configurations finales de [HUB](configs/solution/HUB.cfg), [SP1](configs/solution/SP1.cfg), [SP2](configs/solution/SP2.cfg) et [SP3](configs/solution/SP3.cfg).
