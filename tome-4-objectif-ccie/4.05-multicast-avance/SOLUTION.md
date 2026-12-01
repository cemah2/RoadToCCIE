# Solution · Lab 4.05 · Multicast avancé

> Sorties abrégées, données à titre indicatif. Configurations complètes : [`configs/solution/`](configs/solution/).

## Partie 1 : chaque domaine

### Tâche 1 : BSR

```
ip access-list standard ACL-GROUPES-239-1       ! A2
 permit 239.1.0.0 0.0.255.255
ip access-list standard ACL-GROUPES-239-2
 permit 239.2.0.0 0.0.255.255
interface Loopback2
 ip address 10.1.254.2 255.255.255.255
 ip pim sparse-mode
ip pim bsr-candidate Loopback0 0 100
ip pim rp-candidate Loopback0 group-list ACL-GROUPES-239-1 priority 10
ip pim rp-candidate Loopback2 group-list ACL-GROUPES-239-2 priority 200
```

A3 est le symétrique : `bsr-candidate Loopback0 0 50`, `rp-candidate Loopback0` pour `239.2.0.0/16` en priorité 10, `rp-candidate Loopback2` pour `239.1.0.0/16` en priorité 200.

Le piège : pour l'élection du BSR, la **plus haute** priorité gagne ; pour le choix du RP parmi les C-RP d'une même plage, la **plus basse** gagne. Une priorité de C-RP ne s'applique qu'à un candidat entier : pour être principal sur une plage et secours sur l'autre, chaque routeur annonce deux C-RP, sur deux interfaces. La `Loopback2` doit être annoncée dans OSPF (couverte par `network 10.1.0.0 0.0.255.255`) et porter PIM.

```
A1# show ip pim rp mapping
Group(s) 239.1.0.0/16
  RP 10.1.255.2 (?), v2
    Info source: 10.1.255.2 (?), via bootstrap, priority 10, holdtime 150
  RP 10.1.254.3 (?), v2
    Info source: 10.1.255.2 (?), via bootstrap, priority 200, holdtime 150
Group(s) 239.2.0.0/16
  RP 10.1.255.3 (?), v2
    Info source: 10.1.255.2 (?), via bootstrap, priority 10, holdtime 150
  RP 10.1.254.2 (?), v2
    Info source: 10.1.255.2 (?), via bootstrap, priority 200, holdtime 150
```

### Tâche 2 : `autorp listener`

B2 envoie ses annonces (`224.0.1.39`) et ses découvertes (`224.0.1.40`). Ces groupes sont propagés en mode dense ; dans un domaine entièrement *sparse*, un routeur ne les relaie que s'il a `ip pim autorp listener`. B1 l'a, B3 non : B3 ne reçoit pas les messages de découverte, ne connaît aucun RP, et la jonction de RCVB reste un `(*,G)` sans RP. Correction sur B3 : `ip pim autorp listener`.

```
B3# show ip pim rp mapping
Group(s) 239.0.0.0/8
  RP 10.2.255.2 (?), v2v1
    Info source: 10.2.255.2 (?), elected via Auto-RP
```

## Partie 2 : relier les domaines

### Tâche 3 : MSDP

```
ip msdp peer 10.2.255.2 connect-source Loopback0 remote-as 65002    ! A2
ip msdp peer 10.1.255.2 connect-source Loopback0 remote-as 65001    ! B2
```

Quand SRCA émet, A1 l'enregistre auprès de A2 (RP de `239.1.0.0/16`) ; A2 annonce la source à B2 dans une SA `(10.1.10.10, 239.1.1.1, RP 10.1.255.2)`. B2 a un récepteur intéressé (le `(*,G)` de RCVB) : il envoie une jonction `(S,G)` vers la source. Avec un seul pair MSDP, B2 accepte la SA sans contrôle RPF de pair.

L'arbre s'arrête sur B1 : son contrôle RPF vers `10.1.10.10` passe par la route BGP unicast `10.1.0.0/16`, donc par `Ethernet0/2`, où PIM n'est pas actif. B1 n'a pas de voisin PIM à qui envoyer la jonction.

```
B1# show ip rpf 10.1.10.10
RPF information for ? (10.1.10.10)
  RPF interface: Ethernet0/2
  RPF neighbor: ? (100.64.0.1)
  RPF route/mask: 10.1.0.0/16
  RPF type: unicast (bgp 65002)
```

### Tâche 4 : MBGP

```
router bgp 65001                                   ! A4 (B1 symétrique)
 neighbor 100.64.0.6 remote-as 65002
 neighbor 100.64.0.6 description Session multicast (lien PIM)
 address-family ipv4
  no neighbor 100.64.0.6 activate
 address-family ipv4 multicast
  redistribute ospf 1
  aggregate-address 10.1.0.0 255.255.0.0 summary-only
  neighbor 100.64.0.6 activate
```

Une seconde session, sur le lien multicast, ne porte que la famille `ipv4 multicast`. Ses routes ne servent pas à acheminer l'unicast : elles ne sont consultées que pour le contrôle RPF. À distance administrative égale (eBGP, 20), IOS préfère la route multicast à la route unicast.

```
B1# show ip rpf 10.1.10.10
  RPF interface: Ethernet0/3
  RPF neighbor: ? (100.64.0.5)
  RPF route/mask: 10.1.0.0/16
  RPF type: multicast (bgp 65002)
```

