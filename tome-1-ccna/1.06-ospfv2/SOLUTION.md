# Solution · Lab 1.06 · OSPFv2 en zone unique

> Sorties abrégées, données à titre indicatif.

Configurations finales : [`configs/solution/`](configs/solution/).

## Partie 1 : activation

### Tâche 1

Méthode `network` (R1) :

```
router ospf 1
 router-id 10.255.0.1
 network 10.0.123.1 0.0.0.0 area 0
 network 10.255.0.1 0.0.0.0 area 0
 network 192.168.1.254 0.0.0.0 area 0
```

Le masque générique `0.0.0.0` active OSPF sur **l'interface qui porte exactement cette adresse**. Un `network 10.0.0.0 0.255.255.255 area 0` fonctionnerait aussi, mais il activerait OSPF sur toute future interface en 10.x : c'est imprécis et risqué.

Méthode d'interface (R3) :

```
interface Ethernet0/0
 ip ospf 1 area 0
interface Ethernet0/1
 ip ospf 1 area 0
interface Ethernet0/2
 ip ospf 1 area 0
interface Loopback0
 ip ospf 1 area 0
router ospf 1
 router-id 10.255.0.3
```

Plus lisible, la méthode d'interface montre dans la configuration de chaque interface si elle participe à OSPF, et dans quelle zone.

### Tâche 2

```
router ospf 1
 passive-interface default
 no passive-interface Ethernet0/0       <- et e0/1 sur R2, R3, R4
```

Une interface **passive** est annoncée dans OSPF (son réseau apparaît dans les tables de routage), mais OSPF n'y envoie aucun *hello* : aucune adjacence ne peut s'y former. C'est idéal pour un LAN utilisateurs (sécurité et économie). Une interface **absente** d'OSPF n'est pas annoncée du tout.

### Tâche 3 (avant la tâche 4)

```
R1# show ip ospf neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
10.255.0.2        1   FULL/BDR        00:00:35    10.0.123.2      Ethernet0/0
10.255.0.3        1   FULL/DR         00:00:33    10.0.123.3      Ethernet0/0

R2# show ip ospf neighbor | include 10.255.0.1
10.255.0.1        1   FULL/DROTHER    ...
```

À priorité égale (1 par défaut), le **plus haut router-id** gagne : R3 (10.255.0.3) devient DR et R2 BDR. L'élection n'est pas préemptive et a lieu au démarrage (après le *wait timer*). Si R3 a démarré bien après les autres, le résultat peut donc être différent.

Un DROTHER établit une adjacence complète (`FULL`) avec le DR et le BDR. Avec seulement trois routeurs sur le segment, il n'y a qu'un DROTHER. S'il y en avait deux, ils resteraient entre eux en **2WAY** : ils se voient, mais n'échangent leur base de données qu'avec le DR et le BDR. C'est normal, ce n'est pas une panne.

## Partie 2 : DR/BDR et types de réseau

### Tâche 4

```
R2(config)# interface Ethernet0/0
R2(config-if)#  ip ospf priority 200
R1(config)# interface Ethernet0/0
R1(config-if)#  ip ospf priority 0

R3# clear ip ospf process        <- le DR actuel
Reset ALL OSPF processes? [no]: yes
R2# clear ip ospf process        <- si R2 n'a pas pris le rôle de DR
```

Résultat : **R2 = DR**, **R3 = BDR** (le plus haut router-id parmi les candidats restants), R1 = DROTHER. Avec une priorité de 0, un routeur ne peut être ni DR ni BDR.

### Tâche 5

```
R2(config)# interface Ethernet0/1
R2(config-if)#  ip ospf network point-to-point
(et sur R3 e0/1, R4 e0/1, R4 e0/2)
```

Avantages : pas d'élection, adjacence plus rapide (pas d'attente du *wait timer*), pas de LSA de type 2 pour ce lien, donc une LSDB plus petite. `show ip ospf neighbor` affiche `FULL/  -`. Le type de réseau doit être cohérent des deux côtés : un côté *broadcast* et l'autre *point-to-point* montent l'adjacence, mais les routes ne s'installent pas correctement.

## Partie 3 : coûts et chemins

### Tâche 6

Coût OSPF = bande passante de référence / bande passante de l'interface. Par défaut 100 Mb/s / 10 Mb/s = **10**. Une interface à 100 Mb/s, à 1 Gb/s ou à 10 Gb/s coûterait **1**, car le coût minimal est 1. OSPF ne distinguerait donc plus les liens rapides entre eux.

```
router ospf 1
 auto-cost reference-bandwidth 100000      <- sur les 4 routeurs
```

Nouveau coût d'une interface à 10 Mb/s : 100 000 / 10 = **10 000**. La commande doit être identique partout, sinon chaque routeur calcule ses coûts sur une échelle différente et les chemins deviennent incohérents.

### Tâche 7

```
R1# show ip route 10.255.0.4
Routing entry for 10.255.0.4/32
  Known via "ospf 1", distance 110, metric 20001, type intra area
    10.0.123.3, from 10.255.0.4, via Ethernet0/0
    10.0.123.2, from 10.255.0.4, via Ethernet0/0
```

Deux chemins de coût **20 001** (10 000 + 10 000 + 1 pour la loopback) : OSPF fait de l'**ECMP**, il installe jusqu'à 4 chemins de même coût par défaut.

### Tâche 8

