# Solution · Lab 2.29 · Protéger l'infrastructure : ACL avancées, uRPF et CoPP

> Sorties abrégées, données à titre indicatif.

## Partie 1 : ACL avancées

### Tâche 1

```
object-group network SRV-DMZ
 description Serveurs publics de la DMZ
 host 192.0.2.10
object-group service SVC-WEB
 tcp eq www
 tcp eq 443
!
time-range HEURES-OUVREES
 periodic weekdays 8:00 to 18:00
!
ip access-list extended ACL-INTERNET-IN
 remark --- Anti-usurpation : sources impossibles depuis Internet
 deny   ip 10.0.0.0 0.255.255.255 any log
 deny   ip 172.16.0.0 0.15.255.255 any log
 deny   ip 192.168.0.0 0.0.255.255 any log
 deny   ip 127.0.0.0 0.255.255.255 any log
 deny   ip 224.0.0.0 31.255.255.255 any log
 deny   ip 192.0.2.0 0.0.0.255 any log
 remark --- Services publics de la DMZ
 permit object-group SVC-WEB any object-group SRV-DMZ
 permit icmp any object-group SRV-DMZ echo
 remark --- Maintenance du prestataire, heures ouvrees seulement
 permit tcp host 198.51.100.66 object-group SRV-DMZ eq 22 time-range HEURES-OUVREES
 remark --- Retours du trafic sortant des postes (PAT)
 permit tcp any host 203.0.113.2 established
 permit udp any eq domain host 203.0.113.2
 permit icmp any host 203.0.113.2 echo-reply
 remark --- ICMP indispensables
 permit icmp any any unreachable
 permit icmp any any time-exceeded
 permit icmp any any packet-too-big
 deny   ip any any log
!
interface Ethernet0/0
 ip access-group ACL-INTERNET-IN in
```

```
ATT# telnet 192.0.2.10 80
Trying 192.0.2.10, 80 ... Open
ATT# telnet 192.0.2.10 23
Trying 192.0.2.10 ...
% Connection timed out; remote host not responding
ATT# ping 192.0.2.10 source Loopback1
.....

R1#
%SEC-6-IPACCESSLOGDP: list ACL-INTERNET-IN denied icmp 10.1.10.99 -> 192.0.2.10 (8/0), 1 packet
%SEC-6-IPACCESSLOGP: list ACL-INTERNET-IN denied tcp 198.51.100.66(41733) -> 192.0.2.10(23), 1 packet

ADM# telnet 8.8.8.8 80
Trying 8.8.8.8, 80 ... Open

R1# show access-lists ACL-INTERNET-IN
Extended IP access list ACL-INTERNET-IN
    10 deny ip 10.0.0.0 0.255.255.255 any log (5 matches)
    ...
    70 permit object-group SVC-WEB any object-group SRV-DMZ (8 matches)
    80 permit icmp any object-group SRV-DMZ echo
    90 permit tcp host 198.51.100.66 object-group SRV-DMZ eq 22 time-range HEURES-OUVREES (active)
    100 permit tcp any host 203.0.113.2 established (6 matches)
    110 permit udp any eq domain host 203.0.113.2
    120 permit icmp any host 203.0.113.2 echo-reply (5 matches)
    ...
    160 deny ip any any log (3 matches)
```

Le refus est silencieux pour ATT (*timed out*) : sans ACL, SRV aurait répondu par un TCP *reset* (*refused*), ce qui confirme à un attaquant que l'hôte existe. Les messages de journal sont limités en débit et regroupés (`1 packet`, puis des récapitulatifs toutes les 5 minutes).

### Tâche 2

- `established` laisse passer tout segment TCP qui porte le bit ACK ou RST. Le routeur ne garde **aucun état** : un attaquant peut fabriquer des segments avec ACK, qui traversent l'ACL (pour sonder le réseau, par exemple).
- `permit udp any eq domain host 203.0.113.2` laisse entrer **tout** paquet UDP dont le port source est 53, que le poste ait posé une question DNS ou non. N'importe qui peut choisir son port source.
- Un pare-feu **à états** n'autorise que les réponses aux sessions réellement ouvertes de l'intérieur : le pare-feu à zones d'IOS-XE (ZBFW, lab 2.33), FortiGate ou ASA (Tome 3).

