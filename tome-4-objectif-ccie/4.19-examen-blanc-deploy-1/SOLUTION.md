# Solution · Lab 4.19 · Examen blanc : Deploy, partie 1

> La solution complète est dans [`configs/solution/`](configs/solution/) : c'est la référence Helios réduite aux couches de cette partie. Ci-dessous, les points clés et les pièges de chaque section.

## Section 1 · Commutation

```
vlan 10
 name UTILISATEURS
vlan 20
 name VOIX
vlan 99
 name GESTION
interface range Ethernet0/3, Ethernet1/0          ! SW1 et SW2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport nonegotiate
 channel-group 1 mode active
spanning-tree mode mst
spanning-tree mst configuration
 name HELIOS
 revision 1
 instance 1 vlan 10,99
 instance 2 vlan 20
spanning-tree mst 0-1 priority 4096                ! SW1
spanning-tree mst 2 priority 8192
```

Pièges : la configuration MST doit être **identique** sur les quatre commutateurs (SW3 et SW4 compris), sinon ils forment leur propre région ; `switchport nonegotiate` exige `switchport mode trunk` ; les membres d'un agrégat doivent avoir la même configuration de trunk que `Port-channel1`.

## Section 2 · Passerelles et DHCP

```
interface Vlan10                                   ! SW1 (SW2 : priorité 100)
 standby version 2
 standby 10 ip 10.10.10.1
 standby 10 priority 110
 standby 10 preempt
ip dhcp excluded-address 10.10.10.1 10.10.10.20    ! SW1
ip dhcp pool VLAN10
 network 10.10.10.0 255.255.255.0
 default-router 10.10.10.1
 dns-server 8.8.8.8
 domain-name helios.lab
```

Pièges : sans `preempt`, SW1 ne reprend pas le rôle actif après une panne (exigence « chacun reprend son rôle ») ; la version 2 doit être configurée des deux côtés (v1 et v2 ne se voient pas) ; les adresses des SVI (`.2`, `.3`) doivent être exclues du pool.

## Section 3 · OSPF au siège

```
key chain HELIOS-OSPF
 key 1
  key-string Ospf!Helios26
  cryptographic-algorithm hmac-sha-256
interface Ethernet0/0                              ! chaque lien routé
 ip ospf network point-to-point
 ip ospf authentication key-chain HELIOS-OSPF
 ip ospf 1 area 0
router ospf 1
 router-id 10.10.255.11
 auto-cost reference-bandwidth 100000
 passive-interface Loopback0
 passive-interface Vlan10
 passive-interface Vlan20
 passive-interface Vlan99
router ospf 1                                      ! R1 (R2 : metric 20)
 default-information originate metric 10
```

Pièges : `default-information originate` **sans** `always` (exigence « seulement dans ce cas ») ; sur R2, la route par défaut apprise d'OSPF (venue de R1) ne déclenche pas l'annonce : R2 ne l'annoncera que si sa propre route par défaut vient de BGP, donc si R1 a disparu.

## Section 4 · DMVPN

```
crypto ikev2 keyring KR-DMVPN
 peer TOUS
  address 0.0.0.0 0.0.0.0
  pre-shared-key Dmvpn!Helios26
crypto ikev2 profile IKEV2-DMVPN
 match fvrf INET                                   ! agences et DC1 seulement
 match identity remote address 0.0.0.0
 authentication remote pre-share
 authentication local pre-share
 keyring local KR-DMVPN
crypto ipsec transform-set TS-DMVPN esp-aes 256 esp-sha256-hmac
 mode transport
crypto ipsec profile IPSEC-DMVPN
 set transform-set TS-DMVPN
 set ikev2-profile IKEV2-DMVPN
interface Tunnel100                                ! BR1
 ip address 10.200.0.11 255.255.255.0
 ip mtu 1400
 ip tcp adjust-mss 1360
 ip nhrp authentication Helios26
 ip nhrp network-id 100
 ip nhrp nhs 10.200.0.1 nbma 100.64.1.2 multicast
 ip nhrp nhs 10.200.0.2 nbma 100.64.2.2 multicast
 ip nhrp shortcut
 tunnel source Ethernet0/0
 tunnel mode gre multipoint
 tunnel key 100
 tunnel vrf INET
 tunnel protection ipsec profile IPSEC-DMVPN
```

