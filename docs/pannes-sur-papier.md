# Pannes sur papier

Vingt pannes à diagnostiquer **sans lab**, à partir de sorties `show` et d'extraits de journaux : dans le train, en pause, la veille d'un examen. Chaque cas tient en dix minutes : lis le contexte et les sorties, écris **la cause** et **la commande qui corrige** avant d'ouvrir la réponse. Les sorties sont réalistes mais raccourcies (`…`) ; les adresses suivent les conventions du workbook.

Barème pour toi-même : cause exacte trouvée sans la réponse = 2 points ; cause trouvée avec une relecture = 1 ; sinon 0. En dessous de 28/40, reprends les [fiches](fiches/README.md) des domaines ratés ; pour les mêmes pannes en vrai, `tools/panne.py` les injecte dans n'importe quel lab sain.

Les cas sont groupés par couche, du plus simple au plus retors ; les derniers mélangent plusieurs causes.

---

## Couche 1 et 2

### P01 · Le poste de l'accueil n'a plus de réseau

Contexte : PC-ACCUEIL (VLAN 30) ne ping plus sa passerelle 10.10.30.1 depuis ce matin. Rien n'a changé « officiellement ».

```
SW-ACCUEIL# show interfaces status | include 0/3|0/24
Et0/3     PC-ACCUEIL         connected    30         a-full  a-100  10/100BaseTX
Et0/24    vers SW-COEUR      connected    trunk      a-full  a-1000 10/100/1000BaseTX
SW-ACCUEIL# show interfaces trunk
Port        Mode         Encapsulation  Status        Native vlan
Et0/24      on           802.1q         trunking      99
Port        Vlans allowed on trunk
Et0/24      10,20,99
Port        Vlans allowed and active in management domain
Et0/24      10,20,99
```

<details><summary>Réponse</summary>

Le VLAN 30 n'est plus autorisé sur le trunk montant (`10,20,99`) : quelqu'un a tapé `switchport trunk allowed vlan 10,20,99` (qui **remplace** la liste) au lieu de `allowed vlan add`. Correction : `interface e0/24` → `switchport trunk allowed vlan add 30`. Vérification : `show interfaces trunk` (ligne *allowed and active*) puis ping.
</details>

### P02 · Deux switches, un lien, pas de trunk

```
SW1# show interfaces e0/1 switchport | include Mode|Negotiation
Administrative Mode: dynamic auto
Operational Mode: static access
Negotiation of Trunking: On
SW2# show interfaces e0/1 switchport | include Mode|Negotiation
Administrative Mode: dynamic auto
Operational Mode: static access
Negotiation of Trunking: On
```

<details><summary>Réponse</summary>

`dynamic auto` des deux côtés : chacun attend que l'autre propose ; le lien reste en access (VLAN 1 seulement). Correction : `switchport mode trunk` + `switchport nonegotiate` des deux côtés (ou au moins `dynamic desirable` d'un côté). Vérification : `show interfaces trunk`.
</details>

### P03 · Le port tombe dès qu'on branche le nouveau switch de la salle de réunion

```
%SPANTREE-2-BLOCK_BPDUGUARD: Received BPDU on port Et0/7 with BPDU Guard enabled. Disabling port.
%PM-4-ERR_DISABLE: bpduguard error detected on Et0/7, putting Et0/7 in err-disable state
SW-ETG1# show running-config interface e0/7
interface Ethernet0/7
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
SW-ETG1# show spanning-tree summary | include BPDU Guard
Portfast Edge BPDU Guard Default      is enabled
```

<details><summary>Réponse</summary>

Le port est un port d'extrémité (PortFast + BPDU Guard global) ; le switch de la salle envoie des BPDU → err-disable, comportement **voulu**. Solution correcte : ne pas désactiver BPDU Guard mais configurer e0/7 en **port d'infrastructure** : `no spanning-tree portfast`, `switchport mode trunk` (ou access si un seul VLAN), éventuellement `spanning-tree guard root`, puis `shutdown`/`no shutdown`. Si le switch n'est pas géré par l'équipe, c'est un ticket sécurité, pas une exception.
</details>

