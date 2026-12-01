# Solution · Lab 4.16 · Session de dépannage 2

> Pour chaque ticket : la vérification du symptôme, le chemin de diagnostic, la cause et la correction. Sorties abrégées, données à titre indicatif.

## Ticket 1 · Retour du datacenter par Internet (12 points)

```
DC1# show ip bgp summary
Neighbor        V    AS MsgRcvd MsgSent   TblVer  InQ OutQ Up/Down  State/PfxRcd
172.16.2.1      4 65000     120     118       12    0    0 01:40:12        0
PE2# show bgp vpnv4 unicast vrf HELIOS neighbors 172.16.2.2 advertised-routes
   Network          Next Hop            Metric LocPrf Weight Path
*>i 10.10.0.0/16    172.16.255.1             0    100      0 65010 i
DC1# debug ip bgp updates
BGP(0): 172.16.2.1 rcv UPDATE about 10.10.0.0/16 -- DENIED due to: AS-PATH contains our own AS;
```

Le siège et le datacenter utilisent le même AS (65010). PE2 transmet l'agrégat du siège avec l'AS-path `65000 65010` : DC1 voit son propre AS et rejette la route (prévention des boucles). Le retour suit alors le résumé EIGRP `10.0.0.0/8` par le DMVPN. Dans l'autre sens, PE1 a `as-override` et R3 accepte. **Correction** sur PE2 : `neighbor 172.16.2.2 as-override` dans `address-family ipv4 vrf HELIOS`. Alternative possible côté client : `allowas-in` sur DC1, mais la conception place la règle chez l'opérateur, comme sur PE1.

## Ticket 2 · Pas d'Internet pour le VLAN 20 (10 points)

```
R1# show ip nat translations | include 10.10.20
R1# show ip nat statistics | include Inside interfaces
  Inside interfaces:
    Ethernet0/1, Tunnel100
```

Le VLAN 20 a sa passerelle active sur SW2, qui envoie son trafic Internet à R1 par `Ethernet0/2` ; cette interface n'est pas déclarée `ip nat inside`, le trafic sort sans traduction avec une adresse privée, et la réponse ne revient jamais. **Correction** : `ip nat inside` sur `Ethernet0/2` de R1.

## Ticket 3 · ISP1 ne reçoit rien (10 points)

```
R1# show ip bgp neighbors 100.64.1.1 advertised-routes
Total number of prefixes 0
R1# show ip prefix-list PL-HELIOS-PI
    seq 5 permit 203.0.113.128/25
```

La liste de sortie vers ISP1 ne laisse passer que la moitié haute, que R1 n'annonce pas : rien ne sort. Le trafic vers `203.0.113.1` (la traduction de R1) revient par ISP2, R2 et l'iBGP : ça marche, mais tout le trafic entrant passe par l'opérateur de secours. **Correction** : `ip prefix-list PL-HELIOS-PI seq 5 permit 203.0.113.0/24 le 25`, puis `clear ip bgp 100.64.1.1 soft out`.

## Ticket 4 · R2 sans voisin EIGRP stable (10 points)

```
R2#
%DUAL-5-NBRCHANGE: EIGRP-IPv4 100: Neighbor 10.200.0.11 (Tunnel100) is down: retry limit exceeded
R2# show ip nhrp multicast
R2#
```

R2 n'a plus `ip nhrp map multicast dynamic` : NHRP n'associe pas les agences enregistrées à la réplication multicast. R2 entend les *hello* des agences (elles, avec `nhs … multicast`, envoient leur multicast aux hubs), mais ses propres *hello*, envoyés à `224.0.0.10`, ne partent vers personne : les agences ne le voient jamais comme voisin, ne répondent pas à ses mises à jour, et l'adjacence tombe en boucle (« retry limit exceeded »). Les agences restent joignables par R1, ce qui masque la panne. **Correction** : `ip nhrp map multicast dynamic` sur `Tunnel100` de R2 (les agences se réenregistrent au bout de quelques secondes ; `clear ip nhrp` accélère).

## Ticket 5 · Voix non prioritaire vers le MPLS (10 points)

```
R3# show policy-map interface Ethernet0/1 input
    Class-map: CM-ACL-VOIX (match-all)
      0 packets, 0 bytes
R3# show ip access-lists ACL-VOIX
    10 permit ip 10.10.21.0 0.0.0.255 any
```