Sur les hubs : `ip nhrp map multicast dynamic` et `ip nhrp redirect`, pas de `tunnel vrf` (leur accès Internet est dans la table globale), et un profil IKEv2 sans `match fvrf`. Pièges : `match fvrf INET` oublié dans les agences (lab 4.08) ; `multicast` oublié sur les NHS (les *hello* EIGRP des agences ne partent pas) ; `map multicast dynamic` oublié sur un hub (lab 4.16, ticket 4) ; la route `100.64.0.0/16` du socle est ce qui permet aux hubs de joindre les agences avant BGP.

## Section 5 · EIGRP dans le tunnel

```
router eigrp HELIOS
 address-family ipv4 unicast autonomous-system 100
  af-interface default
   passive-interface
  af-interface Tunnel100
   no passive-interface
   authentication mode hmac-sha-256 Eigrp!Helios26
   summary-address 10.0.0.0 255.0.0.0              ! hubs seulement
  network 10.200.0.0 0.0.0.255
  network 10.41.0.0 0.0.255.255                     ! BR1
  eigrp router-id 10.41.255.1
  eigrp stub connected summary                      ! agences et DC1
```

Pièges : sans `passive-interface` par défaut, EIGRP tenterait des adjacences sur les LAN des agences ; le résumé crée une route de rejet `10.0.0.0/8` vers `Null0` sur les hubs (sans danger ici : aucun autre `10.0.0.0/8` n'existe) ; sans le résumé, la phase 3 fonctionnerait encore, mais les agences auraient toutes les routes (exigence 5.3).

## Section 6 · Redistribution

```
ip prefix-list PL-SIEGE seq 5 permit 10.10.0.0/16 le 32
ip prefix-list PL-DEFAUT seq 5 permit 0.0.0.0/0
ip prefix-list PL-RESUME-AGENCES seq 5 permit 10.0.0.0/8
route-map RM-OSPF-VERS-EIGRP deny 5
 match tag 100 65010
route-map RM-OSPF-VERS-EIGRP permit 10
 match ip address prefix-list PL-SIEGE PL-DEFAUT
 set tag 110
route-map RM-EIGRP-VERS-OSPF deny 5
 match tag 110
route-map RM-EIGRP-VERS-OSPF deny 6
 match ip address prefix-list PL-RESUME-AGENCES
route-map RM-EIGRP-VERS-OSPF permit 10
 set tag 100
router eigrp HELIOS
 address-family ipv4 unicast autonomous-system 100
  topology base
   redistribute ospf 1 metric 10000 100 255 1 1400 route-map RM-OSPF-VERS-EIGRP
router ospf 1
 redistribute eigrp 100 metric 100 subnets route-map RM-EIGRP-VERS-OSPF
```

Pièges : le résumé `10.0.0.0/8` est une route EIGRP (vers `Null0`) : sans la ligne `deny 6`, il entre dans OSPF et attire vers R1 tout `10.x` inconnu ; une seule étiquette dans `match tag 100 65010` suffit à refuser l'une **ou** l'autre ; les métriques d'amorçage différentes font préférer R1 par les agences, les métriques OSPF différentes font préférer R1 par le siège.

## Barème

| Section | Points | Vérifié par |
|---|---|---|
| 1 | 20 | `show vlan`, `show interfaces trunk`, `show etherchannel summary`, `show spanning-tree mst`, état des ports d'accès |
| 2 | 12 | `show standby brief`, bail DHCP de PC1 et PC2 |
| 3 | 18 | `show ip ospf interface brief`, `show ip ospf neighbor`, authentification |
| 4 | 22 | `show crypto ikev2 sa`, `show dmvpn`, raccourci entre agences |
| 5 | 14 | `show eigrp address-family ipv4 neighbors`, tables des agences |
| 6 | 14 | Étiquettes, métriques, absence de `10.0.0.0/8` dans OSPF |
