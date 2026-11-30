# Solution · Lab 2.08 · OSPFv3 avec familles d'adresses (IPv4 et IPv6)

> Sorties abrégées, données à titre indicatif.

## Partie 1 : IPv6

### Tâche 1

Configuration type (R1) :

```
R1(config)# router ospfv3 1
R1(config-router)#  router-id 10.255.0.1
R1(config-router)#  address-family ipv6 unicast
R1(config-router-af)#  exit-address-family
R1(config)# interface Loopback0
R1(config-if)#  ospfv3 1 ipv6 area 0
R1(config)# interface range Ethernet0/0 - 1
R1(config-if-range)#  ospfv3 network point-to-point
R1(config-if-range)#  ospfv3 1 ipv6 area 0
```

Sur R4, les LAN sont annoncés avec leur vrai préfixe grâce à `ospfv3 network point-to-point` sur les loopbacks.

**Obstacle 1, sur R4** : `ipv6 unicast-routing` est absent. Le routeur refuse de faire tourner la famille IPv6 tant qu'il ne route pas IPv6 :

```
R4(config)# ipv6 unicast-routing
```

**Obstacle 2, sur le lien R3–R4** : aucune adresse IPv6, donc pas d'adresse *link-local* et pas d'IPv6 sur l'interface. OSPFv3 ne peut pas s'y activer. Il suffit d'activer IPv6 sur l'interface, ce qui crée l'adresse *link-local* :

```
R3(config)# interface Ethernet0/2
R3(config-if)#  ipv6 enable
R3(config-if)#  ipv6 address fe80::3 link-local
R3(config-if)#  ospfv3 network point-to-point
R3(config-if)#  ospfv3 1 ipv6 area 1
```

Même chose sur R4 (`fe80::4`).

### Tâche 2

```
R1# show ipv6 route ospf
O   2001:DB8:0:23::/64 [110/20]
     via FE80::2, Ethernet0/0
     via FE80::3, Ethernet0/1
O   2001:DB8:FFFF::3/128 [110/10]
     via FE80::3, Ethernet0/1
OI  2001:DB8:1:40::/64 [110/21]
     via FE80::3, Ethernet0/1
OI  2001:DB8:1:41::/64 [110/21]
     via FE80::3, Ethernet0/1
```

Le prochain saut est toujours l'adresse **link-local** du voisin : OSPFv3 échange ses paquets entre adresses *link-local*, et c'est donc celle-là qu'il connaît pour chaque voisin. Les adresses globales des liens ne servent à rien pour le routage.

### Tâche 3

```
R1# ping 2001:db8:1:40::1 source Loopback0
!!!!!
```

Aucun problème : un routeur transmet un paquet IPv6 en se servant de l'adresse *link-local* du prochain saut. Le lien R3–R4 n'a pas besoin d'adresse globale. Inconvénient : on ne peut pas pinguer ce lien depuis ailleurs, et un `traceroute` affichera pour R4… l'adresse d'une autre de ses interfaces (une adresse globale quelconque du routeur).

## Partie 2 : IPv4 dans OSPFv3

### Tâche 4

```
R1(config)# router ospfv3 1
R1(config-router)#  address-family ipv4 unicast
R1(config-router-af)#   distance 100
R1(config-router-af)#  exit-address-family
R1(config)# interface range Loopback0 , Ethernet0/0 - 1
R1(config-if-range)#  ospfv3 1 ipv4 area 0
```

