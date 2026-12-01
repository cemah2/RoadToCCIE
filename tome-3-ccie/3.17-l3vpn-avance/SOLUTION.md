# Solution · Lab 3.17 · L3VPN avancé : hub and spoke, extranet et Internet en VRF

> Sorties abrégées, données à titre indicatif.

## Partie 1 : NetCorp en hub and spoke

### Tâche 1

Avant : maillage complet, CE-LYO → PE2 → PE3 → CE-BDX, sans passer par Paris. CE-PAR n'a plus de session : ses sous-interfaces sont étiquetées (802.1Q 100 et 200) alors que Gi0/0/0/2 de PE1 attend encore des trames sans étiquette.

### Tâche 2

```
! PE1 (IOS XR)
vrf NETCORP-HUB-IN
 address-family ipv4 unicast
  import route-target
   64500:101
vrf NETCORP-HUB-OUT
 address-family ipv4 unicast
  export route-target
   64500:102
interface GigabitEthernet0/0/0/2.100
 vrf NETCORP-HUB-IN
 ipv4 address 172.21.1.1 255.255.255.252
 encapsulation dot1q 100
interface GigabitEthernet0/0/0/2.200
 vrf NETCORP-HUB-OUT
 ipv4 address 172.21.1.5 255.255.255.252
 encapsulation dot1q 200
router bgp 64500
 vrf NETCORP-HUB-IN
  rd 172.20.255.1:101
  address-family ipv4 unicast
  neighbor 172.21.1.2
   remote-as 65001
   address-family ipv4 unicast
    route-policy PASS in
    route-policy PASS out
 vrf NETCORP-HUB-OUT
  rd 172.20.255.1:102
  address-family ipv4 unicast
  neighbor 172.21.1.6
   remote-as 65001
   address-family ipv4 unicast
    route-policy PASS in
    route-policy PASS out
    allowas-in 1

! PE2 et PE3 (IOS-XE)
vrf definition NETCORP
 address-family ipv4
  route-target export 64500:101
  route-target import 64500:102
```

Le principe : les spokes n'importent que ce que **le hub** exporte. Les routes des spokes (`64500:101`) ne sont importées que par `NETCORP-HUB-IN`, qui les donne à CE-PAR ; CE-PAR les renvoie par l'autre session, dans `NETCORP-HUB-OUT`, qui les exporte en `64500:102` vers les spokes. Tout le trafic entre spokes traverse donc CE-PAR (et demain son pare-feu). Retirer `64500:100` des deux côtés d'un coup coupe NetCorp quelques secondes : dans un vrai changement, on ajoute d'abord les nouveaux RT, puis on retire les anciens.

### Tâche 3

CE-PAR renvoie bien les routes des spokes sur la session 200, avec le chemin `65001 64500`. PE1 (AS 64500) y trouve son propre AS et les rejette : `show bgp vrf NETCORP-HUB-OUT neighbors 172.21.1.6` montre des préfixes reçus mais refusés. L'`as-override` ne peut pas servir ici (il agit sur ce que le PE **envoie**) : c'est `allowas-in 1`, sur la session de sortie du hub, qui accepte une occurrence de son propre AS.

### Tâche 4

```
CE-LYO# traceroute 10.11.20.1 source 10.1.10.1
  1 172.21.2.1 1 msec
  2 172.20.0.6 [MPLS: Labels 24001/24015 Exp 0] 5 msec
  3 172.21.1.5 [MPLS: Label 24015 Exp 0] 4 msec
  4 172.21.1.6 4 msec
  5 172.21.1.1 4 msec
  6 172.20.0.3 [MPLS: Labels 19/22 Exp 0] 6 msec
  7 172.21.3.1 [MPLS: Label 22 Exp 0] 6 msec
  8 172.21.3.2 7 msec

PE2# show ip route vrf NETCORP 10.11.20.0
Routing entry for 10.11.20.0/24
  Known via "bgp 64500", distance 200, metric 0
  Tag 65001, type internal
  Last update from 172.20.255.1 00:04:21 ago
  Routing Descriptor Blocks:
  * 172.20.255.1 (default), from 172.20.255.11, 00:04:21 ago
      AS Hops 2
      Route tag 65001
      MPLS label: 24015
```