B2 et B3 suivent leur route par défaut OSPF vers B1, sur des liens PIM : l'arbre `(S,G)` se construit jusqu'à A1, et RCVB reçoit `239.1.1.1`.

### Tâche 5 : frontière

Avant la tâche 4, les messages BSR (relayés de proche en proche) et Auto-RP arrivaient sur l'autre domaine, mais échouaient au contrôle RPF vers leur émetteur (par le lien unicast). Avec MBGP, le contrôle RPF réussit : B1 et B3 apprennent aussi les mappages BSR du domaine A, et A4 apprend l'Auto-RP de B. Deux sources de mappage pour les mêmes groupes : le choix du RP devient difficile à prévoir, et `239.2.0.0/16` pourrait trouver un RP dans B.

```
ip access-list standard ACL-FRONTIERE-MCAST       ! A4
 deny 224.0.1.39
 deny 224.0.1.40
 deny 239.2.0.0 0.0.255.255
 permit 224.0.0.0 15.255.255.255
interface Ethernet0/3
 ip pim bsr-border
 ip multicast boundary ACL-FRONTIERE-MCAST filter-autorp
```

- `ip pim bsr-border` : ni émission ni réception de messages BSR sur l'interface (ils sont envoyés à `224.0.0.13`, que la frontière ne filtre pas) ;
- `ip multicast boundary` : ni trafic ni état PIM pour les groupes refusés, dans les deux sens ; refuser `224.0.1.39` et `224.0.1.40` bloque les messages Auto-RP eux-mêmes ;
- `filter-autorp` : retire aussi des annonces Auto-RP les plages refusées (utile si l'on veut laisser passer une partie de l'Auto-RP).

B1 mériterait la même configuration (l'administrateur de B s'en chargera) : une frontière se configure des deux côtés.

### Tâche 6 : SSM

```
ip pim ssm default          ! tous les routeurs des deux domaines
interface Ethernet0/2        ! B3
 ip igmp version 3
interface Ethernet0/0        ! RCVB
 ip igmp version 3
 ip igmp join-group 232.1.1.1 source 10.1.10.10
```

Le récepteur indique la source dans son rapport IGMPv3 ; B3 envoie directement une jonction `(10.1.10.10, 232.1.1.1)` vers la source, en suivant le RPF (donc MBGP sur B1). Ni RP, ni enregistrement, ni MSDP : le récepteur connaît déjà la source. Tous les routeurs du chemin doivent savoir que `232.0.0.0/8` est SSM, sinon ils traitent le groupe comme du PIM-SM classique.

### Tâche 7 : filtrage des SA

```
ip access-list extended ACL-SA-SORTANTES          ! A2
 deny ip any 239.2.0.0 0.0.255.255
 permit ip any any
ip msdp sa-filter out 10.2.255.2 list ACL-SA-SORTANTES
```

A3 coupé, A2 (par sa `Loopback2`) devient RP de `239.2.0.0/16` et produirait des SA pour `239.2.2.2`. La frontière de A4 empêcherait déjà le trafic de passer, mais B saurait qu'une source existe et tenterait de joindre l'arbre : le filtrage des SA tient l'information dans le domaine. `show ip msdp sa-cache` sur B2 reste vide pour `239.2.0.0/16`.

### Tâche 8 : Anycast RP (papier)

- **Anycast RP avec MSDP** : plusieurs RP partagent la même adresse (annoncée dans l'IGP) ; chaque source s'enregistre auprès du RP le plus proche ; les RP s'échangent les sources en MSDP (groupe maillé, `originator-id` sur une adresse unique). Fonctionne partout, mais demande MSDP en interne.
- **Anycast RP avec PIM (RFC 4610)** : les RP se relaient les messages *Register* entre eux, sans MSDP. Plus simple dans un domaine, mais ne remplace pas MSDP entre domaines.
- **PIM bidirectionnel** : un seul arbre partagé, sans arbre de source ni enregistrement, pour les applications où beaucoup de membres sont à la fois sources et récepteurs (visioconférence, marchés financiers). L'état reste en `(*,G)`, quel que soit le nombre de sources.

## Réponses aux questions d'entretien

1. BSR est standard (PIMv2), ses messages vont de proche en proche ; Auto-RP est propriétaire, transporté en multicast dense sur deux groupes, et utilise un agent de mappage. BSR ne filtre pas les annonces nativement ; Auto-RP permet de filtrer les candidats (`ip pim rp-announce-filter`).
2. Les groupes Auto-RP sont propagés en mode dense ; un réseau *sparse* ne les relaie pas sans `autorp listener` (ou `sparse-dense-mode`).
3. Un paquet multicast n'est accepté que s'il arrive sur l'interface qu'emprunterait l'unicast vers la source. MBGP fournit une table de routes réservée au contrôle RPF, ce qui permet d'avoir un chemin multicast différent du chemin unicast.
4. MSDP permet à un RP d'apprendre les sources actives des autres domaines. Une SA contient l'adresse de la source, le groupe et l'adresse du RP d'origine.
5. Le récepteur indique lui-même la source (IGMPv3) : l'arbre est construit directement vers elle.
6. `ip multicast boundary` (trafic et état), `ip pim bsr-border` (BSR), filtrage Auto-RP, `ip msdp sa-filter` et des plages administratives (`239.0.0.0/8`) cohérentes.
