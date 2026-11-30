# Solution · Lab 2.41 · Tickets de dépannage ENARSI

> Sorties abrégées, données à titre indicatif.

## Synthèse

| N° | Cause | Équipement | Correction | Masquait |
|---|---|---|---|---|
| 1 | Valeurs K d'EIGRP différentes | R5 | `no metric weights 0 1 1 1 0 0` | Tickets 2 et 3 |
| 2 | Redistribution d'EIGRP dans OSPF sans `subnets` | R3 | `redistribute eigrp 100 subnets` | |
| 3 | Redistribution d'OSPF dans EIGRP sans métrique d'amorçage | R3 | `redistribute ospf 1 metric 10000 100 255 1 1500` | Ticket 9 |
| 4 | La liste de préfixes en entrée refuse la route par défaut de l'opérateur | R1 | `ip prefix-list PL-ISP-IN seq 5 permit 0.0.0.0/0` | Ticket 10 |
| 5 | iBGP entre loopbacks sans source de mise à jour | R2 | `neighbor 10.255.0.1 update-source Loopback0` | |
| 6 | Zone 1 déclarée *stub* sur R4 seulement | R3 | `area 1 stub` | Ticket 7 |
| 7 | Mauvaise adresse de relais DHCP | R4 | `ip helper-address 10.255.0.2` | |
| 8 | MTU différente entre R2 et R3 | R3 | `no ip mtu 1400` | |
| 9 | Masque générique trop large dans l'ACL de l'intranet | R2 | `0.0.255.255` au lieu de `0.1.255.255` | |
| 10 | La PAT ne traduit que le siège | R1 | ACL `NAT-INTERNE` : `10.0.0.0 0.255.255.255` | |

## Ticket 1

```
R5#
%DUAL-5-NBRCHANGE: EIGRP-IPv4 100: Neighbor 10.0.35.1 (Ethernet0/0) is down: K-value mismatch
R5# show ip protocols | include K
    EIGRP metric weight K1=0, K2=1, K3=1, K4=1, K5=0
R3# show ip protocols | include K
    EIGRP metric weight K1=1, K2=0, K3=1, K4=0, K5=0
```

Deux voisins EIGRP doivent avoir les mêmes valeurs K (elles sont dans les *hello*). Ici quelqu'un a modifié les poids sur R5 (en mettant de plus K1 à 0, ce qui supprime la bande passante du calcul). Correction : `router eigrp 100` puis `no metric weights 0 1 1 1 0 0` sur R5.

## Ticket 2

```
R1# show ip route 10.5.10.0
% Network not in table
R3# show ip route eigrp
D     10.5.10.0/24 [90/409600] via 10.0.35.2, Ethernet0/3
D     10.255.0.5/32 [90/409600] via 10.0.35.2, Ethernet0/3
R3# show ip ospf database external
                Type-5 AS External Link States
(vide)
```

R3 connaît les routes d'EIGRP, mais n'en injecte aucune dans OSPF : sans le mot-clé `subnets`, `redistribute` ne prend que les réseaux **par classe** (ici `10.0.0.0/8`), qui n'existent pas en tant que tels. Correction : `redistribute eigrp 100 subnets`. (Les IOS récents ajoutent souvent `subnets` d'eux-mêmes ; sur IOL, vérifie.)

## Ticket 3

```
R5# show ip route eigrp
R5#
R5# ping 10.2.30.10
.....
```

R5 ne reçoit **aucune** route d'OSPF. Redistribuer dans EIGRP exige une **métrique d'amorçage** (bande passante, délai, fiabilité, charge, MTU) : sans elle, les routes sont considérées comme de métrique infinie et ne sont pas annoncées (sauf les routes connectées et statiques). Correction : `redistribute ospf 1 metric 10000 100 255 1 1500` (ou `default-metric` sous EIGRP).

## Ticket 4

```
R1# show ip bgp summary | begin Neighbor
Neighbor        V           AS MsgRcvd MsgSent   TblVer  InQ OutQ Up/Down  State/PfxRcd
10.255.0.2      4        65001       0       0        1    0    0 never    Active
203.0.113.1     4        65100      45      43        3    0    0 00:38:12        1
R1# show ip bgp
     Network          Next Hop            Metric LocPrf Weight Path
 *>   198.51.100.0     203.0.113.1              0             0 65100 i
R1# show ip prefix-list PL-ISP-IN
ip prefix-list PL-ISP-IN: 1 entries
   seq 10 permit 198.51.100.0/24
```

ISP envoie deux préfixes, R1 n'en accepte qu'un : la route par défaut est refusée par la liste de préfixes (règle implicite de refus à la fin). Sans route par défaut dans sa table, R1 ne l'annonce plus dans OSPF (`default-information originate` sans `always`), et plus personne n'a Internet.