### P04 · Les adresses MAC « sautent » et le cœur est à 95 % de CPU

```
%SW_MATM-4-MACFLAP_NOTIF: Host aabb.cc00.0500 in vlan 20 is flapping between port Po1 and port Et0/5
%SW_MATM-4-MACFLAP_NOTIF: Host aabb.cc00.0610 in vlan 20 is flapping between port Po1 and port Et0/5
SW-COEUR# show spanning-tree vlan 20 | begin Interface
Interface           Role Sts Cost      Prio.Nbr Type
Po1                 Desg FWD 3         128.65   P2p
Et0/5               Desg FWD 100       128.6    P2p Edge
Et0/6               Desg FWD 100       128.7    P2p Edge
SW-COEUR# show running-config interface e0/5
interface Ethernet0/5
 switchport access vlan 20
 switchport mode access
 spanning-tree portfast
 spanning-tree bpdufilter enable
```

<details><summary>Réponse</summary>

Boucle de couche 2 : e0/5 est un port « edge » avec **BPDU Filter** : il n'envoie ni ne traite les BPDU, donc STP ne peut pas bloquer la boucle créée derrière (un mini-switch ou un câble entre deux prises). Les MAC des postes de l'étage (apprises normalement via Po1) sont vues aussi par e0/5. Correction immédiate : `shutdown` e0/5 ; définitive : `no spanning-tree bpdufilter enable`, laisser BPDU Guard faire son travail, et trouver la boucle physique.
</details>

### P05 · L'EtherChannel ne monte que d'un côté

```
SW1# show etherchannel summary | begin Group
Group  Port-channel  Protocol    Ports
------+-------------+-----------+----------------------------------
1      Po1(SD)         LACP      Et0/0(I)    Et0/1(I)
SW2# show etherchannel summary | begin Group
1      Po1(SU)          -        Et0/0(P)    Et0/1(P)
```

<details><summary>Réponse</summary>

SW1 est en LACP (`active` ou `passive`), SW2 en mode statique `on` : SW2 agrège sans négocier (Po1 `SU`), SW1 attend des LACPDU qui ne viennent jamais et laisse ses ports **individuels** (`I`). Risque de boucle et de MAC flapping. Correction : même protocole des deux côtés, de préférence `channel-group 1 mode active` sur SW2 (après `shutdown` des membres). Vérification : `Po1(SU)` avec membres `(P)` des deux côtés, `show lacp neighbor`.
</details>

### P06 · Le serveur a une IP fixe et ne répond plus depuis l'activation de la sécurité

```
%SW_DAI-4-DHCP_SNOOPING_DENY: 1 Invalid ARPs (Res) on Et0/10, vlan 30.([aabb.cc00.3010/10.10.30.50/0000.0000.0000/0.0.0.0/10:41:03 CET Tue Dec 1 2026])
SW-ACCUEIL# show ip dhcp snooping binding | include 10.10.30.50
SW-ACCUEIL# show ip arp inspection interfaces | include 0/10|0/24
 Et0/10          Untrusted              15                 1
 Et0/24          Trusted                None               N/A
```

<details><summary>Réponse</summary>

DAI rejette les ARP de l'imprimante/serveur 10.10.30.50 parce qu'elle est en **adresse statique** : aucune entrée dans la table de snooping. Correction : `arp access-list ARP-STATIQUES` → `permit ip host 10.10.30.50 mac host aabb.cc00.3010`, puis `ip arp inspection filter ARP-STATIQUES vlan 30` (ou `ip source binding aabb.cc00.3010 vlan 30 10.10.30.50 interface e0/10`, qui sert aussi à IP Source Guard). Ne pas mettre e0/10 en `trust`.
</details>

## Couche 3 : routage

### P07 · Deux routeurs OSPF, voisins jamais FULL

