# Solution · Lab 1.11 · Sécurité L2 : DHCP snooping, DAI et port-security

> Sorties abrégées, données à titre indicatif. Les adresses MAC et IP des PC dépendent de l'ordre des demandes.

Configuration finale : [`configs/solution/SW1.cfg`](configs/solution/SW1.cfg). R1 et PIRATE ne sont pas modifiés, à part l'adresse de PIRATE à la tâche 5.

## Partie 1 : le serveur DHCP pirate

### Tâche 1

```
PC1> show ip
IP/MASK     : 192.168.10.1/24
GATEWAY     : 192.168.10.254
DHCP SERVER : 192.168.10.254

R1# show ip dhcp binding
IP address      Client-ID/              Lease expiration        Type
                Hardware address/
192.168.10.1    0100.5079.6668.00       Dec 01 2026 10:14 AM    Automatic
...
```

### Tâche 2

```
PIRATE(config)# interface Ethernet0/0
PIRATE(config-if)#  no shutdown

PC1> ip dhcp
DDORA IP 192.168.10.1/24 GW 192.168.10.66
PC1> ping 10.255.0.1
```

Le ping échoue : PIRATE n'a aucune route vers `10.255.0.1`. Selon le cas, il renvoie un message ICMP *unreachable* (ligne commençant par `*192.168.10.66`) ou ne répond rien.

PIRATE répond le premier : il ne vérifie pas l'adresse par un ping, alors que R1 le fait (`ip dhcp ping packets`, 2 par défaut). Les postes reçoivent PIRATE comme passerelle et comme serveur DNS. Les risques :
- **déni de service**, ce qu'on observe ici : la box ne sait pas router vers le reste du réseau ;
- **interception** (*man-in-the-middle*), si l'attaquant relaie le trafic : il voit et peut modifier tout ce qui sort des postes ;
- **redirection DNS** vers de faux sites.

### Tâche 3

```
SW1(config)# ip dhcp snooping
SW1(config)# ip dhcp snooping vlan 10
SW1(config)# interface Ethernet0/0
SW1(config-if)#  ip dhcp snooping trust
```

PC1 n'obtient plus d'adresse :

```
R1# debug ip dhcp server packet
DHCPD: inconsistent relay information.
DHCPD: relay information option exists, but giaddr is zero.
```

SW1 a ajouté l'option 82 sans renseigner le *giaddr*. Correction côté switch :

```
SW1(config)# no ip dhcp snooping information option
```

Ou côté serveur, en gardant l'option 82 (utile si le serveur s'en sert pour choisir l'adresse) :

```
R1(config)# ip dhcp relay information trust-all
```

### Tâche 4

```
SW1(config)# interface range Ethernet1/0 - 3
SW1(config-if-range)#  ip dhcp snooping limit rate 10

SW1# show ip dhcp snooping binding
MacAddress          IpAddress        Lease(sec)  Type           VLAN  Interface
------------------  ---------------  ----------  -------------  ----  --------------------
00:50:79:66:68:00   192.168.10.1     86385       dhcp-snooping   10    Ethernet1/0
00:50:79:66:68:01   192.168.10.2     86390       dhcp-snooping   10    Ethernet1/1
00:50:79:66:68:02   192.168.10.3     86392       dhcp-snooping   10    Ethernet1/3
00:50:79:66:68:03   192.168.10.4     86394       dhcp-snooping   10    Ethernet1/3
Total number of bindings: 4

SW1# show ip dhcp snooping statistics
 Packets Dropped From untrusted ports           = 4
```

Sur un port non fiable, le switch jette les messages de **serveur** (OFFER, ACK, NAK). Les offres de PIRATE n'atteignent plus les postes. La limitation de débit protège le processeur du switch contre une attaque par épuisement (*starvation*) : un port qui dépasse la limite passe en err-disabled.

## Partie 2 : l'usurpation ARP

### Tâche 5

```
PIRATE(config)# interface Ethernet0/0
PIRATE(config-if)#  ip address 192.168.10.254 255.255.255.0

R1#
%IP-4-DUPADDR: Duplicate address 192.168.10.254 on Ethernet0/0, sourced by aabb.cc00.0500
```

