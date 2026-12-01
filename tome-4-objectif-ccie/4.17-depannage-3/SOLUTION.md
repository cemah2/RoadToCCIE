# Solution · Lab 4.17 · Session de dépannage 3

> Pour chaque ticket : la vérification du symptôme, le chemin de diagnostic, la cause et la correction. Sorties abrégées, données à titre indicatif.

## Ticket 1 · Trou noir MPLS (12 points)

```
R3# show ip route 10.30.10.0
  Known via "bgp 65010", distance 20, metric 0
R3# traceroute 10.30.10.10
  1 172.16.1.1 1 msec
  2  *  *  *
PE1# show mpls ldp neighbor
PE1# show mpls forwarding-table vrf HELIOS 10.30.10.0
Local      Outgoing   Prefix           Bytes Label   Outgoing   Next Hop
Label      Label      or Tunnel Id     Switched      interface
-          No Label   10.30.10.0/24[V] 0             aggregate/HELIOS
PE2# show mpls interfaces
Interface              IP            Tunnel   BGP Static Operational
```

Les sessions BGP sont parfaites, mais il n'y a plus de session LDP entre PE1 et PE2 : `mpls ip` a disparu de `Ethernet0/0` de PE2. Sans LDP, PE1 n'a pas d'étiquette de transport valide vers PE2, et PE2 n'accepte pas de paquets étiquetés sur une interface sans MPLS : le trafic VPN est jeté dans les deux sens. Le siège n'utilise pas le secours DMVPN, puisque les routes MPLS sont toujours présentes : c'est un trou noir. **Correction** : `mpls ip` sur `Ethernet0/0` de PE2.

## Ticket 2 · Raccourci à sens unique (10 points)

```
BR1# show ip route nhrp
BR1#
BR2# show ip route nhrp
H     10.41.10.0/24 [250/1] via 10.200.0.11, 00:02:01, Tunnel100
BR1# show running-config interface Tunnel100 | include shortcut
BR1#
```

BR1 n'a plus `ip nhrp shortcut` : il reçoit les redirections du hub mais n'envoie pas de demande de résolution. BR2, lui, installe son raccourci. **Correction** : `ip nhrp shortcut` sur `Tunnel100` de BR1.

## Ticket 3 · QoS de Rennes (8 points)

```
R1# show dmvpn detail | include NHRP group|10.200.0.12
  NHRP group: AGENCE-1OM
R1# show policy-map multipoint Tunnel100
Interface Tunnel100 <--> 100.64.11.2
  Service-policy output: PM-AGENCE-10M
Interface Tunnel100 <--> 100.64.13.2
  Service-policy output: PM-AGENCE-10M
```

BR2 annonce le groupe NHRP `AGENCE-1OM` (la lettre O à la place du zéro) : les hubs n'ont aucune politique associée à ce nom. **Correction** : `ip nhrp group AGENCE-10M` sur `Tunnel100` de BR2 (le groupe est transmis à l'enregistrement suivant).

## Ticket 4 · Ports de frontière (12 points)

```
SW1# show spanning-tree mst configuration
Name      [HELIOS]
Revision  1     Instances configured 3
Instance  Vlans mapped
--------  ---------------------------------------
0         1-9,11-19,21-4094
1         10
2         20
SW2# show spanning-tree mst configuration digest
```

Sur SW1, l'instance 1 ne contient plus que le VLAN 10 (le VLAN 99 est passé dans l'instance 0) : son *digest* diffère, SW1 forme une région à lui seul et tous ses liens deviennent des frontières. **Correction** : `instance 1 vlan 10,99` dans `spanning-tree mst configuration` de SW1.

## Ticket 5 · Adresse en double (12 points)

```
SW1# show standby brief | include Vl10
Vl10        11  110 P Active  local           unknown         10.10.10.1
SW2# show standby brief | include Vl10
Vl10        10  100 P Active  local           unknown         10.10.10.1
%HSRP-4-DUPADDR: Duplicate address 10.10.10.1 on Vlan10, sourced by 0000.0c9f.f00b
```

SW1 utilise le groupe 11, SW2 le groupe 10 : deux groupes distincts, chacun seul et donc actif, avec la même adresse virtuelle et deux MAC virtuelles différentes (`0000.0c9f.f00a` et `…f00b`). Les postes changent de MAC de passerelle au gré des ARP. **Correction** sur SW1 : supprimer le groupe 11 et recréer le groupe 10 (`standby 10 ip 10.10.10.1`, priorité 110, `preempt`, `track 1 decrement 20`).

## Ticket 6 · Internet par ISP2 (10 points)

