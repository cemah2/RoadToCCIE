# Lab 1.24 · Examen blanc pratique CCNA : l'agence de Bordeaux

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée** | **3 h**, chronométrées |
| **Type** | Examen blanc noté sur 100 points |
| **Blueprint** | CCNA v2.0, tout le programme pratique |
| **Prérequis** | Tout le Tome 1 |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Parties du cahier des charges** : Commutation · Routage · Services · Sécurité · IPv6
> - **Points du blueprint** : CCNA v2.0, tout le programme pratique
> - **Avant de commencer** : Tout le Tome 1
> - **Au programme** : un cahier des charges en 5 parties, noté sur 100, 9 tests de validation
> - **Fiches de révision** : [OSPF](../../docs/fiches/ospf.md) · [EIGRP](../../docs/fiches/eigrp.md) · [Redistribution](../../docs/fiches/redistribution.md) · [BGP](../../docs/fiches/bgp.md) · [GRE et DMVPN](../../docs/fiches/dmvpn.md) · [QoS](../../docs/fiches/qos.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Les conditions de l'examen

- **Chronomètre** : 2 h 40 pour la configuration (parties A à E), 20 min pour les questions écrites (partie F). Lance le chronomètre à l'import du lab.
- **Sans notes**, sans les énoncés ni les solutions des labs précédents. L'aide de l'IOS (`?`) est autorisée.
- Une exigence ne rapporte des points que si elle est **vérifiable** et **entièrement** satisfaite.
- Note-toi avec le [barème de la solution](SOLUTION.md#barème) seulement à la fin.

Seuil indicatif : **80 points**. En dessous de 60, revois les labs des parties où tu as perdu le plus de points.

## Le contexte

NetCorp ouvre une agence à Bordeaux (site n° 3). Le matériel est câblé : chaque équipement n'a que son nom d'hôte. L'opérateur a configuré son côté du lien et délégué le préfixe IPv6 `2001:db8:3::/48`. Tu dois mettre l'agence en service.

## Topologie

![Topologie du lab 1.24](topology.svg)

<!-- labgen:resources:start -->
**6 nœuds** : 1 × Routeur opérateur (IOL-XE), 1 × Routeur IOL-XE 17.15, 1 × Switch L3 IOL-L2-XE 17.15, 1 × Switch IOL-L2-XE 17.15, 2 × PC virtuel (VPCS)  
**RAM estimée** : ~2.4 Go · Fichier EVE : [`eve/Lab-1-24-Examen-CCNA.zip`](eve/Lab-1-24-Examen-CCNA.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | IPv6 | Connecté à / rôle |
|---|---|---|---|---|
| **ISP** | Ethernet0/1 | `203.0.113.9/30` | `2001:db8:cafe:3::1/64` | BDX-RTR1 e0/1 |
| **ISP** | Loopback1 | `198.51.100.1/24` | `2001:db8:cafe::1/64` | Internet (www.example.lab) |
| **ISP** | Loopback2 | `198.51.100.53/32` | - | DNS de l'opérateur |
| **ISP** | Loopback3 | `198.51.100.123/32` | - | NTP de l'opérateur |
| **BDX-RTR1** | Ethernet0/0 | `10.3.0.1/30` | `2001:db8:3:f1::1/64` | BDX-CORE e0/0 |
| **BDX-RTR1** | Ethernet0/1 | `203.0.113.10/30` | `2001:db8:cafe:3::2/64` | ISP e0/1 |
| **BDX-RTR1** | Loopback0 | `10.3.255.1/32` | - | Router-ID, serveur DHCP et NTP |
| **BDX-CORE** | Ethernet0/0 | `10.3.0.2/30` | `2001:db8:3:f1::2/64` | BDX-RTR1 e0/0 |
| **BDX-CORE** | Ethernet0/1 | - | - | BDX-SW1 e0/1 |
| **BDX-CORE** | Ethernet0/2 | - | - | BDX-SW1 e0/2 |
| **BDX-CORE** | Loopback0 | `10.3.255.2/32` | - | Router-ID |
| **BDX-CORE** | Vlan10 | `10.3.10.254/24` | `2001:db8:3:10::254/64` | VLAN 10 VENTES |
| **BDX-CORE** | Vlan20 | `10.3.20.254/24` | - | VLAN 20 LOGISTIQUE |
| **BDX-CORE** | Vlan99 | `10.3.99.254/24` | - | VLAN 99 MGMT |
| **BDX-SW1** | Ethernet0/1 | - | - | BDX-CORE e0/1 |
| **BDX-SW1** | Ethernet0/2 | - | - | BDX-CORE e0/2 |
| **BDX-SW1** | Ethernet1/0 | - | - | PC1 eth0 |
| **BDX-SW1** | Ethernet1/1 | - | - | PC2 eth0 |
| **BDX-SW1** | Vlan99 | `10.3.99.11/24` | - | Management |
| **PC1** | eth0 | - | - | BDX-SW1 e1/0 |
| **PC2** | eth0 | - | - | BDX-SW1 e1/1 |
<!-- labgen:addressing:end -->

| VLAN | Nom | IPv4 | IPv6 | Passerelle |
|---|---|---|---|---|
| 10 | VENTES | 10.3.10.0/24 | 2001:db8:3:10::/64 | `.254` / `::254` |
| 20 | LOGISTIQUE | 10.3.20.0/24 | - | `.254` |
| 99 | MGMT | 10.3.99.0/24 | - | `.254` |
| 666 | PARKING | - | - | - |
| 999 | NATIF | - | - | - |

| Élément | Valeur |
|---|---|
| Lien BDX-RTR1 ↔ BDX-CORE | `10.3.0.0/30` et `2001:db8:3:f1::/64` (RTR `::1`, CORE `::2`) |
| Link-local | `FE80::1` sur BDX-RTR1, `FE80::2` sur BDX-CORE |
| Lien opérateur | `203.0.113.8/30` (RTR `.10`, ISP `.9`) et `2001:db8:cafe:3::/64` (RTR `::2`, ISP `::1`) |
| Services de l'opérateur | DNS `198.51.100.53`, NTP `198.51.100.123`, Internet `198.51.100.1` et `2001:db8:cafe::1` |
| Identifiants | Domaine `netcorp.lab`, utilisateur `admin` et *enable secret* : `Bdx!Exam2026` |

## Cahier des charges

### A. Commutation (20 points)

| N° | Exigence | Pts |
|---|---|---|
| A1 | VTP transparent. Les VLAN du plan existent sur les deux switchs, avec leurs noms. | 3 |
| A2 | Po1 en LACP (actif des deux côtés) sur `e0/1` et `e0/2`, en trunk 802.1Q statique, sans DTP, VLAN natif 999, VLAN 10, 20 et 99 seulement. | 6 |
| A3 | Ports des PC en accès statique, dans le bon VLAN, avec une description, PortFast et BPDU Guard. | 4 |
| A4 | Tous les ports inutilisés des deux switchs : VLAN 666, désactivés, description `INUTILISE`. | 3 |
| A5 | Rapid PVST+. BDX-CORE est racine des VLAN 10, 20 et 99 (priorité 4096). | 4 |

### B. Routage (25 points)

| N° | Exigence | Pts |
|---|---|---|
| B1 | BDX-CORE route entre les VLAN (SVI en `.254`) et a un lien routé vers BDX-RTR1. | 6 |
| B2 | OSPF processus 1, zone 0 entre BDX-RTR1 et BDX-CORE. Router-ID = Loopback0, loopbacks annoncées. Aucune adjacence ne doit pouvoir se former sur les VLAN. | 7 |
| B3 | Route par défaut de BDX-RTR1 vers l'opérateur, annoncée dans OSPF. | 4 |
| B4 | BDX-SW1 est administrable depuis les autres réseaux (SVI 99 en `.11`). | 3 |
| B5 | Si OSPF tombe, BDX-CORE garde une route par défaut vers BDX-RTR1 (qui n'est **pas** utilisée tant qu'OSPF fonctionne). | 5 |

### C. Services (20 points)

| N° | Exigence | Pts |
|---|---|---|
| C1 | BDX-RTR1 distribue les adresses des VLAN 10 et 20 (`.200` à `.254` exclues), avec la passerelle, le DNS de l'opérateur et le domaine. BDX-CORE relaie les requêtes vers l'adresse de BDX-RTR1 sur leur lien. | 7 |
| C2 | Les VLAN 10 et 20 accèdent à Internet par PAT sur l'adresse de `e0/1`. Le VLAN 99, non. | 6 |
| C3 | Chaîne NTP : opérateur → BDX-RTR1 → BDX-CORE (sur la Loopback0 de BDX-RTR1) → BDX-SW1 (sur sa passerelle). Fuseau CET/CEST partout, journaux horodatés à la milliseconde. | 4 |
| C4 | BDX-RTR1 résout les noms avec le DNS de l'opérateur. Les PC joignent `www.example.lab` par son nom. | 3 |

### D. Sécurité (15 points)

| N° | Exigence | Pts |
|---|---|---|
| D1 | *Enable secret* et utilisateur `admin` (niveau 15) en scrypt sur les trois équipements, mots de passe chiffrés dans la configuration, serveur HTTP désactivé, bannière. | 3 |
| D2 | Administration en SSH v2 uniquement, authentification locale, déconnexion après 10 min, accès limité aux VLAN 10 et 99 (ACL `MGMT-ACCESS`, refus journalisés). | 5 |
| D3 | Ports des PC : port-security, 2 adresses MAC au maximum, apprentissage *sticky*, mode `restrict`. | 3 |
| D4 | DHCP snooping sur BDX-SW1 pour les VLAN 10 et 20, Po1 de confiance. Les PC obtiennent toujours leur adresse. | 4 |

### E. IPv6 (10 points)

| N° | Exigence | Pts |
|---|---|---|
| E1 | Routage IPv6 activé sur BDX-RTR1 et BDX-CORE, adresses du plan, link-local manuelles. | 4 |
| E2 | PC1 obtient une adresse IPv6 par SLAAC dans `2001:db8:3:10::/64`. | 2 |
| E3 | Routage statique : route par défaut de BDX-CORE vers BDX-RTR1 (par l'adresse link-local), route par défaut de BDX-RTR1 vers l'opérateur, route de BDX-RTR1 vers le préfixe de l'agence. PC1 pingue `2001:db8:cafe::1`. | 4 |

### F. Questions écrites (10 points, 1 point par question)

1. Quelle est la différence entre une adresse IPv6 globale et une adresse link-local ? Pourquoi une route statique vers une link-local doit-elle préciser l'interface ?
2. Quelle distance administrative as-tu donnée à la route flottante de B5, et pourquoi cette valeur ?
3. Que se passe-t-il si un PC branché sur BDX-SW1 démarre un serveur DHCP ?
4. Quel est le rôle de LACP par rapport à un EtherChannel en mode `on` ?
5. Pourquoi le VLAN 99 ne doit-il pas sortir sur Internet ?
6. Donne les quatre adresses du NAT (inside local, inside global, outside local, outside global) pour un ping de PC1 vers `198.51.100.1`.
7. Quelle est la différence entre une ACL standard et une ACL étendue ? Laquelle as-tu utilisée en D2, et pourquoi ?
8. Que contient un message Syslog de niveau 5 ? Cite les niveaux 0 à 7.
9. Quelle commande prouve que BDX-CORE est racine du VLAN 20 ? Qu'y vois-tu ?
10. En quoi un réseau géré par un contrôleur diffère-t-il de la gestion traditionnelle ?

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

## Recette

À faire à la fin, et à noter dans ton barème.

| N° | Test | Résultat attendu |
|---|---|---|
| R1 | `ip dhcp` sur PC1 et PC2 | `10.3.10.x` et `10.3.20.x`, passerelle `.254`, DNS `198.51.100.53` |
| R2 | PC1 ↔ PC2 | Ping OK |
| R3 | PC1 et PC2 : `ping www.example.lab` | Résolution et ping OK |
| R4 | `ip auto` puis `ping 2001:db8:cafe::1` sur PC1 | OK |
| R5 | BDX-SW1 : `ping 198.51.100.1` | **Échec** (VLAN 99) |
| R6 | BDX-CORE : `show ip route 0.0.0.0` | Route OSPF (`O*E2`), pas la statique |
| R7 | BDX-SW1 : `show ntp status` | Synchronisé, strate 5 |
| R8 | `show etherchannel summary` sur les deux switchs | `Po1(SU)`, membres `(P)` |
| R9 | BDX-SW1 : `show ip dhcp snooping binding` | Les deux PC |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `ip dhcp` sur PC1 et PC2 → `10.3.10.x` et `10.3.20.x`, passerelle `.254`, DNS `198.51.100.53`
> - [ ] PC1 ↔ PC2 → Ping OK
> - [ ] PC1 et PC2 : `ping www.example.lab` → Résolution et ping OK
> - [ ] `ip auto` puis `ping 2001:db8:cafe::1` sur PC1 → OK
> - [ ] BDX-SW1 : `ping 198.51.100.1` → Échec (VLAN 99)
> - [ ] BDX-CORE : `show ip route 0.0.0.0` → Route OSPF (`O*E2`), pas la statique
> - [ ] BDX-SW1 : `show ntp status` → Synchronisé, strate 5
> - [ ] `show etherchannel summary` sur les deux switchs → `Po1(SU)`, membres `(P)`
> - [ ] BDX-SW1 : `show ip dhcp snooping binding` → Les deux PC
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
>
> **Récapitulatif** : note-toi sur 100 avec le barème du cahier des charges (Commutation · Routage · Services · Sécurité · IPv6) ; en dessous de 80, refais les parties faibles avant de passer à la suite.
<!-- labgen:bilan:end -->

## Solution

[SOLUTION.md](SOLUTION.md) : barème, corrigé des questions et configurations complètes de [BDX-RTR1](configs/solution/BDX-RTR1.cfg), [BDX-CORE](configs/solution/BDX-CORE.cfg) et [BDX-SW1](configs/solution/BDX-SW1.cfg).
