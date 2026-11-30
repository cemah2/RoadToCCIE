# Solution · Lab 2.19 · IPv6 avancé : délégation de préfixe, options DHCPv6 et tunnel 6in4

> Sorties abrégées, données à titre indicatif.

## Partie 1 : la délégation de préfixe

### Tâche 1

```
R1(config)# interface Ethernet0/1
R1(config-if)#  ipv6 address autoconfig default
R1(config-if)#  ipv6 dhcp client pd NETCORP-PD

R1# show ipv6 dhcp interface Ethernet0/1
Ethernet0/1 is in client mode
  Prefix State is OPEN
  Renew will be sent in 11:59:48
  Address State is IDLE
  List of known servers:
    Reachable via address: FE80::100
    DUID: 00030001AABBCC006400
    Preference: 0
    Configuration parameters:
      IA PD: IA ID 0x00030001, T1 43200, T2 69120
        Prefix: 2001:DB8:4000::/56
                preferred lifetime 43200, valid lifetime 86400
      DNS server: 2001:DB8:CAFE::53
      Domain name: netcorp.lab

R1# show ipv6 general-prefix
IPv6 Prefix NETCORP-PD, acquired via DHCP PD
  2001:DB8:4000::/56 Valid lifetime 86393, preferred lifetime 43193
```

`autoconfig default` : R1 construit son adresse WAN par SLAAC **et** installe une route par défaut vers le routeur qui envoie les annonces. Le /56 est valable 24 h, renouvelé au bout de 12 h (T1). Le client obtient aussi le DNS et le nom de domaine.

### Tâche 2

```
ISP# show ipv6 dhcp binding
Client: FE80::A8BB:CCFF:FE00:200
  DUID: 00030001AABBCC000200
  Interface : Ethernet0/0
  IA PD: IA ID 0x00030001, T1 43200, T2 69120
    Prefix: 2001:DB8:4000::/56
ISP# show ipv6 route static
S   2001:DB8:4000::/56 [1/0]
     via FE80::A8BB:CCFF:FE00:200, Ethernet0/0
```

Le serveur DHCPv6 installe automatiquement une route statique vers l'adresse *link-local* du client pour chaque préfixe délégué. Elle disparaît à l'expiration du bail.

## Partie 2 : les LAN

### Tâche 3

```
R1(config)# interface Ethernet0/0
R1(config-if)#  ipv6 address FE80::1 link-local
R1(config-if)#  ipv6 address NETCORP-PD ::1:0:0:0:1/64
R1(config)# interface Ethernet0/2
R1(config-if)#  ipv6 address FE80::1 link-local
R1(config-if)#  ipv6 address NETCORP-PD ::2:0:0:0:1/64

R1# show ipv6 interface brief | include 2001
    2001:DB8:4000:1::1
    2001:DB8:4000:2::1
```

### Tâche 4

```
R1(config)# ipv6 dhcp pool LAN1-INFO
R1(config-dhcpv6)#  import dns-server
R1(config-dhcpv6)#  import domain-name
R1(config)# interface Ethernet0/0
R1(config-if)#  ipv6 nd other-config-flag
R1(config-if)#  ipv6 dhcp server LAN1-INFO

PC1> ip auto
GLOBAL SCOPE      : 2001:db8:4000:1:2050:79ff:fe66:6800/64
ROUTER LINK-LAYER : aa:bb:cc:00:01:00
```

Le drapeau **O** dit aux postes : « adresse par SLAAC, mais demande le reste (DNS, domaine) par DHCPv6 ». Le *pool* ne contient aucune adresse : c'est un serveur **sans état**, qui ne mémorise rien. Les options sont importées de celles reçues de l'opérateur : si l'opérateur change de DNS, les LAN suivent.

### Tâche 5

```
R1(config)# ipv6 dhcp pool LAN2-ADRESSES
R1(config-dhcpv6)#  address prefix 2001:DB8:4000:2::/64 lifetime 86400 43200
R1(config-dhcpv6)#  import dns-server
R1(config-dhcpv6)#  import domain-name
R1(config)# interface Ethernet0/2
R1(config-if)#  ipv6 nd managed-config-flag
R1(config-if)#  ipv6 nd prefix default no-autoconfig
R1(config-if)#  ipv6 dhcp server LAN2-ADRESSES

R1# show ipv6 interface Ethernet0/2 | include Hosts
  Hosts use DHCP to obtain routable addresses.
R1# show ipv6 dhcp binding
Client: FE80::A8BB:CCFF:FE00:500
  IA NA: IA ID 0x00050001, T1 43200, T2 69120
    Address: 2001:DB8:4000:2:1C3A:9B2F:4D11:7E05
```

- **M** : « demande ton adresse par DHCPv6 ».
- `no-autoconfig` retire le bit **A** des préfixes annoncés : sans lui, les postes s'autoconfigureraient **en plus** de DHCPv6 et auraient deux adresses.

