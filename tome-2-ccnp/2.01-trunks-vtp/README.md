# Lab 2.01 · Trunks et VTP : DTP, VTPv3 et VLAN étendus

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 2 h 30 |
| **Blueprint** | ENCOR v1.2 3.1.a (dépannage des trunks 802.1Q statiques et dynamiques) ; CCIE EI 1.1.c (technologies VLAN, VTP) |
| **Prérequis** | Tome 1, labs 1.01 et 1.22 |
| **Technologies** | DTP (modes *auto*, *desirable*, *trunk*, *access*, *nonegotiate*), encapsulation négociée, VTP version 3 (serveur primaire et secondaire, client, transparent, mot de passe caché), VLAN étendus (1006 à 4094), élagage VTP |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : DTP (modes *auto*, *desirable*, *trunk*, *access*, *nonegotiate*) · encapsulation négociée · VTP version 3 (serveur primaire et secondaire, client, transparent, mot de passe caché) · VLAN étendus (1006 à 4094) · élagage VTP
> - **Points du blueprint** : ENCOR v1.2 3.1.a (dépannage des trunks 802.1Q statiques et dynamiques) ; CCIE EI 1.1.c (technologies VLAN, VTP)
> - **Avant de commencer** : Tome 1, labs 1.01 et 1.22
> - **Au programme** : 11 tâches, 7 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 40 min · P2 ≈ 40 min · P3 ≈ 40 min · P4 ≈ 25 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le site de Lyon a été câblé par trois prestataires successifs. Résultat : des liens entre switchs qui montent en trunk ou non selon l'humeur de DTP, et des VLAN créés à la main sur chaque switch, avec des noms différents. Tu vas comprendre ce qu'a produit la négociation, la supprimer, puis centraliser la base VLAN avec **VTP version 3**, la seule version qu'on peut utiliser sans crainte en production.

## Objectifs

- Prédire et vérifier le résultat de chaque combinaison de modes DTP.
- Comprendre pourquoi on désactive DTP sur les liens entre switchs.
- Mettre en place un domaine VTPv3 avec un serveur primaire protégé par mot de passe.
- Comprendre le rôle d'un switch transparent et ses pièges.
- Distribuer des VLAN étendus.
- Mesurer l'effet de l'élagage VTP.

## Topologie

![Topologie du lab 2.01](topology.svg)

