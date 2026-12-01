# Solution · Lab 1.16 · Supervision : Syslog, SNMP et sauvegarde des configurations

> Sorties abrégées, données à titre indicatif.

Configurations finales : [R1](configs/solution/R1.cfg), [R2](configs/solution/R2.cfg), [SW1](configs/solution/SW1.cfg). Fichiers de LNX1 : [`30-reseau.conf`](configs/solution/LNX1/30-reseau.conf) (rsyslog), [`snmptrapd.conf`](configs/solution/LNX1/snmptrapd.conf).

## Partie 1 : Syslog

### Tâche 1

```
*Nov 30 21:14:02.517: %LINK-5-CHANGED: Interface Loopback0, changed state to administratively down
*Nov 30 21:14:03.517: %LINEPROTO-5-UPDOWN: Line protocol on Interface Loopback0, changed state to down
```

| Champ | Exemple |
|---|---|
| Horodatage | `*Nov 30 21:14:02.517` (l'astérisque signale une horloge non synchronisée par NTP) |
| *Facility* | `LINEPROTO` : le composant qui émet |
| Gravité | `5` : *notifications*, un événement normal mais significatif |
| Mnémonique | `UPDOWN` : le type d'événement |
| Texte | La description lisible |

### Tâche 2

```
R1(config)# service timestamps log datetime msec localtime show-timezone
R1(config)# service sequence-numbers
R1(config)# clock timezone CET 1 0
R1(config)# clock summer-time CEST recurring last Sun Mar 2:00 last Sun Oct 3:00
R1(config)# logging buffered 64000 informational
R1(config)# logging console warnings
R1(config)# logging source-interface Loopback0
R1(config)# logging trap informational
R1(config)# logging host 192.168.100.20
```

`logging console warnings` évite qu'un flot de messages rende la console inutilisable pendant une panne. Le tampon en mémoire garde l'historique récent, consultable avec `show logging`.

### Tâche 3

```
$ sudo cp 30-reseau.conf /etc/rsyslog.d/
$ sudo systemctl restart rsyslog
$ ls /var/log/reseau/
10.255.0.1.log  10.255.0.2.log  192.168.2.253.log
$ tail -f /var/log/reseau/10.255.0.1.log
Nov 30 21:20:11 10.255.0.1 245: Nov 30 21:20:10.874 CET: %LINEPROTO-5-UPDOWN: Line protocol on Interface Loopback0, changed state to up
```

Le fichier porte l'**adresse source** : d'où l'importance d'une source fixe (Loopback0). Sans `logging source-interface`, R2 enverrait depuis l'adresse de son interface de sortie, et un changement de chemin créerait un autre fichier.

### Tâche 4

Avec `logging trap warnings`, le serveur ne reçoit plus les messages de niveau 5 (`LINK-5`, `LINEPROTO-5`) : seuls les niveaux 0 à 4 partent. Ils restent en revanche dans le tampon local, réglé sur `informational`. Chaque destination (console, tampon, terminal, serveur) a son propre seuil.

## Partie 2 : SNMP

### Tâche 5

```
R1(config)# ip access-list standard SNMP-SUPERVISION
R1(config-std-nacl)#  permit host 192.168.100.20
R1(config-std-nacl)#  deny any log
R1(config)# snmp-server community NetC0rpRO RO SNMP-SUPERVISION
R1(config)# snmp-server location Lyon, baie principale
R1(config)# snmp-server contact noc@netcorp.lab
```

```
$ snmpwalk -v2c -c NetC0rpRO 10.255.0.1 1.3.6.1.2.1.1
iso.3.6.1.2.1.1.1.0 = STRING: "Cisco IOS Software [...], Linux Software (X86_64BI_LINUX-ADVENTERPRISEK9-M), Version 17.15..."
iso.3.6.1.2.1.1.4.0 = STRING: "noc@netcorp.lab"
iso.3.6.1.2.1.1.5.0 = STRING: "R1"
iso.3.6.1.2.1.1.6.0 = STRING: "Lyon, baie principale"
$ snmpwalk -v2c -c NetC0rpRO 10.255.0.1 1.3.6.1.2.1.2.2.1.8
iso.3.6.1.2.1.2.2.1.8.1 = INTEGER: 1        <- 1 = up, 2 = down
```

Dans la capture (UDP 161), la **communauté** `NetC0rpRO` et toutes les valeurs apparaissent **en clair**. N'importe qui sur le chemin peut lire le mot de passe et le réutiliser.

### Tâche 6

```
R1(config)# snmp-server view VUE-COMPLETE iso included
R1(config)# snmp-server group GRP-SUPERVISION v3 priv read VUE-COMPLETE access SNMP-SUPERVISION
R1(config)# snmp-server user supervision GRP-SUPERVISION v3 auth sha Snmp!Auth2026 priv aes 128 Snmp!Priv2026
R1(config)# no snmp-server community NetC0rpRO

$ snmpwalk -v3 -l authPriv -u supervision -a SHA -A 'Snmp!Auth2026' -x AES -X 'Snmp!Priv2026' 10.255.0.1 1.3.6.1.2.1.1
iso.3.6.1.2.1.1.5.0 = STRING: "R1"
...
```

L'utilisateur SNMPv3 n'est **pas** dans la configuration : ses clés sont dérivées du mot de passe et de l'*engine ID* de l'équipement, puis stockées à part (`show snmp user`). Conséquence pratique : une configuration recopiée sur un autre équipement ne contient pas les utilisateurs SNMPv3. Il faut les recréer (l'outil de supervision doit connaître les mots de passe).

`priv` = authentification **et** chiffrement. Dans une capture, on ne voit plus que le nom d'utilisateur et des données chiffrées.

### Tâche 7

```
R2(config)# snmp-server trap-source Loopback0
R2(config)# snmp-server enable traps snmp linkdown linkup coldstart
R2(config)# snmp-server enable traps config
R2(config)# snmp-server host 192.168.100.20 version 2c NetC0rpTrap

$ sudo cp snmptrapd.conf /etc/snmp/snmptrapd.conf
$ sudo systemctl stop snmptrapd
$ sudo snmptrapd -f -Lo
NET-SNMP version 5.8
2026-11-30 21:42:17 10.255.0.2 [UDP: [10.255.0.2]:57412->[192.168.100.20]:162]:
iso.3.6.1.2.1.1.3.0 = Timeticks: (412233) 1:08:42.33
iso.3.6.1.6.3.1.1.4.1.0 = OID: iso.3.6.1.6.3.1.1.5.3      <- linkDown
iso.3.6.1.2.1.2.2.1.1.5 = INTEGER: 5                      <- ifIndex de l'interface
iso.3.6.1.2.1.2.2.1.2.5 = STRING: "Loopback0"
```

```
R2# show running-config | include community
snmp-server community NetC0rpTrap RO
```

IOS a **créé tout seul** la communauté `NetC0rpTrap` en lecture, sans ACL, en configurant le destinataire des traps. Elle permet donc aussi d'interroger R2 ! Il faut la limiter (`snmp-server community NetC0rpTrap RO SNMP-SUPERVISION`), comme dans la configuration finale. La vraie solution consiste à envoyer les traps en SNMPv3 (voir « Pour aller plus loin »).

## Partie 3 : sauvegarde et traçabilité

### Tâche 8

```
$ sudo adduser --gecos "" sauvegarde          # mot de passe Sauvegarde!2026
$ sudo -u sauvegarde mkdir /home/sauvegarde/sauvegardes

R1(config)# ip ssh source-interface Loopback0
R1# copy running-config scp://sauvegarde@192.168.100.20/sauvegardes/R1-manuel.cfg
Address or name of remote host [192.168.100.20]?
Destination username [sauvegarde]?
Destination filename [sauvegardes/R1-manuel.cfg]?
Password:
!
2896 bytes copied in 1.512 secs
```

Le chemin est **relatif au dossier personnel** de l'utilisateur (`/home/sauvegarde/sauvegardes/`).

### Tâche 9

```
R1(config)# archive
R1(config-archive)#  path scp://sauvegarde:Sauvegarde!2026@192.168.100.20/sauvegardes/$h-
R1(config-archive)#  write-memory
R1(config-archive)#  time-period 1440

R1# write memory
R1# show archive
The maximum archive configurations allowed is 10.
The next archive file will be named scp://sauvegarde:Sauvegarde!2026@192.168.100.20/sauvegardes/R1-<timestamp>-1
 Archive #  Name
   1        scp://…/sauvegardes/R1-Nov-30-21-51-03.101-CET-0 <- Most Recent

$ ls /home/sauvegarde/sauvegardes/
R1-Nov-30-21-51-03.101-CET-0  R2-Nov-30-21-52-40.322-CET-0  SW1-Nov-30-21-53-12.875-CET-0
```

> Le mot de passe de sauvegarde est lisible dans la configuration. En production, on utilise un compte dédié, limité à ce dossier, ou une authentification SSH par clé.

### Tâche 10

```
R1(config)# archive
R1(config-archive)#  log config
R1(config-archive-log-cfg)#   logging enable
R1(config-archive-log-cfg)#   notify syslog contenttype plaintext
R1(config-archive-log-cfg)#   hidekeys

R1(config)# interface Ethernet0/1
R1(config-if)#  description Lien vers R2 (modifie pour le lab 1.16)

R1# show archive log config all
 idx   sess           user@line      Logged command
    1     3        console@console  |interface Ethernet0/1
    2     3        console@console  | description Lien vers R2 (modifie pour le lab 1.16)

$ grep PARSER /var/log/reseau/10.255.0.1.log
... %PARSER-5-CFGLOG_LOGGEDCMD: User:console  logged command:interface Ethernet0/1
... %PARSER-5-CFGLOG_LOGGEDCMD: User:console  logged command:description Lien vers R2 (modifie pour le lab 1.16)

R1# show archive config differences scp://…/R1-…-0 system:running-config
!Contextual Config Diffs:
interface Ethernet0/1
 +description Lien vers R2 (modifie pour le lab 1.16)
 -description Vers R2 e0/1
```

Avec une authentification AAA (lab 1.10), le champ `user` donne le **nom de l'administrateur** : on sait qui a fait quoi, et quand. `hidekeys` masque les mots de passe saisis dans les commandes journalisées.

### Tâche 11

`write memory` sur R1, R2 et SW1 ; l'archive configurée à la tâche 10 en garde aussi une copie horodatée sur LNX1. Puis **Export CFG** dans EVE.

## Partie 5 : copier des fichiers vers et depuis l'équipement

### Tâche 12

```
R1#copy running-config scp://admin@192.168.100.20/sauvegardes/R1-manuel.cfg
Address or name of remote host [192.168.100.20]?
Destination username [admin]?
Destination filename [sauvegardes/R1-manuel.cfg]?
Password:
!!
R1(config)#ip scp server enable
admin@LNX1:~$ scp admin@10.255.0.1:running-config ./R1-depuis-lnx.cfg
R1#copy running-config sftp://admin@192.168.100.20/sauvegardes/R1-sftp.cfg
```

| Protocole | Port | Chiffrement | Authentification | Usage |
|---|---|---|---|---|
| TFTP | UDP 69 | Aucun | Aucune | Réseau isolé, démarrage d'équipements vierges (PXE, téléphones) ; à proscrire pour une configuration |
| SCP | TCP 22 (dans SSH) | Oui | Comme SSH (mot de passe ou clé) ; côté IOS, AAA requis pour le serveur SCP | Sauvegardes, transferts de petits fichiers depuis un script |
| SFTP | TCP 22 (dans SSH) | Oui | Comme SSH | Même sécurité que SCP, mais un vrai protocole de fichiers : reprise, listage, droits ; recommandé par les éditeurs modernes à la place de SCP |
| FTP | TCP 21 + données | Aucun (sauf FTPS) | Mot de passe en clair | Hérité ; encore utilisé pour les grosses images sur réseau d'administration isolé |
| HTTPS | TCP 443 | Oui | Selon le serveur | `copy https://…` pour télécharger une image depuis un dépôt interne |

Pour une image de 500 Mo : SFTP ou SCP depuis le réseau d'administration (TFTP est lent, sans reprise, et sa taille de bloc par défaut limite les gros fichiers sur les vieux serveurs) ; FTP reste acceptable sur un réseau isolé quand la vitesse prime.

### Tâche 13

```
R1#dir flash:
R1#copy scp://admin@192.168.100.20/images/test.bin flash:
R1#verify /md5 flash:test.bin
....Done!
verify /md5 (flash:test.bin) = 1a2b3c...
R1#delete flash:test.bin
```

L'empreinte (MD5 ou, mieux, SHA-512 : `verify /sha512`) se compare à celle publiée par le constructeur sur la page de téléchargement : une image tronquée par un transfert interrompu, ou modifiée (une image piégée est un scénario d'attaque réel), ne démarrerait pas, ou démarrerait avec une porte dérobée. On vérifie **avant** `boot system flash:<image>` et `write memory`, et on garde l'ancienne image en flash jusqu'au redémarrage réussi, pour pouvoir revenir en arrière depuis le ROMMON si besoin. Sur IOS XE récent, `install add file … activate commit` fait cette vérification lui-même.

## Réponses aux questions d'entretien

1. 0 *emergencies*, 1 *alerts*, 2 *critical*, 3 *errors*, 4 *warnings*, 5 *notifications*, 6 *informational*, 7 *debugging*. Le serveur reçoit en général **informational** (6) : tout sauf le débogage.
2. Une **requête** est initiée par le superviseur (le poste interroge, UDP 161). Un **trap** est envoyé spontanément par l'équipement quand un événement survient (UDP 162). Les *informs* sont des traps avec accusé de réception.
3. **L'authentification** des requêtes (HMAC SHA) et le **chiffrement** (AES), avec des utilisateurs individuels au lieu d'une communauté partagée qui circule en clair.
4. Une **MIB** décrit l'arborescence des informations disponibles. Un **OID** est l'adresse d'une information dans cette arborescence (`1.3.6.1.2.1.1.5.0` = `sysName`).
5. Une adresse **stable**, toujours active et indépendante du chemin, pour reconnaître l'équipement dans les journaux et pour le filtrer facilement.
6. Avec `archive log config` (et AAA pour avoir des noms d'utilisateur), envoyé au Syslog. Avec TACACS+, la comptabilité des commandes donne la même information sur le serveur (lab 2.28).
