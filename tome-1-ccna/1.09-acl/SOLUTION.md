# Solution · Lab 1.09 · Listes de contrôle d'accès IPv4

> Sorties abrégées, données à titre indicatif.

Configurations finales : [`R1.cfg`](configs/solution/R1.cfg) et [`R2.cfg`](configs/solution/R2.cfg).

## Partie 1 : ACL standard

### Tâche 1

Avant toute ACL, tout passe : les quatre pings répondent et `telnet 192.168.2.10 80` comme `telnet 192.168.2.10 23` ouvrent la connexion (ou sont refusés par le serveur, ce qui prouve aussi que le paquet est arrivé). Note ces résultats : c'est ta référence pour mesurer l'effet de chaque ACL.

### Tâche 2 : le mauvais placement

```
R1(config)# access-list 10 deny host 192.168.1.20
R1(config)# access-list 10 permit any
R1(config)# interface Ethernet0/0
R1(config-if)#  ip access-group 10 in
```

```
PC2> ping 192.168.2.10
*192.168.1.254 icmp_seq=1 ttl=255 time=0.9 ms (ICMP type:3, code:13, Communication administratively prohibited)
PC2> ping 192.168.3.10
*192.168.1.254 icmp_seq=1 ttl=255 time=0.8 ms (ICMP type:3, code:13, Communication administratively prohibited)
```

PC2 perd **aussi** le partenaire. Une ACL standard ne regarde que l'adresse source : posée près de la source, elle coupe cette source de tout le réseau.

### Tâche 3 : le bon placement

```
R1(config)# interface Ethernet0/0
R1(config-if)#  no ip access-group 10 in
R1(config)# no access-list 10

R2(config)# access-list 10 deny host 192.168.1.20
R2(config)# access-list 10 permit any
R2(config)# interface Ethernet0/0
R2(config-if)#  ip access-group 10 out
```

PC2 est refusé vers SRV1 (le message vient maintenant de R2, `*10.1.2.2 … code:13`) et joint toujours PC3. Tout le reste passe.

```
R2# show access-lists 10
Standard IP access list 10
    10 deny   192.168.1.20 (4 matches)
    20 permit any (12 matches)
```

> Le `permit any` final est indispensable. Sans lui, le refus implicite bloquerait aussi PC1 vers le LAN serveurs.

### Tâche 4

```
R2(config)# interface Ethernet0/0
R2(config-if)#  no ip access-group 10 out
R2(config)# no access-list 10
```

Retire toujours l'ACL de l'interface **avant** de la supprimer. Sur IOS, une interface qui référence une ACL inexistante laisse tout passer. Sur d'autres plateformes, elle bloque tout.

## Partie 2 : ACL étendue nommée

### Tâche 5

```
R1(config)# ip access-list extended LAN1-VERS-SERVEURS
R1(config-ext-nacl)#  permit ip host 192.168.1.10 host 192.168.2.10
R1(config-ext-nacl)#  permit tcp 192.168.1.0 0.0.0.255 host 192.168.2.10 eq www
R1(config-ext-nacl)#  permit icmp 192.168.1.0 0.0.0.255 host 192.168.2.10 echo
R1(config-ext-nacl)#  deny ip any 192.168.2.0 0.0.0.255 log
R1(config-ext-nacl)#  permit ip any any
R1(config)# interface Ethernet0/0
R1(config-if)#  ip access-group LAN1-VERS-SERVEURS in
```

Une ACL étendue se place **au plus près de la source** (entrée de R1 e0/0). Le trafic refusé ne traverse pas inutilement le réseau.

```
PC2> ping 192.168.2.10 -P 6 -p 80
Connect   80@192.168.2.10 seq=1 ttl=62 time=2.4 ms
PC2> ping 192.168.2.10 -P 6 -p 23
*192.168.1.254 tcp_seq=1 ttl=255 time=0.9 ms (ICMP type:3, code:13, Communication administratively prohibited)
PC1> ping 192.168.2.10 -P 6 -p 23
Connect   23@192.168.2.10 seq=1 ttl=62 time=2.1 ms
```

La ligne `echo` n'autorise que les requêtes. Les réponses (*echo-reply*) reviennent par R1 e0/1 et ne traversent pas cette ACL.

### Tâche 6

```
%SEC-6-IPACCESSLOGP: list LAN1-VERS-SERVEURS denied tcp 192.168.1.20(23561) -> 192.168.2.10(23), 1 packet
```

Le message donne le nom de l'ACL, l'action, le protocole, les adresses et les ports. IOS **ne journalise pas chaque paquet** : il émet un premier message, puis un résumé toutes les 5 minutes environ (`… 3 packets`). Cela protège le CPU en cas d'attaque.

### Tâche 7

```
R1(config)# ip access-list extended LAN1-VERS-SERVEURS
R1(config-ext-nacl)#  permit tcp 192.168.1.0 0.0.0.255 host 192.168.2.10 eq 443
R1# show ip access-lists LAN1-VERS-SERVEURS
    10 permit ip host 192.168.1.10 host 192.168.2.10
    20 permit tcp 192.168.1.0 0.0.0.255 host 192.168.2.10 eq www
    30 permit icmp 192.168.1.0 0.0.0.255 host 192.168.2.10 echo
    40 deny ip any 192.168.2.0 0.0.0.255 log
    50 permit ip any any
    60 permit tcp 192.168.1.0 0.0.0.255 host 192.168.2.10 eq 443
```

La ligne arrive en 60, **après** le `deny` de la ligne 40 : elle ne sera jamais atteinte. Correction :