### Tâche 3

```
R1# clock set 10:00:00 30 Nov 2026
R1# show time-range
time-range entry: HEURES-OUVREES (active)
   periodic weekdays 8:00 to 18:00
   used in: IP ACL entry

ATT# ssh -l admin 192.0.2.10
Password:
SRV#

R1# clock set 20:00:00 30 Nov 2026
R1# show access-lists ACL-INTERNET-IN | include 22
    90 permit tcp host 198.51.100.66 object-group SRV-DMZ eq 22 time-range HEURES-OUVREES (inactive)

ATT# ssh -l admin 192.0.2.10
% Connection timed out; remote host not responding
```

Le 30 novembre 2026 est un lundi. Le `time-range` suit l'horloge **du routeur** : une horloge fausse ouvre ou ferme l'accès au mauvais moment. En production, NTP (authentifié, lab 2.27) est indispensable. Une session SSH ouverte avant 18 h est coupée dès que la règle devient inactive : ses segments suivants ne correspondent plus à aucune autorisation.

### Tâche 4

```
R1(config)# ip access-list extended ACL-INTERNET-IN
R1(config-ext-nacl)#  5 deny ip host 198.51.100.200 any log
R1(config-ext-nacl)#  exit
R1(config)# ip access-list resequence ACL-INTERNET-IN 10 10

R1# show access-lists ACL-INTERNET-IN
Extended IP access list ACL-INTERNET-IN
    10 deny ip host 198.51.100.200 any log
    20 deny ip 10.0.0.0 0.255.255.255 any log (5 matches)
    30 deny ip 172.16.0.0 0.15.255.255 any log
    ...
```

Les numéros de séquence permettent d'insérer ou de supprimer une ligne précise sans retaper toute l'ACL ; la renumérotation recrée de la place entre les lignes.

### Tâche 5

Première version :

```
ipv6 access-list ACL-INTERNET-IN-V6
 permit tcp any host 2001:DB8:1:20::10 eq www
 permit tcp any host 2001:DB8:1:20::10 eq 443
 permit icmp any host 2001:DB8:1:20::10 echo-request
 deny   ipv6 any any log
interface Ethernet0/0
 ipv6 traffic-filter ACL-INTERNET-IN-V6 in

R1# clear ipv6 neighbors
ISP# clear ipv6 neighbors
ATT# ping 2001:DB8:1:20::10
.....
R1# show ipv6 neighbors Ethernet0/0
IPv6 Address                              Age Link-layer Addr State Interface
2001:DB8:FFFF:1::1                          0 -               INCMP Et0/0
R1# show ipv6 access-list ACL-INTERNET-IN-V6
    deny ipv6 any any log (14 matches) sequence 40
```

R1 et ISP ne résolvent plus leurs adresses de liaison : les messages *Neighbor Solicitation* et *Neighbor Advertisement* (ICMPv6 135 et 136) qui arrivent sur `Ethernet0/0` sont détruits par le `deny` explicite, placé **avant** les autorisations implicites de la découverte des voisins. Tant que les entrées du cache existaient, tout semblait fonctionner : la panne n'apparaît qu'à leur expiration, parfois des heures plus tard.

```
ipv6 access-list ACL-INTERNET-IN-V6
 remark --- Decouverte des voisins : indispensable avant le deny final
 permit icmp any any nd-na
 permit icmp any any nd-ns
 remark --- PMTUD : indispensable en IPv6
 permit icmp any any packet-too-big
 permit tcp any host 2001:DB8:1:20::10 eq www
 permit tcp any host 2001:DB8:1:20::10 eq 443
 permit icmp any host 2001:DB8:1:20::10 echo-request
 deny   ipv6 any any log
```

