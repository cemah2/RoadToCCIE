# Solution · Lab 1.08 · NAT statique, NAT dynamique et PAT

> Sorties abrégées, données à titre indicatif.

Configuration finale (fin de partie 4) : [`configs/solution/R1.cfg`](configs/solution/R1.cfg).

## Partie 1

### Tâche 1

```
ISP# debug ip icmp
ICMP: echo reply sent, src 198.51.100.1, dst 192.168.1.1, topology BASE, dscp 0 topoid 0
ISP# show ip route 192.168.1.1
% Network not in table
```

La requête arrive bien sur l'ISP (R1 la route par sa route par défaut). L'ISP n'a en revanche **aucune route** vers 192.168.1.0/24 : la réponse est jetée. Selon la version, le debug affiche l'envoi ou un échec de routage. Les blocs RFC 1918 (10/8, 172.16/12, 192.168/16) peuvent être réutilisés par tout le monde : aucun opérateur ne les route.

### Tâches 2 et 3

```
R1(config)# interface Ethernet0/0
R1(config-if)#  ip nat inside
R1(config)# interface Ethernet0/2
R1(config-if)#  ip nat inside
R1(config)# interface Ethernet0/1
R1(config-if)#  ip nat outside
R1(config)# ip nat inside source static 172.16.100.10 203.0.113.6

ISP# telnet 203.0.113.6 80
Trying 203.0.113.6, 80 ... Open
GET / HTTP/1.0

HTTP/1.1 401 Unauthorized        <- ou 200 OK selon la version : le serveur a répondu
```

R1 répond aux requêtes ARP pour 203.0.113.6 sur e0/1, car l'adresse est dans le réseau de l'interface. Une NAT statique fonctionne **dans les deux sens** : l'extérieur peut initier une connexion vers SRV1, et SRV1 sort avec 203.0.113.6.

## Partie 2

### Tâche 4

```
R1(config)# ip access-list standard NAT-LAN
R1(config-std-nacl)#  permit 192.168.1.0 0.0.0.255
R1(config)# ip nat pool POOL-INTERNET 203.0.113.3 203.0.113.5 prefix-length 29
R1(config)# ip nat inside source list NAT-LAN pool POOL-INTERNET
```

L'ACL ne filtre rien : elle **sélectionne** le trafic à traduire.

### Tâche 5

```
R1# show ip nat translations
Pro Inside global      Inside local       Outside local      Outside global
--- 203.0.113.3        192.168.1.1        ---                ---
--- 203.0.113.4        192.168.1.2        ---                ---
--- 203.0.113.5        192.168.1.3        ---                ---
--- 203.0.113.6        172.16.100.10      ---                ---

R1# show ip nat statistics
...
Hits: 45  Misses: 6
...
 pool POOL-INTERNET: id 1, netmask 255.255.255.248
        start 203.0.113.3 end 203.0.113.5
        type generic, total addresses 3, allocated 3 (100%), misses 4
```