```
R1# show ip ospf neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
10.255.0.2        1   EXSTART/DR      00:00:38    10.1.12.2       Ethernet0/0
R1# show ip ospf interface e0/0 | include MTU|Network Type
  Internet Address 10.1.12.1/24, Area 0, Attached via Network Statement
  Process ID 1, Router ID 10.255.0.1, Network Type BROADCAST, Cost: 10
R1# show interfaces e0/0 | include MTU
  MTU 1500 bytes, BW 10000 Kbit/sec, DLY 1000 usec,
R2# show interfaces e0/0 | include MTU
  MTU 1600 bytes, BW 10000 Kbit/sec, DLY 1000 usec,
```

<details><summary>Réponse</summary>

Bloqué en `EXSTART` = incompatibilité de **MTU** (1500 vs 1600) : les paquets DBD annoncent la MTU et le plus petit refuse. Correction : aligner les MTU (`mtu 1500` sur R2, ou 1600 des deux côtés si le lien le supporte) ; `ip ospf mtu-ignore` n'est qu'un cache-misère. Vérification : `FULL/DR` ou `FULL/BDR`.
</details>

### P08 · Voisins FULL, mais la route du LAN distant est absente

```
R1# show ip ospf neighbor
10.255.0.2        0   FULL/  -        00:00:35    10.1.12.2       Ethernet0/0
R1# show ip route ospf
O        10.255.0.2/32 [110/11] via 10.1.12.2, 00:04:10, Ethernet0/0
R1# show ip ospf database router 10.255.0.2 | include Link ID|Link Data
    (Link ID) Network/subnet number: 10.2.0.0
     (Link Data) Network Mask: 255.255.255.0
    (Link ID) Neighboring Router ID: 10.255.0.1
     (Link Data) Router Interface address: 10.1.12.2
    (Link ID) Network/subnet number: 10.255.0.2
     (Link Data) Network Mask: 255.255.255.255
R1# show running-config | section router ospf|prefix-list
router ospf 1
 router-id 10.255.0.1
 network 10.0.0.0 0.255.255.255 area 0
 distribute-list prefix PL-INTERNE in
ip prefix-list PL-INTERNE seq 5 permit 10.255.0.0/16 le 32
```

<details><summary>Réponse</summary>

La LSDB de R1 contient bien le réseau 10.2.0.0/24 (LSA de type 1 de R2, lien *stub*) : OSPF fonctionne. C'est la `distribute-list prefix PL-INTERNE in` qui empêche l'installation dans la **table de routage** de R1 : la prefix-list ne laisse passer que 10.255.0.0/16. Une `distribute-list in` en OSPF ne filtre pas les LSA (les voisins de R1 verraient la route), seulement la RIB locale. Correction : ajouter `ip prefix-list PL-INTERNE seq 10 permit 10.2.0.0/24` (ou retirer la distribute-list si elle n'a pas de raison d'être). Vérification : `show ip route ospf` → `O 10.2.0.0/24`.
</details>

### P09 · EIGRP : le voisin apparaît puis disparaît toutes les quinze secondes

```
%DUAL-5-NBRCHANGE: EIGRP-IPv4 100: Neighbor 10.1.23.3 (Ethernet0/1) is up: new adjacency
%DUAL-5-NBRCHANGE: EIGRP-IPv4 100: Neighbor 10.1.23.3 (Ethernet0/1) is down: retry limit exceeded
R2# show ip eigrp neighbors
H   Address       Interface   Hold Uptime   SRTT   RTO  Q  Seq
                                (sec)        (ms)       Cnt Num
0   10.1.23.3     Et0/1         13 00:00:04    0  5000  2  0
R2# ping 10.1.23.3 size 1500 df-bit
Success rate is 0 percent (0/5)
R2# ping 10.1.23.3
Success rate is 100 percent (5/5)
```

<details><summary>Réponse</summary>

Les Hello (multicast, petits) passent, les mises à jour (unicast, grandes, `Q Cnt` qui reste à 2, `retry limit exceeded`) ne passent pas : problème de **MTU / fragmentation** sur le chemin (un tunnel, un switch avec MTU réduite, un pare-feu qui jette les fragments). Le ping 1500 DF échoue, le ping normal réussit. Correction : rétablir la MTU de bout en bout (ou `ip mtu` cohérent sur les tunnels, `ip tcp adjust-mss` ne suffit pas pour EIGRP). Vérification : `Q Cnt` à 0, voisin stable.
</details>

