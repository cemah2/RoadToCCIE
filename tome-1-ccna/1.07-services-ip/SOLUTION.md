# Solution · Lab 1.07 · Services IP

> Sorties abrégées, données à titre indicatif.

Configurations finales : [`configs/solution/`](configs/solution/), dont l'extrait rsyslog de LNX1 ([`LNX1-rsyslog.conf`](configs/solution/LNX1-rsyslog.conf)).

## Partie 1 : DHCP

### Tâche 1 (R1)

```
ip dhcp excluded-address 192.168.10.200 192.168.10.254
!
ip dhcp pool VLAN10-UTILISATEURS
 network 192.168.10.0 255.255.255.0
 default-router 192.168.10.254
 dns-server 10.255.0.2
 domain-name netcorp.lab
 lease 1
```

Les exclusions se configurent **en mode global**, en dehors du pool. Le serveur ne distribue jamais une adresse exclue. Il vérifie aussi par un ping qu'une adresse est libre avant de la proposer ; en cas de réponse, il la classe dans `show ip dhcp conflict`.

### Tâche 2

```
PC1> ip dhcp
DDORA IP 192.168.10.1/24 GW 192.168.10.254

PC1> show ip
IP/MASK     : 192.168.10.1/24
GATEWAY     : 192.168.10.254
DNS         : 10.255.0.2
DOMAIN NAME : netcorp.lab
LEASE       : 86397

R1# show ip dhcp binding
IP address      Client-ID/Hardware address  Lease expiration      Type
192.168.10.1    0100.5079.6668.00           Dec 01 2026 ...        Automatic
192.168.10.2    0100.5079.6668.01           ...                    Automatic
```

`DDORA` dans VPCS résume l'échange : **D**iscover, **O**ffer, **R**equest, **A**ck.

### Tâche 3

Le Discover de PC3 est une **diffusion** (destination 255.255.255.255) : elle ne franchit pas le routeur R1. R2 ne la reçoit jamais, quel que soit son pool.

### Tâche 4

```
R1(config)# interface Ethernet0/0.20
R1(config-subif)#  ip helper-address 10.255.0.2
```

R1 reçoit la diffusion sur e0/0.20, la retransmet **en unicast** à 10.255.0.2 et inscrit dans le champ **giaddr** l'adresse de l'interface de réception : 192.168.20.254. R2 choisit le pool dont le réseau contient le giaddr (VLAN20-LABO) et répond au relais, qui transmet la réponse au client. Pour que ça marche, R2 doit avoir une route vers 192.168.20.0/24 (ici, OSPF).

> `ip helper-address` relaie aussi par défaut d'autres protocoles UDP diffusés (TFTP, DNS, TACACS, NetBIOS…). On peut restreindre la liste avec `no ip forward-protocol udp …`.

### Tâche 5

Avec toute la plage exclue, le client n'obtient rien. VPCS affiche `DDD` puis `Can't find dhcp server` : il n'a reçu aucune offre. Le diagnostic se fait sur le serveur :

```
R1# debug ip dhcp server events
DHCPD: Sending notification of DISCOVER: ...
DHCPD: there is no address pool for 192.168.10.254.        <- ou "no free address"
R1# show ip dhcp pool
 Total addresses  : 254
 Leased addresses : 0
 Excluded addresses : 254
```

Rétablis avec `no ip dhcp excluded-address 192.168.10.1 192.168.10.254` (l'exclusion d'origine .200 à .254 reste). Méthode : côté client, vérifie qu'une offre arrive (DDD sans O = pas d'offre). Côté réseau, vérifie le relais et le routage de retour. Côté serveur, vérifie le pool, les exclusions et `show ip dhcp conflict`.

## Partie 2 : DNS

### Tâche 6 (R2)

```
ip dns server
ip domain lookup
ip domain name netcorp.lab
ip host r1.netcorp.lab 10.255.0.1
ip host r2.netcorp.lab 10.255.0.2
ip host sw1.netcorp.lab 192.168.10.253
ip host syslog.netcorp.lab 192.168.100.10
```

### Tâche 7 (R1)

```
ip domain lookup
ip domain name netcorp.lab
ip name-server 10.255.0.2

R1# ping syslog
Translating "syslog"...domain server (10.255.0.2) [OK]
!!!!!
```

`ip domain name` fournit le suffixe ajouté aux noms courts : `syslog` devient `syslog.netcorp.lab`. Depuis VPCS, `ping syslog.netcorp.lab` utilise le DNS reçu par DHCP.

### Tâche 8

Avec la résolution active, toute faute de frappe dans une commande inconnue (par exemple `sh9w run`) est interprétée comme un nom d'hôte à joindre par telnet. Le routeur tente alors de le résoudre, et la console reste bloquée plusieurs secondes. On limite ce comportement avec `transport preferred none` sous `line con 0` et `line vty 0 4`, tout en gardant la résolution pour les commandes `ping` et `traceroute`.

## Partie 3 : NTP et horloge

### Tâches 9 et 10

```
! Tous les équipements
clock timezone CET 1 0
clock summer-time CEST recurring last Sun Mar 2:00 last Sun Oct 3:00

