# Solution · Lab 4.10 · Sécurité de l'infrastructure en profondeur

> Sorties abrégées, données à titre indicatif. Configurations complètes : [`configs/solution/`](configs/solution/).

## Partie 1 : la couche 2

### Tâche 1 : port de confiance

```
ACC# show ip dhcp snooping statistics detail
   Packets Dropped Because
     Unknown output interface             = 0
     Untrusted server messages            = 14
```

Avec le *snooping*, tous les ports sont non fiables par défaut : les messages de serveur (OFFER, ACK) qui y arrivent sont jetés. Ceux de CORE arrivent par le lien montant, ceux d'ATK (serveur pirate) par son port d'accès : tous deux sont jetés. Correction : le lien montant devient de confiance, pour le DHCP et pour DAI.

```
interface Ethernet0/0
 ip dhcp snooping trust
 ip arp inspection trust
```

### Tâche 2 : option 82

```
CORE# debug ip dhcp server packet
DHCPD: inconsistent relay information.
DHCPD: relay information option exists, but giaddr is zero.
```

Le commutateur insère l'option 82 (identifiant du commutateur et du port) dans les DISCOVER, sans être un relais : `giaddr` reste à 0. Un serveur DHCP IOS refuse ce mélange, qui ressemble à un message forgé. Deux corrections :

- sur CORE, déclarer l'interface de confiance pour cette information : `ip dhcp relay information trusted` sur `Ethernet0/1.10` (ou `ip dhcp relay information trust-all` en global) ;
- sur ACC, ne plus insérer l'option : `no ip dhcp snooping information option`.

La solution garde l'option 82 (utile à un serveur qui attribue les adresses selon le port) et choisit la première.

### Tâche 3 : DAI et adresse fixe

DAI vérifie chaque ARP reçu sur un port non fiable contre la table du *snooping* : PRN, en adresse fixe, n'y figure pas, ses ARP sont jetés. On l'autorise explicitement, avec son adresse MAC :

```
arp access-list ARP-ADRESSES-FIXES
 permit ip host 203.0.113.200 mac host 0200.0000.0200
ip arp inspection filter ARP-ADRESSES-FIXES vlan 10
ip arp inspection validate src-mac dst-mac ip
```

`validate` ajoute des contrôles de cohérence (MAC de l'en-tête Ethernet et de l'ARP, adresses IP invalides). Les offres du serveur pirate d'ATK sont jetées par le *snooping* (tâche 1), ses ARP pour `203.0.113.250` par DAI : `show ip arp inspection statistics vlan 10` les compte.

## Partie 2 : le plan de gestion

### Tâche 4

```
service password-encryption
ip domain name lab.local
enable algorithm-type scrypt secret Enable!CCIE2026
username admin privilege 15 algorithm-type scrypt secret Admin!CCIE2026
aaa new-model
aaa authentication login default local
aaa authorization exec default local
parser view SUPERVISION
 secret Vue!CCIE2026
 commands exec include ping
 commands exec include all show ip
 commands exec include show interfaces
username superviseur view SUPERVISION algorithm-type scrypt secret Supervision!CCIE2026
ip ssh version 2
login block-for 120 attempts 3 within 60
login on-failure log
ip access-list standard ACL-ADMIN
 permit 10.99.0.0 0.0.0.255
 deny any log
line vty 0 4
 access-class ACL-ADMIN in
 exec-timeout 10 0
 transport input ssh
line vty 5 15
 transport input none
```

Il faut aussi des clés RSA pour SSH : `crypto key generate rsa modulus 2048` (en mode configuration, une fois ; les clés ne figurent pas dans la configuration). `aaa new-model` remplace l'authentification par mot de passe de ligne : on crée le compte local **avant**, et on garde une console ouverte. Une vue CLI liste les commandes autorisées, indépendamment des niveaux de privilège 0 à 15 ; un utilisateur rattaché à une vue y entre directement à la connexion.

```
ADMIN# ssh -l superviseur 10.99.0.1
CORE# configure terminal
              ^
% Invalid input detected at '^' marker.
```

## Partie 3 : le plan de contrôle

### Tâche 5 : CoPP

Sans CoPP, le flot d'ICMP vers EDGE est traité par le processeur, qui sature ; les *keepalive* BGP peuvent se perdre. Avec la politique de la solution :

