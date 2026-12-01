# Solution · Lab 3.16 · MPLS L3VPN : TransitNet ouvre ses services

> Sorties abrégées, données à titre indicatif ; les étiquettes réelles dépendent de l'ordre de démarrage.

## Partie 1 : le plan de contrôle VPN

### Tâche 1

P1 (IOS XR), réflecteur :

```
router bgp 64500
 bgp router-id 172.20.255.11
 address-family vpnv4 unicast
 !
 neighbor-group PE
  remote-as 64500
  update-source Loopback0
  address-family vpnv4 unicast
   route-reflector-client
 !
 neighbor 172.20.255.1
  use neighbor-group PE
 neighbor 172.20.255.2
  use neighbor-group PE
 neighbor 172.20.255.3
  use neighbor-group PE
```

PE2 et PE3 (IOS-XE) : `no bgp default ipv4-unicast`, voisin `172.20.255.11` en `update-source Loopback0`, activé dans `address-family vpnv4` avec `send-community extended` (les RT sont des communautés étendues). PE1 (IOS XR) : voisin dans `address-family vpnv4 unicast` ; les communautés étendues sont envoyées par défaut en iBGP.

Un PE jette les routes VPNv4 dont aucun RT n'est importé par l'une de ses VRF (filtrage automatique). Un **réflecteur** garde toutes les routes VPNv4, même sans VRF : c'est son rôle. Il ne fait que du plan de contrôle : le trafic ne suit pas forcément P1.

```
RP/0/RP0/CPU0:P1# show bgp vpnv4 unicast summary
Neighbor        Spk    AS MsgRcvd MsgSent   TblVer  InQ OutQ  Up/Down  St/PfxRcd
172.20.255.1      0 64500      42      40       19    0    0 00:21:12          4
172.20.255.2      0 64500      38      41       19    0    0 00:20:58          3
172.20.255.3      0 64500      39      41       19    0    0 00:20:51          5
```

### Tâche 2

```
! IOS XR (PE1)
vrf NETCORP
 address-family ipv4 unicast
  import route-target
   64500:100
  export route-target
   64500:100
interface GigabitEthernet0/0/0/2
 vrf NETCORP
 ipv4 address 172.21.1.1 255.255.255.252

! IOS-XE (PE3)
vrf definition NETCORP
 rd 172.20.255.3:100
 address-family ipv4
  route-target export 64500:100
  route-target import 64500:100
interface Ethernet0/1
 vrf forwarding NETCORP
 ip address 172.21.3.1 255.255.255.252
```

Sur les deux systèmes, placer une interface dans une VRF **efface** son adresse IP : il faut la remettre après. Sur IOS XR, le RD se configure sous `router bgp` / `vrf`, et non sous la VRF elle-même.

### Tâche 3

Le RD rend chaque route **unique** dans BGP : `172.20.255.1:100:10.2.10.0/24` et `172.20.255.1:200:10.2.10.0/24` sont deux routes différentes. Un RD propre à chaque PE permet aussi au réflecteur de garder **deux** chemins pour un site raccordé à deux PE (sinon il n'en reflète qu'un, le meilleur : pas de partage de charge ni de bascule rapide). Le RD n'a aucun sens de politique : ce sont les **RT** qui décident quelles VRF importent quelles routes, et ils permettent des topologies que le RD ne sait pas exprimer (extranet, *hub and spoke* : lab 3.17).

## Partie 2 : NetCorp

### Tâche 4

```
route-policy PASS
  pass
end-policy
router bgp 64500
 vrf NETCORP
  rd 172.20.255.1:100
  address-family ipv4 unicast
   redistribute connected
  neighbor 172.21.1.2
   remote-as 65001
   address-family ipv4 unicast
    route-policy PASS in
    route-policy PASS out
```

Sans `route-policy`, la session s'établit mais IOS XR n'accepte ni n'envoie aucun préfixe (`show bgp vrf NETCORP neighbors 172.21.1.2` signale l'absence de politique) : c'est le comportement par défaut d'IOS XR pour l'eBGP, conforme à la RFC 8212.