L'ACL de marquage vise `10.10.21.0/24` au lieu du VLAN voix `10.10.20.0/24` : rien n'est marqué EF, la file prioritaire de `PM-MPLS-ENFANT` reste vide. **Correction** sur R3 : `ip access-list extended ACL-VOIX`, `no 10`, `10 permit ip 10.10.20.0 0.0.0.255 any`.

## Ticket 6 · Flux multicast de Nice (12 points)

```
BR1# show ip mroute 239.10.10.10
(*, 239.10.10.10), 00:05:12/00:02:48, RP 0.0.0.0, flags: SJCL
SW1# show ip pim rp mapping
Group(s) 239.1.0.0/16
  RP 10.10.255.11 (?), v2
    Info source: 10.10.255.11 (?), via bootstrap, priority 0, holdtime 150
```

SW1 n'est candidat RP que pour `239.1.0.0/16` (liste `ACL-RP-GROUPES`) : aucun RP pour `239.10.10.10`, la jonction de BR1 reste un `(*,G)` sans RP. **Correction** sur SW1 : `ip pim rp-candidate Loopback0` sans liste de groupes (ou une liste qui couvre `239.0.0.0/8`), et suppression de l'ACL inutile.

## Ticket 7 · Pas d'IPv6 vers Internet (10 points)

```
SW1# show ipv6 route ::/0
% Route not found
R1# show ipv6 route ::/0
B   ::/0 [20/0]
     via FE80::A8BB:CCFF:FE00:..., Ethernet0/0
```

R1 a la route par défaut IPv6 (BGP avec ISP1), mais ne l'annonce plus dans OSPFv3. **Correction** : `default-information originate` dans `address-family ipv6 unicast` de `router ospfv3 1` sur R1.

## Ticket 8 · Horloge de Rennes (8 points)

```
BR2# show ntp associations
  address         ref clock       st   when   poll reach  delay  offset   disp
 ~10.10.255.10    .INIT.          16      -     64     0  0.000   0.000 15937.
 ~10.10.255.20    .INIT.          16      -     64     0  0.000   0.000 15937.
```

BR2 interroge des serveurs NTP qui n'existent pas. **Correction** : `no ntp server 10.10.255.10`, `no ntp server 10.10.255.20`, `ntp server 10.10.255.1`, `ntp server 10.10.255.2`.

## Ticket 9 · Fausse alarme ISP1 (10 points)

```
R1#
%TRACK-6-STATE: 10 ip sla 1 reachability Up -> Down
%HA_EM-4-LOG: SURVEILLANCE-ISP1: ISP1 injoignable, la sortie Internet bascule sur R2
R1# show ip sla configuration 1 | include Source
Source address/interface: Loopback0
```

La sonde part de `Loopback0` (`10.10.255.1`). Le trafic émis par le routeur lui-même n'est pas traduit par la NAT (il n'entre par aucune interface `inside`) : `8.8.8.8` reçoit une source privée et sa réponse ne revient pas. La sonde échoue, le suivi tombe, l'applet EEM lance l'alarme. **Correction** : `icmp-echo 8.8.8.8 source-interface Ethernet0/0` (il faut supprimer puis recréer l'opération : `no ip sla 1`, la reconfigurer et la replanifier).

## Ticket 10 · Syslog de R3 (8 points)

```
R3# show logging | include Logging to
    Logging to 10.10.99.5  (udp port 514, audit disabled,
```

R3 envoie ses journaux à `10.10.99.5`. **Correction** : `no logging host 10.10.99.5`, `logging host 10.10.99.50`.

## Barème et pièges

| Ticket | Piège principal |
|---|---|
| 1 | Toutes les sessions sont établies : il faut lire ce qui est reçu et pourquoi c'est rejeté |
| 2 | Le VLAN 10 fonctionne : la panne dépend de la passerelle active du VLAN |
| 3 | Rien n'est coupé : le trafic entrant contourne par ISP2 |
| 4 | Masqué par le second hub |
| 5 | La QoS « marche » : les compteurs disent le contraire |
| 6 | Un RP existe… pour d'autres groupes |
| 7 | La route existe sur R1, elle n'est simplement plus annoncée |
| 8 | Deux serveurs, tous deux faux |
| 9 | Trafic du routeur lui-même et NAT |
| 10 | Une seule adresse à lire |
