# Solution · Lab 4.15 · Session de dépannage 1

> Pour chaque ticket : la vérification du symptôme, le chemin de diagnostic, la cause et la correction. Sorties abrégées, données à titre indicatif.

## Ticket 1 · PC1 sans adresse (8 points)

```
SW3# show interfaces status | include Et0/2
Et0/2     Vers PC1 eth0      connected    11           auto   auto unknown
SW3# show vlan brief | include ^11
11   VLAN0011                         active    Et0/2
```

Le port de PC1 est dans le VLAN 11, créé automatiquement par le commutateur au moment de l'affectation : un VLAN isolé, sans serveur DHCP. **Correction** : `switchport access vlan 10` sur `Ethernet0/2` de SW3, puis `no vlan 11`. Sur PC1 : `ip dhcp`.

## Ticket 2 · PC2 sans passerelle (8 points)

```
PC2> show ip
GATEWAY     : 10.10.20.254
SW1# show running-config | section pool VLAN20
 default-router 10.10.20.254
```

Le serveur DHCP distribue une passerelle qui n'existe pas. **Correction** sur SW1 : `ip dhcp pool VLAN20`, `default-router 10.10.20.1` ; PC2 doit renouveler son bail (`ip dhcp`), les baux existants ne changent pas d'eux-mêmes.

## Ticket 3 · Adjacence SW2–R2 (10 points)

```
SW2# show ip ospf neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
10.10.255.1       0   FULL/  -        00:00:35    10.10.254.5     Ethernet0/0
10.10.255.3       0   FULL/  -        00:00:31    10.10.254.21    Ethernet0/2
SW2# show ip ospf interface Ethernet0/1 | include auth
  Message digest authentication enabled
    No key configured, using default key id 0
R2#
%OSPF-4-NOVALIDKEY: No valid authentication send key is available on interface Ethernet0/2
```

`Ethernet0/1` de SW2 utilise MD5 sans clé, R2 HMAC-SHA-256 avec la chaîne `HELIOS-OSPF` : les paquets ne sont pas reconnus. **Correction** : `ip ospf authentication key-chain HELIOS-OSPF` sur `Ethernet0/1` de SW2.

## Ticket 4 · Détour vers le datacenter (12 points)

```
SW2# show ip ospf neighbor Ethernet0/2
10.10.255.3       0   FULL/  -        00:00:39    10.10.254.21    Ethernet0/2
R3# show ip ospf interface Ethernet0/2 | include Network Type
  Process ID 1, Router ID 10.10.255.3, Network Type BROADCAST, Cost: 10000
SW2# show ip ospf database router 10.10.255.3
    Link connected to: a Transit Network
```

L'adjacence est `FULL`, mais R3 est en `broadcast` et SW2 en `point-to-point` : le lien est décrit différemment de chaque côté, le SPF ne l'utilise pas (le piège du lab 4.01). **Correction** : `ip ospf network point-to-point` sur `Ethernet0/2` de R3.

## Ticket 5 · Agrégat à moitié (8 points)

```
SW1# show etherchannel summary
1      Po1(SU)         LACP      Et0/3(P)    Et1/0(s)
SW2# show etherchannel summary
1      Po1(SU)         LACP      Et0/3(P)
2      Po2(SD)         LACP      Et1/0(s)
```

Le second lien de SW2 est dans le groupe 2 : sa clé LACP ne correspond pas à celle de l'agrégat de SW1, qui le suspend. **Correction** sur SW2 : `no interface Port-channel2`, puis `channel-group 1 mode active` sur `Ethernet1/0` (avec la même configuration de trunk que les autres membres).

## Ticket 6 · SW4 hors de la région (10 points)

```
SW4# show spanning-tree mst configuration digest
Revision  2
SW4# show spanning-tree mst 2 | include Et0
Et0/0            Altn BLK 2000000   128.1    P2p Bound
Et0/1            Root FWD 2000000   128.2    P2p Bound
```

SW4 a la révision 2 : il forme une région à lui seul. Entre régions, seule la CIST existe ; sa racine est SW1, donc SW4 remonte par SW1 pour tous les VLAN, et l'instance 2 (racine SW2) ne s'étend plus jusqu'à lui. **Correction** : `revision 1` dans `spanning-tree mst configuration` de SW4.

## Ticket 7 · Passerelle du VLAN 20 (8 points)

```
SW2# show standby brief | include Vl20
Vl20        20   90  P Standby  10.10.20.2      local           10.10.20.1
```

SW2 a la priorité 90 pour le groupe 20, SW1 la priorité par défaut 100 : SW1 est actif. **Correction** : `standby 20 priority 110` sur `Vlan20` de SW2 (la préemption est configurée, SW2 reprend la main).

## Ticket 8 · Rennes isolée (12 points)

```
BR2# show dmvpn
   # Ent  Peer NBMA Addr Peer Tunnel Add State  UpDn Tm Attrb
       1 100.64.1.2          10.200.0.1  NHRP 00:12:40     S
R1#
%NHRP-3-PAKERROR: Receive Registration Request packet with error - Authentication failure(3)
```

Le tunnel IPsec monte (IKEv2 fonctionne), mais l'enregistrement NHRP est refusé : la chaîne d'authentification NHRP de BR2 (`Helios25`) diffère de celle des hubs. **Correction** : `ip nhrp authentication Helios26` sur `Tunnel100` de BR2.

## Ticket 9 · LAN de Nice invisible (12 points)

```
R1# show ip route 10.41.10.0
% Subnet not in table
BR1# show eigrp protocols | include Stub
  Stub, receive-only
```

BR1 est en *stub* `receive-only` : il reçoit tout mais n'annonce rien. Nice joint le siège (par le résumé reçu), le siège ne connaît pas Nice. **Correction** : `eigrp stub connected summary` dans la famille d'adresses EIGRP de BR1.

## Ticket 10 · Agences par R2 (12 points)

```
SW1# show ip route 10.41.10.0
  Known via "ospf 1", distance 110, metric 50, type extern 2
  * 10.10.254.9, from 10.10.255.2, via Ethernet0/1
```

R2 redistribue EIGRP dans OSPF avec la métrique 50, R1 avec 100 : le siège préfère R2. La conception prévoit 100 pour R1 et 200 pour R2. **Correction** sur R2 : `redistribute eigrp 100 metric 200 subnets route-map RM-EIGRP-VERS-OSPF`.

## Barème et pièges

| Ticket | Piège principal |
|---|---|
| 1 | Le VLAN 11 existe, le port est `connected` : seule la table des VLAN le trahit |
| 2 | Corriger le pool ne suffit pas : il faut renouveler le bail |
| 3 | Désactiver l'authentification « marcherait », mais casse la conception |
| 4 | Adjacence `FULL` mais pas de routes : regarder la base, pas les voisins |
| 5 | Un `Port-channel2` créé automatiquement reste à supprimer |
| 6 | Seul le *digest* montre l'écart |
| 7 | Vérifier la préemption après la correction |
| 8 | IPsec monte : la panne est au-dessus (NHRP) |
| 9 | Le symptôme est unidirectionnel |
| 10 | Aucune panne de connectivité : seulement un chemin contraire à la conception |
