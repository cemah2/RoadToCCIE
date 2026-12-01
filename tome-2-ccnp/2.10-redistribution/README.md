# Lab 2.10 · Redistribution mutuelle et contrôle des routes

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 3 h |
| **Blueprint** | ENARSI v1.2 1.1 (distance administrative), 1.2 (*route maps*), 1.3 (prévention des boucles : filtrage, marquage), 1.4 (redistribution) ; CCIE EI 1.2 (concepts de routage) |
| **Prérequis** | Labs 2.05 à 2.09 |
| **Technologies** | Redistribution EIGRP ↔ OSPF en deux points, métrique d'amorçage, `subnets`, marquage (*tags*), `route-map`, `prefix-list`, `distribute-list route-map … in`, résumé externe, distance administrative, retour de routes (*route feedback*) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Redistribution EIGRP ↔ OSPF en deux points · métrique d'amorçage · `subnets` · marquage (*tags*) · `route-map` · `prefix-list` · `distribute-list route-map … in` · résumé externe · distance administrative · retour de routes (*route feedback*)
> - **Points du blueprint** : ENARSI v1.2 1.1 (distance administrative), 1.2 (*route maps*), 1.3 (prévention des boucles : filtrage, marquage), 1.4 (redistribution) ; CCIE EI 1.2 (concepts de routage)
> - **Avant de commencer** : Labs 2.05 à 2.09
> - **Au programme** : 11 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 50 min · P2 ≈ 50 min · P3 ≈ 50 min · P4 ≈ 35 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Redistribution](../../docs/fiches/redistribution.md) · [OSPF](../../docs/fiches/ospf.md) · [EIGRP](../../docs/fiches/eigrp.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

NetCorp a racheté une filiale qui fonctionne sous EIGRP. En attendant une migration complète, les deux réseaux sont reliés par **deux** routeurs de frontière, pour la redondance. Une redistribution mutuelle en deux points est l'une des configurations les plus piégeuses du routage : routes qui reviennent dans leur domaine d'origine, chemins absurdes, boucles. Tu vas la monter naïvement, constater les dégâts, puis la sécuriser comme un professionnel.

## Objectifs

- Redistribuer dans les deux sens, avec les bonnes métriques d'amorçage.
- Comprendre comment la distance administrative crée des chemins sous-optimaux en redistribution à deux points.
- Marquer les routes à la redistribution et bloquer leur retour.
- Filtrer ce qui est redistribué et résumer les routes externes sans créer de boucle.

## Topologie

![Topologie du lab 2.10](topology.svg)

<!-- labgen:resources:start -->
**4 nœuds** : 4 × Routeur IOL-XE 17.15  
**RAM estimée** : ~2.3 Go · Fichier EVE : [`eve/Lab-2-10-Redistribution.zip`](eve/Lab-2-10-Redistribution.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **R1** | Ethernet0/0 | `10.1.2.1/24` | R2 e0/0 |
| **R1** | Ethernet0/1 | `10.1.3.1/24` | R3 e0/0 |
| **R1** | Loopback0 | `10.255.0.1/32` | Router ID (EIGRP) |
| **R1** | Loopback1 | `172.16.1.1/24` | LAN de la filiale (EIGRP) |
| **R1** | Loopback2 | `172.16.2.1/24` | Management de la filiale (EIGRP, à ne pas redistribuer) |
| **R1** | Loopback99 | `172.16.99.1/24` | Partenaire de la filiale (externe EIGRP) |
| **R2** | Ethernet0/0 | `10.1.2.2/24` | R1 e0/0 |
| **R2** | Ethernet0/1 | `10.2.4.2/24` | R4 e0/0 |
| **R2** | Loopback0 | `10.255.0.2/32` | Router ID (OSPF) |
| **R3** | Ethernet0/0 | `10.1.3.3/24` | R1 e0/1 |
| **R3** | Ethernet0/1 | `10.3.4.3/24` | R4 e0/1 |
| **R3** | Loopback0 | `10.255.0.3/32` | Router ID (OSPF) |
| **R4** | Ethernet0/0 | `10.2.4.4/24` | R2 e0/1 |
| **R4** | Ethernet0/1 | `10.3.4.4/24` | R3 e0/1 |
| **R4** | Loopback0 | `10.255.0.4/32` | Router ID (OSPF) |
| **R4** | Loopback1 | `192.168.4.1/24` | LAN du siège (OSPF) |
| **R4** | Loopback44 | `192.168.44.1/24` | Partenaire du siège (externe OSPF) |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-2-10-Redistribution.zip` et démarre tous les nœuds.
2. EIGRP 100 tourne entre R1, R2 et R3 ; OSPF 1 (zone 0) entre R2, R3 et R4. R1 injecte son partenaire `172.16.99.0/24` comme route externe EIGRP ; R4 injecte `192.168.44.0/24` comme route externe OSPF. Aucune redistribution entre les domaines.

## Règles

- Ne modifie **ni R1 ni R4** : tout se fait sur les routeurs de frontière.
- Convention de marquage : **100** pour une route venue d'EIGRP, **110** pour une route venue d'OSPF.
- Le réseau de management de la filiale (`172.16.2.0/24`) ne doit pas être annoncé dans OSPF.
- À la fin, le siège ne voit qu'**une** route pour les réseaux `172.16.0.0/16` de la filiale.

## Tâches

### Partie 1 : la redistribution naïve

**Tâche 1.** Sur R2, redistribue OSPF dans EIGRP **sans indiquer de métrique**. Que voit R1 ? Pourquoi ? Corrige avec une métrique d'amorçage (bande passante 10 000 kb/s, délai 100, fiabilité 255, charge 1, MTU 1500).

**Tâche 2.** Sur R2, redistribue EIGRP dans OSPF. Que voit R4 ? Avec quel type et quelle métrique ? Que se passerait-il sans le mot-clé `subnets` sur une version ancienne d'IOS ?

**Tâche 3.** Fais la même chose sur R3. Relève les tables de routage de R1 et R4. Tout semble fonctionner : pingue `172.16.99.1` et `192.168.44.1` depuis tous les routeurs.

### Partie 2 : les dégâts

**Tâche 4.** Sur R2 **et** R3, affiche la route vers `172.16.99.0/24`. L'un des deux passe par R4 pour joindre R1, qui est pourtant son voisin direct. Lequel ? Explique avec les distances administratives. Pourquoi est-ce l'un **ou** l'autre selon les démarrages ?

**Tâche 5.** Pourquoi le même problème n'existe-t-il pas pour `172.16.1.0/24` (interne EIGRP) ni pour `192.168.44.0/24` (externe OSPF) ?

**Tâche 6.** *(Papier)* Décris un scénario de panne où ce comportement crée une boucle de routage.

### Partie 3 : marquer et bloquer

**Tâche 7.** Sur R2 et R3, refais les redistributions avec des *route maps* : chaque route redistribuée reçoit l'étiquette de son domaine d'origine, et une route déjà marquée par l'**autre** domaine n'est jamais redistribuée en sens inverse. Vérifie les étiquettes sur R1 et R4.

**Tâche 8.** Le chemin de la tâche 4 est-il corrigé ? Pourquoi pas ? Empêche les routeurs de frontière d'**installer** depuis OSPF une route d'origine EIGRP, sans toucher aux distances administratives. Vérifie.

**Tâche 9.** *(Papier)* Quelle autre solution aurait-on pu employer avec la commande `distance` ? Quel est son inconvénient si on l'applique à toutes les routes externes OSPF ?

### Partie 4 : filtrer et résumer

**Tâche 10.** Empêche `172.16.2.0/24` d'entrer dans OSPF.

**Tâche 11.** Résume les réseaux `172.16.0.0/16` dans OSPF, sur les deux routeurs de frontière. Vérifie sur R4. Puis, depuis R4, pingue `172.16.50.1` (un réseau qui n'existe pas) avec `traceroute`. Que se passe-t-il entre R2 et R3 ? Corrige.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Redistribution** ([fiche](../../docs/fiches/redistribution.md))
>   - En redistribuant **dans** EIGRP, sans `default-metric` ou `metric` dans la commande, les routes ne sont pas injectées (métrique infinie) ; OSPF prend 20 par défaut, EIGRP rien.
>   - Redistribution mutuelle en deux points = boucle de routage ou mauvais chemin : marquer (`set tag`) à l'entrée et filtrer (`match tag` + `deny`) au retour, sur les deux routeurs.
>   - Un protocole ne redistribue que les routes **présentes dans la table de routage** par le protocole source : si un préfixe est appris à la fois par EIGRP (distance 90) et OSPF (110), seule l'entrée EIGRP est dans la table, et `redistribute ospf` ne le verra pas ; raisonne toujours en distance administrative.
>   - `redistribute connected` injecte toutes les interfaces, y compris le management et les loopbacks de test : utilise une route map.
>   - Le `subnets` d'OSPF n'existe plus sur IOS XE récent (toujours implicite) mais reste nécessaire sur les IOS classiques : sans lui, seules les routes en classe pleine passent.
>   - Les routes externes OSPF E2 gardent la métrique de redistribution tout au long du domaine : entre deux ASBR qui annoncent le même préfixe avec la même métrique, c'est le **coût vers l'ASBR** qui départage.
> - **OSPF** ([fiche](../../docs/fiches/ospf.md))
>   - Adjacence bloquée en `EXSTART`/`EXCHANGE` : presque toujours un écart de **MTU** (`ip ospf mtu-ignore` masque le problème, aligne les MTU à la place).
>   - Pas de voisin du tout : zone, `hello`/`dead`, type de réseau, authentification, masque sur un réseau non-broadcast ou sous-réseau différent. `debug ip ospf adj` dit lequel.
>   - Les deux côtés d'un lien doivent avoir le **même type de réseau** (broadcast ↔ point-to-point : voisins FULL mais routes absentes à cause des LSA de type 2 incohérents).
>   - `network 10.0.0.0 0.0.0.255 area 0` utilise un masque **inversé** ; et une interface comptée dans deux `network` prend le premier qui correspond (le plus précis).
> - **EIGRP** ([fiche](../../docs/fiches/eigrp.md))
>   - Les **valeurs K** doivent être identiques entre voisins ; et le numéro d'AS (ou le `autonomous-system` du mode nommé) aussi : sinon aucun voisin, sans message clair.
>   - Le résumé automatique (`auto-summary`) est désactivé par défaut sur les IOS récents mais pas sur tous : vérifie `show ip protocols` avant de chercher ailleurs une route manquante.
>   - `variance` ne répartit que sur des chemins qui satisfont la **condition de faisabilité** (RD < FD) : un chemin non faisable n'apparaît jamais, quelle que soit la variance.
>   - Un routeur `eigrp stub` n'annonce que ses routes connectées et résumées : si un stub est au milieu d'un chemin (transit), les routes derrière lui disparaissent ; d'où le `leak-map`.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip route eigrp` (R1) | `D EX` pour `192.168.4.0/24`, `192.168.44.0/24`, liens et loopbacks OSPF, via R2 et R3 |
| `show ip eigrp topology 192.168.4.0/24` (R1) | `Administrator tag is 110` |
| `show ip route ospf` (R4) | `O E2 172.16.0.0/16` via R2 et R3 ; aucun `172.16.2.0/24` |
| `show ip ospf database external 172.16.0.0` (R4) | `External Route Tag: 100` |
| `show ip route 172.16.99.0` (R2 et R3) | `D EX` via R1 sur les **deux** routeurs |
| `traceroute 172.16.50.1` (R4) | S'arrête sur R2 ou R3 (réseau inaccessible), sans boucle |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip route eigrp` (R1) → `D EX` pour `192.168.4.0/24`, `192.168.44.0/24`, liens et loopbacks OSPF, via R2 et R3
> - [ ] `show ip eigrp topology 192.168.4.0/24` (R1) → `Administrator tag is 110`
> - [ ] `show ip route ospf` (R4) → `O E2 172.16.0.0/16` via R2 et R3 ; aucun `172.16.2.0/24`
> - [ ] `show ip ospf database external 172.16.0.0` (R4) → `External Route Tag: 100`
> - [ ] `show ip route 172.16.99.0` (R2 et R3) → `D EX` via R1 sur les deux routeurs
> - [ ] `traceroute 172.16.50.1` (R4) → S'arrête sur R2 ou R3 (réseau inaccessible), sans boucle
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Redistribution EIGRP ↔ OSPF en deux points · métrique d'amorçage · `subnets` · marquage (*tags*) · `route-map` · `prefix-list` · `distribute-list route-map … in` · résumé externe · distance administrative · retour de routes (*route feedback*).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : la métrique d'amorçage</summary>

EIGRP ne sait pas traduire un coût OSPF en bande passante et délai : sans métrique, une route redistribuée a une métrique infinie et n'est pas annoncée (sauf pour les routes connectées et statiques).
</details>

<details>
<summary>Tâche 4 : comparer les distances</summary>

EIGRP interne : 90. OSPF (tous types) : 110. EIGRP externe : 170. Une route `D EX` perd contre la même route ramenée par OSPF depuis l'autre frontière.
</details>

<details>
<summary>Tâche 8 : filtrer à l'installation</summary>

`distribute-list route-map <nom> in` sous `router ospf` empêche l'installation d'une route OSPF dans la table, sans toucher à la base OSPF. Une *route map* peut faire `match tag`.
</details>

<details>
<summary>Tâche 11 : le résumé et sa route de rejet</summary>

Un résumé externe installe une route de rejet vers `Null0`, avec une distance de **254**. Que vaut une route OSPF de distance 110 pour le même préfixe, venue de l'autre frontière ?
</details>

## Pour aller plus loin

- Remplace le marquage par des distances par préfixe : `distance 171 0.0.0.0 255.255.255.255 <ACL>` sous `router ospf`.
- Ajoute un troisième protocole (RIP sur R1) et observe la redistribution en cascade.
- Termine la migration : passe la filiale sous OSPF et supprime la redistribution, c'est le sujet de NetCorp 07.

## Questions d'entretien

1. Pourquoi faut-il une métrique d'amorçage en EIGRP, et pas en OSPF ?
2. Qu'est-ce qu'un retour de route (*route feedback*) ? Comment l'empêcher ?
3. Pourquoi la redistribution en deux points crée-t-elle des chemins sous-optimaux ?
4. Comparer marquage, filtrage et réglage de distance pour sécuriser une redistribution.
5. Pourquoi un résumé externe peut-il créer une boucle entre deux ASBR ?
6. Que fait `distribute-list in` en OSPF, et que ne fait-il pas ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [R2](configs/solution/R2.cfg) et [R3](configs/solution/R3.cfg) (R1 et R4 sont inchangés).