Le pool est épuisé : SW1 ne trouve pas d'adresse libre et ses paquets sont jetés (*misses*). En NAT dynamique simple, une adresse publique reste attribuée à un hôte tant que la traduction n'a pas expiré (24 h par défaut pour l'entrée « simple »). `clear ip nat translation *` libère les adresses, et SW1 peut sortir.

## Partie 3

### Tâche 6

```
R1(config)# no ip nat inside source list NAT-LAN pool POOL-INTERNET
R1(config)# ip nat inside source list NAT-LAN pool POOL-INTERNET overload

R1# show ip nat translations
Pro  Inside global       Inside local       Outside local      Outside global
icmp 203.0.113.3:1       192.168.1.1:1      198.51.100.1:1     198.51.100.1:1
icmp 203.0.113.3:2       192.168.1.2:1      198.51.100.1:1     198.51.100.1:2
icmp 203.0.113.3:3       192.168.1.3:1      198.51.100.1:1     198.51.100.1:3
icmp 203.0.113.3:4       192.168.1.253:0    198.51.100.1:0     198.51.100.1:4
```

> Si IOS refuse de supprimer la règle (« dynamic mapping in use »), fais d'abord `clear ip nat translation *`.

Tous les hôtes partagent la **même adresse publique**. Le PAT distingue les flux par le **port source** (TCP/UDP) ou l'**identifiant** (ICMP), qu'il réécrit au besoin. Les quatre hôtes sortent.

## Partie 4

### Tâche 7

```
R1(config)# no ip nat inside source static 172.16.100.10 203.0.113.6
R1(config)# no ip nat inside source list NAT-LAN pool POOL-INTERNET overload
R1(config)# no ip nat pool POOL-INTERNET
R1(config)# no ip access-list standard NAT-LAN
R1(config)# ip access-list standard NAT-INTERNE
R1(config-std-nacl)#  permit 192.168.1.0 0.0.0.255
R1(config-std-nacl)#  permit 172.16.100.0 0.0.0.255
R1(config)# ip nat inside source list NAT-INTERNE interface Ethernet0/1 overload
R1(config)# ip nat inside source static tcp 172.16.100.10 80 interface Ethernet0/1 8080
```

```
ISP# telnet 203.0.113.2 8080
Trying 203.0.113.2, 8080 ... Open

R1# show ip nat translations
Pro  Inside global      Inside local       Outside local      Outside global
tcp  203.0.113.2:8080   172.16.100.10:80   ---                ---
tcp  203.0.113.2:8080   172.16.100.10:80   203.0.113.1:51234  203.0.113.1:51234
icmp 203.0.113.2:1      192.168.1.1:1      198.51.100.1:1     198.51.100.1:1
```

C'est la configuration typique d'une box ou d'un petit site : une seule adresse publique, du PAT pour tout le monde et des redirections de ports pour les services publiés. L'option `interface` suit automatiquement l'adresse de l'interface, même si elle change (adresse DHCP de l'opérateur).

## Partie 5

### Tâche 8

```
R1(config)# interface Ethernet0/0
R1(config-if)#  ip nat outside

R1# debug ip nat
(rien pour le trafic de PC1)
```

PC1 ne sort plus : son trafic entre par une interface *outside* et sort par une autre interface *outside*. La règle `inside source` ne s'applique qu'au trafic qui va d'une interface inside vers une interface outside, donc aucune traduction n'a lieu. Le paquet part avec son adresse privée et la réponse ne revient jamais. `debug ip nat` ne montre aucune ligne pour ces paquets : **l'absence de traduction est le symptôme**. Méthode de dépannage : (1) interfaces inside et outside, (2) ACL de sélection (`show access-lists`, les compteurs augmentent-ils ?), (3) règle `ip nat inside source`, (4) routage de retour vers l'adresse publique.

### Tâche 9

`write memory` (ou `copy running-config startup-config`) sur chaque équipement modifié, puis **Export CFG** dans EVE pour qu'un Wipe te rende cet état final.

## Réponses aux questions d'entretien

1. **Statique** : correspondance fixe 1:1, dans les deux sens (publier un serveur). **Dynamique** : 1:1 temporaire, piochée dans un pool, uniquement à l'initiative de l'intérieur. **PAT** : N:1, plusieurs hôtes derrière une seule adresse, distingués par les ports.
2. **Inside local** : l'adresse réelle de l'hôte interne, telle que configurée sur l'hôte. **Inside global** : l'adresse qui représente cet hôte vu de l'extérieur.
3. Par le couple **adresse + port source** (ou identifiant ICMP), que le routeur réécrit au besoin pour garantir l'unicité, et qu'il conserve dans sa table de traductions.
4. Ces protocoles transportent des adresses IP **dans leurs données applicatives** (FTP en mode PORT, SIP/SDP), ou protègent l'en-tête par une signature (IPsec AH, ESP sans encapsulation UDP). La NAT doit alors inspecter le contenu (ALG) ou le protocole doit s'adapter (NAT-T, UDP 4500).
5. **Non**, ce n'est pas un pare-feu. Le PAT a un effet de bord protecteur (pas de connexion entrante sans traduction existante), mais il ne filtre ni n'inspecte rien. Une redirection de port expose le service sans aucun contrôle. La sécurité vient des ACL et des pare-feu (labs 1.09 et Tome 3).
