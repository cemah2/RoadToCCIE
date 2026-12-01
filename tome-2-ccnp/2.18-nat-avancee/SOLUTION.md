# Solution · Lab 2.18 · NAT avancée : NAT dans les VRF et NAT64

> Sorties abrégées, données à titre indicatif.

## Partie 1 : sortir des VRF

### Tâche 1

PC-A reçoit `Destination host unreachable` de `10.1.1.1` : la VRF CLIENT-A n'a aucune route vers Internet. La route par défaut de la table **globale** ne la concerne pas.

```
R1(config)# ip route vrf CLIENT-A 0.0.0.0 0.0.0.0 GigabitEthernet2 203.0.113.1 global
R1(config)# ip route vrf CLIENT-B 0.0.0.0 0.0.0.0 GigabitEthernet2 203.0.113.1 global
```

Le ping ne passe toujours pas : le paquet sort avec la source `10.1.1.10`, que l'opérateur ne sait pas router (et qui n'est de toute façon pas unique). Il faut la traduction.

## Partie 2 : traduire deux fois la même adresse

### Tâche 2

```
R1(config)# ip access-list standard LAN-CLIENT
R1(config-std-nacl)#  permit 10.1.1.0 0.0.0.255
R1(config)# interface GigabitEthernet1
R1(config-if)#  ip nat inside
R1(config)# interface GigabitEthernet3
R1(config-if)#  ip nat inside
R1(config)# interface GigabitEthernet2
R1(config-if)#  ip nat outside
R1(config)# ip nat pool POOL-B 203.0.113.5 203.0.113.5 prefix-length 28
R1(config)# ip nat inside source list LAN-CLIENT interface GigabitEthernet2 vrf CLIENT-A overload
R1(config)# ip nat inside source list LAN-CLIENT pool POOL-B vrf CLIENT-B overload
```

La même ACL sert aux deux clients : c'est le mot-clé `vrf` de chaque règle qui limite la règle à sa VRF.

### Tâche 3

```
R1# show ip nat translations
Pro  Inside global         Inside local          Outside local         Outside global
icmp 203.0.113.2:1         10.1.1.10:1           198.51.100.80:1       198.51.100.80:1
icmp 203.0.113.5:1         10.1.1.10:1           198.51.100.80:1       198.51.100.80:1

R1# show ip nat translations vrf CLIENT-B
icmp 203.0.113.5:1         10.1.1.10:1           198.51.100.80:1       198.51.100.80:1
```

Chaque entrée de la table de traduction enregistre aussi la **VRF** de l'adresse interne. Au retour, la réponse arrive sur `203.0.113.5` : l'entrée correspondante dit « `10.1.1.10` dans CLIENT-B », et le paquet est renvoyé dans la bonne table de routage. C'est l'adresse **globale** (et le port) qui est unique, pas l'adresse locale.

### Tâche 4

```
R1# debug ip nat
NAT: s=10.1.1.10->203.0.113.2, d=198.51.100.80 [12345] vrf=> CLIENT-A
NAT*: s=198.51.100.80, d=203.0.113.2->10.1.1.10 [54321] vrf=> CLIENT-A
R1# undebug all

R1# show ip nat statistics
Total active translations: 2 (0 static, 2 dynamic; 2 extended)
Outside interfaces:
  GigabitEthernet2
Inside interfaces:
  GigabitEthernet1, GigabitEthernet3
Hits: 248  Misses: 2
```

- `s=… -> …` : traduction de la source (aller) ; `d=… -> …` : traduction de la destination (retour). L'astérisque signale un traitement dans le chemin rapide.
- **Misses** : paquets pour lesquels aucune entrée n'existait encore (création d'une traduction). **Hits** : paquets qui ont utilisé une entrée existante.

### Tâche 5

Pour la **traçabilité** : en cas d'abus (spam, attaque) ou de réquisition judiciaire, l'adresse publique désigne directement le client. Avec une adresse partagée, il faudrait des journaux de traduction horodatés, avec les ports. Cela évite aussi qu'un client mis sur liste noire pénalise l'autre.

## Partie 3 : NAT64

### Tâche 6

`198.51.100.80` = `c6.33.64.50` en hexadécimal, soit **`64:ff9b::c633:6450`**.

### Tâche 7

