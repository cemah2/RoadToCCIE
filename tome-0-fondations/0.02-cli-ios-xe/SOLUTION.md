# Solution · Lab 0.02 · La CLI Cisco IOS-XE

> Sorties abrégées, données à titre indicatif.

Configurations finales : [`configs/solution/`](configs/solution/).

## Partie 1 : naviguer

**Tâche 1.**

| Mode | Invite | Pour y entrer |
|---|---|---|
| Utilisateur | `R1>` | Connexion |
| Privilégié | `R1#` | `enable` |
| Configuration globale | `R1(config)#` | `configure terminal` |
| Configuration d'interface | `R1(config-if)#` | `interface Ethernet0/0` |

`end` ou **Ctrl+Z** ramène directement au mode privilégié. `exit` remonte d'un niveau, et `disable` repasse en mode utilisateur.

**Tâche 2.** `show ip i?` liste les commandes qui commencent par `i` (`igmp`, `interface`…). `show ip interface ?` liste les mots-clés suivants (`brief`, un nom d'interface…). `sh ip int br` fonctionne parce que chaque abréviation est **unique** à son niveau. La touche **Tab** complète le mot.

**Tâche 3.**

| Commande | Message | Signification |
|---|---|---|
| `show ip interfce` | `% Invalid input detected at '^' marker.` | Le `^` pointe le premier caractère non reconnu |
| `show ip` | `% Incomplete command.` | Il manque au moins un argument |
| `s` | `% Ambiguous command: "s"` | Plusieurs commandes commencent par `s` |

**Tâche 4.**

```
R1# shwo run
Translating "shwo"...domain server (255.255.255.255)
% Bad IP address or host name
```

Le blocage dure plusieurs secondes : le routeur interprète `shwo` comme un nom d'hôte et tente de le résoudre. Correction : `no ip domain lookup`.

**Tâche 5.**

```
R1(config)# line con 0
R1(config-line)#  logging synchronous
R1(config-line)#  exec-timeout 30 0
R1(config-line)#  history size 50
```

Raccourcis utiles : **Ctrl+A** (début de ligne), **Ctrl+E** (fin de ligne), **Ctrl+R** (réaffiche la ligne en cours), **Ctrl+Shift+6** (interrompt un ping ou un traceroute).

## Partie 2 : configuration de base

**Tâche 6.**

```
R1(config)# interface Ethernet0/0
R1(config-if)#  description LAN 10.0.0.0/24 vers SW1 e0/0
R1(config-if)#  ip address 10.0.0.1 255.255.255.0
R1(config-if)#  no shutdown
SW1(config)# interface Vlan1
SW1(config-if)#  ip address 10.0.0.11 255.255.255.0
SW1(config-if)#  no shutdown
```

LNX1 : `sudo nmcli con mod "Wired connection 1" ipv4.method manual ipv4.addresses 10.0.0.200/24`, puis `sudo nmcli con up "Wired connection 1"`.

**Tâche 7.** `do show ip interface brief` : le préfixe `do` exécute une commande exec depuis n'importe quel mode de configuration.

**Tâche 8.**

```
R1# show running-config | include address
R1# show running-config | section line
R1# show running-config | begin interface
SW1# show ip interface brief | include up
```

Les filtres respectent les expressions régulières : `| include up|down`, `| exclude unassigned`.

## Partie 3 : sécuriser l'accès

**Tâche 9.**

```
R1(config)# banner motd ^
Equipement de lab RoadToCCIE - acces reserve.
^
R1(config)# enable algorithm-type scrypt secret Cisco!Lab
R1(config)# username admin privilege 15 algorithm-type scrypt secret Cisco!Lab
R1(config)# username noc privilege 1 algorithm-type scrypt secret Noc!Lab
```

**Tâche 10.**

```
line con 0
 password test                      <- type 0 : en clair
service password-encryption
line con 0
 password 7 0822455D0A16            <- type 7 : simplement masqué
enable secret 9 $9$...              <- type 9 : scrypt, véritable hachage
```

Le **type 7** est un chiffrement réversible, avec un algorithme public : n'importe quel outil le décode en une seconde. Il protège seulement d'un regard par-dessus l'épaule. Le **type 9** (scrypt) est un hachage salé et coûteux à attaquer : c'est le minimum pour les secrets. Le type 8 (PBKDF2-SHA256) est aussi acceptable, mais les types 4 et 5 sont dépréciés. Supprime le mot de passe de test avec `no password` sous `line con 0`.

**Tâche 11.**

```
R1(config)# ip domain name lab.local
R1(config)# crypto key generate rsa modulus 2048
R1(config)# ip ssh version 2
R1(config)# line vty 0 4
R1(config-line)#  login local
R1(config-line)#  transport input ssh

R1# show ip ssh
SSH Enabled - version 2.0
R1# show users
    Line       User       Host(s)              Idle       Location
*  0 con 0                idle                 00:00:00
 866 vty 0     admin      idle                 00:00:12 10.0.0.200
```

Avec `noc` (privilège 1), l'invite est `R1>` : `show running-config` est refusé. Les privilèges 2 à 14 permettent de créer des profils intermédiaires (`privilege exec level …`), mais en production on délègue cette gestion à un serveur AAA (TACACS+), vu au lab 1.10.

## Partie 4 : sauvegarde et retour arrière

**Tâche 12.** La running-config est en RAM, la startup-config en NVRAM. `copy running-config startup-config` (ou `write memory`) enregistre. `erase startup-config` (ou `write erase`) efface la configuration de démarrage : on l'utilise avant de remettre un équipement à zéro (retour d'usine, réaffectation), suivi d'un `reload` **sans** enregistrer.

**Tâches 13 et 14.**

```
R1# show file systems            <- sur IOL, le système de fichiers local s'appelle unix:
R1(config)# archive
R1(config-archive)#  path unix:R1-config
R1(config-archive)#  write-memory
R1# write memory
R1# write memory
R1# show archive
 The next archive file will be named unix:R1-config-3
 Archive #  Name
   1        unix:R1-config-1
   2        unix:R1-config-2 <- Most Recent

R1(config)# interface Ethernet0/0
R1(config-if)#  no ip address
R1# configure replace unix:R1-config-2 list
This will apply all necessary additions and deletions
to replace the current running configuration with the
contents of the specified configuration file...
Enter Y if you are sure you want to proceed. ? [no]: y
!Pass 1
!List of Commands:
interface Ethernet0/0
 ip address 10.0.0.1 255.255.255.0
end
Rollback Done
```

Sur un vrai routeur ou un C8000V, le chemin est `flash:` ou `bootflash:`. Le principe est le même.

**Tâche 15.**

```
R1(config)# alias exec sib show ip interface brief
R1# terminal length 0
```

`terminal length 0` ne vaut que pour la session en cours. C'est la première commande qu'envoient les scripts d'automatisation.

## Réponses aux questions d'entretien

1. `enable password` est stocké en clair (ou en type 7). `enable secret` est haché, et c'est lui qui l'emporte si les deux existent.
2. Le **type 7** est un encodage réversible, avec une clé publique connue. Ce n'est pas un hachage.
3. La **running-config** est la configuration active, en RAM. La **startup-config** est chargée au démarrage, depuis la NVRAM. Sans enregistrement, toute modification est perdue au redémarrage.
4. **Telnet** transmet tout en clair, mots de passe compris (tu le verras dans Wireshark au lab 0.03). **SSH** chiffre et authentifie la session.
5. `archive` associé à `configure replace`, ou en préventif `configure terminal revert timer` suivi de `configure confirm`.
