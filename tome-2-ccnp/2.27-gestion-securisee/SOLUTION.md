# Solution · Lab 2.27 · Gestion sécurisée : VRF de gestion, SSH, NTP authentifié, Syslog et SNMPv3 avancés

> Sorties abrégées, données à titre indicatif.

## Partie 1 : l'accès d'administration

### Tâche 1

```
lnx1$ telnet 10.0.99.1
Trying 10.0.99.1...
telnet: Unable to connect to remote host: Connection refused
```

Une `access-class` sur les lignes VTY ne laisse passer que les connexions arrivant par la **table globale** ; celles qui arrivent par une VRF sont refusées, même si l'adresse source est autorisée. Il faut le mot-clé `vrf-also` :

```
R1(config)# line vty 0 4
R1(config-line)#  access-class MGMT-ACCESS in vrf-also
```

### Tâche 2

| Faiblesse | Risque |
|---|---|
| `transport input telnet ssh` | Identifiants et sessions en clair sur le réseau |
| `enable password 7 …` | Le type 7 est un simple brouillage, réversible en une seconde |
| `snmp-server community public RO` | Lecture de toute la MIB par n'importe qui, en clair, sans ACL |
| `ip http server` | Service inutile, en clair, exposé sur toutes les interfaces |
| Pas d'`exec-timeout` sur les VTY, pas de protection contre les essais de mots de passe, pas de journalisation des connexions | Sessions oubliées, attaques par force brute invisibles |
| Ni NTP, ni Syslog, ni journal des modifications | Pas de traçabilité, journaux impossibles à corréler |

```
R1(config)# key chain DECODE
R1(config-keychain)# key 1
R1(config-keychain-key)# key-string 7 0822455D0A16
R1(config-keychain-key)# end
R1# show key chain DECODE
Key-chain DECODE:
    key 1 -- text "cisco"
R1# configure terminal
R1(config)# no key chain DECODE
```

### Tâche 3

```
enable algorithm-type scrypt secret NetCorp!2026
no enable password
username admin privilege 15 algorithm-type scrypt secret NetCorp!2026
security passwords min-length 10
!
aaa new-model
aaa authentication login default local
aaa authorization exec default local
!
crypto key generate rsa general-keys modulus 2048 label SSH
ip ssh rsa keypair-name SSH
ip ssh version 2
ip ssh time-out 60
ip ssh authentication-retries 3
!
login block-for 120 attempts 3 within 60
login on-failure log
login on-success log
!
no ip http server
no ip http secure-server
no snmp-server community public RO
!
line vty 0 4
 access-class MGMT-ACCESS in vrf-also
 exec-timeout 10 0
 transport input ssh
```

Attention : avec `aaa new-model`, la liste `default` s'applique **aussi à la console**. Garde la session console ouverte tant que tu n'as pas vérifié qu'`admin` fonctionne.

```
R1# show ip ssh
SSH Enabled - version 2.0
Authentication methods:publickey,keyboard-interactive,password
Authentication timeout: 60 secs; Authentication retries: 3

R1# show login
     A login delay of 1 seconds is applied.
     Router enabled to watch for login Attacks.
     If more than 3 login failures occur in 60 seconds or less,
     logins will be disabled for 120 seconds.
     Router presently in Quiet-Mode.
     Will remain in Quiet-Mode for 104 seconds.
     Denying logins from all sources.
```

Le risque : pendant le *quiet mode*, **tout le monde** est bloqué, administrateurs compris. Un attaquant peut donc empêcher l'administration en se trompant volontairement. On exempte le réseau d'administration avec `login quiet-mode access-class MGMT-ACCESS`.

### Tâche 4

```
R2(config)# ip scp server enable

lnx1$ scp admin@10.0.99.2:running-config r2.cfg
running-config                                100% 4211   412.3KB/s   00:00
```

