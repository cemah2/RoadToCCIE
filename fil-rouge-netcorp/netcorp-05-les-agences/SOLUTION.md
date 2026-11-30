# Solution · NetCorp 05 · Les agences

Configurations complètes : [`configs/solution/`](configs/solution/). Changent PAR-RTR1, PAR-RTR2 et PAR-CORE1 ; s'ajoutent PAR-FW1, PAR-WEB et les trois routeurs d'agence ; les autres fichiers sont identiques à NetCorp 04.

> Sorties abrégées, données à titre indicatif.

## 1. Exemple de plan d'intervention

Le principe : **rétablir la DMZ d'abord**, puisqu'elle est coupée dès le recâblage ; ensuite tout ce qui est **nouveau** (agences, tunnel) sans toucher à ce qui existe ; et en dernier la seule action qui modifie la table de routage de la production, la redistribution vers OSPF.

| Étape | Équipement | Action | Impact | Vérification |
|---|---|---|---|---|
| **Avant la fenêtre** | | | | |
| 1 | Tous | Sauvegarde et commit Git ; configuration de PAR-FW1 rédigée et relue contre la matrice | Aucun | Relecture |
| **Fenêtre : la DMZ** (coupée depuis le recâblage) | | | | |
| 2 | PAR-FW1 | Interfaces, objets, ACL, OSPF, administration, inspection d'ICMP | DMZ toujours coupée | `show interface ip brief`, `show running-config access-list` |
| 3 | PAR-CORE1 | e1/1 en `10.2.250.37/30`, `no passive-interface Ethernet1/1`, retrait de `network 192.0.2.0` | **Fin de la coupure de la DMZ** dès l'adjacence OSPF | R10, R7, `packet-tracer` |
| 4 | PAR-WEB | SSH, NTP, journaux | Aucun | R8, R9 |
| **Fenêtre : les agences** (rien d'existant n'est modifié) | | | | |
| 5 | Agences | Socle NetCorp, LAN, DHCP, sortie Internet en PAT | Aucun | R6 |
| 6 | PAR-RTR1, puis PAR-RTR2 | Profil IPsec, `Tunnel100`, EIGRP 100 avec le résumé, **sans** redistribution | Aucun : nouvelle interface, rien n'entre dans OSPF | `show interface Tunnel100` |
| 7 | Agences, une par une | Profil IPsec, `Tunnel100`, EIGRP *stub* | Aucun | R1, R2, R3 |
| 8 | PAR-RTR1, puis PAR-RTR2 | *Prefix-list*, *route-map*, `redistribute`, `summary-address` | Lyon et Paris apprennent `10.8.0.0/13` ; rien d'autre ne change | R4, `show ip route ospf` sur PAR-DIST1 |
| 9 | Agences | ACL `WAN-ENTRANT` | Aucun si l'ACL est juste | R1 et R6 refaits, compteurs de l'ACL |
| **Après** | | | | |
| 10 | Tous | Tests de panne (R11), non-régression (R12), sauvegarde, commit | Coupures provoquées | Procès-verbal |

**Retour arrière** : étapes 2 à 4, si PAR-FW1 ne peut pas être mis en service, faire recâbler PAR-WEB sur PAR-CORE1 et recharger la configuration de NetCorp 04 de PAR-CORE1 (retour à l'état de départ) ; étapes 6 et 8, `no redistribute eigrp 100` puis `no interface Tunnel100` et `no router eigrp 100` (immédiat, sans effet sur l'existant) ; étape 9, `no ip access-group WAN-ENTRANT in`.

**Coupure estimée** : DMZ, de l'heure du recâblage à la fin de l'étape 3 (une demi-heure si la configuration du pare-feu est prête) ; Lyon et Paris, aucune.

## A. Les agences

### A1 et A2

Les routeurs d'agence reprennent le standard des routeurs de NetCorp (fichiers complets dans `configs/solution/`). Particularités :

```
ip dhcp excluded-address 10.11.20.200 10.11.20.254
ip dhcp pool BDX-VLAN20-USERS
 network 10.11.20.0 255.255.255.0
 default-router 10.11.20.254
 dns-server 198.51.100.53
 domain-name netcorp.lab
 lease 1
!
ip route 0.0.0.0 0.0.0.0 203.0.113.9
ip access-list standard NAT-AGENCE
 permit 10.11.20.0 0.0.0.255
ip nat inside source list NAT-AGENCE interface Ethernet0/0 overload
!
ntp source Loopback0
ntp server 10.2.255.1
logging source-interface Loopback0
```