### P10 · BGP : la session reste Active

```
R1# show bgp ipv4 unicast summary | begin Neighbor
Neighbor        V    AS MsgRcvd MsgSent   TblVer  InQ OutQ Up/Down  State/PfxRcd
10.255.0.2      4 65001       0       0        1    0    0 00:12:40 Active
R1# show running-config | section router bgp
router bgp 65001
 bgp router-id 10.255.0.1
 neighbor 10.255.0.2 remote-as 65001
 neighbor 10.255.0.2 update-source Loopback0
R1# ping 10.255.0.2 source Loopback0
Success rate is 100 percent (5/5)
R2# show running-config | section router bgp
router bgp 65001
 bgp router-id 10.255.0.2
 neighbor 10.255.0.1 remote-as 65001
```

<details><summary>Réponse</summary>

`update-source Loopback0` manque sur **R2** : R2 ouvre sa session TCP depuis l'adresse de son interface de sortie (10.1.12.2), que R1 ne reconnaît pas comme voisin ; et les SYN de R1 vers 10.255.0.2 reçoivent une réponse dont la source ne correspond pas à ce que R1 attend… la session oscille en `Active`. Correction : `neighbor 10.255.0.1 update-source Loopback0` sur R2. Vérification : `Established`, `State/PfxRcd` numérique.
</details>

### P11 · BGP : route reçue mais jamais choisie

```
R3# show bgp ipv4 unicast 8.8.8.0/24
BGP routing table entry for 8.8.8.0/24, version 14
Paths: (1 available, no best path)
  65100 65300
    100.64.1.1 (inaccessible) from 10.255.0.1 (10.255.0.1)
      Origin IGP, metric 0, localpref 100, valid, internal
R3# show ip route 100.64.1.1
% Network not in table
```

<details><summary>Réponse</summary>

Le prochain saut eBGP (100.64.1.1, l'opérateur) est conservé tel quel en iBGP et n'est pas routé dans l'AS : route `inaccessible`, pas de *best path*. Correction sur R1 : `neighbor 10.255.0.3 next-hop-self` (sous l'`address-family ipv4`) ou annoncer le lien 100.64.1.0/30 dans l'IGP. Puis `clear ip bgp 10.255.0.3 soft out` sur R1. Vérification : `*>` sur R3.
</details>

### P12 · Redistribution : la route prend le chemin long

```
R2# show ip route 172.16.5.0
Routing entry for 172.16.5.0/24
  Known via "ospf 1", distance 110, metric 20, type extern 2, forward metric 20
  Last update from 10.1.24.4 on Ethernet0/1, 00:00:12 ago
R2# show ip eigrp topology 172.16.5.0/24
EIGRP-IPv4 Topology Entry for AS(100)/ID(10.255.0.2) for 172.16.5.0/24
  State is Passive, Query origin flag is 1, 1 Successor(s), FD is 435200
  Descriptor Blocks:
  10.1.25.5 (Ethernet0/2), from 10.1.25.5, Send flag is 0x0
      Composite metric is (435200/409600), route is External
      External data: Originating router is 10.255.0.5, AS number 0, External protocol is Static
R2# show running-config | section router
router eigrp 100
 network 10.0.0.0
 redistribute ospf 1 metric 100000 100 255 1 1500
router ospf 1
 redistribute eigrp 100 subnets
 network 10.1.24.0 0.0.0.255 area 0
```

Contexte : R2 et R4 redistribuent tous deux EIGRP ↔ OSPF. 172.16.5.0/24 est une route statique redistribuée dans EIGRP par R5, directement raccordé à R2.

<details><summary>Réponse</summary>