Sur tous les routeurs, avec les bonnes zones. OSPFv2 et OSPFv3 ont la même distance (110) : sans réglage, la table garde les routes déjà installées (celles d'OSPFv2), et le résultat dépend de l'ordre des événements. Avec `distance 100`, OSPFv3 gagne partout de façon déterministe :

```
R1# show ip route 192.168.40.0
Routing entry for 192.168.40.0/24
  Known via "ospfv3 1", distance 100, metric 21, type inter area
```

### Tâche 5

```
Rx(config)# no router ospf 1
Rx(config)# interface range Ethernet0/0 - 2
Rx(config-if-range)#  no ip ospf network point-to-point
Rx(config)# router ospfv3 1
Rx(config-router)#  address-family ipv4 unicast
Rx(config-router-af)#   no distance 100
```

Les pings continus vers `192.168.40.1` ne perdent rien : les routes OSPFv3 étaient déjà en place. Les commandes `ip ospf network` restées sur les interfaces sont inoffensives, mais on les retire pour garder une configuration propre.

### Tâche 6

```
R1# show ospfv3 interface Ethernet0/0
Ethernet0/0 is up, line protocol is up
  Link Local Address FE80::1, Interface ID 2
  Internet Address 10.1.2.1/24
  Area 0, Process ID 1, Instance ID 64, Router ID 10.255.0.1
  Network Type POINT_TO_POINT, Cost: 10
...
Ethernet0/0 is up, line protocol is up
  Link Local Address FE80::1, Interface ID 2
  Area 0, Process ID 1, Instance ID 0, Router ID 10.255.0.1
```

Deux instances par interface : la famille IPv6 utilise l'**instance 0** (plage 0 à 31), la famille IPv4 l'**instance 64** (plage 64 à 95, RFC 5838). Les paquets OSPF des **deux** familles sont des paquets IPv6, envoyés depuis l'adresse *link-local* vers `FF02::5` : c'est pourquoi IPv6 doit être actif sur l'interface, même pour router uniquement de l'IPv4.

## Partie 3 : lire la base

### Tâche 7

```
R3# show ospfv3 ipv6 database
            Router Link States (Area 0)
ADV Router       Age    Seq#        Fragment ID  Link count  Bits
10.255.0.1       512    0x80000004  0            2           None
10.255.0.3       498    0x80000005  0            2           B
            Link (Type-8) Link States (Area 0)
ADV Router       Age    Seq#        Link ID    Interface
10.255.0.3       498    0x80000002  2          Et0/0
            Intra Area Prefix Link States (Area 0)
ADV Router       Age    Seq#        Link ID    Ref-lstype  Ref-LSID
10.255.0.1       512    0x80000004  0          0x2001      0
            Inter Area Prefix Link States (Area 0)
ADV Router       Age    Seq#        Prefix
10.255.0.3       498    0x80000001  2001:DB8:1:40::/64
10.255.0.3       498    0x80000001  2001:DB8:1:41::/64
```

- Le **LSA Router** (type 1, `0x2001`) ne contient **plus aucun préfixe** : seulement les liens vers les voisins (identifiants d'interface et de voisin) et les bits B et E.
- Les **préfixes** sont dans les **LSA Intra-Area-Prefix** (type 9, `0x2009`) qui référencent le LSA Router (ou Network) auquel ils se rattachent.
- Le **LSA Link** (type 8) a une portée limitée au **lien** : il annonce aux voisins l'adresse *link-local* du routeur et les préfixes configurés sur ce lien.

Les LSA de types 3 et 4 sont renommés *Inter-Area-Prefix* et *Inter-Area-Router*.

### Tâche 8

Un changement d'adresse ou l'ajout d'un préfixe ne modifie qu'un LSA *Intra-Area-Prefix* : la topologie n'a pas changé, et les routeurs n'ont pas besoin de refaire un calcul SPF complet, seulement de recalculer les préfixes (calcul partiel). En OSPFv2, le même changement modifie le LSA Router et déclenche un SPF complet. La séparation rend aussi le protocole indépendant de la famille d'adresses, ce qui a permis d'y ajouter IPv4.

## Partie 4 : zones, résumé, authentification

### Tâche 9

Sur R3 et R4, dans **chaque** famille :

```
R3(config)# router ospfv3 1
R3(config-router)#  address-family ipv4 unicast
R3(config-router-af)#   area 1 stub
R3(config-router)#  address-family ipv6 unicast
R3(config-router-af)#   area 1 stub

R4# show ipv6 route ospf
OI  ::/0 [110/11]
     via FE80::3, Ethernet0/2
R4# show ip route ospfv3
O*IA  0.0.0.0/0 [110/11] via 10.3.4.3, Ethernet0/2
O IA  10.1.2.0/24 [110/20] via 10.3.4.3, Ethernet0/2
...
```

La zone est *stub* (et non *totally stubby*) : R4 garde les routes interzones et reçoit en plus une route par défaut. Il n'y a pas de route externe dans ce lab, donc la différence avec avant ne se voit qu'à la route par défaut.

### Tâche 10

```
R3(config-router)#  address-family ipv6 unicast
R3(config-router-af)#   area 1 range 2001:db8:1:40::/63

R1# show ipv6 route ospf | include 2001:DB8:1
OI  2001:DB8:1:40::/63 [110/21]
```

### Tâche 11

```
R1(config)# interface Ethernet0/0
R1(config-if)#  ospfv3 authentication ipsec spi 256 sha1 0123456789ABCDEF0123456789ABCDEF01234567

R1# show ospfv3 interface Ethernet0/0 | include SHA|SPI
  SHA-1 authentication SPI 256, secure socket UP (errors: 0)
```

Même chose sur R2. L'authentification IPsec (en-tête AH) protège les **paquets IPv6** qui transportent OSPFv3 : comme les deux familles utilisent ces paquets, elles sont **toutes les deux** protégées par une seule commande d'interface.

## Réponses aux questions d'entretien

1. OSPFv3 fonctionne par lien et non par sous-réseau, dialogue sur les adresses *link-local*, sépare la topologie des préfixes (nouveaux LSA de types 8 et 9), n'a plus d'authentification intégrée (IPsec ou remorque RFC 7166), et sait porter plusieurs familles d'adresses avec des instances.
2. Parce qu'elles existent toujours, sur chaque interface IPv6, indépendamment de l'adressage global, et qu'elles sont uniques sur le lien : le routage ne dépend pas de la numérotation des liens.
3. Par une instance dédiée (64 à 95) dont les paquets restent des paquets IPv6. Il faut IPv6 actif sur l'interface (`ipv6 enable` suffit) et une adresse IPv4 pour les préfixes à annoncer.
4. Type 8 (*Link*) : portée lien, annonce l'adresse *link-local* et les préfixes du lien aux voisins. Type 9 (*Intra-Area-Prefix*) : portée zone, annonce les préfixes d'un routeur ou d'un réseau de transit.
5. Faire tourner les deux protocoles en parallèle, avec une distance administrative plus faible pour le nouveau, vérifier que toutes les routes viennent du nouveau, supprimer l'ancien, puis rétablir la distance par défaut.
6. Par IPsec (AH ou ESP) configuré par interface ou par zone, ou, sur les versions récentes, par la remorque d'authentification de la RFC 7166 (HMAC-SHA avec *key chain*).
