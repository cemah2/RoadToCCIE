# Solution · Lab 1.10 · Accès sécurisé : SSH, AAA local et RADIUS

> Sorties abrégées, données à titre indicatif.

Configurations finales : [R1](configs/solution/R1.cfg), [R2](configs/solution/R2.cfg), [SW1](configs/solution/SW1.cfg). Fichiers de LNX1 : [clients](configs/solution/LNX1/clients-netcorp.conf), [utilisateurs](configs/solution/LNX1/users-netcorp), [script de préparation](configs/solution/LNX1/preparation-lnx1.sh).

## Partie 1 : mots de passe

### Tâche 1

```
R1# show running-config | include password
enable password Cisco!Lab
 password Cisco!Lab
R1(config)# service password-encryption
R1# show running-config | include password
enable password 7 0822455D0A16544541
 password 7 0822455D0A16544541
```

Le **type 7** est un brouillage réversible, documenté depuis les années 1990 : n'importe quel outil en ligne le décode instantanément. `service password-encryption` reste utile pour éviter la lecture par-dessus l'épaule, mais ce n'est pas une protection.

### Tâche 2

```
R1(config)# no enable password
R1(config)# enable algorithm-type scrypt secret Enable!Lab
R1(config)# security passwords min-length 10
R1(config)# username secours privilege 15 algorithm-type scrypt secret Secours!Lab
R1(config)# username stagiaire privilege 1 algorithm-type scrypt secret Stagiaire!Lab
```

```
R1# show running-config | include secret
enable secret 9 $9$Wq2c...
username secours privilege 15 secret 9 $9$5mJ8...
```

> `security passwords min-length 10` ne s'applique qu'aux mots de passe saisis ensuite : `Cisco!Lab` (9 caractères) serait désormais refusé.

## Partie 2 : SSH et AAA local

### Tâches 3 et 4

```
R1(config)# ip domain name netcorp.lab
R1(config)# crypto key generate rsa modulus 2048 label SSH-KEY
R1(config)# ip ssh rsa keypair-name SSH-KEY
R1(config)# ip ssh version 2
R1(config)# ip ssh time-out 60
R1(config)# ip ssh authentication-retries 3

R1(config)# aaa new-model
R1(config)# aaa authentication login default local
R1(config)# aaa authentication login CONSOLE local
R1(config)# aaa authorization exec default local
R1(config)# line con 0
R1(config-line)#  login authentication CONSOLE
R1(config)# line vty 0 4
R1(config-line)#  transport input ssh
R1(config-line)#  exec-timeout 10 0
R1(config-line)#  no password
```

Avec `aaa new-model`, les commandes `login` et `password` des lignes ne servent plus : ce sont les listes de méthodes qui décident. La liste `default` s'applique à toutes les lignes qui n'ont pas de liste nommée. L'autorisation `exec` fait arriver chaque utilisateur directement à son niveau de privilège.

> Sur le switch, la commande `ip domain name` est la même. Sur d'anciens IOS, elle s'écrit `ip domain-name`.

### Tâche 5

```
$ sudo nmcli con add type ethernet ifname ens3 con-name LAB-ens3 \
       ipv4.method manual ipv4.addresses 192.168.100.10/24 \
       ipv4.routes "10.0.0.0/8 192.168.100.254, 192.168.0.0/16 192.168.100.254" \
       ipv6.method ignore
$ sudo nmcli con up LAB-ens3
$ ip route
default via 192.168.1.1 dev ens4 proto dhcp metric 101       <- ton réseau local, via Cloud0
10.0.0.0/8 via 192.168.100.254 dev ens3 proto static metric 100
192.168.0.0/16 via 192.168.100.254 dev ens3 proto static metric 100
192.168.100.0/24 dev ens3 proto kernel scope link src 192.168.100.10

$ ssh secours@10.255.0.1
R1# show privilege
Current privilege level is 15
$ ssh stagiaire@10.255.0.1
R1> show privilege
Current privilege level is 1
$ telnet 10.255.0.1
telnet: Unable to connect to remote host: Connection refused
```

> Si ton réseau local utilise lui-même une adresse en `192.168.x.0/24` qui chevauche celles du lab, remplace `192.168.0.0/16` par les deux routes précises `192.168.2.0/24` et `192.168.100.0/24`.

### Tâche 6

```
R1(config)# login block-for 120 attempts 3 within 60
R1(config)# login on-failure log
R1(config)# login on-success log
```

Après trois mots de passe faux :