En prenant l'adresse de la passerelle, PIRATE diffuse un **ARP gratuit** qui associe `192.168.10.254` à sa propre adresse MAC. Les postes qui mettent à jour leur cache ARP lui envoient ensuite le trafic destiné à la passerelle. Les vrais outils d'attaque (`arpspoof`, `ettercap`) renvoient ces ARP en permanence pour garder le contrôle, et relaient le trafic pour rester invisibles.

### Tâche 6

```
SW1(config)# ip arp inspection vlan 10
SW1(config)# interface Ethernet0/0
SW1(config-if)#  ip arp inspection trust

PIRATE(config-if)# shutdown
PIRATE(config-if)# no shutdown

SW1#
%SW_DAI-4-DHCP_SNOOPING_DENY: 1 Invalid ARPs (Req) on Et1/2, vlan 10.([aabb.cc00.0500/192.168.10.254/0000.0000.0000/192.168.10.254/10:21:05 UTC Mon Nov 30 2026])

SW1# show ip arp inspection statistics vlan 10
 Vlan      Forwarded        Dropped     DHCP Drops      ACL Drops
 ----      ---------        -------     ----------      ---------
   10             42              3              3              0
```

L'ARP de PIRATE ne correspond à aucun bail : il est jeté. R1 ne le reçoit plus et ne signale plus de conflit. Les quatre PC, dont les ARP correspondent à leur bail, continuent de fonctionner.

### Tâche 7

R1 est derrière un **port de confiance** : ses ARP ne sont pas inspectés. Pour un équipement à adresse fixe placé sur un port non fiable (imprimante, serveur), on crée une ACL ARP (`arp access-list`) qu'on associe à la DAI avec `ip arp inspection filter`.

Un poste qui a gardé un bail obtenu **avant** l'activation du DHCP snooping n'a pas d'entrée dans la table : ses ARP sont jetés et il perd l'accès au réseau jusqu'au renouvellement de son bail. En production, on active donc le DHCP snooping, on laisse les baux se renouveler (ou on force le renouvellement), et seulement ensuite on active la DAI.

## Partie 3 : port-security

### Tâche 8

```
SW1(config)# interface range Ethernet1/0 - 3
SW1(config-if-range)#  switchport port-security
SW1(config-if-range)#  switchport port-security mac-address sticky
```

Dès que PC4 émet, une deuxième adresse MAC apparaît sur `e1/3` :

```
%PM-4-ERR_DISABLE: psecure-violation error detected on Et1/3, putting Et1/3 in err-disable state
%PORT_SECURITY-2-PSECURE_VIOLATION: Security violation occurred, caused by MAC address 0050.7966.6803 on port Ethernet1/3.

SW1# show port-security interface Ethernet1/3
Port Security              : Enabled
Port Status                : Secure-shutdown
Violation Mode             : Shutdown
Maximum MAC Addresses      : 1
Total MAC Addresses        : 1
Sticky MAC Addresses       : 1
Security Violation Count   : 1

SW1# show interfaces status err-disabled
Port      Name               Status       Reason
Et1/3     Bureau 13          err-disabled psecure-violation
```

PC3 **et** PC4 perdent le réseau : tout le bureau 13 est coupé.

### Tâche 9

```
SW1(config)# interface Ethernet1/3
SW1(config-if)#  switchport port-security maximum 2
SW1(config-if)#  switchport port-security violation restrict
SW1(config-if)#  shutdown
SW1(config-if)#  no shutdown
```

Les deux postes fonctionnent. Un troisième appareil serait ignoré, et chaque trame rejetée incrémenterait `Security Violation Count` en générant un message `%PORT_SECURITY-2-PSECURE_VIOLATION`. Le port reste actif pour les deux postes autorisés.

> Il faut parfois effacer l'adresse *sticky* apprise sur l'ancien réglage : `clear port-security sticky interface Ethernet1/3`.

### Tâche 10

```
SW1(config)# errdisable recovery cause psecure-violation
SW1(config)# errdisable recovery interval 60
```

Un port coupé par port-security repasse en service au bout de 60 s. Si la cause est toujours là, il est de nouveau coupé.

