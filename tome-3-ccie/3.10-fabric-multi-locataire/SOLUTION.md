# Solution · Lab 3.10 · Fabric VXLAN EVPN multi-locataire : VRF, routes de type 5 et leaf de bordure

> Sorties abrégées, données à titre indicatif.

## Partie 1 : le second locataire

### Tâche 1

Sur les deux leaves :

```
vlan 30
  name SERVEURS-B
  vn-segment 10030
vlan 3002
  name L3VNI-TENANT-B
  vn-segment 50002
vrf context TENANT-B
  vni 50002
  rd auto
  address-family ipv4 unicast
    route-target both auto
    route-target both auto evpn
interface Ethernet1/7
  switchport
  switchport mode access
  switchport access vlan 30
  spanning-tree port type edge
interface Vlan30
  no shutdown
  vrf member TENANT-B
  ip address 10.90.30.1/24
  fabric forwarding mode anycast-gateway
interface Vlan3002
  no shutdown
  mtu 9216
  vrf member TENANT-B
  ip forward
interface nve1
  member vni 10030
    suppress-arp
    ingress-replication protocol bgp
  member vni 50002 associate-vrf
evpn
  vni 10030 l2
    rd auto
    route-target import auto
    route-target export auto
router bgp 65070
  vrf TENANT-B
    address-family ipv4 unicast
      advertise l2vpn evpn
```

La MAC *anycast* est **commune à toutes les VRF** : c'est l'adresse IP de la passerelle qui change d'un VLAN à l'autre.

### Tâche 2

`show ip route vrf TENANT-B` ne contient que `10.90.30.0/24` et les `/32` de H5 et H6. Avec `route-target both auto evpn`, la VRF `TENANT-A` exporte et importe `65070:50001`, la VRF `TENANT-B` `65070:50002` : les routes de A portent un RT que B n'importe pas. Le plan de données suit : un paquet de B est encapsulé avec le VNI 50002, que les leaves rattachent à la VRF B uniquement.

## Partie 2 : les routes de type 5

### Tâche 3

```
ip prefix-list PL-SVI seq 5 permit 10.80.0.0/16 le 24
ip prefix-list PL-SVI seq 10 permit 10.90.30.0/24
route-map RM-SVI permit 10
  match ip address prefix-list PL-SVI
router bgp 65070
  vrf TENANT-A
    address-family ipv4 unicast
      redistribute direct route-map RM-SVI
  vrf TENANT-B
    address-family ipv4 unicast
      redistribute direct route-map RM-SVI

LEAF1# show bgp l2vpn evpn route-type 5
Route Distinguisher: 10.70.0.11:3    (L3VNI 50001)
*>l[5]:[0]:[0]:[24]:[10.80.10.0]/224
                      10.70.1.11                        100      32768 ?
Route Distinguisher: 10.70.0.12:3    (L3VNI 50001)
*>i[5]:[0]:[0]:[0]:[0.0.0.0]/224
                      10.70.1.12                        100          0 65100 i
*>i[5]:[0]:[0]:[24]:[10.80.20.0]/224
                      10.70.1.12                        100          0 ?
```

