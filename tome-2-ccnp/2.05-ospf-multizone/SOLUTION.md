# Solution · Lab 2.05 · OSPF multizone : rôles des routeurs et types de LSA

> Sorties abrégées, données à titre indicatif. Les configurations finales incluent la bande passante de référence de la tâche 9 ; les métriques des tâches 5 à 8 sont données avec la référence par défaut.

## Partie 1 : le domaine OSPF

### Tâche 1

Exemple sur R1 (ABR) et R4 :

```
R1(config)# router ospf 1
R1(config-router)#  router-id 10.255.0.1
R1(config-router)#  network 10.255.0.1 0.0.0.0 area 0
R1(config-router)#  network 10.0.123.0 0.0.0.255 area 0
R1(config-router)#  network 10.1.4.0 0.0.0.255 area 1

R4(config)# interface Loopback1
R4(config-if)#  ip ospf network point-to-point
R4(config)# router ospf 1
R4(config-router)#  router-id 10.255.0.4
R4(config-router)#  network 10.255.0.4 0.0.0.0 area 1
R4(config-router)#  network 10.1.4.0 0.0.0.255 area 1
R4(config-router)#  network 10.4.6.0 0.0.0.255 area 1
R4(config-router)#  network 192.168.4.0 0.0.0.255 area 1
```

Adjacences `FULL` : R1 3 (R2, R3, R4), R2 3 (R1, R3, R5), R3 2, R4 2, R5 1, R6 1. Sur le segment de backbone, tous les routeurs sont `FULL` entre eux, car chacun est DR ou BDR, ou voisin du DR et du BDR. Entre deux DROTHER, l'état resterait `2WAY`, mais il n'y en a qu'un ici (R2).

### Tâche 2

```
R3(config)# interface Ethernet0/0
R3(config-if)#  ip ospf priority 200
R1(config)# interface Ethernet0/0
R1(config-if)#  ip ospf priority 100
R2(config)# interface Ethernet0/0
R2(config-if)#  ip ospf priority 0
```

Si OSPF tournait déjà, le premier routeur démarré (ou celui à l'identifiant le plus élevé au moment de l'élection) est resté DR : l'élection **n'est pas préemptive**. On relance les adjacences :

```
R1# clear ip ospf process
Reset ALL OSPF processes? [no]: yes
```

