# Solution · Lab 3.07 · NX-OS : fabric spine-leaf, OSPF, BFD et BGP en bordure

> Sorties abrégées, données à titre indicatif.

## Partie 1 : l'underlay

### Tâche 1

```
feature ospf
interface Ethernet1/1
  description Vers SPINE1 Eth1/1
  no switchport
  mtu 9216
  no ip redirects
  ip address 10.70.10.1/31
  ip ospf network point-to-point
  ip router ospf UNDERLAY area 0.0.0.0
  no shutdown
interface loopback0
  ip address 10.70.0.11/32
  ip router ospf UNDERLAY area 0.0.0.0
router ospf UNDERLAY
  router-id 10.70.0.11
  log-adjacency-changes

LEAF1# show ip ospf neighbors
 OSPF Process ID UNDERLAY VRF default
 Neighbor ID     Pri State            Up Time  Address         Interface
 10.70.0.1         1 FULL/ -          00:03:12 10.70.10.0      Eth1/1
 10.70.0.2         1 FULL/ -          00:03:09 10.70.10.4      Eth1/2
```

- **`/31`** : un lien point à point n'a besoin que de deux adresses ; une fabric de 4 spines et 40 leaves en compte 160, autant ne pas en gaspiller la moitié.
- **`point-to-point`** : pas d'élection de DR ni d'attente (40 s), adjacence immédiate, LSA plus simples.
- **MTU 9216** : VXLAN ajoute 50 octets d'en-tête à chaque trame ; l'underlay doit transporter une trame de 1 500 octets **encapsulée** sans fragmentation. On prévoit large, une fois pour toutes.

### Tâche 2

```
LEAF1# show ip route 10.70.0.12
10.70.0.12/32, ubest/mbest: 2/0
    *via 10.70.10.0, Eth1/1, [110/81], 00:02:51, ospf-UNDERLAY, intra
    *via 10.70.10.4, Eth1/2, [110/81], 00:02:48, ospf-UNDERLAY, intra
```

Deux chemins de même coût (`ubest 2`) : le trafic est réparti **par flux** entre les deux spines. Si un spine tombe, il reste un chemin : la capacité baisse de moitié, la connectivité est intacte. Avec quatre spines, une panne ne coûte qu'un quart.

### Tâche 3

```
feature bfd
router ospf UNDERLAY
  bfd

SPINE1# show bfd neighbors
OurAddr         NeighAddr       LD/RD                 RH/RS           Holdown(mult)     State       Int
10.70.10.0      10.70.10.1      1090519041/1090519041 Up              5367(3)           Up          Eth1/1
10.70.10.2      10.70.10.3      1090519042/1090519042 Up              5208(3)           Up          Eth1/2
```

BFD exige `no ip redirects` sur les interfaces (sinon NX-OS refuse le mode *echo*). Sur un vrai Nexus, la coupure d'un lien physique est vue immédiatement ; BFD protège contre les pannes **sans** perte de lien (un équipement intermédiaire, un logiciel figé). Dans EVE, un `shutdown` d'un seul côté laisse le lien « up » de l'autre : sans BFD, LEAF2 attend la fin du *dead interval* OSPF (40 s) ; avec BFD, moins d'une seconde.

### Tâche 4

```
vlan 101
  name SERVEURS-LEAF1
interface Ethernet1/5
  switchport
  switchport mode access
  switchport access vlan 101
  spanning-tree port type edge
interface Vlan101
  no shutdown
  no ip redirects
  ip address 10.70.101.1/24
  ip ospf passive-interface
  ip router ospf UNDERLAY area 0.0.0.0

H1> trace 10.70.102.10
 1   10.70.101.1
 2   10.70.10.0 (ou 10.70.10.4)
 3   10.70.10.3 (ou 10.70.10.7)
 4   10.70.102.10
```

Leaf, spine, leaf : toujours le même nombre de sauts entre deux serveurs, quel que soit le leaf. `show routing hash` calcule, pour un couple d'adresses (et de ports), le chemin choisi : tous les paquets d'un même flux suivent le même spine, ce qui évite de les désordonner.

## Partie 2 : la bordure

### Tâche 5

```
LEAF2(config-router-af)# redistribute ospf UNDERLAY
% Incomplete command at '^' marker.
```

NX-OS exige une *route-map* à toute redistribution.