### Tâche 5

```
ip route vrf NETCORP 10.11.20.0 255.255.255.0 172.21.3.2 name LAN-BORDEAUX
router bgp 64500
 address-family ipv4 vrf NETCORP
  redistribute connected
  redistribute static
```

### Tâche 6

```
router ospf 10 vrf NETCORP
 router-id 172.21.2.1
 redistribute bgp 64500
 network 172.21.2.0 0.0.0.3 area 0
router bgp 64500
 address-family ipv4 vrf NETCORP
  redistribute connected
  redistribute ospf 10 match internal external 1 external 2

CE-LYO# show ip route ospf
O E2     10.2.10.0/24 [110/1] via 172.21.2.1, 00:03:12, Ethernet0/0
O E2     10.11.20.0/24 [110/1] via 172.21.2.1, 00:03:12, Ethernet0/0
O E2     172.21.1.0/30 [110/1] via 172.21.2.1, 00:03:12, Ethernet0/0
O E2     172.21.3.0/30 [110/1] via 172.21.2.1, 00:03:12, Ethernet0/0
```

Les routes de Paris et de Bordeaux ne sont pas nées dans OSPF (eBGP, statique) : PE2 les injecte en **externes**. Si un autre site de NetCorp était lui aussi en OSPF, ses routes arriveraient en `O IA` : MP-BGP transporte le type de LSA et le *domain-id* dans des communautés étendues, et le PE de sortie recrée une route inter-zones (le « super-backbone » MPLS).

### Tâche 7

```
CE-PAR# traceroute 10.1.10.1 source 10.2.10.1
  1 172.21.1.1 2 msec 1 msec 1 msec
  2 172.20.0.1 [MPLS: Labels 24003/19 Exp 0] 4 msec 3 msec 3 msec
  3 172.21.2.1 [MPLS: Label 19 Exp 0] 3 msec 3 msec 3 msec
  4 172.21.2.2 4 msec *  4 msec
```

Deux étiquettes au premier saut du cœur : la **première** (24003, LDP) mène au PE de sortie, la **seconde** (19, VPN, distribuée par MP-BGP) dit à PE2 dans quelle VRF, vers quel CE, livrer le paquet. P1 retire l'étiquette de transport (PHP) : PE2 ne reçoit plus que l'étiquette VPN.

## Partie 3 : Client B

### Tâche 8

CE-B2 ne reçoit pas `10.1.10.0/24` du site 1 : la route arrive avec le chemin d'AS `64500 65100`, et CE-B2, lui-même en AS 65100, y voit son propre AS. Il la rejette (prévention de boucle eBGP), sans aucun message par défaut. Correction sur les PE, vers chaque CE de Client B :

```
! PE1 (IOS XR)
router bgp 64500
 vrf CLIENTB
  neighbor 172.21.11.2
   address-family ipv4 unicast
    as-override
! PE3 (IOS-XE)
router bgp 64500
 address-family ipv4 vrf CLIENTB
  neighbor 172.21.13.2 as-override

CE-B2# show ip bgp
     Network          Next Hop            Metric LocPrf Weight Path
 *>  10.1.10.0/24     172.21.13.1                            0 64500 64500 i
 *>  10.2.10.0/24     0.0.0.0                  0         32768 i
```

`as-override` remplace l'AS du client par celui de TransitNet dans le chemin envoyé au CE.

### Tâche 9

```
RP/0/RP0/CPU0:P1# show bgp vpnv4 unicast | include 10.1.10.0
Route Distinguisher: 172.20.255.1:200
*>i10.1.10.0/24       172.20.255.1             0    100      0 65100 i
Route Distinguisher: 172.20.255.2:100
*>i10.1.10.0/24       172.20.255.2             0    100      0 ?
```