Pas d'exemption de NAT pour le trafic vers le siège : il sort par `Tunnel100`, qui n'est pas `ip nat outside`. La route par défaut statique vers l'opérateur ne gêne pas le DMVPN : les adresses NBMA des hubs sont publiques, joignables par Internet.

### A3

```
ip access-list extended WAN-ENTRANT
 permit udp any any eq isakmp
 permit udp any any eq non500-isakmp
 permit esp any any
 permit tcp any any established
 permit udp host 198.51.100.53 eq domain any
 permit icmp any any echo-reply
 permit icmp any any unreachable
 permit icmp any any time-exceeded
 deny   ip any any log
interface Ethernet0/0
 ip access-group WAN-ENTRANT in
```

Le trafic du tunnel arrive chiffré (ESP) : l'ACL n'a pas à autoriser GRE, NHRP ou EIGRP. `established` ne laisse entrer que les segments TCP avec ACK ou RST, donc pas d'ouverture de session depuis Internet ; c'est une protection minimale, un vrai filtrage à états (ZBFW, lab 2.33) serait meilleur.

## B. Le DMVPN

### B1 et B2 : les tunnels

Hub (PAR-RTR1 ; PAR-RTR2 identique avec `.2`) :

```
crypto ikev2 keyring DMVPN-KR
 peer TOUS
  address 0.0.0.0 0.0.0.0
  pre-shared-key Dmvpn!NetCorp2026
crypto ikev2 profile DMVPN-PROF
 match identity remote address 0.0.0.0
 authentication remote pre-share
 authentication local pre-share
 keyring local DMVPN-KR
 dpd 10 3 on-demand
crypto ipsec transform-set TS-DMVPN esp-aes 256 esp-sha256-hmac
 mode transport
crypto ipsec profile DMVPN
 set transform-set TS-DMVPN
 set ikev2-profile DMVPN-PROF
!
interface Tunnel100
 bandwidth 10000
 ip address 10.0.100.1 255.255.255.0
 no ip redirects
 ip mtu 1400
 ip tcp adjust-mss 1360
 ip nhrp authentication Nc!Dmv26
 ip nhrp network-id 100
 ip nhrp holdtime 300
 ip nhrp map multicast dynamic
 ip nhrp redirect
 tunnel source Ethernet0/1
 tunnel mode gre multipoint
 tunnel protection ipsec profile DMVPN
```

Agence :

```
interface Tunnel100
 ip address 10.0.100.11 255.255.255.0
 ...
 ip nhrp nhs 10.0.100.1 nbma 203.0.113.6 multicast
 ip nhrp nhs 10.0.100.2 nbma 100.64.2.2 multicast
 ip nhrp shortcut
 tunnel source Ethernet0/0
 tunnel mode gre multipoint
 tunnel protection ipsec profile DMVPN
```

Un seul nuage, deux hubs : chaque agence s'enregistre auprès des deux NHS et reçoit le multicast (EIGRP) des deux. La clé générique (`address 0.0.0.0`) est nécessaire pour que les agences montent IPsec **entre elles** en phase 3.

```
PAR-RTR1# show dmvpn
Interface: Tunnel100, IPv4 NHRP Details
Type:Hub, NHRP Peers:3,
 # Ent  Peer NBMA Addr Peer Tunnel Add State  UpDn Tm Attrb
 ----- --------------- --------------- ----- -------- -----
     1 203.0.113.10        10.0.100.11    UP 00:12:31     D
     1 100.64.12.2         10.0.100.12    UP 00:12:02     D
     1 203.0.113.14        10.0.100.13    UP 00:11:47     D

BDX-RTR1# show dmvpn
Type:Spoke, NHRP Peers:2,
     1 203.0.113.6         10.0.100.1     UP 00:12:31     S
     1 100.64.2.2          10.0.100.2     UP 00:12:30     S
```

### B3 : EIGRP

```
PAR-RTR1
router eigrp 100
 eigrp router-id 10.2.255.1
 passive-interface default
 no passive-interface Tunnel100
 network 10.0.100.0 0.0.0.255
interface Tunnel100
 ip summary-address eigrp 100 10.0.0.0 255.0.0.0

PAR-RTR2 : idem, plus
router eigrp 100
 offset-list 0 out 1000000 Tunnel100

BDX-RTR1
router eigrp 100
 eigrp router-id 10.11.255.1
 eigrp stub connected
 passive-interface default
 no passive-interface Tunnel100
 network 10.0.100.0 0.0.0.255
 network 10.11.0.0 0.0.255.255
```

