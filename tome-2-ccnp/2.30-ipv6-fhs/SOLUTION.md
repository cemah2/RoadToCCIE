# Solution · Lab 2.30 · IPv6 First Hop Security : RA Guard, DHCPv6 Guard et Source Guard

> Sorties abrégées, données à titre indicatif. Les adresses SLAAC dépendent des adresses MAC de ton lab.

## Partie 1 : le faux routeur

### Tâche 1

```
ROGUE(config)# interface Ethernet0/0
ROGUE(config-if)#  no shutdown

PC1# show ipv6 interface brief
Ethernet0/0            [up/up]
    FE80::A8BB:CCFF:FE00:300
    2001:DB8:1:10:A8BB:CCFF:FE00:300
    2001:DB8:BAD:1:A8BB:CCFF:FE00:300

PC1# show ipv6 routers
Router FE80::666 on Ethernet0/0, last update 0 min, metric 0
  Hops 64, Lifetime 1800 sec, AddrFlag=0, OtherFlag=0, MTU=1500
  HomeAgentFlag=0, Preference=High
  Prefix 2001:DB8:BAD:1::/64 onlink autoconfig
Router FE80::1 on Ethernet0/0, last update 0 min, metric 0
  Hops 64, Lifetime 1800 sec, AddrFlag=0, OtherFlag=0, MTU=1500
  HomeAgentFlag=0, Preference=Medium
  Prefix 2001:DB8:1:10::/64 onlink autoconfig

PC1# show ipv6 route ::/0
S   ::/0 [2/0]
     via FE80::666, Ethernet0/0
PC1# ping 2001:DB8:FFFF::1
.....
```

PC1 a pris une **adresse dans le préfixe pirate** et, selon la préférence, utilise ROGUE comme **passerelle par défaut**. ROGUE n'a pas de route vers Internet : c'est un déni de service. S'il relayait le trafic, ce serait une attaque de l'homme du milieu : toutes les communications IPv6 de PC1 passeraient par lui. Et il suffit d'**un seul** paquet RA pour toucher tous les hôtes du VLAN.

### Tâche 2

```
ipv6 nd raguard policy HOTES
 device-role host
ipv6 nd raguard policy ROUTEUR
 device-role router
!
interface Ethernet0/0
 ipv6 nd raguard attach-policy ROUTEUR
interface range Ethernet0/1 - 3
 ipv6 nd raguard attach-policy HOTES

SW1# show ipv6 nd raguard policy HOTES
RA guard policy HOTES configuration:
  Device Role: host
Policy HOTES is applied on the following targets:
Target               Type  Policy               Feature        Target range
Et0/1                PORT  HOTES                RA guard       vlan all
Et0/2                PORT  HOTES                RA guard       vlan all
Et0/3                PORT  HOTES                RA guard       vlan all

PC1(config)# interface Ethernet0/0
PC1(config-if)#  shutdown
PC1(config-if)#  no shutdown
PC1# show ipv6 routers
Router FE80::1 on Ethernet0/0, last update 0 min, metric 0
  ... Preference=Medium
```

RA Guard détruit les RA qui arrivent sur un port de rôle *host*. Mais PC1 garde ce qu'il a déjà appris : le routeur pirate jusqu'à la fin de sa durée de vie (1 800 s) et l'adresse pirate jusqu'à la fin de la sienne (30 jours par défaut). D'où la réinitialisation. En production, une attaque déjà réussie se nettoie par une RA légitime qui annonce le préfixe pirate avec une durée de vie nulle… ou en redémarrant les postes.

## Partie 2 : le faux serveur DHCPv6

### Tâche 3

```
PC2# show ipv6 dhcp interface Ethernet0/0
Ethernet0/0 is in client mode
  Address State is OPEN
  List of known servers:
    Reachable via address: FE80::666
    Preference: 255
    Configuration parameters:
      IA NA: IA ID 0x00030001, T1 3600, T2 5760
        Address: 2001:DB8:BAD:1:5C3E:1A2B:77F0:91C2/128
      DNS server: 2001:DB8:BAD:1::53
      Domain name: netcorp.lab
```