Le serveur SCP d'IOS s'appuie sur l'autorisation *exec* d'AAA pour savoir si l'utilisateur a le niveau 15 : `aaa new-model` et `aaa authorization exec default local` sont indispensables (d'où la tâche 3).

## Partie 2 : NTP

### Tâche 5

```
lnx1$ sudo tee -a /etc/chrony/chrony.conf < chrony-lab.conf
lnx1$ echo "1 MD5 NetCorpNtp2026" | sudo tee -a /etc/chrony/chrony.keys
lnx1$ sudo systemctl restart chrony
lnx1$ chronyc tracking
Reference ID    : B97B5433 (ntp.example.org)
Stratum         : 3
System time     : 0.000012113 seconds fast of NTP time
```

La configuration d'Ubuntu contient déjà `keyfile /etc/chrony/chrony.keys`. chrony répond aux requêtes authentifiées avec la clé dont le client donne l'identifiant. Sans Internet, `local stratum 8` lui fait servir sa propre horloge en strate 8.

### Tâche 6

```
clock timezone CET 1 0
clock summer-time CEST recurring last Sun Mar 2:00 last Sun Oct 3:00
ntp authentication-key 1 md5 NetCorpNtp2026
ntp authenticate
ntp trusted-key 1
ntp server vrf MGMT 10.0.99.20 key 1 prefer

R1# show ntp associations
  address         ref clock       st   when   poll reach  delay  offset   disp
*~10.0.99.20      185.123.84.51    3     23     64   377  1.201   0.312  0.871
 * sys.peer, # selected, + candidate, - outlyer, x falseticker, ~ configured

R1# show ntp associations detail | include 10.0.99.20
10.0.99.20 configured, ipv4, authenticated, our_master, sane, valid, stratum 3

R1# show ntp status
Clock is synchronized, stratum 4, reference is 10.0.99.20
```

