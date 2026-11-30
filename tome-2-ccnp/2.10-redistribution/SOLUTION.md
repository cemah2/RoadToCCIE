# Solution · Lab 2.10 · Redistribution mutuelle et contrôle des routes

> Sorties abrégées, données à titre indicatif.

## Partie 1 : la redistribution naïve

### Tâche 1

```
R2(config)# router eigrp 100
R2(config-router)#  redistribute ospf 1
R1# show ip route eigrp | include EX
R1#
```

Rien : EIGRP ne sait pas convertir un coût OSPF en bande passante et délai. Sans métrique explicite, la route redistribuée a une métrique **infinie** et n'est pas annoncée. Correction :

```
R2(config-router)#  redistribute ospf 1 metric 10000 100 255 1 1500
```

(ou `default-metric 10000 100 255 1 1500` dans le processus). Exception : les routes connectées et statiques redistribuées reprennent la métrique de l'interface.

### Tâche 2

```
R2(config)# router ospf 1
R2(config-router)#  redistribute eigrp 100 subnets

R4# show ip route ospf | include E2
O E2     10.1.2.0/24 [110/20] via 10.2.4.2, Ethernet0/0
O E2     10.255.0.1/32 [110/20] via 10.2.4.2, Ethernet0/0
O E2     172.16.1.0/24 [110/20] via 10.2.4.2, Ethernet0/0
O E2     172.16.2.0/24 [110/20] via 10.2.4.2, Ethernet0/0
O E2     172.16.99.0/24 [110/20] via 10.2.4.2, Ethernet0/0
```

Routes externes de type 2, métrique 20 par défaut, quelle que soit la distance réelle. La redistribution d'EIGRP inclut les routes **apprises** par EIGRP (internes et externes), et aussi les réseaux **connectés** sur lesquels EIGRP tourne (ici `10.1.2.0/24`). Sans `subnets`, les anciennes versions d'IOS ne redistribuaient que les réseaux à leur masque de classe : aucun `/24` de `172.16.0.0` n'aurait passé. Les versions récentes ajoutent `subnets` automatiquement.

### Tâche 3

Après la même configuration sur R3, R1 et R4 reçoivent chaque route par les deux frontières, et tous les pings passent. Le problème n'est pas visible au premier coup d'œil.

## Partie 2 : les dégâts

### Tâche 4

```
R2# show ip route 172.16.99.0
Routing entry for 172.16.99.0/24
  Known via "eigrp 100", distance 170, metric 409600, type external
  * 10.1.2.1, from 10.1.2.1, via Ethernet0/0

R3# show ip route 172.16.99.0
Routing entry for 172.16.99.0/24
  Known via "ospf 1", distance 110, metric 20, type extern 2, forward metric 20
  * 10.3.4.4, from 10.255.0.2, via Ethernet0/1
```

Ici, c'est **R3** qui passe par R4 puis R2 pour joindre R1, son voisin direct. Le scénario :