Le client DHCPv6 envoie un *Solicit* en multicast, que tous les serveurs reçoivent. Il retient la meilleure **préférence** ; avec la préférence 255, il accepte la première offre sans attendre les autres. ROGUE donne l'adresse et, surtout, le **serveur DNS** : il peut rediriger `intranet.netcorp.lab` où il veut.

### Tâche 4

```
ipv6 dhcp guard policy CLIENTS
 device-role client
ipv6 dhcp guard policy SERVEUR
 device-role server
!
interface Ethernet0/0
 ipv6 dhcp guard attach-policy SERVEUR
interface range Ethernet0/1 - 3
 ipv6 dhcp guard attach-policy CLIENTS

PC2# show ipv6 dhcp interface Ethernet0/0 | include via|DNS|Address:
    Reachable via address: FE80::1
        Address: 2001:DB8:1:10:9A2D:4C11:E8B0:7A15/128
      DNS server: 2001:DB8:1:99::53
```

Sur un port de rôle *client*, les messages de serveur (*Advertise*, *Reply*) sont détruits.

## Partie 3 : l'usurpation d'adresse

### Tâche 5

```
ROGUE(config)# interface Ethernet0/0
ROGUE(config-if)#  no ipv6 nd router-preference
ROGUE(config-if)#  ipv6 nd ra suppress all
ROGUE(config-if)#  ipv6 nd dad attempts 0
ROGUE(config-if)#  ipv6 address 2001:DB8:1:10:A8BB:CCFF:FE00:300/64
ROGUE# ping 2001:DB8:1:10::1
!!!!!

R1# show ipv6 neighbors | include 2001:DB8:1:10:A8BB
2001:DB8:1:10:A8BB:CCFF:FE00:300            0 aabb.cc00.0500  REACH Et0/0
```

R1 associe maintenant l'adresse de PC1 à la MAC de **ROGUE** : le trafic destiné à PC1 part chez ROGUE. C'est l'équivalent IPv6 de l'empoisonnement ARP. Avec DAD actif, ROGUE aurait d'abord demandé « quelqu'un utilise-t-il cette adresse ? », PC1 aurait répondu, et ROGUE aurait marqué l'adresse `DUPLICATE` sans l'utiliser.

### Tâche 6

```
device-tracking policy SUIVI
 security-level guard
 tracking enable
ipv6 source-guard policy SOURCES
!
interface range Ethernet0/1 - 3
 device-tracking attach-policy SUIVI
 ipv6 source-guard attach-policy SOURCES

SW1# show device-tracking database
Binding Table has 4 entries, 4 dynamic (limit 200000)
Codes: L - Local, S - Static, ND - Neighbor Discovery, ARP - Address Resolution Protocol, DH4 - IPv4 DHCP, DH6 - IPv6 DHCP, PKT - Other Packet, API - API created
    Network Layer Address               Link Layer Address Interface  vlan prlvl  age    state     Time left
ND  FE80::A8BB:CCFF:FE00:300             aabb.cc00.0300     Et0/1      10   0005   21s    REACHABLE 280 s
ND  2001:DB8:1:10:A8BB:CCFF:FE00:300     aabb.cc00.0300     Et0/1      10   0005   21s    REACHABLE 281 s
ND  FE80::A8BB:CCFF:FE00:400             aabb.cc00.0400     Et0/2      10   0005   18s    REACHABLE 284 s
DH6 2001:DB8:1:10:9A2D:4C11:E8B0:7A15    aabb.cc00.0400     Et0/2      10   0024   15s    REACHABLE 285 s
```

