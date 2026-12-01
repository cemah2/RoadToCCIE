# Lab 1.16 · Supervision : Syslog, SNMP et sauvegarde des configurations

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 3 h 30|
| **Blueprint** | CCNA v2.0 : 5.6 (Syslog), 5.4 (SNMP), 4.2 (transferts sécurisés avec SCP) |
| **Prérequis** | Labs 0.04, 1.07 et 1.10 |
| **Technologies** | Niveaux de gravité Syslog, destinations des journaux, rsyslog (un fichier par équipement), SNMPv2c et SNMPv3 (`authPriv`), vues et groupes, OID et MIB, `snmpwalk`, traps et `snmptrapd`, `archive` (sauvegarde automatique par SCP, journal des modifications), copies SCP, SFTP et TFTP (`copy`, `ip scp server enable`), vérification d'empreinte (`verify /md5`) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Niveaux de gravité Syslog · destinations des journaux · rsyslog (un fichier par équipement) · SNMPv2c et SNMPv3 (`authPriv`) · vues et groupes · OID et MIB · `snmpwalk` · traps et `snmptrapd` · `archive` (sauvegarde automatique par SCP, journal des modifications) · copies SCP · SFTP et TFTP (`copy`, `ip scp server enable`) · vérification d'empreinte (`verify /md5`)
> - **Points du blueprint** : CCNA v2.0 : 5.6 (Syslog), 5.4 (SNMP), 4.2 (transferts sécurisés avec SCP)
> - **Avant de commencer** : Labs 0.04, 1.07 et 1.10
> - **Au programme** : 13 tâches, 9 tests de validation, 6 questions d'entretien
> - **Fiches de révision** : [Supervision et gestion](../../docs/fiches/services-ip.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

L'équipe d'exploitation de NetCorp découvre les pannes par les appels des utilisateurs. Personne ne sait qui a modifié quoi sur les équipements, et la dernière sauvegarde des configurations date de la mise en service. Tu vas mettre en place les trois piliers de la supervision de base : des **journaux** centralisés, l'interrogation **SNMP** et les alertes (traps), et une **sauvegarde automatique** des configurations, avec le journal de chaque modification.

## Objectifs

- Choisir les niveaux de gravité et les destinations des journaux.
- Centraliser les journaux sur un serveur rsyslog, un fichier par équipement.
- Interroger un équipement en SNMPv2c, puis passer en SNMPv3 chiffré.
- Recevoir des traps SNMP.
- Sauvegarder automatiquement les configurations par SCP et tracer chaque commande saisie.

## Topologie

![Topologie du lab 1.16](topology.svg)

<!-- labgen:resources:start -->
**4 nœuds** : 1 × Linux Lubuntu 20.04 (bureau), 2 × Routeur IOL-XE 17.15, 1 × Switch IOL-L2-XE 17.15  
**RAM estimée** : ~3.2 Go · Fichier EVE : [`eve/Lab-1-16-Supervision.zip`](eve/Lab-1-16-Supervision.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **LNX1** | e0 | `192.168.100.20/24` | R1 e0/0 |
| **LNX1** | e1 | - | INTERNET (réseau) |
| **R1** | Ethernet0/0 | `192.168.100.254/24` | LNX1 e0 |
| **R1** | Ethernet0/1 | `10.1.2.1/24` | R2 e0/1 |
| **R1** | Loopback0 | `10.255.0.1/32` | Source Syslog, SNMP, SCP |
| **R2** | Ethernet0/0 | `192.168.2.254/24` | SW1 e0/0 |
| **R2** | Ethernet0/1 | `10.1.2.2/24` | R1 e0/1 |
| **R2** | Loopback0 | `10.255.0.2/32` | Source Syslog, SNMP, SCP |
| **SW1** | Ethernet0/0 | - | R2 e0/0 |
| **SW1** | Vlan1 | `192.168.2.253/24` | Management |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| Serveur de supervision | LNX1, `192.168.100.20` |
| Communauté SNMPv2c en lecture (partie 2, temporaire) | `NetC0rpRO` |
| Utilisateur SNMPv3 | `supervision`, groupe `GRP-SUPERVISION`, authentification SHA `Snmp!Auth2026`, chiffrement AES 128 `Snmp!Priv2026` |
| Communauté des traps (SNMPv2c) | `NetC0rpTrap` |
| Compte de sauvegarde sur LNX1 | `sauvegarde` / `Sauvegarde!2026`, dossier `/home/sauvegarde/sauvegardes` |

## Mise en place

1. Importe `eve/Lab-1-16-Supervision.zip` et démarre tous les nœuds.
2. R1, R2 et SW1 sont adressés et OSPF tourne entre les routeurs.
3. Prépare LNX1 comme aux labs 1.10 et 1.15 (`ens3` vers le lab, `ens4` vers Internet), à la main ou avec le script [`preparation-lnx1.sh`](configs/solution/LNX1/preparation-lnx1.sh). Il installe les outils SNMP, `snmptrapd`, le serveur SSH et `tcpdump`, sans rien configurer.

## Règles

- Toutes les sources (Syslog, SNMP, SCP) sont la **Loopback0** des routeurs et `Vlan1` sur le switch.
- Seul LNX1 peut interroger les équipements en SNMP (ACL standard `SNMP-SUPERVISION`).

## Tâches

### Partie 1 : Syslog

**Tâche 1.** Sur R1, désactive puis réactive la Loopback0, puis affiche `show logging`. Pour un des messages, identifie : l'horodatage, la *facility*, le niveau de gravité, le mnémonique. Que signifie le niveau 5 ?

**Tâche 2.** Sur R1, R2 et SW1 :
- horodatage à la milliseconde, en heure locale (CET/CEST), et numéros de séquence ;
- journal en mémoire de 64 000 octets, niveau `informational` ;
- console limitée aux messages `warnings` et plus graves ;
- envoi au serveur `192.168.100.20`, niveau `informational`, depuis l'interface source imposée.

**Tâche 3.** Sur LNX1, configure rsyslog pour recevoir les journaux en UDP 514 et les ranger dans `/var/log/reseau/<adresse-source>.log`. Provoque des événements sur chaque équipement et vérifie les trois fichiers.

**Tâche 4.** Sur R1, passe temporairement `logging trap` à `warnings` et refais la tâche 1. Que reçoit le serveur ? Remets `informational`.

### Partie 2 : SNMP

**Tâche 5.** Sur R1, crée la communauté `NetC0rpRO` en lecture seule, limitée à LNX1, et renseigne la localisation et le contact. Depuis LNX1, récupère avec `snmpwalk` la branche *system* (`1.3.6.1.2.1.1`), puis l'état des interfaces (`ifOperStatus`, `1.3.6.1.2.1.2.2.1.8`). Capture une requête sur le lien LNX1–R1 : que vois-tu en clair ?

**Tâche 6.** Passe en **SNMPv3** sur les trois équipements : vue `VUE-COMPLETE` (tout l'arbre `iso`), groupe `GRP-SUPERVISION` en `priv`, utilisateur `supervision` (SHA et AES 128), accès limité par l'ACL. Interroge chaque équipement depuis LNX1 en SNMPv3. Supprime ensuite la communauté `NetC0rpRO`. Pourquoi l'utilisateur n'apparaît-il pas dans `show running-config` ?

**Tâche 7.** Envoie des **traps** SNMPv2c (communauté `NetC0rpTrap`) vers LNX1, pour les changements d'état des liens, les démarrages et les modifications de configuration. Sur LNX1, configure `snmptrapd` puis lance-le au premier plan (`sudo snmptrapd -f -Lo`). Provoque un `shutdown` / `no shutdown` sur la Loopback0 de R2 et observe les traps. Que remarques-tu dans `show running-config | include community` ?

### Partie 3 : sauvegarde et traçabilité

**Tâche 8.** Sur LNX1, crée l'utilisateur `sauvegarde` et son dossier `sauvegardes`. Depuis R1, copie manuellement la configuration en cours vers LNX1 par **SCP**.

**Tâche 9.** Configure l'**archive** sur les trois équipements : une sauvegarde à chaque `write memory` et au moins une fois par jour, vers `scp://…/sauvegardes/` avec le nom de l'équipement dans le nom du fichier. Fais un `write memory` sur chaque équipement et vérifie les fichiers sur LNX1.

**Tâche 10.** Active le **journal des modifications** (`archive log config`) : chaque commande de configuration est enregistrée, envoyée au Syslog, et les mots de passe sont masqués. Modifie la description d'une interface de R1 : retrouve la commande dans `show archive log config all` et dans `/var/log/reseau/10.255.0.1.log`. Compare enfin deux sauvegardes avec `show archive config differences`.

**Tâche 11.** Sauvegarde les configurations.

### Partie 5 : copier des fichiers vers et depuis l'équipement (CCNA 4.2)

**Tâche 12.** Sans attendre l'archive automatique, copie à la main la configuration courante de R1 vers LNX1 avec **SCP** (`copy running-config scp:`), puis récupère-la depuis LNX1 avec `scp` dans l'autre sens (le serveur SSH de R1 fait aussi serveur SCP : `ip scp server enable`). Fais la même chose en **SFTP** (`copy running-config sftp:`) et, pour la comparaison, en **TFTP** si un serveur est disponible sur LNX1. Pour chacun des trois : quel port, quel chiffrement, quelle authentification ? Lequel choisis-tu pour transférer une image IOS de 500 Mo, et pourquoi ?

**Tâche 13.** Liste le contenu de la mémoire flash de R1 (`dir`), vérifie l'espace libre, puis transfère un fichier de LNX1 vers la flash (`copy scp: flash:`), vérifie son empreinte (`verify /md5 flash:<fichier>`) et supprime-le. Pourquoi vérifier l'empreinte d'une image avant de la déclarer image de démarrage (`boot system`) ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Supervision et gestion** ([fiche](../../docs/fiches/services-ip.md))
>   - SNMPv3 : `snmp-server group … v3 priv` **puis** `snmp-server user … v3 auth sha … priv aes 128 …` ; l'utilisateur n'apparaît pas dans la *running-config* (c'est normal), vérifie avec `show snmp user`.
>   - `snmp-server community public RO` sans ACL = lecture de toute la configuration depuis n'importe où ; et SNMPv2c ne chiffre rien.
>   - Avec une VRF de gestion, chaque service doit la connaître : `logging host … vrf MGMT`, `ntp server … vrf MGMT` (ou `ntp source`), `snmp-server host … vrf MGMT`, `ip tftp source-interface`, `ip ssh source-interface`.
>   - SPAN : une session a une seule destination ; le port de destination ne transmet plus de trafic normal ; et RSPAN exige un VLAN `remote-span` sur **tous** les switches traversés.
>   - Flexible NetFlow : `flow record` + `flow exporter` + `flow monitor`, puis `ip flow monitor … input` sur l'interface ; oublier d'appliquer sur l'interface est l'erreur numéro un (`show flow monitor … cache` vide).
>   - La sauvegarde par `copy running-config tftp` sans `write memory` sauvegarde la configuration **courante**, pas celle qui redémarrera ; compare toujours avec `show archive config differences`.
> - **Services IP (DHCP, DNS, NTP)** ([fiche](../../docs/fiches/services-ip.md))
>   - Sans `ip helper-address` sur l'interface **côté clients**, le broadcast DHCP ne traverse pas le routeur ; et le serveur doit avoir une route de retour vers le sous-réseau des clients (l'adresse source du relais est l'interface du routeur).
>   - `ip helper-address` relaie aussi TFTP, DNS, NetBIOS, TACACS, etc. (8 ports UDP) : `no ip forward-protocol udp …` pour limiter.
>   - Le pool DHCP du routeur est choisi par le **sous-réseau de l'interface réceptrice** (ou du relais) : un pool dont le `network` ne correspond à aucune interface ne sert jamais.
>   - NTP met plusieurs minutes à se synchroniser (`show ntp associations` : `*` devant le pair) ; `ntp master` sans source externe est une horloge locale, utile en lab, à stratum 8 par défaut.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show logging` | `Trap logging: level informational`, `Logging to 192.168.100.20`, tampon de 64 000 octets |
| `ls /var/log/reseau/` sur LNX1 | `10.255.0.1.log`, `10.255.0.2.log`, `192.168.2.253.log` |
| `snmpwalk -v3 -l authPriv -u supervision -a SHA -A 'Snmp!Auth2026' -x AES -X 'Snmp!Priv2026' 10.255.0.1 1.3.6.1.2.1.1` | `sysDescr` (`Cisco IOS Software…`), `sysContact`, `sysName`, `sysLocation` |
| La même requête depuis R2 vers R1 | Aucune réponse (ACL) |
| `show snmp user` | `supervision`, `Authentication Protocol: SHA`, `Privacy Protocol: AES128`, groupe `GRP-SUPERVISION` |
| `snmptrapd -f -Lo` pendant le `shutdown` | Un trap `linkDown` (`1.3.6.1.6.3.1.1.5.3`), puis un `linkUp` |
| `ls /home/sauvegarde/sauvegardes/` | `R1-<date>-0`, `R2-…`, `SW1-…` |
| `show archive log config all` | La commande de description, avec l'utilisateur et la ligne d'origine |
| `dir flash:` et `verify /md5` (R1) | Fichier transféré présent, empreinte affichée, puis supprimé |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show logging` → `Trap logging: level informational`, `Logging to 192.168.100.20`, tampon de 64 000 octets
> - [ ] `ls /var/log/reseau/` sur LNX1 → `10.255.0.1.log`, `10.255.0.2.log`, `192.168.2.253.log`
> - [ ] `snmpwalk -v3 -l authPriv -u supervision -a SHA -A 'Snmp!Auth2026' -x AES -X 'Snmp!Priv2026' 10.255.0.1 1.3.6.1.2.1.1` → `sysDescr` (`Cisco IOS Software…`), `sysContact`, `sysName`, `sysLocation`
> - [ ] La même requête depuis R2 vers R1 → Aucune réponse (ACL)
> - [ ] `show snmp user` → `supervision`, `Authentication Protocol: SHA`, `Privacy Protocol: AES128`, groupe `GRP-SUPERVISION`
> - [ ] `snmptrapd -f -Lo` pendant le `shutdown` → Un trap `linkDown` (`1.3.6.1.6.3.1.1.5.3`), puis un `linkUp`
> - [ ] `ls /home/sauvegarde/sauvegardes/` → `R1-<date>-0`, `R2-…`, `SW1-…`
> - [ ] `show archive log config all` → La commande de description, avec l'utilisateur et la ligne d'origine
> - [ ] `dir flash:` et `verify /md5` (R1) → Fichier transféré présent, empreinte affichée, puis supprimé
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Niveaux de gravité Syslog · destinations des journaux · rsyslog (un fichier par équipement) · SNMPv2c et SNMPv3 (`authPriv`) · vues et groupes · OID et MIB · `snmpwalk` · traps et `snmptrapd` · `archive` (sauvegarde automatique par SCP, journal des modifications) · copies SCP · SFTP et TFTP (`copy`, `ip scp server enable`) · vérification d'empreinte (`verify /md5`).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : les huit niveaux de gravité</summary>

0 *emergencies*, 1 *alerts*, 2 *critical*, 3 *errors*, 4 *warnings*, 5 *notifications*, 6 *informational*, 7 *debugging*. Un niveau configuré inclut tous les niveaux plus graves (de numéro inférieur). Moyen mnémotechnique anglais : « **E**very **A**wesome **C**isco **E**ngineer **W**ill **N**eed **I**ce cream **D**aily ».
</details>

<details>
<summary>Tâche 3 : rsyslog</summary>

Crée un fichier dans `/etc/rsyslog.d/` qui charge le module `imudp`, écoute sur le port 514, et écrit dans un fichier dont le nom dépend de `%FROMHOST-IP%` (modèle `template` et action `omfile` avec `dynaFile`). Puis `sudo systemctl restart rsyslog`. Exemple complet : [`30-reseau.conf`](configs/solution/LNX1/30-reseau.conf).
</details>

<details>
<summary>Tâche 5 : sans fichiers MIB</summary>

Ubuntu n'installe pas les fichiers MIB : `snmpwalk` affiche les OID sous forme numérique (`iso.3.6.1.2.1.1.5.0`). Pour avoir les noms, installe `snmp-mibs-downloader` (dépôt *multiverse*) et commente la ligne `mibs :` de `/etc/snmp/snmp.conf`. Ce n'est pas nécessaire pour le lab.
</details>

<details>
<summary>Tâche 6 : les trois briques de SNMPv3 sur IOS</summary>

Une **vue** (ce qu'on a le droit de lire), un **groupe** (niveau de sécurité `noauth`, `auth` ou `priv`, vue en lecture et ACL), un **utilisateur** (membre d'un groupe, avec ses clés d'authentification et de chiffrement).
</details>

<details>
<summary>Tâche 9 : syntaxe de l'archive</summary>

```
archive
 path scp://utilisateur:motdepasse@serveur/dossier/$h-
 write-memory
 time-period 1440
```
`$h` est remplacé par le nom d'hôte. IOS ajoute la date et un numéro au nom du fichier. Pour que la connexion SSH parte de la bonne adresse : `ip ssh source-interface`.
</details>

## Pour aller plus loin

- Passe aussi les **traps en SNMPv3** : il faut déclarer sur `snmptrapd` l'*engine ID* de chaque équipement (`show snmp engineID`).
- Installe un vrai outil de supervision (LibreNMS ou Zabbix) : c'est le sujet du lab 3.26.
- Mets les sauvegardes sous **Git** sur LNX1 et observe l'historique des modifications avec `git diff`.
- Fais pointer l'archive automatique (tâche 9) vers SFTP plutôt que SCP.

## Questions d'entretien

1. Citez les huit niveaux de gravité Syslog. Quel niveau envoie-t-on en général au serveur ?
2. Quelle est la différence entre une requête SNMP (*get*, *walk*) et un trap ?
3. Qu'apporte SNMPv3 par rapport à SNMPv2c ?
4. Qu'est-ce qu'une MIB et un OID ?
5. Pourquoi utiliser une loopback comme source des journaux et de SNMP ?
6. Comment savoir qui a modifié la configuration d'un routeur, et quand ?

## Solution

[SOLUTION.md](SOLUTION.md), les configurations de [R1](configs/solution/R1.cfg), [R2](configs/solution/R2.cfg) et [SW1](configs/solution/SW1.cfg), et les fichiers de [LNX1](configs/solution/LNX1/).