! R2 (en mode privilégié, puis en configuration)
R2# clock set 15:00:00 30 Nov 2026
R2(config)# ntp authentication-key 1 md5 NtpNetCorp
R2(config)# ntp authenticate
R2(config)# ntp trusted-key 1
R2(config)# ntp source Loopback0
R2(config)# ntp master 3

! R1 (et SW1 sans "ntp source")
R1(config)# ntp authentication-key 1 md5 NtpNetCorp
R1(config)# ntp authenticate
R1(config)# ntp trusted-key 1
R1(config)# ntp source Loopback0
R1(config)# ntp server 10.255.0.2 key 1
```

```
R1# show ntp associations
  address         ref clock       st   when   poll reach  delay  offset   disp
*~10.255.0.2      127.127.1.1      3     12     64   377  1.002  -0.512  1.950
 * sys.peer, # selected, + candidate, - outlyer, x falseticker, ~ configured

R1# show ntp status
Clock is synchronized, stratum 4, reference is 10.255.0.2
```

La synchronisation demande **plusieurs échanges**, de quelques minutes à une dizaine. Un client a une strate égale à celle de sa source + 1 : R1 est donc en **strate 4**. L'authentification garantit que le client n'accepte l'heure que d'un serveur qui connaît la clé : une fausse heure peut invalider des certificats, fausser les journaux et casser les corrélations de sécurité.

## Partie 4 : Syslog

### Tâche 11 (LNX1)

```
$ nmcli con show
NAME                UUID   TYPE      DEVICE
Wired connection 1  ...    ethernet  ens3
$ sudo nmcli con mod "Wired connection 1" ipv4.method manual \
    ipv4.addresses 192.168.100.10/24 ipv4.gateway 192.168.100.254
$ sudo nmcli con up "Wired connection 1"

$ sudo nano /etc/rsyslog.conf      # décommenter module(load="imudp") et input(type="imudp" port="514")
$ sudo systemctl restart rsyslog
$ sudo ss -ulpn | grep 514
UNCONN 0 0 0.0.0.0:514 0.0.0.0:* users:(("rsyslogd",...))
```

Le nom de la connexion et celui de l'interface (`ens3`, `eth0`…) dépendent de l'image.

### Tâche 12 (R1, idem sur R2 ; sur SW1 avec Vlan10 comme source)

```
service timestamps log datetime msec localtime show-timezone
logging source-interface Loopback0
logging trap informational
logging host 192.168.100.10
```

### Tâche 13

```
$ tail -f /var/log/syslog
Nov 30 15:12:01 10.255.0.1 52: *Nov 30 15:12:01.317 CET: %SYS-5-CONFIG_I: Configured from console by console
Nov 30 15:12:20 192.168.10.253 31: *Nov 30 15:12:20.004 CET: %LINK-3-UPDOWN: Interface Ethernet1/2, changed state to down
```

Exemple `%LINK-3-UPDOWN` : *facility* **LINK**, sévérité **3 (error)**, mnémonique **UPDOWN**, puis le texte. Les messages arrivent avec l'adresse source configurée (la Loopback0 pour les routeurs). C'est elle qu'on retrouve dans les journaux, quelle que soit l'interface de sortie.

### Tâche 14

`write memory` (ou `copy running-config startup-config`) sur chaque équipement modifié, puis **Export CFG** dans EVE pour qu'un Wipe te rende cet état final.

## Réponses aux questions d'entretien

1. **Discover** (le client cherche un serveur, en diffusion), **Offer** (le serveur propose une adresse), **Request** (le client demande l'adresse proposée, en diffusion pour informer les autres serveurs), **Ack** (le serveur confirme et attribue le bail).
2. Les messages DHCP du client sont des diffusions, qui ne traversent pas les routeurs. Le relais les convertit en unicast vers le serveur. Le **giaddr** contient l'adresse de l'interface du relais côté client, ce qui permet au serveur de choisir le pool et de savoir où renvoyer la réponse.
3. La **strate** est la distance à une horloge de référence : 0 pour l'horloge atomique ou GPS, 1 pour le serveur qui y est directement relié, etc. On authentifie NTP pour empêcher qu'un attaquant fausse l'heure, ce qui casserait les certificats, la corrélation des journaux et l'authentification Kerberos.
4. 0 emergency, 1 alert, 2 critical, 3 error, 4 warning, 5 notification, 6 informational, 7 debugging. `logging trap warnings` envoie les niveaux **0 à 4**.
5. Une **loopback** ne tombe jamais tant que le routeur fonctionne, et elle identifie l'équipement de façon stable : une seule adresse dans les filtres et les journaux du serveur, quel que soit le chemin emprunté.