```
R1(config)# ip prefix-list PL-ISP-IN seq 5 permit 0.0.0.0/0
R1# clear ip bgp 203.0.113.1 soft in
```

## Ticket 5

```
R2# show ip bgp neighbors 10.255.0.1 | include state|Last reset
  BGP state = Active
  Last reset never
R1# debug ip tcp transactions
TCP: sending RST, seq 0, ack ..., src 10.255.0.1:179, dst 10.0.12.2:58211 (no listener for connection)
```

R1 attend R2 sur l'adresse `10.255.0.2`, mais R2 se connecte depuis `10.0.12.2` (adresse de son interface de sortie) : R1 refuse cette connexion qui ne vient pas d'un voisin configuré. Correction : `neighbor 10.255.0.1 update-source Loopback0` sur R2.

## Ticket 6

```
R4# show ip ospf neighbor
R4#
R3# debug ip ospf hello
OSPF-1 HELLO Et0/2: Hello from 10.255.0.4 with mismatched Stub/Transit area option bit
```

R4 déclare la zone 1 *stub*, R3 non : le bit E des *hello* diffère, les routeurs refusent de devenir voisins. Correction : `area 1 stub` sur R3 (tous les routeurs d'une zone *stub* doivent la déclarer).

## Ticket 7

```
R2# show ip dhcp server statistics | include DISCOVER
 DHCPDISCOVER           0
R4# show running-config interface Ethernet0/1 | include helper
 ip helper-address 10.255.0.20
```

Une fois la zone 1 rétablie (ticket 6), R4 relaie bien les requêtes… vers `10.255.0.20`, une adresse qui n'existe pas. Correction : `ip helper-address 10.255.0.2`.

## Ticket 8

```
R2# show ip ospf neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
10.255.0.1        1   FULL/DR         00:00:35    10.0.12.1       Ethernet0/0
10.255.0.3        1   EXSTART/DR      00:00:38    10.0.23.2       Ethernet0/1
R3# debug ip ospf adj
OSPF-1 ADJ   Et0/1: Nbr 10.255.0.2 has larger interface MTU
```

L'échange des bases (DBD) échoue : R3 a une MTU IP de 1 400 sur ce lien et refuse les descriptions annoncées avec 1 500. Le trafic passe quand même par R1 : la panne est **latente**, elle ne se verrait qu'à la panne suivante. Correction : `no ip mtu 1400` sur R3 (aligner les MTU). `ip ospf mtu-ignore` ferait monter la contiguïté, mais en cachant un vrai problème : les gros paquets seraient perdus sur ce lien.

## Ticket 9

```
PC-B> ping 10.2.30.10 -P 6 -p 80
10.2.30.10 tcp_seq=1 timeout
R2# show access-lists ACL-SRV
Extended IP access list ACL-SRV
    10 deny tcp 10.4.0.0 0.1.255.255 host 10.2.30.10 eq www (12 matches)
    20 permit ip any any (241 matches)
```

Le masque générique `0.1.255.255` couvre `10.4.0.0` **et** `10.5.0.0` (le bit de poids faible du deuxième octet est libre). La règle des travaux bloque donc aussi l'agence B. Correction : `0.0.255.255`.

```
R2(config)# ip access-list extended ACL-SRV
R2(config-ext-nacl)#  no 10
R2(config-ext-nacl)#  10 deny tcp 10.4.0.0 0.0.255.255 host 10.2.30.10 eq www
```

## Ticket 10

```
PC-A> ping 198.51.100.1
198.51.100.1 icmp_seq=1 timeout
R1# show ip nat translations
Pro Inside global      Inside local       Outside local      Outside global
icmp 203.0.113.2:1     10.2.30.10:1       198.51.100.1:1     198.51.100.1:1
R1# show access-lists NAT-INTERNE
Standard IP access list NAT-INTERNE
    10 permit 10.2.0.0, wildcard bits 0.0.255.255 (21 matches)
```

Seul le réseau du siège (`10.2.0.0/16`) est traduit. Les paquets des agences partent vers Internet avec une adresse privée, et la réponse ne revient jamais. Correction : `permit 10.0.0.0 0.255.255.255` dans `NAT-INTERNE`.

## Ce qu'il fallait retenir

- **Masquage** : les tickets 2, 3 et 9 n'étaient visibles qu'après le ticket 1 ; le 7 qu'après le 6 ; le 10 qu'après le 4. Toujours revérifier **tous** les symptômes après chaque correction.
- **Pannes latentes** : le ticket 8 ne gênait personne… jusqu'à la panne du lien R1–R3. Les contrôles automatiques (labs 2.37 et 2.39) détectent ce genre de problème.
- **Méthode** : vérifier la couche la plus basse qui pourrait expliquer le symptôme (voisinage avant routes, routes avant services), et lire les journaux, qui donnent souvent la cause exacte (`K-value mismatch`, `mismatched Stub/Transit`, `larger interface MTU`).