```
BDX-RTR1# show ip route eigrp
D     10.0.0.0/8 [90/...] via 10.0.100.1, 00:10:12, Tunnel100
```

- Le **résumé** `10.0.0.0/8` suffit aux agences : il couvre Lyon, Paris et les autres agences. Le hub l'annonce parce qu'une route de son EIGRP (le réseau du tunnel) en fait partie, et il installe une route `Null0` pour ce résumé : les destinations `10.x` inconnues sont détruites sur le hub au lieu de partir vers Internet.
- **Stub** : un hub ne questionne jamais une agence lors d'une reconvergence, et une agence n'annonce que ses réseaux connectés.
- **Préférence** : l'*offset-list* ajoute 1 000 000 à la métrique de tout ce que PAR-RTR2 annonce dans le tunnel. Le *delay* d'interface ne conviendrait pas : il s'ajoute aux routes que PAR-RTR2 **reçoit**, pas à celles qu'il envoie.

### B4 : vers OSPF

```
ip prefix-list PL-AGENCES seq 5 permit 10.8.0.0/13 le 32
route-map EIGRP-VERS-OSPF permit 10
 match ip address prefix-list PL-AGENCES
 set metric 20                 (30 sur PAR-RTR2)
 set tag 100
router ospf 1
 redistribute eigrp 100 subnets route-map EIGRP-VERS-OSPF
 summary-address 10.8.0.0 255.248.0.0 tag 100

LYO-RTR1# show ip route 10.8.0.0 255.248.0.0
Routing entry for 10.8.0.0/13
  Known via "ospf 1", distance 110, metric 20, type extern 2, forward metric 2
  Route tag 100
  Last update from 10.0.12.2 on Ethernet0/3
```

- Sans *route-map*, `redistribute eigrp 100` injecterait aussi le résumé `10.0.0.0/8` (une route EIGRP de la table du hub) et le réseau du tunnel.
- La redistribution est **à sens unique** (EIGRP vers OSPF) : aucune boucle possible. L'étiquette 100 servira si un jour OSPF est redistribué dans EIGRP (NetCorp 07).
- Les cœurs de Lyon (zone 1 *totally stubby*) ne voient pas ce résumé externe : ils envoient tout à LYO-RTR1 par la route par défaut, et LYO-RTR1 le connaît.

### B5 : la phase 3

```
PC-BDX> trace 10.12.20.10
 1   10.11.20.254
 2   10.0.100.1        (PAR-RTR1)
 3   10.0.100.12
 4   10.12.20.10
PC-BDX> trace 10.12.20.10
 1   10.11.20.254
 2   10.0.100.12
 3   10.12.20.10

BDX-RTR1# show dmvpn detail
...
     1 100.64.12.2         10.0.100.12    UP 00:00:41   DT1
                           10.12.20.0/24
BDX-RTR1# show ip route nhrp
H     10.12.20.0/24 [250/1] via 10.0.100.12, 00:00:41, Tunnel100
```

Le premier paquet passe par PAR-RTR1, qui l'achemine et envoie une **redirection NHRP** à BDX-RTR1 ; BDX-RTR1 demande l'adresse NBMA de la destination, LIL-RTR1 répond directement, et une route NHRP plus précise (`H`) est installée : la suite du trafic va d'agence à agence, entre ISP1 et ISP2.

## C. Le pare-feu et la DMZ

### C1 : mise en service

```
PAR-CORE1
interface Ethernet1/1
 description Lien route vers PAR-FW1 Gi0/0 (outside)
 no switchport
 ip address 10.2.250.37 255.255.255.252
router ospf 1
 no passive-interface Ethernet1/1
 no network 192.0.2.0 0.0.0.63 area 0

PAR-FW1
interface GigabitEthernet0/0
 nameif outside
 security-level 0
 ip address 10.2.250.38 255.255.255.252
interface GigabitEthernet0/1
 nameif dmz
 security-level 50
 ip address 192.0.2.1 255.255.255.192
router ospf 1
 router-id 10.2.255.7
 network 10.2.250.36 255.255.255.252 area 0
 network 192.0.2.0 255.255.255.192 area 0

PAR-FW1# show ospf neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
10.2.255.2        1   FULL/BDR        0:00:34     10.2.250.37     outside
```