Le *next-hop* est PE1 : la seule route de Bordeaux que PE2 importe est celle que CE-PAR a ré-annoncée dans `NETCORP-HUB-OUT`. La route d'origine (PE3, `64500:101`) existe toujours sur le réflecteur, mais PE2 ne l'importe plus.

### Tâche 5

Avec OSPF entre le hub et TransitNet, pas de problème d'AS (OSPF ne transporte pas de chemin d'AS), mais il faut deux processus OSPF sur CE-PAR, un par sous-interface, avec redistribution mutuelle, ou faire attention au bit DN : les LSA reçues de PE1 portent le bit DN et ne seraient pas réinjectées par PE1 dans MP-BGP. Si les spokes importaient aussi `64500:101`, ils apprendraient les routes des autres spokes **directement** (plus précises ou équivalentes, mais avec un chemin d'AS plus court) : le trafic entre spokes contournerait le hub.

## Partie 2 : l'extranet des services partagés

### Tâche 6

Avec le seul import de `64500:900`, Bordeaux connaît `172.30.0.0/24`, la requête arrive à CE-SVC, mais `SERVICES` n'a aucune route vers `10.11.20.0/24` : la réponse se perd. Un extranet exige **les deux sens**.

### Tâche 7

```
ip prefix-list PL-BDX seq 5 permit 10.11.20.0/24
ip prefix-list PL-B-GESTION seq 5 permit 192.168.202.0/24
route-map EXPORT-NETCORP permit 10
 match ip address prefix-list PL-BDX
 set extcommunity rt 64500:901 additive
route-map EXPORT-NETCORP permit 20
route-map EXPORT-CLIENTB permit 10
 match ip address prefix-list PL-B-GESTION
 set extcommunity rt 64500:901 additive
route-map EXPORT-CLIENTB permit 30
vrf definition NETCORP
 address-family ipv4
  export map EXPORT-NETCORP
vrf definition CLIENTB
 address-family ipv4
  export map EXPORT-CLIENTB
vrf definition SERVICES
 rd 172.20.255.3:900
 address-family ipv4
  route-target export 64500:900
  route-target import 64500:901

PE3# show ip route vrf SERVICES
B        10.11.20.0/24 is directly connected (NETCORP), 00:02:11, Ethernet0/1
S        172.30.0.0/24 [1/0] via 172.21.30.2
B        192.168.202.0/24 [20/0] via 172.21.13.2 (CLIENTB), 00:02:11
```

`additive` est indispensable : sans lui, la *route-map* **remplace** les RT de la route, qui perdrait `64500:101` ou `64500:200` et disparaîtrait de son propre VPN. La séquence finale sans `match` laisse passer tout le reste avec ses RT normaux. Les imports se font aussi **localement** : `SERVICES`, `NETCORP` et `CLIENTB` sont sur le même PE.

### Tâche 8

`10.2.10.0/24` existe chez Client B **et** chez NetCorp (Paris), `10.1.0.0/16` aussi (Lyon et Client B site 1). Dans `SERVICES`, une seule route par préfixe peut être active : la réponse de CE-SVC partirait vers l'un des deux clients, au hasard du meilleur chemin BGP, et pourrait même atteindre le mauvais client. Un extranet n'accepte que des préfixes uniques ; sinon, il faut traduire (NAT dans la VRF de services, ou côté client).

## Partie 3 : Internet dans une VRF

### Tâche 9

```
vrf definition INTERNET
 rd 172.20.255.2:999
 address-family ipv4
  route-target export 64500:999
  route-target import 64500:999
interface Ethernet0/3
 vrf forwarding INTERNET
 ip address 172.21.99.1 255.255.255.252
router bgp 64500
 address-family ipv4 vrf INTERNET
  neighbor 172.21.99.2 remote-as 65300
  neighbor 172.21.99.2 activate
```

PE2 reçoit `0.0.0.0/0` et `198.51.100.0/24` (dans la réalité, la table complète). Dans la VRF, cette table ne se mélange jamais au routage interne de TransitNet : pas d'adresse du cœur visible depuis Internet, pas de risque qu'une route d'Internet capte le trafic du cœur, et les P n'en savent rien (les étiquettes suffisent).

### Tâche 10

```
ip prefix-list PL-B-PUBLIC seq 5 permit 203.0.113.64/28
ip prefix-list PL-DEFAUT seq 5 permit 0.0.0.0/0
ip extcommunity-list standard RT-INTERNET permit rt 64500:999
route-map EXPORT-CLIENTB permit 20
 match ip address prefix-list PL-B-PUBLIC
 set extcommunity rt 64500:999 additive
route-map IMPORT-CLIENTB permit 10
 match ip address prefix-list PL-DEFAUT
route-map IMPORT-CLIENTB deny 20
 match extcommunity RT-INTERNET
route-map IMPORT-CLIENTB permit 30
vrf definition CLIENTB
 address-family ipv4
  import map IMPORT-CLIENTB
  route-target import 64500:999

INET# show ip bgp
     Network          Next Hop            Metric LocPrf Weight Path
 *>  198.51.100.0     0.0.0.0                  0         32768 i
 *>  203.0.113.64/28  172.21.99.1                            0 64500 65100 i
```

L'`import map` s'applique à **toutes** les routes candidates à l'import : il faut laisser passer les routes de Client B et des services (séquence 30), refuser ce qui vient d'Internet sauf la route par défaut. Seul `203.0.113.64/28` part vers Internet : les adresses privées de Client B n'y apparaissent jamais.

### Tâche 11

```
CE-B2# show ip nat translations
Pro Inside global        Inside local        Outside local       Outside global
icmp 203.0.113.65:1      10.2.20.10:1        198.51.100.1:1      198.51.100.1:1
```

Depuis CE-B2 avec la source `10.2.10.1` : le paquet est émis par le routeur lui-même, depuis une loopback qui n'est pas une interface `ip nat inside` ; il part sans traduction, avec une source privée, et Internet ne sait pas y répondre. Le service n'est pas en cause : c'est la règle NAT de Client B (seul le LAN `10.2.20.0/24` est traduit).

### Tâche 12

Une table Internet en VRF isole le cœur (aucune route Internet dans la table globale), simplifie la vente d'Internet aux clients L3VPN (import de la route par défaut), et permet de séparer plusieurs tables (transit, peering). Pour le site 1 : importer aussi la route par défaut sur PE1 (`import route-policy` sur IOS XR), et que CE-B1 traduise ses adresses ; ou envoyer tout l'Internet du site 1 par le site 2 (route par défaut ré-annoncée par CE-B2), au prix d'un détour.

## Réponses aux questions d'entretien

1. Les spokes exportent un RT que seul le hub importe, et importent un RT que seul le hub exporte. Deux VRF sur le PE du hub : une qui reçoit les routes des spokes pour les donner au CE du hub, une qui reçoit les routes renvoyées par ce CE pour les exporter vers les spokes.
2. Le CE du hub renvoie des routes qui portent déjà l'AS de l'opérateur dans leur chemin.
3. Un VPN dont certaines routes sont partagées avec un autre VPN. Le piège : les adresses qui se chevauchent, et un partage trop large (tout un VPN au lieu de quelques préfixes).
4. `import map` filtre (ou modifie) les routes importées dans la VRF ; `export map` modifie les routes exportées, typiquement pour leur ajouter un RT.
5. Route par défaut importée d'une VRF Internet, route statique vers la table globale (`global`), sous-interface ou session dédiée en table globale, ou passage par un site central du client.
6. Isoler le cœur et les clients d'Internet, et contrôler précisément qui reçoit quoi par les RT.
