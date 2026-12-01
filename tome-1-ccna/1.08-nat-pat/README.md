# Lab 1.08 · NAT statique, NAT dynamique et PAT

| | |
|---|---|
| **Niveau** | ★★☆☆☆ |
| **Durée estimée** | 1 h 30 |
| **Blueprint** | CCNA v2.0 : 4.3 (NAT/PAT sur IOS XE) |
| **Prérequis** | Lab 1.05 |
| **Technologies** | Adresses privées (RFC 1918), inside/outside, NAT statique, NAT dynamique avec pool, PAT (*overload*), redirection de port (NAT statique de port), table de traductions, dépannage NAT |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Adresses privées (RFC 1918) · inside/outside · NAT statique · NAT dynamique avec pool · PAT (*overload*) · redirection de port (NAT statique de port) · table de traductions · dépannage NAT
> - **Points du blueprint** : CCNA v2.0 : 4.3 (NAT/PAT sur IOS XE)
> - **Avant de commencer** : Lab 1.05
> - **Au programme** : 9 tâches, 6 tests de validation, 5 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 30 min · P2 ≈ 20 min · P3 ≈ 10 min · P4 ≈ 10 min · P5 ≈ 20 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [NAT / PAT](../../docs/fiches/nat.md) · [Méthode de dépannage](../../docs/fiches/depannage.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

L'opérateur a attribué à NetCorp le bloc public `203.0.113.0/29` : six adresses utilisables, dont `.1` pour son propre routeur et `.2` pour l'interface de R1. Le LAN interne et la DMZ utilisent des adresses privées. Tu dois rendre le serveur web de la DMZ joignable depuis Internet et donner l'accès Internet aux postes, d'abord avec un pool d'adresses, puis avec du PAT. Pour finir, l'opérateur reprend une partie du bloc : tu devras tout faire tenir sur une seule adresse publique.

## Objectifs

- Comprendre pourquoi les adresses privées ne sont pas routables sur Internet.
- Configurer les interfaces *inside* et *outside*.
- Mettre en place une NAT statique, une NAT dynamique avec pool et du PAT.
- Publier un service par redirection de port.
- Lire et interpréter `show ip nat translations` et `show ip nat statistics`.
- Diagnostiquer les erreurs classiques de NAT.

## Topologie

![Topologie du lab 1.08](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 1 × Routeur IOL-XE 17.15, 1 × Switch IOL-L2-XE 17.15, 1 × Serveur simulé (IOL-XE), 1 × Routeur opérateur (IOL-XE), 3 × PC virtuel (VPCS)  
**RAM estimée** : ~2.4 Go · Fichier EVE : [`eve/Lab-1-08-NAT-PAT.zip`](eve/Lab-1-08-NAT-PAT.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **R1** | Ethernet0/0 | `192.168.1.254/24` | SW1 e0/0 |
| **R1** | Ethernet0/1 | `203.0.113.2/29` | ISP e0/1 |
| **R1** | Ethernet0/2 | `172.16.100.254/24` | SRV1 e0/0 |
| **SW1** | Ethernet0/0 | - | R1 e0/0 |
| **SW1** | Ethernet1/0 | - | PC1 eth0 |
| **SW1** | Ethernet1/1 | - | PC2 eth0 |
| **SW1** | Ethernet1/2 | - | PC3 eth0 |
| **SW1** | Vlan1 | `192.168.1.253/24` | Management (4ᵉ hôte interne) |
| **SRV1** | Ethernet0/0 | `172.16.100.10/24` | R1 e0/2 |
| **ISP** | Ethernet0/1 | `203.0.113.1/29` | R1 e0/1 |
| **ISP** | Loopback1 | `198.51.100.1/24` | Simule Internet (serveur web) |
| **PC1** | eth0 | - | SW1 e1/0 |
| **PC2** | eth0 | - | SW1 e1/1 |
| **PC3** | eth0 | - | SW1 e1/2 |
<!-- labgen:addressing:end -->

| Adresse publique | Usage |
|---|---|
| 203.0.113.1 | Routeur de l'opérateur |
| 203.0.113.2 | R1, interface e0/1 |
| 203.0.113.3 à .5 | Pool de NAT dynamique (parties 2 et 3) |
| 203.0.113.6 | NAT statique du serveur SRV1 (parties 1 à 3) |

## Mise en place

1. Importe `eve/Lab-1-08-NAT-PAT.zip` et démarre tous les nœuds.
2. Tout est adressé. R1 a une route par défaut vers l'ISP. SRV1 est un routeur IOL qui joue le rôle de serveur web (`ip http server`).
3. L'ISP ne connaît que son bloc 203.0.113.0/29 et son « Internet » (198.51.100.0/24). Ne le modifie pas.

## Règles

- Aucune modification sur l'ISP ni sur SRV1.
- Les ACL de NAT sont des ACL standard **nommées**.

## Tâches

### Partie 1 : constat et NAT statique

**Tâche 1.** Depuis PC1, pingue `198.51.100.1`. Le ping échoue : où le paquet se perd-il exactement ? Vérifie-le avec `debug ip icmp` sur l'ISP (ou en regardant sa table de routage).

**Tâche 2.** Sur R1, déclare les interfaces *inside* (LAN et DMZ) et *outside* (lien opérateur).

**Tâche 3.** Crée une NAT statique entre SRV1 (`172.16.100.10`) et `203.0.113.6`. Depuis l'ISP, vérifie que :
- `ping 203.0.113.6` répond ;
- `telnet 203.0.113.6 80` affiche `Open` (tape `GET / HTTP/1.0` puis deux fois Entrée pour voir la réponse du serveur).

### Partie 2 : NAT dynamique avec pool

**Tâche 4.** Crée un pool `POOL-INTERNET` de `203.0.113.3` à `203.0.113.5` et une NAT dynamique pour le LAN interne (`192.168.1.0/24`).

**Tâche 5.** Fais pinguer `198.51.100.1` par PC1, PC2 et PC3, puis par SW1 (le quatrième hôte). Que se passe-t-il pour SW1 ? Quelles lignes de `show ip nat statistics` le montrent ? Libère les traductions avec `clear ip nat translation *` et vérifie que SW1 peut alors sortir.

### Partie 3 : PAT

**Tâche 6.** Remplace la NAT dynamique par du PAT sur le même pool (`overload`). Refais le test avec les quatre hôtes. Que contient la table de traductions ? Comment les flux sont-ils distingués ?

### Partie 4 : une seule adresse publique

**Tâche 7.** L'opérateur reprend les adresses `.3` à `.6`. Supprime le pool et la NAT statique de SRV1, puis configure :
- du PAT sur **l'adresse de l'interface e0/1** pour le LAN interne **et** pour la DMZ ;
- une redirection : `203.0.113.2:8080` vers `172.16.100.10:80`.

Depuis l'ISP, `telnet 203.0.113.2 8080` doit atteindre le serveur web, et tous les hôtes internes doivent pouvoir sortir.

### Partie 5 : dépannage

**Tâche 8.** Sur R1, inverse par erreur les rôles de e0/0 (`ip nat outside` au lieu de `inside`). Quel est le symptôme ? Que montre `debug ip nat` ? Rétablis.

**Tâche 9.** Sauvegarde la configuration de R1.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **NAT / PAT** ([fiche](../../docs/fiches/nat.md))
>   - Sans `ip nat inside` **et** `ip nat outside` sur les bonnes interfaces, la règle existe mais rien n'est traduit : `show ip nat statistics` montre les interfaces.
>   - L'ACL du NAT décrit le trafic à traduire : avec `permit ip any any`, le trafic entre LAN internes passe aussi par le NAT ; exclure les réseaux internes (`deny`) avant le `permit`.
>   - `ip nat inside source list 1 interface e0/0 overload` : sans `overload`, un seul hôte à la fois sort (NAT dynamique un pour un sur une adresse).
>   - Une traduction en cours bloque la suppression de la règle (`%Dynamic mapping in use`) : `clear ip nat translation *` d'abord.
>   - Le NAT statique de port (`ip nat inside source static tcp 10.1.1.10 80 203.0.113.5 80`) n'ouvre pas le trafic si une ACL entrante sur l'interface *outside* le bloque : l'ACL est évaluée **avant** la traduction en entrée (adresse publique) et **après** en sortie (adresse privée).
>   - En NAT dans une VRF, la règle doit porter `vrf NOM` (et `match-in-vrf` si l'extérieur est dans la même VRF) : une règle sans VRF ne voit pas les paquets de la VRF.
> - **Méthode de dépannage** ([fiche](../../docs/fiches/depannage.md))
>   - Changer deux choses à la fois : si ça remarche, tu ne sais pas pourquoi ; si ça casse davantage, tu ne sais pas quoi défaire. Une action, une vérification, une note.
>   - Partir de l'hypothèse avant des faits : le ticket dit « le VPN est tombé », la panne est un câble ; commence par `show ip interface brief`, `show cdp neighbors`, `show logging` **avant** toute commande spécifique.
>   - Oublier le chemin de retour : un ping qui échoue se dépanne depuis les **deux** bouts (`traceroute` dans chaque sens) ; la moitié des « routes manquantes » manquent côté destination.
>   - Un `debug` sans `debug condition` ni ACL sur un routeur chargé peut le faire tomber : `terminal monitor`, `logging buffered debugging`, et `undebug all` prêt dans le presse-papiers.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| Partie 1 : `show ip nat translations` | `--- 203.0.113.6 172.16.100.10 --- ---` (entrée statique permanente) |
| Partie 2 : `show ip nat statistics` | Pool à 3 adresses, `allocated 3 (100%)`, `misses` qui augmente avec SW1 |
| Partie 3 : `show ip nat translations` | Des entrées `icmp 203.0.113.3:<id> 192.168.1.x:<id> …` : une même adresse publique, des identifiants différents |
| Partie 4 : `show ip nat translations` | `tcp 203.0.113.2:8080 172.16.100.10:80 --- ---` et des entrées PAT en 203.0.113.2 |
| Partie 4 : depuis l'ISP, `telnet 203.0.113.2 8080` | `Open`, puis réponse HTTP du serveur |
| Partie 4 : `ping 198.51.100.1` depuis PC1, PC2, PC3, SW1 et SRV1 | Succès |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] Partie 1 : `show ip nat translations` → `--- 203.0.113.6 172.16.100.10 --- ---` (entrée statique permanente)
> - [ ] Partie 2 : `show ip nat statistics` → Pool à 3 adresses, `allocated 3 (100%)`, `misses` qui augmente avec SW1
> - [ ] Partie 3 : `show ip nat translations` → Des entrées `icmp 203.0.113.3:<id> 192.168.1.x:<id> …` : une même adresse publique, des identifiants différents
> - [ ] Partie 4 : `show ip nat translations` → `tcp 203.0.113.2:8080 172.16.100.10:80 --- ---` et des entrées PAT en 203.0.113.2
> - [ ] Partie 4 : depuis l'ISP, `telnet 203.0.113.2 8080` → `Open`, puis réponse HTTP du serveur
> - [ ] Partie 4 : `ping 198.51.100.1` depuis PC1, PC2, PC3, SW1 et SRV1 → Succès
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 5 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Adresses privées (RFC 1918) · inside/outside · NAT statique · NAT dynamique avec pool · PAT (*overload*) · redirection de port (NAT statique de port) · table de traductions · dépannage NAT.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : où va la réponse ?</summary>

La requête arrive bien sur l'ISP, avec l'adresse source 192.168.1.1. Pour répondre, l'ISP cherche une route vers 192.168.1.1. Les blocs RFC 1918 ne sont routés par aucun opérateur.
</details>

<details>
<summary>Tâche 3 : les quatre notions d'adresse</summary>

*Inside local* : l'adresse réelle de l'hôte interne (172.16.100.10). *Inside global* : l'adresse qui le représente à l'extérieur (203.0.113.6). *Outside local* et *outside global* : l'adresse de l'hôte externe vu de l'intérieur et de l'extérieur, identiques ici.
</details>

<details>
<summary>Tâche 7 : syntaxe de la redirection de port</summary>

`ip nat inside source static tcp <inside-local> <port> interface Ethernet0/1 <port-public>`
</details>

## Pour aller plus loin

- NAT en *hairpin* : un poste interne peut-il joindre le serveur via `203.0.113.2:8080` ? Pourquoi non par défaut ?
- Change le délai d'expiration des traductions ICMP et TCP (`ip nat translation timeout`, `tcp-timeout`).
- Le Tome 2 aborde NAT64, la NAT avec VRF et la NVI (`ip nat enable`).

## Questions d'entretien

1. Quelle est la différence entre NAT statique, NAT dynamique et PAT ?
2. Définissez *inside local* et *inside global*.
3. Comment le PAT distingue-t-il deux postes qui utilisent la même adresse publique ?
4. Pourquoi la NAT casse-t-elle certains protocoles (FTP actif, SIP, IPsec sans NAT-T) ?
5. La NAT est-elle un mécanisme de sécurité ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/R1.cfg`](configs/solution/R1.cfg) (état final, fin de partie 4).
