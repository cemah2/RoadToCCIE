# Solution · Lab 4.20 · Examen blanc : Deploy, partie 2

> La solution complète est la référence Helios : [`configs/solution/`](configs/solution/). Ci-dessous, les points clés et les pièges de chaque section.

## Section 1 · BGP Internet et NAT

```
route-map RM-ISP1-ENTREE permit 10                 ! R1
 set local-preference 200
router bgp 65010
 neighbor 100.64.1.1 remote-as 65101
 neighbor 10.10.255.2 remote-as 65010
 neighbor 10.10.255.2 update-source Loopback0
 neighbor 10.10.255.2 password Bgp!Helios26
 address-family ipv4
  network 203.0.113.0 mask 255.255.255.0
  network 203.0.113.0 mask 255.255.255.128
  neighbor 100.64.1.1 prefix-list PL-HELIOS-PI out
  neighbor 100.64.1.1 route-map RM-ISP1-ENTREE in
  neighbor 10.10.255.2 next-hop-self
ip nat pool NAT-R1 203.0.113.1 203.0.113.1 prefix-length 24
ip nat inside source list ACL-NAT-INTERNE pool NAT-R1 overload
route-map RM-BGP-VERS-EIGRP permit 10
 match ip address prefix-list PL-DEFAUT
 set tag 110
router eigrp HELIOS
 address-family ipv4 unicast autonomous-system 100
  topology base
   redistribute bgp 65010 metric 10000 100 255 1 1400 route-map RM-BGP-VERS-EIGRP
track 1 ip route 0.0.0.0 0.0.0.0 reachability      ! SW1 et SW2
interface Vlan10
 standby 10 track 1 decrement 20
```

- Les ancres `Null0` du socle permettent les `network` exacts ; les `/25` assurent le retour du trafic traduit vers le routeur qui l'a traduit.
- La préférence locale est transmise en iBGP : R2 préfère lui aussi ISP1 (par R1).
- `redistribute bgp` dans EIGRP ne reprend que les routes eBGP : sur R1, la route par défaut d'ISP1. Sur R2, la route par défaut installée est celle d'OSPF (venue de R1), reprise par la redistribution OSPF (liste `PL-DEFAUT`) ; si R1 tombe, R2 installe celle d'ISP2 (eBGP) et la reprend par BGP. Dans les deux cas, les agences gardent une route par défaut.
- Piège : `ip nat inside` oublié sur un des liens vers les commutateurs (lab 4.16, ticket 2).

## Section 2 · MPLS L3VPN

```
vrf definition HELIOS                              ! PE1 et PE2
 rd 65000:10
 address-family ipv4
  route-target export 65000:10
  route-target import 65000:10
interface Ethernet0/0
 mpls ip
mpls ldp router-id Loopback0 force
router bgp 65000
 neighbor 172.16.255.2 remote-as 65000
 neighbor 172.16.255.2 update-source Loopback0
 address-family ipv4
  no neighbor 172.16.255.2 activate
 address-family vpnv4
  neighbor 172.16.255.2 activate
  neighbor 172.16.255.2 send-community extended
 address-family ipv4 vrf HELIOS
  neighbor 172.16.1.2 remote-as 65010
  neighbor 172.16.1.2 activate
  neighbor 172.16.1.2 as-override
router bgp 65010                                   ! R3
 address-family ipv4
  aggregate-address 10.10.0.0 255.255.0.0 summary-only
  redistribute ospf 1 route-map RM-OSPF-VERS-BGP
router ospf 1
 redistribute bgp 65010 metric 10 subnets route-map RM-BGP-VERS-OSPF
```

