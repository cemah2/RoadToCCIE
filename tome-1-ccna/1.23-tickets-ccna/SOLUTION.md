# Solution · Lab 1.23 · Tickets de dépannage CCNA

> Sorties abrégées, données à titre indicatif.

Configurations corrigées : [R1](configs/solution/R1.cfg), [SW1](configs/solution/SW1.cfg), [SW2](configs/solution/SW2.cfg).

## Récapitulatif

| Ticket | Équipement | Cause | Correction |
|---|---|---|---|
| 1 | R1 | Pool DHCP du VLAN 10 : passerelle `10.1.10.1` au lieu de `.254` | `default-router 10.1.10.254` |
| 2 | SW1 | Pas de relais DHCP sur `Vlan20` | `ip helper-address 10.1.0.1` |
| 3 | R1 | `ip ospf hello-interval 5` sur `e0/0` : désaccord de minuteries avec SW1 | `no ip ospf hello-interval` |
| 4 | R1 | Le VLAN 30 n'est pas dans l'ACL de NAT | `permit 10.1.30.0 0.0.0.255` dans `NAT-SITE` |
| 5 | R1 | L'ACL `FROM-INTERNET` bloque les réponses DNS (UDP 53) | Autoriser les réponses du DNS de l'opérateur |
| 6 | SW2 | Serveur NTP `10.1.99.253` inexistant | `ntp server 10.1.99.254` |
| 7 | SW2 | Pas de passerelle par défaut | `ip default-gateway 10.1.99.254` |
| 8 | SW2 | Port de PC3 dans le VLAN 20 | `switchport access vlan 10` |

## Ticket 1 : PC1 ne joint pas SRV1

```
PC1> show ip
IP/MASK     : 10.1.10.1/24
GATEWAY     : 10.1.10.1          <- une adresse qui n'est pas celle de SW1
DNS         : 198.51.100.53
R1# show running-config | section pool VLAN10
 default-router 10.1.10.1
```

Le pool distribue une **passerelle fausse** : `10.1.10.1`, qui n'est pas exclue du pool et peut même être attribuée à un poste. Les échanges dans le VLAN 10 fonctionnent, rien ne sort du sous-réseau.

```
R1(config)# ip dhcp pool VLAN10-COMPTA
R1(dhcp-config)#  default-router 10.1.10.254
PC1> ip dhcp
PC1> ping 10.1.30.10
84 bytes from 10.1.30.10 icmp_seq=1 ttl=254 time=1.1 ms
```

Les clients qui ont déjà un bail gardent la mauvaise passerelle jusqu'à son renouvellement : en production, on force le renouvellement ou on attend la moitié de la durée du bail.

## Ticket 2 : PC2 sans adresse

```
PC2> ip dhcp
DDD
Can't find dhcp server
SW1# show ip interface Vlan20 | include Helper
  Helper address is not set
SW1# show ip interface Vlan10 | include Helper
  Helper address is 10.1.0.1
```

Le serveur DHCP (R1) est dans un autre réseau. Sans relais sur `Vlan20`, la diffusion DHCP de PC2 ne sort pas du VLAN.

```
SW1(config)# interface Vlan20
SW1(config-if)#  ip helper-address 10.1.0.1
```

> Le relais vise `10.1.0.1`, l'adresse de R1 sur le lien direct, et non sa Loopback0 : le DHCP fonctionne ainsi même si OSPF est en panne (ticket 3).

## Ticket 3 : plus d'accès à Internet

```
SW1# show ip route 0.0.0.0
% Network not in table
SW1# show ip ospf neighbor
(vide)
R1# show ip ospf interface Ethernet0/0 | include Timer
  Timer intervals configured, Hello 5, Dead 20, Wait 20, Retransmit 5
SW1# show ip ospf interface Ethernet0/0 | include Timer
  Timer intervals configured, Hello 10, Dead 40, Wait 40, Retransmit 5
R1# debug ip ospf hello
OSPF-1 HELLO Et0/0: Mismatched hello parameters from 10.1.0.2
OSPF-1 HELLO Et0/0: Dead R 20 C 40, Hello R 5 C 10
```

Les intervalles *hello* et *dead* doivent être **identiques** pour que deux routeurs deviennent voisins. Sans adjacence, SW1 ne reçoit pas la route par défaut annoncée par R1. Le trafic interne fonctionne toujours, puisque SW1 route entre ses VLAN connectés et que R1 a une route statique vers le site.

```
R1(config)# interface Ethernet0/0
R1(config-if)#  no ip ospf hello-interval
```

## Ticket 4 : SRV1 ne sort pas

```
SRV1# ping 198.51.100.1
.....
R1# show ip nat translations
Pro Inside global      Inside local       Outside local      Outside global
(aucune entrée pour 10.1.30.10)
R1# show access-lists NAT-SITE
Standard IP access list NAT-SITE
    10 permit 10.1.10.0, wildcard bits 0.0.0.255 (27 matches)
    20 permit 10.1.20.0, wildcard bits 0.0.0.255 (12 matches)
```

