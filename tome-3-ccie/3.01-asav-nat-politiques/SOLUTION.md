# Solution · Lab 3.01 · ASAv : interfaces, niveaux de sécurité, NAT et politiques

> Sorties abrégées, données à titre indicatif.

## Partie 1 : interfaces et routage

### Tâche 1

```
interface GigabitEthernet0/0
 nameif outside
 security-level 0
 ip address 203.0.113.2 255.255.255.248
 no shutdown
interface GigabitEthernet0/1
 nameif inside
 security-level 100
 ip address 10.1.1.254 255.255.255.0
 no shutdown
interface GigabitEthernet0/2
 nameif dmz
 security-level 50
 ip address 172.16.50.254 255.255.255.0
 no shutdown
route outside 0.0.0.0 0.0.0.0 203.0.113.1 1
route inside 10.1.0.0 255.255.0.0 10.1.1.1 1

ASA# show nameif
Interface                Name                     Security
GigabitEthernet0/0       outside                    0
GigabitEthernet0/1       inside                   100
GigabitEthernet0/2       dmz                       50
```

Sur un ASA, une interface sans `nameif` n'existe pas pour le trafic : toutes les commandes (routes, ACL, NAT, SSH) désignent les interfaces par leur **nom**. Le nom `inside` reçoit d'office le niveau 100, les autres 0.

### Tâche 2

```
ASA# packet-tracer input inside icmp 10.1.10.10 8 0 198.51.100.1
Phase: 1  Type: ROUTE-LOOKUP   Result: ALLOW   ... egress interface is outside
Phase: 2  Type: ACCESS-LIST    Result: ALLOW   Implicit Rule
Phase: 3  Type: NAT            Result: ALLOW   (pas de règle : l'adresse n'est pas traduite)
...
Result: input-interface: inside ... Action: allow
```

Le paquet **sort**, mais :

1. sans NAT, il part avec la source `10.1.10.10` : INET n'a aucune route vers ce réseau privé, la réponse ne revient jamais ;
2. même avec la NAT, l'ASA ne suit pas ICMP par défaut : l'*echo-reply* qui revient sur `outside` (niveau 0) ne correspond à aucune connexion, et rien ne l'autorise. Il est détruit (`%ASA-3-106014: Deny inbound icmp src outside:198.51.100.1 dst inside:... (type 0, code 0)`).

## Partie 2 : la NAT

### Tâche 3

```
object network LAN-INTERNE
 subnet 10.1.0.0 255.255.0.0
 nat (inside,outside) dynamic interface
object network RES-DMZ
 subnet 172.16.50.0 255.255.255.0
 nat (dmz,outside) dynamic interface

ADM# telnet 198.51.100.1 80
Trying 198.51.100.1, 80 ... Open

ASA# show xlate
TCP PAT from inside:10.1.20.20/43211 to outside:203.0.113.2/43211 flags ri idle 0:00:04 timeout 0:00:30
ASA# show conn
TCP outside  198.51.100.1:80 inside  10.1.20.20:43211, idle 0:00:03, bytes 0, flags UIO
```

TCP fonctionne : la connexion est suivie, les retours sont autorisés. Le *ping* échoue toujours : c'est le second problème de la tâche 2.

### Tâche 4

```
policy-map global_policy
 class inspection_default
  inspect icmp

PC-IN> ping 198.51.100.1
84 bytes from 198.51.100.1 icmp_seq=1 ttl=254 time=2.114 ms
```

Avec `inspect icmp`, l'ASA crée une **connexion** pour chaque *echo-request* (adresses, identifiant, numéro de séquence) et n'autorise que l'*echo-reply* correspondant, une seule fois. C'est le comportement à états, étendu à ICMP. Les messages d'erreur ICMP liés à une connexion existante (*unreachable*, *time-exceeded*) sont gérés par `inspect icmp error`.

### Tâche 5

```
object network SRV-WEB
 host 172.16.50.10
 nat (dmz,outside) static 203.0.113.3
access-list OUTSIDE-IN extended permit tcp any object SRV-WEB eq www
access-list OUTSIDE-IN extended permit icmp any object SRV-WEB echo
access-group OUTSIDE-IN in interface outside

INET# telnet 203.0.113.3 80 /source-interface Loopback1
Trying 203.0.113.3, 80 ... Open
INET# show arp | include 203.0.113
Internet  203.0.113.2            5   5000.0003.0000  ARPA   Ethernet0/0
Internet  203.0.113.3            1   5000.0003.0000  ARPA   Ethernet0/0
```