Feedback de redistribution en deux points : la route est **externe** EIGRP (AD 170) chez R2 ; R4 la redistribue dans OSPF en E2 (AD 110) ; R2 la réapprend par OSPF et préfère 110 à 170 : le trafic de R2 vers R5 part vers R4, fait le tour du domaine OSPF et revient… ou boucle si R4 fait de même. Correction : étiqueter et filtrer sur R2 **et** R4 (`set tag 100` en entrant dans OSPF, `match tag 100` + `deny` en revenant vers EIGRP, et symétriquement), **et** `distance ospf external 171` sous `router ospf 1` des deux frontières pour qu'une externe EIGRP native gagne toujours. Vérification : `show ip route 172.16.5.0` → `Known via "eigrp 100", distance 170` via 10.1.25.5.
</details>

### P13 · La route de secours ne prend jamais

```
R1# show ip route static
S*    0.0.0.0/0 [1/0] via 100.64.1.1
R1# show running-config | include ip route|ip sla|track
ip sla 1
 icmp-echo 8.8.8.8
 frequency 5
ip sla schedule 1 life forever start-time now
track 1 ip sla 1 reachability
ip route 0.0.0.0 0.0.0.0 100.64.1.1 track 1
ip route 0.0.0.0 0.0.0.0 100.64.2.1 10
R1# show track 1
Track 1
  IP SLA 1 reachability
  Reachability is Up
    5 changes, last change 00:03:12
R1# show ip sla statistics 1 | include Latest|Number
Latest RTT: 22 milliseconds
Number of successes: 184
```

Contexte : l'opérateur A est coupé depuis 10 minutes (lien up, mais plus rien derrière).

<details><summary>Réponse</summary>

La sonde répond **par l'opérateur B** : quand A est tombé, la route par défaut suivie a basculé une première fois sur la flottante via B, la sonde vers 8.8.8.8 est repartie par B, a réussi, le track est repassé Up, la route principale est revenue… et le trafic utilisateur repart dans le trou (les « 5 changes » sont ce battement). Il manque une route **forçant la sonde par A** : `ip route 8.8.8.8 255.255.255.255 100.64.1.1` (et une autre cible pour sonder B). Ajouter `delay down 10 up 30` sur le track. Vérification : track Down tant que A est coupé, `S*` via 100.64.2.1.
</details>

### P14 · HSRP : deux routeurs actifs

```
%HSRP-4-DUPADDR: Duplicate address 10.10.10.1 on Vlan10, sourced by 0000.0c07.ac0a
R1# show standby brief
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Vl10        10   110 P Active  local           unknown         10.10.10.1
R2# show standby brief
Vl10        10   100   Active  local           unknown         10.10.10.1
SW-COEUR# show interfaces trunk | include Po1
Po1         on           802.1q         trunking      99
Po1         20,30,99
```

<details><summary>Réponse</summary>

Les deux routeurs ne reçoivent pas les Hello de l'autre : le VLAN 10 n'est pas autorisé sur le trunk Po1 entre les deux cœurs (`20,30,99`). Chacun se croit seul et devient actif ; les hôtes voient la même IP virtuelle depuis deux chemins (`DUPADDR`). Correction : `switchport trunk allowed vlan add 10` sur Po1 (des deux côtés). Vérification : `Active`/`Standby` avec l'adresse de l'autre dans la colonne.
</details>

## Services, sécurité, VPN

### P15 · Plus personne n'obtient d'adresse après la mise en place du relais

```
R-SIEGE# show running-config interface vlan 10
interface Vlan10
 ip address 10.10.10.1 255.255.255.0
 ip helper-address 10.10.99.67
R-SIEGE# debug ip dhcp server packet
DHCPD: DHCPDISCOVER received from client 0100.5056.8a12.34 on interface Vlan10.
DHCPD: forwarding to 10.10.99.67 (via 10.10.10.1)
SRV-DHCP (Linux) : journal
dhcpd: DHCPDISCOVER from 00:50:56:8a:12:34 via 10.10.10.1: network 10.10.10.0/24: no free leases
```

<details><summary>Réponse</summary>

Le relais fonctionne (le serveur reçoit via *giaddr* 10.10.10.1) ; c'est le **serveur** qui n'a pas de bail libre pour 10.10.10.0/24 : étendue absente, trop petite, ou plage entièrement réservée/épuisée (postes clonés avec le même identifiant de client ?). Correction côté serveur : déclarer/élargir la plage du sous-réseau 10.10.10.0/24 ; vérifier les baux actifs. Rien à faire sur le routeur.
</details>

