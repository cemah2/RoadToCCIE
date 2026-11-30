# Solution · Lab 2.31 · Cisco ISE : déploiement et administration des équipements (TACACS+)

> Sorties abrégées, données à titre indicatif. Les chemins de menus sont ceux d'ISE 3.x.

## Partie 1 : déployer ISE

### Tâche 1

```
lnx1$ dig +short @10.0.99.20 ise1.netcorp.lab
10.0.99.30
lnx1$ dig +short @10.0.99.20 -x 10.0.99.30
ise1.netcorp.lab.
lnx1$ chronyc tracking | head -3
Reference ID    : B97B5433 (ntp.example.org)
Stratum         : 3
```

- **DNS** : ISE vérifie à l'installation que son propre nom se résout, dans les deux sens. Plus tard, les certificats, l'intégration Active Directory, les déploiements à plusieurs nœuds et les portails (invités, BYOD) reposent tous sur des noms.
- **NTP** : les certificats, Kerberos (Active Directory), la synchronisation entre nœuds et la corrélation des journaux exigent une heure juste. Un ISE désynchronisé refuse de rejoindre un déploiement et peut échouer à authentifier.

### Tâche 2

Réponses à l'assistant `setup` :

```
Enter hostname[]: ise1
Enter IP address[]: 10.0.99.30
Enter IP netmask[]: 255.255.255.0
Enter IP default gateway[]: 10.0.99.1
Do you want to configure IPv6 address? Y/N [N]: N
Enter default DNS domain[]: netcorp.lab
Enter primary nameserver[]: 10.0.99.20
Add secondary nameserver? Y/N [N]: N
Enter NTP server[time.nist.gov]: 10.0.99.20
Add another NTP server? Y/N [N]: N
Enter system timezone[UTC]: Europe/Paris
Enable SSH service? Y/N [N]: Y
Enter username[admin]: admin
Enter password: NetCorp!2026
```

```
ise1/admin# show application status ise
ISE PROCESS NAME                       STATE            PROCESS ID
--------------------------------------------------------------------
Database Listener                      running          30121
Database Server                        running          120 PROCESSES
Application Server                     running          41520
Profiler Database                      running          35210
ISE Indexing Engine                    running          43977
...
ise1/admin# show ntp
Configured NTP Servers:
  10.0.99.20
synchronised to NTP server (10.0.99.20) at stratum 4
```

### Tâche 3

La licence d'évaluation est active d'office pour **90 jours** et débloque tous les niveaux : *Essentials* (authentification 802.1X et MAB, invités de base), *Advantage* (profilage, BYOD, pxGrid, TrustSec), *Premier* (posture, conformité), ainsi que *Device Admin* (TACACS+). À l'expiration, l'interface reste accessible, mais ISE n'authentifie plus rien.

### Tâche 4

Le nœud unique (*Standalone*) assure les trois *personas* principales : **Administration** (PAN), **Monitoring** (MnT) et **Policy Service** (PSN). TACACS+ est un service du PSN, désactivé par défaut : il faut cocher *Enable Device Admin Service*. Sans cela, ISE n'écoute pas sur le port TCP 49.

### Tâche 5

| *Persona* | Rôle |
|---|---|
| **PAN** (*Policy Administration Node*) | L'interface d'administration et la base de configuration, répliquée vers tous les nœuds. Une primaire, une secondaire (bascule manuelle ou automatique). |
| **MnT** (*Monitoring and Troubleshooting*) | Collecte des journaux de tous les nœuds, *Live Logs*, rapports. Une primaire, une secondaire. |
| **PSN** (*Policy Service Node*) | Traite les requêtes RADIUS et TACACS+, les portails, le profilage. On en ajoute pour la charge et la redondance. |
| **pxGrid** | Partage du contexte (qui est connecté où, avec quel profil) avec d'autres produits (pare-feu, SIEM). |

Deux nœuds : chacun PAN + MnT + PSN (l'un primaire, l'autre secondaire pour PAN et MnT). Six nœuds pour 20 000 postes sur deux sites : deux nœuds PAN + MnT (un par site, primaire et secondaire) et quatre PSN (deux par site, derrière un répartiteur de charge ou listés dans les équipements), avec pxGrid activé sur deux d'entre eux.

## Partie 2 : l'administration des équipements par ISE