Même préfixe, deux RD différents : deux routes distinctes. Et seuls les RT décident où elles vont : `64500:200` n'est importé que dans `CLIENTB`. CE-B2 n'a aucune route vers `10.11.20.0/24` : `ping 10.11.20.1` échoue (sa route par défaut n'existe pas, et aucune VRF de Client B ne contient Bordeaux).

## Partie 4 : sous le capot

### Tâche 10

```
RP/0/RP0/CPU0:PE1# show bgp vrf NETCORP 10.1.10.0/24
  Local Label: 24012
  Paths: (1 available, best #1)
    Local
      172.20.255.2 (metric 20) from 172.20.255.11 (172.20.255.2)
        Received Label 19
        Origin incomplete, metric 11, localpref 100, valid, internal, best, imported
        Extended community: OSPF route-type:0:2:0x0 OSPF router-id:172.21.2.1 RT:64500:100
        Originator: 172.20.255.2, Cluster list: 172.20.255.11
        Source AFI: VPNv4 Unicast, Source VRF: default, Source Route Distinguisher: 172.20.255.2:100

RP/0/RP0/CPU0:PE1# show cef vrf NETCORP 10.1.10.0/24
10.1.10.0/24, version 31, internal 0x5000001 0x30 (ptr 0x8b7a2c68) [1], 0x0 (0x0), 0x208 (0x8c4e1a18)
   via 172.20.255.2/32, 3 dependencies, recursive [flags 0x6000]
    next hop 172.20.0.1/32 Gi0/0/0/0     labels imposed {24003 19}
```

P2 (ou P1) ne voit qu'un paquet étiqueté : il commute sur l'étiquette du haut, sans rien savoir de la VRF ni des adresses du client. C'est ce qui rend le cœur « sans BGP » possible et capable de transporter des clients dont les adresses se chevauchent.

### Tâche 11

Le *ping* entre loopbacks fonctionne toujours : IS-IS route en IP sans étiquette. Le VPN, lui, tombe : PE1 n'a plus d'étiquette LDP pour `172.20.255.2/32` de bout en bout ; le dernier P qui reçoit le paquet n'a pas d'étiquette sortante et le transmet **sans étiquette de transport**, ou retire toute la pile. PE2 reçoit alors un paquet à destination de `10.1.10.1` dans sa table **globale**, où cette adresse n'existe pas : le paquet est perdu. Un L3VPN exige un LSP de bout en bout entre PE ; `ping mpls ipv4 172.20.255.2/32` depuis PE1 le montre immédiatement.

### Tâche 12

`allowas-in` sur les **CE** (accepter son propre AS une fois dans le chemin), ou des AS différents par site (privés, `65101`, `65102`…). `allowas-in` désactive la prévention de boucle côté client : si un site est raccordé deux fois (deux PE, ou une liaison de secours entre sites), une route peut revenir à son point de départ ; il faut alors un filtrage soigneux ou le *Site of Origin* (SoO).

## Réponses aux questions d'entretien

1. RD : rend une route unique dans MP-BGP (pas de politique). RT : communauté étendue qui décide de l'import et de l'export entre VRF.
2. L'étiquette de transport (LDP) mène au PE de sortie ; l'étiquette VPN identifie la VRF ou le *next-hop* client sur ce PE.
3. Ils commutent sur l'étiquette de transport, qui ne désigne que le PE de sortie.
4. `as-override` (côté PE) remplace l'AS du client par celui de l'opérateur ; `allowas-in` (côté CE) accepte son propre AS dans le chemin, quand l'opérateur ne fait pas d'`as-override`.
5. Le bit DN (*down*) et le *domain-id* (OSPF), ou le *Site of Origin* (BGP), empêchent qu'une route revienne dans le cœur par un autre PE.
6. Le PE d'entrée n'a plus d'étiquette de transport : les paquets arrivent sur le PE de sortie sans étiquette VPN, ou n'y arrivent pas. Le VPN tombe alors que le routage IP du cœur fonctionne.