```
SW1# show ip route 0.0.0.0
  Known via "ospf 1", distance 110, metric 5, candidate default path, type extern 2
  * 10.10.254.9, from 10.10.255.2, via Ethernet0/1
R2# show running-config | include default-information
 default-information originate always metric 5
```

R2 annonce la route par défaut **toujours** (même sans route par défaut à lui) et avec une métrique 5, meilleure que les 10 de R1. **Correction** sur R2 : `default-information originate metric 20` (sans `always` : R2 ne l'annonce que lorsque sa propre route par défaut vient de BGP, c'est-à-dire quand R1 a disparu).

## Ticket 7 · Agences vers le siège par R2 (10 points)

```
BR1# show ip route 10.10.10.0
  Known via "eigrp 100", distance 90, type internal
  * 10.200.0.2, from 10.200.0.2, via Tunnel100
BR1# show eigrp address-family ipv4 topology 10.0.0.0/8
  10.200.0.2 (Tunnel100), from 10.200.0.2
      Composite metric is (…), route is Internal
```

Le siège est annoncé aux agences dans le résumé `10.0.0.0/8`, dont la métrique est celle du meilleur composant. Sur R2, la métrique d'amorçage de la redistribution OSPF a un délai de 10 au lieu de 1000 : ses composants, donc son résumé, deviennent meilleurs que ceux de R1. La route par défaut, redistribuée depuis BGP avec la bonne métrique, passe toujours par R1. **Correction** sur R2 : `redistribute ospf 1 metric 10000 1000 255 1 1400 route-map RM-OSPF-VERS-EIGRP`.

## Ticket 8 · Deux préfixes IPv6 (8 points)

```
PC2> show ipv6
GLOBAL SCOPE      : 2001:db8:10:20:2050:79ff:fe66:6802/64
                    2001:db8:10:21:2050:79ff:fe66:6802/64
SW2# show ipv6 interface Vlan20 | include subnet
    2001:DB8:10:21::3, subnet is 2001:DB8:10:21::/64
```

SW2 a son adresse (et donc son préfixe annoncé) dans `2001:db8:10:21::/64`, un préfixe que personne ne route vers le VLAN 20. PC2 en construit une seconde adresse ; quand il l'utilise comme source, les réponses ne reviennent pas. **Correction** sur SW2 : `no ipv6 address 2001:DB8:10:21::3/64`, `ipv6 address 2001:DB8:10:20::3/64`. PC2 garde l'adresse fautive jusqu'à expiration : relancer la configuration (`ip auto`).

## Ticket 9 · DHCP de PC2 (10 points)

```
SW4# show ip dhcp snooping statistics detail | include Untrusted
     Untrusted server messages            = 6
SW4# show ip dhcp snooping | include Et0/
  Ethernet0/1                yes        unlimited
SW4# show spanning-tree mst 2 | include Et0
Et0/0            Root FWD 2000000   128.1    P2p
Et0/1            Altn BLK 2000000   128.2    P2p
```

Le serveur DHCP (SW1) répond par l'instance 2, dont le chemin vers SW4 passe par SW2 et arrive sur `Ethernet0/0`. Ce port n'est plus de confiance : les réponses sont jetées. Ce ticket peut rester invisible tant que le ticket 4 n'est pas corrigé : avec SW1 dans sa propre région, la topologie change et les réponses peuvent arriver par `Ethernet0/1`, qui est de confiance. **Correction** : `ip dhcp snooping trust` sur `Ethernet0/0` de SW4.

## Ticket 10 · SSH vers R3 refusé (8 points)

```
R3#
%SEC-6-IPACCESSLOGNP: list ACL-GESTION denied 10.10.99.50 1 packet
R3# show ip access-lists ACL-GESTION
    10 permit 10.10.98.0, wildcard bits 0.0.0.255
```

L'ACL des VTY de R3 autorise `10.10.98.0/24` au lieu du VLAN de gestion. **Correction** : `ip access-list standard ACL-GESTION`, `no 10`, `10 permit 10.10.99.0 0.0.0.255`.

## Barème et pièges

| Ticket | Piège principal |
|---|---|
| 1 | Plan de contrôle parfait, plan de données cassé : la seule commande qui ment est `show ip bgp` |
| 2 | Asymétrie : un seul côté a le raccourci |
| 3 | Un O à la place d'un 0 |
| 4 | Une seule ligne change tout le campus |
| 5 | Deux groupes HSRP « actifs » : chacun est seul dans son groupe |
| 6 | `always` annonce une route par défaut qu'on n'a pas |
| 7 | Seul le résumé est concerné, pas la route par défaut |
| 8 | Le poste garde l'adresse fautive |
| 9 | Panne masquée par une autre (ticket 4) |
| 10 | Les journaux de l'ACL donnent la réponse |