### P16 · NAT : un seul utilisateur à la fois sur Internet

```
R1# show ip nat translations
Pro Inside global      Inside local       Outside local      Outside global
--- 203.0.113.2        10.10.10.5         ---                ---
R1# show ip nat statistics | include Dynamic|pool|overload
Dynamic mappings:
-- Inside Source
[Id: 1] access-list ACL-NAT pool POOL-PUB refcount 1
 pool POOL-PUB: id 1, netmask 255.255.255.252
        start 203.0.113.2 end 203.0.113.2
        type generic, total addresses 1, allocated 1 (100%), misses 318
```

<details><summary>Réponse</summary>

NAT dynamique **sans `overload`** sur un pool d'une seule adresse : le premier hôte prend l'adresse, les 318 autres tentatives échouent (`misses`). Correction : `no ip nat inside source list ACL-NAT pool POOL-PUB` (après `clear ip nat translation *`) puis `ip nat inside source list ACL-NAT pool POOL-PUB overload` (ou `interface e0/1 overload`). Vérification : traductions `tcp 203.0.113.2:xxxx` multiples.
</details>

### P17 · L'ACL coupe aussi OSPF

```
%OSPF-5-ADJCHG: Process 1, Nbr 10.255.0.2 on Ethernet0/0 from FULL to DOWN, Neighbor Down: Dead timer expired
R1# show ip interface e0/0 | include access list
  Inbound  access list is ACL-WAN-ENTREE
R1# show access-lists ACL-WAN-ENTREE
Extended IP access list ACL-WAN-ENTREE
    10 permit tcp any host 10.10.30.10 eq 443 (1204 matches)
    20 permit icmp any any echo-reply (16 matches)
    30 deny ip any any log (2219 matches)
```

<details><summary>Réponse</summary>

Le `deny ip any any` implicite/explicite bloque les Hello OSPF entrants (protocole 89 vers 224.0.0.5) : l'adjacence tombe au bout du Dead timer. Correction : insérer avant la ligne 30 : `5 permit ospf any any` (et selon le lien : `permit udp any any eq bfd`, HSRP, le management). Vérification : `show ip ospf neighbor` FULL, compteur de la ligne 5 qui monte toutes les 10 s.
</details>

### P18 · Le tunnel IPsec monte, le trafic ne passe que dans un sens

```
R-SIEGE# show crypto ipsec sa | include ident|pkts
   local  ident (addr/mask/prot/port): (10.10.0.0/255.255.0.0/0/0)
   remote ident (addr/mask/prot/port): (10.20.0.0/255.255.0.0/0/0)
    #pkts encaps: 2210, #pkts encrypt: 2210, #pkts digest: 2210
    #pkts decaps: 0, #pkts decrypt: 0, #pkts verify: 0
R-ANNEXE# show crypto ipsec sa | include ident|pkts
   local  ident (addr/mask/prot/port): (10.20.0.0/255.255.0.0/0/0)
   remote ident (addr/mask/prot/port): (10.10.0.0/255.255.0.0/0/0)
    #pkts encaps: 0, #pkts encrypt: 0, #pkts digest: 0
    #pkts decaps: 2210, #pkts decrypt: 2210, #pkts verify: 2210
R-ANNEXE# show ip nat translations | include 10.10.
icmp 203.0.113.9:1   10.20.1.10:1       10.10.1.10:1       10.10.1.10:1
```

<details><summary>Réponse</summary>

L'annexe reçoit et déchiffre bien (decaps 2210) mais ne renvoie rien dans le tunnel (encaps 0) : ses réponses sont **traduites par le NAT** (traduction visible vers 10.10.1.10) et ne correspondent plus à l'ACL de chiffrement. Il manque le `deny ip 10.20.0.0 0.0.255.255 10.10.0.0 0.0.255.255` en tête de l'ACL de NAT de R-ANNEXE. Correction + `clear ip nat translation *`. Vérification : encaps qui montent côté annexe, ping qui aboutit.
</details>