### Tâche 6

- *Network Device Groups* : sous *All Device Types*, créer `Routeurs` et `Switchs` ; sous *All Locations*, créer `Lyon`.
- *Network Devices > Add* :

| Champ | R1 | SW1 |
|---|---|---|
| *IP Address* | `10.0.99.1/32` | `10.0.99.11/32` |
| *Device Type* | `All Device Types#Routeurs` | `All Device Types#Switchs` |
| *Location* | `All Locations#Lyon` | `All Locations#Lyon` |
| *TACACS Authentication Settings* | Clé `Tacacs!2026` | Clé `Tacacs!2026` |
| *RADIUS Authentication Settings* | – | Clé `Radius!2026` |

L'adresse déclarée doit être l'adresse **source** des requêtes : d'où `ip tacacs source-interface` sur les équipements. Une requête d'une adresse inconnue est ignorée (journal *Unknown NAD*).

### Tâche 7

- *Groups > User Identity Groups > Add* : `ADMINS-RESEAU`, `OPERATEURS`.
- *Identities > Users > Add* : `alice` (mot de passe `Alice!2026`, groupe `ADMINS-RESEAU`), `bob` (`Bob!2026`, `OPERATEURS`).

### Tâche 8

`PROFIL-NIVEAU15` (*TACACS Profiles > Add*) : type de tâche *Shell*, *Default Privilege* 15, *Maximum Privilege* 15.

`CMD-TOUT` : cocher *Permit any command that is not listed below*, aucune ligne.

`CMD-LECTURE` (case décochée), dans cet ordre :

| *Grant* | *Command* | *Arguments* |
|---|---|---|
| `DENY` | `show` | `running-config.*` |
| `PERMIT` | `show` | `.*` |
| `PERMIT` | `ping` | `.*` |
| `PERMIT` | `traceroute` | `.*` |
| `PERMIT` | `terminal` | `length.*` |
| `PERMIT` | `exit` | |

Le profil (*shell profile*) dit **comment** la session démarre (niveau de privilège) ; le *command set* dit **quelles commandes** sont autorisées une fois connecté.

### Tâche 9

*Device Admin Policy Sets > +* :

- Nom `NetCorp-Equipements`, condition `DEVICE·Location EQUALS All Locations#Lyon`, protocoles autorisés `Default Device Admin`.
- *Authentication Policy* : règle `Default` → `Internal Users`.
- *Authorization Policy* :

| Règle | Condition | *Command Sets* | *Shell Profile* |
|---|---|---|---|
| `Admins` | `IdentityGroup·Name EQUALS User Identity Groups:ADMINS-RESEAU` | `CMD-TOUT` | `PROFIL-NIVEAU15` |
| `Operateurs` | `IdentityGroup·Name EQUALS User Identity Groups:OPERATEURS` | `CMD-LECTURE` | `PROFIL-NIVEAU15` |
| `Default` | – | `DenyAllCommands` | `Deny All Shell Profile` |

Les *policy sets* sont évalués de haut en bas ; la première condition vraie choisit le *policy set*, puis ses règles sont évaluées de haut en bas.

### Tâche 10

Sur SW1 (R1 est identique, avec `Ethernet0/0.99` comme source et sans la partie RADIUS) :

```
aaa new-model
tacacs server ISE1
 address ipv4 10.0.99.30
 key Tacacs!2026
 timeout 3
aaa group server tacacs+ ISE-TAC
 server name ISE1
 ip tacacs source-interface Vlan99
aaa authentication login default group ISE-TAC local
aaa authentication login CONSOLE local
aaa authorization exec default group ISE-TAC local
aaa authorization commands 1 default group ISE-TAC local
aaa authorization commands 15 default group ISE-TAC local
aaa authorization config-commands
aaa accounting exec default start-stop group ISE-TAC
aaa accounting commands 1 default start-stop group ISE-TAC
aaa accounting commands 15 default start-stop group ISE-TAC
line con 0
 login authentication CONSOLE
line vty 0 4
 no login local
```

```
R1# test aaa group ISE-TAC alice Alice!2026 new-code
Sending password
User successfully authenticated

lnx1$ ssh bob@r1.netcorp.lab
R1# show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
Ethernet0/0            unassigned      YES NVRAM  up                    up
Ethernet0/0.99         10.0.99.1       YES NVRAM  up                    up
...
R1# show running-config
Command authorization failed.
R1# configure terminal
Command authorization failed.
```

