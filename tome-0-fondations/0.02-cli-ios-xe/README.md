# Lab 0.02 · La CLI Cisco IOS-XE

| | |
|---|---|
| **Niveau** | ★☆☆☆☆ |
| **Durée estimée** | 2 h |
| **Blueprint** | CCNA v2.0 : 4.1 (utilisateurs locaux), 2.4 (dépannage avec les commandes show) |
| **Prérequis** | Lab 0.01 |
| **Technologies** | Modes de la CLI, aide contextuelle, messages d'erreur, filtres de sortie, configuration de base, mots de passe et chiffrement, utilisateurs locaux et privilèges, SSH v2, running-config et startup-config, archive et retour arrière (`configure replace`), alias |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Modes de la CLI · aide contextuelle · messages d'erreur · filtres de sortie · configuration de base · mots de passe et chiffrement · utilisateurs locaux et privilèges · SSH v2 · running-config et startup-config · archive et retour arrière (`configure replace`) · alias
> - **Points du blueprint** : CCNA v2.0 : 4.1 (utilisateurs locaux), 2.4 (dépannage avec les commandes show)
> - **Avant de commencer** : Lab 0.01
> - **Au programme** : 15 tâches, 8 tests de validation, 5 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 40 min · P2 ≈ 25 min · P3 ≈ 25 min · P4 ≈ 30 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [Accès sécurisé et AAA](../../docs/fiches/aaa.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Tu vas passer des centaines d'heures dans la CLI IOS-XE : autant être efficace dès le départ. Ce lab couvre ce que tout ingénieur réseau fait sans y penser : naviguer vite, trouver une information dans une sortie de 2 000 lignes, sécuriser l'accès à un équipement et revenir en arrière après une erreur.

## Objectifs

- Naviguer entre les modes de la CLI et utiliser l'aide, la complétion et l'historique.
- Reconnaître les trois messages d'erreur de syntaxe les plus courants.
- Filtrer les sorties : `include`, `exclude`, `begin`, `section`.
- Configurer les bases : nom, adresses, descriptions, bannière.
- Comprendre les types de mots de passe (0, 7, 9) et créer des utilisateurs locaux.
- Activer SSH v2 et désactiver telnet.
- Gérer running-config et startup-config, archiver et revenir en arrière.

## Topologie

![Topologie du lab 0.02](topology.svg)

<!-- labgen:resources:start -->
**4 nœuds** : 2 × Routeur IOL-XE 17.15, 1 × Switch IOL-L2-XE 17.15, 1 × Linux Lubuntu 20.04 (bureau)  
**RAM estimée** : ~3.2 Go · Fichier EVE : [`eve/Lab-0-02-CLI-IOS-XE.zip`](eve/Lab-0-02-CLI-IOS-XE.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **R1** | Ethernet0/0 | `10.0.0.1/24` | SW1 e0/0 |
| **R2** | Ethernet0/0 | `10.0.0.2/24` | SW1 e0/1 |
| **SW1** | Ethernet0/0 | - | R1 e0/0 |
| **SW1** | Ethernet0/1 | - | R2 e0/0 |
| **SW1** | Ethernet0/2 | - | LNX1 e0 |
| **SW1** | Vlan1 | `10.0.0.11/24` | Management |
| **LNX1** | e0 | `10.0.0.200/24` | SW1 e0/2 |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-0-02-CLI-IOS-XE.zip` et démarre tous les nœuds.
2. Les équipements n'ont que leur nom d'hôte. C'est volontaire : la configuration initiale ne contient même pas les réglages de confort habituels.

## Tâches

### Partie 1 : naviguer

**Tâche 1.** Sur R1, passe successivement en mode utilisateur, privilégié, configuration globale et configuration d'interface (e0/0), puis reviens au mode privilégié **en une seule commande**. Note l'invite de chaque mode.

**Tâche 2.** Utilise l'aide pour trouver, sans documentation :
- toutes les commandes `show` qui commencent par `ip i` ;
- les mots-clés possibles après `show ip interface`.

Tape ensuite `sh ip int br` : pourquoi cette abréviation fonctionne-t-elle ?

**Tâche 3.** Tape ces trois commandes et classe les messages obtenus (*invalid input*, *incomplete*, *ambiguous*) : `show ip interfce`, `show ip`, `s`. Que montre le caractère `^` ?

**Tâche 4.** En mode privilégié, tape par erreur `shwo run`. Que se passe-t-il, et combien de temps dure le blocage ? Corrige ce comportement.

**Tâche 5.** Rends la console confortable : les messages ne doivent plus couper ta saisie, la session doit expirer au bout de 30 minutes et l'historique doit garder 50 commandes. Teste ensuite **Ctrl+A**, **Ctrl+E**, **Ctrl+R**, la flèche haut et `show history`.

### Partie 2 : configuration de base

**Tâche 6.** Configure les adresses du plan sur R1 (e0/0), R2 (e0/0) et SW1 (Vlan1), avec une description sur chaque interface utilisée. Configure LNX1 en `10.0.0.200/24`. Tout le monde doit se pinguer.

**Tâche 7.** Sans quitter le mode configuration, affiche l'état des interfaces de R1.

**Tâche 8.** Sur R1, en filtrant la running-config :
- n'affiche que les lignes qui contiennent `address` ;
- n'affiche que la section de configuration de `line` ;
- affiche la configuration à partir de la première interface.

Sur SW1, n'affiche que les interfaces *up* de `show ip interface brief`.

### Partie 3 : sécuriser l'accès

**Tâche 9.** Sur R1 et R2 :
- bannière MOTD : `Equipement de lab RoadToCCIE - acces reserve.` ;
- *enable secret* `Cisco!Lab` en algorithme **scrypt** ;
- utilisateur `admin` (privilège 15) et utilisateur `noc` (privilège 1), avec des secrets scrypt.

**Tâche 10.** Configure un mot de passe en clair sur la console (`line con 0`, `password test`, sans activer `login`), puis affiche-le dans la running-config. Active `service password-encryption` et regarde à nouveau. Compare avec la ligne de l'enable secret. Supprime ensuite ce mot de passe de console.

**Tâche 11.** Active **SSH v2** sur R1 et R2 avec authentification locale, et **interdis telnet**. Vérifie depuis LNX1 (`ssh admin@10.0.0.1`) et depuis R2 (`ssh -l admin 10.0.0.1`). Connecte-toi avec l'utilisateur `noc` : peux-tu afficher la running-config ? Une tentative telnet doit échouer.

### Partie 4 : sauvegarde et retour arrière

**Tâche 12.** Compare `show running-config` et `show startup-config`. Enregistre la configuration. Quelle commande effacerait la startup-config, et quand l'utilise-t-on ?

**Tâche 13.** Identifie les systèmes de fichiers de R1 (`show file systems`, `dir ?`). Configure une **archive** de configuration qui s'alimente à chaque `write memory`, puis enregistre deux fois.

**Tâche 14.** Fais volontairement une erreur : supprime l'adresse IP de e0/0 de R1. Reviens à la dernière configuration archivée **sans redémarrer** et sans retaper la configuration.

**Tâche 15.** Crée un alias `sib` pour `show ip interface brief`. Fais en sorte que les sorties longues ne s'arrêtent plus sur `--More--` pendant ta session. Enregistre.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Linux, Wireshark et virtualisation** ([fiche](../../docs/fiches/outils.md))
>   - Dans EVE-NG, un nœud redémarré **perd** sa configuration si tu n'as pas fait `write memory` (startup-config) ; et *Export CFG* ne capture que la startup : les deux étapes sont nécessaires.
>   - Un filtre d'affichage Wireshark (`ip.addr==`) n'est pas un filtre de capture (`host`) : le premier masque, le second ne capture pas ; en dépannage de volume, capture tout puis filtre.
>   - `ip addr add` et `ip route add` sous Linux ne survivent pas au redémarrage ; passe par Netplan/NetworkManager/`/etc/network/interfaces` dès que c'est définitif.
>   - Un conteneur Docker en réseau `bridge` est derrière un NAT : il sort mais n'est joignable qu'avec `-p` ; en `host`, il partage la pile réseau de la VM (et ses ports).
>   - bind9 : un enregistrement modifié sans incrémenter le **serial** de la zone n'est jamais transféré aux secondaires ; et `named-checkzone` avant `rndc reload`.
> - **Accès sécurisé et AAA** ([fiche](../../docs/fiches/aaa.md))
>   - SSH exige `hostname` + `ip domain-name` **avant** `crypto key generate rsa modulus 2048`, puis `login local` et `transport input ssh` sur les lignes VTY.
>   - `aaa new-model` change immédiatement l'authentification de **toutes** les lignes : garde une session ouverte et prépare `aaa authentication login default local` avant de le taper.
>   - La liste de méthodes `group tacacs+ local` ne bascule sur `local` que si le serveur est **injoignable**, pas si le mot de passe est refusé : un mauvais secret partagé = plus personne ne rentre.
>   - `enable secret` est hashé, `enable password` ne l'est pas ; et `service password-encryption` (type 7) se décode en une seconde : utilise les types 8 ou 9 (`algorithm-type scrypt`).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Vérification | Résultat attendu |
|---|---|
| `shwo run` après la tâche 4 | Message d'erreur immédiat, sans blocage |
| `show run \| include secret` | `enable secret 9 $9$…` et `username admin privilege 15 secret 9 $9$…` |
| Tâche 10 | `password test` en clair, puis `password 7 xxxx` après `service password-encryption` |
| `ssh admin@10.0.0.1` depuis LNX1 | Bannière puis invite `R1#` |
| Connexion de `noc` | Invite `R1>`. `show running-config` est refusé. |
| `telnet 10.0.0.1` depuis R2 | Connexion refusée |
| `show archive` | Au moins deux fichiers archivés |
| Tâche 14 | L'adresse de e0/0 est restaurée |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `shwo run` après la tâche 4 → Message d'erreur immédiat, sans blocage
> - [ ] include secret` → `enable secret 9 $9$…` et `username admin privilege 15 secret 9 $9$…`
> - [ ] Tâche 10 → `password test` en clair, puis `password 7 xxxx` après `service password-encryption`
> - [ ] `ssh admin@10.0.0.1` depuis LNX1 → Bannière puis invite `R1#`
> - [ ] Connexion de `noc` → Invite `R1>`. `show running-config` est refusé.
> - [ ] `telnet 10.0.0.1` depuis R2 → Connexion refusée
> - [ ] `show archive` → Au moins deux fichiers archivés
> - [ ] Tâche 14 → L'adresse de e0/0 est restaurée
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 5 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Modes de la CLI · aide contextuelle · messages d'erreur · filtres de sortie · configuration de base · mots de passe et chiffrement · utilisateurs locaux et privilèges · SSH v2 · running-config et startup-config · archive et retour arrière (`configure replace`) · alias.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 4 : pourquoi ce blocage ?</summary>

Une commande inconnue en mode exec est interprétée comme un **nom d'hôte** à joindre par telnet. Le routeur tente donc de le résoudre en DNS (diffusion vers 255.255.255.255) et attend. Deux solutions : `no ip domain lookup`, ou `transport preferred none` sur les lignes.
</details>

<details>
<summary>Tâche 11 : prérequis SSH</summary>

Un nom d'hôte, un nom de domaine (`ip domain name`), une paire de clés RSA (`crypto key generate rsa modulus 2048`), puis `ip ssh version 2`. Sous `line vty 0 4` : `login local` et `transport input ssh`.
</details>

<details>
<summary>Tâche 14 : la bonne commande</summary>

`configure replace <fichier> list` compare la configuration courante au fichier, puis applique uniquement les différences. Le mot-clé `list` affiche ce qui est appliqué.
</details>

## Pour aller plus loin

- `show running-config all` : affiche aussi les valeurs par défaut. Combien de lignes de plus ?
- `configure terminal revert timer 5` et `configure confirm` : un filet de sécurité pour les modifications à distance risquées.
- `show tech-support | redirect unix:tech.txt` : à quoi sert ce fichier pour le TAC ?

## Questions d'entretien

1. Quelle est la différence entre `enable password` et `enable secret` ?
2. Pourquoi le type 7 n'est-il pas un vrai chiffrement ?
3. Différence entre running-config et startup-config ? Que se passe-t-il au redémarrage si l'on n'a pas enregistré ?
4. Pourquoi SSH plutôt que telnet ?
5. Comment revenir rapidement à une configuration précédente sur IOS-XE ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
