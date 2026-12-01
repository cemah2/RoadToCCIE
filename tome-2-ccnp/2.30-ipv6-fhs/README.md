# Lab 2.30 · IPv6 First Hop Security : RA Guard, DHCPv6 Guard et Source Guard

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 3 h |
| **Blueprint** | ENARSI : fonctions de sécurité du premier saut IPv6 (RA Guard, DHCPv6 Guard, table de liaisons, inspection ND, Source Guard) |
| **Prérequis** | Lab 1.11 (sécurité L2 en IPv4), lab 1.12 (IPv6 : SLAAC et DHCPv6) |
| **Technologies** | Annonces de routeur (RA) et préférence de routeur, SLAAC, DHCPv6 avec état, RA Guard, DHCPv6 Guard, SISF (`device-tracking`), table de liaisons, Source Guard IPv6, détection des doublons (DAD) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Annonces de routeur (RA) et préférence de routeur · SLAAC · DHCPv6 avec état · RA Guard · DHCPv6 Guard · SISF (`device-tracking`) · table de liaisons · Source Guard IPv6 · détection des doublons (DAD)
> - **Points du blueprint** : ENARSI : fonctions de sécurité du premier saut IPv6 (RA Guard, DHCPv6 Guard, table de liaisons, inspection ND, Source Guard)
> - **Avant de commencer** : Lab 1.11 (sécurité L2 en IPv4), lab 1.12 (IPv6 : SLAAC et DHCPv6)
> - **Au programme** : 9 tâches, 5 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 40 min · P2 ≈ 40 min · P3 ≈ 1 h 00 · P4 ≈ 40 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [IPv6](../../docs/fiches/ipv6.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

En IPv4, le switch d'accès de NetCorp est protégé par DHCP Snooping, DAI et IP Source Guard (lab 1.11). Mais l'IPv6 a été activé sur le VLAN 10 sans aucune protection. Or en IPv6, **n'importe quel équipement** peut se déclarer routeur en envoyant des annonces RA, ou répondre aux requêtes DHCPv6.

Un équipement inconnu (ROGUE) vient d'être branché sur la prise libre de la salle de réunion. Tu vas observer ce qu'il peut faire, puis protéger le switch.

## Objectifs

- Observer une attaque par faux routeur (RA) et par faux serveur DHCPv6.
- Protéger les ports d'accès avec RA Guard et DHCPv6 Guard.
- Construire la table de liaisons (SISF) et bloquer l'usurpation d'adresses avec Source Guard.
- Faire le parallèle avec les protections IPv4.

## Topologie

![Topologie du lab 2.30](topology.svg)

<!-- labgen:resources:start -->
**5 nœuds** : 2 × Routeur IOL-XE 17.15, 1 × Switch IOL-L2-XE 17.15, 2 × Serveur simulé (IOL-XE)  
**RAM estimée** : ~2.9 Go · Fichier EVE : [`eve/Lab-2-30-IPv6-FHS.zip`](eve/Lab-2-30-IPv6-FHS.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | IPv6 | Connecté à / rôle |
|---|---|---|---|---|
| **R1** | Ethernet0/0 | - | `2001:db8:1:10::1/64` | SW1 e0/0 |
| **R1** | Ethernet0/0 | - | `fe80::1` | Lien local (passerelle annoncée) |
| **R1** | Loopback1 | - | `2001:db8:ffff::1/128` | « Internet » (cible de test) |
| **SW1** | Ethernet0/0 | - | - | R1 e0/0 |
| **SW1** | Ethernet0/1 | - | - | PC1 e0/0 |
| **SW1** | Ethernet0/2 | - | - | PC2 e0/0 |
| **SW1** | Ethernet0/3 | - | - | ROGUE e0/0 |
| **PC1** | Ethernet0/0 | - | `SLAAC` | SW1 e0/1 |
| **PC2** | Ethernet0/0 | - | `DHCPv6` | SW1 e0/2 |
| **ROGUE** | Ethernet0/0 | - | - | SW1 e0/3 |
| **ROGUE** | Ethernet0/0 | - | `2001:db8:bad:1::666/64` | Préfixe pirate annoncé |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| Préfixe légitime du VLAN 10 | `2001:db8:1:10::/64`, passerelle `fe80::1` (R1) |
| DHCPv6 légitime (R1) | Adresses du `/64`, DNS `2001:db8:1:99::53` |
| Préfixe pirate | `2001:db8:bad:1::/64`, passerelle `fe80::666`, DNS `2001:db8:bad:1::53` |

## Mise en place

1. Importe `eve/Lab-2-30-IPv6-FHS.zip` et démarre tous les nœuds. ROGUE a son interface éteinte.
2. Vérifie que PC1 a une adresse SLAAC et PC2 une adresse DHCPv6 dans `2001:db8:1:10::/64`, et que les deux pinguent `2001:db8:ffff::1`.

> Les fonctions SISF (`device-tracking`, RA Guard, DHCPv6 Guard, Source Guard) existent sur les Catalyst IOS-XE. Si l'IOL-L2 de ton EVE-NG refuse une commande, note-le dans ton compte rendu et traite la tâche sur papier à l'aide de la solution.

## Règles

- Le port `Ethernet0/0` de SW1 mène au seul routeur et au seul serveur DHCPv6 légitimes.
- Tous les autres ports sont des ports d'hôtes : ils ne doivent jamais envoyer de RA ni de réponse DHCPv6, et ne doivent utiliser que des adresses qui leur appartiennent.

## Tâches

### Partie 1 : le faux routeur

**Tâche 1.** Allume l'interface de ROGUE. Après une minute, observe sur PC1 : `show ipv6 interface brief`, `show ipv6 routers` et `show ipv6 route ::/0`. Que s'est-il passé ? Pingue `2001:db8:ffff::1` depuis PC1. Quels sont les risques d'une telle attaque ?

**Tâche 2.** Sur SW1, crée deux politiques RA Guard, `HOTES` (rôle *host*) et `ROUTEUR` (rôle *router*), et applique-les. Sur PC1, éteins puis rallume l'interface et vérifie que seul R1 apparaît comme routeur. Pourquoi faut-il « réinitialiser » PC1 ?

### Partie 2 : le faux serveur DHCPv6

**Tâche 3.** Sur PC2, regarde `show ipv6 dhcp interface Ethernet0/0` : qui lui a donné son adresse et son DNS ? (Éteins puis rallume l'interface de PC2 si besoin.) Pourquoi le serveur pirate gagne-t-il ?

**Tâche 4.** Sur SW1, crée les politiques DHCPv6 Guard `CLIENTS` et `SERVEUR`, et applique-les. Réinitialise l'interface de PC2 et vérifie qu'il obtient son adresse et son DNS de R1.

### Partie 3 : l'usurpation d'adresse

**Tâche 5.** Relève l'adresse globale de PC1. Sur ROGUE : supprime la préférence haute, coupe ses RA (`ipv6 nd ra suppress all`), désactive DAD (`ipv6 nd dad attempts 0`) et configure **l'adresse de PC1**. Depuis ROGUE, pingue R1 (`2001:db8:1:10::1`). Regarde le cache des voisins de R1 (`show ipv6 neighbors`) : qui reçoit maintenant le trafic destiné à PC1 ? Pourquoi a-t-il fallu désactiver DAD ?

**Tâche 6.** Sur SW1, crée la politique de suivi `SUIVI` (niveau *guard*) et la politique Source Guard `SOURCES`, et applique-les aux ports d'hôtes. Réinitialise PC1 et PC2, puis lis `show device-tracking database`. D'où viennent les entrées ?

**Tâche 7.** Recommence l'attaque de la tâche 5 (éteins et rallume l'interface de ROGUE). Que se passe-t-il ? Quels messages affiche SW1 ? Vérifie le cache des voisins de R1.

### Partie 4 : synthèse

**Tâche 8.** *(Papier)* Complète le tableau d'équivalence entre IPv4 et IPv6 : faux serveur DHCP, faux routeur, usurpation ARP ou ND, usurpation d'adresse source.

**Tâche 9.** *(Papier)* Pourquoi RA Guard peut-il être contourné par des RA cachés derrière des en-têtes d'extension ou fragmentés ? Quelle protection complémentaire existe ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **IPv6** ([fiche](../../docs/fiches/ipv6.md))
>   - `ipv6 unicast-routing` : sans lui, pas de RA envoyés, pas de routage, pas d'OSPFv3. Première chose à vérifier.
>   - SLAAC n'a lieu que si le drapeau **A** du préfixe est à 1 et le préfixe est un /64 : un /120 sur l'interface ne sera jamais autoconfiguré.
>   - Drapeaux M et O (`ipv6 nd managed-config-flag`, `other-config-flag`) : sans O, les hôtes SLAAC n'interrogent pas le DHCPv6 et n'ont pas de DNS.
>   - Une adresse IPv6 statique sur un hôte ou un routeur a besoin d'une route par défaut vers l'adresse **lien-local** du routeur, avec l'interface : `ipv6 route ::/0 e0/0 fe80::1`.
>   - ICMPv6 ne se filtre pas comme ICMPv4 : bloquer NS/NA/RA (types 133 à 136) casse la résolution de voisins ; une ACL IPv6 contient implicitement `permit icmp nd-na/nd-ns` **seulement** si on n'ajoute pas de `deny ipv6 any any` explicite.
>   - Les ACL IPv6 n'ont pas de masque inversé : `2001:db8::/32`, et `host` devient `/128`.
>   - La délégation de préfixe (PD) attribue un préfixe au routeur client, qui doit encore le **découper** sur ses LAN (`ipv6 address PREFIXE ::1:0:0:0:1/64`).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ipv6 routers` (PC1), après RA Guard | Seulement `FE80::1` |
| `show ipv6 dhcp interface Ethernet0/0` (PC2), après DHCPv6 Guard | Serveur `FE80::1`, DNS `2001:DB8:1:99::53` |
| `show ipv6 nd raguard policy HOTES` (SW1) | Rôle *host*, appliquée à `Et0/1` à `Et0/3` |
| `show device-tracking database` (SW1) | Adresses de PC1 et PC2, avec leur MAC, leur port et leur origine (ND, DHCPv6) |
| `show ipv6 neighbors` (R1), après l'attaque de la tâche 7 | L'adresse de PC1 reste associée à la MAC de PC1 |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ipv6 routers` (PC1), après RA Guard → Seulement `FE80::1`
> - [ ] `show ipv6 dhcp interface Ethernet0/0` (PC2), après DHCPv6 Guard → Serveur `FE80::1`, DNS `2001:DB8:1:99::53`
> - [ ] `show ipv6 nd raguard policy HOTES` (SW1) → Rôle *host*, appliquée à `Et0/1` à `Et0/3`
> - [ ] `show device-tracking database` (SW1) → Adresses de PC1 et PC2, avec leur MAC, leur port et leur origine (ND, DHCPv6)
> - [ ] `show ipv6 neighbors` (R1), après l'attaque de la tâche 7 → L'adresse de PC1 reste associée à la MAC de PC1
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Annonces de routeur (RA) et préférence de routeur · SLAAC · DHCPv6 avec état · RA Guard · DHCPv6 Guard · SISF (`device-tracking`) · table de liaisons · Source Guard IPv6 · détection des doublons (DAD).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : la préférence de routeur</summary>

Une RA peut porter une préférence (*Low*, *Medium*, *High*, RFC 4191). Un hôte qui reçoit plusieurs RA choisit en priorité le routeur de préférence la plus haute.
</details>

<details>
<summary>Tâche 5 : pourquoi R1 se trompe</summary>

Pour joindre R1, ROGUE envoie une sollicitation de voisin qui contient sa propre adresse MAC, avec l'adresse de PC1 en source. R1 met son cache à jour.
</details>

## Pour aller plus loin

- Durcis la politique `ROUTEUR` : n'accepter que les RA d'une adresse lien-local donnée et pour un préfixe donné (`match ipv6 access-list`, `match ra prefix-list`).
- Ajoute la protection contre l'épuisement du cache des voisins (*destination guard*) et limite le nombre d'adresses par port (`limit address-count`).
- Active les protections IPv4 du lab 1.11 sur le même switch et compare `show device-tracking database` (SISF suit aussi l'IPv4).

## Questions d'entretien

1. Pourquoi l'IPv6 sur un réseau « IPv4 seulement » est-il quand même un risque ?
2. Que fait RA Guard ? Où l'appliquer ?
3. Qu'est-ce que la table de liaisons, et qui l'utilise ?
4. Différence entre DHCPv6 Guard et DHCP Snooping ?
5. Qu'est-ce que DAD ? Pourquoi un attaquant le désactive-t-il ?
6. Quelles sont les limites de RA Guard ?

## Solution

[SOLUTION.md](SOLUTION.md) et la configuration de [SW1](configs/solution/SW1.cfg).
