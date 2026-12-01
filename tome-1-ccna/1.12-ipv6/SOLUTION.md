# Solution · Lab 1.12 · IPv6 : EUI-64, SLAAC, DHCPv6 et OSPFv3

> Sorties abrégées, données à titre indicatif. Les adresses MAC (et donc les adresses EUI-64 et SLAAC) dépendent de ton lab.

Configurations finales : [R1](configs/solution/R1.cfg), [R2](configs/solution/R2.cfg), [R3](configs/solution/R3.cfg), [CLIENT2](configs/solution/CLIENT2.cfg), [CLIENT3](configs/solution/CLIENT3.cfg).

## Partie 1 : les adresses

### Tâche 1

Avant, il manque dans `show ipv6 interface Ethernet0/0` toute la partie sur les annonces (`ND advertised reachable time…`, `Hosts use stateless autoconfig…`), ainsi que le groupe `FF02::2` (tous les routeurs) : R1 est un simple hôte.

```
R1(config)# ipv6 unicast-routing
PC1> ip auto
GLOBAL SCOPE      : 2001:db8:100:0:2050:79ff:fe66:6800/64
ROUTER LINK-LAYER : aa:bb:cc:00:01:00
```

`ipv6 unicast-routing` active le routage IPv6, l'émission des RA (toutes les 200 s environ, et en réponse aux sollicitations des postes) et l'inscription au groupe `FF02::2`.

### Tâche 2

```
R1# show interfaces Ethernet0/1 | include bia
  Hardware is AmdP2, address is aabb.cc00.0110 (bia aabb.cc00.0110)
```

Calcul : `aabb.cc` + `fffe` + `00.0110`, puis `aa` devient `a8`. Adresse attendue : **`2001:DB8:12::A8BB:CCFF:FE00:110`**.

```
R1(config)# interface Ethernet0/1
R1(config-if)#  ipv6 address 2001:DB8:12::/64 eui-64
R1(config-if)#  ipv6 address FE80::1 link-local
R1# show ipv6 interface brief Ethernet0/1
Ethernet0/1            [up/up]
    FE80::1
    2001:DB8:12:0:A8BB:CCFF:FE00:110
```

Avant `FE80::1`, l'adresse link-local automatique était `FE80::A8BB:CCFF:FE00:110` : le même identifiant EUI-64.

### Tâche 3

```
R1# show ipv6 interface Ethernet0/0
Ethernet0/0 is up, line protocol is up
  IPv6 is enabled, link-local address is FE80::1
  Global unicast address(es):
    2001:DB8:100::1, subnet is 2001:DB8:100::/64
  Joined group address(es):
    FF02::1
    FF02::2
    FF02::1:FF00:1
```

| Adresse | Type | Rôle |
|---|---|---|
| `FE80::1` | Link-local | Communication sur le lien uniquement (NDP, protocoles de routage, passerelle des postes) |
| `2001:DB8:100::1` | Globale (*global unicast*) | Adresse routable |
| `FF02::1` | Multicast « tous les nœuds » | Équivalent de la diffusion, limité au lien |
| `FF02::2` | Multicast « tous les routeurs » | Les postes y envoient leurs sollicitations de routeur (RS) |
| `FF02::1:FF00:1` | Multicast *solicited-node* | `FF02::1:FF` + les 24 derniers bits de l'adresse (`00:0001`). Commun à `FE80::1` et à `2001:DB8:100::1` |

Pour trouver l'adresse MAC d'un voisin, une *Neighbor Solicitation* est envoyée à son groupe *solicited-node* : seuls les quelques nœuds dont l'adresse finit pareil la traitent. Pour la **détection d'adresse dupliquée** (DAD), un nouveau poste envoie une NS pour sa propre adresse future vers ce groupe, avec la source `::`. Si quelqu'un répond, l'adresse est déjà prise.

### Tâche 4

```
R1# ping FE80::3
Output Interface: Ethernet0/2
Type escape sequence to abort.
!!!!!
```

Une adresse link-local n'a de sens que **sur un lien** : `FE80::3` existe sur trois liens de R3 et peut-être ailleurs. IOS demande donc l'interface de sortie (`ping FE80::3 Ethernet0/2` en une ligne).

## Partie 2 : trois façons d'adresser un poste

### Tâche 5