```
ip prefix-list PL-FABRIC seq 5 permit 10.70.0.0/16 le 32
ip prefix-list PL-AGREGAT seq 5 permit 10.70.0.0/16
ip prefix-list PL-DEFAUT seq 5 permit 0.0.0.0/0
route-map RM-OSPF-VERS-BGP permit 10
  match ip address prefix-list PL-FABRIC
route-map RM-VERS-EXT permit 10
  match ip address prefix-list PL-AGREGAT
route-map RM-DEPUIS-EXT permit 10
  match ip address prefix-list PL-DEFAUT
router bgp 65070
  router-id 10.70.0.12
  address-family ipv4 unicast
    redistribute ospf UNDERLAY route-map RM-OSPF-VERS-BGP
    aggregate-address 10.70.0.0/16 summary-only
  neighbor 10.70.20.1
    remote-as 65100
    address-family ipv4 unicast
      route-map RM-DEPUIS-EXT in
      route-map RM-VERS-EXT out
```

- La configuration BGP de NX-OS est **hiérarchique** : un voisin, puis ses familles d'adresses, chacune avec ses filtres. Sans `address-family ipv4 unicast` sous le voisin, la session s'établit mais rien n'est échangé.
- L'agrégat n'existe que si au moins une route de la fabric est dans la table BGP : d'où la redistribution d'OSPF, filtrée. `summary-only` supprime les routes précises vers EXT, et la *route-map* de sortie garantit que seul l'agrégat part.

### Tâche 6

```
router ospf UNDERLAY
  default-information originate

LEAF1# show ip route 0.0.0.0/0
0.0.0.0/0, ubest/mbest: 2/0
    *via 10.70.10.0, Eth1/1, [110/1], ospf-UNDERLAY, type-2
    *via 10.70.10.4, Eth1/2, [110/1], ospf-UNDERLAY, type-2

EXT# show ip bgp
     Network          Next Hop            Metric LocPrf Weight Path
 *>  10.70.0.0/16     10.70.20.2                             0 65070 i
 *>  198.51.100.0/24  0.0.0.0                  0         32768 i
```

Sans `always`, LEAF2 n'annonce la route par défaut que tant qu'il la reçoit d'EXT : si la bordure perd l'extérieur, la fabric le sait.

## Partie 3 : underlay eBGP (papier)

### Tâche 7

```
SPINE1 (AS 65000)
router bgp 65000
  router-id 10.70.0.1
  address-family ipv4 unicast
    network 10.70.0.1/32
    maximum-paths 4
  neighbor 10.70.10.1
    remote-as 65001
    address-family ipv4 unicast
  neighbor 10.70.10.3
    remote-as 65002
    address-family ipv4 unicast

LEAF1 (AS 65001)
router bgp 65001
  router-id 10.70.0.11
  address-family ipv4 unicast
    network 10.70.0.11/32
    network 10.70.101.0/24
    maximum-paths 4
  neighbor 10.70.10.0
    remote-as 65000
    address-family ipv4 unicast
  neighbor 10.70.10.4
    remote-as 65000
    address-family ipv4 unicast
```

- Les spines partagent l'AS 65000 : une route qui irait d'un leaf à un spine, puis à un leaf, puis à **un autre** spine serait rejetée par la boucle d'AS. Le chemin « leaf, spine, leaf » est ainsi le seul possible, sans aucun filtre.
- Chaque leaf reçoit la loopback d'un autre leaf par **deux** spines avec le même `AS_PATH` (65000 650xx) : `maximum-paths` installe les deux (ECMP), sinon BGP n'en garde qu'un.
- **eBGP** : un seul protocole pour l'underlay et l'overlay, des domaines de panne bornés, une politique fine ; mais plus de configuration (une session par lien) et une convergence qui dépend de BFD et des minuteurs. **OSPF** (ou IS-IS) : configuration minimale, convergence rapide, très bien outillé ; mais tout le monde voit tout, et la taille de la base d'état de liens grandit avec la fabric.

## Réponses aux questions d'entretien

1. Une topologie de Clos à deux étages : chaque leaf est relié à chaque spine. Un lien entre spines ne servirait à rien (aucun chemin leaf-leaf ne l'emprunte) et créerait des chemins de longueurs différentes.
2. `/31` économise les adresses ; *point-to-point* supprime l'élection du DR et accélère l'adjacence.
3. Parce que l'encapsulation VXLAN ajoute 50 octets : les trames de 1 500 octets des serveurs doivent passer sans fragmentation.
4. Par un calcul (*hash*) sur les adresses et les ports : tous les paquets d'un flux suivent le même chemin, des flux différents se répartissent entre les chemins.
5. Taille de la fabric, compétences de l'équipe, besoin de politique et de domaines de panne (eBGP), simplicité et rapidité (OSPF, IS-IS).
6. Le leaf qui raccorde la fabric à l'extérieur (routeurs, pare-feu, WAN) : c'est là que se font la politique de routage externe et souvent la sécurité.
