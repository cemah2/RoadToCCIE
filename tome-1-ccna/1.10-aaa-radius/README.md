# Lab 1.10 · Accès sécurisé : SSH, AAA local et RADIUS

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 3 h |
| **Blueprint** | CCNA v2.0 : 4.1 (AAA, RADIUS et TACACS+), 4.2 (accès sécurisé) |
| **Prérequis** | Labs 0.02 et 0.04 |
| **Technologies** | Mots de passe de type 0, 7 et 9, SSH v2, protection contre les attaques par force brute, `aaa new-model`, listes de méthodes, autorisation `exec`, comptabilité, serveur FreeRADIUS sous Linux, attribut `Cisco-AVPair`, repli sur la base locale |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Mots de passe de type 0 · 7 et 9 · SSH v2 · protection contre les attaques par force brute · `aaa new-model` · listes de méthodes · autorisation `exec` · comptabilité · serveur FreeRADIUS sous Linux · attribut `Cisco-AVPair` · repli sur la base locale
> - **Points du blueprint** : CCNA v2.0 : 4.1 (AAA, RADIUS et TACACS+), 4.2 (accès sécurisé)
> - **Avant de commencer** : Labs 0.02 et 0.04
> - **Au programme** : 14 tâches, 9 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 25 min · P2 ≈ 50 min · P3 ≈ 25 min · P4 ≈ 40 min · P5 ≈ 40 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Accès sécurisé et AAA](../../docs/fiches/aaa.md) · [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Audit de sécurité chez NetCorp : les routeurs acceptent Telnet, les mots de passe sont lisibles dans les configurations et tout le monde partage le même compte. Tu dois passer en SSH, durcir les accès, puis centraliser l'authentification sur un serveur **RADIUS**. Chaque administrateur aura son propre compte et son niveau de droits, et chaque connexion sera tracée. Bien sûr, il faut garder un accès de secours si le serveur tombe.

## Objectifs

- Reconnaître et corriger les mots de passe stockés de façon faible.
- Configurer SSH v2 et se protéger contre les attaques par force brute.
- Comprendre les listes de méthodes AAA et leur ordre de repli.
- Installer et configurer un serveur FreeRADIUS.
- Attribuer un niveau de privilège depuis le serveur RADIUS.
- Dépanner un échange RADIUS des deux côtés.
- Comparer RADIUS et TACACS+.

## Topologie

![Topologie du lab 1.10](topology.svg)

<!-- labgen:resources:start -->
**4 nœuds** : 1 × Linux Lubuntu 20.04 (bureau), 2 × Routeur IOL-XE 17.15, 1 × Switch IOL-L2-XE 17.15  
**RAM estimée** : ~3.2 Go · Fichier EVE : [`eve/Lab-1-10-AAA-RADIUS.zip`](eve/Lab-1-10-AAA-RADIUS.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **LNX1** | e0 | `192.168.100.10/24` | R1 e0/0 |
| **LNX1** | e1 | - | INTERNET (réseau) |
| **R1** | Ethernet0/0 | `192.168.100.254/24` | LNX1 e0 |
| **R1** | Ethernet0/1 | `10.1.2.1/24` | R2 e0/1 |
| **R1** | Loopback0 | `10.255.0.1/32` | Source RADIUS, administration |
| **R2** | Ethernet0/0 | `192.168.2.254/24` | SW1 e0/0 |
| **R2** | Ethernet0/1 | `10.1.2.2/24` | R1 e0/1 |
| **R2** | Loopback0 | `10.255.0.2/32` | Source RADIUS, administration |
| **SW1** | Ethernet0/0 | - | R2 e0/0 |
| **SW1** | Vlan1 | `192.168.2.253/24` | Management |
<!-- labgen:addressing:end -->

| Compte | Où | Mot de passe | Droits |
|---|---|---|---|
| `secours` | Local, sur chaque équipement | `Secours!Lab` | Niveau 15, compte de secours |
| `stagiaire` | Local, sur chaque équipement | `Stagiaire!Lab` | Niveau 1 |
| `netadmin` | Serveur RADIUS | `Admin!Radius` | Niveau 15 |
| `helpdesk` | Serveur RADIUS | `Help!Radius` | Niveau 1 |
| *enable secret* | Chaque équipement | `Enable!Lab` | |
| Clé RADIUS | Équipements et serveur | `Radius!Lab` | |

## Mise en place

1. Importe `eve/Lab-1-10-AAA-RADIUS.zip` et démarre tous les nœuds.
2. R1, R2 et SW1 sont adressés, OSPF tourne entre R1 et R2. Leur sécurité est volontairement mauvaise : Telnet, `enable password` en clair.
3. **LNX1** a deux interfaces :
   - `ens3` (e0), vers R1, à configurer en `192.168.100.10/24` ;
   - `ens4` (e1), reliée à **Cloud0**, le réseau de management d'EVE. Elle obtient une adresse par DHCP sur ton réseau local, ce qui donne à LNX1 un accès à Internet pour installer FreeRADIUS.
4. Si ton clavier pose problème dans la console de LNX1, voir [Clavier AZERTY dans les consoles graphiques](../../docs/installation-eve.md#clavier-azerty-dans-les-consoles-graphiques-vnc).

## Règles

- Avant chaque modification de l'authentification, garde une session console ouverte sur l'équipement : c'est ton filet de sécurité.
- Les mots de passe locaux sont stockés en **scrypt** (type 9).
- Aucune route par défaut vers le lab sur LNX1 : la route par défaut reste celle de Cloud0.

## Tâches

### Partie 1 : état des lieux et mots de passe

**Tâche 1.** Sur R1, affiche les lignes de la configuration qui contiennent `password`. Active `service password-encryption` et regarde de nouveau. Le mot de passe est-il protégé ? Cherche ce qu'est le « type 7 ».

**Tâche 2.** Sur R1, R2 et SW1 :
- remplace l'`enable password` par un `enable secret` de type 9 (`Enable!Lab`) ;
- impose une longueur minimale de 10 caractères pour les mots de passe ;
- crée les comptes locaux `secours` (niveau 15) et `stagiaire` (niveau 1), en type 9.

### Partie 2 : SSH et AAA local

**Tâche 3.** Sur R1, R2 et SW1, active SSH v2 avec des clés RSA de 2 048 bits nommées `SSH-KEY` et le domaine `netcorp.lab`. Limite la négociation à 60 secondes et à 3 essais.

**Tâche 4.** Active AAA (`aaa new-model`) et définis :
- une liste d'authentification **par défaut** qui utilise la base locale ;
- une liste nommée **`CONSOLE`**, elle aussi locale, appliquée au port console ;
- l'autorisation `exec` depuis la base locale, pour que chaque compte arrive directement à son niveau de privilège.

Puis, sur les lignes VTY : SSH uniquement, déconnexion après 10 minutes d'inactivité.

**Tâche 5.** Configure LNX1 (`ens3`, voir la mise en place) et vérifie qu'il pingue `10.255.0.1`, `10.255.0.2` et `192.168.2.253`. Connecte-toi en SSH à R1 avec `secours`, puis avec `stagiaire`. À quel niveau arrive chacun (`show privilege`) ? Telnet est-il encore possible ?

**Tâche 6.** Protège les équipements contre la force brute : après **3 échecs en 60 secondes**, toute connexion est bloquée pendant **120 secondes**, et chaque échec ou réussite est journalisé. Provoque le blocage depuis LNX1 et observe les messages sur la console.

### Partie 3 : le serveur RADIUS

**Tâche 7.** Sur LNX1, vérifie l'accès à Internet par `ens4` (`ping -c 2 archive.ubuntu.com`), puis installe **FreeRADIUS** (`freeradius` et `freeradius-utils`).

**Tâche 8.** Configure FreeRADIUS :
- déclare deux clients : les routeurs, qui émettront leurs requêtes depuis leur Loopback0 (`10.255.0.0/24`), et les switchs (`192.168.2.0/24`). Clé : `Radius!Lab` ;
- crée les utilisateurs `netadmin` (niveau 15) et `helpdesk` (niveau 1). Le niveau est transmis à IOS par l'attribut `Cisco-AVPair = "shell:priv-lvl=<n>"`.

Teste en local avec `radtest`, puis lance le serveur en mode debug (`sudo systemctl stop freeradius`, puis `sudo freeradius -X`) pour la suite.

### Partie 4 : AAA avec RADIUS

**Tâche 9.** Sur R1 :
- déclare le serveur `RAD1` (`192.168.100.10`, ports 1812/1813, délai de 3 s, 1 nouvel essai) ;
- regroupe-le dans le groupe `RAD-NETCORP`, avec la Loopback0 comme source ;
- authentification et autorisation `exec` par défaut : **RADIUS d'abord, base locale ensuite** ;
- la console reste en local ;
- comptabilité des sessions `exec` (début et fin) vers RADIUS.

Teste avec `test aaa`, puis en SSH avec `netadmin` et `helpdesk`. Suis l'échange dans le debug de FreeRADIUS. Où trouves-tu la trace de la session (comptabilité) sur LNX1 ?

**Tâche 10.** Le serveur fonctionne : connecte-toi à R1 en SSH avec le compte **local** `secours`. Que se passe-t-il, et pourquoi ?

**Tâche 11.** Arrête FreeRADIUS (Ctrl+C). Refais les tests avec `netadmin` et `secours`. Combien de temps attends-tu, et pourquoi ? Relance ensuite le serveur en mode debug.

### Partie 5 : dépannage

**Tâche 12.** Applique sur R2 la configuration AAA de R1, **sans** la commande qui fixe la source des requêtes RADIUS. `netadmin` ne peut pas se connecter à R2, alors que `secours` y arrive. Explique ce comportement grâce au debug de FreeRADIUS et à `debug radius authentication` sur R2, puis corrige.

**Tâche 13.** Applique la configuration AAA à SW1. Quelle adresse source utilise-t-il, et pourquoi est-elle acceptée par le serveur ?

**Tâche 14.** Sauvegarde les configurations.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Accès sécurisé et AAA** ([fiche](../../docs/fiches/aaa.md))
>   - SSH exige `hostname` + `ip domain-name` **avant** `crypto key generate rsa modulus 2048`, puis `login local` et `transport input ssh` sur les lignes VTY.
>   - `aaa new-model` change immédiatement l'authentification de **toutes** les lignes : garde une session ouverte et prépare `aaa authentication login default local` avant de le taper.
>   - La liste de méthodes `group tacacs+ local` ne bascule sur `local` que si le serveur est **injoignable**, pas si le mot de passe est refusé : un mauvais secret partagé = plus personne ne rentre.
>   - `enable secret` est hashé, `enable password` ne l'est pas ; et `service password-encryption` (type 7) se décode en une seconde : utilise les types 8 ou 9 (`algorithm-type scrypt`).
>   - 802.1X sur un port : `authentication port-control auto` **et** `dot1x pae authenticator` ; l'un sans l'autre ne fait rien. Et le port doit être en `access`, jamais en trunk.
>   - Avec MAB, l'adresse MAC est envoyée comme nom d'utilisateur **et** mot de passe en minuscules sans séparateur (`aabbccddeeff`) : vérifie le format attendu côté serveur.
>   - Testez `test aaa group radius utilisateur motdepasse new-code` avant de brancher un vrai port : il dit si le secret partagé et la route de retour sont bons.
> - **Linux, Wireshark et virtualisation** ([fiche](../../docs/fiches/outils.md))
>   - Dans EVE-NG, un nœud redémarré **perd** sa configuration si tu n'as pas fait `write memory` (startup-config) ; et *Export CFG* ne capture que la startup : les deux étapes sont nécessaires.
>   - Un filtre d'affichage Wireshark (`ip.addr==`) n'est pas un filtre de capture (`host`) : le premier masque, le second ne capture pas ; en dépannage de volume, capture tout puis filtre.
>   - `ip addr add` et `ip route add` sous Linux ne survivent pas au redémarrage ; passe par Netplan/NetworkManager/`/etc/network/interfaces` dès que c'est définitif.
>   - Un conteneur Docker en réseau `bridge` est derrière un NAT : il sort mais n'est joignable qu'avec `-p` ; en `host`, il partage la pile réseau de la VM (et ses ports).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Vérification | Résultat attendu |
|---|---|
| `show running-config \| include secret` | Uniquement des `secret 9 $9$…` |
| `show ip ssh` | `SSH Enabled - version 2.0`, délai 60 s, 3 essais |
| `ssh netadmin@10.255.0.1` | Arrivée directe en `R1#` |
| `ssh helpdesk@10.255.0.1` | Arrivée en `R1>` |
| `test aaa group RAD-NETCORP netadmin Admin!Radius new-code` | `User successfully authenticated`, avec l'attribut `priv-lvl 15` |
| `show aaa servers` | `RAD1` en état `UP`, compteurs d'authentification et de comptabilité |
| `secours` quand RADIUS fonctionne | Refusé |
| `secours` quand RADIUS est arrêté | Accepté après quelques secondes |
| `show login` | Blocage de 120 s après 3 échecs en 60 s |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] include secret` → Uniquement des `secret 9 $9$…`
> - [ ] `show ip ssh` → `SSH Enabled - version 2.0`, délai 60 s, 3 essais
> - [ ] `ssh netadmin@10.255.0.1` → Arrivée directe en `R1#`
> - [ ] `ssh helpdesk@10.255.0.1` → Arrivée en `R1>`
> - [ ] `test aaa group RAD-NETCORP netadmin Admin!Radius new-code` → `User successfully authenticated`, avec l'attribut `priv-lvl 15`
> - [ ] `show aaa servers` → `RAD1` en état `UP`, compteurs d'authentification et de comptabilité
> - [ ] `secours` quand RADIUS fonctionne → Refusé
> - [ ] `secours` quand RADIUS est arrêté → Accepté après quelques secondes
> - [ ] `show login` → Blocage de 120 s après 3 échecs en 60 s
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Mots de passe de type 0 · 7 et 9 · SSH v2 · protection contre les attaques par force brute · `aaa new-model` · listes de méthodes · autorisation `exec` · comptabilité · serveur FreeRADIUS sous Linux · attribut `Cisco-AVPair` · repli sur la base locale.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : type 0, type 7, type 9</summary>

Type 0 : en clair. Type 7 : un simple brouillage réversible en une seconde par des outils en ligne. Il évite seulement la lecture « par-dessus l'épaule ». Type 5 (MD5), 8 (PBKDF2) et 9 (scrypt) : des empreintes non réversibles. Utilise `secret`, jamais `password`, avec `algorithm-type scrypt`.
</details>

<details>
<summary>Tâche 4 : ne pas s'enfermer dehors</summary>

Crée les comptes locaux **avant** d'appliquer une liste d'authentification aux lignes. Garde une console ouverte : si tu te bloques en SSH, tu corriges depuis la console.
</details>

<details>
<summary>Tâche 5 : routes de LNX1</summary>

Pas de passerelle sur `ens3` : on ajoute seulement des routes vers les réseaux du lab (`10.0.0.0/8` et `192.168.0.0/16` via `192.168.100.254`). La route par défaut reste celle d'`ens4`. Avec `nmcli`, ce sont les propriétés `ipv4.addresses` et `ipv4.routes`.
</details>

<details>
<summary>Tâche 8 : les fichiers de FreeRADIUS</summary>

Sous Ubuntu : `/etc/freeradius/3.0/clients.conf` pour les clients, `/etc/freeradius/3.0/mods-config/files/authorize` (alias `users`) pour les comptes. Dans ce dernier, la première ligne d'une entrée contient le nom et le mot de passe (`Cleartext-Password := "…"`). Les attributs de réponse suivent sur des lignes indentées, séparées par des virgules. Avec `radtest`, mets le mot de passe entre apostrophes : dans le shell, `!` a une signification spéciale.

Si tu es bloqué, le script [`preparation-lnx1.sh`](configs/solution/LNX1/preparation-lnx1.sh) fait toute la partie 3.
</details>

<details>
<summary>Tâches 10 et 11 : quand la base locale est-elle utilisée ?</summary>

On ne passe à la méthode suivante que si la précédente **ne répond pas** (erreur). Un refus (*Access-Reject*) est une réponse : il est définitif.
</details>

<details>
<summary>Tâche 12 : qui est ce client ?</summary>

FreeRADIUS identifie un client par l'**adresse source** de la requête. Sans consigne, un routeur utilise l'adresse de son interface de sortie vers le serveur.
</details>

## Pour aller plus loin

- **TACACS+** : relis le tableau comparatif de la solution, puis rendez-vous au lab 2.28 pour installer un serveur TACACS+ et autoriser chaque commande.
- Ajoute `login quiet-mode access-class` pour que PC1 et LNX1 puissent toujours se connecter pendant un blocage.
- Crée un niveau de privilège 5 qui autorise `show running-config` mais aucune modification.
- Remplace l'authentification SSH par mot de passe par une authentification par clé publique (`ip ssh pubkey-chain`).

## Questions d'entretien

1. Que signifient les trois A de AAA ?
2. RADIUS ou TACACS+ : lequel choisir pour administrer des équipements réseau, et pourquoi ?
3. Dans `aaa authentication login default group RADIUS local`, quand la base locale est-elle utilisée ?
4. Pourquoi fixer l'adresse source des requêtes RADIUS sur une loopback ?
5. Quelle est la différence entre `enable password` et `enable secret` ? Et entre les types 7 et 9 ?
6. Pourquoi SSH plutôt que Telnet ?

## Solution

[SOLUTION.md](SOLUTION.md), les configurations de [R1](configs/solution/R1.cfg), [R2](configs/solution/R2.cfg) et [SW1](configs/solution/SW1.cfg), et les fichiers de [LNX1](configs/solution/LNX1/).