```
R1(config)# ipv6 dhcp pool LAN1-INFOS
R1(config-dhcpv6)#  dns-server 2001:DB8:CAFE::53
R1(config-dhcpv6)#  domain-name netcorp.lab
R1(config)# interface Ethernet0/0
R1(config-if)#  ipv6 nd other-config-flag
R1(config-if)#  ipv6 dhcp server LAN1-INFOS

R1# show ipv6 interface Ethernet0/0 | include Hosts
  Hosts use stateless autoconfig for addresses.
  Hosts use DHCP to obtain other configuration.
```

Drapeau **O**. Le pool n'a pas de préfixe d'adresses : c'est un serveur **sans état**, qui ne garde aucun bail. Un poste Windows ou Linux interrogerait ce serveur après avoir construit son adresse. VPCS ne gère pas DHCPv6 et ignore le drapeau.

### Tâche 6

```
R2(config)# ipv6 dhcp pool LAN2
R2(config-dhcpv6)#  address prefix 2001:DB8:200::/64
R2(config-dhcpv6)#  dns-server 2001:DB8:CAFE::53
R2(config-dhcpv6)#  domain-name netcorp.lab
R2(config)# interface Ethernet0/0
R2(config-if)#  ipv6 nd managed-config-flag
R2(config-if)#  ipv6 nd prefix 2001:DB8:200::/64 2592000 604800 no-autoconfig
R2(config-if)#  ipv6 dhcp server LAN2

CLIENT2(config)# interface Ethernet0/0
CLIENT2(config-if)#  ipv6 address dhcp
CLIENT2(config)# ipv6 route ::/0 Ethernet0/0 FE80::2

R2# show ipv6 dhcp binding
Client: FE80::A8BB:CCFF:FE00:500
  DUID: 00030001AABBCC000500
  Username : unassigned
  IA NA: IA ID 0x00030001, T1 43200, T2 69120
    Address: 2001:DB8:200:0:D1C3:5A2E:8F40:1A7B
            preferred lifetime 86400, valid lifetime 172800

CLIENT2# show ipv6 interface brief
Ethernet0/0            [up/up]
    FE80::A8BB:CCFF:FE00:500
    2001:DB8:200:0:D1C3:5A2E:8F40:1A7B
CLIENT2# show ipv6 dhcp interface
Ethernet0/0 is in client mode
  ...
    Address: 2001:DB8:200:0:D1C3:5A2E:8F40:1A7B/128
```

L'adresse obtenue est en **/128** : DHCPv6 ne transmet qu'une adresse, jamais la longueur du préfixe du lien. Le poste apprend que le préfixe `/64` est local grâce aux RA (option *prefix*, drapeau L). L'option `no-autoconfig` retire le drapeau A, ce qui empêche les postes de se fabriquer en plus une adresse SLAAC.

### Tâche 7

```
R3(config)# interface Ethernet0/0
R3(config-if)#  ipv6 nd managed-config-flag
R3(config-if)#  ipv6 nd prefix 2001:DB8:300::/64 2592000 604800 no-autoconfig
R3(config-if)#  ipv6 dhcp relay destination 2001:DB8:23::2

R2(config)# ipv6 dhcp pool LAN3
R2(config-dhcpv6)#  address prefix 2001:DB8:300::/64
R2(config-dhcpv6)#  dns-server 2001:DB8:CAFE::53
R2(config-dhcpv6)#  domain-name netcorp.lab
R2(config)# interface Ethernet0/2
R2(config-if)#  ipv6 dhcp server LAN3
```

R3 envoie les requêtes relayées à `2001:DB8:23::2` depuis son interface e0/1 : elles arrivent sur **R2 e0/2**, et c'est sur cette interface que le pool doit être activé. Le message relayé contient l'adresse du lien d'origine (`link-address`, ici l'adresse de R3 sur le LAN 3). Les serveurs DHCPv6 du marché s'en servent pour choisir le bon pool.

La partie 2 fonctionne sans routage dynamique : les échanges entre R3 et R2 restent sur leur lien commun.

## Partie 3 : OSPFv3

### Tâche 8

```
R1(config)# ipv6 router ospf 1
%OSPFv3-4-NORTRID: Process OSPFv3-1-IPv6 could not pick a router-id, please configure manually
R1(config-rtr)#  router-id 10.255.0.1
R1(config-rtr)#  passive-interface Ethernet0/0
R1(config)# interface range Loopback0, Ethernet0/0 - 2
R1(config-if-range)#  ipv6 ospf 1 area 0
```