- `vrf forwarding` efface l'adresse de l'interface : la configurer **avant** `ip address`.
- `as-override` sur les deux PE : sinon chaque CE rejette les routes de l'autre site (même AS).
- `RM-OSPF-VERS-BGP` (`match route-type internal`) n'exporte que le siège : pas les agences (externes EIGRP redistribuées) ni le datacenter lui-même.
- Le datacenter vers le siège : `10.10.0.0/16` en eBGP (distance 20, plus précis que `10.0.0.0/8` d'EIGRP) ; le siège vers le datacenter : externe OSPF de R3 (métrique 10) contre celles de R1 et R2 (100 et 200).
- R1 et R2 refusent l'étiquette 65010 vers EIGRP (partie 1) : le datacenter n'est pas réinjecté dans le DMVPN.

## Section 3 · Multicast

```
ip multicast-routing
interface Tunnel100                                ! R1 et R2
 ip pim sparse-mode
 ip pim nbma-mode
ip pim bsr-candidate Loopback0                     ! SW1
ip pim rp-candidate Loopback0
interface Loopback1                                ! BR1
 ip pim sparse-mode
 ip igmp join-group 239.10.10.10
```

Pièges : `ip pim sparse-mode` sur `Loopback0` de SW1 (le RP doit être une interface PIM) ; `nbma-mode` sur les hubs pour que les jonctions et élagages d'une agence ne s'appliquent qu'à elle ; le contrôle RPF des agences vers la source passe par `10.0.0.0/8` et le hub.

## Section 4 · IPv6

```
ipv6 unicast-routing                               ! R1, SW1, SW2
interface Vlan10                                   ! SW1
 ipv6 address 2001:DB8:10:10::2/64
 ospfv3 1 ipv6 area 0
router ospfv3 1
 router-id 10.10.255.11
 address-family ipv6 unicast
  passive-interface Vlan10
  passive-interface Vlan20
ipv6 route 2001:DB8:10::/48 Null0                  ! R1
router bgp 65010
 neighbor 2001:DB8:FF01::1 remote-as 65101
 address-family ipv4
  no neighbor 2001:DB8:FF01::1 activate
 address-family ipv6
  network 2001:DB8:10::/48
  neighbor 2001:DB8:FF01::1 activate
router ospfv3 1
 address-family ipv6 unicast
  default-information originate
```

Pièges : le voisin IPv6 est activé par défaut dans la famille IPv4 (`no neighbor … activate`) ; sans l'ancre `Null0`, le `network 2001:DB8:10::/48` ne s'annonce pas.

## Section 5 · QoS

```
ip access-list extended ACL-VOIX
 permit ip 10.10.20.0 0.0.0.255 any
policy-map PM-MARQUAGE-SIEGE
 class CM-ACL-VOIX
  set dscp ef
policy-map PM-AGENCE-ENFANT
 class CM-VOIX
  priority 1000
 class class-default
  fair-queue
policy-map PM-AGENCE-10M
 class class-default
  shape average 10000000
   service-policy PM-AGENCE-ENFANT
interface Tunnel100                                ! hubs
 ip nhrp map group AGENCE-10M service-policy output PM-AGENCE-10M
interface Tunnel100                                ! BR1, BR2, DC1
 ip nhrp group AGENCE-10M
```

Le groupe est transmis par l'agence dans son enregistrement NHRP : le hub crée une instance de la politique par agence (`show policy-map multipoint`).

## Section 6 · Services et supervision

Voir la configuration de R1 dans la solution pour NetFlow (`flow record`, `flow exporter`, `flow monitor`, appliqué en entrée et en sortie d'`Ethernet0/0`), la sonde IP SLA, l'objet de suivi 10 et l'applet EEM. Pièges : la sonde doit partir d'`Ethernet0/0` (une source privée ne serait pas traduite, lab 4.16, ticket 9) ; `snmp-server group … v3 priv` impose le chiffrement à l'utilisateur.

## Section 7 · Sécurité

```
username admin privilege 15 algorithm-type scrypt secret Admin!Helios26
aaa new-model
aaa authentication login default local
aaa authentication login CONSOLE none
aaa authorization exec default local
ip ssh version 2
line con 0
 login authentication CONSOLE
line vty 0 4
 access-class ACL-GESTION in
 exec-timeout 10 0
 transport input ssh
ip dhcp snooping vlan 10,20                        ! SW3 et SW4
no ip dhcp snooping information option
ip dhcp snooping
interface range Ethernet0/0 - 1
 ip dhcp snooping trust
```

Pièges : créer le compte local **avant** `aaa new-model` ; générer les clés RSA (`crypto key generate rsa modulus 2048`) ; sans `no ip dhcp snooping information option`, le serveur DHCP IOS de SW1 rejette les requêtes (option 82 sans `giaddr`, lab 4.10).

## Barème

| Section | Points | Vérifié par |
|---|---|---|
| 1 | 24 | Sessions, annonces reçues par les ISP, préférence locale, traductions, route par défaut des agences, suivi HSRP |
| 2 | 20 | LDP, VPNv4, tables des CE, chemins dans les deux sens |
| 3 | 10 | RP, `(S,G)` sur BR1, réponse au `ping` |
| 4 | 12 | Voisins OSPFv3, route par défaut IPv6, `ping` IPv6 de PC1 |
| 5 | 12 | Compteurs des politiques, politiques par agence |
| 6 | 12 | NTP, journaux et interruptions reçus par AUTO, flux NetFlow, applet |
| 7 | 10 | Connexion SSH depuis AUTO, refus depuis ailleurs, liaisons DHCP |