```
R2(config)# interface Ethernet0/1
R2(config-if)#  ip ospf cost 50000
R4(config)# interface Ethernet0/2
R4(config-if)#  ip ospf cost 50000
```

- Vers R4 : via R2 = 10 000 + 50 000 + 1 = 60 001, contre 20 001 via R3. Le trafic passe donc par R3.
- Depuis R4 : sortie e0/2 à 50 000, contre e0/1 à 10 000. Le retour passe aussi par R3.

Les deux extrémités sont nécessaires, parce que le coût est **sortant**.

## Partie 4 : sortie Internet

### Tâche 9

```
R4(config)# ip route 0.0.0.0 0.0.0.0 203.0.113.1
R4(config)# router ospf 1
R4(config-router)#  default-information originate

R1# show ip route ospf | include 0.0.0.0
O*E2  0.0.0.0/0 [110/1] via 10.0.123.3, Ethernet0/0
```

`O*E2` : route OSPF **externe de type 2** (injectée de l'extérieur d'OSPF, ici depuis une statique), candidate par défaut (`*`). En E2, la métrique (1 par défaut) reste la même partout, quel que soit le coût interne. Sans le mot-clé `always`, R4 n'annonce la route par défaut que s'il en a une lui-même dans sa table.

## Partie 5 : dépannage et LSDB

### Tâche 10

```
R3(config)# interface Ethernet0/1
R3(config-if)#  ip ospf hello-interval 5

R4# show ip ospf interface e0/1 | include Timer
  Timer intervals configured, Hello 10, Dead 40, Wait 40, Retransmit 5
R3# show ip ospf interface e0/1 | include Timer
  Timer intervals configured, Hello 5, Dead 20, Wait 20, Retransmit 5

R4# debug ip ospf hello
OSPF-1 HELLO Et0/1: Rcv hello from 10.255.0.3 area 0 10.3.4.3
OSPF-1 HELLO Et0/1: Mismatched hello parameters from 10.3.4.3
OSPF-1 HELLO Et0/1: Dead R 40 C 20, Hello R 10 C 5
```

Les hellos sont rejetés : l'adjacence tombe à l'expiration du dead interval, puis le trafic Internet bascule sur R2–R4. Le dead interval suit automatiquement le hello (×4) si on ne le fixe pas. Rétablis avec `no ip ospf hello-interval` et pense à `undebug all`.

### Tâche 11

`passive-interface Ethernet0/1` sur R3 : R3 cesse immédiatement d'envoyer des hellos et **supprime sur-le-champ** l'adjacence avec R4. R4, de son côté, la perd au bout du dead interval (40 s). Le symptôme est le même qu'une panne physique, mais `show ip protocols` le révèle (*Passive Interface(s)*).

### Tâche 12

```
R1# show ip ospf database
            Router Link States (Area 0)
Link ID         ADV Router      Age   Seq#        Checksum Link count
10.255.0.1      10.255.0.1      ...                        2
10.255.0.2      10.255.0.2      ...                        3
10.255.0.3      10.255.0.3      ...                        4
10.255.0.4      10.255.0.4      ...                        3
            Net Link States (Area 0)
Link ID         ADV Router
10.0.123.2      10.255.0.2
            Type-5 AS External Link States
Link ID         ADV Router      Tag
0.0.0.0         10.255.0.4      1
```

- **4 LSA de type 1** (Router) : un par routeur de la zone.
- **1 LSA de type 2** (Network) : un par segment multi-accès **ayant un DR**. Il est généré par le DR (R2, d'où le Link ID 10.0.123.2). Les liens point à point n'en produisent pas.
- **1 LSA de type 5** (External) : la route par défaut injectée par R4.

### Tâche 13

En coupant R3 e0/1 et R4 e0/1, les deux routeurs voient immédiatement leur interface tomber. Ils suppriment l'adjacence, renvoient leurs LSA et recalculent (SPF) : le trafic bascule sur R2–R4 en **1 à 2 secondes**. Si la panne n'était visible d'aucun côté (un seul côté désactivé dans EVE, ou un équipement intermédiaire), l'adjacence tomberait quand même au bout du **dead interval** (40 s). C'est toute la différence avec le routage statique du lab 1.05 : OSPF finit **toujours** par détecter la perte d'un voisin.

### Tâche 14

`write memory` (ou `copy running-config startup-config`) sur chaque équipement modifié, puis **Export CFG** dans EVE pour qu'un Wipe te rende cet état final.

## Réponses aux questions d'entretien

1. *Down → (Attempt) → Init → 2-Way → ExStart → Exchange → Loading → Full.*
2. Le **DR** évite que chaque routeur établisse une adjacence complète avec tous les autres (n×(n−1)/2 adjacences). Chacun ne synchronise sa base qu'avec le DR et le BDR. Élection : la plus haute priorité d'interface, puis le plus haut router-id. Elle n'est pas préemptive.
3. Deux **DROTHER** n'échangent pas leur base de données : ils se contentent de se voir (2-Way). Tout passe par le DR et le BDR.
4. **Coût = bande passante de référence / bande passante de l'interface**, avec un minimum de 1. Avec la référence par défaut (100 Mb/s), tous les liens à 100 Mb/s et plus coûtent 1 : on augmente la référence pour distinguer les liens rapides.
5. `O` = OSPF, `*` = candidate par défaut, `E2` = route externe de type 2 (métrique fixe, sans ajout du coût interne).