### Tâche 11

```
SW1# show running-config interface Ethernet1/0
interface Ethernet1/0
 switchport access vlan 10
 switchport mode access
 switchport port-security
 switchport port-security mac-address sticky
 switchport port-security mac-address sticky 0050.7966.6800
 ip dhcp snooping limit rate 10
```

Les adresses *sticky* sont écrites dans la **running-config**. Sans `write memory`, elles disparaissent au redémarrage et le switch apprend les premières adresses qui se présentent… peut-être pas les bonnes.

## Partie 4 : tempêtes et faux routeurs IPv6

### Tâche 12

```
SW1(config)#interface range Ethernet1/0 - 3
SW1(config-if-range)# storm-control broadcast level 1.00
SW1(config-if-range)# storm-control action trap
SW1#show storm-control
Interface  Filter State   Upper        Lower        Current
---------  -------------  -----------  -----------  ----------
Et1/0      Forwarding     1.00%        1.00%        0.00%
...
```

Le switch mesure, par intervalle d'une seconde, la part de la bande passante occupée par les diffusions reçues sur le port ; au-delà du seuil haut, il **jette** l'excédent jusqu'à repasser sous le seuil bas (égal au seuil haut si on n'en donne qu'un). `action trap` ajoute une notification (SNMP et journal) ; par défaut, l'excédent est simplement jeté. L'autre action est `shutdown` : le port passe en `err-disabled`. Sur le port du bureau 13, qui alimente un petit switch avec deux postes, une rafale d'un poste couperait le second : on préfère jeter et prévenir. Le même mécanisme existe pour le multicast et l'unicast inconnu (`storm-control multicast`, `storm-control unicast`), avec des seuils en pourcentage, en bits par seconde ou en paquets par seconde.

### Tâche 13

```
SW1(config)#ipv6 nd raguard policy POSTES
SW1(config-nd-raguard)# device-role host
SW1(config)#interface range Ethernet1/0 - 3
SW1(config-if-range)# ipv6 nd raguard attach-policy POSTES
```

```
SW1#show ipv6 nd raguard
Policy POSTES: device-role host, ... attached to Et1/0, Et1/1, Et1/2, Et1/3
```

Un port de rôle *host* jette tout *Router Advertisement* reçu : les annonces de PIRATE sont supprimées et comptées (journal `%SISF-4-PAK_DROP` ou équivalent selon la version), tandis que celles qui arrivent par l'uplink (sans politique, ou avec un rôle *router*) passent. C'est l'équivalent IPv6 du faux serveur DHCP de la partie 1 : en IPv4, un intrus distribue une fausse passerelle par DHCP et on se protège avec le DHCP snooping ; en IPv6, les hôtes apprennent leur passerelle par les RA de n'importe quel voisin, et c'est RA Guard qui tient ce rôle. Le lab 2.30 va plus loin (DHCPv6 Guard, table de liaison, source guard).

## Réponses aux questions d'entretien

1. **Serveur pirate** : l'attaquant répond plus vite que le vrai serveur et s'impose comme passerelle ou DNS (interception, déni de service). **Épuisement** : l'attaquant envoie des milliers de requêtes avec de fausses adresses MAC pour vider le pool du vrai serveur. Souvent, il le fait juste avant de lancer son serveur pirate.
2. Il est autorisé à émettre des messages de **serveur** DHCP. Les ports non fiables ne peuvent émettre que des messages de client, et leurs baux sont enregistrés dans la table.
3. La DAI vérifie la correspondance adresse IP / adresse MAC d'un ARP. La référence de ces correspondances, c'est la table des baux construite par le DHCP snooping.
4. **protect** : rejette les trames en trop, sans rien signaler. **restrict** : les rejette, journalise et compte. **shutdown** : passe le port en err-disabled (défaut).
5. Une adresse MAC apprise dynamiquement puis enregistrée dans la configuration comme si elle avait été saisie à la main. Elle survit à un redémarrage si on sauvegarde.
6. `shutdown` puis `no shutdown` sur l'interface, après avoir supprimé la cause. Ou automatiquement avec `errdisable recovery cause <cause>`.