```
R1(config)# ip access-list extended LAN1-VERS-SERVEURS
R1(config-ext-nacl)#  no 60
R1(config-ext-nacl)#  25 permit tcp 192.168.1.0 0.0.0.255 host 192.168.2.10 eq 443
R1(config)# ip access-list resequence LAN1-VERS-SERVEURS 10 10
```

Résultat : lignes 10 à 60 dans l'ordre de la [configuration finale](configs/solution/R1.cfg).

```
PC2> ping 192.168.2.10 -P 6 -p 443
192.168.2.10 tcp_seq=1 ttl=62 time=2.0 ms (flags:0x14, <A R>)
```

La réponse est un **RST envoyé par SRV1** (`192.168.2.10`, plus de `*` ni d'ICMP code 13) : le paquet a franchi l'ACL. SRV1 n'a simplement aucun service HTTPS. Savoir distinguer « filtré » de « fermé » est essentiel en dépannage.

## Partie 3 : protéger l'administration

### Tâche 8

```
R2(config)# ip access-list standard VTY-ADMIN
R2(config-std-nacl)#  permit host 192.168.1.10
R2(config-std-nacl)#  permit host 10.255.0.1
R2(config-std-nacl)#  deny any log
R2(config)# line vty 0 4
R2(config-line)#  access-class VTY-ADMIN in
```

```
R1# telnet 10.255.0.2 /source-interface Loopback0
Trying 10.255.0.2 ... Open
User Access Verification
Password:

R1# telnet 10.255.0.2
Trying 10.255.0.2 ...
% Connection refused by remote host
```

Sans option, R1 utilise comme source l'adresse de l'interface de sortie (`10.1.2.1`), qui n'est pas autorisée.

`access-class` filtre **l'accès aux lignes VTY**, quelle que soit l'interface et l'adresse de R2 visée (Loopback0, e0/0, e0/1…). Avec des ACL d'interface, il faudrait couvrir chaque interface et chaque adresse, et le trafic de transit serait aussi concerné.

## Partie 4 : filtrer un lien de cœur

### Tâche 9

Première version, qui suit les règles à la lettre :

```
R2(config)# ip access-list extended DEPUIS-R1
R2(config-ext-nacl)#  permit ip 192.168.1.0 0.0.0.255 any
R2(config-ext-nacl)#  permit tcp host 10.255.0.1 host 10.255.0.2 eq telnet
R2(config-ext-nacl)#  deny ip any any log
R2(config)# interface Ethernet0/1
R2(config-if)#  ip access-group DEPUIS-R1 in
```

Moins de 40 secondes plus tard :

```
%SEC-6-IPACCESSLOGNP: list DEPUIS-R1 denied 89 10.1.2.1 -> 224.0.0.5, 1 packet
%OSPF-5-ADJCHG: Process 1, Nbr 10.255.0.1 on Ethernet0/1 from FULL to DOWN, Neighbor Down: Dead timer expired
```

Les *hellos* OSPF de R1 (protocole **89**, vers `224.0.0.5`) sont refusés par le `deny` final. L'adjacence tombe, R2 perd les routes vers le LAN utilisateurs et la Loopback0 de R1 : **plus rien ne passe**, alors que la règle voulait justement autoriser ce LAN. Correction :

```
R2(config)# ip access-list extended DEPUIS-R1
R2(config-ext-nacl)#  5 permit ospf host 10.1.2.1 any
```

L'adjacence remonte au *hello* suivant. Sur un lien entre routeurs, pense toujours au trafic de contrôle : protocoles de routage, BFD, HSRP, ARP (non filtré par une ACL IP), etc.

### Tâche 10

- **PC1 → `10.255.0.1`** : oui. Le paquet passe par R1 e0/0 (autorisé par la ligne 60 de `LAN1-VERS-SERVEURS`) et la réponse reste sur R1.
- **PC3 → `10.255.0.1`** : non. La requête traverse R2 sans problème, mais la **réponse** de R1, de source `10.255.0.1`, entre dans R2 par e0/1 : elle n'est pas autorisée par `DEPUIS-R1` et elle est journalisée. Une ACL IOS ne garde aucune trace des sessions : chaque sens d'un échange doit être autorisé. Seul un pare-feu à états (ou une ACL réflexive, ZBF) suit les sessions.

### Tâche 11

`write memory` (ou `copy running-config startup-config`) sur chaque équipement modifié, puis **Export CFG** dans EVE pour qu'un Wipe te rende cet état final.

## Réponses aux questions d'entretien

1. La **standard** ne filtre que sur l'adresse source : on la place près de la destination. L'**étendue** filtre sur la source, la destination, le protocole et les ports : on la place près de la source.
2. **Une par protocole (IPv4, IPv6), par sens (in, out), par interface.**
3. `deny ip any any`, le refus implicite. On ajoute souvent un `deny ip any any log` explicite pour voir ce qui est refusé.
4. **Non** : une ACL sortante ne s'applique qu'au trafic qui traverse le routeur, pas à celui qu'il génère.
5. Avec les **numéros de séquence** : `ip access-list extended NOM`, puis `no <n°>` ou `<n°> permit …`. La modification s'applique ligne par ligne, sans fenêtre où l'ACL est vide.
6. `0.0.0.255` : les 24 premiers bits doivent correspondre, le dernier octet est libre (un /24). `0.0.1.255` : un /23, par exemple `192.168.0.0 0.0.1.255` pour `192.168.0.0` à `192.168.1.255`.