R1 est en strate **4** (celle de sa source plus un ; 9 si LNX1 n'a pas Internet). Les trois commandes d'authentification sont nécessaires : la clé, l'activation de l'authentification, et la déclaration de la clé comme **de confiance**. Sans `ntp authenticate`, R1 accepterait aussi une source non authentifiée.

### Tâche 7

```
ntp authentication-key 1 md5 NetCorpNtp2026
ntp authenticate
ntp trusted-key 1
ntp source Loopback0
ntp server 10.255.0.1 key 1

R2# show ntp status
Clock is synchronized, stratum 5, reference is 10.255.0.1
```

### Tâche 8

```
R1(config)# ip access-list standard ACL-NTP-CLIENTS
R1(config-std-nacl)#  permit 10.255.0.0 0.0.0.255
R1(config)# ntp access-group serve-only ACL-NTP-CLIENTS

R1# show ntp associations
  address         ref clock       st   when   poll reach  delay  offset   disp
 ~10.0.99.20      185.123.84.51    3     52     64   370  1.201   0.312  1.982
```

Quelques minutes plus tard, `reach` tombe à 0 et R1 n'est plus synchronisé (puis R2 non plus). Dès qu'un type d'accès est configuré, tout ce qui n'est pas explicitement autorisé est refusé, y compris les réponses du serveur de R1. Les quatre types, du plus permissif au plus restrictif :

| Type | Autorise |
|---|---|
| `peer` | Requêtes de temps et de contrôle, **et** synchronisation du routeur sur ce système |
| `serve` | Requêtes de temps et de contrôle, sans synchronisation sur ce système |
| `serve-only` | Requêtes de temps seulement |
| `query-only` | Requêtes de contrôle (`ntpq`) seulement |

```
R1(config)# ip access-list standard ACL-NTP-SERVEUR
R1(config-std-nacl)#  permit 10.0.99.20
R1(config)# ntp access-group peer ACL-NTP-SERVEUR

R2(config)# ip access-list standard ACL-NTP-SERVEUR
R2(config-std-nacl)#  permit 10.255.0.1
R2(config)# ntp access-group peer ACL-NTP-SERVEUR
```

### Tâche 9

1. Une horloge ***boundary*** se synchronise sur un port (esclave) et redevient maîtresse sur ses autres ports : elle coupe le domaine en segments. Une horloge ***transparent*** ne se synchronise pas : elle mesure le temps passé par chaque message PTP dans le commutateur et le corrige dans le message.
2. Par l'algorithme BMCA : `priority1` (le plus petit gagne), puis la classe et la précision de l'horloge, sa variance, `priority2`, et enfin l'identité de l'horloge. Avec `priority1 100` face à une horloge GPS en `priority1 1`, ce commutateur ne sera pas *grandmaster*.
3. Les horodatages sont faits **par le matériel**, au plus près du câble, et chaque saut corrige son propre délai. NTP horodate en logiciel et subit les files d'attente : quelques millisecondes contre moins d'une microseconde pour PTP. Usages : audio et vidéo professionnels (AVB), automatismes industriels, finance, radio mobile (5G), énergie.

## Partie 3 : Syslog et traçabilité

### Tâche 10

```
lnx1$ sudo cp 30-reseau.conf /etc/rsyslog.d/
lnx1$ sudo systemctl restart rsyslog
lnx1$ ss -tln | grep 601
LISTEN  0  25  0.0.0.0:601  0.0.0.0:*
```

### Tâche 11

```
service timestamps debug datetime msec localtime show-timezone
service timestamps log datetime msec localtime show-timezone
logging origin-id hostname
logging trap informational
logging source-interface Ethernet0/3 vrf MGMT
logging host 10.0.99.20 vrf MGMT transport tcp port 601

R1# show logging | section Trap
    Trap logging: level informational, 58 message lines logged
        Logging to 10.0.99.20  (tcp port 601, audit disabled,
              link up),
              12 message lines logged,
        Logging Source-Interface:       VRF Name:
        Ethernet0/3                      MGMT

lnx1$ tail -f /var/log/reseau/10.0.99.1.log
Nov 30 11:02:13 10.0.99.1 233: R1: Nov 30 11:02:12.954 CET: %SYS-5-CONFIG_I: Configured from console by admin on vty0 (10.0.99.20)
```

TCP garantit la livraison et l'ordre, et la perte de la connexion se voit (`link down`). Le revers : si le serveur ne répond plus, les messages s'accumulent dans le routeur, et un serveur lent peut ralentir l'émission. UDP est « envoyé et oublié » : rien ne bloque, mais un message peut se perdre sans que personne ne le sache.

### Tâche 12

```
archive
 log config
  logging enable
  notify syslog contenttype plaintext
  hidekeys
```

```
lnx1$ grep -E "CFGLOG|SEC_LOGIN" /var/log/reseau/10.0.99.2.log
R2: Nov 30 11:05:41.112 CET: %SEC_LOGIN-5-LOGIN_SUCCESS: Login Success [user: admin] [Source: 10.0.99.20] [localport: 22] at 11:05:41 CET Mon Nov 30 2026
R2: Nov 30 11:06:02.530 CET: %PARSER-5-CFGLOG_LOGGEDCMD: User:admin  logged command:interface Ethernet0/1
R2: Nov 30 11:06:09.871 CET: %PARSER-5-CFGLOG_LOGGEDCMD: User:admin  logged command:description LAN de l'agence (bureau 2)
R2: Nov 30 11:07:15.003 CET: %SEC_LOGIN-4-LOGIN_FAILED: Login failed [user: admin] [Source: 10.0.99.20] [localport: 22] [Reason: Login Authentication Failed] at 11:07:15 CET Mon Nov 30 2026

R2# show archive log config all
 idx   sess           user@line      Logged command
    1     3      admin@vty0     |interface Ethernet0/1
    2     3      admin@vty0     | description LAN de l'agence (bureau 2)
```

`hidekeys` remplace les mots de passe par des astérisques dans le journal.

### Tâche 13

```
logging discriminator BRUIT facility drops LINEPROTO
logging buffered discriminator BRUIT 64000 informational

R2# show logging | include UPDOWN
Nov 30 11:10:02.114 CET: %LINK-5-CHANGED: Interface Ethernet0/1, changed state to administratively down
Nov 30 11:10:09.551 CET: %LINK-3-UPDOWN: Interface Ethernet0/1, changed state to up
```

Le tampon ne garde plus les `%LINEPROTO-5-UPDOWN`, mais LNX1 les reçoit toujours : un discriminateur ne s'applique qu'à la destination à laquelle il est attaché. Le nom d'un discriminateur est limité à 8 caractères.

## Partie 4 : SNMPv3

### Tâche 14

```
snmp-server view VUE-LECTURE iso included
snmp-server view VUE-LECTURE 1.3.6.1.6.3.15 excluded
snmp-server view VUE-LECTURE 1.3.6.1.6.3.16 excluded
snmp-server view VUE-LECTURE 1.3.6.1.6.3.18 excluded
snmp-server view VUE-ECRITURE 1.3.6.1.2.1.2.2.1.7 included
ip access-list standard ACL-SNMP
 permit 10.0.99.20
 deny   any log
snmp-server group GRP-SUPERVISION v3 priv read VUE-LECTURE write VUE-ECRITURE access ACL-SNMP
snmp-server user supervision GRP-SUPERVISION v3 auth sha Snmp!Auth2026 priv aes 128 Snmp!Priv2026
snmp-server location Agence
snmp-server contact noc@netcorp.lab
snmp-server ifindex persist
```

```
lnx1$ O='-v3 -l authPriv -u supervision -a SHA -A Snmp!Auth2026 -x AES -X Snmp!Priv2026'
lnx1$ snmpwalk $O 10.0.99.2 system
SNMPv2-MIB::sysDescr.0 = STRING: Cisco IOS Software [...]
SNMPv2-MIB::sysContact.0 = STRING: noc@netcorp.lab
SNMPv2-MIB::sysName.0 = STRING: R2.netcorp.lab
SNMPv2-MIB::sysLocation.0 = STRING: Agence
lnx1$ snmpwalk $O 10.0.99.2 1.3.6.1.6.3.15
SNMP-USER-BASED-SM-MIB::snmpUsmMIB = No Such Object available on this agent at this OID
lnx1$ snmpset $O 10.0.99.2 SNMPv2-MIB::sysContact.0 s "pirate"
Error in packet.
Reason: noAccess
Failed object: SNMPv2-MIB::sysContact.0
lnx1$ snmpwalk $O 10.0.99.2 IF-MIB::ifDescr
IF-MIB::ifDescr.1 = STRING: Ethernet0/0
IF-MIB::ifDescr.2 = STRING: Ethernet0/1
lnx1$ snmpset $O 10.0.99.2 IF-MIB::ifAdminStatus.2 i 2
IF-MIB::ifAdminStatus.2 = INTEGER: down(2)
lnx1$ snmpset $O 10.0.99.2 IF-MIB::ifAdminStatus.2 i 1
IF-MIB::ifAdminStatus.2 = INTEGER: up(1)
```

(Les apostrophes évitent que Bash interprète le `!`. Repère l'index de `Ethernet0/1` dans ta propre sortie de `ifDescr`.)

Les trois branches exclues décrivent la sécurité SNMP elle-même : la liste des utilisateurs (USM), les groupes et les vues (VACM) et, en SNMPv1/v2c, les communautés en clair (*community* MIB). Un utilisateur légitime n'en a pas besoin ; un attaquant qui volerait ses identifiants y trouverait de quoi aller plus loin.

### Tâche 15

```
R1# show snmp engineID
Local SNMP engineID: 800000090300AABBCC000100
R2# show snmp engineID
Local SNMP engineID: 800000090300AABBCC000200

snmp-server trap-source Ethernet0/3
snmp-server enable traps snmp linkdown linkup coldstart
snmp-server enable traps config
snmp-server host 10.0.99.20 vrf MGMT version 3 priv supervision
```

```
lnx1$ sudo cp snmptrapd.conf /etc/snmp/snmptrapd.conf     (après avoir reporté les engine ID)
lnx1$ sudo systemctl restart snmptrapd
lnx1$ journalctl -u snmptrapd -f
snmptrapd[2211]: 2026-11-30 11:20:31 10.0.99.2 [UDP: [10.0.99.2]:52113->[10.0.99.20]:162]:
  DISMAN-EVENT-MIB::sysUpTimeInstance = Timeticks: (612345) 1:42:03.45
  SNMPv2-MIB::snmpTrapOID.0 = OID: IF-MIB::linkDown  IF-MIB::ifIndex.2 = INTEGER: 2
  IF-MIB::ifDescr.2 = STRING: Ethernet0/1  IF-MIB::ifType.2 = INTEGER: ethernetCsmacd(6)
snmptrapd[2211]: 2026-11-30 11:21:02 10.0.99.2 [UDP: [10.0.99.2]:52113->[10.0.99.20]:162]:
  SNMPv2-MIB::snmpTrapOID.0 = OID: CISCO-CONFIG-MAN-MIB::ciscoConfigManEvent
```

Pour un *trap* SNMPv3, le moteur qui fait autorité est **l'émetteur** (le routeur) : les clés de l'utilisateur sont dérivées du mot de passe **et** de l'*engine ID* du routeur. Le récepteur doit donc connaître un utilisateur par *engine ID* émetteur (`createUser -e`).

### Tâche 16

- Les clés SNMPv3 sont **localisées** avec l'*engine ID* : s'il change (changement de châssis, `snmp-server engineID local`), les clés stockées ne correspondent plus, et l'utilisateur doit être recréé sur le routeur (et sur le récepteur de traps).
- Un *trap* est envoyé sans accusé de réception ; un *inform* est acquitté et répété tant qu'il ne l'est pas (plus fiable, mais consomme de la mémoire sur l'émetteur).
- Pour un *inform*, c'est le **récepteur** qui fait autorité : le routeur doit connaître l'*engine ID* de `snmptrapd` (`snmp-server engineID remote 10.0.99.20 …`) et créer l'utilisateur `remote` correspondant.

## Réponses aux questions d'entretien

1. Séparer le trafic d'administration du trafic de production : l'administration reste possible quand la production est en panne, et les services de gestion ne sont pas exposés aux utilisateurs. SSH (VTY), NTP, Syslog, SNMP, AAA, TFTP/SCP, DNS doivent savoir sortir par la VRF.
2. Type 7 : brouillage réversible. Type 5 : MD5 salé, devenu faible. Type 8 : PBKDF2-SHA-256. Type 9 : scrypt, le plus résistant (recommandé).
3. Pour corréler les journaux entre équipements et reconstituer un incident, et parce que les certificats, Kerberos ou les mots de passe à usage unique dépendent de l'heure : une horloge fausse fait refuser des certificats valides (ou accepter des certificats expirés).
4. La distance à une horloge de référence (strate 0 : GPS, horloge atomique ; strate 1 : le serveur qui y est relié). `ntp master <strate>` fait servir au routeur sa propre horloge interne, à défaut de mieux.
5. 0 *emergencies*, 1 *alerts*, 2 *critical*, 3 *errors*, 4 *warnings*, 5 *notifications*, 6 *informational*, 7 *debugging*. `logging trap informational` envoie au serveur les niveaux 0 à 6.
6. `noAuthNoPriv` : nom d'utilisateur seul. `authNoPriv` : authentification (HMAC), contenu en clair. `authPriv` : authentification et chiffrement. Une vue est la liste des branches de la MIB accessibles (incluses ou exclues), en lecture, écriture ou notification.
