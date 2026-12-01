# Lab 1.23 · Tickets de dépannage CCNA

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 3 h |
| **Blueprint** | CCNA v2.0 : 2.4, 3.3, 4.3, 4.6, 1.7, 5.6 (dépannage transverse) |
| **Prérequis** | Labs 1.01 à 1.22, en particulier 1.07, 1.08, 1.09 et 1.22 |
| **Technologies** | DHCP et relais, routage inter-VLAN sur switch L3, OSPF, NAT/PAT, ACL, DNS, NTP, management des switchs, VLAN |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : DHCP et relais · routage inter-VLAN sur switch L3 · OSPF · NAT/PAT · ACL · DNS · NTP · management des switchs · VLAN
> - **Points du blueprint** : CCNA v2.0 : 2.4, 3.3, 4.3, 4.6, 1.7, 5.6 (dépannage transverse)
> - **Avant de commencer** : Labs 1.01 à 1.22, en particulier 1.07, 1.08, 1.09 et 1.22
> - **Au programme** : 7 tests de validation, 6 questions d'entretien
> - **Fiches de révision** : [OSPF](../../docs/fiches/ospf.md) · [EIGRP](../../docs/fiches/eigrp.md) · [Redistribution](../../docs/fiches/redistribution.md) · [BGP](../../docs/fiches/bgp.md) · [GRE et DMVPN](../../docs/fiches/dmvpn.md) · [QoS](../../docs/fiches/qos.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Tu prends ta première astreinte chez NetCorp. Le réseau du site a été modifié par plusieurs personnes ces derniers mois, sans documentation. Huit tickets sont ouverts. Comme en production, chaque ticket décrit un **symptôme vu par un utilisateur**, pas une panne : à toi de trouver la cause, de la corriger sans rien casser, et de documenter.

## Objectifs

- Appliquer une méthode de dépannage sur toutes les couches.
- Isoler une panne parmi plusieurs pannes simultanées.
- Vérifier qu'une correction résout le ticket **sans effet de bord**.
- Rédiger des fiches de résolution utilisables par un collègue.

## Topologie

![Topologie du lab 1.23](topology.svg)

<!-- labgen:resources:start -->
**8 nœuds** : 1 × Routeur opérateur (IOL-XE), 1 × Routeur IOL-XE 17.15, 1 × Switch L3 IOL-L2-XE 17.15, 1 × Serveur simulé (IOL-XE), 1 × Switch IOL-L2-XE 17.15, 3 × PC virtuel (VPCS)  
**RAM estimée** : ~3.0 Go · Fichier EVE : [`eve/Lab-1-23-Tickets-CCNA.zip`](eve/Lab-1-23-Tickets-CCNA.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **ISP** | Ethernet0/1 | `203.0.113.1/30` | R1 e0/1 |
| **ISP** | Loopback1 | `198.51.100.1/24` | Internet (www.example.lab) |
| **ISP** | Loopback2 | `198.51.100.53/32` | DNS de l'opérateur |
| **ISP** | Loopback3 | `198.51.100.123/32` | NTP de l'opérateur |
| **R1** | Ethernet0/0 | `10.1.0.1/30` | SW1 e0/0 |
| **R1** | Ethernet0/1 | `203.0.113.2/30` | ISP e0/1 |
| **R1** | Loopback0 | `10.1.255.1/32` | Loopback, NTP interne |
| **SW1** | Ethernet0/0 | `10.1.0.2/30` | R1 e0/0 |
| **SW1** | Ethernet0/1 | - | SW2 e0/1 |
| **SW1** | Ethernet1/0 | - | SRV1 e0/0 |
| **SW1** | Loopback0 | `10.1.255.2/32` | Loopback |
| **SW1** | Vlan10 | `10.1.10.254/24` | VLAN 10 COMPTA |
| **SW1** | Vlan20 | `10.1.20.254/24` | VLAN 20 RH |
| **SW1** | Vlan30 | `10.1.30.254/24` | VLAN 30 SERVEURS |
| **SW1** | Vlan99 | `10.1.99.254/24` | VLAN 99 MGMT |
| **SRV1** | Ethernet0/0 | `10.1.30.10/24` | SW1 e1/0 |
| **SW2** | Ethernet0/1 | - | SW1 e0/1 |
| **SW2** | Ethernet1/0 | - | PC1 eth0 |
| **SW2** | Ethernet1/1 | - | PC2 eth0 |
| **SW2** | Ethernet1/2 | - | PC3 eth0 |
| **SW2** | Vlan99 | `10.1.99.12/24` | Management |
| **PC1** | eth0 | - | SW2 e1/0 |
| **PC2** | eth0 | - | SW2 e1/1 |
| **PC3** | eth0 | - | SW2 e1/2 |
<!-- labgen:addressing:end -->

## Le réseau tel qu'il devrait fonctionner

- **SW1** route entre les VLAN 10 (COMPTA), 20 (RH), 30 (SERVEURS) et 99 (MGMT). Les passerelles sont en `.254`.
- **R1** distribue les adresses des VLAN 10 et 20 : SW1 relaie les requêtes vers `10.1.0.1`. Passerelle `.254`, DNS de l'opérateur.
- **OSPF** (zone 0) entre R1 et SW1 : R1 annonce la route par défaut. R1 joint le site par une route statique de résumé (`10.1.0.0/16`).
- **R1** fait du PAT pour les VLAN 10, 20 et 30 (pas le 99). L'ACL `FROM-INTERNET` ne laisse entrer que les réponses aux échanges initiés par le site.
- **NTP** : ISP → R1 → SW1 (`10.1.255.1`) → SW2 (`10.1.99.254`).
- **SW2** est administrable depuis le VLAN 10 (poste d'administration PC1).

## Mise en place

1. Importe `eve/Lab-1-23-Tickets-CCNA.zip` et démarre tous les nœuds.
2. Les PC demandent une adresse au démarrage : relance `ip dhcp` si besoin.
3. Traite les tickets dans l'ordre. Pour chacun, remplis une fiche (symptôme, hypothèses, diagnostic, cause, correction, vérification), comme au lab 1.22.

## Règles

- **Ne modifie pas l'ISP.**
- Corrige la cause, pas le symptôme : pas de route statique ou de règle « tout permis » pour contourner une panne.
- Une seule panne par ticket. Certaines ne deviennent visibles qu'une fois les précédentes corrigées.

## Les tickets

| N° | Signalé par | Symptôme |
|---|---|---|
| 1 | Comptabilité | « PC1 a une adresse, mais n'accède pas au serveur de fichiers SRV1 (`10.1.30.10`). » |
| 2 | RH | « PC2 n'obtient pas d'adresse : le poste reste sans réseau. » |
| 3 | Tous | « Plus aucun poste n'accède à Internet (`198.51.100.1`), alors que le serveur interne répond. » |
| 4 | Équipe système | « Les postes vont sur Internet, mais SRV1 n'arrive pas à télécharger ses mises à jour sur `198.51.100.1`. » |
| 5 | Tous | « Les sites sont joignables par leur adresse, mais pas par leur nom (`www.example.lab`). » |
| 6 | Supervision | « Les journaux de SW2 ont une heure fausse. » |
| 7 | Administrateur | « Depuis mon poste PC1, je ne joins pas SW2 (`10.1.99.12`), alors que SW1 le joint. » |
| 8 | Comptabilité | « PC3, à la comptabilité, a reçu une adresse en `10.1.20.x`, et n'accède pas aux dossiers partagés de son service. » |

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

| Vérification | Résultat attendu |
|---|---|
| `ip dhcp` puis `show ip` sur chaque PC | PC1 et PC3 en `10.1.10.x`, PC2 en `10.1.20.x`, passerelle `.254`, DNS `198.51.100.53` |
| Chaque PC : `ping 10.1.30.10`, `ping www.example.lab` | Succès |
| SRV1 : `ping 198.51.100.1` | Succès |
| SW1 : `show ip ospf neighbor` ; `show ip route 0.0.0.0` | R1 en `FULL` ; `O*E2 0.0.0.0/0 via 10.1.0.1` |
| SW2 : `show ntp status` | `Clock is synchronized, stratum 5, reference is 10.1.99.254` |
| PC1 : `ping 10.1.99.12` | Succès |
| SW2 : `ping 198.51.100.1` | **Échec** : le VLAN 99 ne sort pas sur Internet |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `ip dhcp` puis `show ip` sur chaque PC → PC1 et PC3 en `10.1.10.x`, PC2 en `10.1.20.x`, passerelle `.254`, DNS `198.51.100.53`
> - [ ] Chaque PC : `ping 10.1.30.10`, `ping www.example.lab` → Succès
> - [ ] SRV1 : `ping 198.51.100.1` → Succès
> - [ ] SW1 : `show ip ospf neighbor` ; `show ip route 0.0.0.0` → R1 en `FULL` ; `O*E2 0.0.0.0/0 via 10.1.0.1`
> - [ ] SW2 : `show ntp status` → `Clock is synchronized, stratum 5, reference is 10.1.99.254`
> - [ ] PC1 : `ping 10.1.99.12` → Succès
> - [ ] SW2 : `ping 198.51.100.1` → Échec : le VLAN 99 ne sort pas sur Internet
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : DHCP et relais · routage inter-VLAN sur switch L3 · OSPF · NAT/PAT · ACL · DNS · NTP · management des switchs · VLAN.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Ticket 1</summary>

Que donne `show ip` sur PC1 ? Compare chaque paramètre reçu avec ce qui est attendu.
</details>

<details>
<summary>Ticket 2</summary>

Un client DHCP envoie une diffusion. Qui la transmet au serveur, qui est dans un autre réseau ? Compare les SVI 10 et 20 de SW1.
</details>

<details>
<summary>Ticket 3</summary>

SW1 a-t-il une route par défaut ? D'où devrait-elle venir ? `show ip ospf neighbor`, puis `show ip ospf interface Ethernet0/0` des deux côtés.
</details>

<details>
<summary>Ticket 4</summary>

`show ip nat translations` pendant un ping de SRV1. Puis : quelles sources sont autorisées à être traduites ?
</details>

<details>
<summary>Ticket 5</summary>

Une requête DNS part, mais la réponse revient-elle ? Regarde les compteurs et les journaux de l'ACL d'entrée de R1.
</details>

<details>
<summary>Ticket 7</summary>

Le ping de PC1 arrive bien sur SW2. Comment SW2 sait-il où renvoyer la réponse vers un autre réseau ?
</details>

## Pour aller plus loin

- Chronomètre-toi : en entretien technique, on te demandera souvent de résoudre un ticket en direct en expliquant ta démarche à voix haute.
- Rédige pour l'équipe une **checklist de premier niveau** : les cinq commandes à passer avant d'escalader un ticket « pas de réseau ».
- Les tickets du lab 2.41 (ENARSI) suivent le même principe, avec OSPF multizone, BGP, redistribution et VPN.

## Questions d'entretien

1. Un utilisateur a une adresse en `169.254.x.x`. Qu'en déduisez-vous ?
2. Les sites répondent par leur adresse IP, mais pas par leur nom. Quelles sont les causes possibles ?
3. Deux routeurs OSPF ne deviennent pas voisins. Quels paramètres doivent être identiques ?
4. Pourquoi un switch de niveau 2 a-t-il besoin d'une passerelle par défaut ?
5. Comment vérifier qu'une règle de NAT est utilisée ?
6. Comment prouvez-vous qu'un ticket est résolu ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations corrigées de [R1](configs/solution/R1.cfg), [SW1](configs/solution/SW1.cfg) et [SW2](configs/solution/SW2.cfg).
