# Solution · Lab 4.02 · EIGRP en profondeur

> Sorties abrégées, données à titre indicatif. Les valeurs de métriques supposent les valeurs par défaut d'IOL : Ethernet à 10 000 kbit/s et 1000 µs, loopback à 8 000 000 kbit/s et 5000 µs. Configurations complètes : [`configs/solution/`](configs/solution/).

## Partie 1 : remettre le domaine en état

### Tâche 1 : valeurs K

```
R1#
%DUAL-5-NBRCHANGE: EIGRP-IPv4 100: Neighbor 10.0.14.2 (Ethernet0/3) is down: K-value mismatch
```

R4 a `metric weights 0 1 0 1 0 1` : les valeurs K sont annoncées dans chaque *hello* et doivent être identiques des deux côtés, sinon aucune adjacence. Correction sur R4 : `no metric weights` (retour à `0 1 0 1 0 0`, bande passante et délai).

### Tâche 2 : Router-ID dupliqué

```
R1# show ip eigrp topology 172.31.1.0/24
  External data:
    Originating router is 10.255.0.5
R3# show ip eigrp topology
EIGRP-IPv4 Topology Table for AS(100)/ID(10.255.0.5)
```

R3 a le même Router-ID que R5. Une route externe porte l'identifiant du routeur qui l'a redistribuée ; un routeur qui reçoit une externe « venant de lui-même » la rejette (protection contre les boucles de redistribution). Les routes internes ne sont pas concernées : seul le partenaire manque. Correction : `eigrp router-id 10.255.0.3` sur R3 (le processus redémarre ses adjacences).

### Tâche 3 : stub `receive-only`

`eigrp stub receive-only` interdit à R3 d'annoncer quoi que ce soit. Un stub doit annoncer ses réseaux : `eigrp stub connected summary` (le défaut de `eigrp stub`).

## Partie 2 : maîtriser le transit

### Tâche 4 : condition de faisabilité et variance

```
R4# show ip eigrp topology 10.5.1.0/24
  10.0.14.1 (Ethernet0/0), from 10.0.14.1, Send flag is 0x0
      Composite metric is (435200/409600), route is Internal
  10.0.24.1 (Ethernet0/1), from 10.0.24.1, Send flag is 0x0
      Composite metric is (1459200/409600), route is Internal
```

Métrique classique = 256 × (10⁷ / bande passante minimale + somme des délais / 10) :

- par R1 : 256 × (1000 + 700) = 435 200 ;
- par R2 : 256 × (5000 + 700) = 1 459 200 ; distance annoncée par R2 : 409 600 < 435 200, donc successeur réalisable.

Rapport 1 459 200 / 435 200 ≈ 3,35 : `variance 4` (en mode classique, sous `router eigrp 100`).

Pour `10.1.100.0/24` (loopback de R1), la distance réalisable par R1 vaut 256 × (1000 + 600) = 409 600, et la distance annoncée par R2 (R2–R1 puis la loopback) vaut aussi 409 600. La condition est une inégalité **stricte** : R2 n'est pas successeur réalisable, et aucune variance ne le rendra éligible.

### Tâche 5 : stubs

```
router eigrp 100               ! R3 (déjà fait), R4
 eigrp stub connected summary
router eigrp 100               ! R5
 eigrp stub connected summary redistributed
```

Un routeur stub n'annonce que les types de routes choisis, et ses voisins ne l'interrogent plus. Le piège est R5 : avec le défaut `connected summary`, il cesse d'annoncer les routes **redistribuées** du partenaire. Il faut ajouter `redistributed`.

### Tâche 6 : `leak-map`

Lien R1–R2 coupé : R3, R4 et R5 sont stubs, plus aucun chemin entre R1 et R2. Les serveurs et la téléphonie ne se voient plus. Correction sur R3 :

```
ip prefix-list PL-TRANSIT-SECOURS seq 5 permit 10.1.100.0/24
ip prefix-list PL-TRANSIT-SECOURS seq 10 permit 10.2.100.0/24
route-map RM-FUITE-STUB permit 10
 match ip address prefix-list PL-TRANSIT-SECOURS
router eigrp 100
 eigrp stub connected summary leak-map RM-FUITE-STUB
```

R3 réannonce ces deux préfixes, appris de R1 et de R2, à ses autres voisins : R1 apprend `10.2.100.0/24` par R3 (et inversement). En temps normal, ces routes existent aussi, mais avec une métrique moins bonne que le lien direct.

```
R1# show ip route 10.2.100.0
  * 10.0.13.2, from 10.0.13.2, via Ethernet0/2
```

## Partie 3 : migration en mode nommé

### Tâche 7

```
R1(config)# router eigrp 100
R1(config-router)# eigrp upgrade-cli HELIOS
Configuration will be converted from router eigrp 100 to router eigrp HELIOS.
Are you sure you want to proceed? ? [yes/no]: yes
```

