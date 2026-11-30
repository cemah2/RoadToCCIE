# Solution · Lab 2.28 · AAA avancé : TACACS+ et RADIUS avec des serveurs Linux

> Sorties abrégées, données à titre indicatif.

## Partie 1 : les serveurs

### Tâche 1

```
lnx1$ sudo cp tac_plus.conf /etc/tacacs+/tac_plus.conf
lnx1$ sudo systemctl restart tacacs_plus
lnx1$ ss -tln | grep ':49 '
LISTEN  0  64  0.0.0.0:49  0.0.0.0:*
```

Dans le fichier : la clé est commune à tous les clients ; le groupe `admins` autorise tout (`default service = permit`) ; le groupe `operateurs` reçoit le niveau 15 (pour que les commandes `show` de niveau 15 soient possibles) mais chaque commande est filtrée par les règles `cmd`, évaluées dans l'ordre (`deny "running-config"` avant `permit ".*"`).

### Tâche 2

```
lnx1$ cat clients.conf-lab | sudo tee -a /etc/freeradius/3.0/clients.conf
lnx1$ sudo sed -i '1r authorize-lab' /etc/freeradius/3.0/mods-config/files/authorize
lnx1$ sudo systemctl stop freeradius
lnx1$ sudo freeradius -X
...
Ready to process requests

lnx1$ radtest carol 'Carol!2026' 127.0.0.1 0 testing123
Sent Access-Request Id 23 from 0.0.0.0:41229 to 127.0.0.1:1812 length 75
Received Access-Accept Id 23 from 127.0.0.1:1812 to 127.0.0.1:41229 length 58
	Service-Type = NAS-Prompt-User
	Cisco-AVPair = "shell:priv-lvl=15"
```