(sur R1, R2 et R3, en commençant par l'ancien DR).

```
R2# show ip ospf neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
10.255.0.1      100   FULL/BDR        00:00:36    10.0.123.1      Ethernet0/0
10.255.0.3      200   FULL/DR         00:00:38    10.0.123.3      Ethernet0/0
10.255.0.5        1   FULL/DR         00:00:31    10.2.5.5        Ethernet0/1
R1# show ip ospf neighbor | include 10.255.0.2
10.255.0.2        0   FULL/DROTHER    00:00:33    10.0.123.2      Ethernet0/0
```

Avec la priorité 0, R2 ne participe pas à l'élection. Sur le lien R2–R5, sa priorité est 1 (défaut) : l'un des deux y est DR.

## Partie 2 : les routes externes

### Tâche 3

```
R5(config)# ip prefix-list PL-PARTENAIRE-A seq 5 permit 172.16.0.0/24
R5(config)# ip prefix-list PL-PARTENAIRE-B seq 5 permit 172.16.1.0/24
R5(config)# route-map RM-PARTENAIRES permit 10
R5(config-route-map)#  match ip address prefix-list PL-PARTENAIRE-A
R5(config-route-map)#  set metric-type type-2
R5(config)# route-map RM-PARTENAIRES permit 20
R5(config-route-map)#  match ip address prefix-list PL-PARTENAIRE-B
R5(config-route-map)#  set metric-type type-1
R5(config)# router ospf 1
R5(config-router)#  redistribute connected subnets route-map RM-PARTENAIRES
```

Le partenaire C n'est autorisé par aucune séquence : il tombe dans le **refus implicite** de la fin de la *route-map*. Le mot-clé `subnets` est nécessaire sur les versions anciennes pour redistribuer des sous-réseaux ; il est implicite sur les versions récentes. R5 devient **ASBR** dès que la redistribution est configurée.

## Partie 3 : lire la base OSPF

### Tâche 4

| Type de LSA | Zone 0 | Zone 1 | Zone 2 |
|---|---|---|---|
| 1 (Router) | 3 | 3 | 2 |
| 2 (Network) | 1 | 2 | 1 |
| 3 (Summary Net) | 9 | 7 | 10 |
| 4 (Summary ASBR) | 1 | 1 | 0 |
| 5 (External) | 2 | 2 | 2 |

- **Type 1** : un par routeur présent dans la zone. Zone 0 : R1, R2, R3. Zone 1 : R1, R4, R6. Zone 2 : R2, R5. Les ABR génèrent un LSA de type 1 **par zone**.
- **Type 2** : un par segment multiaccès avec un DR. Zone 0 : `10.0.123.0/24`. Zone 1 : `10.1.4.0/24` et `10.4.6.0/24`. Zone 2 : `10.2.5.0/24`. Les liens à deux routeurs sont ici de type *broadcast* : il y a donc un DR et un LSA de type 2.
- **Type 3** dans la zone 0 : 6 préfixes de la zone 1 annoncés par R1, et 3 préfixes de la zone 2 annoncés par R2. Dans la zone 1 : R1 annonce les 4 préfixes de la zone 0 et les 3 de la zone 2. Dans la zone 2 : R2 annonce les 4 préfixes de la zone 0 et les 6 de la zone 1.
- **Type 4** : R2 annonce l'ASBR R5 dans la zone 0, R1 le réannonce dans la zone 1. Pas de type 4 dans la zone 2 : R5 y est présent et son LSA de type 1 suffit.
- **Type 5** : les deux réseaux des partenaires A et B, générés par R5 et propagés **tels quels** dans toutes les zones normales. Les ABR ne les régénèrent pas.

```
R6# show ip ospf database database-summary
Area 1 database summary
  LSA Type      Count    Delete   Maxage
  Router        3        0        0
  Network       2        0        0
  Summary Net   7        0        0
  Summary ASBR  1        0        0
Process 1 database summary
  Type-5 Ext    2        0        0
```

### Tâche 5

```
R6# show ip ospf database summary 10.0.123.0
            Summary Net Link States (Area 1)
  LS Type: Summary Links(Network)
  Link State ID: 10.0.123.0 (summary Network Number)
  Advertising Router: 10.255.0.1
  Network Mask: /24
        MTID: 0         Metric: 10
```

Généré par **R1**, l'ABR de la zone 1, avec la métrique **10** : son propre coût vers ce réseau. R6 ajoute son coût vers R1 (10 vers R4, 10 vers R1) et installe une métrique de **30**. C'est le principe du **vecteur de distance entre zones** : R6 ne voit pas la topologie de la zone 0, seulement « R1 dit qu'il est à 10 de ce réseau ».

### Tâche 6

```
R3# show ip ospf database router 10.255.0.1
  LS Type: Router Links
  Link State ID: 10.255.0.1
  Advertising Router: 10.255.0.1
  Area Border Router
  Number of Links: 2
```

Le LSA de type 1 de R5 n'est pas dans la base de R3 : un LSA de type 1 ne quitte **jamais** sa zone. On le voit sur R2 (base de la zone 2) :

```
R2# show ip ospf database router 10.255.0.5
  AS Boundary Router
```

Le LSA de type 1 contient le bit **B** (*border*, ABR) et le bit **E** (*external*, ASBR). IOS les affiche en clair.

### Tâche 7

Le LSA de type 5 dit « R5 annonce `172.16.0.0/24` ». Pour l'utiliser, un routeur doit savoir **comment joindre R5**. Dans la zone 2, R2 le sait grâce au LSA de type 1 de R5. Dans la zone 1, R6 ne voit pas ce LSA. R1 lui fournit donc un LSA de type 4 : « je suis à 20 de l'ASBR R5 ».

```
R6# show ip ospf border-routers
i 10.255.0.1 [20] via 10.4.6.4, Ethernet0/2, ABR, Area 1, SPF 7
I 10.255.0.5 [40] via 10.4.6.4, Ethernet0/2, ASBR, Area 1, SPF 7

R2# show ip ospf border-routers
i 10.255.0.5 [10] via 10.2.5.5, Ethernet0/1, ASBR, Area 2, SPF 9
i 10.255.0.1 [10] via 10.0.123.1, Ethernet0/0, ABR, Area 0, SPF 9
```

`i` signifie une route intrazone vers le routeur, `I` une route interzones.

## Partie 4 : les métriques

### Tâche 8

| Préfixe | Type | Calcul depuis R6 | Métrique |
|---|---|---|---|
| `192.168.4.0/24` | `O` | 10 (R6→R4) + 1 (loopback) | 11 |
| `10.0.123.0/24` | `O IA` | 20 (jusqu'à R1) + 10 (type 3 de R1) | 30 |
| `192.168.5.0/24` | `O IA` | 20 + 21 (type 3 de R1 : 10 + 10 + 1) | 41 |
| `172.16.1.0/24` | `O E1` | 20 (externe) + 40 (jusqu'à R5) | 60 |
| `172.16.0.0/24` | `O E2` | 20 (externe seule) | 20 |

```
R6# show ip route 172.16.0.0
Routing entry for 172.16.0.0/24
  Known via "ospf 1", distance 110, metric 20, type extern 2, forward metric 40
```

La *forward metric* est le coût jusqu'à l'ASBR. Une route E2 l'ignore pour la métrique affichée, mais l'utilise pour **départager** deux routes E2 de même métrique externe : on préfère l'ASBR le plus proche.

### Tâche 9

```
Rx(config)# router ospf 1
Rx(config-router)#  auto-cost reference-bandwidth 100000
% OSPF: Reference bandwidth is changed.
        Please ensure reference bandwidth is consistent across all routers.
```

Avec une référence de 100 000 Mb/s, une interface IOL à 10 Mb/s coûte **10 000**, et une loopback (8 Gb/s pour IOS) **12**.

| Préfixe | Nouvelle métrique |
|---|---|
| `192.168.4.0/24` | 10 012 |
| `10.0.123.0/24` | 30 000 |
| `192.168.5.0/24` | 40 012 |
| `172.16.1.0/24` | 40 020 (20 + 40 000) |
| `172.16.0.0/24` | 20, *forward metric* 40 000 |

La métrique E2 ne change pas : la métrique externe est fixée par l'ASBR, indépendamment des coûts internes.

Si un routeur garde l'ancienne référence, ses coûts sont 1 000 fois plus petits : les chemins qui passent par **ses** liens paraissent très attractifs pour lui, et le routage devient **asymétrique** et imprévisible. D'où l'avertissement du routeur.

## Partie 5 : questions de conception

### Tâche 10

- **R1–R4 tombe** : R1 est le seul ABR de la zone 1. La zone 1 est coupée en deux : R1 d'un côté (qui n'a plus aucun autre lien dans la zone 1), R4 et R6 de l'autre, sans aucun ABR. R4 et R6 ne joignent plus que leur propre zone. Il faudrait un second ABR pour la zone 1.
- **R1 perd son lien vers la zone 0** : R1 n'est plus ABR, au sens où il ne touche plus la zone 0. La zone 1 n'a plus de chemin vers le backbone : elle est isolée du reste du domaine. Solutions : un second lien ou un second ABR, ou en dépannage un **lien virtuel** (*virtual link*) à travers une zone de transit, vu au lab 2.07.

## Réponses aux questions d'entretien

1. **Type 1** (Router) : chaque routeur, portée zone. **Type 2** (Network) : le DR d'un segment multiaccès, portée zone. **Type 3** (Summary) : l'ABR, préfixes d'autres zones. **Type 4** (ASBR Summary) : l'ABR, pour joindre un ASBR d'une autre zone. **Type 5** (External) : l'ASBR, portée domaine sauf zones *stub* et NSSA.
2. Pour ne pas perturber un segment stable : chaque changement de DR force la resynchronisation des adjacences. Priorité 0 : jamais DR ni BDR.
3. **E2** (défaut) : métrique externe seule, identique partout. **E1** : externe + coût interne. Avec plusieurs ASBR qui annoncent les mêmes préfixes, E1 fait sortir chaque routeur par l'ASBR le plus proche.
4. À indiquer aux routeurs d'une zone comment joindre un ASBR situé dans une autre zone, pour qu'ils puissent utiliser ses LSA de type 5.
5. Parce que le routage entre zones est de type vecteur de distance : sans passage obligé par la zone 0, des boucles seraient possibles. Les ABR n'acceptent les LSA de type 3 que reçus de la zone 0.
6. Pour que les coûts soient cohérents : chaque routeur calcule le coût de **ses** liens. Avec des références différentes, les chemins choisis deviennent incohérents et asymétriques.
