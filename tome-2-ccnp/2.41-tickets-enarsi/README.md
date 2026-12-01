# Lab 2.41 · Tickets de dépannage ENARSI

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h |
| **Blueprint** | ENARSI : dépannage des protocoles de routage (OSPF, EIGRP, BGP), de la redistribution, des services (DHCP, NAT) et de la sécurité (ACL) |
| **Prérequis** | Labs 2.05 à 2.17, 2.18, 2.29 |
| **Technologies** | OSPF (zones *stub*, contiguïté, MTU), EIGRP (valeurs K), redistribution (métriques d'amorçage, `subnets`), BGP (eBGP, iBGP, source de mise à jour, filtres), relais DHCP, PAT, ACL étendues et masques génériques |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : OSPF (zones *stub*, contiguïté, MTU) · EIGRP (valeurs K) · redistribution (métriques d'amorçage, `subnets`) · BGP (eBGP, iBGP, source de mise à jour, filtres) · relais DHCP · PAT · ACL étendues et masques génériques
> - **Points du blueprint** : ENARSI : dépannage des protocoles de routage (OSPF, EIGRP, BGP), de la redistribution, des services (DHCP, NAT) et de la sécurité (ACL)
> - **Avant de commencer** : Labs 2.05 à 2.17, 2.18, 2.29
> - **Au programme** : 7 tests de validation
> - **Fiches de révision** : [OSPF](../../docs/fiches/ospf.md) · [EIGRP](../../docs/fiches/eigrp.md) · [Redistribution](../../docs/fiches/redistribution.md) · [BGP](../../docs/fiches/bgp.md) · [GRE et DMVPN](../../docs/fiches/dmvpn.md) · [QoS](../../docs/fiches/qos.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Tu es d'astreinte sur le réseau d'une filiale de NetCorp : un cœur OSPF, une agence en zone *stub* (A), une agence rachetée encore en EIGRP (B), et un accès Internet en BGP. Après une nuit de « petits changements » par trois personnes différentes, dix tickets sont ouverts. Plusieurs pannes se masquent les unes les autres : une correction en fait souvent apparaître une autre.

## Objectifs

- Appliquer une méthode de dépannage structurée (du bas vers le haut, en suivant le chemin, par comparaison).
- Isoler plusieurs pannes simultanées, et reconnaître celles qui en masquent d'autres.
- Corriger sans effet de bord, et vérifier chaque correction.
- Documenter chaque résolution dans une fiche réutilisable.

## Topologie

![Topologie du lab 2.41](topology.svg)

<!-- labgen:resources:start -->
**9 nœuds** : 1 × Routeur opérateur (IOL-XE), 5 × Routeur IOL-XE 17.15, 1 × Serveur simulé (IOL-XE), 2 × PC virtuel (VPCS)  
**RAM estimée** : ~4.1 Go · Fichier EVE : [`eve/Lab-2-41-Tickets-ENARSI.zip`](eve/Lab-2-41-Tickets-ENARSI.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **ISP** | Ethernet0/0 | `203.0.113.1/30` | R1 e0/0 |
| **ISP** | Loopback1 | `198.51.100.1/24` | Internet |
| **R1** | Ethernet0/0 | `203.0.113.2/30` | ISP e0/0 |
| **R1** | Ethernet0/1 | `10.0.12.1/30` | R2 e0/0 |
| **R1** | Ethernet0/2 | `10.0.13.1/30` | R3 e0/0 |
| **R1** | Loopback0 | `10.255.0.1/32` | OSPF, iBGP |
| **R2** | Ethernet0/0 | `10.0.12.2/30` | R1 e0/1 |
| **R2** | Ethernet0/1 | `10.0.23.1/30` | R3 e0/1 |
| **R2** | Ethernet0/2 | `10.2.30.254/24` | SRV e0/0 |
| **R2** | Loopback0 | `10.255.0.2/32` | OSPF, iBGP, serveur DHCP |
| **SRV** | Ethernet0/0 | `10.2.30.10/24` | R2 e0/2 |
| **R3** | Ethernet0/0 | `10.0.13.2/30` | R1 e0/2 |
| **R3** | Ethernet0/1 | `10.0.23.2/30` | R2 e0/1 |
| **R3** | Ethernet0/2 | `10.0.34.1/30` | R4 e0/0 |
| **R3** | Ethernet0/3 | `10.0.35.1/30` | R5 e0/0 |
| **R3** | Loopback0 | `10.255.0.3/32` | Zone 0 |
| **R4** | Ethernet0/0 | `10.0.34.2/30` | R3 e0/2 |
| **R4** | Ethernet0/1 | `10.4.10.254/24` | PC-A eth0 |
| **R4** | Loopback0 | `10.255.0.4/32` | Zone 1 |
| **R5** | Ethernet0/0 | `10.0.35.2/30` | R3 e0/3 |
| **R5** | Ethernet0/1 | `10.5.10.254/24` | PC-B eth0 |
| **R5** | Loopback0 | `10.255.0.5/32` | EIGRP |
| **PC-A** | eth0 | - | R4 e0/1 |
| **PC-B** | eth0 | `10.5.10.10/24` | R5 e0/1 |
<!-- labgen:addressing:end -->

## La référence (comment le réseau doit fonctionner)

| Élément | Fonctionnement attendu |
|---|---|
| OSPF | Zone 0 entre R1, R2 et R3 (tous voisins deux à deux) ; zone 1 *stub* entre R3 et R4 |
| EIGRP | AS 100 entre R3 et R5, valeurs K par défaut |
| Redistribution | Sur R3, dans les deux sens, tous les sous-réseaux ; métrique d'amorçage EIGRP 10000 100 255 1 1500 |
| BGP | R1 (AS 65001) en eBGP avec ISP (AS 65100), dont il accepte la route par défaut et `198.51.100.0/24` ; iBGP R1–R2 entre Loopback0 |
| Internet | R1 annonce la route par défaut dans OSPF ; PAT sur R1 pour **tous** les réseaux internes `10.0.0.0/8` |
| DHCP | R2 sert l'agence A (relais sur R4) |
| Intranet | SRV (`10.2.30.10`) ; le web est interdit **seulement** à l'agence A (`10.4.0.0/16`) pendant des travaux |

## Mise en place

1. Importe `eve/Lab-2-41-Tickets-ENARSI.zip` et démarre tous les nœuds.
2. ISP appartient à l'opérateur : ne le modifie pas.
3. Tu peux traiter les tickets dans l'ordre que tu veux. Pour chacun, remplis la fiche ci-dessous **avant** de passer au suivant.

| N° | Symptôme vérifié | Commande décisive | Cause | Correction | Vérification |
|---|---|---|---|---|---|
| 1 | | | | | |
| … | | | | | |

## Les tickets

**Ticket 1.** « Les utilisateurs de l'agence B n'ont accès à rien du tout depuis ce matin. »

**Ticket 2.** « Même une fois l'agence B reliée, le siège ne la voit toujours pas : le *ping* de R1 vers `10.5.10.10` échoue. »

**Ticket 3.** « L'agence B ne joint pas l'intranet ni Internet. »

**Ticket 4.** « Plus personne n'a Internet, siège compris. »

**Ticket 5.** « La supervision signale que la session BGP entre R1 et R2 est tombée. »

**Ticket 6.** « L'agence A est complètement coupée du reste du réseau. »

**Ticket 7.** « Les postes de l'agence A n'obtiennent plus d'adresse. »

**Ticket 8.** « Sur R2, la supervision signale un voisin OSPF bloqué depuis des heures. Pourtant tout semble passer. »

**Ticket 9.** « Les postes de l'agence B pinguent l'intranet, mais la page web ne s'ouvre pas. »

**Ticket 10.** « Internet fonctionne au siège, mais pas dans les agences. »

## Méthode et commandes utiles

| Domaine | Commandes |
|---|---|
| OSPF | `show ip ospf neighbor`, `show ip ospf interface brief`, `debug ip ospf adj`, `show ip ospf` (types de zones) |
| EIGRP | `show ip eigrp neighbors`, `show ip protocols`, journaux `%DUAL-5-NBRCHANGE` |
| Redistribution | `show ip route ospf`, `show ip route eigrp`, `show ip ospf database external`, `show ip eigrp topology` |
| BGP | `show ip bgp summary`, `show ip bgp neighbors <ip> \| include state\|Last reset`, `show ip bgp`, `show ip prefix-list` |
| Services | `show ip dhcp binding`, `show ip dhcp server statistics`, `show ip nat translations`, `show access-lists` |

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Méthode de dépannage** ([fiche](../../docs/fiches/depannage.md))
>   - Changer deux choses à la fois : si ça remarche, tu ne sais pas pourquoi ; si ça casse davantage, tu ne sais pas quoi défaire. Une action, une vérification, une note.
>   - Partir de l'hypothèse avant des faits : le ticket dit « le VPN est tombé », la panne est un câble ; commence par `show ip interface brief`, `show cdp neighbors`, `show logging` **avant** toute commande spécifique.
>   - Oublier le chemin de retour : un ping qui échoue se dépanne depuis les **deux** bouts (`traceroute` dans chaque sens) ; la moitié des « routes manquantes » manquent côté destination.
>   - Un `debug` sans `debug condition` ni ACL sur un routeur chargé peut le faire tomber : `terminal monitor`, `logging buffered debugging`, et `undebug all` prêt dans le presse-papiers.
>   - Croire la configuration plutôt que l'état : `show running-config` dit ce qu'on a voulu, `show … neighbor`, `show ip route`, `show interfaces` disent ce qui est. Dépanne l'état.
>   - Ne pas revenir en arrière après une tentative infructueuse : chaque modification de test doit être annulée si elle n'a rien changé, sinon la « solution » finale en contient trois inutiles (et une future panne).
<!-- labgen:pieges:end -->

## Vérifications finales

| Commande | Résultat attendu |
|---|---|
| `show ip ospf neighbor` (R3) | R1 et R2 `FULL`, R4 `FULL` |
| `show ip eigrp neighbors` (R3) | R5 |
| `ping 10.5.10.10 source Loopback0` (R1) | OK |
| `show ip bgp summary` (R1) | ISP (2 préfixes) et R2 établis |
| `ip dhcp` (PC-A) | Adresse en `10.4.10.x` |
| `ping 198.51.100.1` (PC-A, PC-B) | OK |
| `ping 10.2.30.10 -P 6 -p 80` (PC-B) | Réponse ; même test depuis PC-A : pas de réponse (interdiction voulue) |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip ospf neighbor` (R3) → R1 et R2 `FULL`, R4 `FULL`
> - [ ] `show ip eigrp neighbors` (R3) → R5
> - [ ] `ping 10.5.10.10 source Loopback0` (R1) → OK
> - [ ] `show ip bgp summary` (R1) → ISP (2 préfixes) et R2 établis
> - [ ] `ip dhcp` (PC-A) → Adresse en `10.4.10.x`
> - [ ] `ping 198.51.100.1` (PC-A, PC-B) → OK
> - [ ] `ping 10.2.30.10 -P 6 -p 80` (PC-B) → Réponse ; même test depuis PC-A : pas de réponse (interdiction voulue)
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : OSPF (zones *stub*, contiguïté, MTU) · EIGRP (valeurs K) · redistribution (métriques d'amorçage, `subnets`) · BGP (eBGP, iBGP, source de mise à jour, filtres) · relais DHCP · PAT · ACL étendues et masques génériques.
<!-- labgen:bilan:end -->

## Pour aller plus loin

- Écris le script de contrôle de santé (lab 2.37) qui aurait détecté chacune de ces pannes.
- Cherche les autres faiblesses de cette conception (redistribution mutuelle sans étiquettes, PAT sur un seul routeur) et propose une correction.

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations corrigées dans [`configs/solution/`](configs/solution/).
