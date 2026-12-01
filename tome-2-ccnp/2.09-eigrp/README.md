# Lab 2.09 · EIGRP classique puis nommé : DUAL, partage inégal, stub et résumés

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 3 h |
| **Blueprint** | ENCOR v1.2 3.2.a (EIGRP et OSPF : concepts) ; ENARSI v1.2 1.9 (EIGRP classique et nommé : voisinage, authentification, DUAL, stub, partage de charge, métriques) ; CCIE EI 1.3 |
| **Prérequis** | Lab 1.06, labs 2.05 à 2.08 |
| **Technologies** | EIGRP classique (AS 100) et nommé, métrique composite classique et large (*wide metrics*), DUAL (FD, RD, condition de faisabilité, successeur et successeur faisable), `variance`, `eigrp stub`, résumé par interface, migration `eigrp upgrade-cli`, authentification HMAC-SHA-256 |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : EIGRP classique (AS 100) et nommé · métrique composite classique et large (*wide metrics*) · DUAL (FD, RD, condition de faisabilité, successeur et successeur faisable) · `variance` · `eigrp stub` · résumé par interface · migration `eigrp upgrade-cli` · authentification HMAC-SHA-256
> - **Points du blueprint** : ENCOR v1.2 3.2.a (EIGRP et OSPF : concepts) ; ENARSI v1.2 1.9 (EIGRP classique et nommé : voisinage, authentification, DUAL, stub, partage de charge, métriques) ; CCIE EI 1.3
> - **Avant de commencer** : Lab 1.06, labs 2.05 à 2.08
> - **Au programme** : 10 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 55 min · P2 ≈ 20 min · P3 ≈ 35 min · P4 ≈ 1 h 10 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [EIGRP](../../docs/fiches/eigrp.md) · [Conception et architecture](../../docs/fiches/conception.md) · [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Une filiale de NetCorp utilise EIGRP depuis quinze ans, configuré « à l'ancienne ». Le siège (R1) joint le datacenter (R4) par une fibre à 100 Mb/s (via R2) et par un vieux lien à 10 Mb/s (via R3). On te demande de comprendre précisément comment EIGRP choisit ses chemins, d'utiliser le lien de secours en partage de charge, de protéger le réseau contre les requêtes inutiles, puis de moderniser la configuration en mode nommé, sans coupure.

## Objectifs

- Calculer à la main les métriques EIGRP et appliquer la condition de faisabilité.
- Observer la bascule instantanée vers un successeur faisable, et l'état *active* quand il n'y en a pas.
- Partager la charge sur des chemins de coûts inégaux.
- Limiter la portée des requêtes avec les routeurs *stub* et les résumés.
- Migrer en mode nommé et comprendre les métriques larges.

## Topologie

![Topologie du lab 2.09](topology.svg)

<!-- labgen:resources:start -->
**5 nœuds** : 5 × Routeur IOL-XE 17.15  
**RAM estimée** : ~2.9 Go · Fichier EVE : [`eve/Lab-2-09-EIGRP.zip`](eve/Lab-2-09-EIGRP.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **R5** | Ethernet0/0 | `10.1.5.5/24` | R1 e0/2 |
| **R5** | Loopback0 | `10.255.0.5/32` | Router ID |
| **R5** | Loopback1 | `192.168.50.1/24` | LAN de l'agence |
| **R1** | Ethernet0/0 | `10.1.2.1/24` | R2 e0/0 |
| **R1** | Ethernet0/1 | `10.1.3.1/24` | R3 e0/0 |
| **R1** | Ethernet0/2 | `10.1.5.1/24` | R5 e0/0 |
| **R1** | Loopback0 | `10.255.0.1/32` | Router ID |
| **R2** | Ethernet0/0 | `10.1.2.2/24` | R1 e0/0 |
| **R2** | Ethernet0/1 | `10.2.4.2/24` | R4 e0/0 |
| **R2** | Loopback0 | `10.255.0.2/32` | Router ID |
| **R3** | Ethernet0/0 | `10.1.3.3/24` | R1 e0/1 |
| **R3** | Ethernet0/1 | `10.3.4.3/24` | R4 e0/1 |
| **R3** | Loopback0 | `10.255.0.3/32` | Router ID |
| **R4** | Ethernet0/0 | `10.2.4.4/24` | R2 e0/1 |
| **R4** | Ethernet0/1 | `10.3.4.4/24` | R3 e0/1 |
| **R4** | Loopback0 | `10.255.0.4/32` | Router ID |
| **R4** | Loopback1 | `192.168.40.1/24` | Serveurs |
| **R4** | Loopback2 | `192.168.41.1/24` | Stockage |
<!-- labgen:addressing:end -->

Les interfaces IOL annoncent 10 Mb/s et un délai de 1000 µs ; les loopbacks 8 Gb/s et 5000 µs. Les liens « 100 Mb/s » sont simulés par `bandwidth 100000` aux deux extrémités.

## Mise en place

1. Importe `eve/Lab-2-09-EIGRP.zip` et démarre tous les nœuds.
2. EIGRP classique (AS 100) tourne sur les cinq routeurs, avec les valeurs par défaut.

## Règles

- Les calculs se font **avant** de regarder la sortie du routeur.
- Pour simuler une panne de lien, éteins les **deux** extrémités.
- À la fin, tous les routeurs sont en mode nommé (`router eigrp NETCORP`), et toutes les adjacences sont authentifiées en HMAC-SHA-256 (`Eigrp!Lab2026`).

## Tâches

### Partie 1 : DUAL à la main

**Tâche 1.** Calcule la métrique classique de R1 vers `192.168.40.0/24` par R2, puis par R3. Calcule aussi la distance annoncée (RD) par chacun. Qui est successeur ? R3 est-il successeur faisable ? Vérifie avec `show ip eigrp topology 192.168.40.0/24`.

**Tâche 2.** Même exercice pour `10.2.4.0/24` (le lien R2–R4). R3 est-il successeur faisable pour ce préfixe ? Pourquoi ?

**Tâche 3.** Lance `debug eigrp fsm` sur R1, puis coupe le lien R1–R2. Que se passe-t-il pour `192.168.40.0/24` ? Et pour `10.2.4.0/24` ? Quelle différence dans les messages ? Rétablis le lien.

### Partie 2 : partage de charge

**Tâche 4.** Fais en sorte que R1 utilise **les deux** chemins vers `192.168.40.0/24`, proportionnellement à leur métrique. Quelle valeur minimale de `variance` ? Vérifie avec `show ip route 192.168.40.0`. Le lien par R3 sera-t-il utilisé pour `10.2.4.0/24` ?

### Partie 3 : limiter les requêtes

**Tâche 5.** *(Papier)* Qu'est-ce qu'un état *stuck in active* (SIA) ? Pourquoi un grand réseau EIGRP sans précaution y est-il exposé ?

**Tâche 6.** R5 est une agence qui ne doit jamais servir de transit. Configure-la en *stub* (réseaux connectés et résumés). Vérifie sur R1 avec `show ip eigrp neighbors detail`. À quoi sert concrètement ce réglage pour R1 ?

### Partie 4 : le mode nommé

**Tâche 7.** Migre les cinq routeurs en mode nommé, sans coupure, avec `eigrp upgrade-cli NETCORP`. Compare la configuration avant et après. Les voisinages ont-ils été réinitialisés ?

**Tâche 8.** Sur R1, regarde de nouveau la topologie de `192.168.40.0/24`. Les valeurs ont changé : pourquoi ? R3 est-il toujours successeur faisable ? Ta `variance` est-elle toujours adaptée ?

**Tâche 9.** Sur R4, résume les deux LAN en une seule route vers R2 et R3. Vérifie sur R1. Qu'est-ce que ce résumé change pour les requêtes ?

**Tâche 10.** Authentifie toutes les adjacences en HMAC-SHA-256, en une seule commande par routeur. Pendant la manipulation, observe ce qui arrive quand un seul côté est configuré.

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
| `show ip eigrp topology 192.168.40.0/24` (R1, tâche 1) | Successeur par R2 (FD 204800), R3 successeur faisable (RD 179200) |
| `show ip route 192.168.40.0` (R1, tâche 4) | Deux chemins, avec des *traffic share counts* différents |
| `show ip eigrp neighbors detail` (R1) | R5 : `Stub Peer Advertising (CONNECTED SUMMARY) Routes` |
| `show running-config \| section router eigrp` | `router eigrp NETCORP`, `address-family ipv4 unicast autonomous-system 100` |
| `show ip route eigrp` (R1, fin) | `192.168.40.0/23` (résumé), `192.168.50.0/24` |
| `show eigrp address-family ipv4 neighbors detail` | Authentification HMAC-SHA-256 |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip eigrp topology 192.168.40.0/24` (R1, tâche 1) → Successeur par R2 (FD 204800), R3 successeur faisable (RD 179200)
> - [ ] `show ip route 192.168.40.0` (R1, tâche 4) → Deux chemins, avec des *traffic share counts* différents
> - [ ] `show ip eigrp neighbors detail` (R1) → R5 : `Stub Peer Advertising (CONNECTED SUMMARY) Routes`
> - [ ] section router eigrp` → `router eigrp NETCORP`, `address-family ipv4 unicast autonomous-system 100`
> - [ ] `show ip route eigrp` (R1, fin) → `192.168.40.0/23` (résumé), `192.168.50.0/24`
> - [ ] `show eigrp address-family ipv4 neighbors detail` → Authentification HMAC-SHA-256
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : EIGRP classique (AS 100) et nommé · métrique composite classique et large (*wide metrics*) · DUAL (FD, RD, condition de faisabilité, successeur et successeur faisable) · `variance` · `eigrp stub` · résumé par interface · migration `eigrp upgrade-cli` · authentification HMAC-SHA-256.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : la formule classique</summary>

Avec les coefficients K par défaut : métrique = 256 × (10⁷ / bande passante minimale en kb/s + somme des délais en dizaines de µs). Le délai se cumule sur les interfaces **de sortie** le long du chemin, jusqu'à l'interface du réseau de destination incluse.
</details>

<details>
<summary>Tâche 1 : la condition de faisabilité</summary>

Un voisin est successeur faisable si sa distance annoncée (RD) est **strictement** inférieure à la distance faisable (FD) actuelle. Il ne peut alors pas y avoir de boucle par lui.
</details>

<details>
<summary>Tâche 8 : les métriques larges</summary>

Le mode nommé utilise des métriques sur 64 bits, avec le débit et la latence multipliés par 65 536 et un délai compté en picosecondes. Le poids relatif du délai et de la bande passante n'est plus le même qu'en mode classique.
</details>

## Pour aller plus loin

- Ajoute la famille IPv6 au processus nommé (`address-family ipv6 unicast autonomous-system 100`) avec des adresses IPv6 sur les liens.
- Change les coefficients K sur un seul routeur et observe le message `K-value mismatch`.
- Utilise `offset-list` pour forcer un chemin, puis compare avec un réglage de délai par interface.

## Questions d'entretien

1. Explique FD, RD, successeur, successeur faisable et condition de faisabilité.
2. Que se passe-t-il quand le successeur disparaît et qu'il n'y a pas de successeur faisable ?
3. Pourquoi EIGRP est-il le seul IGP à savoir partager la charge sur des coûts inégaux ?
4. À quoi sert un routeur *stub* ? Quels types de routes peut-il annoncer ?
5. Quels avantages apporte le mode nommé ?
6. Quels paramètres doivent concorder pour que deux routeurs EIGRP deviennent voisins ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [R1](configs/solution/R1.cfg), [R2](configs/solution/R2.cfg), [R3](configs/solution/R3.cfg), [R4](configs/solution/R4.cfg) et [R5](configs/solution/R5.cfg).
