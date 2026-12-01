# Lab 3.20 · BGP opérateur : réflecteurs hiérarchiques, communautés et RPKI

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 5 h |
| **Blueprint** | CCIE EI v1.1 1.5 (BGP : réflexion de routes, communautés, politiques) ; hors CCIE EI : opérateur (SPCOR : politique de transit, RPKI) |
| **Prérequis** | Lab 3.15 (même cœur), labs 2.15 et 2.16 (BGP) |
| **Technologies** | iBGP à réflecteurs hiérarchiques (IOS XR et IOS-XE, `cluster-id`, `originator-id`, `cluster-list`), cœur sans BGP au sens du transfert (LDP), `next-hop-self` ; communautés de provenance et communautés d'action des clients, *local-preference* par type de voisin, politique de transit sans « vallée » (*valley-free*) ; RPL d'IOS XR (`prefix-set`, `community-set`, `route-policy`) ; validation d'origine RPKI (RTR, StayRTR), rejet des annonces invalides |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : iBGP à réflecteurs hiérarchiques (IOS XR et IOS-XE, `cluster-id`, `originator-id`, `cluster-list`) · cœur sans BGP au sens du transfert (LDP) · `next-hop-self` ; communautés de provenance et communautés d'action des clients · *local-preference* par type de voisin · politique de transit sans « vallée » (*valley-free*) ; RPL d'IOS XR (`prefix-set`, `community-set`, `route-policy`) ; validation d'origine RPKI (RTR, StayRTR) · rejet des annonces invalides
> - **Points du blueprint** : CCIE EI v1.1 1.5 (BGP : réflexion de routes, communautés, politiques) ; hors CCIE EI : opérateur (SPCOR : politique de transit, RPKI)
> - **Avant de commencer** : Lab 3.15 (même cœur), labs 2.15 et 2.16 (BGP)
> - **Au programme** : 10 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 30 · P2 ≈ 2 h 00 · P3 ≈ 1 h 30 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [BGP](../../docs/fiches/bgp.md) · [MPLS et L3VPN](../../docs/fiches/mpls.md) · [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

TransitNet devient un vrai opérateur Internet : il vend du transit à ses clients (NetCorp, AS 65001), achète lui-même du transit à un opérateur amont (AS 65300) et échange du trafic gratuitement avec un pair (AS 65400). Trois règles de métier s'imposent :

- **ne jamais transporter gratuitement** le trafic de l'amont vers le pair (ou l'inverse) : seuls les clients et TransitNet lui-même sont annoncés à l'amont et aux pairs ;
- préférer les routes des clients, puis celles des pairs, puis celles de l'amont ;
- ne plus jamais laisser une erreur d'annonce d'un autre réseau détourner le trafic d'un client : TransitNet adopte la **validation RPKI**.

Le cœur n'aura pas de session iBGP complète : deux niveaux de réflecteurs de routes, P1 et P2.

## Objectifs

- Construire un iBGP hiérarchique et lire les attributs de réflexion.
- Exprimer une politique commerciale avec des communautés et la *local-preference*.
- Écrire des politiques en RPL d'IOS XR.
- Mettre en place la validation d'origine RPKI et en mesurer l'effet.

## Topologie

![Topologie du lab 3.20](topology.svg)