La commande `address prefix` du *pool* attend un préfixe littéral : on ne peut pas y utiliser un préfixe général. C'est la seule ligne de R1 qui dépend du préfixe délégué (une limite d'IOS).

### Tâche 6

- Les adresses des **interfaces** de R1 (`NETCORP-PD ::…`) suivent automatiquement le nouveau préfixe, et les annonces de routeur aussi : les postes SLAAC du LAN 1 se renumérotent seuls (l'ancien préfixe expire selon ses durées de vie).
- La ligne `address prefix` du *pool* du LAN 2, la route statique vers le LAN 3 et le préfixe général de R3 doivent être corrigés à la main. Les règles de filtrage (ACL) qui contiendraient le préfixe aussi.

D'où l'intérêt, en entreprise, d'un préfixe **fixe** (indépendant ou assigné statiquement par l'opérateur), et la tendance des opérateurs à garder le même préfixe délégué tant que le client ne change pas (DUID stable).

## Partie 3 : le tunnel

### Tâche 7

```
R1(config)# interface Tunnel0
R1(config-if)#  ipv6 address 2001:DB8:4000:FF::1/64
R1(config-if)#  tunnel source Loopback0
R1(config-if)#  tunnel destination 10.255.0.3
R1(config-if)#  tunnel mode ipv6ip
R1(config)# ipv6 route 2001:DB8:4000:3::/64 Tunnel0 2001:DB8:4000:FF::3

R3(config)# ipv6 general-prefix NETCORP 2001:DB8:4000::/56
R3(config)# interface Ethernet0/0
R3(config-if)#  ipv6 address FE80::3 link-local
R3(config-if)#  ipv6 address NETCORP ::3:0:0:0:1/64
R3(config)# interface Tunnel0
R3(config-if)#  ipv6 address 2001:DB8:4000:FF::3/64
R3(config-if)#  tunnel source Loopback0
R3(config-if)#  tunnel destination 10.255.0.1
R3(config-if)#  tunnel mode ipv6ip
R3(config)# ipv6 route ::/0 Tunnel0 2001:DB8:4000:FF::1
```

Le préfixe général de R3 est déclaré à la main : renuméroter l'agence revient à modifier cette seule ligne.

### Tâche 8

La capture sur R2 montre des paquets IPv4 de `10.255.0.3` vers `10.255.0.1`, avec le numéro de protocole **41** (IPv6 encapsulé), qui contiennent directement les paquets IPv6. Pas d'en-tête GRE : c'est le tunnel le plus léger (20 octets de surcoût). MTU IPv6 du tunnel : 1500 − 20 = **1480 octets** (`show ipv6 interface Tunnel0`).

Pour que l'opérateur route le LAN 3, rien à faire : il fait partie du /56 délégué à R1.

### Tâche 9

| Méthode | Principe | Usage |
|---|---|---|
| Double pile | IPv4 et IPv6 côte à côte partout | La cible normale en entreprise |
| 6in4 (manuel) | IPv6 directement dans IPv4 (protocole 41) | Relier des îlots IPv6 par un réseau IPv4, ponctuellement |
| GRE | IPv6 (ou autre) dans GRE dans IPv4 | Idem, avec multicast et protocoles de routage dans le tunnel |
| 6rd | Tunnels automatiques, préfixe IPv6 dérivé de l'adresse IPv4 | Opérateurs qui déploient IPv6 sur un réseau d'accès IPv4 |
| NAT64 / DNS64 | Traduction entre IPv6 et IPv4 | Réseaux IPv6 seulement qui doivent joindre IPv4 (lab 2.18) |
| 464XLAT | Traduction locale IPv4 → IPv6 sur le poste, puis NAT64 | Réseaux mobiles IPv6 seulement |

## Réponses aux questions d'entretien

1. Un mécanisme DHCPv6 par lequel un routeur (le délégant, souvent l'opérateur) attribue un préfixe entier à un autre routeur (le demandeur, souvent la box ou le routeur client), qui le découpe pour ses réseaux.
2. M : adresse par DHCPv6. O : autres paramètres par DHCPv6. A (par préfixe) : autoconfiguration SLAAC autorisée avec ce préfixe.
3. **Sans état** : le serveur ne fournit que des options, sans attribuer ni mémoriser d'adresse. **Avec état** : le serveur attribue les adresses et tient une table des baux.
4. Parce qu'en IPv6, la passerelle est découverte par les annonces de routeur (NDP) : c'est le rôle des routeurs eux-mêmes, avec leur adresse *link-local*.
5. Un nom donné à un préfixe (appris par délégation ou déclaré à la main), qu'on réutilise dans les adresses des interfaces : on change le préfixe à un seul endroit.
6. Double pile, tunnels (6in4, GRE, 6rd, et les anciens 6to4, ISATAP, Teredo), traduction (NAT64, 464XLAT, MAP-E, MAP-T).
