# Lab 2.28 · AAA avancé : TACACS+ et RADIUS avec des serveurs Linux

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 3 h 30 |
| **Blueprint** | ENCOR v1.2 5.1.b (AAA : authentification et autorisation) ; sécurité d'infrastructure d'ENARSI |
| **Prérequis** | Lab 1.10 (SSH, AAA local et RADIUS), lab 2.27 (gestion sécurisée) |
| **Technologies** | `aaa new-model`, listes de méthodes, `tacacs server`, `radius server`, groupes de serveurs, interface source, autorisation *exec* et des commandes, `aaa authorization config-commands`, *accounting*, liste de secours locale, liste dédiée à la console, `test aaa`, `debug tacacs`, `debug radius`, tac_plus, FreeRADIUS 3 (`radtest`, `freeradius -X`), attribut `Cisco-AVPair` |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : `aaa new-model` · listes de méthodes · `tacacs server` · `radius server` · groupes de serveurs · interface source · autorisation *exec* et des commandes · `aaa authorization config-commands` · *accounting* · liste de secours locale · liste dédiée à la console · `test aaa` · `debug tacacs` · `debug radius` · tac_plus · FreeRADIUS 3 (`radtest`, `freeradius -X`) · attribut `Cisco-AVPair`
> - **Points du blueprint** : ENCOR v1.2 5.1.b (AAA : authentification et autorisation) ; sécurité d'infrastructure d'ENARSI
> - **Avant de commencer** : Lab 1.10 (SSH, AAA local et RADIUS), lab 2.27 (gestion sécurisée)
> - **Au programme** : 12 tâches, 8 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 35 min · P2 ≈ 1 h 10 · P3 ≈ 35 min · P4 ≈ 1 h 10 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Accès sécurisé et AAA](../../docs/fiches/aaa.md) · [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

NetCorp a désormais une dizaine d'administrateurs et de prestataires. Les comptes locaux, copiés sur chaque équipement, ne sont plus gérables : un départ oblige à modifier tous les routeurs, et personne ne sait qui a tapé quelle commande. L'équipe centralise l'authentification sur un serveur Linux (LNX1) :

- **R1** (cœur) utilise **TACACS+** : authentification, autorisation commande par commande et traçabilité de chaque commande ;
- **R2** (agence) utilise **RADIUS** : authentification et niveau de privilège fourni par le serveur.

Le compte local `admin` reste en secours.

## Objectifs

- Installer et configurer tac_plus et FreeRADIUS.
- Configurer AAA avec TACACS+ et RADIUS, et une liste de secours locale.
- Distinguer authentification, autorisation (*exec* et commandes) et *accounting*.
- Comprendre quand la méthode de secours est utilisée, et quand elle ne l'est pas.

## Topologie

![Topologie du lab 2.28](topology.svg)

<!-- labgen:resources:start -->
**3 nœuds** : 1 × Linux Lubuntu 20.04 (bureau), 2 × Routeur IOL-XE 17.15  
**RAM estimée** : ~2.6 Go · Fichier EVE : [`eve/Lab-2-28-AAA.zip`](eve/Lab-2-28-AAA.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **LNX1** | e0 | `10.0.50.20/24` | R1 e0/0 |
| **LNX1** | e1 | - | INTERNET (réseau) |
| **R1** | Ethernet0/0 | `10.0.50.254/24` | LNX1 e0 |
| **R1** | Ethernet0/1 | `10.0.12.1/24` | R2 e0/1 |
| **R1** | Loopback0 | `10.255.0.1/32` | Source AAA, administration |
| **R2** | Ethernet0/1 | `10.0.12.2/24` | R1 e0/1 |
| **R2** | Loopback0 | `10.255.0.2/32` | Source AAA, administration |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-2-28-AAA.zip` et démarre tous les nœuds.
2. Sur R1 et R2, génère la clé SSH : `crypto key generate rsa general-keys modulus 2048`.
3. Prépare LNX1 avec le script [`preparation-lnx1.sh`](configs/solution/LNX1/preparation-lnx1.sh) : il configure le réseau et installe tac_plus et FreeRADIUS, sans les configurer.
4. Vérifie que LNX1 se connecte à R1 et à R2 : `ssh admin@10.255.0.1`, `ssh admin@10.255.0.2`.

## Règles

| Élément | Valeur |
|---|---|
| Serveur AAA | LNX1, `10.0.50.20` ; les routeurs utilisent leur **Loopback0** comme source |
| TACACS+ | Clé `Tacacs!2026`, délai 3 s ; groupe de serveurs `TAC-SRV` |
| RADIUS | Clé `Radius!2026`, ports 1812 et 1813, délai 3 s ; groupe de serveurs `RAD-SRV` |
| Comptes TACACS+ | `alice` / `Alice!2026` (administratrice) ; `bob` / `Bob!2026` (opérateur : `show` sauf la configuration, `ping`, `traceroute`) |
| Comptes RADIUS | `carol` / `Carol!2026` (niveau 15) ; `dave` / `Dave!2026` (niveau 1) |
| Secours | Compte local `admin` / `NetCorp!2026` si le serveur ne répond pas |
| Console | Toujours authentifiée **localement** (liste `CONSOLE`), sans autorisation des commandes |

## Tâches

### Partie 1 : les serveurs

**Tâche 1.** Sur LNX1, configure tac_plus avec le fichier [`tac_plus.conf`](configs/solution/LNX1/tac_plus.conf) (lis-le d'abord : groupes, `priv-lvl`, règles `cmd`), redémarre le service `tacacs_plus`, et vérifie qu'il écoute en TCP 49.

**Tâche 2.** Configure FreeRADIUS : ajoute R2 comme client ([`clients.conf-lab`](configs/solution/LNX1/clients.conf-lab)) et les deux utilisateurs ([`authorize-lab`](configs/solution/LNX1/authorize-lab)). Arrête le service et lance `sudo freeradius -X` dans un terminal (mode debug). Dans un autre terminal, teste avec `radtest carol 'Carol!2026' 127.0.0.1 0 testing123`. Que renvoie le serveur ?

### Partie 2 : TACACS+ sur R1

**Tâche 3.** Avant d'activer AAA, prends tes précautions contre le verrouillage (tu travailles à distance sur un routeur de production). Puis configure sur R1 : AAA, le serveur `TAC1`, le groupe `TAC-SRV` avec la Loopback0 comme source, l'authentification par TACACS+ avec secours local, et la liste `CONSOLE` sur la console. Teste avec `test aaa group TAC-SRV alice Alice!2026 new-code`, puis connecte-toi en SSH avec `alice`.

**Tâche 4.** Quel niveau de privilège obtient `alice` (`show privilege`) ? Ajoute l'autorisation *exec* par TACACS+ (secours local), reconnecte-toi. Pourquoi le niveau a-t-il changé ?

**Tâche 5.** Ajoute l'autorisation des commandes de niveau 1 et 15, y compris en mode configuration. Connecte-toi avec `bob` : essaie `show ip route`, `show running-config`, `configure terminal`. Puis avec `alice`. Que fait `aaa authorization config-commands` ?

**Tâche 6.** Ajoute l'*accounting* des sessions et des commandes de niveau 1 et 15. Après quelques commandes de `bob` et d'`alice`, lis `/var/log/tac_plus.acct` sur LNX1.

### Partie 3 : RADIUS sur R2

**Tâche 7.** Configure sur R2 : AAA, le serveur `RAD1`, le groupe `RAD-SRV` avec la Loopback0 comme source, l'authentification et l'autorisation *exec* par RADIUS avec secours local, la liste `CONSOLE`. Connecte-toi avec `carol`, puis `dave` : quel niveau de privilège pour chacun ? D'où vient-il ?

**Tâche 8.** Ajoute l'*accounting* des sessions. Retrouve les enregistrements dans `/var/log/freeradius/radacct/10.255.0.2/` (relance le service FreeRADIUS normal). Pourquoi ne peut-on pas tracer les commandes avec RADIUS ?

### Partie 4 : quand le serveur ne répond plus

**Tâche 9.** Sur LNX1, arrête tac_plus. Sur R1, essaie de te connecter avec `alice`, puis avec `admin`. Que se passe-t-il, et combien de temps faut-il ? Redémarre tac_plus.

**Tâche 10.** Tac_plus tourne. Essaie de te connecter à R1 avec `admin` / `NetCorp!2026`. Pourquoi est-ce refusé, alors que ce compte existe sur R1 ?

**Tâche 11.** Sur R1, remplace la clé TACACS+ par `Mauvaise!Cle`. Active `debug tacacs` et `debug aaa authentication`, puis essaie `alice` et `admin`. Qu'indique le debug ? Quelle conclusion de sécurité en tires-tu ? Remets la bonne clé.

**Tâche 12.** *(Papier)* Compare TACACS+ et RADIUS : transport, chiffrement, séparation des fonctions AAA, autorisation des commandes, usages typiques.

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

| Commande | Résultat attendu |
|---|---|
| `test aaa group TAC-SRV alice Alice!2026 new-code` (R1) | `User successfully authenticated` |
| `show privilege` (R1, `alice`) | Niveau 15 |
| `show running-config` (R1, `bob`) | `Command authorization failed.` |
| `show tacacs` (R1) | Paquets envoyés et reçus, aucune erreur |
| `show privilege` (R2, `carol` puis `dave`) | Niveaux 15 puis 1 |
| `show aaa servers` (R2) | Serveur `10.0.50.20` *UP*, requêtes d'authentification et d'*accounting* |
| `/var/log/tac_plus.acct` (LNX1) | Une ligne par session et par commande |
| Connexion `admin` avec tac_plus arrêté (R1) | Acceptée après le délai |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `test aaa group TAC-SRV alice Alice!2026 new-code` (R1) → `User successfully authenticated`
> - [ ] `show privilege` (R1, `alice`) → Niveau 15
> - [ ] `show running-config` (R1, `bob`) → `Command authorization failed.`
> - [ ] `show tacacs` (R1) → Paquets envoyés et reçus, aucune erreur
> - [ ] `show privilege` (R2, `carol` puis `dave`) → Niveaux 15 puis 1
> - [ ] `show aaa servers` (R2) → Serveur `10.0.50.20` *UP*, requêtes d'authentification et d'*accounting*
> - [ ] `/var/log/tac_plus.acct` (LNX1) → Une ligne par session et par commande
> - [ ] Connexion `admin` avec tac_plus arrêté (R1) → Acceptée après le délai
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : `aaa new-model` · listes de méthodes · `tacacs server` · `radius server` · groupes de serveurs · interface source · autorisation *exec* et des commandes · `aaa authorization config-commands` · *accounting* · liste de secours locale · liste dédiée à la console · `test aaa` · `debug tacacs` · `debug radius` · tac_plus · FreeRADIUS 3 (`radtest`, `freeradius -X`) · attribut `Cisco-AVPair`.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 3 : ne pas s'enfermer dehors</summary>

Garde une session console ouverte, et programme un redémarrage de secours (`reload in 15`) que tu annuleras (`reload cancel`) une fois tout vérifié. N'oublie pas `write memory`… seulement à la fin.
</details>

<details>
<summary>Tâche 10 : rejet ou erreur</summary>

La méthode suivante d'une liste n'est essayée qu'en cas d'**erreur** (serveur injoignable, pas de réponse). Une réponse **négative** du serveur (`FAIL`) arrête la liste.
</details>

## Pour aller plus loin

- Ajoute un second serveur dans chaque groupe et observe la bascule (`show aaa servers`, `deadtime`).
- Remplace tac_plus par tac_plus-ng ou par Cisco ISE (lab 2.31), avec des groupes Active Directory.
- Authentifie les administrateurs par clé publique SSH, en plus de TACACS+.

## Questions d'entretien

1. Que signifient les trois A d'AAA ?
2. Pourquoi TACACS+ pour l'administration des équipements, et RADIUS pour l'accès au réseau ?
3. Dans `aaa authentication login default group TAC-SRV local`, quand le compte local est-il utilisé ?
4. Pourquoi une liste dédiée à la console ?
5. Que se passe-t-il si on configure `aaa authorization commands 15` sans compte de secours ?
6. Comment un serveur RADIUS donne-t-il un niveau de privilège à un administrateur Cisco ?

## Solution

[SOLUTION.md](SOLUTION.md), les configurations de [R1](configs/solution/R1.cfg) et [R2](configs/solution/R2.cfg), et les fichiers de [LNX1](configs/solution/LNX1/).