### P19 · DMVPN : les spokes ne se parlent que via le hub

```
SPOKE1# show dmvpn | begin Peer
 # Ent  Peer NBMA Addr Peer Tunnel Add State  UpDn Tm Attrb
 ----- --------------- --------------- ----- -------- -----
     1 203.0.113.1          10.255.0.1    UP 02:11:40     S
SPOKE1# traceroute 10.20.2.1 source 10.20.1.1
  1 10.255.0.1 12 msec
  2 10.255.0.12 18 msec
SPOKE1# show ip route 10.20.2.0
Routing entry for 10.20.2.0/24
  Known via "eigrp 100", distance 90, metric 28160000
  Last update from 10.255.0.1 on Tunnel0
SPOKE1# show running-config interface tunnel0 | include nhrp|tunnel mode
 ip nhrp authentication NETC
 ip nhrp network-id 1
 ip nhrp nhs 10.255.0.1 nbma 203.0.113.1 multicast
 tunnel mode gre multipoint
HUB# show running-config interface tunnel0 | include nhrp|split|next-hop
 ip nhrp authentication NETC
 ip nhrp map multicast dynamic
 ip nhrp network-id 1
 no ip split-horizon eigrp 100
```

<details><summary>Réponse</summary>

Topologie prévue en phase 3 (prochain saut = hub, `10.255.0.1`, résumés possibles) mais sans les commandes de phase 3 : il manque `ip nhrp redirect` sur le hub et `ip nhrp shortcut` sur les spokes. Résultat : phase 1 de fait, tout transite par le hub. (Alternative phase 2 : `no ip next-hop-self eigrp 100` sur le hub, mais plus de résumés.) Correction : les deux commandes NHRP. Vérification : après un premier ping, `show dmvpn` affiche une entrée dynamique vers SPOKE2, `traceroute` en un saut, route `H`/`%` dans `show ip route`.
</details>

### P20 · Tout est « up », les utilisateurs se plaignent de lenteur par vagues

```
SW-COEUR# show interfaces po1 | include rate|drops
  5 minute input rate 41000 bits/sec, 38 packets/sec
  5 minute output rate 39000 bits/sec, 36 packets/sec
  Total output drops: 0
R-SIEGE# show interfaces e0/1 | include rate|drops|duplex
  Half-duplex, 100Mb/s, media type is RJ45
  5 minute input rate 23000 bits/sec, 24 packets/sec
  5 minute output rate 61021000 bits/sec, 6102 packets/sec
  Total output drops: 48213
R-SIEGE# show interfaces e0/1 | include collisions|late
     812 collisions, 64 interface resets
     0 babbles, 597 late collision, 0 deferred
R-SIEGE# show processes cpu sorted | exclude 0.00
CPU utilization for five seconds: 9%/2%; one minute: 11%; five minutes: 10%
```

<details><summary>Réponse</summary>

Pas un problème de routage ni de CPU : l'interface WAN du routeur est en **half-duplex** avec des **collisions tardives** et des rejets en sortie massifs. Négociation ratée (ou forcée d'un seul côté) avec l'équipement opérateur. Correction : vérifier la configuration des deux côtés (`duplex auto`/`speed auto` des deux côtés, ou **full/100 des deux côtés**), `clear counters`, surveiller. Vérification : `Full-duplex`, plus de `late collision`, drops stables. Leçon : `show interfaces` avant tout `debug`.
</details>

---

## Après la série

- Note ton score sur 40 et les domaines ratés dans ton [journal](modeles/journal-de-lab.md).
- Pour chaque panne ratée : lis la fiche correspondante, puis reproduis-la en vrai avec `python3 tools/panne.py <lab> --type …` (les 23 transformations couvrent ces cas) et dépanne-la à la console.
- Pour aller plus loin : les [tickets CCNA](../tome-1-ccna/1.23-tickets-ccna/), [ENARSI](../tome-2-ccnp/2.41-tickets-enarsi/), les [sessions de dépannage Helios](../tome-4-objectif-ccie/4.15-depannage-1/) et les [réflexes de dépannage](../tome-1-ccna/1.25-reflexes-depannage/).