```
%SEC_LOGIN-4-LOGIN_FAILED: Login failed [user: secours] [Source: 192.168.100.10] [localport: 22] [Reason: Login Authentication Failed] ...
%SEC_LOGIN-1-QUIET_MODE_ON: Still timeleft for watching failures is 43 secs, [user: secours] [Source: 192.168.100.10] [localport: 22] [Reason: Login Authentication Failed] [ACL: sl_def_acl] ...
R1# show login
     A login delay of 1 seconds is applied.
     Router enabled to watch for login Attacks.
     If more than 3 login failures occur in 60 seconds or less,
     logins will be disabled for 120 seconds.
     Router presently in Quiet-Mode.
```

Pendant le blocage (*quiet mode*), **toutes** les connexions distantes sont refusées, y compris celles des administrateurs légitimes. D'où l'option `login quiet-mode access-class`, qui laisse passer une liste d'adresses de confiance.

## Partie 3 : le serveur RADIUS

### Tâches 7 et 8

```
$ sudo apt update && sudo apt install -y freeradius freeradius-utils
```

À la fin de `/etc/freeradius/3.0/clients.conf` :

```
client netcorp-loopbacks {
	ipaddr = 10.255.0.0/24
	secret = "Radius!Lab"
}
client netcorp-switchs {
	ipaddr = 192.168.2.0/24
	secret = "Radius!Lab"
}
```

En tête de `/etc/freeradius/3.0/mods-config/files/authorize` :

```
netadmin  Cleartext-Password := "Admin!Radius"
          Service-Type = NAS-Prompt-User,
          Cisco-AVPair = "shell:priv-lvl=15"

helpdesk  Cleartext-Password := "Help!Radius"
          Service-Type = NAS-Prompt-User,
          Cisco-AVPair = "shell:priv-lvl=1"
```

```
$ sudo freeradius -XC | tail -1
Configuration appears to be OK
$ sudo systemctl restart freeradius
$ radtest netadmin 'Admin!Radius' 127.0.0.1 0 testing123
Sent Access-Request Id 151 from 0.0.0.0:47391 to 127.0.0.1:1812 length 78
Received Access-Accept Id 151 from 127.0.0.1:1812 to 127.0.0.1:47391 length 65
	Service-Type = NAS-Prompt-User
	Cisco-AVPair = "shell:priv-lvl=15"
$ sudo systemctl stop freeradius
$ sudo freeradius -X
...
Ready to process requests
```

`testing123` est la clé du client `localhost`, déclaré par défaut. L'ordre des entrées compte : FreeRADIUS s'arrête à la première entrée qui correspond au nom. C'est pour cela qu'on place les nôtres **en tête**, avant l'entrée `DEFAULT` du fichier.

## Partie 4 : AAA avec RADIUS

### Tâche 9

```
R1(config)# radius server RAD1
R1(config-radius-server)#  address ipv4 192.168.100.10 auth-port 1812 acct-port 1813
R1(config-radius-server)#  timeout 3
R1(config-radius-server)#  retransmit 1
R1(config-radius-server)#  key Radius!Lab
R1(config)# aaa group server radius RAD-NETCORP
R1(config-sg-radius)#  server name RAD1
R1(config-sg-radius)#  ip radius source-interface Loopback0
R1(config)# aaa authentication login default group RAD-NETCORP local
R1(config)# aaa authorization exec default group RAD-NETCORP local
R1(config)# aaa accounting exec default start-stop group RAD-NETCORP
```

```
R1# test aaa group RAD-NETCORP netadmin Admin!Radius new-code
User successfully authenticated

USER ATTRIBUTES

username             0   "netadmin"
priv-lvl             0   15
```

Selon la version, l'option finale est `new-code` ou `legacy`. Dans le debug de FreeRADIUS :

```
(0) Received Access-Request Id 3 from 10.255.0.1:1645 to 192.168.100.10:1812 length 89
(0)   User-Name = "netadmin"
(0)   NAS-IP-Address = 10.255.0.1
(0) files: users: Matched entry netadmin at line 7
(0) Sent Access-Accept Id 3 from 192.168.100.10:1812 to 10.255.0.1:1645 length 0
(0)   Service-Type = NAS-Prompt-User
(0)   Cisco-AVPair = "shell:priv-lvl=15"
```

`ssh netadmin@10.255.0.1` arrive en `R1#`, `ssh helpdesk@10.255.0.1` en `R1>`.

**Comptabilité** : FreeRADIUS écrit un fichier par client et par jour, `/var/log/freeradius/radacct/10.255.0.1/detail-AAAAMMJJ`. On y trouve un enregistrement `Acct-Status-Type = Start` à la connexion et `Stop` à la déconnexion, avec la durée (`Acct-Session-Time`) et l'adresse du client SSH.

### Tâche 10

`secours` est **refusé**. Le serveur RADIUS a répondu `Access-Reject` (il ne connaît pas ce compte). Un refus est une réponse : IOS ne passe pas à la méthode suivante. La base locale n'est consultée que si **aucun serveur du groupe ne répond**.