### Tâche 11

Dans *Operations > TACACS > Live Logs*, chaque ligne a un type : *Authentication* (connexion), *Authorization* (session, puis chaque commande) et *Accounting*. Le détail d'un refus de `bob` indique :

```
Type               Authorization
Status             Fail
Policy Set         NetCorp-Equipements
Authorization Rule Operateurs
Command Set        CMD-LECTURE
Command            show running-config
Failure Reason     13025 Command failed to match a Permit rule
```

(Le numéro et le libellé exact du motif peuvent varier selon la version.)

## Partie 3 : RADIUS et exploitation

### Tâche 12

```
radius server ISE1
 address ipv4 10.0.99.30 auth-port 1812 acct-port 1813
 key Radius!2026
 timeout 3
aaa group server radius ISE-RAD
 server name ISE1
 ip radius source-interface Vlan99

SW1# test aaa group ISE-RAD alice Alice!2026 new-code
User successfully authenticated
```

Dans *Operations > RADIUS > Live Logs*, la ligne de `alice` montre le *policy set* `Default` (le seul pour l'accès au réseau), la règle d'authentification `Default` (utilisateurs internes) et la règle d'autorisation `Basic_Authenticated_Access` (résultat `PermitAccess`). Le lab 2.32 remplacera ces règles par défaut.

### Tâche 13

```
ise1/admin# crypto host_key add host lnx1.netcorp.lab
host key fingerprint added
```

- *Repository > Add* : nom `LNX1-SFTP`, protocole `SFTP`, serveur `lnx1.netcorp.lab`, chemin `/home/sauvegarde/ise`, utilisateur `sauvegarde`, mot de passe `Sauvegarde!2026`.
- *Backup & Restore > Configuration Data Backup > Backup Now* : nom `ise1-config`, dépôt `LNX1-SFTP`, clé de chiffrement `Sauvegarde!2026`.

```
lnx1$ ls -l ~sauvegarde/ise
-rw-r--r-- 1 sauvegarde sauvegarde 98123456 Nov 30 16:42 ise1-config-CFG10-261130-1640.tar.gpg
```

Une licence d'évaluation expire au bout de 90 jours, et une réinstallation repart de zéro. La sauvegarde (chiffrée par la clé choisie) permet de restaurer toute la configuration sur une nouvelle installation. En production, on la planifie (*Schedule*) et on sauvegarde aussi les données de supervision (*Operational Data*) selon les besoins.

### Tâche 14

| ISE apporte | Au prix de |
|---|---|
| Une interface graphique, des politiques lisibles par d'autres équipes | 16 Go de RAM minimum (bien plus en production), une installation longue |
| Des journaux consultables et des rapports intégrés | Des licences par nombre de sessions, et par fonction |
| TACACS+ et RADIUS dans le même outil, avec les mêmes identités | Une courbe d'apprentissage et une interface parfois lente |
| 802.1X, MAB, profilage, invités, posture, TrustSec, pxGrid | Des mises à jour et correctifs réguliers à planifier |
| La haute disponibilité et la répartition des rôles | |

## Réponses aux questions d'entretien

1. *Administration* (PAN), *Monitoring* (MnT), *Policy Service* (PSN) et pxGrid.
2. Pour les certificats, Active Directory, la réplication entre nœuds et la corrélation des journaux.
3. Un ensemble de règles d'authentification et d'autorisation, choisi par une condition (type ou emplacement d'équipement, protocole, SSID…). Les *policy sets* sont évalués de haut en bas, et le premier dont la condition est vraie s'applique.
4. Le profil donne les attributs de la session (niveau de privilège) ; le *command set* filtre chaque commande.
5. Dans les *Live Logs* d'ISE (motif d'échec, règle appliquée), puis sur l'équipement : `debug aaa authentication`, `debug tacacs`, `show tacacs`. Si rien n'apparaît dans ISE : joignabilité, adresse source, clé, équipement non déclaré.
6. *Essentials*, *Advantage* et *Premier* (par session simultanée), plus *Device Admin* (TACACS+, par nœud) et les licences de machine virtuelle. L'évaluation de 90 jours donne tout.