Même chose sur R2 (`10.255.0.2`, passive e0/0) et R3 (`10.255.0.3`, passive e0/0). Contrairement à OSPFv2, OSPFv3 s'active **sur les interfaces** et non par des commandes `network`.

### Tâche 9

```
R2# show ipv6 ospf neighbor
Neighbor ID     Pri   State           Dead Time   Interface ID    Interface
10.255.0.3        1   FULL/BDR        00:00:36    4               Ethernet0/2
10.255.0.1        1   FULL/DR         00:00:33    3               Ethernet0/1

R1# show ipv6 route ospf
O   2001:DB8:23::/64 [110/20]
     via FE80::2, Ethernet0/1
     via FE80::3, Ethernet0/2
O   2001:DB8:200::/64 [110/20]
     via FE80::2, Ethernet0/1
O   2001:DB8:300::/64 [110/20]
     via FE80::3, Ethernet0/2
O   2001:DB8:FFFF::2/128 [110/11]
     via FE80::2, Ethernet0/1
O   2001:DB8:FFFF::3/128 [110/11]
     via FE80::3, Ethernet0/2
```

Les loopbacks sont annoncées en /128 avec un coût de 1 : 10 + 1 = 11.

Les paquets OSPFv3 sont émis depuis l'adresse **link-local** de l'interface : c'est donc cette adresse que les voisins retiennent comme prochain saut. C'est logique, puisque OSPFv3 décrit des liens et pas des préfixes, et qu'une interface peut avoir plusieurs adresses globales, voire aucune. D'où l'intérêt des link-local manuelles et lisibles (`FE80::2`).

### Tâche 10

```
PC1> ping 2001:db8:200:0:d1c3:5a2e:8f40:1a7b
2001:db8:200:0:d1c3:5a2e:8f40:1a7b icmp6_seq=1 ttl=62 time=2.1 ms
PC1> ping 2001:db8:ffff::3
2001:db8:ffff::3 icmp6_seq=1 ttl=63 time=1.4 ms

CLIENT2# traceroute 2001:DB8:300:0:6E1A:21FF:93B2:7C40
  1 2001:DB8:200::2 1 msec
  2 2001:DB8:23::3 1 msec
  3 2001:DB8:300:0:6E1A:21FF:93B2:7C40 1 msec
```

### Tâche 11

```
R1(config)# interface Ethernet0/2
R1(config-if)#  ipv6 ospf cost 100

PC1> trace 2001:db8:300:0:6e1a:21ff:93b2:7c40
 1 2001:db8:100::1
 2 2001:db8:12::2
 3 2001:db8:23::3
 4 2001:db8:300:0:6e1a:21ff:93b2:7c40
```

Chemin direct : 100 + 10 = 110. Chemin par R2 : 10 + 10 + 10 = 30. Le coût est appliqué **en sortie** de R1 : le trafic retour de CLIENT3 vers PC1 utilise toujours le lien direct, sauf si tu modifies aussi le coût côté R3 (`ipv6 ospf cost 100` sur R3 e0/2). C'est un piège classique de routage asymétrique.

### Tâche 12

`write memory` (ou `copy running-config startup-config`) sur chaque équipement modifié, puis **Export CFG** dans EVE pour qu'un Wipe te rende cet état final.

## Réponses aux questions d'entretien

1. **Globale** (`2000::/3`) : routable sur Internet. **Link-local** (`FE80::/10`) : valable sur un seul lien, présente sur toute interface IPv6, jamais routée. **Unique local** (`FC00::/7`, en pratique `FD00::/8`) : l'équivalent des adresses privées, routable en interne seulement.
2. Par les **annonces de routeur** (RA) : la passerelle est l'adresse link-local du routeur qui les émet. Ni SLAAC ni DHCPv6 ne la transmettent autrement.
3. **M** : utiliser DHCPv6 pour obtenir une adresse. **O** : utiliser DHCPv6 pour les autres paramètres (DNS, domaine).
4. La diffusion est remplacée par des **groupes multicast** ciblés. ARP est remplacé par **NDP** (ICMPv6 *Neighbor Solicitation* et *Neighbor Advertisement*) vers l'adresse *solicited-node*.
5. Les adjacences se forment sur un lien. L'adresse link-local est toujours présente et stable, même si les adresses globales changent (renumérotation).
6. **Avec état** : le serveur attribue une adresse et garde le bail (drapeau M). **Sans état** : le poste construit son adresse par SLAAC, et le serveur ne fournit que des informations comme le DNS, sans rien mémoriser (drapeau O).
