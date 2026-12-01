# Solution · NetCorp 08 · Le datacenter

Configurations complètes : [`configs/solution/`](configs/solution/), dont la [réception des journaux de PAR-SUP1](configs/solution/PAR-SUP1/). Changent les quatre Nexus et, sur le campus, les équipements de Paris (cœurs, distribution, accès, routeurs de bordure, pare-feu) ; Lyon, les agences et Grenoble sont inchangés.

> Sorties abrégées, données à titre indicatif.

## 1. La conception

| Choix | Pourquoi |
|---|---|
| Un seul préfixe `10.2.96.0/19` pour le datacenter | Il couvre VLAN 100 à 127 : de quoi grandir sans jamais retoucher le campus, qui ne voit qu'une route |
| Les trois VLAN sur les **deux** leaves | Chaque leaf est passerelle de chaque réseau : un serveur change de leaf sans changer d'adresse, et le leaf de bordure possède tous les réseaux en connecté (le résumé est toujours annoncé) |
| `loopback10` dans la VRF `PROD` | Les Nexus n'ont pas d'adresse dans le campus hors de la VRF : il leur faut une source stable pour les journaux et NTP |
| OSPF dans la VRF, en zone 0 | Les cœurs sont en zone 0 ; le leaf de bordure devient un ASBR comme un autre, sans BGP sur le campus |
| Étiquette 65020 | Inutile avec un seul leaf de bordure, indispensable dès qu'il y en aura deux : elle se pose maintenant, à froid |

## 2. Exemple de plan d'intervention

Le principe : **la fabric se construit isolée**, et le campus n'est touché qu'à la fin, par un seul ajout réversible.