Le switch construit la table de liaisons en **écoutant** : les messages de détection des doublons (DAD) et de découverte des voisins (entrées `ND`), et les échanges DHCPv6 (entrées `DH6`, de meilleure confiance, `prlvl` plus élevé). Chaque adresse est liée à une MAC, un port et un VLAN. Le niveau *guard* ajoute l'inspection : un message ND qui revendique une adresse déjà liée à un autre port est détruit. Source Guard utilise la même table pour filtrer les paquets de données.

### Tâche 7

```
SW1#
%SISF-4-IP_THEFT: IP Theft IP=2001:DB8:1:10:A8BB:CCFF:FE00:300 VLAN=10 MAC=aabb.cc00.0500 I/F=Et0/3 New I/F over fabric
ROGUE# ping 2001:DB8:1:10::1
.....
R1# show ipv6 neighbors | include 2001:DB8:1:10:A8BB
2001:DB8:1:10:A8BB:CCFF:FE00:300            2 aabb.cc00.0300  STALE Et0/0
```

Les messages ND de ROGUE qui revendiquent l'adresse de PC1 sont détruits (vol d'adresse détecté), et ses paquets de données, dont la source n'est pas liée à son port, sont détruits par Source Guard. Le cache de R1 reste correct.

## Partie 4 : synthèse

### Tâche 8

| Menace | IPv4 (lab 1.11) | IPv6 |
|---|---|---|
| Faux serveur DHCP | DHCP Snooping (ports de confiance) | DHCPv6 Guard (rôles *client* et *server*) |
| Faux routeur | (via DHCP : couvert par DHCP Snooping) | RA Guard (rôles *host* et *router*) |
| Usurpation ARP ou ND | Dynamic ARP Inspection | Inspection ND (`device-tracking`, niveau *guard*) |
| Usurpation d'adresse source | IP Source Guard | IPv6 Source Guard |
| Table de référence | Table DHCP Snooping | Table de liaisons SISF (ND, DHCPv6, ARP, DHCP) |

### Tâche 9

Pour reconnaître une RA, le switch doit trouver l'en-tête ICMPv6 type 134. Si l'attaquant place la RA derrière une longue chaîne d'en-têtes d'extension, ou la fragmente pour que l'en-tête ICMPv6 ne soit pas dans le premier fragment, une implémentation naïve ne la voit pas (RFC 7113). Les protections : détruire les paquets dont le premier fragment ne contient pas toute la chaîne d'en-têtes (RFC 7112), par exemple avec une ACL IPv6 qui refuse `undetermined-transport`, et des implémentations de RA Guard qui analysent toute la chaîne.

## Réponses aux questions d'entretien

1. La plupart des systèmes ont IPv6 activé par défaut et lui donnent la priorité. Un attaquant qui envoie des RA crée un réseau IPv6 parallèle, que les protections IPv4 ne voient pas.
2. Il détruit les annonces de routeur reçues sur les ports où aucun routeur ne doit se trouver. On l'applique sur tous les ports d'accès (rôle *host*), et on déclare les ports vers les vrais routeurs (rôle *router*).
3. La liste des liaisons adresse IP, adresse MAC, port et VLAN, apprises en écoutant ND, DHCP et ARP. L'inspection ND, Source Guard, et d'autres fonctions (802.1X, ISE) l'utilisent.
4. Même principe : seuls les ports déclarés peuvent répondre comme serveur. DHCP Snooping construit en plus la table de liaisons IPv4 ; en IPv6, c'est SISF qui s'en charge pour toutes les sources.
5. *Duplicate Address Detection* : avant d'utiliser une adresse, l'hôte demande si quelqu'un l'utilise déjà. L'attaquant le désactive pour s'approprier une adresse déjà utilisée.
6. Il ne protège que les ports où il est appliqué (pas les hôtes connectés par un autre chemin, ni les réseaux sans fil sans protection équivalente), peut être contourné par fragmentation ou en-têtes d'extension, et ne fait rien contre une RA déjà acceptée.