### Tâche 11

Avec le serveur arrêté, IOS attend 3 s, réessaie une fois, attend encore 3 s, puis déclare le serveur mort et passe à la méthode `local` :
- `secours` est accepté après 6 s environ ;
- `netadmin` est refusé, puisqu'il n'existe pas dans la base locale.

Sans les commandes `timeout 3` et `retransmit 1`, les valeurs par défaut (5 s et 3 nouveaux essais) donnent 20 s d'attente. Pour éviter d'attendre à chaque connexion, `radius-server dead-criteria` et `radius-server deadtime` marquent un serveur comme indisponible pendant un certain temps.

## Partie 5 : dépannage

### Tâche 12

Debug de FreeRADIUS au moment de la tentative sur R2 :

```
Ignoring request to auth address * port 1812 bound to server default from unknown client 10.1.2.2 port 1645 proto udp
```

Sans `ip radius source-interface`, R2 envoie ses requêtes depuis l'adresse de son interface de sortie, `10.1.2.2`, qui n'est pas un client déclaré. FreeRADIUS **ignore** la requête sans répondre. Côté R2, `debug radius authentication` montre des retransmissions, puis un délai dépassé :

```
RADIUS: Retransmit to (192.168.100.10:1812,1813) for id 1645/2
RADIUS: No response from (192.168.100.10:1812,1813) for id 1645/2
RADIUS/DECODE: No response from server
```

Pour IOS, le serveur est injoignable : il bascule sur la base locale. D'où ce comportement trompeur : `secours` passe, `netadmin` échoue. Correction :

```
R2(config)# aaa group server radius RAD-NETCORP
R2(config-sg-radius)#  ip radius source-interface Loopback0
```

Une loopback est toujours active et ne dépend d'aucune interface physique. On peut donc déclarer une seule adresse par équipement sur le serveur, quel que soit le chemin emprunté.

### Tâche 13

SW1 est un switch de niveau 2 : sa seule adresse est celle de `Vlan1`, `192.168.2.253`. Elle appartient au client `netcorp-switchs` (`192.168.2.0/24`) déclaré à la tâche 8, donc le serveur l'accepte.

## RADIUS ou TACACS+ ?

| | RADIUS | TACACS+ |
|---|---|---|
| Transport | UDP 1812/1813 (anciennement 1645/1646) | TCP 49 |
| Chiffrement | Seul le mot de passe | Tout le corps du paquet |
| AAA | Authentification et autorisation combinées | Les trois A séparés |
| Autorisation commande par commande | Non | Oui |
| Usage typique | Accès réseau des utilisateurs (802.1X, VPN, Wi-Fi) | Administration des équipements |
| Norme | Ouverte (RFC 2865/2866) | Développé par Cisco, décrit dans la RFC 8907 |

Configuration IOS équivalente en TACACS+, pour référence (lab 2.28) :

```
tacacs server TAC1
 address ipv4 192.168.100.10
 key Tacacs!Lab
aaa group server tacacs+ TAC-NETCORP
 server name TAC1
 ip tacacs source-interface Loopback0
aaa authentication login default group TAC-NETCORP local
aaa authorization exec default group TAC-NETCORP local
aaa authorization commands 15 default group TAC-NETCORP local
aaa accounting commands 15 default start-stop group TAC-NETCORP
```

### Tâche 14

`write memory` (ou `copy running-config startup-config`) sur chaque équipement modifié, puis **Export CFG** dans EVE pour qu'un Wipe te rende cet état final.

## Réponses aux questions d'entretien

1. **Authentication** (qui es-tu ?), **Authorization** (qu'as-tu le droit de faire ?), **Accounting** (qu'as-tu fait ?).
2. **TACACS+** pour l'administration des équipements : il chiffre tout le paquet et peut autoriser et tracer chaque commande. **RADIUS** pour l'accès des utilisateurs au réseau (802.1X, VPN), car c'est une norme ouverte prise en charge partout.
3. Uniquement si **aucun serveur RADIUS ne répond**. Un refus du serveur est définitif.
4. Pour présenter une **adresse stable**, indépendante du chemin et de l'état des interfaces physiques, et ne déclarer qu'un client par équipement sur le serveur.
5. `enable password` stocke le mot de passe en clair (type 0) ou brouillé (type 7, réversible). `enable secret` stocke une empreinte : type 5 (MD5, obsolète), 8 (PBKDF2) ou 9 (scrypt, recommandé).
6. Telnet transmet tout **en clair**, mot de passe compris (lab 0.03). SSH chiffre la session et authentifie le serveur par sa clé.
