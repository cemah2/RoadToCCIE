# Solution · Lab 4.04 · Redistribution multipoint

> Sorties abrégées, données à titre indicatif : dans l'état initial, le résultat dépend de l'ordre de convergence. Configurations complètes : [`configs/solution/`](configs/solution/).

## Partie 1 : comprendre l'existant

### Tâche 1

Un résultat typique de l'état initial :

| Préfixe | R2 | R3 |
|---|---|---|
| `10.1.1.0/24` (né dans OSPF) | `O`, 110, R1 | `O`, 110, R1 |
| `10.1.200.0/24` (externe OSPF) | `O E2`, 110, R1 | `O E2`, 110, R1 |
| `10.6.1.0/24` (né dans EIGRP) | `D`, 90, R4 | `D`, 90, R5 |
| `172.20.1.0/24` (partenaire) | `O E2`, 110, R1 (copie redistribuée par R3) | `D EX`, 170, R5 |

Le problème est le partenaire. R6 le redistribue dans EIGRP 100 : c'est une **externe EIGRP**, distance 170. R2 et R3 le redistribuent dans OSPF, et chacun reçoit la copie de l'autre en `O E2`, distance 110 : la copie l'emporte sur l'original. Ici, R2 a basculé et envoie le trafic du partenaire vers R1, puis R3, au lieu de R4. Dans l'autre sens, R5 et R4 joignent le siège uniquement par R2, car R3 n'injecte rien dans EIGRP (tâche 2).

### Tâche 2 : métrique d'amorçage

EIGRP n'a pas de métrique par défaut pour une route redistribuée depuis OSPF : sans `metric` (ou `default-metric`), la métrique est infinie et rien n'est annoncé. Les routes connectées, statiques et EIGRP font exception (métrique reprise de l'interface ou du processus d'origine).

```
router eigrp 100               ! R3
 redistribute ospf 1 metric 10000 100 255 1 1500
```

### Tâche 3 : condition de course