<!-- labgen:resources:start -->
**9 nœuds** : 2 × IOS XRv 9000 24.3, 4 × Routeur IOL-XE 17.15, 2 × Routeur opérateur (IOL-XE), 1 × Ubuntu Server 24.04  
**RAM estimée** : ~32.0 Go · Fichier EVE : [`eve/Lab-3-20-BGP-Operateur.zip`](eve/Lab-3-20-BGP-Operateur.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **PE1** | GigabitEthernet0/0/0/0 | `172.20.0.0/31` | P1 Gi0/0/0/0 |
| **PE1** | GigabitEthernet0/0/0/1 | `172.20.0.2/31` | P2 e0/0 |
| **PE1** | GigabitEthernet0/0/0/2 | `172.22.1.1/30` | CE-NC e0/0 |
| **PE1** | Loopback0 | `172.20.255.1/32` | Router-ID, NET 49.0001.1720.2025.5001.00 |
| **P1** | GigabitEthernet0/0/0/0 | `172.20.0.1/31` | PE1 Gi0/0/0/0 |
| **P1** | GigabitEthernet0/0/0/1 | `172.20.0.4/31` | P2 e0/1 |
| **P1** | GigabitEthernet0/0/0/2 | `172.20.0.6/31` | PE2 e0/0 |
| **P1** | Loopback0 | `172.20.255.11/32` | Router-ID, NET 49.0001.1720.2025.5011.00 |
| **P2** | Ethernet0/0 | `172.20.0.3/31` | PE1 Gi0/0/0/1 |
| **P2** | Ethernet0/1 | `172.20.0.5/31` | P1 Gi0/0/0/1 |
| **P2** | Ethernet0/2 | `172.20.0.8/31` | PE2 e0/1 |
| **P2** | Ethernet0/3 | `172.20.0.10/31` | PE3 e0/0 |
| **P2** | Ethernet1/0 | `172.30.1.1/24` | RPKI e0 |
| **P2** | Ethernet1/0 | `172.30.1.1/24` | Validateur RPKI (IS-IS passif) |
| **P2** | Loopback0 | `172.20.255.12/32` | Router-ID, NET 49.0001.1720.2025.5012.00 |
| **PE2** | Ethernet0/0 | `172.20.0.7/31` | P1 Gi0/0/0/2 |
| **PE2** | Ethernet0/1 | `172.20.0.9/31` | P2 e0/2 |
| **PE2** | Ethernet0/2 | `172.22.2.1/30` | UPSTREAM e0/0 |
| **PE2** | Loopback0 | `172.20.255.2/32` | Router-ID, NET 49.0001.1720.2025.5002.00 |
| **PE3** | Ethernet0/0 | `172.20.0.11/31` | P2 e0/3 |
| **PE3** | Ethernet0/1 | `172.22.3.1/30` | PEER e0/0 |
| **PE3** | Loopback0 | `172.20.255.3/32` | Router-ID, NET 49.0001.1720.2025.5003.00 |
| **CE-NC** | Ethernet0/0 | `172.22.1.2/30` | PE1 Gi0/0/0/2 |
| **UPSTREAM** | Ethernet0/0 | `172.22.2.2/30` | PE2 e0/2 |
| **PEER** | Ethernet0/0 | `172.22.3.2/30` | PE3 e0/1 |
| **RPKI** | e0 | `172.30.1.10/24` | P2 e1/0 |
| **RPKI** | e1 | - | CLOUD0 (réseau) |
<!-- labgen:addressing:end -->

### Politique de TransitNet

| Communauté | Sens |
|---|---|
| `64500:100`, `64500:200`, `64500:300` | Posée à l'entrée : route apprise d'un client, d'un pair, de l'amont |
| `64500:999` | Route de TransitNet lui-même (agrégat `198.18.0.0/15`, annoncé par PE2 et PE3) |
| `64500:80` | Envoyée par un client : *local-preference* 80 (lien de secours) |
| `64500:3000` | Envoyée par un client : ne pas annoncer aux pairs |

| Voisin | *Local-preference* | Ce qu'il reçoit de TransitNet |
|---|---|---|
| Client | 200 | Tout (route par défaut comprise) |
| Pair | 150 | Clients et TransitNet seulement |
| Amont | 100 | Clients et TransitNet seulement |

| iBGP | Valeur |
|---|---|
| P1 | Réflecteur de niveau 1 ; clients : PE1, PE2, P2 |
| P2 | Réflecteur de niveau 2 ; client : PE3 ; lui-même client de P1 |

## Mise en place

1. Importe `eve/Lab-3-20-BGP-Operateur.zip` : le cœur est dans l'état final du lab 3.15 ; CE-NC, UPSTREAM et PEER sont configurés par leurs propriétaires.
2. RPKI : connecte-toi au serveur (identifiants de l'image EVE), copie le dossier [`configs/initial/RPKI/`](configs/initial/RPKI/) et lance `preparation-rpki.sh` (il lui faut Internet par Cloud0 pour installer StayRTR). Le fichier `vrp.json` tient lieu de dépôts RPKI : quatre ROA.

## Tâches

### Partie 1 : l'iBGP hiérarchique

**Tâche 1.** Configure les sessions iBGP selon le tableau (IPv4 unicast, sur les loopbacks). Pourquoi P2 a-t-il besoin d'un `cluster-id` explicite, et que se passerait-il si P1 et P2 avaient le même ?

**Tâche 2.** Une fois les sessions externes établies (partie 2), lis sur PE1 une route apprise par PE3 : `originator-id`, `cluster-list`, *next-hop*. Qui a modifié quoi ?

**Tâche 3.** Les P1 et P2 installent-ils les routes BGP dans leur table de routage ? Le trafic les traverse-t-il en IP ou en MPLS ? Que permet de faire un cœur « sans BGP » ?

### Partie 2 : la politique commerciale

**Tâche 4.** Établis la session avec NetCorp sur PE1 (IOS XR) : n'accepte que `192.0.2.0/24`, pose `64500:100`, *local-preference* 200 (ou 80 si le client envoie `64500:80`), annonce-lui tout. Utilise un `prefix-set` et un `community-set`.

**Tâche 5.** Établis les sessions avec l'amont (PE2) et le pair (PE3) : communautés de provenance, *local-preference*, et annonces **limitées** aux clients et à l'agrégat de TransitNet. Vérifie ce que reçoivent UPSTREAM et PEER (`show ip bgp`), puis ce que reçoit CE-NC.

**Tâche 6.** Depuis CE-NC, `traceroute 198.51.100.1 source 192.0.2.1`, puis `traceroute 192.0.2.1` depuis UPSTREAM : quel chemin ? Avant la partie 4, que se passe-t-il pour le trafic de l'amont vers `192.0.2.10` ? Pourquoi ?

**Tâche 7.** NetCorp ne veut plus être annoncé aux pairs. Fais-le **depuis CE-NC**, avec une communauté, sans modifier TransitNet. Vérifie sur PEER.

### Partie 3 : la sécurité du routage

**Tâche 8.** Connecte PE2 et PE3 au validateur RPKI (RTR, port 3323). Lis l'état de validation de chaque préfixe reçu (`show ip bgp rpki table`, `show ip bgp` : `V`, `I`, `N`). Explique l'état de `192.0.2.0/25` (amont), `192.0.2.0/24` (pair) et `203.0.113.0/24`.

**Tâche 9.** Rejette les annonces invalides à l'entrée des pairs et de l'amont. Refais les tests de la tâche 6. Pourquoi ne pas rejeter aussi les annonces « non trouvées » ?

**Tâche 10.** *(Papier)* Que protège la validation d'origine, et que ne protège-t-elle pas (chemin d'AS falsifié) ? Qu'apportent ASPA et BGPsec ? Où placer les validateurs et combien en prévoir ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **BGP** ([fiche](../../docs/fiches/bgp.md))
>   - Session eBGP entre loopbacks : `ebgp-multihop` (ou `ttl-security hops`) **et** une route vers la loopback du voisin, sinon la session reste `Idle`/`Active`.
>   - Session iBGP : les deux routeurs doivent se joindre par l'IGP et `update-source Loopback0` doit être des **deux** côtés ; sinon le TCP arrive d'une autre adresse et est refusé.
>   - Une route iBGP sans `next-hop-self` garde le prochain saut eBGP : apparaît dans `show ip bgp` avec `r` ou sans `>`, invalide tant que le prochain saut n'est pas joignable.
>   - Règle de *split horizon* iBGP : une route apprise d'un pair iBGP n'est pas renvoyée aux autres pairs iBGP ; il faut un maillage complet, des réflecteurs ou une confédération.
>   - `network 203.0.113.0 mask 255.255.255.0` n'annonce que si **exactement** ce préfixe est dans la table de routage (d'où la route statique vers `Null0`).
>   - Après un changement de route map ou de filtre : `clear ip bgp * soft` (ou `soft in`/`out`), jamais `clear ip bgp *` en production (la session tombe).
>   - Les communautés ne partent pas par défaut : `neighbor … send-community [both]` sur **chaque** voisin concerné, sinon la politique de l'opérateur ne voit rien.
>   - Ordre de choix : weight > local pref > local > AS-path le plus court > origine > MED > eBGP sur iBGP > métrique IGP vers le prochain saut > plus ancien > RID le plus bas. Le MED ne se compare qu'entre routes **du même AS voisin** (sauf `bgp always-compare-med`).
>   - Un `aggregate-address` sans `summary-only` annonce le résumé **et** les composants ; avec `as-set`, le résumé hérite de toutes les communautés (dont éventuellement `no-export`).
> - **MPLS et L3VPN** ([fiche](../../docs/fiches/mpls.md))
>   - LDP ne distribue des étiquettes que pour les préfixes **dans la table de routage** par l'IGP : une loopback de PE annoncée en /32 par OSPF mais résumée en /24 quelque part casse le LSP de bout en bout (sans message d'erreur, juste des paquets jetés sur le P).
>   - Le prochain saut d'une route VPNv4 doit être joignable **par une route étiquetée** : `next-hop-self` sur les sessions iBGP VPNv4 si le PE utilise un lien eBGP, et MTU ≥ 1508 sur le cœur pour deux étiquettes.
>   - Le `route-distinguisher` rend les préfixes uniques, le `route-target` décide qui importe : deux VRF avec le même RD et des RT différents fonctionnent, l'inverse aussi ; ne confonds pas en dépannage (`show bgp vpnv4 unicast all`).
>   - Sur IOS XR, rien n'est actif avant `commit` ; et une politique de routage (`route-policy`) est obligatoire sur chaque session **eBGP** sinon aucune route n'est échangée (`pass` au minimum).
> - **Linux, Wireshark et virtualisation** ([fiche](../../docs/fiches/outils.md))
>   - Dans EVE-NG, un nœud redémarré **perd** sa configuration si tu n'as pas fait `write memory` (startup-config) ; et *Export CFG* ne capture que la startup : les deux étapes sont nécessaires.
>   - Un filtre d'affichage Wireshark (`ip.addr==`) n'est pas un filtre de capture (`host`) : le premier masque, le second ne capture pas ; en dépannage de volume, capture tout puis filtre.
>   - `ip addr add` et `ip route add` sous Linux ne survivent pas au redémarrage ; passe par Netplan/NetworkManager/`/etc/network/interfaces` dès que c'est définitif.
>   - Un conteneur Docker en réseau `bridge` est derrière un NAT : il sort mais n'est joignable qu'avec `-p` ; en `host`, il partage la pile réseau de la VM (et ses ports).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show bgp ipv4 unicast summary` (P1) | PE1, PE2, P2 établis |
| `show bgp 100.100.0.0/16` (PE1) | `Originator: 172.20.255.3`, `Cluster list: 172.20.255.11, 172.20.255.12`, *local-preference* 150 |
| `show ip bgp` (UPSTREAM) | `192.0.2.0/24` et `198.18.0.0/15` seulement |
| `show ip bgp` (PEER) | `198.18.0.0/15` seulement, après la tâche 7 |
| `show ip bgp` (CE-NC) | Défaut, `198.51.100.0/24`, `203.0.113.0/24`, `100.100.0.0/16`, `198.18.0.0/15` ; pas de `192.0.2.0/25` après la partie 3 |
| `show ip bgp rpki servers` (PE2) | Session établie, 4 ROA reçues |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show bgp ipv4 unicast summary` (P1) → PE1, PE2, P2 établis
> - [ ] `show bgp 100.100.0.0/16` (PE1) → `Originator: 172.20.255.3`, `Cluster list: 172.20.255.11, 172.20.255.12`, *local-preference* 150
> - [ ] `show ip bgp` (UPSTREAM) → `192.0.2.0/24` et `198.18.0.0/15` seulement
> - [ ] `show ip bgp` (PEER) → `198.18.0.0/15` seulement, après la tâche 7
> - [ ] `show ip bgp` (CE-NC) → Défaut, `198.51.100.0/24`, `203.0.113.0/24`, `100.100.0.0/16`, `198.18.0.0/15` ; pas de `192.0.2.0/25` après la partie 3
> - [ ] `show ip bgp rpki servers` (PE2) → Session établie, 4 ROA reçues
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : iBGP à réflecteurs hiérarchiques (IOS XR et IOS-XE, `cluster-id`, `originator-id`, `cluster-list`) · cœur sans BGP au sens du transfert (LDP) · `next-hop-self` ; communautés de provenance et communautés d'action des clients · *local-preference* par type de voisin · politique de transit sans « vallée » (*valley-free*) ; RPL d'IOS XR (`prefix-set`, `community-set`, `route-policy`) ; validation d'origine RPKI (RTR, StayRTR) · rejet des annonces invalides.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 6 : le préfixe le plus long gagne</summary>

Sans validation, TransitNet accepte de l'amont `192.0.2.0/25` : une route plus précise que celle de NetCorp, que toute la table préfère, quelle que soit la *local-preference*.
</details>

## Pour aller plus loin

- Ajoute un second lien client vers NetCorp (sur PE3) et utilise `64500:80` pour en faire un secours.
- Mets en place un service de *blackhole* déclenché par le client (RTBH, communauté `65535:666`).
- Active ADD-PATH sur les réflecteurs pour que PE1 connaisse les deux sorties de l'agrégat de TransitNet.

## Questions d'entretien

1. Que contiennent `originator-id` et `cluster-list`, et à quoi servent-ils ?
2. Qu'est-ce qu'un réflecteur hiérarchique, et quand en a-t-on besoin ?
3. Qu'est-ce que la règle *valley-free* ?
4. Pourquoi les communautés plutôt que des listes de préfixes dans les politiques d'un opérateur ?
5. Que vérifie RPKI, et quels sont les trois états d'une route ?
6. Pourquoi ne rejette-t-on que les routes invalides ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
