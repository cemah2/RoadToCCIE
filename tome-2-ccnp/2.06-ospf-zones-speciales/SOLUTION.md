# Solution · Lab 2.06 · OSPF : zones stub, totally stubby, NSSA et résumés

> Sorties abrégées, données à titre indicatif. Coûts : 10 par lien IOL, 1 par loopback, 1 pour la route par défaut injectée par un ABR.

## Partie 1 : l'état de départ

### Tâche 1

| Type de LSA | R4 (zone 10) | R5 (zone 20) |
|---|---|---|
| 1 | 2 | 2 |
| 3 | 8 | 11 |
| 4 | 2 (R1 et R5) | 1 (R1) |
| 5 | 6 | 6 |

Les 6 LSA de type 5 : la route par défaut et `203.0.113.0/24` (R1), les 4 réseaux des partenaires (R5). R4 compte 14 routes OSPF : 8 `O IA`, 6 `O E2` (dont le défaut `O*E2`). Pour joindre `203.0.113.1`, il utilise la route `O E2 203.0.113.0/24`, via R2.

## Partie 2 : la zone 10

### Tâche 2

```
R2(config)# router ospf 1
R2(config-router)#  area 10 stub
%OSPF-5-ADJCHG: Process 1, Nbr 10.255.0.4 on Ethernet0/0 from FULL to DOWN, Neighbor Down: Adjacency forced to reset

R4# debug ip ospf hello
OSPF-1 HELLO Et0/0: Hello from 10.255.0.2 with mismatched Stub/Transit area option bit
```

Le type de zone fait partie des paramètres qui doivent concorder dans les *hellos*, comme la zone, les minuteries ou l'authentification. On termine :

```
R4(config)# router ospf 1
R4(config-router)#  area 10 stub
R4# undebug all
```

### Tâche 3

```
R4# show ip ospf database database-summary
  Router        2
  Summary Net   9
  Summary ASBR  0
  Type-5 Ext    0
R4# show ip route ospf | include 0.0.0.0
O*IA  0.0.0.0/0 [110/11] via 10.2.4.2, 00:00:41, Ethernet0/0
```

Disparus : les **LSA de type 5** (interdits dans une zone *stub*) et donc les **types 4**, devenus inutiles. R2 ajoute une route par défaut sous forme de **LSA de type 3** (coût 1, plus 10 pour le lien). R4 joint `203.0.113.1` par cette route par défaut.

### Tâche 4

```
R2(config-router)#  area 10 stub no-summary

R4# show ip route ospf
O*IA  0.0.0.0/0 [110/11] via 10.2.4.2, 00:00:12, Ethernet0/0
```

La commande n'est nécessaire que sur **R2**, l'ABR : c'est lui qui génère les LSA de type 3. R4 garde `area 10 stub` (le bit d'option reste le même). La base de R4 ne contient plus que 2 LSA de type 1 et **1** LSA de type 3, le défaut. Sa table ne compte plus qu'une route OSPF, contre 14 au départ.

## Partie 3 : la zone 20

### Tâche 5

R5 est un **ASBR** : il génère des LSA de type 5, qui sont interdits dans une zone *stub*. La configuration serait acceptée, mais R5 ne pourrait plus annoncer les partenaires. La **NSSA** (*not-so-stubby area*) bloque les LSA de type 5 venus de l'extérieur, mais autorise les redistributions **internes**, sous forme de LSA de type 7.

### Tâche 6

```
R3(config-router)#  area 20 nssa
R5(config-router)#  area 20 nssa

R5# show ip ospf database nssa-external
            Type-7 AS External Link States (Area 20)
  Link State ID: 172.20.0.0 (External Network Number )
  Advertising Router: 10.255.0.5
  Options: (No TOS-capability, Type 7/5 translation, DC, Upward)
        Metric Type: 2 (Larger than any link state path)

R1# show ip route ospf | include 172.20
O E2     172.20.0.0/24 [110/20] via 10.1.3.3, 00:00:30, Ethernet0/2
...
R1# show ip ospf database external 172.20.0.0 | include Advertising
  Advertising Router: 10.255.0.3
```

Dans la zone 20, les réseaux des partenaires sont des **LSA de type 7** (routes `O N2` pour les autres routeurs de la NSSA). R3, l'ABR, les **traduit en LSA de type 5** pour le reste du domaine : sur R1, ce sont des routes `O E2` annoncées par **R3**, et non plus par R5. L'option *Type 7/5 translation* (bit P) autorise cette traduction.

### Tâche 7

Non : une NSSA ne reçoit ni les LSA de type 5 de R1 ni de route par défaut automatique. R5 n'a aucune route vers `203.0.113.0/24`.

```
R3(config-router)#  area 20 nssa default-information-originate

R5# show ip route ospf | include 0.0.0.0
O*N2  0.0.0.0/0 [110/1] via 10.3.5.3, 00:00:08, Ethernet0/0
```

C'est un **LSA de type 7** généré par R3, qui donne une route `O*N2`.

### Tâche 8

