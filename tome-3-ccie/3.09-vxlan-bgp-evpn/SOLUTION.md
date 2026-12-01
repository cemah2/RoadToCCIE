# Solution · Lab 3.09 · VXLAN BGP EVPN : routes de type 2, 3 et 5, passerelle anycast

> Sorties abrégées, données à titre indicatif.

## Partie 1 : l'overlay

### Tâche 1

```
SPINE1
nv overlay evpn
feature bgp
router bgp 65070
  router-id 10.70.0.1
  address-family l2vpn evpn
  neighbor 10.70.0.11
    remote-as 65070
    update-source loopback0
    address-family l2vpn evpn
      send-community
      send-community extended
      route-reflector-client
  neighbor 10.70.0.12
    ...

LEAF1# show bgp l2vpn evpn summary
Neighbor        V    AS MsgRcvd MsgSent   TblVer  InQ OutQ Up/Down  State/PfxRcd
10.70.0.1       4 65070      45      38       22    0    0 00:12:04 6
10.70.0.2       4 65070      44      38       22    0    0 00:11:58 6
```

Les spines ne font que **refléter** des routes : ils ne désencapsulent jamais de VXLAN. Ils restent de simples routeurs IP dans le plan de données, et n'ont besoin d'aucune connaissance des VLAN ni des VRF. Les communautés étendues sont indispensables : les *route-targets*, l'encapsulation VXLAN et le *Router MAC* y voyagent.

## Partie 2 : le niveau 2

### Tâche 2

```
vlan 10
  vn-segment 10010
evpn
  vni 10010 l2
    rd auto
    route-target import auto
    route-target export auto
interface nve1
  no shutdown
  host-reachability protocol bgp
  source-interface loopback1
  member vni 10010
    ingress-replication protocol bgp

LEAF1# show bgp l2vpn evpn route-type 3
Route Distinguisher: 10.70.0.12:32777
*>i[3]:[0]:[32]:[10.70.1.12]/88
                      10.70.1.12                        100          0 i

LEAF1# show nve peers
Interface Peer-IP          State LearnType Uptime   Router-Mac
nve1      10.70.1.12       Up    CP        00:02:10 n/a
```

La route de **type 3** (*Inclusive Multicast Ethernet Tag*) dit « je suis un VTEP intéressé par ce VNI, envoie-moi le BUM à cette adresse ». Chaque leaf construit ainsi sa liste de réplication **sans configuration manuelle** : c'était la limite de la réplication statique du lab 3.08. `LearnType CP` : appris par le plan de contrôle.

### Tâche 3

```
LEAF1# show bgp l2vpn evpn route-type 2
Route Distinguisher: 10.70.0.12:32777
*>i[2]:[0]:[0]:[48]:[0050.7966.6803]:[0]:[0.0.0.0]/216
                      10.70.1.12                        100          0 i
*>i[2]:[0]:[0]:[48]:[0050.7966.6803]:[32]:[10.80.10.12]/272
                      10.70.1.12                        100          0 i

LEAF1# show bgp l2vpn evpn 0050.7966.6803
  Extcommunity: RT:65070:10010 ENCAP:8
```

