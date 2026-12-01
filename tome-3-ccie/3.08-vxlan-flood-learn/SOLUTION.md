# Solution · Lab 3.08 · VXLAN en flood and learn : multicast et réplication à la source

> Sorties abrégées, données à titre indicatif.

## Partie 1 : l'underlay multicast

### Tâche 1

Sur les quatre Nexus :

```
feature pim
interface Ethernet1/1-2
  ip pim sparse-mode
interface loopback0
  ip pim sparse-mode
ip pim rp-address 10.70.0.100 group-list 239.1.1.0/24
```

Sur les spines, en plus :

```
interface loopback100
  ip address 10.70.0.100/32
  ip router ospf UNDERLAY area 0.0.0.0
  ip pim sparse-mode
ip pim anycast-rp 10.70.0.100 10.70.0.1
ip pim anycast-rp 10.70.0.100 10.70.0.2

LEAF1# show ip pim rp
RP: 10.70.0.100, (0), uptime: 00:02:41  priority: 0,
  RP-source: (local), group ranges:
      239.1.1.0/24
```

### Tâche 2

Tout le trafic multicast de la fabric passe par les spines : y placer le RP ne crée aucun détour. Un RP unique serait un point de panne : son spine tombé, plus aucun nouveau flux BUM ne s'établirait. Avec le RP *anycast*, les deux spines portent `10.70.0.100` : chaque leaf rejoint le plus proche (routage) ; les deux spines s'échangent les sources enregistrées (*anycast-RP set*, messages *Register* entre leurs adresses uniques `10.70.0.1` et `.2`), pour que chacun connaisse toutes les sources.

## Partie 2 : VXLAN par multicast

### Tâche 3

```
feature nv overlay
feature vn-segment-vlan-based
vlan 10
  vn-segment 10010
interface loopback1
  ip address 10.70.1.11/32
  ip router ospf UNDERLAY area 0.0.0.0
  ip pim sparse-mode
interface nve1
  no shutdown
  source-interface loopback1
  member vni 10010
    mcast-group 239.1.1.10

LEAF1# show nve vni
Interface VNI      Multicast-group   State Mode Type [BD/VRF]      Flags
--------- -------- ----------------- ----- ---- ------------------ -----
nve1      10010    239.1.1.10        Up    DP   L2 [10]
```

`DP` : apprentissage par le **plan de données** (*flood and learn*). Le VTEP a une adresse distincte de l'identifiant du routeur : on peut la changer, ou la partager entre deux leaves en vPC, sans toucher au routage.

### Tâche 4

```
LEAF1# show nve peers
Interface Peer-IP          State LearnType Uptime   Router-Mac
--------- ---------------  ----- --------- -------- -----------------
nve1      10.70.1.12       Up    DP        00:00:42 n/a

LEAF1# show mac address-table vlan 10
   VLAN     MAC Address      Type      age     Secure NTFY Ports
---------+-----------------+--------+---------+------+----+------------------
*   10     0050.7966.6801   dynamic  0         F      F    Eth1/5
*   10     0050.7966.6803   dynamic  0         F      F    nve1(10.70.1.12)

LEAF1# show ip mroute 239.1.1.10
(*, 239.1.1.10/32), uptime: 00:05:12, nve ip pim
  Incoming interface: Ethernet1/1, RPF nbr: 10.70.10.0
  Outgoing interface list: (count: 1)
    nve1, uptime: 00:05:12, nve
(10.70.1.11/32, 239.1.1.10/32), uptime: 00:00:44, nve mrib ip pim
  Incoming interface: loopback1, RPF nbr: 10.70.1.11
  Outgoing interface list: (count: 1)
    Ethernet1/1, uptime: 00:00:44, pim
(10.70.1.12/32, 239.1.1.10/32), ...
```

1. L'ARP de H1 (diffusion) est encapsulé vers `239.1.1.10`, source `10.70.1.11`.
2. LEAF2 a rejoint le groupe dès que le VNI 10010 a été configuré : il reçoit la trame, apprend « MAC de H1 → VTEP `10.70.1.11` » et la délivre à H2.
3. La réponse de H2 est en **unicast** : LEAF2 sait déjà où est H1, il l'encapsule directement vers `10.70.1.11`. LEAF1 apprend à son tour « MAC de H2 → `10.70.1.12` », et découvre LEAF2 comme pair.

