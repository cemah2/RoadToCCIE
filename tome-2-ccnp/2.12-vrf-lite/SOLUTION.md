# Solution · Lab 2.12 · VRF-Lite : tables de routage séparées et fuite de routes

> Sorties abrégées, données à titre indicatif.

## Partie 1 : pourquoi des VRF ?

### Tâche 1

```
R1(config)# interface Ethernet0/1
R1(config-if)#  ip address 10.1.1.254 255.255.255.0
R1(config)# interface Ethernet0/2
R1(config-if)#  ip address 10.1.1.254 255.255.255.0
% 10.1.1.0 overlaps with Ethernet0/1
```

Une seule table de routage ne peut pas contenir deux fois le même réseau connecté : le routeur ne saurait pas par quelle interface joindre `10.1.1.10`. Il refuse.

## Partie 2 : les VRF

### Tâche 2

```
R1(config)# vrf definition ROUGE
R1(config-vrf)#  description Production NetCorp
R1(config-vrf)#  address-family ipv4
R1(config-vrf-af)#  exit-address-family
R1(config)# vrf definition BLEU
...
R1(config)# interface Ethernet0/1
R1(config-if)#  vrf forwarding ROUGE
R1(config-if)#  ip address 10.1.1.254 255.255.255.0
R1(config-if)#  no shutdown
```

Si l'adresse est configurée **avant** :

```
R1(config-if)#  vrf forwarding ROUGE
% Interface Ethernet0/1 IPv4 disabled and address(es) removed due to enabling VRF ROUGE
```

L'adresse appartenait à la table globale ; en changeant de table, l'interface perd sa configuration IP. Il faut la remettre.

### Tâche 3

```
R1(config)# interface Ethernet0/0.10
R1(config-subif)#  encapsulation dot1Q 10
R1(config-subif)#  vrf forwarding ROUGE
R1(config-subif)#  ip address 10.0.10.1 255.255.255.252
R1(config)# interface Ethernet0/0.20
R1(config-subif)#  encapsulation dot1Q 20
R1(config-subif)#  vrf forwarding BLEU
R1(config-subif)#  ip address 10.0.10.1 255.255.255.252

R1# show vrf
  Name                             Default RD            Protocols   Interfaces
  BLEU                             <not set>             ipv4        Et0/0.20
                                                                     Et0/2
  ROUGE                            <not set>             ipv4        Et0/0.10
                                                                     Et0/1
```

Un seul câble, trois tables de routage : chaque VLAN du trunk transporte une VRF. C'est le principe de VRF-Lite : la séparation est maintenue **de bout en bout** par des sous-interfaces (ou des VLAN) distinctes à chaque saut.

### Tâche 4

```
R1# ping 10.0.10.2
.....
R1# ping vrf ROUGE 10.0.10.2
!!!!!
R1# ping vrf BLEU 10.0.10.2
!!!!!
```

Sans mot-clé `vrf`, le routeur cherche dans la table **globale**, qui ne connaît pas `10.0.10.0/30`. Toutes les commandes de diagnostic existent par VRF : `ping vrf`, `traceroute vrf`, `show ip route vrf`, `show ip arp vrf`, `show ip cef vrf`.

## Partie 3 : le routage par VRF

### Tâche 5

```
R1(config)# router ospf 10 vrf ROUGE
R1(config-router)#  router-id 10.255.10.1
R1(config-router)#  network 10.0.10.0 0.0.0.3 area 0
R1(config-router)#  network 10.1.1.0 0.0.0.255 area 0
R1(config)# router ospf 20 vrf BLEU
R1(config-router)#  router-id 10.255.20.1
R1(config-router)#  network 10.0.10.0 0.0.0.3 area 0
R1(config-router)#  network 10.1.1.0 0.0.0.255 area 0

R1# show ip ospf 10 neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
10.255.10.2       0   FULL/  -        00:00:36    10.0.10.2       Ethernet0/0.10
R1# show ip route vrf ROUGE ospf
O        10.1.2.0/24 [110/20] via 10.0.10.2, Ethernet0/0.10
```

Les instructions `network` sont identiques dans les deux processus : chaque processus ne voit que les interfaces de sa VRF. L'identifiant de routeur est fixé explicitement, sinon chaque processus le choisirait parmi les adresses de sa VRF, identiques d'une VRF à l'autre.