1. R2 apprend `172.16.99.0/24` d'EIGRP comme route **externe** (`D EX`, distance 170) et la redistribue dans OSPF.
2. R3 reçoit la même route deux fois : `D EX` de R1 (170) et `O E2` de R2 (110). La distance la plus faible gagne : **OSPF**.
3. R3 ne redistribue donc pas cette route dans OSPF (elle n'est plus EIGRP dans sa table), et la situation est stable… mais absurde.

Le premier routeur qui redistribue « gagne » : c'est une course entre les deux frontières. Si R3 démarre avant R2, la situation est inversée.

### Tâche 5

- `172.16.1.0/24` est une route EIGRP **interne** : distance 90, qui bat les 110 d'OSPF. Les deux frontières gardent le chemin direct.
- `192.168.44.0/24` est une externe OSPF : 110. Ramenée par EIGRP depuis l'autre frontière, elle arrive en `D EX` à 170. OSPF gagne, et c'est le bon chemin.

Seules les **externes EIGRP** (170) perdent contre leur propre copie ramenée par OSPF (110).

### Tâche 6

Supposons que R3 installe `172.16.99.0/24` via OSPF (R2 comme ASBR). Le lien R1–R2 tombe. R2 perd sa route EIGRP et retire son LSA de type 5. Pendant la reconvergence, R3, qui n'a plus de route OSPF, réinstalle la route EIGRP et la **redistribue** à son tour dans OSPF. Si R2, dans le même intervalle, apprend par OSPF la copie annoncée par R3 avant d'avoir purgé ses propres états, chacun pointe vers l'autre à travers R4. Le paquet tourne entre R2, R4 et R3 jusqu'à l'expiration de son TTL. Avec plus de domaines ou des minuteries différentes, ces boucles peuvent durer.

## Partie 3 : marquer et bloquer

### Tâche 7

Sur R2 et R3 :

```
route-map EIGRP-VERS-OSPF deny 10
 match tag 110
route-map EIGRP-VERS-OSPF permit 30
 set tag 100
!
route-map OSPF-VERS-EIGRP deny 10
 match tag 100
route-map OSPF-VERS-EIGRP permit 20
 set tag 110
!
router eigrp 100
 redistribute ospf 1 metric 10000 100 255 1 1500 route-map OSPF-VERS-EIGRP
router ospf 1
 redistribute eigrp 100 subnets route-map EIGRP-VERS-OSPF
```

```
R1# show ip eigrp topology 192.168.4.0/24 | include tag
        Administrator tag is 110 (0x0000006E)
R4# show ip ospf database external 172.16.1.0 | include Tag
        External Route Tag: 100
```

Une route d'origine OSPF (étiquette 110) reprise par EIGRP ne pourra plus être réinjectée dans OSPF par l'autre frontière, et inversement : plus de **retour de route**.

### Tâche 8

Non : le marquage empêche la **redistribution** en retour, mais R3 compare toujours `D EX` (170) et `O E2` (110) pour `172.16.99.0/24`, et installe la route OSPF. Il faut l'empêcher d'**installer** depuis OSPF une route marquée 100 :

```
route-map OSPF-ENTRANT deny 10
 match tag 100
route-map OSPF-ENTRANT permit 20
!
router ospf 1
 distribute-list route-map OSPF-ENTRANT in

R3# show ip route 172.16.99.0
  Known via "eigrp 100", distance 170, metric 409600, type external
  * 10.1.3.1, from 10.1.3.1, via Ethernet0/0
```

Le LSA est toujours dans la base OSPF de R3 (`show ip ospf database external 172.16.99.0`), mais la route n'est plus installée : R3 prend le chemin EIGRP direct. Comme R2 est configuré de la même façon, le résultat ne dépend plus de l'ordre de démarrage.

### Tâche 9

Sur les frontières, on pourrait passer la distance des externes OSPF à 171 : `distance ospf external 171`. Inconvénient : cela vaut pour **toutes** les externes OSPF, y compris `192.168.44.0/24`, d'origine OSPF. R2 préférerait alors la copie `D EX` (170) ramenée par R3 à travers la filiale. On a déplacé le problème. Une distance **par préfixe** (`distance 171 0.0.0.0 255.255.255.255 <ACL>` avec une ACL listant les réseaux de la filiale) fonctionne, mais doit être maintenue à chaque nouveau réseau. Le marquage, lui, est automatique.

## Partie 4 : filtrer et résumer

### Tâche 10

```
ip prefix-list PL-MGMT-FILIALE seq 5 permit 172.16.2.0/24
route-map EIGRP-VERS-OSPF deny 20
 match ip address prefix-list PL-MGMT-FILIALE
```

La séquence 20 s'insère entre le refus des routes marquées 110 (10) et l'autorisation générale (30). R4 ne voit plus `172.16.2.0/24`.

### Tâche 11

```
R2(config-router)#  summary-address 172.16.0.0 255.255.0.0
R4# show ip route ospf | include 172.16
O E2     172.16.0.0/16 [110/20] via 10.2.4.2, Ethernet0/0
                       [110/20] via 10.3.4.3, Ethernet0/1
```

Le piège apparaît sur les frontières. R2 a créé une route de rejet `172.16.0.0/16 → Null0` de distance **254**, et il reçoit le résumé annoncé par R3, en `O E2` de distance **110**. La route OSPF gagne. Pour `172.16.50.1`, qui n'existe pas, R2 suit le `/16` vers R3 (via R4), et R3 fait de même vers R2 :

```
R4# traceroute 172.16.50.1
  1 10.2.4.2
  2 10.2.4.4
  3 10.3.4.3
  4 10.3.4.4
  5 10.2.4.2
  ...
```

Une **boucle**, jusqu'à l'expiration du TTL. Correction : marquer le résumé avec l'étiquette du domaine d'origine, pour que `OSPF-ENTRANT` l'écarte sur l'autre frontière :

```
R2(config-router)#  summary-address 172.16.0.0 255.255.0.0 tag 100
R3(config-router)#  summary-address 172.16.0.0 255.255.0.0 tag 100

R4# traceroute 172.16.50.1
  1 10.2.4.2 !H
```

Chaque frontière garde sa route de rejet et détruit le paquet. Le résumé couvre aussi `172.16.2.0/24`, pourtant filtré à la tâche 10 : le **filtre** empêche le `/24` d'être annoncé, mais le **résumé** englobe toute la plage. Si le management doit être inaccessible depuis le siège, il faut une ACL de trafic, pas seulement un filtre de routes.

## Réponses aux questions d'entretien

1. EIGRP calcule sa métrique à partir de la bande passante et du délai, qu'il ne peut pas déduire d'une autre métrique. OSPF attribue une métrique par défaut (20, type E2) aux routes redistribuées.
2. Une route redistribuée d'un domaine A vers B, puis réinjectée de B vers A par un autre point de redistribution. On l'empêche avec des étiquettes et des *route maps* qui refusent les routes déjà marquées, ou avec des listes de préfixes.
3. Parce que la distance administrative compare des protocoles, pas des chemins : une route externe EIGRP (170) perd contre sa propre copie revenue par OSPF (110), même si le chemin est plus long.
4. Le **marquage** est automatique et suit les routes, mais il faut que tous les protocoles le transportent (c'est le cas d'EIGRP et d'OSPF). Le **filtrage** par préfixe est précis mais à maintenir. Le **réglage de distance** agit sur le choix du chemin, globalement ou par préfixe, mais il est facile de déplacer le problème.
5. Chaque ASBR installe une route de rejet de distance 254 pour son résumé, qui perd contre le résumé (distance 110) annoncé par l'autre ASBR. Les paquets vers une partie inexistante de la plage tournent entre les deux.
6. Il empêche l'installation de routes OSPF dans la table de routage du routeur. Il ne filtre pas les LSA : la base OSPF et les autres routeurs ne sont pas touchés.