```
R1(config)# ipv6 access-list NAT64-SOURCES
R1(config-ipv6-acl)#  permit ipv6 2001:DB8:64::/64 any
R1(config)# interface GigabitEthernet4
R1(config-if)#  nat64 enable
R1(config)# interface GigabitEthernet2
R1(config-if)#  nat64 enable
R1(config)# nat64 prefix stateful 64:FF9B::/96
R1(config)# nat64 v4 pool POOL64 203.0.113.4 203.0.113.4
R1(config)# nat64 v6v4 list NAT64-SOURCES pool POOL64 overload

PC6> ping 64:ff9b::c633:6450
64:ff9b::c633:6450 icmp6_seq=1 ttl=254 time=2.1 ms

R1# show nat64 translations
Proto  Original IPv4         Translated IPv4
       Translated IPv6       Original IPv6
----------------------------------------------------------------------------
icmp   198.51.100.80:1       [64:ff9b::c633:6450]:1
       203.0.113.4:1         [2001:db8:64::10]:1
```

Côté IPv6, PC6 parle à `64:ff9b::c633:6450` ; côté IPv4, le serveur voit arriver `203.0.113.4`. R1 garde l'**état** de chaque flux (NAT64 *stateful*), comme une PAT, ce qui permet à de nombreux postes IPv6 de partager une seule adresse IPv4.

### Tâche 8

**DNS64** : quand le poste demande l'adresse IPv6 (AAAA) d'un nom qui n'a qu'une adresse IPv4 (A), le serveur DNS64 fabrique une réponse AAAA synthétique, en plaçant l'adresse IPv4 dans le préfixe NAT64. Le poste ne sait même pas qu'il passe par une traduction.

Ce qui casse : les applications qui transportent des **adresses IPv4 littérales** dans leurs données (certains protocoles de voix, de jeu, de partage de fichiers), et celles qui n'utilisent pas le DNS (une adresse IPv4 codée en dur). Des mécanismes comme 464XLAT (traduction locale sur le poste) contournent ce problème, notamment sur les réseaux mobiles.

## Partie 4 : culture NAT

### Tâche 9