- **Type 2** : une **machine** (MAC, et IP), dans un VNI de niveau 2 ; elle n'existe que si un serveur s'est manifesté.
- **Type 5** : un **préfixe** dans une VRF, indépendant de toute MAC, avec l'étiquette de la L3VNI et le *Router MAC*. Il porte les réseaux connus d'un leaf même silencieux, et surtout les routes **externes** (la route par défaut d'EXT).

Les deux se complètent : routes `/32` précises vers les serveurs (type 2), et réseaux pour tout le reste (type 5).

## Partie 3 : la bordure

### Tâche 4

```
interface Ethernet1/8
  no switchport
  mtu 9216
interface Ethernet1/8.100
  encapsulation dot1q 100
  vrf member TENANT-A
  ip address 10.90.100.2/30
interface Ethernet1/8.200
  encapsulation dot1q 200
  vrf member TENANT-B
  ip address 10.90.200.2/30
ip prefix-list PL-DEFAUT seq 5 permit 0.0.0.0/0
ip prefix-list PL-VERS-EXT-A seq 5 permit 10.80.0.0/16 le 24
ip prefix-list PL-VERS-EXT-B seq 5 permit 10.90.30.0/24
router bgp 65070
  vrf TENANT-A
    neighbor 10.90.100.1
      remote-as 65100
      address-family ipv4 unicast
        route-map RM-DEPUIS-EXT in
        route-map RM-VERS-EXT-A out
  vrf TENANT-B
    neighbor 10.90.200.1
      remote-as 65100
      address-family ipv4 unicast
        route-map RM-DEPUIS-EXT in
        route-map RM-VERS-EXT-B out

EXT# show ip bgp
     Network          Next Hop            Metric LocPrf Weight Path
 *>  10.80.10.0/24    10.90.100.2                            0 65070 ?
 *>  10.80.20.0/24    10.90.100.2                            0 65070 ?
 *>  10.90.30.0/24    10.90.200.2                            0 65070 ?
 *>  198.51.100.0/24  0.0.0.0                  0         32768 i
```

Sans la *route-map* de sortie, LEAF2 annoncerait aussi chaque serveur en `/32` (routes de type 2 importées dans la VRF) : l'extérieur recevrait une route par machine, et chaque mouvement de serveur s'y propagerait.

### Tâche 5

```
LEAF1# show ip route 0.0.0.0/0 vrf TENANT-A
0.0.0.0/0, ubest/mbest: 1/0
    *via 10.70.1.12%default, [200/0], bgp-65070, internal, tag 65100, segid: 50001 tunnelid: 0xa46010c encap: VXLAN
```

LEAF2 a appris la route par défaut d'EXT en eBGP dans la VRF, puis l'a annoncée dans la fabric en **route de type 5** (`advertise l2vpn evpn`). LEAF1 l'importe dans la VRF et y envoie le trafic, encapsulé dans la L3VNI, vers le VTEP de LEAF2.

### Tâche 6

```
H5> trace 10.80.10.11
 1   10.90.30.1
 2   10.90.200.1      (EXT)
 3   10.90.100.2      (LEAF2, VRF TENANT-A)
 4   10.80.10.11
```

H5 n'a, dans sa VRF, que la route par défaut : elle mène à EXT, qui connaît `10.80.10.0/24` par la session de A et y renvoie le paquet. Le routeur de fusion est le **seul** point de passage entre locataires : c'est là qu'on mettra le filtrage.

EXT réannonce bien `10.80.10.0/24` vers la session de B, mais avec le chemin d'AS `65100 65070` : LEAF2 voit son propre AS et **rejette** la route (prévention de boucle d'eBGP). Ce n'est pas gênant ici : la route par défaut suffit. Pour recevoir les routes précises, il faudrait `allowas-in` sur la session de B, ou un AS distinct par VRF côté bordure (`local-as`).

### Tâche 7

- Avec un pare-feu à la place d'EXT, chaque sous-interface devient une zone (ou une interface d'un contexte) : la matrice de flux entre locataires s'y écrit, avec l'inspection à états, comme au lab 2.33.
- Autres méthodes de fuite : importer dans une VRF les *route-targets* d'une autre (VRF de services partagés), ou la fuite locale sur un leaf (*route leaking* avec `import vrf`). Elles laissent passer le trafic **sans contrôle** : on les réserve aux services communs (DNS, NTP). Le routeur de fusion, ou mieux un pare-feu, garde un point de contrôle unique, lisible par l'équipe sécurité.

## Réponses aux questions d'entretien

1. Une par VRF : elle identifie la VRF dans l'encapsulation du trafic routé entre leaves.
2. Type 2 : une machine (MAC, IP) dans un segment de niveau 2. Type 5 : un préfixe IP dans une VRF.
3. Le raccordement de chaque VRF à un équipement externe par une interface (ou sous-interface) et une session de routage dédiées, sans MPLS ni VXLAN au-delà de la fabric.
4. Chaque VRF a ses propres *route-targets* et sa L3VNI : ni les routes, ni le trafic ne se mélangent.
5. Par un routeur de fusion ou un pare-feu, raccordé à chaque VRF ; ou, pour des services communs, par une fuite de routes ciblée.
6. Pour ne pas exporter une route par serveur, ni l'instabilité de leurs mouvements, et pour ne publier que des préfixes stables.