```
EDGE# show policy-map control-plane
  Service-policy input: PM-COPP
    Class-map: CM-COPP-ROUTAGE (match-all)
      1532 packets, 104012 bytes
    Class-map: CM-COPP-ICMP (match-all)
      police: cir 32000 bps
        conformed 412 packets; exceeded 8930 packets; actions: drop
```

La classe de routage doit reconnaître les paquets **vers** le port 179 et **depuis** le port 179 : selon le côté qui a ouvert la session TCP, les paquets reçus par EDGE ont l'un ou l'autre. Avec une seule ligne, la moitié des sessions finirait dans `class-default`, limitée à 64 kb/s : une mise à jour de table complète y serait étranglée. Aucune limite sur le routage : on préfère risquer une charge processeur que perdre une adjacence.

### Tâche 6 : iACL

L'ordre compte : d'abord les sources usurpées, puis ce qu'on autorise vers l'infrastructure, puis le refus de tout le reste vers l'infrastructure, enfin le transit. Résultat depuis ISP :

- `telnet 203.0.113.1` : refusé (ligne `deny ip any 203.0.113.0 0.0.0.31 log`) ;
- `ping 203.0.113.1` : refusé (seules les réponses et les erreurs ICMP vont vers l'infrastructure) ;
- `ping 198.51.100.2` : accepté (l'opérateur surveille son lien) ;
- `ping 203.0.113.130` : passe EDGE (transit) ; la réponse dépend de l'hôte.

L'iACL arrête le trafic dès l'interface d'entrée, avant tout traitement ; la CoPP reste utile pour ce que l'iACL laisse passer (BGP, ICMP autorisé) et pour le trafic interne.

### Tâche 7 : uRPF

Aujourd'hui, le paquet usurpé traverse CORE et EDGE ; il n'est arrêté que par ISP (ou par l'iACL d'un autre réseau), et il a déjà consommé les ressources du nôtre. Avec uRPF strict à l'entrée du réseau utilisateur :

```
interface Ethernet0/1.10        ! CORE
 ip verify unicast source reachable-via rx
CORE# show ip interface Ethernet0/1.10 | include verif|drops
  IP verify source reachable-via RX
   18 verification drops
```

CORE jette tout paquet dont la source n'est pas joignable **par l'interface d'arrivée**. Le mode strict convient aux interfaces d'accès (un seul chemin) ; sur un lien vers plusieurs opérateurs, où le retour peut prendre un autre chemin, on utilise le mode lâche (`reachable-via any`), qui ne rejette que les sources inconnues.

## Partie 4 : fermer les accès

### Tâche 8

```
interface Ethernet0/1           ! et Ethernet0/2, Ethernet0/3
 switchport port-security maximum 2
 switchport port-security violation restrict
 switchport port-security
 ip verify source
 ip dhcp snooping limit rate 10
 storm-control broadcast level 5.00
ip source binding 0200.0000.0200 vlan 10 203.0.113.200 interface Ethernet0/2
```

IP Source Guard filtre le trafic IP d'un port selon la table du *snooping* : PRN a besoin d'une liaison statique (`ip source binding`). ATK n'a aucune liaison : plus aucun de ses paquets IP ne passe, son serveur DHCP pirate est limité puis ignoré, ses ARP sont rejetés. Il ne peut plus que demander une adresse en DHCP… et l'obtenir légitimement de CORE, comme n'importe quel poste : c'est là qu'intervient le contrôle d'accès (802.1X, lab 2.32).

### Tâche 9 (papier)

| Plan | Mesures du lab |
|---|---|
| Données | DHCP snooping, DAI, IP Source Guard, port-security, storm-control, uRPF, partie transit de l'iACL |
| Contrôle | CoPP, partie BGP et ICMP de l'iACL |
| Gestion | AAA, comptes `scrypt`, SSH v2 restreint, `login block-for`, vues CLI, ACL de VTY |

Un paquet destiné au routeur rencontre d'abord l'ACL d'entrée de l'interface (iACL), puis la vérification uRPF, puis, s'il est remonté au processeur, la CoPP. La *Management Plane Protection* (`control-plane host`, `management-interface`) désigne les seules interfaces par lesquelles les protocoles de gestion (SSH, SNMP…) sont acceptés : l'équivalent d'un `access-class` par interface.

## Partie 5 : filtrer dans le VLAN et préparer IPv6

### Tâche 10

```
ACC(config)#ip access-list extended ACL-VERS-IMPRIMANTE
ACC(config-ext-nacl)# permit tcp 203.0.113.128 0.0.0.127 host 203.0.113.200 eq 9100
ACC(config-ext-nacl)# permit tcp 203.0.113.128 0.0.0.127 host 203.0.113.200 eq 631
ACC(config-ext-nacl)# permit icmp 203.0.113.128 0.0.0.127 host 203.0.113.200
ACC(config)#ip access-list extended ACL-RESTE-VERS-IMPRIMANTE
ACC(config-ext-nacl)# permit ip any host 203.0.113.200
ACC(config)#vlan access-map VACL-UTILISATEURS 10
ACC(config-access-map)# match ip address ACL-VERS-IMPRIMANTE
ACC(config-access-map)# action forward
ACC(config)#vlan access-map VACL-UTILISATEURS 20
ACC(config-access-map)# match ip address ACL-RESTE-VERS-IMPRIMANTE
ACC(config-access-map)# action drop log
ACC(config)#vlan access-map VACL-UTILISATEURS 30
ACC(config-access-map)# action forward
ACC(config)#vlan filter VACL-UTILISATEURS vlan-list 10
```

Une VACL s'applique à **toutes** les trames du VLAN, routées ou non, dans les deux sens, et ses ACL servent à **classer** (`permit` = correspond à l'entrée), pas à filtrer : c'est l'`action` de l'entrée qui décide. Comme une route-map, la première entrée qui correspond gagne, et ce qui ne correspond à aucune entrée est **jeté** : d'où l'entrée 30 `forward` sans condition, sans laquelle le DHCP, le trafic vers la passerelle et tout le reste du VLAN disparaîtraient. Le `log` d'une VACL compte les trames jetées (`show vlan access-map`, `show vlan filter`) ; sur certaines plateformes, il faut une ACL avec `log` explicite pour voir les adresses.

### Tâche 11

```
ACC(config)#ip access-list extended ACL-PACL-ATK
ACC(config-ext-nacl)# deny udp any eq bootps any
ACC(config-ext-nacl)# deny ip any 10.99.0.0 0.0.0.255
ACC(config-ext-nacl)# permit ip any any
ACC(config)#interface Ethernet0/3
ACC(config-if)# ip access-group ACL-PACL-ATK in
```

Une PACL est une ACL IP ou MAC appliquée en **entrée d'un port de couche 2** : elle filtre ce que cet hôte émet, avant tout le reste. Ordre pour une trame qui entre par le port d'ATK et sort par la passerelle : **PACL** (port d'entrée), puis **VACL** du VLAN d'entrée, puis **ACL routée** en entrée de l'interface de niveau 3 (ici la sous-interface de CORE), le routage, l'ACL routée de sortie, la VACL du VLAN de sortie. Usages : la PACL pour ce qu'un hôte donné a le droit d'émettre (sans dépendre de son adresse, qu'il peut changer : on peut y mettre une ACL MAC) ; la VACL pour le trafic qui reste dans le VLAN et que la passerelle ne voit jamais ; l'ACL routée pour le trafic entre VLAN et vers l'extérieur. Note qu'IP Source Guard (tâche 8) est déjà une forme de PACL générée automatiquement à partir de la table du *snooping*.

### Tâche 12

```
CORE(config)#ipv6 unicast-routing
CORE(config)#interface Ethernet0/1.10
CORE(config-subif)# ipv6 address 2001:db8:10::1/64
ACC(config)#ipv6 snooping policy POL-SNOOPING-UTILISATEURS
ACC(config-ipv6-snooping)# security-level guard
ACC(config-ipv6-snooping)# device-role node
ACC(config-ipv6-snooping)# tracking enable
ACC(config)#ipv6 nd raguard policy POL-RAGUARD-UTILISATEURS
ACC(config-nd-raguard)# device-role host
ACC(config)#ipv6 nd raguard policy POL-RAGUARD-AMONT
ACC(config-nd-raguard)# device-role router
ACC(config)#ipv6 dhcp guard policy POL-DHCPGUARD-UTILISATEURS
ACC(config-dhcp-guard)# device-role client
ACC(config)#ipv6 source-guard policy POL-SOURCEGUARD-UTILISATEURS
ACC(config)#interface range Ethernet0/1 - 3
ACC(config-if-range)# ipv6 snooping attach-policy POL-SNOOPING-UTILISATEURS
ACC(config-if-range)# ipv6 nd raguard attach-policy POL-RAGUARD-UTILISATEURS
ACC(config-if-range)# ipv6 dhcp guard attach-policy POL-DHCPGUARD-UTILISATEURS
ACC(config-if-range)# ipv6 source-guard attach-policy POL-SOURCEGUARD-UTILISATEURS
ACC(config)#interface Ethernet0/0
ACC(config-if)# ipv6 nd raguard attach-policy POL-RAGUARD-AMONT
```

```
ACC#show ipv6 neighbors binding
Binding Table has 2 entries, 2 dynamic
Codes: L - Local, S - Static, ND - Neighbor Discovery, DH - DHCP, PKT - Other Packet, API - API created
    IPv6 address                  Link-Layer addr  Interface  vlan  prlvl  age  state   Time left
ND  FE80::250:79FF:FE66:6801      0050.7966.6801   Et0/1      10    0005   ...  REACHABLE ...
ND  2001:DB8:10:0:250:79FF:...    0050.7966.6801   Et0/1      10    0005   ...  REACHABLE ...
```

La **table de liaison** (`binding table`) est l'équivalent IPv6 de la base du DHCP snooping, à ceci près qu'elle est alimentée par **tout** ce qui lie une adresse à une MAC et un port : ND (SLAAC, DAD), DHCPv6, et au besoin les paquets de données ; le suivi des équipements (`device-tracking`, ici via `tracking enable`) la maintient à jour en sondant les hôtes. Les autres protections s'appuient dessus : *source-guard* jette les paquets dont la source n'y figure pas ; *ND inspection* (intégrée à `ipv6 snooping` avec `security-level guard`) refuse les annonces de voisinage qui contredisent une liaison existante. RA Guard jette les RA reçus sur un port `host` : les RA d'ATK sont comptés dans `show ipv6 nd raguard` (et `%SISF-4-...` dans les journaux) et PC1 garde la passerelle de CORE.

| IPv6 | IPv4 équivalent (tâches 1 à 3 et 8) |
|---|---|
| RA Guard | Pas d'équivalent exact : le plus proche est le DHCP snooping, qui empêche un faux serveur d'imposer une passerelle |
| DHCPv6 Guard | DHCP snooping (ports de confiance) |
| IPv6 snooping et table de liaison, ND inspection | Base du DHCP snooping et DAI (inspection ARP) |
| IPv6 source-guard | IP Source Guard |

Deux pièges : les hôtes en SLAAC changent d'adresse (adresses temporaires), la table doit donc suivre plusieurs adresses par MAC ; et une politique RA Guard mal placée sur le trunk vers le vrai routeur coupe toute autoconfiguration du VLAN.

## Réponses aux questions d'entretien

1. Il sépare les ports fiables (serveurs, liens montants) des autres, jette les messages de serveur venus des ports non fiables et construit une table des liaisons (MAC, IP, VLAN, port), utilisée par DAI et IP Source Guard.
2. Le commutateur ajoute l'option 82 sans renseigner `giaddr` ; le serveur IOS rejette ce cas, sauf si l'interface est déclarée de confiance (`ip dhcp relay information trusted`).
3. L'iACL filtre à l'interface d'entrée tout trafic destiné à l'infrastructure ; la CoPP limite le débit de ce qui atteint réellement le processeur, quelle que soit l'interface.
4. Par fonction (routage, gestion, supervision, ICMP, indésirable, reste), avec des débits mesurés en temps normal, en commençant par des actions de transmission pour observer avant de jeter.
5. Strict sur les interfaces d'accès et les liens à chemin unique ; lâche sur les liens vers plusieurs opérateurs ; jamais strict là où le routage est asymétrique.
6. Une liste explicite de commandes autorisées, définie indépendamment des niveaux ; un niveau de privilège hérite de toutes les commandes des niveaux inférieurs.