Avec *inside/outside*, la traduction ne se fait que lorsqu'un paquet **passe** d'une interface *inside* à une interface *outside* (ou l'inverse). Un poste interne qui vise l'adresse publique d'un serveur interne envoie un paquet qui entre par une interface *inside* et ressort par une interface *inside* : aucune traduction de destination n'est appliquée, le paquet part vers la route par défaut.

**NVI** (*NAT Virtual Interface*, `ip nat enable` sur toutes les interfaces) supprimait la notion d'*inside* et d'*outside* : chaque paquet était examiné par une interface virtuelle de NAT, ce qui permettait l'épingle à cheveux. NVI n'est disponible que sur IOS classique : les plates-formes IOS-XE (ISR 4000, Catalyst 8000) ne le prennent pas en charge, et traitent la NAT dans le plan de données matériel.

Solutions habituelles : le **DNS à double vue** (*split DNS* : les clients internes reçoivent l'adresse privée du serveur), ou un serveur en **DMZ** atteint par un pare-feu qui sait gérer l'épingle à cheveux (lab 3.01).

## Partie 5 : faire communiquer deux VRF qui ont le même plan d'adressage

### Tâche 10

```
R1(config)#interface vasileft1
R1(config-if)# vrf forwarding CLIENT-A
R1(config-if)# ip address 192.0.2.1 255.255.255.252
R1(config-if)# ip nat outside
R1(config)#interface vasiright1
R1(config-if)# vrf forwarding CLIENT-B
R1(config-if)# ip address 192.0.2.2 255.255.255.252
R1(config-if)# ip nat outside
R1(config)#ip route vrf CLIENT-A 172.16.2.0 255.255.255.0 vasileft1 192.0.2.2
R1(config)#ip route vrf CLIENT-B 172.16.1.0 255.255.255.0 vasiright1 192.0.2.1
R1(config)#ip nat inside source static 10.1.1.10 172.16.1.10 vrf CLIENT-A match-in-vrf
R1(config)#ip nat inside source static 10.1.1.10 172.16.2.10 vrf CLIENT-B match-in-vrf
```

Une paire VASI (*VRF-Aware Software Infrastructure*) est un câble virtuel entre deux VRF du même routeur : ce qui entre par `vasileft1` ressort par `vasiright1`, et réciproquement, comme si deux routeurs étaient reliés par un lien. Le paquet est donc **routé deux fois**, une fois dans chaque VRF, et chaque passage peut appliquer du NAT, une ACL, une politique QoS ou une inspection : c'est tout l'intérêt par rapport à la fuite de routes, qui copie simplement une route d'une table dans l'autre, sans traitement intermédiaire, et qui suppose que les adresses sont **uniques** des deux côtés. Ici, `10.1.1.10` existe dans les deux VRF : une route fuitée vers `10.1.1.0/24` serait ambiguë, et le retour impossible.

Le chemin aller : PC-A (`10.1.1.10`, VRF A) envoie vers `172.16.2.10` ; la VRF A route vers `vasileft1` ; en sortant par cette interface `outside`, la source devient `172.16.1.10` (traduction statique de la VRF A). Le paquet entre dans la VRF B par `vasiright1` (`outside`) : la destination `172.16.2.10` est traduite en `10.1.1.10` (traduction statique de la VRF B), puis routée vers PC-B. Au retour, les deux traductions se défont dans l'ordre inverse. Sans la traduction côté B, PC-B recevrait un paquet de source `10.1.1.10`, sa propre adresse de sous-réseau, et répondrait localement ; sans celle côté A, le même problème se poserait en miroir. `match-in-vrf` indique que l'interface *outside* est dans la même VRF que l'interface *inside* (sinon IOS cherche la table globale).

```
R1#show ip nat translations vrf CLIENT-A
Pro  Inside global      Inside local       Outside local      Outside global
icmp 172.16.1.10:1      10.1.1.10:1        172.16.2.10:1      172.16.2.10:1
R1#show ip nat translations vrf CLIENT-B
icmp 172.16.2.10:1      10.1.1.10:1        172.16.1.10:1      172.16.1.10:1
```

Les deux tables se lisent en miroir : la même conversation, vue de chaque côté du câble virtuel. VASI est une fonction d'IOS XE (R1 est un Catalyst 8000V) : les routeurs IOL ne la proposent pas, d'où le choix de plateforme de ce lab.

### Tâche 11

Quarante clients, des adresses qui se chevauchent et une inspection obligatoire : c'est le travail d'un **pare-feu multi-contextes** ou d'une **VRF de services partagés** derrière un pare-feu (un « routeur de fusion », lab 2.33), où chaque client arrive dans sa VRF, est traduit vers un espace d'adresses pivot unique, et passe par la politique de sécurité centrale. Les paires VASI deviennent vite ingérables au-delà de quelques VRF (une paire par couple de VRF, des traductions croisées, pas de visibilité applicative). Elles excellent dans deux cas : forcer le trafic d'une VRF à traverser une fonction locale du routeur (NAT, ZBF, inspection) **avant** d'entrer dans une autre VRF ou dans la table globale, par exemple pour sortir sur Internet depuis plusieurs VRF à travers un seul pare-feu de zone ; et chez les opérateurs ou en SD-WAN, pour chaîner des services (*service chaining*) sur un même équipement sans câble externe.

## Réponses aux questions d'entretien

1. Chaque entrée de traduction mémorise la VRF de l'adresse interne. L'adresse globale et le port, eux, sont uniques sur le routeur.
2. Il indique que le prochain saut doit être résolu dans la table de routage globale, et non dans celle de la VRF.
3. **Sans état** : traduction un pour un, algorithmique, sans mémoire (il faut une adresse IPv4 par hôte IPv6). **Avec état** : traduction dynamique avec partage d'adresses et de ports, comme une PAT, avec une table d'états.
4. Un serveur DNS qui synthétise des enregistrements AAAA à partir d'enregistrements A, en préfixant l'adresse IPv4 par le préfixe NAT64.
5. L'accès à un serveur interne par son adresse publique, depuis l'intérieur : le flux doit « faire demi-tour » sur le routeur de bordure.
6. Ceux qui transportent des adresses ou des ports dans leurs données (FTP actif, SIP, H.323) : il faut des *ALG* (passerelles applicatives) qui réécrivent le contenu. Et IPsec en mode AH (l'en-tête protégé change) ou ESP sans NAT-T (pas de port à traduire).
