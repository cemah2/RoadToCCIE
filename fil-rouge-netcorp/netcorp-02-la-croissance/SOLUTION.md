# Solution · NetCorp 02 · La croissance

Configurations complètes : [`configs/solution/`](configs/solution/) (LYO-RTR1, LYO-CORE1, LYO-CORE2, LYO-SW2, LYO-SW3, et les commandes Linux de [LYO-SRV1](configs/solution/LYO-SRV1.md)). Ce document propose un plan de migration, puis explique les choix et les pièges, exigence par exigence.

## 1. Exemple de plan de migration

Le point dur : l'adresse `.254` de chaque VLAN est portée aujourd'hui par les sous-interfaces de LYO-RTR1, et demain par HSRP sur les cœurs. **Les deux ne doivent jamais coexister** (conflit d'adresse). La coupure se situe entre l'arrêt des sous-interfaces et l'activation des SVI.

| Étape | Équipement | Action | Impact | Vérification |
|---|---|---|---|---|
| **Préparation, hors fenêtre** | | | | |
| 1 | Tous | Sauvegarde et commit Git des configurations | Aucun | Fichiers présents |
| 2 | Tous les switchs | VLAN 40 `VOIX` | Aucun | `show vlan brief` |
| 3 | LYO-CORE2 | Configuration de base (sécurité, VLAN, STP, ports inutilisés), Po3 vers CORE1 | Aucun | `show etherchannel summary` : Po3 `(SU)` |
| 4 | CORE1, CORE2 | Priorités STP cibles (B4) | Bref recalcul STP, quelques secondes au plus | `show spanning-tree root` |
| 5 | CORE2, SW2, SW3 | Trunks CORE2 ↔ accès (e0/1, e0/2 et e1/2), Root Guard | Aucun (nouveaux liens redondants) | `show interfaces trunk`, ports *Alternate* ou *Forwarding* attendus |
| 6 | CORE1, CORE2 | `ip routing`, Loopback0, SVI avec `.252`/`.253`, HSRP, relais DHCP, IPv6… **SVI en `shutdown`** | Aucun | `show running-config` |
| 7 | LYO-RTR1, CORE2 | Lien routé RTR1 e0/2 ↔ CORE2 e0/0, OSPF entre eux | Aucun | `show ip ospf neighbor` |
| **Fenêtre de maintenance** | | | | |
| 8 | LYO-RTR1 | `shutdown` des sous-interfaces `e0/0.10` à `.99` | **Début de la coupure** | - |
| 9 | CORE1, CORE2 | `no shutdown` des SVI | Retour progressif | `show standby brief` : rôles conformes |
| 10 | LYO-RTR1, CORE1 | Suppression des sous-interfaces ; e0/0 de RTR1 et de CORE1 en lien routé `10.1.0.0/30` ; OSPF ; NAT *inside* sur e0/0 et e0/2 ; pool DHCP du VLAN 40 | Le routage vers Internet revient quand OSPF est établi | `show ip route ospf` sur les cœurs : route par défaut ; ping de PC vers `198.51.100.1` |
| 11 | PC | Renouvellement DHCP | **Fin de la coupure** | Recette R1, R3, R4 |
| **Après la fenêtre** | | | | |
| 12 | SW2, SW3 | Suppression du trunk SW2 ↔ SW3 | Aucun | `show spanning-tree` |
| 13 | Tous | IPv6, OSPFv3 | Aucun (ajout) | Recette R2 |
| 14 | SW2, SW3 | DHCP snooping, renouvellement des baux, **puis** DAI ; port-security | Aucun si l'ordre est respecté | `show ip dhcp snooping binding` |
| 15 | Tous | ACL `MGMT-ACCESS` (en gardant une console ouverte) | Aucun | Recette R10 |
| 16 | Tous | Recette complète, sauvegarde, commit | - | PV |

**Retour arrière** : jusqu'à l'étape 10, il suffit de refaire `shutdown` des SVI et `no shutdown` des sous-interfaces de RTR1 (moins d'une minute). Au-delà, on recharge les configurations sauvegardées à l'étape 1 (`configure replace`, ou un rechargement à partir de la *startup-config* non modifiée).

**Coupure estimée** : 2 à 5 minutes, le temps des étapes 8 à 10. Les postes gardent leur bail. Ils mettent à jour la MAC de leur passerelle grâce à l'ARP gratuit envoyé par le routeur HSRP actif, ou au plus tard à l'expiration de leur cache ARP.

## A. Migration de l'architecture

- **A2 et A3** : sur un switch IOL, `no switchport` transforme un port en port routé. CORE1 e0/0 était un trunk vers RTR1 : il devient le lien routé `10.1.0.2/30`. Après `ip routing`, la commande `ip default-gateway` ne sert plus : on la supprime.
- **A4** : les membres de Po3 doivent avoir **exactement** les mêmes paramètres de trunk des deux côtés, sinon ils restent suspendus (`s`). Les trunks entre cœurs transportent le VLAN 30, puisque LYO-SRV1 n'est raccordé qu'à CORE1 et que CORE2 porte aussi une SVI dans ce VLAN.
- **A5** : avec deux cœurs, le lien SW2 ↔ SW3 n'apporte plus de secours. Il crée seulement des boucles supplémentaires, donc une topologie STP plus difficile à prévoir.

## B. Haute disponibilité

```
LYO-CORE1(config)# track 1 interface Ethernet0/0 line-protocol
LYO-CORE1(config)# interface Vlan10
LYO-CORE1(config-if)#  standby version 2
LYO-CORE1(config-if)#  standby 10 ip 10.1.10.254
LYO-CORE1(config-if)#  standby 10 timers 1 3
LYO-CORE1(config-if)#  standby 10 priority 110
LYO-CORE1(config-if)#  standby 10 preempt delay minimum 30
LYO-CORE1(config-if)#  standby 10 track 1 decrement 20
LYO-CORE1(config)# interface Vlan20
LYO-CORE1(config-if)#  standby version 2
LYO-CORE1(config-if)#  standby 20 ip 10.1.20.254
LYO-CORE1(config-if)#  standby 20 timers 1 3
LYO-CORE1(config-if)#  standby 20 preempt
```

```
LYO-CORE1# show standby brief
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Vl10        10   110 P Active  local           10.1.10.253     10.1.10.254
Vl20        20   100 P Standby 10.1.20.253     local           10.1.20.254
Vl30        30   110 P Active  local           10.1.30.253     10.1.30.254
Vl40        40   100 P Standby 10.1.40.253     local           10.1.40.254
Vl99        99   110 P Active  local           10.1.99.253     10.1.99.254
```

- **B4, pourquoi aligner STP et HSRP ?** Pour le VLAN 20, le routeur actif est CORE2. Si la racine était CORE1, le trafic de PC-USR1 irait de SW2 à CORE1 (par Po1), puis traverserait Po3 jusqu'à CORE2. Avec CORE2 racine, il emprunte directement le lien SW2 ↔ CORE2.
- **Root Guard et Po3** : sur SW2, pour le VLAN 20, Po1 (vers CORE1) est en *Alternate* : SW2 n'y émet pas de BPDU supérieurs, et le Root Guard de CORE1 ne se déclenche pas. Si Po3 tombe, en revanche, CORE1 recevrait les BPDU de CORE2 **par l'accès**, et son Root Guard bloquerait Po1 et Po2 pour les VLAN 20 et 40. C'est l'une des raisons pour lesquelles Po3 est un Port-channel de deux liens.

## C. Routage et services

```
LYO-CORE1(config)# router ospf 1
LYO-CORE1(config-router)#  router-id 10.1.255.2
LYO-CORE1(config-router)#  passive-interface default
LYO-CORE1(config-router)#  no passive-interface Ethernet0/0
LYO-CORE1(config-router)#  no passive-interface Vlan99
LYO-CORE1(config-router)#  network 10.1.0.0 0.0.0.7 area 0
LYO-CORE1(config-router)#  network 10.1.10.0 0.0.0.255 area 0
...
LYO-RTR1(config-router)#  default-information originate
```

- **C1, pourquoi une adjacence entre les cœurs ?** Si l'uplink de CORE1 tombe, CORE1 garde une route vers Internet par CORE2, en passant par le VLAN 99. Le suivi HSRP (B3) évite ce détour pour les postes, mais l'adjacence évite le trou noir pendant la bascule, et pour le trafic des équipements eux-mêmes.
- **C3, relais DHCP** : chaque cœur relaie, donc LYO-RTR1 reçoit chaque requête en double, avec deux `giaddr` (`.252` et `.253`). Les deux appartiennent au même réseau : le même pool répond, et le client garde la première offre. Ce fonctionnement est normal.
- **C4** : les interfaces *inside* sont désormais les liens routés e0/0 et e0/2. L'ACL `NAT-LYON` reçoit `10.1.40.0/24`. Le VLAN 99 et les liens `10.1.0.0/30` n'y figurent toujours pas.
- **C5** : chaîne NTP ISP1 (2) → LYO-RTR1 (3) → cœurs (4) → accès (5). Les switchs d'accès utilisent les adresses **réelles** des deux cœurs, pas l'adresse virtuelle.

## D. IPv6

```
LYO-RTR1(config)# ipv6 unicast-routing
LYO-RTR1(config)# ipv6 route ::/0 2001:DB8:CAFE:1::1
LYO-RTR1(config)# ipv6 router ospf 1
LYO-RTR1(config-rtr)#  router-id 10.1.255.1
LYO-RTR1(config-rtr)#  default-information originate

LYO-CORE1(config)# interface Vlan20
LYO-CORE1(config-if)#  ipv6 address FE80::2 link-local
LYO-CORE1(config-if)#  ipv6 address 2001:DB8:1:20::252/64
LYO-CORE1(config-if)#  ipv6 ospf 1 area 0
LYO-CORE1(config)# interface Vlan99
LYO-CORE1(config-if)#  ipv6 enable
LYO-CORE1(config-if)#  ipv6 ospf 1 area 0
```

- **Pas de NAT en IPv6** : le préfixe délégué est routé par l'opérateur jusqu'à LYO-RTR1. Les postes sortent avec leur propre adresse.
- **VLAN 99** : seulement des adresses link-local, juste ce qu'il faut pour l'adjacence OSPFv3 entre les cœurs.
- **Passerelle IPv6** : chaque cœur émet ses annonces de routeur (RA). Les postes connaissent donc deux routeurs par défaut, `FE80::2` et `FE80::3`, et en choisissent un. La redondance fonctionne (détection d'injoignabilité du voisin), mais elle est plus lente et moins déterministe qu'avec HSRP. C'est une réserve à noter dans le PV.

## E. Sécurité

- **E1** : l'ACL autorise le VLAN 10, le VLAN 99 (les équipements entre eux) et LYO-SRV1. Garde une console ouverte en l'appliquant.
- **E2** : `no ip dhcp snooping information option` est indispensable. Sinon, les cœurs (relais) reçoivent des requêtes avec l'option 82 et un *giaddr* nul sur une interface non fiable, et les jettent. C'est le même piège qu'au lab 1.11, côté relais cette fois. Ordre : DHCP snooping, renouvellement des baux, **puis** DAI.
- **E3** : deux adresses MAC par port, pour le poste et le téléphone IP qui sera branché derrière lui (lab 1.17).

## F. Recette : points de contrôle

| Test | Commande de diagnostic si ça échoue |
|---|---|
| R1 | `show ip dhcp binding` et `debug ip dhcp server packet` sur RTR1 ; `show ip interface Vlan10 \| include Helper` sur les cœurs ; `show ip dhcp snooping statistics` sur l'accès |
| R4 | `show ip route 0.0.0.0` sur les cœurs ; `show ip nat translations` sur RTR1 ; `show ipv6 route ::/0` |
| R6 | `show spanning-tree vlan 20` sur SW2 : le port racine doit être e1/2 (vers CORE2) |
| R8 | Pendant la bascule : `show standby brief` sur CORE1, `show spanning-tree vlan 20` sur SW2. L'arrêt d'un nœud dans EVE ne fait pas tomber l'interface d'en face : la reconvergence attend l'expiration des BPDU (6 s environ) et des *hellos* HSRP (3 s). |
| R10 | `show access-lists MGMT-ACCESS` : les compteurs augmentent-ils ? |

## Et ensuite ?

NetCorp ouvre son **siège à Paris** : un deuxième site, un campus à trois niveaux et OSPF multizone. C'est **NetCorp 03**, après le lab 2.09.