H2 est annoncé deux fois : par sa **MAC** seule (pour la commutation) et par son couple **MAC/IP** (pour la suppression d'ARP et, avec la VRF, le routage). Avec `rd auto`, le RD vaut `<router-id>:<32767 + identifiant du VLAN>` ; avec `route-target auto`, le RT vaut `<AS>:<VNI>` : tous les leaves d'un même AS importent automatiquement les mêmes VNI.

```
LEAF1# show l2route evpn mac all
Topology    Mac Address    Prod   Flags         Seq No     Next-Hops
----------- -------------- ------ ------------- ---------- ----------------
10          0050.7966.6801 Local  L,            0          Eth1/5
10          0050.7966.6803 BGP    SplRcv        0          10.70.1.12 (Label: 10010)
```

La MAC distante est **installée par BGP** avant même que LEAF1 ait reçu une trame de H2 : plus d'inondation pour apprendre.

### Tâche 4

```
interface nve1
  member vni 10010
    suppress-arp

LEAF1# show ip arp suppression-cache detail
Ip Address      Age      Mac Address    Vlan Physical-ifindex    Flags    Remote Vtep Addrs
10.80.10.11     00:00:12 0050.7966.6801   10 Ethernet1/5         L
10.80.10.12     00:04:31 0050.7966.6803   10 (null)              R        10.70.1.12
```

LEAF1 connaît le couple IP/MAC de H2 (route de type 2 MAC/IP) : il **répond lui-même** à l'ARP de H1, sans l'inonder dans la fabric. Sur un Nexus 9000 physique, cette fonction demande de réserver une région de TCAM (`hardware access-list tcam region arp-ether`).

## Partie 3 : le niveau 3

### Tâche 5

```
fabric forwarding anycast-gateway-mac 0000.2222.3333
vlan 3001
  vn-segment 50001
vrf context TENANT-A
  vni 50001
  rd auto
  address-family ipv4 unicast
    route-target both auto
    route-target both auto evpn
interface Vlan10
  no shutdown
  vrf member TENANT-A
  ip address 10.80.10.1/24
  fabric forwarding mode anycast-gateway
interface Vlan3001
  no shutdown
  mtu 9216
  vrf member TENANT-A
  ip forward
interface nve1
  member vni 50001 associate-vrf
router bgp 65070
  vrf TENANT-A
    address-family ipv4 unicast
      advertise l2vpn evpn
```

Chaque leaf porte la **même** adresse `.1` et la **même** MAC pour chaque VLAN : un serveur garde sa passerelle (et son cache ARP) où qu'il soit, et son trafic routé part de son propre leaf. La SVI 3001 n'a pas d'adresse : elle ne sert qu'à porter la L3VNI (`ip forward`).

### Tâche 6

```
LEAF1# show ip route vrf TENANT-A
10.80.10.0/24, ubest/mbest: 1/0, attached
    *via 10.80.10.1, Vlan10, [0/0], direct
10.80.10.12/32, ubest/mbest: 1/0
    *via 10.70.1.12%default, [200/0], bgp-65070, internal, tag 65070, segid: 50001 tunnelid: 0xa46010c encap: VXLAN
10.80.20.14/32, ubest/mbest: 1/0
    *via 10.70.1.12%default, [200/0], bgp-65070, internal, tag 65070, segid: 50001 tunnelid: 0xa46010c encap: VXLAN

LEAF1# show bgp l2vpn evpn 10.80.20.14
*>i[2]:[0]:[0]:[48]:[0050.7966.6804]:[32]:[10.80.20.14]/272
      Received label 10020 50001
      Extcommunity: RT:65070:10020 RT:65070:50001 ENCAP:8 Router MAC:5004.0000.1b08
```

- La route de type 2 MAC/IP porte **deux** étiquettes : la L2VNI (10020) pour la commutation, la L3VNI (50001) pour le routage ; et le *Router MAC* de LEAF2, adresse de destination de la trame interne quand on route vers lui.
- Les `/32` sont les routes de **serveurs** importées dans la VRF : LEAF1 route H1 → H4 vers LEAF2 directement, encapsulé avec le **VNI 50001** (capture), et LEAF2 route de nouveau vers le VLAN 20. C'est le **routage symétrique** : chaque leaf route une fois. LEAF1 n'a même pas besoin du VLAN 20 pour joindre H4.

### Tâche 7

- **Asymétrique** : le leaf d'entrée route vers le VLAN de destination, puis commute en L2VNI ; le leaf de sortie ne fait que commuter. Plus simple, mais **chaque leaf doit porter tous les VLAN**. **Symétrique** : une L3VNI par VRF, routage aux deux extrémités ; chaque leaf ne porte que ses VLAN. C'est le choix de NX-OS.
- **Type 1** (*Ethernet Auto-Discovery*) et **type 4** (*Ethernet Segment*) : rattachement d'un serveur à plusieurs leaves sans vPC (*multihoming* EVPN, segments Ethernet) ; **type 5** (*IP Prefix*) : annonce de **préfixes** (réseaux externes, appris d'un routeur ou d'un pare-feu) dans la VRF, utilisé au lab 3.10 pour la bordure.
- **MAC mobility** : quand un serveur réapparaît derrière un autre leaf, celui-ci l'annonce avec un numéro de séquence plus élevé ; tous les leaves basculent vers lui, et l'ancien retire son annonce. Des déplacements trop fréquents (boucle, adresse dupliquée) déclenchent une mise en quarantaine de la MAC.

## Réponses aux questions d'entretien

1. Type 2 : une MAC, éventuellement avec son IP, derrière un VTEP. Type 3 : un VTEP intéressé par un VNI (liste de réplication du BUM). Type 5 : un préfixe IP dans une VRF.
2. Ils ne font que transporter de l'IP et refléter des routes BGP ; l'encapsulation n'a lieu que sur les leaves.
3. La même adresse IP et la même MAC de passerelle sur tous les leaves : chaque serveur route depuis son leaf, et peut changer de leaf sans changer de passerelle.
4. Asymétrique : un seul routage, au départ ; tous les VLAN partout. Symétrique : routage au départ et à l'arrivée par une L3VNI ; chaque leaf ne porte que ses VLAN.
5. La L3VNI identifie la VRF dans l'encapsulation du trafic routé ; le *Router MAC* donne l'adresse MAC de destination à mettre dans la trame interne pour le leaf distant.
6. Le leaf apprend les couples IP/MAC des serveurs (locaux et routes de type 2) et répond lui-même aux requêtes ARP, au lieu de les inonder.