Exactement comme un switch, mais où le « port » d'une MAC distante est l'adresse d'un VTEP.

### Tâche 5

```
Ethernet II, Src: (LEAF1), Dst: (SPINE1)
Internet Protocol, Src: 10.70.1.11, Dst: 10.70.1.12
User Datagram Protocol, Src Port: 53241, Dst Port: 4789
Virtual eXtensible Local Area Network
    Flags: 0x0800, VXLAN Network ID (VNI)
    VXLAN Network Identifier (VNI): 10010
Ethernet II, Src: 00:50:79:66:68:01, Dst: 00:50:79:66:68:03
Internet Protocol, Src: 10.80.10.11, Dst: 10.80.10.12
Internet Control Message Protocol
```

Surcoût : 14 (Ethernet externe) + 20 (IP) + 8 (UDP) + 8 (VXLAN) = **50 octets** (54 avec une étiquette 802.1Q externe). Une trame serveur de 1 514 octets devient un paquet IP de 1 550 octets : d'où la MTU 9216 de l'underlay.

Le port UDP **source** est calculé à partir de la trame interne (adresses, ports) : deux flux différents entre les mêmes VTEP ont des ports source différents, et l'ECMP de l'underlay, qui ne voit que l'en-tête externe, peut les répartir entre les spines.

## Partie 3 : réplication à la source

### Tâche 6

```
vlan 20
  vn-segment 10020
interface nve1
  member vni 10020
    ingress-replication protocol static
      peer-ip 10.70.1.12            (10.70.1.11 sur LEAF2)

LEAF1# show nve vni
nve1      10010    239.1.1.10        Up    DP   L2 [10]
nve1      10020    UnicastStatic     Up    DP   L2 [20]
```

Aucun état multicast pour ce VNI : chaque trame BUM est **copiée** par le leaf d'origine vers chaque VTEP de la liste, en unicast. Plus simple (pas de PIM), mais le leaf envoie N copies, et la liste de pairs est à tenir à jour à la main sur chaque leaf : c'est ce que BGP EVPN automatise.

### Tâche 7

Le BUM passe encore : SPINE2 porte aussi `10.70.0.100`. OSPF reconverge (BFD), les leaves rejoignent le RP par SPINE2, et l'arbre est reconstruit. Le VNI 10020, en unicast, n'a rien à reconstruire.

### Tâche 8

- **MAC inconnue, ARP** : inondés à tous les VTEP du VNI ; la fabric se comporte comme un grand domaine de diffusion.
- **À grande échelle** : des milliers de groupes et d'états multicast, ou des listes de pairs ingérables ; l'apprentissage par inondation ne s'arrête jamais (les entrées vieillissent).
- **Passerelle** : sans plan de contrôle, une passerelle centralisée (sur une paire de leaves) ; tout le trafic routé y fait un détour.
- **BGP EVPN** annonce les MAC et les adresses IP des serveurs (routes de type 2), découvre les VTEP et les VNI (type 3) et permet une passerelle *anycast* sur **chaque** leaf, avec suppression de l'ARP.

## Réponses aux questions d'entretien

1. Un VTEP encapsule et désencapsule VXLAN (ici l'interface `nve1` d'un leaf, avec une adresse source). Le VNI (24 bits) identifie le segment de niveau 2 transporté, comme un VLAN, mais avec 16 millions de valeurs.
2. 50 octets : la MTU de l'underlay doit les absorber (on prend 9216).
3. Multicast : une copie par lien, efficace, mais il faut PIM dans l'underlay. Réplication à la source : underlay unicast simple, mais N copies au départ.
4. Comme un switch : il observe l'adresse MAC source des trames désencapsulées et l'associe à l'adresse IP du VTEP qui les a envoyées.
5. Pour donner de l'entropie à l'ECMP de l'underlay, qui ne voit que l'en-tête externe.
6. La même adresse de RP portée par plusieurs routeurs, qui synchronisent les sources : redondance et proximité.
