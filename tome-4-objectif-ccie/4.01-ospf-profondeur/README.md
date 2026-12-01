# Lab 4.01 · OSPF en profondeur : NSSA, adresse de transfert, aires isolées et filtrage

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 4 h 30|
| **Blueprint** | CCIE EI v1.1 1.4 (OSPFv2), ENARSI 1.10 |
| **Prérequis** | Labs 2.05 à 2.08 |
| **Technologies** | Types de réseau et leurs incohérences, MTU et échange de bases, élection DR/BDR sans préemption, NSSA et traduction type 7 vers type 5, adresse de transfert (*forwarding address*), élection du traducteur, aire isolée du backbone et limites du lien virtuel, GRE dans l'aire 0 et routage récursif, authentification HMAC-SHA-256, `prefix-suppression`, filtrage de LSA de type 3 sur plusieurs ABR, GTSM (`ttl-security`), arrêt gracieux du processus, routeur stub au démarrage (`max-metric`), temporisations SPF et LSA |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Types de réseau et leurs incohérences · MTU et échange de bases · élection DR/BDR sans préemption · NSSA et traduction type 7 vers type 5 · adresse de transfert (*forwarding address*) · élection du traducteur · aire isolée du backbone et limites du lien virtuel · GRE dans l'aire 0 et routage récursif · authentification HMAC-SHA-256 · `prefix-suppression` · filtrage de LSA de type 3 sur plusieurs ABR · GTSM (`ttl-security`) · arrêt gracieux du processus · routeur stub au démarrage (`max-metric`) · temporisations SPF et LSA
> - **Points du blueprint** : CCIE EI v1.1 1.4 (OSPFv2), ENARSI 1.10
> - **Avant de commencer** : Labs 2.05 à 2.08
> - **Au programme** : 14 tâches, 10 tests de validation, 6 questions d'entretien
> - **Fiches de révision** : [OSPF](../../docs/fiches/ospf.md) · [GRE et DMVPN](../../docs/fiches/dmvpn.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Ce réseau OSPF « marche à peu près » : les voisins s'affichent, mais des routes manquent, et l'aire 2 n'a jamais fonctionné. On te demande de le remettre d'aplomb, puis d'appliquer plusieurs exigences qui interagissent entre elles. C'est exactement le genre de situation du CCIE : chaque modification a un effet de bord, et la commande qui « marche » sur un routeur ne suffit pas toujours.

## Règles

- Pas de route statique, pas de route par défaut ajoutée à la main.
- **EXT** appartient au partenaire : n'y touche pas.
- La `distribute-list` de **R1** est imposée par la sécurité : ne la modifie pas, ne la contourne pas sur R1.
- Les types d'aires ne changent pas : l'aire 1 reste NSSA, l'aire 2 reste une aire normale.
- Pas de `ip ospf mtu-ignore`.

## Topologie

![Topologie du lab 4.01](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 6 × Routeur IOL-XE 17.15, 1 × Routeur opérateur (IOL-XE)  
**RAM estimée** : ~4.1 Go · Fichier EVE : [`eve/Lab-4-01-OSPF-Profondeur.zip`](eve/Lab-4-01-OSPF-Profondeur.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **R1** | Ethernet0/0 | `10.0.123.1/24` | LAN (réseau) |
| **R1** | Loopback0 | `10.255.0.1/32` | Router-ID |
| **R1** | Loopback1 | `10.0.10.1/24` | Utilisateurs du siège (aire 0) |
| **R2** | Ethernet0/0 | `10.0.123.2/24` | LAN (réseau) |
| **R2** | Ethernet0/1 | `10.1.24.1/30` | R4 e0/0 |
| **R2** | Loopback0 | `10.255.0.2/32` | Router-ID |
| **R2** | Tunnel0 | `10.0.24.1/30` | R4 tu0 |
| **R3** | Ethernet0/0 | `10.0.123.3/24` | LAN (réseau) |
| **R3** | Ethernet0/1 | `10.1.35.1/30` | R5 e0/0 |
| **R3** | Loopback0 | `10.255.0.3/32` | Router-ID |
| **R4** | Ethernet0/0 | `10.1.24.2/30` | R2 e0/1 |
| **R4** | Ethernet0/1 | `10.1.45.1/30` | R5 e0/1 |
| **R4** | Ethernet0/2 | `10.2.46.1/30` | R6 e0/0 |
| **R4** | Loopback0 | `10.255.0.4/32` | Router-ID |
| **R4** | Tunnel0 | `10.0.24.2/30` | R2 tu0 |
| **R5** | Ethernet0/0 | `10.1.35.2/30` | R3 e0/1 |
| **R5** | Ethernet0/1 | `10.1.45.2/30` | R4 e0/1 |
| **R5** | Ethernet0/2 | `10.1.56.1/29` | EXT e0/0 |
| **R5** | Loopback0 | `10.255.0.5/32` | Router-ID |
| **EXT** | Ethernet0/0 | `10.1.56.6/29` | R5 e0/2 |
| **EXT** | Loopback1 | `172.16.1.1/24` | Réseau partenaire |
| **EXT** | Loopback2 | `172.16.2.1/24` | Réseau partenaire |
| **R6** | Ethernet0/0 | `10.2.46.2/30` | R4 e0/2 |
| **R6** | Loopback0 | `10.255.0.6/32` | Router-ID |
| **R6** | Loopback1 | `10.2.60.1/24` | Utilisateurs de l'aire 2 |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| Router-ID | `10.255.0.N` pour RN (Loopback0) |
| Référence de bande passante | 100 Gb/s sur tous les routeurs (`auto-cost reference-bandwidth 100000`) |
| Externes | R5 redistribue deux routes statiques vers le partenaire (`172.16.1.0/24`, `172.16.2.0/24`), étiquette 500 |
| Tunnel à créer | `Tunnel0` entre R2 et R4, `10.0.24.0/30` |

## Mise en place

Importe `eve/Lab-4-01-OSPF-Profondeur.zip` et démarre tout. Les routeurs ont leur état initial (voir [`configs/initial/`](configs/initial/)) : OSPF est configuré, avec ses défauts.

## Tâches

### Partie 1 : remettre l'aire 1 en état

**Tâche 1.** R2 et R4 sont voisins `FULL`, et pourtant ni R2 ne joint `10.255.0.4`, ni R4 ne joint `10.255.0.2`. Trouve pourquoi à partir de la base de données (pas de la configuration), puis corrige. Explique pourquoi l'adjacence se forme malgré tout.

**Tâche 2.** R3 et R5 ne deviennent jamais voisins. Dans quel état restent-ils, chacun de son côté ? Corrige sans `mtu-ignore`, et explique pourquoi cette commande serait une mauvaise idée ici.

**Tâche 3.** Une fois l'aire 1 rétablie, R2 et R3 voient les réseaux du partenaire (`172.16.1.0/24`, `172.16.2.0/24`), mais pas R1. Explique le mécanisme exact en lisant la LSA de type 5 sur R1. Qui a produit cette LSA, et pourquoi ce routeur-là ? Corrige en respectant les règles (pas de changement sur R1, pas de résumé de l'aire 1).

### Partie 2 : le segment de transit

**Tâche 4.** Sur le segment `10.0.123.0/24`, R1 doit être DR, R2 BDR, et R3 ne doit jamais tenir aucun des deux rôles. Applique-le, et explique pourquoi la modification des priorités ne suffit pas à elle seule.

**Tâche 5.** Le préfixe `10.0.123.0/24` ne doit plus apparaître dans aucune table de routage OSPF (les loopbacks et `10.0.10.0/24` restent joignables). Pas de filtrage : utilise le mécanisme prévu pour cela. Sur quel routeur la commande est-elle réellement indispensable ?

### Partie 3 : l'aire 2

**Tâche 6.** R6 ne connaît que l'aire 2, et personne ne connaît l'aire 2. Pourquoi ? Pourquoi un lien virtuel est-il impossible ici ? Raccorde l'aire 2 au backbone avec un tunnel GRE dans l'aire 0 entre R2 et R4 (adressage dans le tableau ci-dessus). Attention au choix des adresses source et destination du tunnel : explique le piège.

**Tâche 7.** Revérifie la table de R1 après la tâche 6. Les réseaux du partenaire ont-ils disparu ? Explique pourquoi, et rends ta correction de la tâche 3 indépendante de l'ajout ou du retrait d'un ABR.

### Partie 4 : sécurité et filtrage

**Tâche 8.** Authentifie toutes les adjacences de l'aire 0 en HMAC-SHA-256 (chaîne de clés `OSPF-AIRE0`, clé 1, `Ospf!CCIE2026`). Aucune adjacence de l'aire 0 ne doit tomber durablement : vérifie-les toutes, y compris celles que l'on oublie.

**Tâche 9.** Le partenaire ne doit rien savoir de l'aire 2 : aucun préfixe de l'aire 2 (y compris la loopback de R6) ne doit entrer dans l'aire 1. Où faut-il filtrer, et pourquoi un seul routeur ne suffit pas ? Quelle conséquence pour le trafic entre l'aire 2 et le partenaire ?

**Tâche 10.** *(Papier)* L'équipe propose de passer l'aire 1 en *totally NSSA* (`no-summary`) pour alléger R5. Que deviendraient : la route par défaut de R5, les externes du partenaire vus de l'aire 0, l'aire 2 (R4 est ABR), et ton filtrage de la tâche 9 ?

### Partie 5 : exploitation (complément CCIE EI 1.4.e et 1.4.f)

**Tâche 11.** Protège l'adjacence R4–R5 contre les paquets OSPF venus de plus d'un saut (GTSM, `ttl-security`). Quelle valeur de TTL les hellos portent-ils ensuite, et que se passe-t-il si un seul des deux côtés est configuré ? Pourquoi cette protection est-elle inutile sur un lien point à point… et pourtant demandée par les politiques de sécurité ?

**Tâche 12.** R4 doit être redémarré pour une mise à jour. Avant le redémarrage, retire-le **proprement** du routage (arrêt gracieux du processus OSPF, sans `no router ospf`) : sur R2, observe les LSA de R4 pendant l'opération (`show ip ospf database router 10.255.0.4`) et la table de routage. Remets OSPF en service. Quelle différence avec `ip ospf shutdown` sur une seule interface ?

**Tâche 13.** Pendant deux minutes après un redémarrage, R2 et R3 (les ABR) ne doivent attirer aucun trafic de transit tant que leurs tables ne sont pas complètes, sans pour autant être invisibles. Configure-le, puis vérifie avec `show ip ospf` et `show ip ospf database router` pendant les deux minutes qui suivent `clear ip ospf process` sur R3 : quelle métrique annoncent les liens de transit, et les loopbacks ?

**Tâche 14.** Accélère la convergence de l'aire 0 : premier calcul SPF 50 ms après un changement, attente suivante 200 ms, maximum 5 s ; mêmes valeurs pour la génération des LSA ; une LSA identique reçue moins de 100 ms après la précédente est ignorée. Mesure l'effet avec `show ip ospf | section SPF` et un `shutdown` sur un lien de l'aire 0 (compteur `SPF algorithm executed`, horodatage dans `show ip ospf statistics`). Quel est le risque de temporisations trop courtes ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **OSPF** ([fiche](../../docs/fiches/ospf.md))
>   - Adjacence bloquée en `EXSTART`/`EXCHANGE` : presque toujours un écart de **MTU** (`ip ospf mtu-ignore` masque le problème, aligne les MTU à la place).
>   - Pas de voisin du tout : zone, `hello`/`dead`, type de réseau, authentification, masque sur un réseau non-broadcast ou sous-réseau différent. `debug ip ospf adj` dit lequel.
>   - Les deux côtés d'un lien doivent avoir le **même type de réseau** (broadcast ↔ point-to-point : voisins FULL mais routes absentes à cause des LSA de type 2 incohérents).
>   - `network 10.0.0.0 0.0.0.255 area 0` utilise un masque **inversé** ; et une interface comptée dans deux `network` prend le premier qui correspond (le plus précis).
>   - Dans une zone *stub* ou *totally stubby*, **tous** les routeurs de la zone doivent avoir `area X stub` ; un seul oublié et les adjacences tombent (bit E du Hello).
>   - `default-information originate` n'injecte la route par défaut que si le routeur en possède une ; avec `always`, il l'annonce même sans, ce qui crée un trou noir si l'opérateur tombe.
>   - `passive-interface default` coupe aussi les Hello sur les liens vers les voisins : il faut ensuite `no passive-interface` sur chacun d'eux.
>   - Une route redistribuée en NSSA (type 7) n'est traduite en type 5 que par l'ABR qui a le **plus grand Router-ID** ; et l'adresse de transfert (FA) doit être joignable dans la zone 0, sinon la route est ignorée.
> - **GRE et DMVPN** ([fiche](../../docs/fiches/dmvpn.md))
>   - **Routage récursif** : annoncer le réseau de l'adresse de destination du tunnel **à travers** le tunnel le fait battre (`%TUN-5-RECURDOWN`) ; la route vers le pair doit toujours passer par le WAN physique (ou une front-door VRF).
>   - MTU du tunnel GRE : 1476 (24 octets d'en-tête) ; avec IPsec, descends à 1400 et `ip tcp adjust-mss 1360`.
>   - DMVPN phase 2 : les spokes doivent voir le **prochain saut d'origine** (EIGRP `no ip next-hop-self`, `no ip split-horizon`, OSPF en `broadcast` avec le hub DR, priorité 0 sur les spokes) ; en phase 3, c'est `ip nhrp redirect` (hub) + `ip nhrp shortcut` (spokes), et les résumés deviennent possibles.
>   - `ip nhrp map multicast dynamic` sur le hub et `ip nhrp map multicast <hub NBMA>` sur les spokes : sans cela, aucun Hello IGP ne traverse le mGRE.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip ospf neighbor` (R4, R5) | Tous les voisins `FULL`, R4 voit R2 sur `Tunnel0` |
| `show ip route 172.16.0.0 255.255.0.0 longer-prefixes` (R1) | Les deux réseaux du partenaire, `O E2` |
| `show ip ospf database external 172.16.1.0` (R1) | `Forward Address: 0.0.0.0`, produite par R3 |
| `show ip ospf interface Ethernet0/0` (R1) | `State DR`, authentification cryptographique HMAC-SHA-256 |
| `show ip route 10.0.123.0` (R4, R6) | Absent |
| `show ip route 10.2.60.0` (R1) / (R5) | Présent / absent |
| `ping 10.2.60.1 source 10.0.10.1` (R1) | OK |
| `show ip ospf interface Ethernet0/1 \| include TTL` (R4, R5) | `TTL security enabled, hop count 1` |
| `show ip ospf \| include maximum metric` (R3, dans les 2 min après `clear ip ospf process`) | `Originating router-LSAs with maximum metric`, délai restant |
| `show ip ospf \| section SPF` (R1) | `Initial SPF schedule delay 50 msecs`, `Minimum hold time 200 msecs`, `Maximum wait time 5000 msecs` |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip ospf neighbor` (R4, R5) → Tous les voisins `FULL`, R4 voit R2 sur `Tunnel0`
> - [ ] `show ip route 172.16.0.0 255.255.0.0 longer-prefixes` (R1) → Les deux réseaux du partenaire, `O E2`
> - [ ] `show ip ospf database external 172.16.1.0` (R1) → `Forward Address: 0.0.0.0`, produite par R3
> - [ ] `show ip ospf interface Ethernet0/0` (R1) → `State DR`, authentification cryptographique HMAC-SHA-256
> - [ ] `show ip route 10.0.123.0` (R4, R6) → Absent
> - [ ] `show ip route 10.2.60.0` (R1) / (R5) → Présent / absent
> - [ ] `ping 10.2.60.1 source 10.0.10.1` (R1) → OK
> - [ ] include TTL` (R4, R5) → `TTL security enabled, hop count 1`
> - [ ] include maximum metric` (R3, dans les 2 min après `clear ip ospf process`) → `Originating router-LSAs with maximum metric`, délai restant
> - [ ] section SPF` (R1) → `Initial SPF schedule delay 50 msecs`, `Minimum hold time 200 msecs`, `Maximum wait time 5000 msecs`
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Types de réseau et leurs incohérences · MTU et échange de bases · élection DR/BDR sans préemption · NSSA et traduction type 7 vers type 5 · adresse de transfert (*forwarding address*) · élection du traducteur · aire isolée du backbone et limites du lien virtuel · GRE dans l'aire 0 et routage récursif · authentification HMAC-SHA-256 · `prefix-suppression` · filtrage de LSA de type 3 sur plusieurs ABR · GTSM (`ttl-security`) · arrêt gracieux du processus · routeur stub au démarrage (`max-metric`) · temporisations SPF et LSA.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1</summary>

Compare la façon dont R2 et R4 décrivent ce lien dans leur LSA de routeur (`show ip ospf database router`). Le calcul SPF exige que chaque lien soit décrit dans les deux sens de la même manière.
</details>

<details>
<summary>Tâche 3</summary>

Une route externe n'est installée que si l'adresse de transfert de la LSA est joignable par une route OSPF interne. Regarde `show ip ospf database external` puis `show ip route` vers cette adresse, sur R1.
</details>

<details>
<summary>Tâche 6</summary>

Si R4 apprend la destination de son tunnel… par le tunnel lui-même, le tunnel tombe. Quelles adresses R4 apprendra-t-il en intra-aire 0 une fois le tunnel monté ?
</details>

## Pour aller plus loin

- Règle les temporisations de SPF et de LSA (`timers throttle spf`, `timers throttle lsa`) et mesure la convergence sur une coupure du lien R3–R5.
- Remplace le GRE par une conception qui n'en a pas besoin, et compare.
- Ajoute `max-metric router-lsa on-startup 60` sur R3 et observe le trafic pendant un redémarrage.

## Questions d'entretien

1. Décris les types de LSA 1 à 7 et l'endroit où chacun circule.
2. Qu'est-ce que l'adresse de transfert d'une LSA externe, et quand est-elle renseignée ?
3. Comment est élu le traducteur d'une NSSA ? Comment le forcer ?
4. Pourquoi un lien virtuel ne peut-il pas traverser une aire stub ou NSSA ?
5. Quels sont les symptômes d'une incohérence de type de réseau ? D'une incohérence de MTU ?
6. Quelle différence entre `prefix-suppression`, `passive-interface` et un filtrage de type 3 ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
