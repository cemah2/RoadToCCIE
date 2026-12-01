# Lab 3.15 · Cœur MPLS de TransitNet : IS-IS et LDP entre IOS XR et IOS-XE

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h |
| **Blueprint** | CCIE EI v1.1 3.2.a (MPLS : étiquettes, LDP, MPLS ping et traceroute) ; ENARSI 2.1 ; hors CCIE EI : opérateur (SPCOR : IS-IS, LDP) |
| **Prérequis** | Lab 2.05 (OSPF), notions d'états de liens ; aucune expérience d'IOS XR nécessaire |
| **Technologies** | IS-IS niveau 2 (NET, métriques larges, liens point à point, interface passive, bit de surcharge), authentification HMAC-MD5 des *hellos* et des LSP, base de données IS-IS ; LDP (configuration automatique par IS-IS, *router-id*, étiquettes pour les seules loopbacks, authentification MD5, synchronisation LDP-IGP, protection de session) ; PHP ; MPLS OAM (`ping` et `traceroute mpls`) ; IOS XR : configuration candidate et `commit` |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : IS-IS niveau 2 (NET, métriques larges, liens point à point, interface passive, bit de surcharge) · authentification HMAC-MD5 des *hellos* et des LSP · base de données IS-IS ; LDP (configuration automatique par IS-IS, *router-id*, étiquettes pour les seules loopbacks, authentification MD5, synchronisation LDP-IGP, protection de session) ; PHP ; MPLS OAM (`ping` et `traceroute mpls`) ; IOS XR : configuration candidate et `commit`
> - **Points du blueprint** : CCIE EI v1.1 3.2.a (MPLS : étiquettes, LDP, MPLS ping et traceroute) ; ENARSI 2.1 ; hors CCIE EI : opérateur (SPCOR : IS-IS, LDP)
> - **Avant de commencer** : Lab 2.05 (OSPF), notions d'états de liens ; aucune expérience d'IOS XR nécessaire
> - **Au programme** : 13 tâches, 7 tests de validation, 7 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 30 · P2 ≈ 1 h 30 · P3 ≈ 55 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [MPLS et L3VPN](../../docs/fiches/mpls.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

**TransitNet** est un opérateur régional. Ses ingénieurs viennent d'installer un cœur de réseau mêlant des routeurs IOS XR, achetés récemment, et des IOS-XE, plus anciens. Il ne transporte encore rien : avant de vendre des VPN à des clients comme NetCorp (lab 3.16), il faut un cœur IS-IS solide et des chemins MPLS de bout en bout entre tous les PE.

Ce cœur sert à tous les labs opérateur du tome (3.15 à 3.20).

## Objectifs

- Configurer IS-IS de façon identique sur IOS XR et IOS-XE, et lire sa base de données.
- Construire des LSP avec LDP et suivre une étiquette de bout en bout.
- Protéger le plan de contrôle (authentification) et éviter les trous noirs au rétablissement d'un lien.
- Prendre en main IOS XR : configuration candidate, `commit`, `show` propres à XR.

## Topologie

![Topologie du lab 3.15](topology.svg)

<!-- labgen:resources:start -->
**5 nœuds** : 2 × IOS XRv 9000 24.3, 3 × Routeur IOL-XE 17.15  
**RAM estimée** : ~29.1 Go · Fichier EVE : [`eve/Lab-3-15-MPLS-ISIS-LDP.zip`](eve/Lab-3-15-MPLS-ISIS-LDP.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **PE1** | GigabitEthernet0/0/0/0 | `172.20.0.0/31` | P1 Gi0/0/0/0 |
| **PE1** | GigabitEthernet0/0/0/1 | `172.20.0.2/31` | P2 e0/0 |
| **PE1** | Loopback0 | `172.20.255.1/32` | Router-ID, NET 49.0001.1720.2025.5001.00 |
| **P1** | GigabitEthernet0/0/0/0 | `172.20.0.1/31` | PE1 Gi0/0/0/0 |
| **P1** | GigabitEthernet0/0/0/1 | `172.20.0.4/31` | P2 e0/1 |
| **P1** | GigabitEthernet0/0/0/2 | `172.20.0.6/31` | PE2 e0/0 |
| **P1** | Loopback0 | `172.20.255.11/32` | Router-ID, NET 49.0001.1720.2025.5011.00 |
| **P2** | Ethernet0/0 | `172.20.0.3/31` | PE1 Gi0/0/0/1 |
| **P2** | Ethernet0/1 | `172.20.0.5/31` | P1 Gi0/0/0/1 |
| **P2** | Ethernet0/2 | `172.20.0.8/31` | PE2 e0/1 |
| **P2** | Ethernet0/3 | `172.20.0.10/31` | PE3 e0/0 |
| **P2** | Loopback0 | `172.20.255.12/32` | Router-ID, NET 49.0001.1720.2025.5012.00 |
| **PE2** | Ethernet0/0 | `172.20.0.7/31` | P1 Gi0/0/0/2 |
| **PE2** | Ethernet0/1 | `172.20.0.9/31` | P2 e0/2 |
| **PE2** | Loopback0 | `172.20.255.2/32` | Router-ID, NET 49.0001.1720.2025.5002.00 |
| **PE3** | Ethernet0/0 | `172.20.0.11/31` | P2 e0/3 |
| **PE3** | Loopback0 | `172.20.255.3/32` | Router-ID, NET 49.0001.1720.2025.5003.00 |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| IS-IS | Instance `TRANSIT`, niveau 2 seulement, zone `49.0001` ; *System-ID* tiré de la loopback (`172.020.255.001` donne `1720.2025.5001`) |
| Authentification IS-IS | Trousseau `ISIS-TRANSIT`, clé 1, `Isis!Tn2026`, HMAC-MD5, *hellos* et LSP |
| LDP | *Router-id* = Loopback0 ; mot de passe `Ldp!Tn2026` pour toutes les sessions |
| Comptes | `admin` / `NetCorp!2026` sur les IOS XR |

## Mise en place

1. Importe `eve/Lab-3-15-MPLS-ISIS-LDP.zip` et démarre tout. Un IOS XRv 9000 met 10 à 15 minutes à démarrer : attends le message `SYSTEM CONFIGURATION COMPLETED` sur la console.
2. Si un IOS XR te demande de créer un utilisateur (`Enter root-system username`), sa configuration de démarrage n'a pas été appliquée : crée `admin`, puis colle le fichier de `configs/initial/` en mode configuration et termine par `commit`.
3. Rappel IOS XR : rien n'est appliqué avant `commit` ; `show configuration` montre ce qui va l'être, `abort` l'abandonne, `show configuration commit changes last 1` montre le dernier changement.

## Tâches

### Partie 1 : IS-IS

**Tâche 1.** Active IS-IS sur tous les routeurs selon le plan : niveau 2 seulement, métriques larges, liens en point à point, Loopback0 annoncée sans y former d'adjacence. Vérifie les adjacences sur PE1 (XR) et P2 (XE), puis la table de routage de PE3.

**Tâche 2.** Pourquoi déclarer les liens Ethernet en point à point ? Que se passerait-il sur un lien de type *broadcast* (DIS, pseudo-nœud) ?

**Tâche 3.** Un PE ne doit jamais transporter le trafic entre deux autres routeurs : ses ressources sont réservées aux clients. Applique cette règle aux trois PE **sans toucher aux métriques**. Coupe ensuite le lien P1–P2 : comment P1 joint-il PE3 ? Est-ce acceptable, et que proposerais-tu ? Rétablis le lien.

**Tâche 4.** Ajoute l'authentification HMAC-MD5 des *hellos* et des LSP. Commence par configurer l'authentification des LSP sur P2 seulement, et observe : les adjacences tombent-elles ? Que deviennent les bases de données ? Termine la configuration sur tous les routeurs.

**Tâche 5.** Sur PE1, lis `show isis database detail` pour le LSP de PE3. Retrouve son nom, ses voisins, ses préfixes et leurs métriques, et le bit de surcharge (*overload*).

### Partie 2 : LDP

**Tâche 6.** Active LDP partout, par IS-IS (configuration automatique), avec la Loopback0 comme *router-id*. Vérifie les sessions et les adresses annoncées par chaque voisin. Sur quel port TCP, et qui ouvre la session ?

**Tâche 7.** Lis les étiquettes de `172.20.255.3/32` sur PE1, P1, P2 et PE3 (`show mpls ldp bindings`, `show mpls forwarding`). Pourquoi P2 a-t-il `Pop Label` (ou `Pop`) vers PE3 ? Dans quelles plages les étiquettes d'IOS XR et d'IOS-XE sont-elles prises ?

**Tâche 8.** Restreins l'allocation des étiquettes aux seules routes d'hôte (`/32`). Combien d'entrées avant et après dans `show mpls forwarding` ? Pourquoi les liens n'ont-ils pas besoin d'étiquettes ?

**Tâche 9.** Ajoute l'authentification MD5 des sessions LDP. Vérifie qu'elle est active sur chaque session.

**Tâche 10.** Active la synchronisation LDP-IGP et la protection de session. Coupe puis rétablis le lien PE1–P2 (`shutdown` côté P2) et observe, sur P2, la métrique annoncée pour ce lien pendant que LDP n'est pas prêt. Quel trou noir cette synchronisation évite-t-elle ?

### Partie 3 : vérifier les LSP

**Tâche 11.** Depuis PE1 : `ping mpls ipv4 172.20.255.3/32 source 172.20.255.1`, puis `traceroute mpls ipv4 172.20.255.3/32`. Interprète chaque saut et chaque étiquette. Pourquoi un `ping` IP ordinaire ne prouve-t-il pas que le LSP fonctionne ?

**Tâche 12.** *(Papier)* Un collègue propose de résumer les loopbacks des PE en `172.20.255.0/24` pour alléger IS-IS. Que deviendraient les LSP ?

**Tâche 13.** *(Papier)* Pourquoi les opérateurs préfèrent-ils souvent IS-IS à OSPF pour leur cœur ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **MPLS et L3VPN** ([fiche](../../docs/fiches/mpls.md))
>   - LDP ne distribue des étiquettes que pour les préfixes **dans la table de routage** par l'IGP : une loopback de PE annoncée en /32 par OSPF mais résumée en /24 quelque part casse le LSP de bout en bout (sans message d'erreur, juste des paquets jetés sur le P).
>   - Le prochain saut d'une route VPNv4 doit être joignable **par une route étiquetée** : `next-hop-self` sur les sessions iBGP VPNv4 si le PE utilise un lien eBGP, et MTU ≥ 1508 sur le cœur pour deux étiquettes.
>   - Le `route-distinguisher` rend les préfixes uniques, le `route-target` décide qui importe : deux VRF avec le même RD et des RT différents fonctionnent, l'inverse aussi ; ne confonds pas en dépannage (`show bgp vpnv4 unicast all`).
>   - Sur IOS XR, rien n'est actif avant `commit` ; et une politique de routage (`route-policy`) est obligatoire sur chaque session **eBGP** sinon aucune route n'est échangée (`pass` au minimum).
>   - OSPF en PE-CE entre deux sites d'un même client : sans `domain-id` identique, les routes arrivent en externes (E2) ; et un lien de secours direct entre les sites crée la boucle que le bit DN est censé casser.
>   - Segment Routing : le SRGB doit être identique sur tous les nœuds (ou l'index devient une étiquette différente selon le routeur) ; `prefix-sid index` et `absolute` ne se mélangent pas.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show isis adjacency` (PE1) | P1 et P2 `Up`, niveau 2 |
| `show isis neighbors` (P2) | PE1, P1, PE2, PE3 `UP`, L2 |
| `show route isis` (PE1) / `show ip route isis` (PE3) | Toutes les loopbacks ; deux chemins à égalité de PE1 vers `172.20.255.2/32` |
| `show isis database` (PE1) | PE1, PE2 et PE3 avec le bit `OL` à 1 ; P1 et P2 à 0 |
| `show mpls ldp neighbor brief` (PE1) | P1 et P2 opérationnels |
| `show mpls forwarding` (P2) | Une entrée par loopback distante ; `Pop` vers PE3, PE1 et PE2 |
| `traceroute mpls ipv4 172.20.255.3/32` (PE1) | PE1 → P2 (étiquette de P2) → PE3, sans étiquette sur le dernier saut |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show isis adjacency` (PE1) → P1 et P2 `Up`, niveau 2
> - [ ] `show isis neighbors` (P2) → PE1, P1, PE2, PE3 `UP`, L2
> - [ ] `show route isis` (PE1) / `show ip route isis` (PE3) → Toutes les loopbacks ; deux chemins à égalité de PE1 vers `172.20.255.2/32`
> - [ ] `show isis database` (PE1) → PE1, PE2 et PE3 avec le bit `OL` à 1 ; P1 et P2 à 0
> - [ ] `show mpls ldp neighbor brief` (PE1) → P1 et P2 opérationnels
> - [ ] `show mpls forwarding` (P2) → Une entrée par loopback distante ; `Pop` vers PE3, PE1 et PE2
> - [ ] `traceroute mpls ipv4 172.20.255.3/32` (PE1) → PE1 → P2 (étiquette de P2) → PE3, sans étiquette sur le dernier saut
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 7 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : IS-IS niveau 2 (NET, métriques larges, liens point à point, interface passive, bit de surcharge) · authentification HMAC-MD5 des *hellos* et des LSP · base de données IS-IS ; LDP (configuration automatique par IS-IS, *router-id*, étiquettes pour les seules loopbacks, authentification MD5, synchronisation LDP-IGP, protection de session) ; PHP ; MPLS OAM (`ping` et `traceroute mpls`) ; IOS XR : configuration candidate et `commit`.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 4 : adjacence ou base de données ?</summary>

L'authentification des *hellos* protège l'adjacence ; celle des LSP protège la base de données. Une erreur sur la seconde laisse les adjacences en place mais ses LSP sont rejetés : la panne est beaucoup plus discrète.
</details>

<details>
<summary>Tâche 10 : ce qu'il faut regarder</summary>

Sur IOS-XE, `show isis database detail` et `show mpls ldp igp sync` ; sur IOS XR, `show mpls ldp igp sync`. Pendant l'attente, IS-IS annonce le lien avec la métrique maximale.
</details>

## Pour aller plus loin

- Ajoute IPv6 dans IS-IS en topologie multiple (*multi-topology*) sur tous les routeurs.
- Fais de P1 un routeur de niveau 1-2 et de PE2 un routeur de niveau 1 : que devient le LSP de PE1 vers PE2 ?
- Active `mpls ldp explicit-null` sur PE3 : que change-t-il pour la QoS sur le dernier saut ?

## Questions d'entretien

1. Qu'est-ce qu'un NET, et que contient-il ?
2. Différence entre niveau 1 et niveau 2 en IS-IS ?
3. Pourquoi IS-IS ne dépend-il pas d'IP pour fonctionner ?
4. Qu'est-ce que le PHP, et à quoi sert-il ?
5. Pourquoi la synchronisation LDP-IGP ?
6. Différence entre une étiquette `implicit-null` et `explicit-null` ?
7. Comment un routeur choisit-il son *router-id* LDP, et pourquoi le forcer ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