| Étape | Équipement | Action | Impact | Vérification |
|---|---|---|---|---|
| 1 | Tous | Sauvegarde, commit | Aucun | - |
| 2 | Spines, leaves | Underlay, puis overlay, puis VLAN, VNI et VRF | Aucun (fabric isolée) | R1 à R3 |
| 3 | PAR-LEAF1 | *Route-maps*, OSPF `CAMPUS`, résumé, redistributions, **puis** Eth1/7 et Eth1/8 | Aucun (ports d'en face éteints) | `show run ospf` |
| 4 | PAR-CORE1, puis PAR-CORE2 | Port routé, `no passive-interface` | Une route de plus dans le campus | R4, R5 |
| 5 | PAR-RTR1 et 2 | NAT du VLAN 110, CoPP | Aucun | R7 |
| 6 | PAR-SUP1, puis Paris | rsyslog, puis journaux et SNMPv3 équipement par équipement | Aucun | R8, R9 |
| 7 | Tous | Recette, commit | - | Procès-verbal |

**Retour arrière** : `shutdown` de PAR-CORE1 e1/2 et PAR-CORE2 e1/1 ; le campus retrouve sa table d'origine, la fabric reste en place.

## A. La fabric

Mêmes principes qu'aux labs 3.09 et 3.10 ; les points propres à NetCorp :

```
PAR-LEAF1# show ip ospf neighbors
 OSPF Process ID UNDERLAY VRF default
 Neighbor ID     Pri State            Up Time  Address         Interface
 10.2.249.1        1 FULL/ -          00:42:10 10.2.248.0      Eth1/1
 10.2.249.2        1 FULL/ -          00:42:08 10.2.248.4      Eth1/2

PAR-LEAF1# show nve peers
Interface Peer-IP          State LearnType Uptime   Router-Mac
--------- ---------------  ----- --------- -------- -----------------
nve1      10.2.249.112     Up    CP        00:35:51 5200.0012.1b08

PAR-LEAF2# show l2route evpn mac-ip all
Topology ID Mac Address    Prod Host IP          Next Hop (s)
----------- -------------- ---- ---------------- ---------------
110         0050.7966.6806 BGP  10.2.110.11      10.2.249.111
110         0050.7966.6807 HMM  10.2.110.12      N/A
```

A4 : `redistribute direct route-map RM-SVI` (préfixes de `PL-DC`) dans la VRF annonce les trois réseaux et la `loopback10` de chaque leaf en routes de type 5 ; les serveurs, eux, sont annoncés en routes de type 2 (MAC et IP).

## B. Le raccordement au campus

### B1 : les deux côtés du lien

```
! PAR-LEAF1
interface Ethernet1/7
  description Vers PAR-CORE1 e1/2 (campus, VRF PROD, MTU 1500)
  no switchport
  vrf member PROD
  ip address 10.2.250.42/30
  ip ospf network point-to-point
  ip router ospf CAMPUS area 0.0.0.0
  no shutdown

! PAR-CORE1
interface Ethernet1/2
 description Lien route vers PAR-LEAF1 Eth1/7 (datacenter, VRF PROD)
 no switchport
 ip address 10.2.250.41 255.255.255.252
 ip ospf network point-to-point
 no shutdown
router ospf 1
 no passive-interface Ethernet1/2
```

Rien d'autre à changer dans OSPF sur les cœurs : `network 10.2.250.0 0.0.0.63 area 0` couvrait déjà ces adresses ; seul `passive-interface default` empêchait le voisinage.

### B2 et B3 : la redistribution

```
router ospf CAMPUS
  vrf PROD
    router-id 10.2.127.11
    summary-address 10.2.96.0/19 tag 65020
    redistribute direct route-map RM-DC-VERS-OSPF
router bgp 65020
  vrf PROD
    address-family ipv4 unicast
      advertise l2vpn evpn
      redistribute direct route-map RM-SVI
      redistribute ospf CAMPUS route-map RM-OSPF-VERS-BGP
      default-information originate
```

- Vers le campus : les réseaux **connectés** du leaf de bordure suffisent (tous les VLAN y existent), résumés en `10.2.96.0/19` avec l'étiquette 65020. Pas besoin de redistribuer BGP dans OSPF.
- Vers la fabric : `RM-OSPF-VERS-BGP` refuse l'étiquette 65020 puis tout `10.2.96.0/19`, et n'accepte que la route par défaut, `10.0.0.0/8`, la DMZ et l'ERP de Grenoble. Sur NX-OS, la route par défaut apprise par OSPF n'entre dans BGP qu'avec `default-information originate`.

```
PAR-DIST1# show ip route 10.2.96.0 255.255.224.0
Routing entry for 10.2.96.0/19
  Known via "ospf 1", distance 110, metric 20
  Tag 65020, type extern 2, forward metric 10
  * 10.2.250.17, from 10.2.127.11, via Ethernet0/0

PAR-LEAF2# show ip route vrf PROD 0.0.0.0/0
0.0.0.0/0, ubest/mbest: 1/0
    *via 10.2.249.111%default, [200/1], bgp-65020, internal, tag 65020, segid: 50020 tunnelid: 0xa02f96f encap: VXLAN
```

Sur NX-OS, une route BGP s'affiche avec l'AS d'origine comme étiquette (`tag 65020`) : c'est une coïncidence voulue avec l'étiquette OSPF choisie pour le datacenter, pas la même information.

### B4 : Internet pour les applications seulement

`permit 10.2.110.0 0.0.0.255` dans `NAT-PARIS` sur PAR-RTR1 et PAR-RTR2. Le VLAN 120 n'est pas traduit : ses paquets partent vers l'opérateur avec une adresse privée, et la réponse ne revient jamais. (Un filtrage explicite sur PAR-LEAF1 ou sur les routeurs de bordure serait plus propre ; à prévoir quand la base de données aura sa propre VRF.)

## C. Services centralisés et supervision

### C1 : les journaux

Sur chaque équipement IOS de Paris, en plus de LYO-SRV1 :

```
logging host 10.2.100.10
logging origin-id hostname
```

Sur l'ASA : `logging host outside 10.2.100.10` et `logging device-id hostname`. Sur les leaves :

```
logging server 10.2.100.10 6 use-vrf PROD
logging source-interface loopback10
```

Sur PAR-SUP1, [`30-reseau-netcorp.conf`](configs/solution/PAR-SUP1/30-reseau-netcorp.conf) : réception UDP 514 liée à un *ruleset* à part, donc rien dans `/var/log/syslog`, et un fichier par adresse source.

```
par-sup1$ ls /var/log/reseau/
10.2.127.11.log  10.2.127.12.log  10.2.250.38.log  10.2.255.1.log  10.2.255.2.log  10.2.255.3.log  ...
par-sup1$ tail -1 /var/log/reseau/10.2.255.2.log
Dec  1 10:42:17 10.2.255.2 512: PAR-CORE1: Dec  1 10:42:17.311 CET: %SYS-6-USERLOG_INFO: Message from tty0(user id: admin): Recette NC08
```

### C2 : SNMPv3

```
ip access-list standard SNMP-SUPERVISION
 permit host 10.2.100.10
 deny   any log
snmp-server view NETCORP-VUE iso included
snmp-server group SUPERVISION v3 priv read NETCORP-VUE access SNMP-SUPERVISION
snmp-server user supervision SUPERVISION v3 auth sha Snmp!NC2026 priv aes 128 Snmp!NC2026
snmp-server enable traps snmp linkdown linkup coldstart
snmp-server enable traps config
snmp-server host 10.2.100.10 version 3 priv supervision
```

L'utilisateur est stocké à part : `show snmp user`, pas `show running-config`. Sur PAR-RTR1 et PAR-RTR2, la CoPP de NetCorp 06 laisserait passer SNMP dans la classe par défaut (128 kbit/s) : il a sa place dans `COPP-GESTION`, restreint à PAR-SUP1.

```
par-sup1$ snmpwalk -v3 -l authPriv -u supervision -a SHA -A 'Snmp!NC2026' -x AES -X 'Snmp!NC2026' 10.2.255.2 sysName
SNMPv2-MIB::sysName.0 = STRING: PAR-CORE1.netcorp.lab
par-sup1$ snmpwalk -v3 -l authNoPriv -u supervision -a SHA -A 'Snmp!NC2026' 10.2.255.2 sysName
Error in packet. Reason: authorizationError (access denied to that object)
```

### C3 : l'heure des Nexus

`ntp server 10.2.255.1 use-vrf PROD` et `ntp source-interface loopback10` : la réponse de PAR-RTR1 revient vers `10.2.127.12` par le résumé, puis par la fabric.

## D. Inventaire de la supervision et réserves

| Couvert | Non couvert (réserves) |
|---|---|
| Journaux et SNMPv3 : PAR-RTR1, PAR-RTR2, PAR-CORE1, PAR-CORE2, PAR-DIST1, PAR-DIST2, PAR-ACC1, PAR-ACC2 | **Spines** : aucune adresse hors de l'underlay ; il faut un réseau de gestion (`mgmt0`) |
| Journaux : PAR-FW1, PAR-LEAF1, PAR-LEAF2 | SNMP des Nexus et de l'ASA ; Lyon, agences et Grenoble (NetCorp 10, par Ansible) |
| | **Leaf de bordure unique** : sa perte isole le datacenter |
| | Datacenter sans IPv6, Nexus sans TACACS+ (ISE) |