Les paquets de SRV1 partent vers Internet avec leur adresse privée, et la réponse ne revient jamais.

```
R1(config)# ip access-list standard NAT-SITE
R1(config-std-nacl)#  permit 10.1.30.0 0.0.0.255
```

## Ticket 5 : pas de résolution de noms

```
PC1> ping www.example.lab
Cannot resolve www.example.lab
PC1> ping 198.51.100.1
84 bytes from 198.51.100.1 ...
R1# show access-lists FROM-INTERNET
    60 deny ip any any log (14 matches)
%SEC-6-IPACCESSLOGP: list FROM-INTERNET denied udp 198.51.100.53(53) -> 203.0.113.2(1029), 1 packet
```

`established` ne concerne que **TCP** (drapeaux ACK ou RST). Les réponses DNS en **UDP** n'ont aucun état : il faut les autoriser explicitement. Le journal de l'ACL donne directement la réponse. L'ACL contenait déjà une règle équivalente pour NTP : c'est pour cela que l'heure de R1 était juste.

```
R1(config)# ip access-list extended FROM-INTERNET
R1(config-ext-nacl)#  55 permit udp host 198.51.100.53 eq domain host 203.0.113.2
```

> Une ACL d'entrée sur Internet qui autorise « les réponses » est une protection fragile : c'est le rôle d'un **pare-feu à états** (Tome 3 : FortiGate, ASA), qui suit les sessions TCP **et** UDP.

## Ticket 6 : heure fausse sur SW2

```
SW2# show ntp associations
  address         ref clock       st   when   poll reach  delay  offset   disp
 ~10.1.99.253     .INIT.          16      -     64     0  0.000   0.000 15937.
SW2# show ntp status
Clock is unsynchronized, stratum 16, no reference clock
```

L'adresse `10.1.99.253` ne répond pas (`reach 0`) : elle n'existe pas. La source prévue est SW1 dans le VLAN 99.

```
SW2(config)# no ntp server 10.1.99.253
SW2(config)# ntp server 10.1.99.254
```

La synchronisation prend quelques minutes (NTP valide plusieurs échanges avant d'adopter une source).

## Ticket 7 : SW2 injoignable depuis PC1

```
SW1# ping 10.1.99.12
!!!!!
PC1> ping 10.1.99.12
10.1.99.12 icmp_seq=1 timeout
SW2# show running-config | include default-gateway
(rien)
```

SW2 est un switch de **niveau 2** : il n'a pas de table de routage. Il répond aux équipements de son propre réseau (SW1 en `10.1.99.254`), mais ne sait pas où envoyer une réponse vers `10.1.10.x`.

```
SW2(config)# ip default-gateway 10.1.99.254
```

## Ticket 8 : PC3 dans le mauvais VLAN

```
PC3> show ip
IP/MASK     : 10.1.20.2/24
SW2# show interfaces Ethernet1/2 switchport | include Access Mode
Access Mode VLAN: 20 (RH)
```

La description indique COMPTA, mais le port est dans le VLAN 20. Le ticket n'est apparu qu'après le ticket 2 : avant, PC3 n'obtenait aucune adresse dans le VLAN 20.

```
SW2(config)# interface Ethernet1/2
SW2(config-if)#  switchport access vlan 10
PC3> ip dhcp
DDORA IP 10.1.10.2/24 GW 10.1.10.254
```

## Réponses aux questions d'entretien

1. Le poste n'a reçu **aucune réponse DHCP** et s'est attribué une adresse APIPA. Pistes : port ou VLAN du poste, relais DHCP (`ip helper-address`), joignabilité du serveur, pool épuisé, DHCP snooping.
2. Mauvais serveur DNS reçu par DHCP, serveur DNS injoignable, **filtrage du port 53** (UDP, et TCP pour les grandes réponses), nom absent ou mal écrit dans la zone, cache périmé.
3. Même **sous-réseau** et même masque, même **zone**, mêmes intervalles **hello** et **dead**, même **type d'authentification** et même clé, même **MTU** (sinon blocage en *ExStart*), même type de zone (stub…), et des router-ID différents.
4. Pour **répondre** aux équipements d'autres réseaux qui l'administrent, l'interrogent en SNMP ou reçoivent ses journaux. Sans elle, il n'est joignable que depuis son propre sous-réseau.
5. `show ip nat translations` pendant un flux, `show ip nat statistics` (compteurs *hits* et *misses*), et les compteurs de l'ACL de NAT (`show access-lists`).
6. Je **reproduis le test du symptôme** décrit par l'utilisateur et il fonctionne, je vérifie que les services voisins fonctionnent toujours, je documente la cause et la correction, et je fais **confirmer** par l'utilisateur avant de clore.