*Packet-too-big* (ICMPv6 type 2) est indispensable : en IPv6, les routeurs ne fragmentent jamais ; seule la source réduit la taille de ses paquets quand elle reçoit ce message. Le bloquer crée des « trous noirs » pour les gros paquets (une page web qui ne se charge qu'à moitié, par exemple).

## Partie 2 : uRPF

### Tâche 6

Avant uRPF :

```
ADM# ping 8.8.8.8 source Loopback1
.....
ISP#
ICMP: echo reply sent, src 8.8.8.8, dst 172.31.0.1, topology BASE, dscp 0 topoid 0
```

Le paquet usurpé **sort** de NetCorp (la PAT ne traduit que `10.0.0.0/8`) : un poste compromis pourrait participer à une attaque par réflexion en usurpant l'adresse d'une victime.

```
R2(config)# interface Ethernet0/1
R2(config-if)#  ip verify unicast source reachable-via rx

R2# show ip interface Ethernet0/1 | include verif|drops
  IP verify source reachable-via RX
   5 verification drops
   0 suppressed verification drops
R2# show ip traffic | include RPF
         0 no route, 5 unicast RPF, 0 forced drop
```

En mode strict, R2 vérifie que la route vers l'adresse **source** du paquet passe par l'interface **d'arrivée**. `172.31.0.1` n'est joignable par aucune interface : le paquet est détruit dès l'entrée. C'est le filtrage BCP 38 au plus près des utilisateurs.

### Tâche 7

```
R1(config)# interface Ethernet0/0
R1(config-if)#  ip verify unicast source reachable-via any

ADM# ping 8.8.8.8
.....
R1# show ip interface Ethernet0/0 | include verif|drops
  IP verify source reachable-via ANY
   5 verification drops
```

Les réponses de `8.8.8.8` sont détruites : R1 ne connaît `8.8.8.8` que par la route **par défaut**, et uRPF ne la prend pas en compte par défaut. Pour un routeur raccordé à un seul opérateur, avec une route par défaut :

```
R1(config-if)#  ip verify unicast source reachable-via rx allow-default
```

Les sources d'Internet passent (route par défaut par `Ethernet0/0`) ; une source qui prétend venir du LAN (`10.1.10.99`) ou de la DMZ échoue, car sa route la plus précise passe par une autre interface.

### Tâche 8

- Avec deux opérateurs (NC.04), le trafic **revient** souvent par un autre lien que celui par lequel il est parti (routage asymétrique). En mode strict, un paquet qui arrive par ISP2 alors que la meilleure route vers sa source passe par ISP1 est détruit : du trafic légitime serait perdu.
- Le mode **souple** vérifie seulement que la source existe dans la table de routage, par n'importe quelle interface. Il sert sur les routeurs avec la table Internet complète (BGP) : il élimine les sources non routées (bogons, adresses non attribuées), sans gêner l'asymétrie. Sans table complète, il faut `allow-default`… et il ne filtre alors presque plus rien.
- L'ACL anti-usurpation est statique : il faut la maintenir à la main. uRPF suit automatiquement la table de routage (nouveaux préfixes internes, nouvelle DMZ) et ne coûte qu'une ligne par interface.

## Partie 3 : CoPP

### Tâche 9

```
R1# show processes cpu sorted | include CPU
CPU utilization for five seconds: 38%/31%; one minute: 22%; five minutes: 9%
```

Sur un routeur matériel, ce flot pourrait saturer le processeur : plus de place pour OSPF ni pour SSH. Sur IOL, l'effet est plus faible, mais visible.

### Tâche 10

```
ip access-list extended COPP-ROUTAGE
 permit ospf any any
ip access-list extended COPP-GESTION
 permit tcp 10.1.10.0 0.0.0.255 any eq 22
 permit udp 10.1.10.0 0.0.0.255 any eq snmp
 permit udp any eq ntp any eq ntp
ip access-list extended COPP-ICMP
 permit icmp any any
!
class-map match-all COPP-ROUTAGE
 match access-group name COPP-ROUTAGE
class-map match-all COPP-GESTION
 match access-group name COPP-GESTION
class-map match-all COPP-ICMP
 match access-group name COPP-ICMP
!
policy-map COPP
 class COPP-ROUTAGE
  police cir 256000 conform-action transmit exceed-action transmit
 class COPP-GESTION
  police cir 128000 conform-action transmit exceed-action drop
 class COPP-ICMP
  police cir 32000 conform-action transmit exceed-action drop
 class class-default
  police cir 64000 conform-action transmit exceed-action drop
!
control-plane
 service-policy input COPP
```

```
R1# show policy-map control-plane
 Control Plane
  Service-policy input: COPP
    Class-map: COPP-ROUTAGE (match-all)
      152 packets, 12160 bytes
      5 minute offered rate 1000 bps, drop rate 0000 bps
      police:
          cir 256000 bps, bc 8000 bytes
        conformed 152 packets, 12160 bytes; actions:
          transmit
        exceeded 0 packets, 0 bytes; actions:
          transmit
    Class-map: COPP-GESTION (match-all)
      310 packets, 24113 bytes
        exceeded 0 packets, 0 bytes; actions:
          drop
    Class-map: COPP-ICMP (match-all)
      48211 packets, 49174220 bytes
      5 minute offered rate 3210000 bps, drop rate 3178000 bps
      police:
          cir 32000 bps, bc 1500 bytes
        conformed 412 packets, 420240 bytes; actions:
          transmit
        exceeded 47799 packets, 48753980 bytes; actions:
          drop
```

Pendant le flot, la session SSH d'ADM répond normalement et le voisin OSPF reste `FULL` : chaque type de trafic a sa propre file de jetons. Sur R2, avec `timeout 0`, le *ping* n'attend pas les réponses : son affichage ne veut rien dire, ce sont les compteurs de R1 qui font foi.

### Tâche 11

1. Perdre des paquets de routage, c'est risquer de perdre des voisins et de faire tomber le réseau. On mesure leur débit (pour détecter une anomalie) sans jamais les détruire.
2. Une ligne `deny` signifie « ce paquet n'appartient pas à cette classe » : il est évalué par la classe suivante, puis par `class-default`. Ce n'est **pas** une destruction.
3. Un *policer* en bit/s laisse passer beaucoup de **petits** paquets : 32 kbit/s, c'est 4 paquets de 1 000 octets par seconde, mais 50 paquets de 80 octets. Or c'est le nombre de paquets qui coûte au processeur. Certaines plateformes acceptent des *policers* en paquets par seconde (`police rate <n> pps`).
4. Le **CPPr** (*Control Plane Protection*) découpe le plan de contrôle en sous-interfaces (`host` pour le trafic destiné au routeur, `transit` pour le trafic commuté par logiciel, `cef-exception` pour les exceptions comme les paquets avec options IP ou TTL expiré), chacune avec sa politique. La **MPP** (*Management Plane Protection*) désigne les seules interfaces par lesquelles les protocoles d'administration (SSH, SNMP, HTTP…) sont acceptés.

## Réponses aux questions d'entretien

1. Étendue : au plus près de la **source** du trafic à filtrer, pour le détruire tôt. Standard : au plus près de la **destination**, car elle ne regarde que la source et bloquerait sinon trop de chemins.
2. À nommer des ensembles d'adresses et de services, et à écrire des règles qui se lisent comme une politique. Ajouter un serveur ne change qu'un groupe, pas les règles.
3. Parce qu'IPv6 n'a pas d'ARP : la résolution d'adresses et la détection des routeurs passent par ICMPv6. Et parce que seule la source fragmente : sans *packet-too-big*, les gros paquets disparaissent sans explication.
4. Strict : la route vers la source doit passer par l'interface d'arrivée. Souple : la source doit seulement exister dans la table de routage.
5. La bonne pratique (RFC 2827) qui demande à chaque réseau de ne laisser sortir que des paquets dont la source lui appartient, pour empêcher l'usurpation d'adresses.
6. La partie du routeur qui fait tourner les protocoles (routage, ARP, gestion) sur son processeur. Il est bien moins rapide que le plan de données : un flot de paquets qui lui sont destinés peut le saturer et faire tomber le réseau.