Le premier routeur qui installe la copie OSPF du partenaire cesse de le redistribuer dans OSPF (sa route n'est plus EIGRP), mais commence à le redistribuer **d'OSPF vers EIGRP**, avec la métrique d'amorçage. Selon l'ordre :

- **R3 bascule** (avant la tâche 2, R3 n'injecte rien) : routage sous-optimal (R3 → R1 → R2 → R4 → R6), sans boucle ;
- **R2 bascule** (ou les deux, après la tâche 2) : R2 réinjecte le partenaire dans EIGRP avec la métrique d'amorçage `10000 100…`, **meilleure** que celle de la route d'origine, qui a traversé EIGRP 200 (une loopback : 5000 µs). R4, puis R5, préfèrent la réinjection de R2 ; R3, qui suit R5, envoie vers R5 → R4 → R2 → R1 → R3 : **boucle** de routage.

```
R4# traceroute 172.20.1.1
  1 10.0.24.1   2 10.0.12.1   3 10.0.13.2   4 10.0.35.2   5 10.0.45.1   6 10.0.24.1 ...
```

Le résultat dépend de l'ordre de convergence : c'est la marque d'une redistribution non maîtrisée.

## Partie 2 : rendre la redistribution sûre

### Tâche 4 : étiquettes

```
route-map RM-EIGRP-VERS-OSPF deny 10      ! R2 et R3
 match tag 110
route-map RM-EIGRP-VERS-OSPF permit 20
 set tag 100
route-map RM-OSPF-VERS-EIGRP deny 10
 match tag 100
route-map RM-OSPF-VERS-EIGRP permit 20
 set tag 110
router ospf 1
 redistribute eigrp 100 subnets route-map RM-EIGRP-VERS-OSPF
router eigrp 100
 redistribute ospf 1 metric 10000 100 255 1 1500 route-map RM-OSPF-VERS-EIGRP
```

Chaque route redistribuée reçoit l'étiquette de son domaine d'origine, et une route qui porte l'étiquette du domaine de destination n'y retourne jamais. La boucle disparaît : la copie OSPF du partenaire (étiquette 100) n'est plus réinjectée dans EIGRP. Mais le routage reste sous-optimal : R2 ou R3 continue de préférer la copie OSPF (110) à l'externe EIGRP (170).

### Tâche 5 : distance par préfixe

Seules les **externes EIGRP** posent encore problème (le partenaire) : les internes EIGRP (90) battent les copies OSPF, et les routes OSPF (110) battent les copies EIGRP (170). Changer la distance d'un protocole entier ne marche pas : `distance ospf external 171` règle le partenaire mais fait perdre `10.1.200.0/24` (externe OSPF) au profit de sa copie EIGRP à 170. On cible les préfixes :

```
ip access-list standard ACL-PARTENAIRE    ! R2 et R3
 permit 172.20.0.0 0.0.255.255
router ospf 1
 distance 171 0.0.0.0 255.255.255.255 ACL-PARTENAIRE
```

Les copies OSPF du partenaire passent à 171, au-dessus des 170 de l'original : elles restent dans la base comme secours. Lien R2–R4 coupé : R2 installe la copie OSPF venue de R3 (171) ; l'étiquette 100 l'empêche de la renvoyer dans EIGRP. Lien R1–R3 coupé : R3 installe les copies EIGRP des routes OSPF (170) ; l'étiquette 110 l'empêche de les renvoyer dans OSPF.

## Partie 3 : le partenaire et les résumés

### Tâche 6 : R6

```
ip prefix-list PL-PARTENAIRE seq 5 permit 172.20.0.0/16 le 24
route-map RM-PARTENAIRE-VERS-EIGRP100 permit 10
 match ip address prefix-list PL-PARTENAIRE
 set tag 200
router eigrp 100
 redistribute eigrp 200 route-map RM-PARTENAIRE-VERS-EIGRP100
router eigrp 200
 no redistribute eigrp 100
interface Ethernet0/2
 ip summary-address eigrp 200 0.0.0.0 0.0.0.0
```

Le résumé `0.0.0.0/0` vers le partenaire crée sur R6 une route de rejet `0.0.0.0/0` vers `Null0`, **appartenant au processus EIGRP 200**. Un `redistribute eigrp 200` sans filtre l'injecterait dans EIGRP 100, puis dans OSPF : tout le groupe recevrait une route par défaut vers un trou noir. La liste de préfixes (`le 24` dans `172.20.0.0/16`) l'écarte.

### Tâche 7 : résumé d'ASBR et route de rejet

```
router ospf 1                  ! R2 et R3
 summary-address 10.6.0.0 255.255.0.0 tag 100
 discard-route external 100
```

Sans étiquette sur le résumé, l'autre point de redistribution le recevrait en `O E2` sans étiquette et le réinjecterait dans EIGRP. Avec `tag 100`, il est bloqué comme le reste.

Le piège de `10.6.99.1` : chaque ASBR qui résume crée une route de rejet vers `Null0`, à la distance **254** par défaut pour un résumé externe. Le résumé identique annoncé par l'autre ASBR arrive en `O E2` à 110 et l'emporte : R2 envoie `10.6.99.1` vers R1 et R3, R3 vers R1 et R2. Les paquets tournent jusqu'à expiration du TTL.

```
R1# traceroute 10.6.99.1
  1 10.0.12.2   2 10.0.12.1   3 10.0.13.2   4 10.0.13.1 ...
```

`discard-route external 100` ramène la route de rejet sous 110 : chaque ASBR jette ce qu'il ne connaît pas dans le résumé. Si R2 perd tous les composants (lien R2–R4 coupé), il cesse de produire le résumé, la route de rejet disparaît, et il utilise celui de R3 : la résilience est conservée.

### Tâche 8 : méthode (papier)

1. Marquer chaque route à sa redistribution, avec une étiquette propre à son domaine d'origine.
2. Refuser, à chaque point de redistribution, les routes qui portent l'étiquette du domaine de destination.
3. Vérifier, pour chaque type de route (interne, externe, de chaque domaine), que le chemin natif l'emporte sur sa copie ; corriger par distance ciblée (préfixe ou source) plutôt que globale.
4. Filtrer ce qui entre depuis l'extérieur (liste de préfixes explicite), y compris les routes de rejet et les routes par défaut.
5. Tester chaque panne simple (chaque lien de redistribution, chaque routeur de redistribution) et l'ordre de démarrage.

Une redistribution dans un seul sens accompagnée d'une route par défaut (le domaine « feuille » reçoit seulement une route par défaut) est préférable dès que l'un des domaines n'a pas besoin de connaître le détail de l'autre : pas de réinjection possible, pas de condition de course.

## Réponses aux questions d'entretien

1. Une route redistribuée d'un domaine A vers B peut revenir dans A par l'autre point, avec une distance ou une métrique qui la fait préférer à l'originale : elle pointe alors vers l'autre point, qui pointe vers le premier.
2. EIGRP interne 90, eBGP 20, OSPF 110, EIGRP externe 170, iBGP 200. Une externe EIGRP (170) perd contre sa propre copie OSPF (110).
3. Une route reçoit à sa redistribution une étiquette qui la suit dans l'autre domaine ; au point de redistribution suivant, une route-map refuse les routes portant cette étiquette.
4. EIGRP calcule une métrique composite qui n'a pas d'équivalent dans le protocole d'origine : sans métrique fournie, elle est infinie.
5. Une route vers `Null0` créée par un résumé pour éviter les boucles ; elle devient dangereuse quand sa distance la place sous la vraie route (elle jette du trafic valide) ou au-dessus d'un résumé identique venu d'ailleurs (boucle entre ASBR).
6. Étiquettes, distances ciblées, filtrage explicite, et tests d'ordre de démarrage.
