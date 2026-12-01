# Lab 2.27 · Gestion sécurisée : VRF de gestion, SSH, NTP authentifié, Syslog et SNMPv3 avancés

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h |
| **Blueprint** | ENCOR v1.2 3.3.a (NTP et PTP), 4.1 (SNMP, Syslog), 5.1.a (lignes et authentification locale) ; services d'infrastructure d'ENARSI |
| **Prérequis** | Lab 1.16 (Syslog, SNMPv3 de base, SCP), lab 2.12 (VRF-Lite) |
| **Technologies** | VRF de gestion hors bande, `access-class … vrf-also`, SSHv2, secrets `scrypt`, `login block-for`, SCP, NTP authentifié (MD5), `ntp access-group`, chrony, Syslog en TCP dans une VRF, `logging discriminator`, journal des modifications (`archive log config`), SNMPv3 avec vues restreintes et écriture limitée, traps SNMPv3 et *engine ID*, PTP (lecture de configuration) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : VRF de gestion hors bande · `access-class … vrf-also` · SSHv2 · secrets `scrypt` · `login block-for` · SCP · NTP authentifié (MD5) · `ntp access-group` · chrony · Syslog en TCP dans une VRF · `logging discriminator` · journal des modifications (`archive log config`) · SNMPv3 avec vues restreintes et écriture limitée · traps SNMPv3 et *engine ID* · PTP (lecture de configuration)
> - **Points du blueprint** : ENCOR v1.2 3.3.a (NTP et PTP), 4.1 (SNMP, Syslog), 5.1.a (lignes et authentification locale) ; services d'infrastructure d'ENARSI
> - **Avant de commencer** : Lab 1.16 (Syslog, SNMPv3 de base, SCP), lab 2.12 (VRF-Lite)
> - **Au programme** : 16 tâches, 9 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 00 · P2 ≈ 1 h 15 · P3 ≈ 1 h 00 · P4 ≈ 45 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Supervision et gestion](../../docs/fiches/services-ip.md) · [VRF-Lite et segmentation](../../docs/fiches/vrf.md) · [Accès sécurisé et AAA](../../docs/fiches/aaa.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

L'audit de sécurité de NetCorp est sévère : Telnet ouvert, mots de passe réversibles, communauté SNMP `public`, horloges désynchronisées (impossible de corréler les journaux), aucun journal des modifications. Les équipements ont déjà une interface dans une **VRF de gestion hors bande** (`MGMT`), reliée au serveur de supervision LNX1, mais rien n'y est configuré.

Le lab 1.16 a posé les bases (Syslog, SNMPv3, SCP). Ici, tu vas tout faire fonctionner **dans la VRF de gestion**, avec les pièges que cela implique, et durcir chaque service.

## Objectifs

- Administrer les équipements par une VRF de gestion, en SSH uniquement.
- Construire une hiérarchie NTP authentifiée et la protéger.
- Centraliser les journaux en TCP et tracer chaque modification.
- Restreindre SNMPv3 au strict nécessaire, en lecture comme en écriture, et recevoir des traps SNMPv3.
- Lire une configuration PTP.

## Topologie

![Topologie du lab 2.27](topology.svg)

<!-- labgen:resources:start -->
**5 nœuds** : 2 × Routeur IOL-XE 17.15, 1 × Switch IOL-L2-XE 17.15, 1 × Linux Lubuntu 20.04 (bureau), 1 × PC virtuel (VPCS)  
**RAM estimée** : ~3.2 Go · Fichier EVE : [`eve/Lab-2-27-Gestion-securisee.zip`](eve/Lab-2-27-Gestion-securisee.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **R1** | Ethernet0/0 | `10.0.12.1/24` | R2 e0/0 |
| **R1** | Ethernet0/3 | `10.0.99.1/24` | SW-OOB e0/1 |
| **R1** | Loopback0 | `10.255.0.1/32` | Router-ID, serveur NTP interne |
| **R2** | Ethernet0/0 | `10.0.12.2/24` | R1 e0/0 |
| **R2** | Ethernet0/1 | `10.2.10.254/24` | PC2 eth0 |
| **R2** | Ethernet0/3 | `10.0.99.2/24` | SW-OOB e0/2 |
| **R2** | Loopback0 | `10.255.0.2/32` | Router-ID, source NTP |
| **SW-OOB** | Ethernet0/0 | - | LNX1 e0 |
| **SW-OOB** | Ethernet0/1 | - | R1 e0/3 |
| **SW-OOB** | Ethernet0/2 | - | R2 e0/3 |
| **LNX1** | e0 | `10.0.99.20/24` | SW-OOB e0/0 |
| **LNX1** | e1 | - | INTERNET (réseau) |
| **PC2** | eth0 | `10.2.10.10/24` | R2 e0/1 |
<!-- labgen:addressing:end -->

Les interfaces `Ethernet0/3` de R1 et R2 sont dans la VRF `MGMT`. LNX1 n'a aucune route vers les adresses de production : il ne voit les routeurs que par le réseau `10.0.99.0/24`.

## Mise en place

1. Importe `eve/Lab-2-27-Gestion-securisee.zip` et démarre tous les nœuds.
2. Prépare LNX1 avec le script [`preparation-lnx1.sh`](configs/solution/LNX1/preparation-lnx1.sh) (`ens3` vers le réseau de gestion, `ens4` vers Internet). Il installe chrony, les outils SNMP, `snmptrapd` et `tcpdump`, sans les configurer.
3. Vérifie que LNX1 joint `10.0.99.1` et `10.0.99.2`.

## Règles

| Élément | Valeur |
|---|---|
| Comptes | `admin` / `NetCorp!2026` (secret `scrypt`), aussi pour `enable` |
| Accès d'administration | SSHv2 seulement, depuis `10.0.99.0/24` (ACL `MGMT-ACCESS`), déconnexion après 10 min d'inactivité |
| Clé NTP | Identifiant 1, MD5, `NetCorpNtp2026` |
| Hiérarchie NTP | LNX1 → R1 (par la VRF `MGMT`) → R2 (par les Loopback0, dans la table globale) |
| Syslog | LNX1, TCP 601, niveau *informational*, un fichier par équipement |
| SNMPv3 | Groupe `GRP-SUPERVISION` (`priv`), utilisateur `supervision`, SHA `Snmp!Auth2026`, AES 128 `Snmp!Priv2026`, depuis LNX1 seulement (ACL `ACL-SNMP`) |
| Fuseau horaire | CET, heure d'été CEST |

## Tâches

### Partie 1 : l'accès d'administration

**Tâche 1.** Depuis LNX1, essaie `telnet 10.0.99.1`. Pourquoi la connexion est-elle refusée, alors que l'ACL `MGMT-ACCESS` autorise bien `10.0.99.0/24` ? Corrige depuis la console.

**Tâche 2.** *(Audit)* Relève toutes les faiblesses de la configuration initiale de R1. Prouve que le mot de passe `enable` est réversible : retrouve-le en clair sur le routeur lui-même.

**Tâche 3.** Durcis R1 et R2 :

- secrets `scrypt` pour `enable` et `admin`, longueur minimale de 10 caractères ;
- AAA local (`aaa new-model`) pour la connexion et l'autorisation *exec* ;
- SSHv2 avec une clé RSA de 2 048 bits nommée `SSH`, délai de 60 s, 3 essais ;
- VTY en SSH seulement, déconnexion après 10 min ;
- blocage de 120 s après 3 échecs en 60 s, journalisation des connexions réussies et échouées ;
- suppression du serveur HTTP et de la communauté `public`.

Vérifie depuis LNX1 (`ssh admin@10.0.99.1`), puis provoque le blocage avec trois mauvais mots de passe. Que montre `show login` ? Quel est le risque de cette protection ?

**Tâche 4.** Depuis LNX1, récupère la configuration de R2 par SCP, **sans** taper de commande sur R2 : `scp admin@10.0.99.2:running-config r2.cfg`. Qu'a-t-il fallu activer ?

### Partie 2 : NTP

**Tâche 5.** Sur LNX1, configure chrony pour servir l'heure au réseau de gestion, avec la clé 1, et pour continuer à la servir (strate 8) même sans Internet. Les lignes à ajouter sont dans [`chrony-lab.conf`](configs/solution/LNX1/chrony-lab.conf) et [`chrony.keys`](configs/solution/LNX1/chrony.keys). Vérifie avec `chronyc tracking`.

**Tâche 6.** Sur R1, configure le fuseau horaire puis NTP authentifié vers LNX1, **dans la VRF `MGMT`**. Vérifie `show ntp associations`, `show ntp associations detail` (l'association est-elle authentifiée ?) et `show ntp status`. Quelle est la strate de R1 ?

**Tâche 7.** Sur R2, configure NTP authentifié vers la Loopback0 de R1, avec la Loopback0 de R2 comme source. Quelle est la strate de R2 ?

**Tâche 8.** R1 ne doit **servir** l'heure qu'aux Loopback0 du réseau (`10.255.0.0/24`), sans accepter de requêtes de contrôle. Ajoute d'abord **uniquement** `ntp access-group serve-only` avec l'ACL `ACL-NTP-CLIENTS`. Observe `show ntp associations` sur R1 pendant quelques minutes. Que se passe-t-il, et pourquoi ? Corrige. Protège aussi R2 : il ne doit échanger avec personne d'autre que R1.

**Tâche 9.** *(Papier : PTP)* Sur un Catalyst 9300 d'un atelier, on trouve :

```
ptp mode boundary delay-req
ptp priority1 100
ptp priority2 128
ptp domain 0
```

1. Qu'est-ce qu'une horloge *boundary* ? Une horloge *transparent* ?
2. Comment l'horloge maîtresse (*grandmaster*) est-elle élue ? Ce commutateur a-t-il des chances de l'être face à une horloge GPS en `priority1 1` ?
3. Pourquoi PTP est-il bien plus précis que NTP ? Pour quels usages ?

### Partie 3 : Syslog et traçabilité

**Tâche 10.** Sur LNX1, configure rsyslog pour recevoir en TCP 601 et ranger les messages par équipement (fichier [`30-reseau.conf`](configs/solution/LNX1/30-reseau.conf)). Vérifie que le port écoute (`ss -tln`).

**Tâche 11.** Sur R1 et R2 : horodatage local à la milliseconde avec le fuseau, nom de l'équipement dans chaque message, envoi en TCP 601 vers LNX1 **par la VRF `MGMT`**, niveau *informational*. Vérifie `show logging` et le fichier de chaque routeur sur LNX1. Pourquoi TCP plutôt qu'UDP ? Quel est le revers ?

**Tâche 12.** Active le journal des modifications (envoi vers Syslog, sans afficher les mots de passe). Connecte-toi en SSH, modifie une description, échoue une connexion. Retrouve les trois événements dans le fichier de LNX1 et dans `show archive log config all`.

**Tâche 13.** Le tampon local (64 000 octets) se remplit de messages `%LINEPROTO-5-UPDOWN`, redondants avec `%LINK-3-UPDOWN`. Crée le discriminateur `BRUIT` et applique-le **au tampon seulement**. Vérifie avec un `shutdown` puis `no shutdown` sur `Ethernet0/1` de R2 : que voit-on dans `show logging`, et sur LNX1 ?

### Partie 4 : SNMPv3

**Tâche 14.** Sur R1 et R2 :

- vue `VUE-LECTURE` : tout l'arbre `iso`, **sauf** les branches USM (`1.3.6.1.6.3.15`), VACM (`1.3.6.1.6.3.16`) et *community* (`1.3.6.1.6.3.18`) ;
- vue `VUE-ECRITURE` : seulement `ifAdminStatus` (`1.3.6.1.2.1.2.2.1.7`) ;
- groupe et utilisateur selon les règles, localisation, contact, index d'interface persistants.

Depuis LNX1 : lis la branche *system* de R2, puis la branche USM. Essaie de modifier `sysContact`. Enfin, éteins `Ethernet0/1` de R2 par SNMP, puis rallume-la. Pourquoi exclure ces trois branches ?

**Tâche 15.** Envoie des traps SNMPv3 (`priv`) de R1 et R2 vers LNX1, par la VRF `MGMT`, pour les changements d'état des liens et de configuration. Sur LNX1, configure `snmptrapd` ([modèle](configs/solution/LNX1/snmptrapd.conf)) : pourquoi faut-il l'*engine ID* de chaque routeur ? Vérifie avec le `snmpset` de la tâche 14 et une modification de configuration (`journalctl -u snmptrapd -f`).

**Tâche 16.** *(Papier)* Que se passe-t-il pour l'utilisateur `supervision` si l'*engine ID* d'un routeur change ? Quelle différence entre un *trap* et un *inform* ? Pour un *inform* SNMPv3, de qui faut-il connaître l'*engine ID* ?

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
> - **VRF-Lite et segmentation** ([fiche](../../docs/fiches/vrf.md))
>   - Attribuer une interface à une VRF (`vrf forwarding`) **efface son adresse IP** : remets-la juste après, dans la même session.
>   - Chaque protocole doit être lancé dans la VRF : `router ospf 2 vrf CLIENT`, `address-family ipv4 vrf CLIENT` en BGP/EIGRP ; un `network` dans le processus global ne voit pas les interfaces de la VRF.
>   - `ping`, `traceroute`, `telnet`, `show ip route` : tous ont besoin de `vrf NOM` ; un ping sans VRF qui échoue ne prouve rien.
>   - La fuite de routes par `route-target import/export` n'a d'effet que si BGP est configuré avec les `address-family ipv4 vrf` concernées, même sans voisin ; sinon utilise des routes statiques inter-VRF (`ip route vrf A … <next-hop> global`).
> - **Accès sécurisé et AAA** ([fiche](../../docs/fiches/aaa.md))
>   - SSH exige `hostname` + `ip domain-name` **avant** `crypto key generate rsa modulus 2048`, puis `login local` et `transport input ssh` sur les lignes VTY.
>   - `aaa new-model` change immédiatement l'authentification de **toutes** les lignes : garde une session ouverte et prépare `aaa authentication login default local` avant de le taper.
>   - La liste de méthodes `group tacacs+ local` ne bascule sur `local` que si le serveur est **injoignable**, pas si le mot de passe est refusé : un mauvais secret partagé = plus personne ne rentre.
>   - `enable secret` est hashé, `enable password` ne l'est pas ; et `service password-encryption` (type 7) se décode en une seconde : utilise les types 8 ou 9 (`algorithm-type scrypt`).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `ssh admin@10.0.99.1` (LNX1) | Connexion ; `telnet 10.0.99.1` refusé |
| `show ip ssh` (R1) | `SSH Enabled - version 2.0` |
| `show ntp associations` (R1) | `*~10.0.99.20`, *reach* 377 |
| `show ntp status` (R2) | `Clock is synchronized`, référence `10.255.0.1` |
| `show logging` (R1) | Hôte `10.0.99.20`, TCP 601, VRF `MGMT`, *link up* |
| `/var/log/reseau/10.0.99.1.log` (LNX1) | Messages `R1:` horodatés en CET, `%PARSER-5-CFGLOG_LOGGEDCMD`, `%SEC_LOGIN-…` |
| `snmpwalk … 10.0.99.2 1.3.6.1.6.3.15` (LNX1) | `No Such Object` |
| `snmpset … sysContact.0` (LNX1) | `noAccess` |
| `journalctl -u snmptrapd` (LNX1) | Traps `linkDown`, `linkUp` et de modification de configuration |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `ssh admin@10.0.99.1` (LNX1) → Connexion ; `telnet 10.0.99.1` refusé
> - [ ] `show ip ssh` (R1) → `SSH Enabled - version 2.0`
> - [ ] `show ntp associations` (R1) → `*~10.0.99.20`, *reach* 377
> - [ ] `show ntp status` (R2) → `Clock is synchronized`, référence `10.255.0.1`
> - [ ] `show logging` (R1) → Hôte `10.0.99.20`, TCP 601, VRF `MGMT`, *link up*
> - [ ] `/var/log/reseau/10.0.99.1.log` (LNX1) → Messages `R1:` horodatés en CET, `%PARSER-5-CFGLOG_LOGGEDCMD`, `%SEC_LOGIN-…`
> - [ ] `snmpwalk … 10.0.99.2 1.3.6.1.6.3.15` (LNX1) → `No Such Object`
> - [ ] `snmpset … sysContact.0` (LNX1) → `noAccess`
> - [ ] `journalctl -u snmptrapd` (LNX1) → Traps `linkDown`, `linkUp` et de modification de configuration
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : VRF de gestion hors bande · `access-class … vrf-also` · SSHv2 · secrets `scrypt` · `login block-for` · SCP · NTP authentifié (MD5) · `ntp access-group` · chrony · Syslog en TCP dans une VRF · `logging discriminator` · journal des modifications (`archive log config`) · SNMPv3 avec vues restreintes et écriture limitée · traps SNMPv3 et *engine ID* · PTP (lecture de configuration).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : les lignes VTY et les VRF</summary>

Une `access-class` sur les lignes VTY ne s'applique qu'aux connexions arrivant par la table globale. Les connexions venant d'une VRF sont refusées… sauf si on le demande explicitement.
</details>

<details>
<summary>Tâche 2 : décoder un mot de passe de type 7</summary>

Une chaîne de clés (`key chain`) accepte une clé saisie en type 7, et `show key chain` l'affiche en clair.
</details>

<details>
<summary>Tâche 8 : les types d'accès NTP</summary>

`peer`, `serve`, `serve-only`, `query-only`. Dès qu'un seul type est configuré, tout ce qui n'est pas explicitement autorisé est refusé… y compris le serveur auquel R1 se synchronise.
</details>

## Pour aller plus loin

- Remplace MD5 par HMAC-SHA2 (`ntp authentication-key 1 hmac-sha2-256`) si l'image le permet, et côté chrony (`SHA256`).
- Envoie les journaux en TLS (`logging tls-profile`) vers rsyslog avec GnuTLS.
- Authentifie les administrateurs par TACACS+ (lab 2.28) en gardant le compte local en secours.
- Protège le plan de gestion avec CoPP (lab 2.29).

## Questions d'entretien

1. Pourquoi une VRF de gestion ? Quels services faut-il rendre « VRF-aware » ?
2. Différence entre les types 5, 7, 8 et 9 des mots de passe Cisco ?
3. Pourquoi l'heure est-elle critique en sécurité ? Que se passe-t-il pour les certificats si l'horloge dérive ?
4. Qu'est-ce que la strate NTP ? Que fait `ntp master` ?
5. Quels sont les niveaux de gravité Syslog ? Que signifie `logging trap informational` ?
6. SNMPv3 : différence entre `noAuthNoPriv`, `authNoPriv` et `authPriv` ? Qu'est-ce qu'une vue ?

## Solution

[SOLUTION.md](SOLUTION.md), les configurations de [R1](configs/solution/R1.cfg) et [R2](configs/solution/R2.cfg), et les fichiers de [LNX1](configs/solution/LNX1/).