- Le lien garde le type OSPF **broadcast** des deux côtés : le standard NetCorp (`point-to-point` sur les liens routés) ne s'applique pas ici, car l'ASA ne le propose pas sur Ethernet sans voisin déclaré. Des types différents donneraient une adjacence qui monte, mais des routes incohérentes.
- `192.0.2.1` passe du cœur au pare-feu : PAR-WEB garde sa passerelle.
- **Asymétrie** (point d'attention de NetCorp 04) : ISP1 entre par PAR-RTR1, les réponses sortent par PAR-RTR2. Ce n'est pas un problème ici : les deux sens traversent le **même** pare-feu, placé entre le cœur et la DMZ, et non sur l'un des chemins de bordure.

### C2 et C3 : la matrice

```
access-list OUTSIDE-IN extended permit tcp any object SRV-WEB object-group WEB
access-list OUTSIDE-IN extended permit icmp any object SRV-WEB echo
access-list OUTSIDE-IN extended permit tcp object-group NC-ADMIN object SRV-WEB eq ssh
access-list OUTSIDE-IN extended deny ip any any log
access-list DMZ-IN extended permit udp object SRV-WEB object NTP-PARIS eq ntp
access-list DMZ-IN extended permit udp object SRV-WEB object SYSLOG-LYON eq syslog
access-list DMZ-IN extended permit udp object SRV-WEB object DNS-ISP1 eq domain
access-list DMZ-IN extended deny ip any object-group NC-INTERNE log
access-list DMZ-IN extended permit tcp object SRV-WEB any object-group WEB
access-list DMZ-IN extended deny ip any any log
access-group OUTSIDE-IN in interface outside
access-group DMZ-IN in interface dmz
```

- Tout arrive par `outside` : Internet, les sites et les agences. C'est l'**adresse source** qui distingue les administrateurs (`NC-ADMIN`), pas l'interface.
- Dans `DMZ-IN`, l'ordre compte : les trois exceptions vers l'interne, puis le refus de tout l'interne, puis le web vers « tout le reste », c'est-à-dire Internet.
- Pas de NAT : la DMZ est en adresses publiques (le PI de NetCorp).

```
PAR-FW1# packet-tracer input outside tcp 198.51.100.1 40000 192.0.2.10 80
...
Phase: 2  Type: ACCESS-LIST  Result: ALLOW  access-group OUTSIDE-IN in interface outside
Action: allow
PAR-FW1# packet-tracer input outside tcp 10.1.20.10 40000 192.0.2.10 22
Phase: 2  Type: ACCESS-LIST  Result: DROP   access-list OUTSIDE-IN extended deny ip any any log
Action: drop
PAR-FW1# packet-tracer input dmz udp 192.0.2.10 123 10.2.255.1 123
Action: allow
PAR-FW1# packet-tracer input dmz icmp 192.0.2.10 8 0 10.1.30.10
Phase: 2  Type: ACCESS-LIST  Result: DROP   access-list DMZ-IN extended deny ip any object-group NC-INTERNE log
```

### C4 : administration

```
aaa authentication ssh console LOCAL
ssh version 2
ssh 10.1.10.0 255.255.255.0 outside
...
logging enable
logging timestamp
logging trap informational
logging host outside 10.1.30.10
ntp server 10.2.255.1 source outside
policy-map global_policy
 class inspection_default
  inspect icmp
```

Sans `inspect icmp`, la réponse au *ping* d'Internet vers PAR-WEB serait évaluée par `DMZ-IN`, qui ne l'autorise pas.

### C5 : PAR-WEB

Compte local, SSH, `ntp server 10.2.255.1`, `logging host 10.1.30.10`, passerelle `192.0.2.1`. Fichier complet : [`PAR-WEB.cfg`](configs/solution/PAR-WEB.cfg).

## Recette : la panne (R11)

On coupe `Ethernet0/2` d'ISP1 (côté opérateur). PAR-RTR1 perd sa session BGP (BFD) donc sa route par défaut : ses paquets IPsec partent alors vers PAR-RTR2 par OSPF, sortent chez ISP2 avec la source `203.0.113.6`, et les réponses reviennent vers un lien coupé. Les voisins EIGRP de PAR-RTR1 tombent au bout du *hold time* (15 s) ; les agences suivent alors le résumé de PAR-RTR2, et l'E2 de PAR-RTR1 disparaît d'OSPF, ce qui fait passer Lyon et Paris par PAR-RTR2 (métrique 30).

## Points d'attention pour la suite

- **PAR-FW1** est un point unique de défaillance pour la DMZ : un second ASAv en failover (lab 3.02).
- **Clé IPsec commune** à toutes les agences : la perte d'un routeur d'agence oblige à la changer partout. Des certificats (lab 2.22) régleraient ce point.
- Les agences n'ont **ni IPv6 ni second accès** Internet.
- NetCorp 06 sécurise l'ensemble : AAA centralisé, 802.1X, CoPP et segmentation.