La commande réécrit le processus sur place (interfaces, stub, variance, redistribution, authentification) sans réinitialiser les adjacences : à faire routeur par routeur, en vérifiant `show eigrp address-family ipv4 neighbors` (l'*uptime* ne doit pas repartir de zéro). Les modes classique et nommé du même AS cohabitent pendant la migration.

Le mode nommé utilise les **métriques larges** (64 bits, délai en picosecondes) :

- débit = 10⁷ × 65 536 / bande passante ; latence = délai (ps) × 65 536 / 10⁶ ;
- par R1 : 65 536 000 + 458 752 000 = 524 288 000 ;
- par R2 : 327 680 000 + 458 752 000 = 786 432 000.

La table de routage (32 bits) affiche la métrique divisée par `rib-scale` (128 par défaut) : 4 096 000 par R1. Le rapport tombe à 1,5 : le délai pèse davantage qu'en mode classique. `variance 2` suffit désormais, et les proportions du partage changent.

## Partie 4 : résumés, filtrage, sécurité

### Tâche 8

```
router eigrp HELIOS                       ! R5
 address-family ipv4 unicast autonomous-system 100
  af-interface Ethernet0/0
   summary-address 10.5.0.0 255.255.0.0
  af-interface Ethernet0/1
   summary-address 10.5.0.0 255.255.0.0
ip prefix-list PL-VERS-AGENCE-B seq 5 permit 10.5.0.0/16     ! R1 et R2
route-map RM-FUITE-DC permit 10
 match ip address prefix-list PL-VERS-AGENCE-B
router eigrp HELIOS
 address-family ipv4 unicast autonomous-system 100
  af-interface Ethernet0/3
   summary-address 0.0.0.0 0.0.0.0 leak-map RM-FUITE-DC
```

```
R1# show ip route 0.0.0.0
Routing entry for 0.0.0.0/0, supernet
  Known via "eigrp 100", distance 5, metric ..., type internal
  Routing Descriptor Blocks:
  * directly connected, via Null0
```

Chaque résumé crée une route de rejet vers `Null0` (distance 5) sur le routeur qui le produit. Avec une sortie Internet, la route par défaut résumée de R1 masquerait la vraie route par défaut (OSPF, BGP, etc.) : tout le trafic Internet serait jeté. On évite ce piège en relevant la distance de la route de rejet (option `distance` de `summary-metric` en mode nommé, à vérifier sur ta version) ou en annonçant une vraie route par défaut.

Pour les requêtes : R4 ne connaît plus les routes spécifiques, il répond aussitôt « inaccessible » à toute requête (il borne la requête) ; et la perte d'un sous-réseau de `10.5.0.0/16` ne sort plus de R5 tant qu'un composant du résumé existe.

### Tâche 9 : étiquettes

```
route-map RM-STATIQUES-PARTENAIRE permit 10     ! R5
 set tag 500
router eigrp HELIOS
 address-family ipv4 unicast autonomous-system 100
  topology base
   redistribute static metric 10000 100 255 1 1500 route-map RM-STATIQUES-PARTENAIRE
route-map RM-SANS-PARTENAIRE deny 10            ! R3
 match tag 500
route-map RM-SANS-PARTENAIRE permit 20
router eigrp HELIOS
 address-family ipv4 unicast autonomous-system 100
  topology base
   distribute-list route-map RM-SANS-PARTENAIRE in
```

Le filtrage par étiquette suit la règle « tout ce qui vient du partenaire », même si le partenaire ajoute un réseau demain.

### Tâche 10 : HMAC-SHA-256

```
router eigrp HELIOS
 address-family ipv4 unicast autonomous-system 100
  af-interface default
   authentication mode hmac-sha-256 Eigrp!CCIE2026
```

`af-interface default` s'applique à toutes les interfaces du processus. Le mode classique ne propose que MD5 (avec une chaîne de clés) : le SHA-256 est une raison de plus de migrer.

### Tâche 11 : requêtes (papier)

Avant les tâches 5 et 8, la perte de `10.5.1.0/24` sur R5 déclenche des requêtes vers R1 et R2, qui interrogent à leur tour tous leurs voisins (R3, R4, et l'un l'autre) ; R3 et R4 interrogent aussi leurs voisins, et la route reste active tant que la dernière réponse n'est pas revenue. Après : le résumé de R5 cache la perte ; sans résumé, R1 et R2 n'interrogent plus les stubs R3, R4 et R5, et R4 ne connaît de toute façon que la route par défaut et `10.5.0.0/16`.

Une route *Stuck In Active* est une route restée active au-delà du temporisateur actif (3 minutes par défaut) faute de réponse d'un voisin. Depuis le mécanisme SIA, le routeur envoie une SIA-Query à mi-parcours : si le voisin répond (SIA-Reply, « je cherche encore »), l'adjacence est conservée ; sinon seule l'adjacence fautive est réinitialisée. Les meilleures préventions restent les stubs et les résumés, qui bornent les requêtes.

## Réponses aux questions d'entretien

1. Un voisin est successeur réalisable si sa distance annoncée est strictement inférieure à la meilleure distance actuelle : il est alors forcément plus proche de la destination que nous, donc son chemin ne repasse pas par nous.
2. Un stub n'est plus interrogé par ses voisins et n'annonce que certains types de routes. `leak-map` lui permet de réannoncer des routes apprises choisies, donc de servir de transit sur mesure.
3. Une route externe porte l'identifiant du routeur qui l'a redistribuée ; un routeur rejette une externe portant son propre identifiant. Les routes internes ne sont pas touchées.
4. Elles évitent la saturation de la métrique 32 bits sur les liens au-delà de 1 Gb/s et distinguent les liens rapides. La table de routage restant en 32 bits, la métrique y est divisée par `rib-scale`.
5. `eigrp upgrade-cli <nom>` sous le processus classique, routeur par routeur : la conversion se fait sur place, sans réinitialiser les adjacences.
6. Une route restée active trop longtemps faute de réponse. Préventions : stubs, résumés, filtrage pour borner les requêtes, liens stables ; le mécanisme SIA-Query limite les dégâts.
