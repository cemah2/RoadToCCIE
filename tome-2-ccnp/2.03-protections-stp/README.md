# Lab 2.03 · Spanning tree : optimisation, protections et dépannage

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 2 h 30 |
| **Blueprint** | ENCOR v1.2 3.1.c (spanning tree et protections : *root guard*, *BPDU guard*) ; CCIE EI 1.1.e (PortFast, BPDU Guard et Filter, Loop Guard, Root Guard) |
| **Prérequis** | Lab 1.05, lab 2.02 |
| **Technologies** | Rapid PVST+, PortFast (*edge*), BPDU Guard, BPDU Filter, Root Guard, Loop Guard, `errdisable recovery`, `show spanning-tree inconsistentports` |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Rapid PVST+ · PortFast (*edge*) · BPDU Guard · BPDU Filter · Root Guard · Loop Guard · `errdisable recovery` · `show spanning-tree inconsistentports`
> - **Points du blueprint** : ENCOR v1.2 3.1.c (spanning tree et protections : *root guard*, *BPDU guard*) ; CCIE EI 1.1.e (PortFast, BPDU Guard et Filter, Loop Guard, Root Guard)
> - **Avant de commencer** : Lab 1.05, lab 2.02
> - **Au programme** : 12 tâches, 7 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 25 min · P2 ≈ 40 min · P3 ≈ 1 h 00 · P4 ≈ 25 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Spanning Tree](../../docs/fiches/spanning-tree.md) · [Supervision et gestion](../../docs/fiches/services-ip.md) · [Méthode de dépannage](../../docs/fiches/depannage.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Deux incidents en un mois sur le campus : un stagiaire a branché un switch de bureau qui est devenu racine du VLAN 10, et un prestataire a raccordé un switch « temporaire » à la distribution sans prévenir. Tu dois d'abord corriger deux anomalies relevées par l'audit, puis blinder le spanning tree pour que ces incidents ne puissent plus se reproduire, et vérifier chaque protection en simulant l'attaque correspondante.

## Objectifs

- Trouver qui est racine et pourquoi, et repérer un port d'accès mal configuré.
- Comprendre l'effet de PortFast sur la convergence d'un port de poste.
- Mettre en place BPDU Guard, Root Guard et Loop Guard au bon endroit, et savoir pourquoi pas ailleurs.
- Provoquer chaque protection et lire les messages et les états qui en résultent.
- Connaître le danger de BPDU Filter.

## Topologie

![Topologie du lab 2.03](topology.svg)

<!-- labgen:resources:start -->
**8 nœuds** : 5 × Switch IOL-L2-XE 17.15, 3 × PC virtuel (VPCS)  
**RAM estimée** : ~3.0 Go · Fichier EVE : [`eve/Lab-2-03-Protections-STP.zip`](eve/Lab-2-03-Protections-STP.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **DSW1** | Ethernet0/0 | - | DSW2 e0/0 |
| **DSW1** | Ethernet0/1 | - | ASW1 e0/1 |
| **DSW1** | Ethernet0/2 | - | ASW2 e0/1 |
| **DSW2** | Ethernet0/0 | - | DSW1 e0/0 |
| **DSW2** | Ethernet0/1 | - | ASW1 e0/2 |
| **DSW2** | Ethernet0/2 | - | ASW2 e0/2 |
| **DSW2** | Ethernet0/3 | - | ROGUE e0/1 |
| **ASW1** | Ethernet0/1 | - | DSW1 e0/1 |
| **ASW1** | Ethernet0/2 | - | DSW2 e0/1 |
| **ASW1** | Ethernet1/0 | - | PC1 eth0 |
| **ASW1** | Ethernet1/1 | - | PC2 eth0 |
| **ASW2** | Ethernet0/1 | - | DSW1 e0/2 |
| **ASW2** | Ethernet0/2 | - | DSW2 e0/2 |
| **ASW2** | Ethernet1/0 | - | PC3 eth0 |
| **ASW2** | Ethernet1/1 | - | ROGUE e0/0 |
| **ROGUE** | Ethernet0/0 | - | ASW2 e1/1 |
| **ROGUE** | Ethernet0/1 | - | DSW2 e0/3 |
| **PC1** | eth0 | `192.168.10.1/24` | ASW1 e1/0 |
| **PC2** | eth0 | `192.168.20.2/24` | ASW1 e1/1 |
| **PC3** | eth0 | `192.168.10.3/24` | ASW2 e1/0 |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-2-03-Protections-STP.zip` et démarre tous les nœuds.
2. Les switchs sont en Rapid PVST+, avec DSW1 configuré racine (4096) et DSW2 racine de secours (8192).
3. **ROGUE** représente les équipements non autorisés. Ses deux interfaces sont éteintes : tu les allumeras quand une tâche le demande, **une seule à la fois**.

## Règles

- Ne touche pas à la configuration de ROGUE, sauf pour allumer ou éteindre ses interfaces, et à la tâche 10.
- Les protections doivent être configurées **globalement** quand c'est possible, pour que les nouveaux ports soient protégés sans action.
- Ne simule jamais une panne de *loop guard* (tâche 11) avant d'avoir activé loop guard : tu créerais une vraie boucle.

## Tâches

### Partie 1 : les anomalies de l'audit

**Tâche 1.** *Ticket 1* : « L'outil d'audit signale que la racine du VLAN 10 n'est pas le switch prévu. » Trouve la racine de chaque VLAN avec une seule commande sur ASW1, identifie la cause et corrige.

**Tâche 2.** *Ticket 2* : « PC1 met une trentaine de secondes à avoir le réseau après chaque redémarrage. Les autres postes sont immédiats. » Lance `ping 192.168.10.3 -t` sur PC1, puis fais un `shutdown` et un `no shutdown` sur ASW1 e1/0. Mesure le temps de coupure, explique-le avec les états RSTP, puis corrige **de façon globale**.

### Partie 2 : les protections

**Tâche 3.** Sur ASW1 et ASW2 : PortFast par défaut sur tous les ports d'accès, BPDU Guard par défaut sur les ports PortFast, et Loop Guard par défaut. Vérifie avec `show spanning-tree summary`.

**Tâche 4.** Sur DSW1 et DSW2 : Root Guard sur tous les ports qui descendent vers l'accès (e0/1, e0/2 et, sur DSW2, e0/3). Pourquoi pas sur le lien entre DSW1 et DSW2 ?

**Tâche 5.** Sur tous les switchs, fais revenir automatiquement les ports mis en *err-disabled* par BPDU Guard au bout de 5 minutes.

### Partie 3 : les attaques

**Tâche 6.** Le stagiaire branche son switch : sur ROGUE, allume e0/0. Que se passe-t-il sur ASW2 ? Quels messages, quel état ? Pourquoi est-ce la bonne réaction pour un port de bureau ?

**Tâche 7.** Éteins ROGUE e0/0. Comment le port de ASW2 revient-il ? Que se passerait-il si le switch du stagiaire restait branché ?

**Tâche 8.** Le prestataire raccorde son switch à la distribution : sur ROGUE, allume e0/1. Que se passe-t-il sur DSW2 ? Le lien est-il coupé ? Qui est racine du VLAN 10 ?

**Tâche 9.** Sur ROGUE, remets la priorité par défaut pour tous les VLAN. Que devient le port de DSW2, sans aucune action sur DSW2 ? Éteins ensuite ROGUE e0/1.

**Tâche 10.** Le revers de Root Guard : coupe le lien DSW1–DSW2 (`shutdown` des deux côtés). Que devient DSW2 ? Qu'en conclus-tu sur la conception du lien entre les deux distributions ? Rallume le lien.

### Partie 4 : Loop Guard et BPDU Filter

**Tâche 11.** Simule un lien qui ne transmet plus les BPDU : sur DSW2 e0/1, active `spanning-tree bpdufilter enable`. Sur ASW1, observe e0/2 pendant une dizaine de secondes. Quel message apparaît ? Qu'aurait-il fait sans Loop Guard ? Supprime ensuite le filtre.

**Tâche 12.** *(Papier)* Quelle différence entre `spanning-tree portfast edge bpdufilter default` (global) et `spanning-tree bpdufilter enable` (interface) ? Lequel est dangereux, et pourquoi ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Spanning Tree** ([fiche](../../docs/fiches/spanning-tree.md))
>   - `spanning-tree portfast` sur un port vers un autre switch crée une boucle temporaire ; associe toujours PortFast à BPDU Guard (`spanning-tree portfast bpduguard default`).
>   - Un port mis en `err-disabled` par BPDU Guard ne revient pas seul : `shutdown` / `no shutdown` ou `errdisable recovery cause bpduguard`.
>   - La priorité de pont se règle par multiples de 4096 ; `spanning-tree vlan 10 root primary` recalcule la priorité **à l'instant t** et ne protège pas contre un futur switch de priorité plus basse : préfère Root Guard sur les ports vers l'accès.
>   - En MST, région = nom + révision + **table VLAN→instance** identiques ; une seule différence (même un VLAN non utilisé) crée deux régions. Vérifie `show spanning-tree mst configuration` et son *digest*.
>   - Une frontière MST / Rapid PVST+ : la racine CIST doit être dans la région MST, sinon les ports de frontière passent en `root inconsistent` (PVST Simulation).
>   - Rapid PVST+ ne converge vite que sur les liens point à point full-duplex ; un lien half-duplex est traité en `shared` et attend les temporisateurs classiques.
> - **Supervision et gestion** ([fiche](../../docs/fiches/services-ip.md))
>   - SNMPv3 : `snmp-server group … v3 priv` **puis** `snmp-server user … v3 auth sha … priv aes 128 …` ; l'utilisateur n'apparaît pas dans la *running-config* (c'est normal), vérifie avec `show snmp user`.
>   - `snmp-server community public RO` sans ACL = lecture de toute la configuration depuis n'importe où ; et SNMPv2c ne chiffre rien.
>   - Avec une VRF de gestion, chaque service doit la connaître : `logging host … vrf MGMT`, `ntp server … vrf MGMT` (ou `ntp source`), `snmp-server host … vrf MGMT`, `ip tftp source-interface`, `ip ssh source-interface`.
>   - SPAN : une session a une seule destination ; le port de destination ne transmet plus de trafic normal ; et RSPAN exige un VLAN `remote-span` sur **tous** les switches traversés.
> - **Méthode de dépannage** ([fiche](../../docs/fiches/depannage.md))
>   - Changer deux choses à la fois : si ça remarche, tu ne sais pas pourquoi ; si ça casse davantage, tu ne sais pas quoi défaire. Une action, une vérification, une note.
>   - Partir de l'hypothèse avant des faits : le ticket dit « le VPN est tombé », la panne est un câble ; commence par `show ip interface brief`, `show cdp neighbors`, `show logging` **avant** toute commande spécifique.
>   - Oublier le chemin de retour : un ping qui échoue se dépanne depuis les **deux** bouts (`traceroute` dans chaque sens) ; la moitié des « routes manquantes » manquent côté destination.
>   - Un `debug` sans `debug condition` ni ACL sur un routeur chargé peut le faire tomber : `terminal monitor`, `logging buffered debugging`, et `undebug all` prêt dans le presse-papiers.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show spanning-tree root` (ASW1) | Racine `aabb.cc00.0100` (DSW1) pour tous les VLAN |
| `show spanning-tree summary` (ASW1) | `Portfast Default is edge`, `PortFast BPDU Guard Default is enabled`, `Loopguard Default is enabled` |
| `show errdisable recovery` | `bpduguard Enabled`, intervalle 300 s |
| `show interfaces status err-disabled` (ASW2, tâche 6) | `Et1/1  err-disabled  bpduguard` |
| `show spanning-tree inconsistentports` (DSW2, tâche 8) | `Et0/3` en `Root Inconsistent` |
| `show spanning-tree inconsistentports` (ASW1, tâche 11) | `Et0/2` en `Loop Inconsistent` |
| PC1 → PC3 après `no shutdown` de ASW1 e1/0 | Pas de coupure perceptible |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show spanning-tree root` (ASW1) → Racine `aabb.cc00.0100` (DSW1) pour tous les VLAN
> - [ ] `show spanning-tree summary` (ASW1) → `Portfast Default is edge`, `PortFast BPDU Guard Default is enabled`, `Loopguard Default is enabled`
> - [ ] `show errdisable recovery` → `bpduguard Enabled`, intervalle 300 s
> - [ ] `show interfaces status err-disabled` (ASW2, tâche 6) → `Et1/1  err-disabled  bpduguard`
> - [ ] `show spanning-tree inconsistentports` (DSW2, tâche 8) → `Et0/3` en `Root Inconsistent`
> - [ ] `show spanning-tree inconsistentports` (ASW1, tâche 11) → `Et0/2` en `Loop Inconsistent`
> - [ ] PC1 → PC3 après `no shutdown` de ASW1 e1/0 → Pas de coupure perceptible
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Rapid PVST+ · PortFast (*edge*) · BPDU Guard · BPDU Filter · Root Guard · Loop Guard · `errdisable recovery` · `show spanning-tree inconsistentports`.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : la commande qui résume tout</summary>

`show spanning-tree root` affiche, pour chaque VLAN, l'identifiant de la racine, le coût et le port racine. Ensuite, cherche quel switch possède cette adresse MAC.
</details>

<details>
<summary>Tâche 2 : un port qui n'est pas <em>edge</em></summary>

En RSTP, un port désigné qui ne reçoit pas de réponse à sa proposition (un PC ne répond jamais) passe par *discarding*, puis *learning*, avant *forwarding* : deux fois le *forward delay*.
</details>

<details>
<summary>Tâche 10 : le chemin de secours passe par l'accès</summary>

Sans le lien direct, le seul chemin de DSW2 vers la racine passe par un switch d'accès, donc par un port où Root Guard est actif.
</details>

## Pour aller plus loin

- Ajoute `spanning-tree portfast edge bpdufilter default` sur ASW2, rallume ROGUE e0/0 et observe l'interaction avec BPDU Guard.
- Mets en place **UDLD** en mode agressif sur les liens montants (sur du matériel réel : IOL ne peut pas simuler un lien unidirectionnel).
- Regarde *Bridge Assurance* (`spanning-tree portfast network`), disponible sur les plateformes de centre de données.

## Questions d'entretien

1. Que fait PortFast, et pourquoi ne faut-il jamais l'activer sur un port vers un switch ?
2. Différence entre BPDU Guard et Root Guard ? Où place-t-on chacun ?
3. Contre quelle panne Loop Guard protège-t-il ? Et UDLD ?
4. Pourquoi BPDU Filter configuré sur une interface est-il dangereux ?
5. Un port est en *err-disabled* : comment trouves-tu la cause, et comment le relances-tu ?
6. Pourquoi le lien entre deux switchs de distribution doit-il être doublé ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [DSW1](configs/solution/DSW1.cfg), [DSW2](configs/solution/DSW2.cfg), [ASW1](configs/solution/ASW1.cfg) et [ASW2](configs/solution/ASW2.cfg).