```
R3(config-router)#  area 20 nssa no-summary

R5# show ip route ospf
O*IA  0.0.0.0/0 [110/11] via 10.3.5.3
```

En *totally NSSA*, R3 ne génère plus de LSA de type 3, sauf la route par défaut : R5 ne garde que ses routes intrazone et le défaut. Si les deux défauts existent (type 3 et type 7), c'est le défaut `O*IA` qui est installé : OSPF préfère toujours une route intrazone, puis interzones, puis externe (E1/N1, puis E2/N2), quelle que soit la métrique.

On revient à la configuration de la tâche 7 : `area 20 nssa default-information-originate`.

## Partie 4 : les résumés

### Tâche 9

Les LAN de la zone 10 sont des routes **interzones** pour le reste du domaine : on les résume sur l'**ABR** R2.

```
R2(config-router)#  area 10 range 10.10.0.0 255.255.252.0

R1# show ip route ospf | include 10.10
O IA     10.10.0.0/22 [110/21] via 10.1.2.2, 00:00:05, Ethernet0/1
R2# show ip route 10.10.0.0 255.255.252.0
Routing entry for 10.10.0.0/22
  Known via "ospf 1", distance 110, metric 11, type intra area
  Routing Descriptor Blocks:
  * directly connected, via Null0
```

La route vers **Null0** (route de rejet) est créée sur le routeur qui annonce le résumé. Elle sert à éviter les boucles : un paquet pour un sous-réseau du résumé qui n'existe pas (`10.10.4.0`, par exemple, s'il était dans le /22) serait sinon renvoyé par la route par défaut, puis reviendrait vers R2… La route de rejet le détruit sur place. Les routes plus spécifiques (`/24`) l'emportent sur elle par la règle du plus long préfixe.

La métrique du résumé est la **plus grande** métrique des sous-réseaux qu'il contient (11 vue de R2, comportement de la RFC 2328).

### Tâche 10

Les routes des partenaires sont **externes** : `area range` ne résume que des LSA de type 1 et 2 transformés en type 3. On utilise `summary-address`, sur le routeur qui **génère** les LSA de type 5, c'est-à-dire le traducteur NSSA, R3 :

```
R3(config-router)#  summary-address 172.20.0.0 255.255.252.0

R1# show ip route ospf | include 172.20
O E2     172.20.0.0/22 [110/20] via 10.1.3.3, 00:00:03, Ethernet0/2
```

Dans la zone 20, R5 voit toujours ses 4 LSA de type 7 : le résumé ne s'applique qu'aux LSA de type 5 générés par la traduction.

### Tâche 11

```
R4(config)# interface Loopback4
R4(config-if)#  shutdown
R1# show ip route ospf | include 10.10
O IA     10.10.0.0/22 [110/21] via 10.1.2.2
```

Le résumé est **toujours annoncé** tant qu'au moins un sous-réseau de la plage existe. R1 envoie donc les paquets pour `10.10.3.1` vers R2, qui n'a plus que sa route de rejet `Null0` pour ce sous-réseau : le paquet est détruit, et R2 renvoie un message ICMP *unreachable*. C'est le prix du résumé : on perd la visibilité fine des pannes, et l'information « ce sous-réseau est tombé » s'arrête à l'ABR.

## Bilan de la base (fin du lab)

| Type de LSA | Zone 0 (R1) | Zone 10 (R4) | Zone 20 (R5) |
|---|---|---|---|
| 1 | 3 | 2 | 2 |
| 3 | 6 | 1 | 8 |
| 4 | 0 | 0 | 0 |
| 5 | 3 (défaut, `203.0.113.0/24`, `172.20.0.0/22`) | 0 | 0 |
| 7 | - | - | 5 |

## Réponses aux questions d'entretien

1. **Stub** : pas de type 5 (ni de type 4), un défaut de type 3. **Totally stubby** : en plus, pas de type 3, sauf le défaut. **NSSA** : comme *stub*, mais un ASBR interne peut injecter des routes en type 7 ; pas de défaut automatique. **Totally NSSA** : NSSA sans type 3, avec un défaut de type 3.
2. Un ASBR génère des LSA de type 5, interdits dans une zone *stub*. Un lien virtuel doit traverser une zone de transit qui peut porter toute la base : une zone *stub* ne le peut pas.
3. Un LSA externe propre aux NSSA. L'ABR de la NSSA (le traducteur élu s'il y en a plusieurs) le traduit en type 5 pour le reste du domaine, si le bit P est positionné.
4. Pour éviter les boucles de routage : un paquet pour une partie inexistante du résumé est détruit sur place au lieu de suivre une route par défaut qui le renverrait.
5. `area range` résume les routes **interzones**, sur un ABR. `summary-address` résume les routes **externes**, sur un ASBR ou sur un ABR traducteur de NSSA.
6. Le résumé reste annoncé : le trafic vers le sous-réseau tombé est attiré jusqu'au routeur qui résume, où il est détruit. Avec deux ABR qui résument, le trafic peut aussi aller vers celui qui n'a plus le sous-réseau.
