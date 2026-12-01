# Lab 2.05 · OSPF multizone : rôles des routeurs et types de LSA

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 3 h |
| **Blueprint** | ENCOR v1.2 3.2.b (OSPFv2 en plusieurs zones) ; ENARSI v1.2 1.10.c (types de zones et de routeurs) ; CCIE EI 1.4 (OSPFv2) |
| **Prérequis** | Lab 1.06 (OSPF en zone unique) |
| **Technologies** | OSPFv2 multizone, ABR, ASBR, élection DR et BDR, LSA de types 1 à 5, routes `O`, `O IA`, `O E1`, `O E2`, redistribution filtrée par *route-map*, `auto-cost reference-bandwidth` |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : OSPFv2 multizone · ABR · ASBR · élection DR et BDR · LSA de types 1 à 5 · routes `O` · `O IA` · `O E1` · `O E2` · redistribution filtrée par *route-map* · `auto-cost reference-bandwidth`
> - **Points du blueprint** : ENCOR v1.2 3.2.b (OSPFv2 en plusieurs zones) ; ENARSI v1.2 1.10.c (types de zones et de routeurs) ; CCIE EI 1.4 (OSPFv2)
> - **Avant de commencer** : Lab 1.06 (OSPF en zone unique)
> - **Au programme** : 10 tâches, 5 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 35 min · P2 ≈ 20 min · P3 ≈ 1 h 10 · P4 ≈ 35 min · P5 ≈ 20 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [OSPF](../../docs/fiches/ospf.md) · [Redistribution](../../docs/fiches/redistribution.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

NetCorp regroupe son réseau étendu dans un domaine OSPF à trois zones : le backbone (zone 0) relie le siège, la zone 1 dessert le site de production, la zone 2 l'agence qui héberge les liaisons vers les partenaires. Avant de toucher aux zones spéciales et aux résumés (lab 2.06), tu dois savoir lire une base OSPF comme un livre : qui annonce quoi, dans quelle zone, et pourquoi une route a telle métrique.

## Objectifs

- Construire un domaine OSPF multizone et maîtriser l'élection du DR.
- Injecter des routes externes avec un contrôle fin (types E1 et E2, filtrage).
- Identifier chaque type de LSA, qui le génère et jusqu'où il se propage.
- Calculer à la main la métrique des routes intrazone, interzones et externes.
- Comprendre l'effet de la bande passante de référence.

## Topologie

![Topologie du lab 2.05](topology.svg)

<!-- labgen:resources:start -->
**6 nœuds** : 6 × Routeur IOL-XE 17.15  
**RAM estimée** : ~3.5 Go · Fichier EVE : [`eve/Lab-2-05-OSPF-Multizone.zip`](eve/Lab-2-05-OSPF-Multizone.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **R1** | Ethernet0/0 | `10.0.123.1/24` | BACKBONE (réseau) |
| **R1** | Ethernet0/1 | `10.1.4.1/24` | R4 e0/1 |
| **R1** | Loopback0 | `10.255.0.1/32` | Router ID, zone 0 |
| **R3** | Ethernet0/0 | `10.0.123.3/24` | BACKBONE (réseau) |
| **R3** | Loopback0 | `10.255.0.3/32` | Router ID, zone 0 |
| **R2** | Ethernet0/0 | `10.0.123.2/24` | BACKBONE (réseau) |
| **R2** | Ethernet0/1 | `10.2.5.2/24` | R5 e0/1 |
| **R2** | Loopback0 | `10.255.0.2/32` | Router ID, zone 0 |
| **R4** | Ethernet0/1 | `10.1.4.4/24` | R1 e0/1 |
| **R4** | Ethernet0/2 | `10.4.6.4/24` | R6 e0/2 |
| **R4** | Loopback0 | `10.255.0.4/32` | Router ID, zone 1 |
| **R4** | Loopback1 | `192.168.4.1/24` | LAN, zone 1 |
| **R6** | Ethernet0/2 | `10.4.6.6/24` | R4 e0/2 |
| **R6** | Loopback0 | `10.255.0.6/32` | Router ID, zone 1 |
| **R6** | Loopback1 | `192.168.6.1/24` | LAN, zone 1 |
| **R5** | Ethernet0/1 | `10.2.5.5/24` | R2 e0/1 |
| **R5** | Loopback0 | `10.255.0.5/32` | Router ID, zone 2 |
| **R5** | Loopback1 | `192.168.5.1/24` | LAN, zone 2 |
| **R5** | Loopback10 | `172.16.0.1/24` | Partenaire A (externe) |
| **R5** | Loopback11 | `172.16.1.1/24` | Partenaire B (externe) |
| **R5** | Loopback12 | `172.16.2.1/24` | Partenaire C (non annoncé) |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-2-05-OSPF-Multizone.zip` et démarre tous les nœuds.
2. Les interfaces et les loopbacks sont configurées. OSPF n'est configuré nulle part.

## Règles

- Processus OSPF 1, identifiant de routeur = adresse de Loopback0.
- Chaque Loopback0 et chaque LAN (Loopback1) appartient à la zone de son routeur (voir le schéma). Les Loopback1 doivent être annoncées avec leur vrai masque (`/24`).
- Sur le segment de backbone : R3 doit être DR, R1 BDR, et R2 ne doit **jamais** devenir DR ni BDR.
- Les réseaux des partenaires ne sont **pas** dans OSPF : ils y entrent par redistribution sur R5.

## Tâches

### Partie 1 : le domaine OSPF

**Tâche 1.** Configure OSPF sur les six routeurs selon le schéma. Les Loopback1 doivent apparaître en `/24` dans les tables de routage. Combien d'adjacences `FULL` chaque routeur a-t-il ?

**Tâche 2.** Règle l'élection sur le segment de backbone. Vérifie avec `show ip ospf neighbor` sur les trois routeurs. Si l'élection n'a pas le résultat attendu, explique pourquoi et corrige sans redémarrer les routeurs.

### Partie 2 : les routes externes

**Tâche 3.** Sur R5, redistribue les réseaux des partenaires dans OSPF avec une *route-map* : le partenaire A (`172.16.0.0/24`) en type E2, le partenaire B (`172.16.1.0/24`) en type E1, le partenaire C (`172.16.2.0/24`) **pas du tout**. Laisse la métrique externe par défaut.

### Partie 3 : lire la base OSPF

**Tâche 4.** Remplis ce tableau avec `show ip ospf database database-summary` sur R3 (zone 0), R6 (zone 1) et R5 (zone 2), puis justifie **chaque** nombre :

| Type de LSA | Zone 0 | Zone 1 | Zone 2 |
|---|---|---|---|
| 1 (Router) | | | |
| 2 (Network) | | | |
| 3 (Summary Net) | | | |
| 4 (Summary ASBR) | | | |
| 5 (External) | | | |

**Tâche 5.** Sur R6, affiche le LSA de type 3 qui décrit `10.0.123.0/24`. Qui l'a généré ? Quelle métrique contient-il, et quelle métrique R6 installe-t-il dans sa table ?

**Tâche 6.** Sur R3, affiche le LSA de type 1 de R1, puis celui de R5 (dans la base de quelle zone ?). Quels bits indiquent qu'un routeur est ABR ou ASBR ?

**Tâche 7.** Pourquoi R6 a-t-il besoin d'un LSA de type 4 pour utiliser les routes externes ? Pourquoi R2 n'en a-t-il pas besoin ? Vérifie avec `show ip ospf border-routers` sur R6 et R2.

### Partie 4 : les métriques

**Tâche 8.** Calcule **avant** de regarder, puis vérifie sur R6, la métrique de : `192.168.4.0/24`, `10.0.123.0/24`, `192.168.5.0/24`, `172.16.1.0/24` et `172.16.0.0/24`. Pour cette dernière, que signifie la *forward metric* ?

**Tâche 9.** Sur tous les routeurs, passe la bande passante de référence à 100 Gb/s. Que devient la métrique de chaque route de la tâche 8 ? Pourquoi celle de `172.16.0.0/24` ne bouge-t-elle pas ? Que se serait-il passé si tu avais oublié un routeur ?

### Partie 5 : questions de conception

**Tâche 10.** *(Papier)* Le lien R1–R4 tombe. Que devient la zone 1 ? Et si c'est le seul lien de R1 vers le segment de backbone qui tombe ?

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
> - **Redistribution** ([fiche](../../docs/fiches/redistribution.md))
>   - En redistribuant **dans** EIGRP, sans `default-metric` ou `metric` dans la commande, les routes ne sont pas injectées (métrique infinie) ; OSPF prend 20 par défaut, EIGRP rien.
>   - Redistribution mutuelle en deux points = boucle de routage ou mauvais chemin : marquer (`set tag`) à l'entrée et filtrer (`match tag` + `deny`) au retour, sur les deux routeurs.
>   - Un protocole ne redistribue que les routes **présentes dans la table de routage** par le protocole source : si un préfixe est appris à la fois par EIGRP (distance 90) et OSPF (110), seule l'entrée EIGRP est dans la table, et `redistribute ospf` ne le verra pas ; raisonne toujours en distance administrative.
>   - `redistribute connected` injecte toutes les interfaces, y compris le management et les loopbacks de test : utilise une route map.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip ospf neighbor` (R2) | R3 `FULL/DR`, R1 `FULL/BDR`, R5 `FULL/BDR` ou `FULL/DR` |
| `show ip ospf neighbor` (R1) | R2 `FULL/DROTHER` |
| `show ip route ospf` (R6) | Routes `O`, `O IA`, `O E1` (`172.16.1.0`) et `O E2` (`172.16.0.0`) ; aucune route `172.16.2.0` |
| `show ip ospf border-routers` (R6) | R1 (ABR, intrazone) et R5 (ASBR, interzones) |
| `show ip ospf database external` | Deux LSA, origine `10.255.0.5` |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip ospf neighbor` (R2) → R3 `FULL/DR`, R1 `FULL/BDR`, R5 `FULL/BDR` ou `FULL/DR`
> - [ ] `show ip ospf neighbor` (R1) → R2 `FULL/DROTHER`
> - [ ] `show ip route ospf` (R6) → Routes `O`, `O IA`, `O E1` (`172.16.1.0`) et `O E2` (`172.16.0.0`) ; aucune route `172.16.2.0`
> - [ ] `show ip ospf border-routers` (R6) → R1 (ABR, intrazone) et R5 (ASBR, interzones)
> - [ ] `show ip ospf database external` → Deux LSA, origine `10.255.0.5`
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : OSPFv2 multizone · ABR · ASBR · élection DR et BDR · LSA de types 1 à 5 · routes `O` · `O IA` · `O E1` · `O E2` · redistribution filtrée par *route-map* · `auto-cost reference-bandwidth`.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : les loopbacks en /24</summary>

Par défaut, OSPF annonce une loopback en `/32` (type de réseau *loopback*). `ip ospf network point-to-point` sur l'interface fait annoncer le vrai masque.
</details>

<details>
<summary>Tâche 2 : une élection sans préemption</summary>

Un DR élu le reste tant qu'il est là, même si un routeur de priorité plus élevée arrive. Réinitialise les adjacences du segment (`clear ip ospf process`) après avoir réglé les priorités.
</details>

<details>
<summary>Tâche 4 : qui génère quoi</summary>

Type 1 : chaque routeur, dans chaque zone où il a une interface. Type 2 : le DR de chaque segment multiaccès qui a un DR. Type 3 : chaque ABR, pour chaque préfixe d'une autre zone. Type 4 : un ABR, pour un ASBR situé dans une autre zone. Type 5 : l'ASBR, propagé dans tout le domaine (sauf zones spéciales).
</details>

<details>
<summary>Tâche 8 : les coûts</summary>

Interfaces IOL : 10 Mb/s, soit un coût de 10 avec la référence par défaut (100 Mb/s). Loopback : coût 1. Une route E1 additionne la métrique externe et le coût jusqu'à l'ASBR ; une route E2 garde la métrique externe seule.
</details>

## Pour aller plus loin

- Change le partenaire A en E1 avec une métrique 1000, et observe le choix entre deux ASBR qui annonceraient le même préfixe (ajoute une loopback `172.16.0.1/24` sur R4 et redistribue-la aussi).
- Regarde le champ *forwarding address* d'un LSA de type 5 : quand vaut-il autre chose que `0.0.0.0` ?

## Questions d'entretien

1. Quels sont les types de LSA 1 à 5, qui les génère et quelle est leur portée ?
2. Pourquoi l'élection du DR n'est-elle pas préemptive ? Comment empêcher un routeur de devenir DR ?
3. Différence entre E1 et E2 ? Lequel choisir quand il y a plusieurs ASBR ?
4. À quoi sert un LSA de type 4 ?
5. Pourquoi toutes les zones doivent-elles toucher la zone 0 ?
6. Pourquoi régler la même bande passante de référence sur tous les routeurs ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [R1](configs/solution/R1.cfg), [R2](configs/solution/R2.cfg), [R3](configs/solution/R3.cfg), [R4](configs/solution/R4.cfg), [R5](configs/solution/R5.cfg) et [R6](configs/solution/R6.cfg).
