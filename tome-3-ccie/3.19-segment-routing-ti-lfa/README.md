# Lab 3.19 · Segment Routing et TI-LFA sur le cœur de TransitNet

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 4 h |
| **Blueprint** | Hors CCIE EI : opérateur (SPCOR : Segment Routing, TI-LFA) ; CCIE EI v1.1 3.2 (MPLS, pour le transport) |
| **Prérequis** | Lab 3.15 (même cœur) |
| **Technologies** | SR-MPLS avec IS-IS : SRGB, *prefix-SID* (index et étiquette), *adjacency-SID*, préférence SR ou LDP pendant la migration, retrait de LDP ; protection rapide : LFA, espaces P et Q, TI-LFA et liste de segments de secours ; `traceroute mpls` en SR |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : SR-MPLS avec IS-IS : SRGB · *prefix-SID* (index et étiquette) · *adjacency-SID* · préférence SR ou LDP pendant la migration · retrait de LDP ; protection rapide : LFA · espaces P et Q · TI-LFA et liste de segments de secours ; `traceroute mpls` en SR
> - **Points du blueprint** : Hors CCIE EI : opérateur (SPCOR : Segment Routing, TI-LFA) ; CCIE EI v1.1 3.2 (MPLS, pour le transport)
> - **Avant de commencer** : Lab 3.15 (même cœur)
> - **Au programme** : 9 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 20 · P2 ≈ 55 min · P3 ≈ 1 h 45 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [MPLS et L3VPN](../../docs/fiches/mpls.md) · [Haute disponibilité et convergence](../../docs/fiches/fhrp.md) · [Conception et architecture](../../docs/fiches/conception.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

TransitNet veut simplifier son cœur : un seul protocole (IS-IS) au lieu de deux (IS-IS et LDP), et une protection en moins de 50 ms sur toute la topologie, ce que LDP ne sait pas garantir. Deux décisions d'architecture viennent d'être appliquées :

- le lien P1–P2 est désormais une liaison longue distance, de métrique **30** ;
- les PE ne portent plus le bit de surcharge : ils peuvent servir de transit en dernier recours.

Ta mission : migrer de LDP vers **Segment Routing** sans coupure, puis activer **TI-LFA**.

## Objectifs

- Activer SR-MPLS sur IS-IS, sur IOS XR et IOS-XE, et lire les SID.
- Migrer de LDP à SR sans interruption, puis retirer LDP.
- Comprendre pourquoi LFA ne protège pas tout, et comment TI-LFA y parvient.

## Topologie

![Topologie du lab 3.19](topology.svg)

<!-- labgen:resources:start -->
**5 nœuds** : 2 × IOS XRv 9000 24.3, 3 × Routeur IOL-XE 17.15  
**RAM estimée** : ~29.1 Go · Fichier EVE : [`eve/Lab-3-19-SR-TI-LFA.zip`](eve/Lab-3-19-SR-TI-LFA.zip)  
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
| SRGB | `16000` à `23999` sur tous les routeurs |
| *Prefix-SID* (index) | PE1 1, PE2 2, PE3 3, P1 11, P2 12 : l'étiquette est `16000 + index` |
| Protection | TI-LFA par préfixe, sur tous les liens du cœur |

## Mise en place

Importe `eve/Lab-3-19-SR-TI-LFA.zip` : le cœur est dans l'état final du lab 3.15 (IS-IS et LDP), avec les deux décisions ci-dessus déjà appliquées.

## Tâches

### Partie 1 : Segment Routing

**Tâche 1.** Relève l'état de départ : `traceroute mpls ipv4 172.20.255.3/32` depuis PE1, et les étiquettes de `172.20.255.3/32` sur PE1 et P2.

**Tâche 2.** Active SR-MPLS dans IS-IS sur tous les routeurs, avec le SRGB et les *prefix-SID* du plan, **sans** encore préférer SR. Vérifie : `show isis segment-routing label table` (XR), `show isis segment-routing prefix-sid-map` ou `show mpls forwarding-table` (XE), `show isis database verbose` pour le LSP de PE3. Où voit-on l'index ? Et les *adjacency-SID* ?

**Tâche 3.** Pourquoi l'étiquette d'un préfixe est-elle la **même** sur tous les routeurs, alors qu'avec LDP chaque routeur choisissait la sienne ? Que se passerait-il si un routeur avait un SRGB différent ?

### Partie 2 : la migration

**Tâche 4.** Le trafic utilise-t-il SR ou LDP à ce stade ? Fais préférer SR partout (`sr-prefer` sur IOS XR, `sr-label-preferred` sur IOS-XE), routeur par routeur, en vérifiant avec `traceroute mpls` qu'aucun chemin ne se casse entre deux étapes. Pourquoi un routeur SR peut-il envoyer vers un voisin encore en LDP ?

**Tâche 5.** Retire LDP de tous les routeurs. Vérifie que les LSP fonctionnent (`ping mpls ipv4` vers chaque loopback) et qu'il ne reste aucune session LDP.

### Partie 3 : la protection

**Tâche 6.** Calcule sur papier, pour PE1 et la destination PE3 (`172.20.255.3/32`), le chemin principal et le chemin après convergence si le lien PE1–P2 tombe. P1 est-il un LFA (condition `dist(P1, PE3) < dist(P1, PE1) + dist(PE1, PE3)`) ? Pourquoi ?

**Tâche 7.** Active TI-LFA sur tous les routeurs. Sur PE1, lis le secours calculé pour `172.20.255.3/32` : interface de sortie, **liste de segments**. Retrouve-la à partir des espaces P et Q de la tâche 6.

**Tâche 8.** Lance un `ping` rapide et continu de PE1 vers PE3 (`ping 172.20.255.3 source 172.20.255.1 count 10000` ou `repeat`), puis coupe le lien PE1–P2 **côté P2**. Combien de paquets perdus ? Que se passe-t-il pendant les quelques secondes qui suivent (secours, puis convergence d'IS-IS) ?

**Tâche 9.** *(Papier)* TI-LFA protège-t-il **toutes** les destinations de PE1 contre la perte d'un de ses liens ? Quelles pannes, en revanche, ne peut-il couvrir pour joindre PE3 (pense à son unique lien) ? Que proposerais-tu ?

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
> - **Haute disponibilité et convergence** ([fiche](../../docs/fiches/fhrp.md))
>   - BFD doit être activé dans le protocole (`bfd all-interfaces` ou `neighbor … fall-over bfd`) **en plus** de `bfd interval` sur l'interface : l'un sans l'autre ne crée aucune session (`show bfd neighbors` vide).
>   - BFD en mode écho a besoin que le voisin réponde aux paquets dont la source est l'adresse locale : `no ip redirects` sur l'interface, et uRPF strict le casse.
>   - Les temporisateurs rapides (OSPF `hello 1 dead 3`, HSRP msec) ne servent à rien si le **lien physique** met 5 s à être détecté down (`carrier-delay`), ou si le switch intermédiaire masque la coupure : BFD existe pour ça.
>   - LFA ne protège que si une **alternative sans boucle** existe topologiquement (triangle, pas carré) ; `show ip ospf rib` / `show ip route … repair-paths` le dit, pas la configuration.
> - **Conception et architecture** ([fiche](../../docs/fiches/conception.md))
>   - Répondre avec une technologie avant d'avoir listé les **contraintes** (budget, compétences, continuité de service, croissance) : en module Design, la justification vaut plus que le choix.
>   - Oublier le plan de retour arrière et la fenêtre de maintenance dans une migration : une procédure sans critère de succès mesurable ni point de non-retour n'est pas une procédure.
>   - Une redondance qui partage un point unique (deux liens dans la même gaine, deux opérateurs sur le même dernier kilomètre, deux cœurs sur la même alimentation) n'est pas une redondance.
>   - Résumer les routes aux frontières **avant** de dessiner l'adressage : un plan d'adressage non hiérarchique rend tout résumé impossible après coup.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show isis segment-routing label table` (PE1) | `16001` à `16012` pour les cinq loopbacks |
| `show mpls forwarding-table labels 16003` (P2) | `Pop Label` vers PE3 |
| `traceroute mpls ipv4 172.20.255.3/32` (PE1) | Étiquette `16003` de bout en bout, retirée par P2 |
| `show mpls ldp neighbor` (tous) | Plus aucune session |
| `show isis fast-reroute 172.20.255.3/32 detail` (PE1) | Secours TI-LFA par P1, liste de segments `16002` puis `16003` |
| *Ping* continu pendant la coupure | Quelques paquets perdus au plus (détection de la panne dans EVE) |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show isis segment-routing label table` (PE1) → `16001` à `16012` pour les cinq loopbacks
> - [ ] `show mpls forwarding-table labels 16003` (P2) → `Pop Label` vers PE3
> - [ ] `traceroute mpls ipv4 172.20.255.3/32` (PE1) → Étiquette `16003` de bout en bout, retirée par P2
> - [ ] `show mpls ldp neighbor` (tous) → Plus aucune session
> - [ ] `show isis fast-reroute 172.20.255.3/32 detail` (PE1) → Secours TI-LFA par P1, liste de segments `16002` puis `16003`
> - [ ] *Ping* continu pendant la coupure → Quelques paquets perdus au plus (détection de la panne dans EVE)
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : SR-MPLS avec IS-IS : SRGB · *prefix-SID* (index et étiquette) · *adjacency-SID* · préférence SR ou LDP pendant la migration · retrait de LDP ; protection rapide : LFA · espaces P et Q · TI-LFA et liste de segments de secours ; `traceroute mpls` en SR.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 6 : attention aux égalités</summary>

P1 joint PE3 par deux chemins de même coût, dont l'un repasse par PE1 : la condition LFA est stricte.
</details>

<details>
<summary>Tâche 7 : où va le secours</summary>

Le secours suit le chemin **après convergence**. Depuis P1, quel nœud amène sûrement vers PE3 sans repasser par PE1 ?
</details>

## Pour aller plus loin

- Active la protection des nœuds (*node protection*) et compare les listes de segments.
- Active la prévention des micro-boucles (`microloop avoidance segment-routing` sur IOS XR) et explique ce qu'elle corrige.
- Construis une politique SR-TE de PE2 vers PE1 qui passe obligatoirement par P2 (*explicit path*), ou utilise un *Flexible Algorithm* qui évite le lien de métrique 30.
- Ajoute un îlot LDP (P2 seul) et un *mapping server* pour l'interconnexion SR-LDP.

## Questions d'entretien

1. Différence entre *prefix-SID* et *adjacency-SID* ?
2. Qu'est-ce que le SRGB, et pourquoi le garder identique partout ?
3. Comment migrer de LDP à SR sans coupure ?
4. Qu'est-ce qu'un LFA, et pourquoi ne protège-t-il pas toutes les topologies ?
5. Que fait TI-LFA de plus ? Pourquoi « post-convergence » ?
6. Que sont les espaces P et Q ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
