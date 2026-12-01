# Lab 2.29 · Protéger l'infrastructure : ACL avancées, uRPF et CoPP

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 3 h 30 |
| **Blueprint** | ENCOR v1.2 5.2.a (ACL), 5.2.b (CoPP) ; sécurité d'infrastructure d'ENARSI (ACL temporelles, filtres IPv6, uRPF, CoPP) |
| **Prérequis** | Lab 1.09 (ACL), lab 1.08 (NAT) |
| **Technologies** | ACL étendues nommées, `object-group network` et `service`, numéros de séquence et `resequence`, `time-range`, mot-clé `established` et ses limites, filtres IPv6 (`ipv6 traffic-filter`) et découverte des voisins, uRPF strict et souple, `allow-default`, CoPP (`control-plane`, classes, *policers*) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : ACL étendues nommées · `object-group network` et `service` · numéros de séquence et `resequence` · `time-range` · mot-clé `established` et ses limites · filtres IPv6 (`ipv6 traffic-filter`) et découverte des voisins · uRPF strict et souple · `allow-default` · CoPP (`control-plane`, classes, *policers*)
> - **Points du blueprint** : ENCOR v1.2 5.2.a (ACL), 5.2.b (CoPP) ; sécurité d'infrastructure d'ENARSI (ACL temporelles, filtres IPv6, uRPF, CoPP)
> - **Avant de commencer** : Lab 1.09 (ACL), lab 1.08 (NAT)
> - **Au programme** : 11 tâches, 8 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 35 · P2 ≈ 55 min · P3 ≈ 55 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [ACL](../../docs/fiches/acl.md) · [IPv6](../../docs/fiches/ipv6.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le routeur de bordure de NetCorp (R1) relie le réseau interne, une DMZ avec un serveur web public (SRV) et Internet. Pour l'instant, il laisse tout passer. Un prestataire (ATT, sur Internet) doit pouvoir faire la maintenance du serveur, mais seulement en journée. Et l'équipe veut se protéger de l'usurpation d'adresses, dans les deux sens, et des attaques qui visent le routeur lui-même.

## Objectifs

- Écrire une politique de filtrage lisible et maintenable (groupes d'objets, remarques, séquences).
- Limiter un accès dans le temps.
- Filtrer IPv6 sans casser la découverte des voisins.
- Bloquer l'usurpation d'adresses avec uRPF, et savoir quel mode choisir.
- Protéger le plan de contrôle du routeur avec CoPP.

## Topologie

![Topologie du lab 2.29](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 3 × Serveur simulé (IOL-XE), 1 × Routeur opérateur (IOL-XE), 2 × Routeur IOL-XE 17.15, 1 × PC virtuel (VPCS)  
**RAM estimée** : ~3.5 Go · Fichier EVE : [`eve/Lab-2-29-ACL-uRPF-CoPP.zip`](eve/Lab-2-29-ACL-uRPF-CoPP.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | IPv6 | Connecté à / rôle |
|---|---|---|---|---|
| **ATT** | Ethernet0/0 | `198.51.100.66/24` | `2001:db8:ffff:2::66/64` | ISP e0/1 |
| **ATT** | Loopback1 | `10.1.10.99/32` | - | Adresse usurpée (LAN de NetCorp) |
| **ISP** | Ethernet0/0 | `203.0.113.1/30` | `2001:db8:ffff:1::1/64` | R1 e0/0 |
| **ISP** | Ethernet0/1 | `198.51.100.1/24` | `2001:db8:ffff:2::1/64` | ATT e0/0 |
| **ISP** | Loopback0 | `8.8.8.8/32` | `2001:db8:8888::8/128` | Serveur Internet |
| **R1** | Ethernet0/0 | `203.0.113.2/30` | `2001:db8:ffff:1::2/64` | ISP e0/0 |
| **R1** | Ethernet0/1 | `192.0.2.1/24` | `2001:db8:1:20::1/64` | SRV e0/0 |
| **R1** | Ethernet0/2 | `10.0.12.1/24` | - | R2 e0/0 |
| **R1** | Loopback0 | `10.255.0.1/32` | - | Administration |
| **SRV** | Ethernet0/0 | `192.0.2.10/24` | `2001:db8:1:20::10/64` | R1 e0/1 |
| **R2** | Ethernet0/0 | `10.0.12.2/24` | - | R1 e0/2 |
| **R2** | Ethernet0/1 | `10.1.10.254/24` | - | LAN (réseau) |
| **R2** | Loopback0 | `10.255.0.2/32` | - | Router-ID |
| **ADM** | Ethernet0/0 | `10.1.10.10/24` | - | LAN (réseau) |
| **ADM** | Loopback1 | `172.31.0.1/32` | - | Adresse usurpée (inexistante) |
| **PC1** | eth0 | `10.1.10.11/24` | - | LAN (réseau) |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| DMZ en IPv6 | `2001:db8:1:20::/64` (R1 `::1`, SRV `::10`) |
| Lien R1–ISP en IPv6 | `2001:db8:ffff:1::/64` (ISP `::1`, R1 `::2`) ; ATT : `2001:db8:ffff:2::66` |
| PAT | Le LAN sort sur l'adresse de `Ethernet0/0` de R1 (`203.0.113.2`) |

## Mise en place

1. Importe `eve/Lab-2-29-ACL-uRPF-CoPP.zip` et démarre tous les nœuds.
2. Sur R1 et SRV, génère la clé SSH : `crypto key generate rsa general-keys modulus 2048`.
3. Vérifie : ADM et PC1 pinguent `8.8.8.8` ; ATT ouvre `telnet 192.0.2.10 80` ; ATT pingue `2001:db8:1:20::10`.

## Règles

### Politique de filtrage en entrée depuis Internet (R1, `Ethernet0/0`)

| Ordre | Règle |
|---|---|
| 1 | Refuser et journaliser les sources impossibles : RFC 1918, bouclage, multicast et classe E, et notre propre préfixe `192.0.2.0/24` |
| 2 | Autoriser HTTP et HTTPS vers les serveurs publics de la DMZ (groupes d'objets `SRV-DMZ` et `SVC-WEB`), et le *ping* vers eux |
| 3 | Autoriser SSH vers les serveurs de la DMZ depuis le prestataire `198.51.100.66`, du lundi au vendredi de 8 h à 18 h (`HEURES-OUVREES`) |
| 4 | Autoriser les retours du trafic sortant des postes (TCP établi, réponses DNS, réponses aux *pings*) |
| 5 | Autoriser les messages ICMP indispensables : *unreachable*, *time-exceeded*, *packet-too-big* |
| 6 | Refuser et journaliser tout le reste |

En IPv6 : seulement HTTP, HTTPS et le *ping* vers `2001:db8:1:20::10`, tout le reste refusé et journalisé.

### Plan de contrôle de R1 (CoPP)

| Classe | Trafic vers R1 | Débit |
|---|---|---|
| `COPP-ROUTAGE` | OSPF | 256 kbit/s, jamais détruit |
| `COPP-GESTION` | SSH et SNMP depuis le LAN, NTP | 128 kbit/s |
| `COPP-ICMP` | ICMP | 32 kbit/s |
| `class-default` | Tout le reste | 64 kbit/s |

## Tâches

### Partie 1 : ACL avancées

**Tâche 1.** Sur R1, crée les groupes d'objets `SRV-DMZ` (le serveur `192.0.2.10`) et `SVC-WEB` (TCP 80 et 443), le `time-range` `HEURES-OUVREES`, puis l'ACL `ACL-INTERNET-IN` qui applique la politique (avec des remarques). Applique-la en entrée sur `Ethernet0/0`. Teste depuis ATT : `telnet 192.0.2.10 80`, `telnet 192.0.2.10 23`, `ping 192.0.2.10 source Loopback1`. Teste depuis ADM : `telnet 8.8.8.8 80` et `ping 8.8.8.8`. Lis les compteurs et les journaux.

**Tâche 2.** *(Papier)* Pourquoi le mot-clé `established` ne rend-il pas l'ACL « à états » ? Pourquoi la règle `permit udp any eq domain host 203.0.113.2` est-elle dangereuse ? Quel équipement résout ces problèmes ?

**Tâche 3.** Teste l'accès du prestataire : règle l'horloge de R1 sur lundi 30 novembre 2026 à 10 h (`clock set`), puis à 20 h. Depuis ATT, essaie `ssh -l admin 192.0.2.10` à chaque fois. Que montrent `show time-range` et `show access-lists ACL-INTERNET-IN` ? Pourquoi faut-il NTP en production ?

**Tâche 4.** Le CERT signale l'adresse `198.51.100.200`, à bloquer immédiatement **avant toute autre règle**, sans réécrire l'ACL. Puis renumérote l'ACL de 10 en 10.

**Tâche 5.** Crée `ACL-INTERNET-IN-V6` avec seulement trois règles d'autorisation et une règle finale `deny ipv6 any any log`. Applique-la en entrée sur `Ethernet0/0`. Depuis ATT, pingue `2001:db8:1:20::10` : ça fonctionne. Vide maintenant le cache des voisins IPv6 de R1 et d'ISP (`clear ipv6 neighbors`), et recommence. Diagnostique et corrige. Quelle autre autorisation ICMPv6 est indispensable ?

### Partie 2 : uRPF

**Tâche 6.** Sur ISP, active `debug ip icmp`. Depuis ADM, envoie un *ping* avec une source usurpée : `ping 8.8.8.8 source Loopback1` (`172.31.0.1`, une adresse qui n'existe pas chez NetCorp). Le paquet sort-il de chez NetCorp ? Active uRPF **strict** sur l'interface LAN de R2, recommence, et lis les compteurs de pertes uRPF.

**Tâche 7.** Sur `Ethernet0/0` de R1, active uRPF **souple** (`reachable-via any`). Depuis ADM, pingue `8.8.8.8`. Que se passe-t-il, et pourquoi ? Choisis le bon mode pour un routeur raccordé à un seul opérateur, avec seulement une route par défaut, et vérifie.

**Tâche 8.** *(Papier)* Pourquoi uRPF strict poserait-il problème sur les routeurs Internet de NetCorp au lab NC.04 (deux opérateurs) ? Quand utiliser le mode souple ? Qu'apporte uRPF par rapport à l'ACL anti-usurpation de la tâche 1 ?

### Partie 3 : CoPP

**Tâche 9.** Depuis R2, envoie un flot de *pings* vers R1 : `ping 10.255.0.1 size 1000 repeat 100000 timeout 0`. Pendant ce temps, observe sur R1 `show processes cpu sorted | include CPU`. Arrête.

**Tâche 10.** Crée les ACL et les classes de la politique CoPP, la politique `COPP`, et applique-la au plan de contrôle. Relance le flot depuis R2 et, pendant ce temps : connecte-toi en SSH à R1 depuis ADM, vérifie que le voisin OSPF reste établi, et lis `show policy-map control-plane`.

**Tâche 11.** *(Papier)*

1. Pourquoi `exceed-action transmit` dans la classe du routage ?
2. Que signifie une ligne `deny` dans une ACL utilisée par une classe CoPP ?
3. Pourquoi un *policer* en bit/s protège-t-il mal contre un flot de petits paquets ?
4. Qu'est-ce que le CPPr (`control-plane host`) et la MPP (`management-interface`) ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **ACL** ([fiche](../../docs/fiches/acl.md))
>   - Le `deny ip any any` implicite bloque aussi les protocoles de routage et le management : commence toute ACL d'interface par ce qu'il **faut** laisser passer (OSPF, HSRP, SSH depuis l'admin).
>   - Une ACL étendue se place près de la **source**, une standard près de la destination ; une ACL `in` ne filtre pas le trafic émis par le routeur lui-même.
>   - Ordre des lignes : la première correspondance gagne ; `show access-lists` affiche les compteurs par ligne, c'est le meilleur outil de dépannage. Ajouter une ligne sans numéro de séquence la met **à la fin**.
>   - Le masque inversé : `0.0.0.255` = /24 ; `host 10.1.1.1` = `10.1.1.1 0.0.0.0` ; un masque discontinu est légal mais à proscrire.
>   - Pour le trafic de retour TCP, il faut `established` (ou une ACL réflexive / un pare-feu à états) : sinon la session sort mais la réponse est bloquée.
>   - `ip verify unicast source reachable-via rx` (uRPF strict) casse le routage asymétrique : sur un double raccordement, utilise le mode `any` (loose).
>   - CoPP : une classe sans `police` dans la `policy-map` laisse tout passer ; et il faut tester la politique en mode *transmit* (statistiques seules) avant de bloquer réellement, sous peine de perdre SSH.
> - **IPv6** ([fiche](../../docs/fiches/ipv6.md))
>   - `ipv6 unicast-routing` : sans lui, pas de RA envoyés, pas de routage, pas d'OSPFv3. Première chose à vérifier.
>   - SLAAC n'a lieu que si le drapeau **A** du préfixe est à 1 et le préfixe est un /64 : un /120 sur l'interface ne sera jamais autoconfiguré.
>   - Drapeaux M et O (`ipv6 nd managed-config-flag`, `other-config-flag`) : sans O, les hôtes SLAAC n'interrogent pas le DHCPv6 et n'ont pas de DNS.
>   - Une adresse IPv6 statique sur un hôte ou un routeur a besoin d'une route par défaut vers l'adresse **lien-local** du routeur, avec l'interface : `ipv6 route ::/0 e0/0 fe80::1`.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `telnet 192.0.2.10 80` (ATT) | `Open` |
| `telnet 192.0.2.10 23` (ATT) | `Connection timed out` |
| `show access-lists ACL-INTERNET-IN` (R1) | Compteurs sur l'anti-usurpation, le web, les retours |
| `show time-range` (R1), à 10 h puis 20 h | `(active)` puis `(inactive)` |
| `ping 2001:db8:1:20::10` (ATT), après `clear ipv6 neighbors` | Fonctionne avec l'ACL corrigée |
| `show ip interface Ethernet0/1 \| include verif` (R2) | `IP verify source reachable-via RX`, pertes uRPF |
| `ping 8.8.8.8` (ADM), uRPF actif sur R1 | Fonctionne |
| `show policy-map control-plane` (R1), pendant le flot | Pertes dans `COPP-ICMP`, aucune dans `COPP-ROUTAGE` et `COPP-GESTION` |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `telnet 192.0.2.10 80` (ATT) → `Open`
> - [ ] `telnet 192.0.2.10 23` (ATT) → `Connection timed out`
> - [ ] `show access-lists ACL-INTERNET-IN` (R1) → Compteurs sur l'anti-usurpation, le web, les retours
> - [ ] `show time-range` (R1), à 10 h puis 20 h → `(active)` puis `(inactive)`
> - [ ] `ping 2001:db8:1:20::10` (ATT), après `clear ipv6 neighbors` → Fonctionne avec l'ACL corrigée
> - [ ] include verif` (R2) → `IP verify source reachable-via RX`, pertes uRPF
> - [ ] `ping 8.8.8.8` (ADM), uRPF actif sur R1 → Fonctionne
> - [ ] `show policy-map control-plane` (R1), pendant le flot → Pertes dans `COPP-ICMP`, aucune dans `COPP-ROUTAGE` et `COPP-GESTION`
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : ACL étendues nommées · `object-group network` et `service` · numéros de séquence et `resequence` · `time-range` · mot-clé `established` et ses limites · filtres IPv6 (`ipv6 traffic-filter`) et découverte des voisins · uRPF strict et souple · `allow-default` · CoPP (`control-plane`, classes, *policers*).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 5 : ce que cache le deny final</summary>

Toute ACL IPv6 se termine par trois règles implicites : `permit icmp any any nd-na`, `permit icmp any any nd-ns`, puis `deny ipv6 any any`. Une règle `deny` explicite placée avant les rend inutiles.
</details>

<details>
<summary>Tâche 7 : uRPF et la route par défaut</summary>

Par défaut, uRPF ne considère **pas** la route par défaut comme une preuve que la source est joignable.
</details>

## Pour aller plus loin

- Ajoute `ip verify unicast source reachable-via rx allow-default 100` avec une ACL qui journalise les paquets rejetés.
- Remplace l'ACL par un pare-feu à zones (ZBFW, lab 2.33) et compare le traitement des retours.
- Ajoute une classe CoPP pour BGP, et limite ARP avec `match protocol arp`.

## Questions d'entretien

1. Où placer une ACL étendue ? Une ACL standard ?
2. À quoi servent les groupes d'objets ?
3. Pourquoi une ACL IPv6 doit-elle laisser passer la découverte des voisins et *packet-too-big* ?
4. Différence entre uRPF strict et souple ?
5. Qu'est-ce que BCP 38 ?
6. Qu'est-ce que le plan de contrôle, et pourquoi le protéger ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [R1](configs/solution/R1.cfg) et [R2](configs/solution/R2.cfg).