<!-- labgen:resources:start -->
**8 nœuds** : 4 × Switch IOL-L2-XE 17.15, 4 × PC virtuel (VPCS)  
**RAM estimée** : ~2.4 Go · Fichier EVE : [`eve/Lab-2-01-Trunks-VTP.zip`](eve/Lab-2-01-Trunks-VTP.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **SW1** | Ethernet0/1 | - | SW2 e0/1 |
| **SW1** | Ethernet0/2 | - | SW3 e0/2 |
| **SW2** | Ethernet0/1 | - | SW1 e0/1 |
| **SW2** | Ethernet1/0 | - | PC1 eth0 |
| **SW2** | Ethernet1/1 | - | PC3 eth0 |
| **SW3** | Ethernet0/2 | - | SW1 e0/2 |
| **SW3** | Ethernet0/3 | - | SW4 e0/3 |
| **SW4** | Ethernet0/3 | - | SW3 e0/3 |
| **SW4** | Ethernet1/0 | - | PC2 eth0 |
| **SW4** | Ethernet1/1 | - | PC4 eth0 |
| **PC1** | eth0 | `192.168.10.1/24` | SW2 e1/0 |
| **PC3** | eth0 | `172.20.0.3/24` | SW2 e1/1 |
| **PC2** | eth0 | `192.168.10.2/24` | SW4 e1/0 |
| **PC4** | eth0 | `172.20.0.4/24` | SW4 e1/1 |
<!-- labgen:addressing:end -->

| VLAN | Nom | Usage |
|---|---|---|
| 10 | COMPTA | PC1, PC2 (`192.168.10.0/24`) |
| 20 | RH | Prévu, aucun port pour l'instant |
| 99 | MGMT | Management |
| 999 | NATIF | VLAN natif des trunks |
| 2000 | IOT | Objets connectés (`172.20.0.0/24`), VLAN **étendu** |

## Mise en place

1. Importe `eve/Lab-2-01-Trunks-VTP.zip` et démarre tous les nœuds.
2. Les switchs sont dans l'état laissé par les prestataires : modes DTP variés (voir les étiquettes du schéma), VTP par défaut, aucun VLAN créé. Les ports des PC sont en mode accès, dans le VLAN 1.

## Règles

- **SW3** reste en VTP **transparent** : c'est le switch d'un prestataire qui gère ses propres VLAN.
- Mot de passe VTP : `Vtp!Lab2026`, stocké caché.
- À la fin, aucun lien entre switchs ne doit négocier quoi que ce soit.

## Tâches

### Partie 1 : ce que DTP a négocié

**Tâche 1.** Avant toute modification, remplis ce tableau à partir de `show interfaces trunk` et `show interfaces <if> switchport` des deux côtés de chaque lien :

| Lien | Mode côté A | Mode côté B | Mode opérationnel A / B | Encapsulation |
|---|---|---|---|---|
| SW1 e0/1 – SW2 e0/1 | | | | |
| SW1 e0/2 – SW3 e0/2 | | | | |
| SW3 e0/3 – SW4 e0/3 | | | | |

Explique chaque résultat. Quel lien pose le problème le plus dangereux, et pourquoi ?

**Tâche 2.** Sur SW3, essaie `switchport mode trunk` sur un port neuf (`e1/3`) sans autre commande. Que répond le switch, et pourquoi ?

**Tâche 3.** Normalise les trois liens : trunk 802.1Q statique, DTP désactivé, VLAN natif 999, VLAN autorisés 10, 20, 99, 999 et 2000.

### Partie 2 : VTP version 3

**Tâche 4.** Configure le domaine `NETCORP` en VTP version 3 avec le mot de passe caché : SW1 serveur, SW2 et SW4 clients, SW3 transparent. Fais de SW1 le **serveur primaire** de la base VLAN.

**Tâche 5.** Sur SW1, crée les VLAN du plan (y compris le 2000). Vérifie sur SW2 et SW4 : numéro de révision, identifiant du serveur primaire, liste des VLAN. Le VLAN 2000 est-il arrivé ?

**Tâche 6.** Place PC1 et PC2 dans le VLAN 10, PC3 et PC4 dans le VLAN 2000. Pingue PC2 depuis PC1 et PC4 depuis PC3. Ça ne marche pas : pourquoi ? Corrige **sans changer le mode VTP de SW3**.

### Partie 3 : les protections de VTPv3

**Tâche 7.** Sur SW4, essaie de créer le VLAN 50. Passe SW4 en mode serveur et réessaie. Quels messages obtiens-tu ? Quelle est la différence entre un serveur primaire et un serveur secondaire ?

**Tâche 8.** Prends le rôle de serveur primaire depuis SW4. Que te demande-t-il ? Crée le VLAN 50 `TEST`, vérifie qu'il arrive sur SW1 et SW2, puis rends le rôle de primaire à SW1 et supprime le VLAN 50.

**Tâche 9.** *(Papier)* Explique la « bombe VTP » des versions 1 et 2 : comment un switch qu'on rebranche peut-il effacer les VLAN de tout un site ? Pourquoi VTPv3 empêche-t-il cet accident ?

### Partie 4 : élagage

**Tâche 10.** Active l'élagage VTP. Sur SW1, regarde la dernière colonne de `show interfaces trunk` pour le lien vers SW2 : quels VLAN ne sont plus envoyés, et pourquoi ? Pourquoi le lien vers SW3 n'est-il pas élagué ?

**Tâche 11.** Sauvegarde les configurations. Où VTP stocke-t-il la base VLAN des serveurs et des clients ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **VLAN et trunks** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Un port en `switchport mode dynamic auto` des deux côtés ne formera **jamais** de trunk : au moins un côté doit être `desirable` ou `trunk`. Vérifie avec `show interfaces trunk`, pas seulement `show vlan`.
>   - Le VLAN natif doit être identique aux deux extrémités d'un trunk (`%CDP-4-NATIVE_VLAN_MISMATCH`) ; sinon le trafic non étiqueté change de VLAN en silence.
>   - Un VLAN qui n'existe pas dans la base du switch n'est pas transporté même s'il est autorisé sur le trunk : `show vlan brief` avant `show interfaces trunk`.
>   - `switchport trunk allowed vlan 10` **remplace** la liste ; pour ajouter, c'est `allowed vlan add 10`. Erreur classique qui coupe tous les autres VLAN.
>   - En VTP serveur/client, un switch avec un numéro de révision supérieur écrase la base de VLAN de tout le domaine : passe les nouveaux switches en `transparent` ou remets la révision à zéro (changer le nom de domaine) avant de les raccorder.
> - **Linux, Wireshark et virtualisation** ([fiche](../../docs/fiches/outils.md))
>   - Dans EVE-NG, un nœud redémarré **perd** sa configuration si tu n'as pas fait `write memory` (startup-config) ; et *Export CFG* ne capture que la startup : les deux étapes sont nécessaires.
>   - Un filtre d'affichage Wireshark (`ip.addr==`) n'est pas un filtre de capture (`host`) : le premier masque, le second ne capture pas ; en dépannage de volume, capture tout puis filtre.
>   - `ip addr add` et `ip route add` sous Linux ne survivent pas au redémarrage ; passe par Netplan/NetworkManager/`/etc/network/interfaces` dès que c'est définitif.
>   - Un conteneur Docker en réseau `bridge` est derrière un NAT : il sort mais n'est joignable qu'avec `-p` ; en `host`, il partage la pile réseau de la VM (et ses ports).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show interfaces trunk` (tous les switchs) | `on`, `802.1q`, `trunking`, natif 999 sur chaque lien entre switchs |
| `show dtp interface Ethernet0/1` (SW1) | DTP désactivé sur le lien (`TOS/TAS/TNS: TRUNK/NONEGOTIATE/TRUNK`) |
| `show vtp status` (SW2) | Version 3, domaine `NETCORP`, mode client, même révision que SW1, `Primary ID` = MAC de SW1 |
| `show vlan brief` (SW2, SW4) | VLAN 10, 20, 99, 999 et 2000 |
| `show vtp password` | `VTP Password: <hidden>` (ou l'empreinte du mot de passe) |
| PC1 → PC2, PC3 → PC4 | Ping OK |
| `show interfaces trunk` (SW1), lien vers SW2 | VLAN 20 et 99 élagués (et 999 selon les versions) |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show interfaces trunk` (tous les switchs) → `on`, `802.1q`, `trunking`, natif 999 sur chaque lien entre switchs
> - [ ] `show dtp interface Ethernet0/1` (SW1) → DTP désactivé sur le lien (`TOS/TAS/TNS: TRUNK/NONEGOTIATE/TRUNK`)
> - [ ] `show vtp status` (SW2) → Version 3, domaine `NETCORP`, mode client, même révision que SW1, `Primary ID` = MAC de SW1
> - [ ] `show vlan brief` (SW2, SW4) → VLAN 10, 20, 99, 999 et 2000
> - [ ] `show vtp password` → `VTP Password: <hidden>` (ou l'empreinte du mot de passe)
> - [ ] PC1 → PC2, PC3 → PC4 → Ping OK
> - [ ] `show interfaces trunk` (SW1), lien vers SW2 → VLAN 20 et 99 élagués (et 999 selon les versions)
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : DTP (modes *auto*, *desirable*, *trunk*, *access*, *nonegotiate*) · encapsulation négociée · VTP version 3 (serveur primaire et secondaire, client, transparent, mot de passe caché) · VLAN étendus (1006 à 4094) · élagage VTP.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : la matrice DTP</summary>

*auto* attend qu'on lui propose, *desirable* propose. Deux *auto* ne proposent jamais rien. *trunk* est trunk sans condition, *access* jamais. Les switchs capables d'ISL négocient aussi l'encapsulation (`n-isl`, `n-802.1q` : « n » pour négocié).
</details>

<details>
<summary>Tâche 4 : devenir serveur primaire</summary>

Le rôle de primaire ne se configure pas : il se **prend**, en mode privilégié, avec `vtp primary vlan`. Le switch vérifie qu'aucun autre primaire n'est en conflit et demande le mot de passe VTP.
</details>

<details>
<summary>Tâche 6 : le transparent ne connaît que ses VLAN</summary>

Un switch transparent **relaie** les annonces VTP sans les appliquer. Mais pour transporter des trames d'un VLAN, il doit connaître ce VLAN dans sa propre base.
</details>

## Pour aller plus loin

- Configure des **VLAN privés** (*private VLANs*) : un VLAN principal, un VLAN isolé et un VLAN communautaire. Ils demandent un switch en VTP transparent, ou VTPv3.
- VTPv3 sait aussi distribuer la configuration **MST** (`vtp primary mst`) : c'est utile au lab 2.02.
- Compare avec la pratique de nombreuses entreprises : VTP transparent partout, et VLAN gérés par l'automatisation (lab 2.39).

## Questions d'entretien

1. Que se passe-t-il entre deux ports en *dynamic auto* ? Et entre *trunk* et *access* ?
2. Pourquoi désactiver DTP sur les liens entre switchs et sur les ports d'accès ?
3. Quelles sont les différences entre VTP v2 et v3 ?
4. Qu'est-ce que la « bombe VTP », et comment l'éviter ?
5. Pourquoi un switch transparent doit-il quand même créer certains VLAN ?
6. À quoi sert l'élagage VTP ? Quels VLAN ne peuvent pas être élagués ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [SW1](configs/solution/SW1.cfg), [SW2](configs/solution/SW2.cfg), [SW3](configs/solution/SW3.cfg) et [SW4](configs/solution/SW4.cfg).