Le serveur accepte et renvoie deux attributs : `Service-Type = NAS-Prompt-User` (une session d'administration) et l'attribut propriétaire Cisco qui fixe le niveau de privilège. `testing123` est la clé du client `localhost`, prédéfini dans FreeRADIUS. Le mode `-X` affiche le traitement complet de chaque requête : c'est le premier outil de dépannage.

## Partie 2 : TACACS+ sur R1

### Tâche 3

Précautions : une session console ouverte, la liste `CONSOLE` définie **avant** de l'utiliser, et un `reload in 15` (sans sauvegarder) comme filet de sécurité.

```
aaa new-model
tacacs server TAC1
 address ipv4 10.0.50.20
 key Tacacs!2026
 timeout 3
aaa group server tacacs+ TAC-SRV
 server name TAC1
 ip tacacs source-interface Loopback0
aaa authentication login default group TAC-SRV local
aaa authentication login CONSOLE local
line con 0
 login authentication CONSOLE
line vty 0 4
 no login local

R1# test aaa group TAC-SRV alice Alice!2026 new-code
Sending password
User successfully authenticated
```

Sur les lignes VTY, `login local` n'a plus de sens avec AAA : c'est la liste `default` qui s'applique.

### Tâche 4

Sans autorisation *exec*, `alice` arrive au niveau 1 (`R1>`) : le routeur **ignore** le `priv-lvl` du serveur tant qu'il ne lui demande pas d'autorisation.

```
aaa authorization exec default group TAC-SRV local

lnx1$ ssh alice@10.255.0.1
R1# show privilege
Current privilege level is 15
```

### Tâche 5

```
aaa authorization commands 1 default group TAC-SRV local
aaa authorization commands 15 default group TAC-SRV local
aaa authorization config-commands

lnx1$ ssh bob@10.255.0.1
R1# show ip route ospf
O        10.255.0.2/32 [110/11] via 10.0.12.2, 00:41:02, Ethernet0/1
R1# show running-config
Command authorization failed.
R1# configure terminal
Command authorization failed.
```

`alice` peut tout faire. Chaque commande de niveau 1 ou 15 est envoyée au serveur avant d'être exécutée. Sans `aaa authorization config-commands`, les commandes **du mode configuration** ne seraient pas soumises à l'autorisation : un opérateur qui aurait obtenu `configure terminal` pourrait tout modifier.

La console n'est pas concernée : par défaut, l'autorisation des commandes ne s'applique pas à la console (il faudrait `aaa authorization console`). C'est voulu : en cas de panne du serveur, la console reste utilisable.

### Tâche 6

```
aaa accounting exec default start-stop group TAC-SRV
aaa accounting commands 1 default start-stop group TAC-SRV
aaa accounting commands 15 default start-stop group TAC-SRV

lnx1$ sudo tail /var/log/tac_plus.acct
Nov 30 14:02:11  10.255.0.1  bob    tty2  10.0.50.20  start  task_id=5   timezone=CET  service=shell
Nov 30 14:02:30  10.255.0.1  bob    tty2  10.0.50.20  stop   task_id=6   timezone=CET  service=shell  priv-lvl=15  cmd=show ip route ospf <cr>
Nov 30 14:03:12  10.255.0.1  alice  tty3  10.0.50.20  stop   task_id=9   timezone=CET  service=shell  priv-lvl=15  cmd=interface Loopback99 <cr>
Nov 30 14:03:40  10.255.0.1  bob    tty2  10.0.50.20  stop   task_id=7   timezone=CET  service=shell  elapsed_time=89
```

On sait qui (utilisateur et adresse d'origine), quand, sur quel équipement, et quelle commande exacte.

## Partie 3 : RADIUS sur R2

### Tâche 7

```
aaa new-model
radius server RAD1
 address ipv4 10.0.50.20 auth-port 1812 acct-port 1813
 key Radius!2026
 timeout 3
 retransmit 2
aaa group server radius RAD-SRV
 server name RAD1
 ip radius source-interface Loopback0
aaa authentication login default group RAD-SRV local
aaa authentication login CONSOLE local
aaa authorization exec default group RAD-SRV local
line con 0
 login authentication CONSOLE

lnx1$ ssh carol@10.255.0.2
R2# show privilege
Current privilege level is 15
lnx1$ ssh dave@10.255.0.2
R2> show privilege
Current privilege level is 1
```

Avec RADIUS, l'autorisation est **dans la même réponse** que l'authentification (`Access-Accept`) : le routeur lit `Cisco-AVPair = "shell:priv-lvl=15"`, à condition que l'autorisation *exec* soit configurée. La source doit être la Loopback0 : FreeRADIUS ne connaît que le client `10.255.0.2`, et ignore silencieusement les requêtes d'une autre adresse.

### Tâche 8

```
aaa accounting exec default start-stop group RAD-SRV

lnx1$ sudo cat /var/log/freeradius/radacct/10.255.0.2/detail-20261130
Mon Nov 30 14:12:41 2026
	Acct-Session-Id = "00000007"
	User-Name = "carol"
	Acct-Status-Type = Start
	Service-Type = NAS-Prompt-User
	NAS-IP-Address = 10.255.0.2
	Calling-Station-Id = "10.0.50.20"
```

RADIUS ne sait pas autoriser ni tracer une commande : il n'a pas de message prévu pour cela, seulement l'accès et la session. C'est la raison principale de TACACS+ pour l'administration.

## Partie 4 : quand le serveur ne répond plus

### Tâche 9

```
lnx1$ sudo systemctl stop tacacs_plus
lnx1$ ssh alice@10.255.0.1
alice@10.255.0.1's password:
Permission denied, please try again.
lnx1$ ssh admin@10.255.0.1
admin@10.255.0.1's password:
R1#
```

Le serveur ne répond pas (connexion TCP refusée, ou délai de 3 s dépassé) : c'est une **erreur**, et IOS passe à la méthode suivante, `local`. `alice` n'existe pas localement ; `admin`, si. L'autorisation des commandes bascule aussi en local (niveau 15 local : tout est permis).

### Tâche 10

Le serveur répond, et répond **non** : `admin` n'existe pas sur tac_plus. Une réponse négative (`FAIL`) **arrête** la liste de méthodes : le compte local n'est consulté que si le serveur est injoignable. C'est voulu : sinon un ancien mot de passe local, oublié de tous, resterait une porte d'entrée permanente.

### Tâche 11

```
R1(config)# tacacs server TAC1
R1(config-server-tacacs)#  key Mauvaise!Cle
R1# debug tacacs
R1# debug aaa authentication

TPLUS: Queuing AAA Authentication request 31 for processing
TPLUS: Authentication start packet created for 31(alice)
TPLUS: Using server 10.0.50.20
TPLUS(0000001F)/0/NB_WAIT: Started 3 sec timeout
TPLUS(0000001F)/0/READ: Invalid AUTHEN packet (check keys).
AAA/AUTHEN/LOGIN (0000001F): Method=TAC-SRV (tacacs+)
AAA/AUTHEN(0000001F): Status=ERROR
AAA/AUTHEN/LOGIN (0000001F): Method=LOCAL
AAA/AUTHEN(0000001F): Status=FAIL
```

Une clé incorrecte produit une **erreur** (le paquet ne se déchiffre pas), donc IOS bascule en local : `alice` échoue, `admin` réussit. Conséquence de sécurité : celui qui peut perturber le dialogue avec le serveur (clé changée, serveur coupé, flux filtré) réactive les comptes locaux. Ils doivent donc avoir des mots de passe forts, connus de peu de personnes, et chaque utilisation doit être tracée (Syslog, `login on-success log`).

```
R1(config-server-tacacs)#  key Tacacs!2026
R1# undebug all
```

### Tâche 12

| | TACACS+ | RADIUS |
|---|---|---|
| Transport | TCP 49 | UDP 1812 et 1813 (anciennement 1645 et 1646) |
| Chiffrement | Tout le corps du paquet | Seulement le mot de passe |
| Fonctions AAA | Séparées : chaque étape est un échange distinct | Authentification et autorisation dans la même réponse |
| Autorisation des commandes | Oui, commande par commande, avec *accounting* | Non |
| Origine | Cisco (aujourd'hui documenté dans la RFC 8907) | Standard IETF (RFC 2865 et 2866) |
| Usage typique | Administration des équipements | Accès au réseau : 802.1X, VPN, Wi-Fi |

## Réponses aux questions d'entretien

1. *Authentication* (qui es-tu ?), *Authorization* (qu'as-tu le droit de faire ?), *Accounting* (qu'as-tu fait ?).
2. TACACS+ sépare les fonctions et autorise chaque commande, avec une trace complète, et chiffre tout le paquet. RADIUS est standard, léger, pris en charge partout et porte EAP : c'est le protocole de l'accès au réseau.
3. Uniquement quand le groupe TACACS+ renvoie une **erreur** (aucun serveur joignable ou réponse invalide), jamais quand il refuse l'utilisateur.
4. Pour garder un accès de dernier recours qui ne dépend ni du réseau ni du serveur, et ne pas subir l'autorisation des commandes en cas de panne.
5. Si le serveur est injoignable et qu'aucune méthode de secours n'existe, plus aucune commande de niveau 15 n'est autorisée, y compris pour corriger le problème. D'où `local` (ou `if-authenticated`) en dernière méthode.
6. Par l'attribut propriétaire `Cisco-AVPair = "shell:priv-lvl=<n>"` (ou `Service-Type = Administrative-User` pour le niveau 15), lu à condition que `aaa authorization exec` soit configuré.
