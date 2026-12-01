# Lab 2.31 · Cisco ISE : déploiement et administration des équipements (TACACS+)

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h, dont environ 1 h d'installation d'ISE |
| **Blueprint** | ENCOR v1.2 5.1.b (AAA) ; base des labs 2.32, 2.33 et du Tome 3 |
| **Prérequis** | Lab 2.28 (TACACS+ et RADIUS) |
| **Technologies** | Cisco ISE 3.4 en licence d'évaluation, assistant d'installation, prérequis DNS et NTP, *personas* (PAN, MnT, PSN), service *Device Admin*, groupes et équipements réseau (NAD), groupes et utilisateurs internes, *command sets*, profils TACACS+, *policy sets*, *Live Logs*, dépôt SFTP et sauvegarde de la configuration |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Cisco ISE 3.4 en licence d'évaluation · assistant d'installation · prérequis DNS et NTP · *personas* (PAN, MnT, PSN) · service *Device Admin* · groupes et équipements réseau (NAD) · groupes et utilisateurs internes · *command sets* · profils TACACS+ · *policy sets* · *Live Logs* · dépôt SFTP et sauvegarde de la configuration
> - **Points du blueprint** : ENCOR v1.2 5.1.b (AAA) ; base des labs 2.32, 2.33 et du Tome 3
> - **Avant de commencer** : Lab 2.28 (TACACS+ et RADIUS)
> - **Au programme** : 14 tâches, 7 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 25 · P2 ≈ 1 h 45 · P3 ≈ 50 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Services IP (DHCP, DNS, NTP)](../../docs/fiches/services-ip.md) · [Accès sécurisé et AAA](../../docs/fiches/aaa.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Les serveurs tac_plus et FreeRADIUS du lab 2.28 ont rendu service, mais NetCorp grandit : il faut une interface graphique, des politiques lisibles par l'équipe sécurité, des journaux consultables et, bientôt, le contrôle d'accès des postes (802.1X, lab 2.32). L'entreprise déploie **Cisco ISE**.

Dans ce premier lab, tu installes ISE et tu lui confies l'**administration des équipements** (TACACS+) de R1 et SW1, en reprenant les règles du lab 2.28.

## Objectifs

- Préparer les prérequis d'ISE (DNS, NTP) et l'installer.
- Comprendre les *personas* et activer le service *Device Admin*.
- Déclarer les équipements réseau, les groupes et les utilisateurs.
- Construire une politique d'administration TACACS+ avec autorisation des commandes.
- Lire les journaux d'ISE et sauvegarder sa configuration.

## Topologie

![Topologie du lab 2.31](topology.svg)

<!-- labgen:resources:start -->
**4 nœuds** : 1 × Linux Lubuntu 20.04 (bureau), 1 × Cisco ISE 3.4 (évaluation), 1 × Switch IOL-L2-XE 17.15, 1 × Routeur IOL-XE 17.15  
**RAM estimée** : ~18.6 Go · Fichier EVE : [`eve/Lab-2-31-ISE.zip`](eve/Lab-2-31-ISE.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **LNX1** | e0 | `10.0.99.20/24` | SW1 e0/2 |
| **LNX1** | e1 | - | INTERNET (réseau) |
| **ISE1** | GigabitEthernet0 | `10.0.99.30/24` | SW1 e0/1 |
| **SW1** | Ethernet0/0 | - | R1 e0/0 |
| **SW1** | Ethernet0/1 | - | ISE1 Gi0 |
| **SW1** | Ethernet0/2 | - | LNX1 e0 |
| **SW1** | Vlan99 | `10.0.99.11/24` | Gestion |
| **R1** | Ethernet0/0 | - | SW1 e0/0 |
| **R1** | Ethernet0/0.10 | `10.1.10.254/24` | VLAN 10 UTILISATEURS |
| **R1** | Ethernet0/0.20 | `10.1.20.254/24` | VLAN 20 IMPRIMANTES |
| **R1** | Ethernet0/0.66 | `10.1.66.254/24` | VLAN 66 QUARANTAINE |
| **R1** | Ethernet0/0.99 | `10.0.99.1/24` | VLAN 99 GESTION |
<!-- labgen:addressing:end -->

| Nom | Adresse |
|---|---|
| `ise1.netcorp.lab` | `10.0.99.30` |
| `lnx1.netcorp.lab` (DNS, NTP, SFTP) | `10.0.99.20` |
| `r1.netcorp.lab` | `10.0.99.1` |
| `sw1.netcorp.lab` | `10.0.99.11` |

Les VLAN 10, 20 et 66 servent au lab 2.32.

## Mise en place

1. Il faut l'image ISE (voir [l'installation d'EVE](../../docs/installation-eve.md)) et **16 Go de RAM libres** pour ISE.
2. Importe `eve/Lab-2-31-ISE.zip` et démarre LNX1, SW1 et R1. Ne démarre pas encore ISE1.
3. Prépare LNX1 avec le script [`preparation-lnx1.sh`](configs/solution/LNX1/preparation-lnx1.sh) : réseau, DNS (dnsmasq), NTP (chrony) et compte SFTP `sauvegarde` / `Sauvegarde!2026`.
4. Sur R1 et SW1, génère la clé SSH : `crypto key generate rsa general-keys modulus 2048`.

## Règles

| Élément | Valeur |
|---|---|
| Installation d'ISE | Nom `ise1`, `10.0.99.30/24`, passerelle `10.0.99.1`, domaine `netcorp.lab`, DNS et NTP `10.0.99.20`, fuseau `Europe/Paris`, SSH activé, compte `admin` / `NetCorp!2026` |
| Groupes d'équipements | Type : `Routeurs`, `Switchs` ; emplacement : `Lyon` |
| Clés | TACACS+ `Tacacs!2026` ; RADIUS `Radius!2026` (SW1 seulement, pour le lab 2.32) |
| Groupes d'utilisateurs | `ADMINS-RESEAU` : `alice` / `Alice!2026` ; `OPERATEURS` : `bob` / `Bob!2026` |
| Droits | Administrateurs : niveau 15, toutes les commandes. Opérateurs : niveau 15, seulement `show` (sauf la configuration), `ping`, `traceroute`, `terminal length`, `exit` |
| Équipements | R1 et SW1 : TACACS+ vers ISE (groupe `ISE-TAC`, source dans le VLAN 99), secours local, console locale, autorisation et traçabilité des commandes de niveau 1 et 15 |

## Tâches

### Partie 1 : déployer ISE

**Tâche 1.** Depuis LNX1, vérifie les prérequis : `dig @10.0.99.20 ise1.netcorp.lab`, `dig @10.0.99.20 -x 10.0.99.30` et `chronyc tracking`. Pourquoi ISE a-t-il besoin d'une résolution **inverse** et d'une heure fiable ?

**Tâche 2.** Démarre ISE1 et ouvre sa console. Au premier démarrage, tape `setup` et réponds avec les valeurs des règles. L'installation dure de 30 à 60 minutes. Quand la console redonne la main, connecte-toi en CLI et attends que `show application status ise` affiche *Application Server: running*. Vérifie `show ntp`.

**Tâche 3.** Depuis Firefox sur LNX1, ouvre `https://ise1.netcorp.lab` et connecte-toi. Vérifie la licence (*Administration > System > Licensing*) : quels niveaux sont disponibles, et pour combien de temps ?

**Tâche 4.** Dans *Administration > System > Deployment*, ouvre le nœud `ise1`. Quelles *personas* assure-t-il ? Active le service **Device Admin** (*Enable Device Admin Service*) et enregistre.

**Tâche 5.** *(Papier)* Que font les *personas* PAN, MnT, PSN et pxGrid ? Comment répartirais-tu deux, puis six nœuds ISE pour un réseau de 20 000 postes sur deux sites ?

### Partie 2 : l'administration des équipements par ISE

**Tâche 6.** Crée les groupes d'équipements (*Administration > Network Resources > Network Device Groups*), puis déclare R1 et SW1 (*Network Devices*), avec leur adresse, leurs groupes et leurs clés.

**Tâche 7.** Crée les groupes d'utilisateurs et les deux utilisateurs internes (*Administration > Identity Management*).

**Tâche 8.** Dans *Work Centers > Device Administration > Policy Elements > Results*, crée :

- le profil TACACS+ `PROFIL-NIVEAU15` (*Shell*, privilège par défaut et maximal 15) ;
- le *command set* `CMD-TOUT` (toute commande autorisée) ;
- le *command set* `CMD-LECTURE`, qui applique la règle des opérateurs.

**Tâche 9.** Dans *Device Admin Policy Sets*, crée la politique `NetCorp-Equipements` pour les équipements de Lyon : authentification par les utilisateurs internes ; autorisation : administrateurs avec `CMD-TOUT`, opérateurs avec `CMD-LECTURE`, tous les autres refusés.

**Tâche 10.** Configure AAA sur R1 et SW1 selon les règles. Teste avec `test aaa group ISE-TAC alice Alice!2026 new-code`, puis connecte-toi depuis LNX1 avec `alice` puis `bob` (`ssh bob@r1.netcorp.lab`). Essaie `show ip interface brief`, `show running-config` et `configure terminal` avec chacun.

**Tâche 11.** Ouvre *Operations > TACACS > Live Logs*. Retrouve, pour `bob`, l'authentification, l'autorisation de la session et chaque commande refusée. Ouvre le détail d'un refus : quelle règle, quel *command set* ?

### Partie 3 : RADIUS et exploitation

**Tâche 12.** Sur SW1, déclare ISE comme serveur RADIUS (groupe `ISE-RAD`, source `Vlan99`) et teste `test aaa group ISE-RAD alice Alice!2026 new-code`. Quelle politique RADIUS d'ISE a répondu ? Où le vois-tu ?

**Tâche 13.** Sauvegarde la configuration d'ISE vers LNX1 : en CLI, fais confiance à la clé SSH du serveur (`crypto host_key add host lnx1.netcorp.lab`), crée un dépôt SFTP (*Administration > System > Maintenance > Repository*), puis lance une sauvegarde de configuration (*Backup & Restore*), avec une clé de chiffrement. Vérifie le fichier sur LNX1. Pourquoi est-ce indispensable avec une licence d'évaluation ?

**Tâche 14.** *(Papier)* Compare ISE avec tac_plus et FreeRADIUS du lab 2.28 : qu'apporte ISE ? À quel prix ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Services IP (DHCP, DNS, NTP)** ([fiche](../../docs/fiches/services-ip.md))
>   - Sans `ip helper-address` sur l'interface **côté clients**, le broadcast DHCP ne traverse pas le routeur ; et le serveur doit avoir une route de retour vers le sous-réseau des clients (l'adresse source du relais est l'interface du routeur).
>   - `ip helper-address` relaie aussi TFTP, DNS, NetBIOS, TACACS, etc. (8 ports UDP) : `no ip forward-protocol udp …` pour limiter.
>   - Le pool DHCP du routeur est choisi par le **sous-réseau de l'interface réceptrice** (ou du relais) : un pool dont le `network` ne correspond à aucune interface ne sert jamais.
>   - NTP met plusieurs minutes à se synchroniser (`show ntp associations` : `*` devant le pair) ; `ntp master` sans source externe est une horloge locale, utile en lab, à stratum 8 par défaut.
>   - Les horodatages Syslog sont faux sans `service timestamps log datetime msec localtime show-timezone` et une horloge juste ; et `logging trap` fixe le niveau envoyé au serveur, pas celui de la console.
>   - `ip domain-lookup` activé + pas de serveur DNS = chaque faute de frappe en CLI bloque 30 s : `no ip domain-lookup` en lab, ou `ip name-server` correct.
> - **Accès sécurisé et AAA** ([fiche](../../docs/fiches/aaa.md))
>   - SSH exige `hostname` + `ip domain-name` **avant** `crypto key generate rsa modulus 2048`, puis `login local` et `transport input ssh` sur les lignes VTY.
>   - `aaa new-model` change immédiatement l'authentification de **toutes** les lignes : garde une session ouverte et prépare `aaa authentication login default local` avant de le taper.
>   - La liste de méthodes `group tacacs+ local` ne bascule sur `local` que si le serveur est **injoignable**, pas si le mot de passe est refusé : un mauvais secret partagé = plus personne ne rentre.
>   - `enable secret` est hashé, `enable password` ne l'est pas ; et `service password-encryption` (type 7) se décode en une seconde : utilise les types 8 ou 9 (`algorithm-type scrypt`).
> - **Supervision et gestion** ([fiche](../../docs/fiches/services-ip.md))
>   - SNMPv3 : `snmp-server group … v3 priv` **puis** `snmp-server user … v3 auth sha … priv aes 128 …` ; l'utilisateur n'apparaît pas dans la *running-config* (c'est normal), vérifie avec `show snmp user`.
>   - `snmp-server community public RO` sans ACL = lecture de toute la configuration depuis n'importe où ; et SNMPv2c ne chiffre rien.
>   - Avec une VRF de gestion, chaque service doit la connaître : `logging host … vrf MGMT`, `ntp server … vrf MGMT` (ou `ntp source`), `snmp-server host … vrf MGMT`, `ip tftp source-interface`, `ip ssh source-interface`.
>   - SPAN : une session a une seule destination ; le port de destination ne transmet plus de trafic normal ; et RSPAN exige un VLAN `remote-span` sur **tous** les switches traversés.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande ou écran | Résultat attendu |
|---|---|
| `show application status ise` (ISE) | *Application Server* : `running` |
| *Administration > System > Deployment* | `ise1` : *Administration*, *Monitoring*, *Policy Service*, avec *Device Admin* activé |
| `test aaa group ISE-TAC alice Alice!2026 new-code` (R1) | `User successfully authenticated` |
| `show running-config` (R1, `bob`) | `Command authorization failed.` |
| *Operations > TACACS > Live Logs* | Authentifications et autorisations de commandes de `alice` et `bob` |
| `test aaa group ISE-RAD alice Alice!2026 new-code` (SW1) | Accepté ; visible dans *Operations > RADIUS > Live Logs* |
| `ls ~sauvegarde/ise` (LNX1) | Un fichier `*.tar.gpg` |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show application status ise` (ISE) → *Application Server* : `running`
> - [ ] *Administration > System > Deployment* → `ise1` : *Administration*, *Monitoring*, *Policy Service*, avec *Device Admin* activé
> - [ ] `test aaa group ISE-TAC alice Alice!2026 new-code` (R1) → `User successfully authenticated`
> - [ ] `show running-config` (R1, `bob`) → `Command authorization failed.`
> - [ ] *Operations > TACACS > Live Logs* → Authentifications et autorisations de commandes de `alice` et `bob`
> - [ ] `test aaa group ISE-RAD alice Alice!2026 new-code` (SW1) → Accepté ; visible dans *Operations > RADIUS > Live Logs*
> - [ ] `ls ~sauvegarde/ise` (LNX1) → Un fichier `*.tar.gpg`
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Cisco ISE 3.4 en licence d'évaluation · assistant d'installation · prérequis DNS et NTP · *personas* (PAN, MnT, PSN) · service *Device Admin* · groupes et équipements réseau (NAD) · groupes et utilisateurs internes · *command sets* · profils TACACS+ · *policy sets* · *Live Logs* · dépôt SFTP et sauvegarde de la configuration.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 2 : l'installation échoue ou s'éternise</summary>

Les causes classiques : pas assez de RAM ou de CPU (ISE vérifie les ressources), DNS qui ne résout pas `ise1.netcorp.lab` dans les deux sens, NTP injoignable. En CLI, `show logging application ise-psc.log tail` et `show application status ise` aident à suivre le démarrage.
</details>

<details>
<summary>Tâche 8 : ordre des règles d'un command set</summary>

Les lignes sont évaluées dans l'ordre : mets le refus de `show running-config` **avant** l'autorisation générale de `show`.
</details>

## Pour aller plus loin

- Ajoute un second nœud ISE et répartis les *personas*.
- Joins ISE à un Active Directory (Windows Server en évaluation) et utilise les groupes AD dans les politiques.
- Remplace le certificat auto-signé de l'interface d'administration par un certificat signé par une autorité interne.

## Questions d'entretien

1. Quelles sont les *personas* d'ISE ?
2. Pourquoi ISE exige-t-il DNS et NTP dès l'installation ?
3. Qu'est-ce qu'un *policy set* ? Comment est-il choisi ?
4. Différence entre un *command set* et un profil TACACS+ (*shell profile*) ?
5. Où chercher quand un administrateur ne peut pas se connecter ?
6. Quelles licences ISE existent, et à quoi servent-elles ?

## Solution

[SOLUTION.md](SOLUTION.md), les configurations de [R1](configs/solution/R1.cfg) et [SW1](configs/solution/SW1.cfg), et le script de [LNX1](configs/solution/LNX1/preparation-lnx1.sh).