L'ACL vise l'adresse **réelle** `172.16.50.10` (l'objet `SRV-WEB`) : depuis la version 8.3, la NAT de destination (*un-NAT*) a lieu **avant** le contrôle de l'ACL. Avantage : l'ACL ne change pas si l'adresse publique change. Pour `203.0.113.3`, l'ASA répond aux requêtes ARP avec sa propre MAC (**proxy ARP**), puisque l'adresse est dans le sous-réseau de son interface `outside` : INET n'a besoin d'aucune route.

### Tâche 6

```
object network PARTENAIRE
 subnet 198.51.100.0 255.255.255.0
object network IP-PARTENAIRE
 host 203.0.113.4
nat (inside,outside) source dynamic LAN-INTERNE IP-PARTENAIRE destination static PARTENAIRE PARTENAIRE

ASA# show xlate
TCP PAT from inside:10.1.20.20/27103 to outside:203.0.113.4/27103 flags ri idle 0:00:02 timeout 0:00:30

ASA# show nat detail
Manual NAT Policies (Section 1)
1 (inside) to (outside) source dynamic LAN-INTERNE IP-PARTENAIRE destination static PARTENAIRE PARTENAIRE
    translate_hits = 3, untranslate_hits = 3
Auto NAT Policies (Section 2)
1 (dmz) to (outside) source static SRV-WEB 203.0.113.3
2 (inside) to (outside) source dynamic LAN-INTERNE interface
3 (dmz) to (outside) source dynamic RES-DMZ interface
```

L'ASA évalue :

1. **Section 1** : la NAT manuelle (*twice NAT*), dans l'ordre où elle est écrite. Elle peut tenir compte de la **destination** : ici, seulement vers le partenaire.
2. **Section 2** : la NAT d'objet (*auto NAT*), triée automatiquement : statiques d'abord, puis dynamiques, des préfixes les plus longs aux plus courts.
3. **Section 3** : la NAT manuelle placée `after-auto`.

Vers `198.51.100.0/24`, la règle de la section 1 l'emporte : la source devient `203.0.113.4`.

## Partie 3 : les politiques

### Tâche 7

| Test | Résultat | Raison |
|---|---|---|
| ADM → WEB, TCP 80 | Passe | De 100 vers 50 : un niveau **plus élevé** vers un niveau plus bas est autorisé par défaut |
| WEB → PC-IN, TCP 23 | Bloqué | De 50 vers 100 : refusé par défaut |
| WEB → Internet, *ping* | Passe (avec la PAT et l'inspection) | De 50 vers 0 |

Les niveaux de sécurité ne s'appliquent que tant qu'aucune ACL n'est liée à l'interface d'entrée : dès qu'une ACL est appliquée, c'est elle seule qui décide (avec son refus implicite final).

### Tâche 8

```
access-list DMZ-IN extended permit udp object SRV-WEB object NTP-INTERNE eq ntp
access-list DMZ-IN extended deny ip any object LAN-INTERNE log
access-list DMZ-IN extended permit tcp object SRV-WEB any eq www
access-list DMZ-IN extended permit tcp object SRV-WEB any eq https
access-list DMZ-IN extended deny ip any any log
access-group DMZ-IN in interface dmz

WEB# show ntp associations
  address         ref clock       st   when   poll reach  delay  offset   disp
*~10.1.1.1        .LOCL.           4     12     64   377  1.401   0.211  0.502
```

L'ordre compte : l'exception NTP **avant** le refus vers l'intérieur, puis l'accès web vers Internet. Comme `any` comprend aussi l'intérieur, la ligne `deny ip any object LAN-INTERNE` empêche le serveur d'ouvrir des connexions HTTP vers les postes.

### Tâche 9

```
ASA# packet-tracer input outside tcp 198.51.100.1 12345 203.0.113.3 80
Phase: 1  Type: UN-NAT        Result: ALLOW   NAT divert to egress interface dmz, Untranslate 203.0.113.3/80 to 172.16.50.10/80
Phase: 2  Type: ACCESS-LIST   Result: ALLOW   access-group OUTSIDE-IN in interface outside
Phase: 3  Type: NAT           Result: ALLOW   Static translate 172.16.50.10/80 to 203.0.113.3/80
Phase: 4  Type: INSPECT ...
Phase: n  Type: FLOW-CREATION Result: ALLOW   New flow created with id 112
Action: allow

ASA# packet-tracer input outside tcp 198.51.100.1 12345 203.0.113.3 22
Phase: 1  Type: UN-NAT        Result: ALLOW
Phase: 2  Type: ACCESS-LIST   Result: DROP    Implicit Rule
Action: drop
Drop-reason: (acl-drop) Flow is denied by configured rule

ASA# packet-tracer input dmz tcp 172.16.50.10 12345 10.1.10.10 23
Phase: 1  Type: ROUTE-LOOKUP  Result: ALLOW   egress interface is inside
Phase: 2  Type: ACCESS-LIST   Result: DROP    access-list DMZ-IN extended deny ip any object LAN-INTERNE log
Action: drop
```

`packet-tracer` simule un paquet à travers **toute** la chaîne de traitement (routage, NAT, ACL, inspection, VPN…) et indique la phase et la règle exactes qui décident. C'est le premier réflexe de dépannage sur un ASA.

### Tâche 10

```
ASA# capture CAP-WEB interface outside match tcp host 198.51.100.1 host 203.0.113.3 eq www
INET# telnet 203.0.113.3 80 /source-interface Loopback1
ASA# show capture CAP-WEB
3 packets captured
   1: 10:42:11.120531  198.51.100.1.21341 > 203.0.113.3.80: S 1245161:1245161(0) win 4128 <mss 536>
   2: 10:42:11.121813  203.0.113.3.80 > 198.51.100.1.21341: S 4123519:4123519(0) ack 1245162 win 4128 <mss 1380>
   3: 10:42:11.123012  198.51.100.1.21341 > 203.0.113.3.80: . ack 4123520 win 4128
ASA# copy /pcap capture:CAP-WEB tftp://10.1.20.20/cap-web.pcap
ASA# no capture CAP-WEB
```

La capture voit les paquets **sur l'interface**, avant ou après la NAT selon le sens : sur `outside`, on voit l'adresse publique. On peut aussi l'ouvrir dans un navigateur (`https://<asa>/admin/capture/CAP-WEB/pcap`) si l'accès HTTPS est configuré.

## Partie 4 : administration et durcissement

### Tâche 11

```
aaa authentication ssh console LOCAL
ssh version 2
ssh 10.1.20.0 255.255.255.0 inside
ssh timeout 10
crypto key generate rsa modulus 2048
logging enable
logging timestamp
logging buffered informational
ntp server 10.1.1.1 source inside
ip verify reverse-path interface outside

ADM# ssh -l admin 10.1.1.254
Password:
ASA>
```

### Tâche 12

- **Mode routé** : l'ASA est un saut IP (chaque interface dans un sous-réseau, routage, NAT). **Mode transparent** : l'ASA est un pont de couche 2 invisible (même sous-réseau des deux côtés), qui filtre sans changer l'adressage : utile pour insérer un pare-feu dans un réseau existant sans le renuméroter.
- **Contextes multiples** : un ASA physique découpé en pare-feu virtuels indépendants (configuration, interfaces, administrateurs), pour plusieurs clients ou services.
- **Comparaison** :

| | ASA | FTD (Firepower) | FortiGate | ZBFW (IOS-XE) |
|---|---|---|---|---|
| Nature | Pare-feu à états | NGFW (moteur Snort) | NGFW | Pare-feu à états intégré au routeur |
| Administration | CLI, ASDM | FMC ou FDM (graphique) | CLI, interface web, FortiManager | CLI |
| Points forts | Maturité, VPN d'accès distant (AnyConnect), CLI connue | IPS, identification des applications, intégration Cisco | Performances (puces dédiées), SD-WAN, rapport qualité-prix | Pas d'équipement en plus |

## Réponses aux questions d'entretien

1. Un niveau de 0 (le moins fiable) à 100 (le plus fiable) par interface. Sans ACL, le trafic va librement d'un niveau élevé vers un niveau bas, pas l'inverse. Entre deux interfaces de même niveau, tout est refusé, sauf avec `same-security-traffic permit inter-interface`.
2. *Object NAT* : définie dans un objet réseau, ne considère que la source, triée automatiquement. *Twice NAT* : manuelle, peut traduire la source **et** la destination, ou dépendre de la destination, et s'évalue dans l'ordre écrit. Ordre : section 1 (manuelle), section 2 (objet), section 3 (manuelle `after-auto`).
3. Parce que la traduction de destination a lieu avant l'ACL (depuis 8.3) : la règle reste vraie quelle que soit l'adresse publique.
4. Parce qu'ICMP n'est pas inspecté par défaut : la réponse n'est rattachée à aucune connexion et l'interface `outside` (niveau 0) la refuse.
5. Une simulation complète et explicite : la phase et la règle qui autorisent ou bloquent, sans générer de vrai trafic.
6. Routé : le cas général, avec NAT et routage. Transparent : insérer un filtrage sans changer l'adressage, ou filtrer du trafic non IP.
