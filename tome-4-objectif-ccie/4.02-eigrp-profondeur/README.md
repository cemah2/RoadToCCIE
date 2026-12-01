# Lab 4.02 · EIGRP en profondeur : mode nommé, stub et leak-map, variance, résumés et filtrage par étiquette

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 4 h 30|
| **Blueprint** | CCIE EI v1.1 1.3 (EIGRP), ENARSI 1.9, ENARSI 1.1 |
| **Prérequis** | Lab 2.09 |
| **Technologies** | Valeurs K, Router-ID et routes externes, stub (`receive-only`, `connected`, `summary`, `redistributed`, `leak-map`), condition de faisabilité et `variance`, migration du mode classique au mode nommé sans coupure (`eigrp upgrade-cli`), métriques larges et `rib-scale`, résumé avec `leak-map`, bornage des requêtes, étiquettes de route, authentification HMAC-SHA-256, Stuck In Active (SIA-Query, `timers active-time`), arrêt gracieux (hello *goodbye*) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Valeurs K · Router-ID et routes externes · stub (`receive-only`, `connected`, `summary`, `redistributed`, `leak-map`) · condition de faisabilité et `variance` · migration du mode classique au mode nommé sans coupure (`eigrp upgrade-cli`) · métriques larges et `rib-scale` · résumé avec `leak-map` · bornage des requêtes · étiquettes de route · authentification HMAC-SHA-256 · Stuck In Active (SIA-Query, `timers active-time`) · arrêt gracieux (hello *goodbye*)
> - **Points du blueprint** : CCIE EI v1.1 1.3 (EIGRP), ENARSI 1.9, ENARSI 1.1
> - **Avant de commencer** : Lab 2.09
> - **Au programme** : 14 tâches, 8 tests de validation, 6 questions d'entretien
> - **Fiches de révision** : [EIGRP](../../docs/fiches/eigrp.md) · [Redistribution](../../docs/fiches/redistribution.md) · [Conception et architecture](../../docs/fiches/conception.md) · [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le réseau EIGRP de ce groupe a été monté par trois prestataires successifs. Il tourne en mode classique, une agence est isolée, une autre ne voit pas tout, et personne ne sait vraiment quels routeurs servent de transit. Tu le remets en état, tu le migres en mode nommé sans interruption, puis tu l'optimises.

## Règles

- Pas de route statique (hormis celles de R5 vers le partenaire, déjà en place), pas d'`offset-list`, pas de modification de `bandwidth` ou de `delay`.
- **PART** appartient au partenaire : n'y touche pas.
- La migration en mode nommé (tâche 7) ne doit faire tomber aucune adjacence.

## Topologie

![Topologie du lab 4.02](topology.svg)

<!-- labgen:resources:start -->
**6 nœuds** : 5 × Routeur IOL-XE 17.15, 1 × Routeur opérateur (IOL-XE)  
**RAM estimée** : ~3.5 Go · Fichier EVE : [`eve/Lab-4-02-EIGRP-Profondeur.zip`](eve/Lab-4-02-EIGRP-Profondeur.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **R5** | Ethernet0/0 | `10.0.15.2/30` | R1 e0/1 |
| **R5** | Ethernet0/1 | `10.0.25.2/30` | R2 e0/1 |
| **R5** | Ethernet0/2 | `192.168.50.1/30` | PART e0/0 |
| **R5** | Loopback0 | `10.255.0.5/32` | Router-ID |
| **R5** | Loopback1 | `10.5.1.1/24` | Serveurs du datacenter |
| **R5** | Loopback2 | `10.5.2.1/24` | Stockage du datacenter |
| **PART** | Ethernet0/0 | `192.168.50.2/30` | R5 e0/2 |
| **PART** | Loopback1 | `172.31.1.1/24` | Réseau du partenaire |
| **PART** | Loopback2 | `172.31.2.1/24` | Réseau du partenaire |
| **R1** | Ethernet0/0 | `10.0.12.1/30` | R2 e0/0 |
| **R1** | Ethernet0/1 | `10.0.15.1/30` | R5 e0/0 |
| **R1** | Ethernet0/2 | `10.0.13.1/30` | R3 e0/0 |
| **R1** | Ethernet0/3 | `10.0.14.1/30` | R4 e0/0 |
| **R1** | Loopback0 | `10.255.0.1/32` | Router-ID |
| **R1** | Loopback1 | `10.1.100.1/24` | Serveurs du siège |
| **R2** | Ethernet0/0 | `10.0.12.2/30` | R1 e0/0 |
| **R2** | Ethernet0/1 | `10.0.25.1/30` | R5 e0/1 |
| **R2** | Ethernet0/2 | `10.0.23.1/30` | R3 e0/1 |
| **R2** | Ethernet0/3 | `10.0.24.1/30` | R4 e0/1 |
| **R2** | Loopback0 | `10.255.0.2/32` | Router-ID |
| **R2** | Loopback1 | `10.2.100.1/24` | Téléphonie du siège |
| **R3** | Ethernet0/0 | `10.0.13.2/30` | R1 e0/2 |
| **R3** | Ethernet0/1 | `10.0.23.2/30` | R2 e0/2 |
| **R3** | Loopback0 | `10.255.0.3/32` | Router-ID |
| **R3** | Loopback1 | `10.3.1.1/24` | LAN 1 de l'agence A |
| **R3** | Loopback2 | `10.3.2.1/24` | LAN 2 de l'agence A |
| **R3** | Loopback3 | `10.3.3.1/24` | LAN 3 de l'agence A |
| **R4** | Ethernet0/0 | `10.0.14.2/30` | R1 e0/3 |
| **R4** | Ethernet0/1 | `10.0.24.2/30` | R2 e0/3 |
| **R4** | Loopback0 | `10.255.0.4/32` | Router-ID |
| **R4** | Loopback1 | `10.4.1.1/24` | LAN de l'agence B |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| Domaine | EIGRP AS 100 (`network 10.0.0.0`), Router-ID `10.255.0.N` |
| Lien de secours de l'agence B | R2–R4, `bandwidth 2000` des deux côtés |
| Externes | R5 redistribue deux routes statiques vers le partenaire (`172.31.1.0/24`, `172.31.2.0/24`) |
| Nom du processus en mode nommé | `HELIOS` |

## Mise en place

Importe `eve/Lab-4-02-EIGRP-Profondeur.zip` et démarre tout. L'état initial est dans [`configs/initial/`](configs/initial/).

## Tâches

### Partie 1 : remettre le domaine en état

**Tâche 1.** R4 n'a aucun voisin. Trouve la cause dans les journaux, sans lire la configuration de R4, et corrige.

**Tâche 2.** R3 connaît tout le réseau… sauf les deux réseaux du partenaire. Montre, depuis R1 puis depuis R3, la donnée qui explique cette absence. Corrige.

**Tâche 3.** Personne ne joint les LAN de l'agence A (`10.3.x.0/24`). R3 doit rester un routeur stub : corrige en conséquence.

### Partie 2 : maîtriser le transit

**Tâche 4.** Depuis R4, le trafic vers le datacenter (`10.5.1.0/24`, `10.5.2.0/24`) doit utiliser les deux liens, en proportion de leurs métriques, avec la plus petite `variance` possible. Calcule-la à partir de la table de topologie. Pourquoi `10.1.100.0/24` n'est-il pas partagé, même avec une variance de 100 ?

**Tâche 5.** Ni les agences (R3, R4) ni le datacenter (R5) ne doivent jamais servir de transit entre R1 et R2. Applique-le sans faire disparaître aucun réseau existant, partenaire compris.

**Tâche 6.** Coupe le lien R1–R2. Que deviennent les échanges entre les serveurs (`10.1.100.0/24`) et la téléphonie (`10.2.100.0/24`) ? Exigence : dans ce cas, **seuls** ces deux réseaux transitent par R3. Applique-la, teste, puis rétablis le lien.

### Partie 3 : migration en mode nommé

**Tâche 7.** Migre les cinq routeurs en mode nommé (`HELIOS`, AS 100) sans faire tomber une seule adjacence. Compare ensuite la métrique de `10.5.1.0/24` sur R4 dans la table de topologie et dans la table de routage. Ta variance de la tâche 4 est-elle encore la plus petite possible ?

### Partie 4 : résumés, filtrage, sécurité

**Tâche 8.** R5 n'annonce plus que `10.5.0.0/16` pour le datacenter. R1 et R2 n'envoient à R4 qu'une route par défaut et `10.5.0.0/16`. Vérifie la table de R1 : que remarques-tu, et quel serait le risque dans un réseau qui a une sortie Internet ? Que gagne-t-on pour les requêtes ?

**Tâche 9.** Les routes du partenaire sont marquées de l'étiquette `500` à leur redistribution. R3 ne doit pas les installer : filtre par l'étiquette, pas par les préfixes.

**Tâche 10.** Authentifie toutes les adjacences en HMAC-SHA-256 (`Eigrp!CCIE2026`), avec le moins de lignes possible.

**Tâche 11.** *(Papier)* `10.5.1.0/24` disparaît (mettons R5 sans `summary`). Décris les requêtes émises et reçues par chaque routeur, avant et après les tâches 5 et 8. Qu'est-ce qu'une route *Stuck In Active*, et qu'apporte le mécanisme SIA-Query/SIA-Reply ?

### Partie 5 : exploitation (complément CCIE EI 1.3.c)

**Tâche 12.** Provoque une vraie situation *Stuck In Active* : sur R4, bloque les paquets EIGRP **entrants** sur le lien vers R1 avec une ACL (`deny eigrp any any` puis `permit ip any any`, l'adjacence reste apparemment en place pendant le *hold time*), puis retire `10.3.1.0/24` sur R3. Observe sur R1 `show ip eigrp topology active` et les journaux. Combien de temps R1 attend-il avant de déclarer la route SIA, et que fait-il alors du voisin R4 ? Retire l'ACL.

**Tâche 13.** Réduis à une minute le temps pendant lequel R1, R2 et R5 attendent une réponse à leurs requêtes (`timers active-time`), et explique pourquoi ce réglage ne change rien au mécanisme SIA-Query de la tâche 11, mais change la durée de la panne. Quelle conception (tâches 5 et 8) rend ces deux réglages presque inutiles ?

**Tâche 14.** R5 doit être redémarré. Avant le redémarrage, arrête EIGRP proprement sur R5 (arrêt gracieux, sans supprimer la configuration), observe sur R1 la vitesse à laquelle `10.5.0.0/16` disparaît et compare avec un `shutdown` brutal de l'interface : combien de temps les voisins attendent-ils dans chaque cas ? Remets EIGRP en service. Quel message EIGRP permet l'arrêt gracieux ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **EIGRP** ([fiche](../../docs/fiches/eigrp.md))
>   - Les **valeurs K** doivent être identiques entre voisins ; et le numéro d'AS (ou le `autonomous-system` du mode nommé) aussi : sinon aucun voisin, sans message clair.
>   - Le résumé automatique (`auto-summary`) est désactivé par défaut sur les IOS récents mais pas sur tous : vérifie `show ip protocols` avant de chercher ailleurs une route manquante.
>   - `variance` ne répartit que sur des chemins qui satisfont la **condition de faisabilité** (RD < FD) : un chemin non faisable n'apparaît jamais, quelle que soit la variance.
>   - Un routeur `eigrp stub` n'annonce que ses routes connectées et résumées : si un stub est au milieu d'un chemin (transit), les routes derrière lui disparaissent ; d'où le `leak-map`.
>   - Le résumé sur interface (`ip summary-address eigrp`) crée une route vers `Null0` de distance 5 et **supprime** l'annonce des composants : sur un lien où les composants étaient nécessaires, le trafic est aspiré par le résumé.
>   - Mode nommé : tout ce qui touche aux interfaces (authentification HMAC-SHA-256, `passive-interface`, temporisateurs, `summary-address`) est sous `af-interface <nom>` ou `af-interface default` ; la redistribution, `variance` et `maximum-paths` sont sous `topology base`. Relis la hiérarchie avant de taper.
>   - Route en *Stuck-In-Active* : chercher le voisin qui ne répond pas à la requête (`show ip eigrp topology active`), souvent un lien saturé ou un routeur surchargé, pas la route elle-même.
> - **Redistribution** ([fiche](../../docs/fiches/redistribution.md))
>   - En redistribuant **dans** EIGRP, sans `default-metric` ou `metric` dans la commande, les routes ne sont pas injectées (métrique infinie) ; OSPF prend 20 par défaut, EIGRP rien.
>   - Redistribution mutuelle en deux points = boucle de routage ou mauvais chemin : marquer (`set tag`) à l'entrée et filtrer (`match tag` + `deny`) au retour, sur les deux routeurs.
>   - Un protocole ne redistribue que les routes **présentes dans la table de routage** par le protocole source : si un préfixe est appris à la fois par EIGRP (distance 90) et OSPF (110), seule l'entrée EIGRP est dans la table, et `redistribute ospf` ne le verra pas ; raisonne toujours en distance administrative.
>   - `redistribute connected` injecte toutes les interfaces, y compris le management et les loopbacks de test : utilise une route map.
> - **Conception et architecture** ([fiche](../../docs/fiches/conception.md))
>   - Répondre avec une technologie avant d'avoir listé les **contraintes** (budget, compétences, continuité de service, croissance) : en module Design, la justification vaut plus que le choix.
>   - Oublier le plan de retour arrière et la fenêtre de maintenance dans une migration : une procédure sans critère de succès mesurable ni point de non-retour n'est pas une procédure.
>   - Une redondance qui partage un point unique (deux liens dans la même gaine, deux opérateurs sur le même dernier kilomètre, deux cœurs sur la même alimentation) n'est pas une redondance.
>   - Résumer les routes aux frontières **avant** de dessiner l'adressage : un plan d'adressage non hiérarchique rend tout résumé impossible après coup.
> - **Linux, Wireshark et virtualisation** ([fiche](../../docs/fiches/outils.md))
>   - Dans EVE-NG, un nœud redémarré **perd** sa configuration si tu n'as pas fait `write memory` (startup-config) ; et *Export CFG* ne capture que la startup : les deux étapes sont nécessaires.
>   - Un filtre d'affichage Wireshark (`ip.addr==`) n'est pas un filtre de capture (`host`) : le premier masque, le second ne capture pas ; en dépannage de volume, capture tout puis filtre.
>   - `ip addr add` et `ip route add` sous Linux ne survivent pas au redémarrage ; passe par Netplan/NetworkManager/`/etc/network/interfaces` dès que c'est définitif.
>   - Un conteneur Docker en réseau `bridge` est derrière un NAT : il sort mais n'est joignable qu'avec `-p` ; en `host`, il partage la pile réseau de la VM (et ses ports).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show eigrp address-family ipv4 neighbors` (R1) | R2, R3, R4, R5 |
| `show eigrp protocols` (R3, R4, R5) | `Stub, connected, summary` (+ `redistributed` sur R5, `leak-map` sur R3) |
| `show ip route 10.5.0.0` (R4) | Deux chemins, `Traffic share count` différents |
| `show ip route` (R4) | Route par défaut, `10.5.0.0/16`, et rien d'autre de R1/R2 |
| `show ip route 172.31.1.0` (R1 / R3) | Présente / absente |
| `show ip route 10.2.100.0` (R1, lien R1–R2 coupé) | Via R3 |
| `show ip eigrp topology active` (R1, pendant la tâche 12) | `10.3.1.0/24` en état `A`, un voisin sans réponse (`r`), puis `%DUAL-3-SIA` |
| `show ip protocols \| include Active` (R1, R2, R5) | `Active Timer: 1 min` |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show eigrp address-family ipv4 neighbors` (R1) → R2, R3, R4, R5
> - [ ] `show eigrp protocols` (R3, R4, R5) → `Stub, connected, summary` (+ `redistributed` sur R5, `leak-map` sur R3)
> - [ ] `show ip route 10.5.0.0` (R4) → Deux chemins, `Traffic share count` différents
> - [ ] `show ip route` (R4) → Route par défaut, `10.5.0.0/16`, et rien d'autre de R1/R2
> - [ ] `show ip route 172.31.1.0` (R1 / R3) → Présente / absente
> - [ ] `show ip route 10.2.100.0` (R1, lien R1–R2 coupé) → Via R3
> - [ ] `show ip eigrp topology active` (R1, pendant la tâche 12) → `10.3.1.0/24` en état `A`, un voisin sans réponse (`r`), puis `%DUAL-3-SIA`
> - [ ] include Active` (R1, R2, R5) → `Active Timer: 1 min`
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Valeurs K · Router-ID et routes externes · stub (`receive-only`, `connected`, `summary`, `redistributed`, `leak-map`) · condition de faisabilité et `variance` · migration du mode classique au mode nommé sans coupure (`eigrp upgrade-cli`) · métriques larges et `rib-scale` · résumé avec `leak-map` · bornage des requêtes · étiquettes de route · authentification HMAC-SHA-256 · Stuck In Active (SIA-Query, `timers active-time`) · arrêt gracieux (hello *goodbye*).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 2</summary>

Une route externe EIGRP transporte l'identifiant du routeur qui l'a redistribuée. Compare `show ip eigrp topology 172.31.1.0/24` sur R1 avec l'en-tête de `show ip eigrp topology` sur R3.
</details>

<details>
<summary>Tâche 4</summary>

Un chemin n'est candidat au partage de charge que s'il est successeur réalisable : sa distance annoncée (RD) doit être strictement inférieure à la distance réalisable (FD) du successeur.
</details>

<details>
<summary>Tâche 7</summary>

Il existe une commande, sous `router eigrp 100`, qui réécrit le processus classique en mode nommé sur place.
</details>

## Pour aller plus loin

- Active BFD sur les liens R1–R5 et R2–R5 et mesure la convergence.
- Ajoute `eigrp stub` sur R1 par erreur : qu'arrive-t-il au reste du domaine ?
- Remplace la route par défaut résumée par une vraie route par défaut redistribuée, et compare le comportement quand R1 perd tous ses chemins.

## Questions d'entretien

1. Qu'est-ce que la condition de faisabilité, et pourquoi garantit-elle l'absence de boucle ?
2. Que change le mode stub sur les requêtes ? Et `leak-map` ?
3. Pourquoi deux routeurs avec le même Router-ID posent-ils problème en EIGRP, et seulement pour certaines routes ?
4. Qu'apportent les métriques larges, et pourquoi un `rib-scale` ?
5. Comment migrer du mode classique au mode nommé sans coupure ?
6. Qu'est-ce qu'une route SIA, et comment la prévenir ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