### Tâche 6

```
R2# show ip arp vrf ROUGE 10.1.2.10
Internet  10.1.2.10        0   0050.7966.6803  ARPA   Ethernet0/1
R2# show ip arp vrf BLEU 10.1.2.10
Internet  10.1.2.10        0   0050.7966.6804  ARPA   Ethernet0/2
```

Même adresse IP, deux machines différentes. En éteignant e0/1 de R2, PC-R1 perd `10.1.2.10` et PC-B1 continue de le joindre : les deux VRF sont totalement étanches.

## Partie 4 : les services partagés

### Tâche 7

Sur R2 :

```
! De ROUGE vers SERVICES
R2(config)# ip route vrf ROUGE 10.99.0.0 255.255.255.0 Ethernet0/3 10.99.0.10
! De SERVICES vers les deux LAN de ROUGE
R2(config)# ip route vrf SERVICES 10.1.1.0 255.255.255.0 Ethernet0/0.10 10.0.10.1
R2(config)# ip route vrf SERVICES 10.1.2.0 255.255.255.0 Ethernet0/1
! Pour que R1 apprenne la route vers SERVICES
R2(config)# router ospf 10 vrf ROUGE
R2(config-router)#  redistribute static subnets

R1# show ip route vrf ROUGE | include 10.99
O E2     10.99.0.0/24 [110/20] via 10.0.10.2, Ethernet0/0.10
PC-R1> ping 10.99.0.10
84 bytes from 10.99.0.10 icmp_seq=1 ttl=62 time=1.2 ms
PC-B1> ping 10.99.0.10
*10.1.1.254 icmp_seq=1 ttl=255 time=0.4 ms (ICMP type:3, code:1, Destination host unreachable)
```

Chaque route statique désigne une **interface de sortie** d'une autre VRF : c'est ce qui fait passer le paquet d'une table à l'autre. Il faut les deux sens, sinon les réponses ne reviennent pas. La route vers le LAN local de ROUGE (`10.1.2.0/24`) désigne seulement l'interface : R2 fera une requête ARP pour chaque destination.

### Tâche 8

Dans la VRF SERVICES, il faudrait une route vers `10.1.1.0/24` par ROUGE **et** une route vers `10.1.1.0/24` par BLEU : une table ne peut contenir qu'un seul chemin pour un même préfixe (hors partage de charge). Les réponses de SRV à `10.1.1.10` ne pourraient pas distinguer PC-R1 de PC-B1. Il faut **traduire** les adresses de BLEU avant qu'elles n'entrent dans SERVICES : NAT dans les VRF (lab 2.18). La vraie bonne solution reste de renuméroter la filiale.

### Tâche 9

À chaque saut, il faut une sous-interface, une adresse et une instance de protocole de routage **par VRF** : avec 20 VRF et 50 routeurs, cela devient ingérable et sujet aux erreurs. Le relais est pris par **MPLS L3VPN** (MP-BGP transporte les routes des VRF avec des *route distinguishers* et des *route targets*, et le cœur n'a pas besoin de connaître les VRF), puis par **BGP EVPN** sur VXLAN dans les datacenters et SD-Access sur les campus (Tome 3).

## Réponses aux questions d'entretien

1. Une instance séparée de table de routage et de table CEF sur un même routeur. VRF-Lite : des VRF sans MPLS, la séparation est portée saut par saut (VLAN, sous-interfaces). MPLS L3VPN : seuls les routeurs de bordure (PE) connaissent les VRF, le cœur commute des étiquettes.
2. Parce que l'adresse appartient à une table de routage : en changeant de table, l'interface change de contexte, et IOS supprime la configuration IP pour éviter les incohérences.
3. Avec les commandes suivies du mot-clé `vrf` (`ping vrf`, `traceroute vrf`), en précisant la source si besoin, et avec `show ip route vrf`, `show ip arp vrf`, `show ip cef vrf`.
4. Par routes statiques désignant une interface d'une autre VRF, par BGP avec import et export de *route targets*, par un équipement externe (pare-feu) qui relie les VRF, ou par NAT.
5. Non, pas directement : il faut une traduction d'adresses.
6. Isoler le trafic d'administration du trafic de production : une erreur de routage dans la production ne coupe pas l'accès aux équipements, et les services d'administration ne sont pas joignables depuis les réseaux des utilisateurs.
