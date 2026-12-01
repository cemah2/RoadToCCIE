# Lab 3.01 · ASAv : interfaces, niveaux de sécurité, NAT et politiques

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h |
| **Blueprint** | Hors CCIE EI (sécurité périmétrique) ; base des labs 3.02 et NC.05 |
| **Prérequis** | Lab 1.08 (NAT), lab 2.29 (ACL), lab 2.33 (pare-feu à zones) |
| **Technologies** | Cisco ASAv 9.22 : `nameif` et niveaux de sécurité, routage statique, objets réseau, NAT d'objet (*object NAT*) et NAT double (*twice NAT*), ordre des sections NAT, proxy ARP, ACL d'interface (adresses réelles), MPF (`class-map`, `policy-map`, `service-policy`, `inspect icmp`), `packet-tracer`, `capture`, `show conn`, `show xlate`, uRPF, administration SSH |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Cisco ASAv 9.22 : `nameif` et niveaux de sécurité · routage statique · objets réseau · NAT d'objet (*object NAT*) et NAT double (*twice NAT*) · ordre des sections NAT · proxy ARP · ACL d'interface (adresses réelles) · MPF (`class-map`, `policy-map`, `service-policy`, `inspect icmp`) · `packet-tracer` · `capture` · `show conn` · `show xlate` · uRPF · administration SSH
> - **Points du blueprint** : Hors CCIE EI (sécurité périmétrique) ; base des labs 3.02 et NC.05
> - **Avant de commencer** : Lab 1.08 (NAT), lab 2.29 (ACL), lab 2.33 (pare-feu à zones)
> - **Au programme** : 12 tâches, 7 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 40 min · P2 ≈ 1 h 20 · P3 ≈ 1 h 20 · P4 ≈ 40 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [NAT / PAT](../../docs/fiches/nat.md) · [Pare-feu (ASA, FortiGate)](../../docs/fiches/parefeu.md) · [ACL](../../docs/fiches/acl.md) · [Adressage et routage statique](../../docs/fiches/routage-statique.md) · [Accès sécurisé et AAA](../../docs/fiches/aaa.md) · [QoS](../../docs/fiches/qos.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

NetCorp remplace le routeur de bordure d'un site par un **pare-feu Cisco ASA**, l'équipement de sécurité le plus répandu dans les entreprises françaises de taille moyenne. Trois zones : l'intérieur (postes et administration), une DMZ avec un serveur web public, et Internet. L'ASA est livré vierge.

Le fonctionnement d'un ASA diffère d'un routeur IOS sur des points qui piègent tous les débutants : niveaux de sécurité, NAT orienté objets, ACL écrites avec les adresses **réelles**, et ICMP qui n'est pas suivi par défaut.

## Objectifs

- Mettre en service les interfaces, les niveaux de sécurité et le routage d'un ASA.
- Configurer la NAT dynamique, la NAT statique et une NAT double, et comprendre leur ordre.
- Écrire des politiques d'accès cohérentes avec la NAT.
- Utiliser `packet-tracer` et `capture` pour prouver qu'un flux passe ou est bloqué, et pourquoi.

## Topologie

![Topologie du lab 3.01](topology.svg)

<!-- labgen:resources:start -->
**6 nœuds** : 1 × Routeur opérateur (IOL-XE), 1 × ASAv 9.22, 2 × Serveur simulé (IOL-XE), 1 × Routeur IOL-XE 17.15, 1 × PC virtuel (VPCS)  
**RAM estimée** : ~4.4 Go · Fichier EVE : [`eve/Lab-3-01-ASAv-NAT.zip`](eve/Lab-3-01-ASAv-NAT.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **INET** | Ethernet0/0 | `203.0.113.1/29` | ASA Gi0/0 |
| **INET** | Loopback1 | `198.51.100.1/24` | Client et site Internet |
| **ASA** | GigabitEthernet0/0 | `203.0.113.2/29` | INET e0/0 |
| **ASA** | GigabitEthernet0/1 | `10.1.1.254/24` | IN-RTR e0/0 |
| **ASA** | GigabitEthernet0/2 | `172.16.50.254/24` | WEB e0/0 |
| **WEB** | Ethernet0/0 | `172.16.50.10/24` | ASA Gi0/2 |
| **IN-RTR** | Ethernet0/0 | `10.1.1.1/24` | ASA Gi0/1 |
| **IN-RTR** | Ethernet0/1 | `10.1.10.254/24` | PC-IN eth0 |
| **IN-RTR** | Ethernet0/2 | `10.1.20.254/24` | ADM e0/0 |
| **PC-IN** | eth0 | `10.1.10.10/24` | IN-RTR e0/1 |
| **ADM** | Ethernet0/0 | `10.1.20.20/24` | IN-RTR e0/2 |
<!-- labgen:addressing:end -->

| Interface de l'ASA | `nameif` | Niveau | Adresse |
|---|---|---|---|
| `GigabitEthernet0/0` | `outside` | 0 | `203.0.113.2/29` |
| `GigabitEthernet0/1` | `inside` | 100 | `10.1.1.254/24` |
| `GigabitEthernet0/2` | `dmz` | 50 | `172.16.50.254/24` |

Adresses publiques : `203.0.113.2` (ASA), `203.0.113.3` (serveur web publié), `203.0.113.4` (sortie vers le partenaire).

## Mise en place

1. Importe `eve/Lab-3-01-ASAv-NAT.zip` et démarre tous les nœuds. L'ASAv démarre en deux à trois minutes ; sans licence, son débit est limité (largement suffisant ici).
2. Identifiants de l'ASA : `admin` / `NetCorp!2026`, `enable` : `NetCorp!2026`.
3. IN-RTR, WEB, ADM et INET sont configurés. IN-RTR est le serveur NTP interne.

## Règles

| Flux | Politique |
|---|---|
| Intérieur → Internet | Tout, en PAT sur l'adresse de l'ASA |
| Intérieur → partenaire `198.51.100.0/24` | Tout, avec l'adresse source dédiée `203.0.113.4` |
| Intérieur → DMZ | Tout |
| Internet → serveur web | HTTP et *ping* seulement, sur `203.0.113.3` |
| DMZ → intérieur | Seulement le serveur web vers le NTP interne (`10.1.1.1`, UDP 123) ; le reste refusé et journalisé |
| DMZ → Internet | Seulement HTTP et HTTPS depuis le serveur web, en PAT ; le reste refusé et journalisé |
| Administration | SSH depuis `10.1.20.0/24` seulement, comptes locaux |

## Tâches

### Partie 1 : interfaces et routage

**Tâche 1.** Configure les trois interfaces, la route par défaut vers INET et la route vers `10.1.0.0/16` par IN-RTR. Vérifie avec `show interface ip brief`, `show nameif` et `show route`.

**Tâche 2.** Depuis PC-IN, pingue `198.51.100.1`. Échec : trouve **deux** raisons, avec `show conn`, `show logging` et `packet-tracer input inside icmp 10.1.10.10 8 0 198.51.100.1`.

### Partie 2 : la NAT

**Tâche 3.** Configure la PAT de l'intérieur et de la DMZ vers Internet (NAT d'objet). Depuis ADM, `telnet 198.51.100.1 80` : la connexion s'ouvre-t-elle ? Lis `show xlate` et `show conn`. Le *ping* de PC-IN fonctionne-t-il maintenant ?

**Tâche 4.** Ajoute l'inspection d'ICMP à la politique globale. Pourquoi le *ping* fonctionne-t-il maintenant ? Que fait exactement « inspecter » ICMP ?

**Tâche 5.** Publie le serveur web : NAT statique `172.16.50.10` ↔ `203.0.113.3`, puis l'ACL `OUTSIDE-IN` en entrée de `outside`. Teste depuis INET : `telnet 203.0.113.3 80 /source-interface Loopback1`. Dans l'ACL, quelle adresse as-tu utilisée pour le serveur, et pourquoi ? Comment INET trouve-t-il la MAC de `203.0.113.3` ?

**Tâche 6.** Ajoute la NAT double vers le partenaire. Refais le test de la tâche 3 et lis `show xlate` : quelle adresse source est utilisée maintenant ? Lis `show nat detail` : dans quel ordre l'ASA évalue-t-il les règles ?

### Partie 3 : les politiques

**Tâche 7.** Avant d'écrire la moindre ACL sur la DMZ : depuis ADM, `telnet 172.16.50.10 80` ; depuis WEB, `telnet 10.1.10.10 23` et `ping 198.51.100.1`. Qu'est-ce qui passe, et pourquoi (niveaux de sécurité) ?

**Tâche 8.** Écris l'ACL `DMZ-IN` selon les règles et applique-la. Vérifie : WEB se synchronise sur `10.1.1.1` (`show ntp associations` sur WEB), WEB ouvre `198.51.100.1` en HTTP, et tout le reste est refusé et journalisé.

**Tâche 9.** Prouve chacun de ces flux avec `packet-tracer`, et explique les phases affichées :

1. Internet → `203.0.113.3`, TCP 80 ;
2. Internet → `203.0.113.3`, TCP 22 ;
3. WEB → `10.1.10.10`, TCP 23.

**Tâche 10.** Capture le flux de la tâche 5 sur l'interface `outside` (`capture`), puis affiche la capture. Comment exporter la capture vers Wireshark ?

### Partie 4 : administration et durcissement

**Tâche 11.** Configure SSH (depuis `10.1.20.0/24`, comptes locaux, délai de 10 minutes), la journalisation en mémoire, NTP sur IN-RTR, et uRPF sur `outside`. Connecte-toi depuis ADM.

**Tâche 12.** *(Papier)* Différence entre le mode routé et le mode transparent ? À quoi servent les contextes multiples ? Compare ASA, Firepower Threat Defense (FTD), FortiGate et le pare-feu à zones d'IOS-XE (lab 2.33).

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
> - **Pare-feu (ASA, FortiGate)** ([fiche](../../docs/fiches/parefeu.md))
>   - Sur l'ASA, le trafic d'un niveau de sécurité élevé vers un niveau bas passe sans ACL, l'inverse est bloqué ; dès qu'une ACL est appliquée en entrée d'une interface, elle **remplace** la règle de niveau (et le `deny any` implicite).
>   - `same-security-traffic permit inter-interface` est nécessaire entre deux interfaces de même niveau ; `intra-interface` pour le *hairpin* (VPN vers VPN).
>   - Le NAT ASA 8.3+ se dépanne dans l'ordre des sections (manuel, objet auto, manuel après) : `packet-tracer input inside tcp 10.1.1.10 1234 8.8.8.8 80` répond en une commande ; apprends-le par cœur.
>   - ICMP n'est pas inspecté par défaut sur l'ASA : les pings sortent mais les réponses sont bloquées sans `inspect icmp` dans la politique globale.
> - **ACL** ([fiche](../../docs/fiches/acl.md))
>   - Le `deny ip any any` implicite bloque aussi les protocoles de routage et le management : commence toute ACL d'interface par ce qu'il **faut** laisser passer (OSPF, HSRP, SSH depuis l'admin).
>   - Une ACL étendue se place près de la **source**, une standard près de la destination ; une ACL `in` ne filtre pas le trafic émis par le routeur lui-même.
>   - Ordre des lignes : la première correspondance gagne ; `show access-lists` affiche les compteurs par ligne, c'est le meilleur outil de dépannage. Ajouter une ligne sans numéro de séquence la met **à la fin**.
>   - Le masque inversé : `0.0.0.255` = /24 ; `host 10.1.1.1` = `10.1.1.1 0.0.0.0` ; un masque discontinu est légal mais à proscrire.
> - **Adressage et routage statique** ([fiche](../../docs/fiches/routage-statique.md))
>   - Une route statique vers une interface Ethernet sans prochain saut oblige le routeur à faire un ARP pour chaque destination : préfère `ip route … <next-hop>` ou `… <interface> <next-hop>`.
>   - Une route flottante (`ip route … 10`) ne bascule que si la route principale **disparaît** de la table : un lien qui reste up mais ne transmet plus ne déclenche rien (d'où IP SLA et `track`).
>   - Le routage est bidirectionnel : le ping échoue souvent parce que le **retour** n'a pas de route, pas l'aller. `traceroute` depuis les deux extrémités.
>   - `ip route 0.0.0.0 0.0.0.0` n'est pas annoncé par les IGP sans `default-information originate` (OSPF) ou `redistribute static` / route par défaut en EIGRP.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show nameif` (ASA) | `outside` 0, `inside` 100, `dmz` 50 |
| `ping 198.51.100.1` (PC-IN), après la tâche 4 | OK |
| `show xlate` (ASA), pendant le test de la tâche 6 | `10.1.20.20` traduit en `203.0.113.4` |
| `telnet 203.0.113.3 80 /source-interface Loopback1` (INET) | `Open` |
| `packet-tracer input outside tcp 198.51.100.1 12345 203.0.113.3 22` | `Action: drop`, refus par l'ACL |
| `show ntp associations` (WEB) | Synchronisé sur `10.1.1.1` |
| `show access-list DMZ-IN` (ASA) | Compteurs sur les lignes NTP, refus et HTTP |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show nameif` (ASA) → `outside` 0, `inside` 100, `dmz` 50
> - [ ] `ping 198.51.100.1` (PC-IN), après la tâche 4 → OK
> - [ ] `show xlate` (ASA), pendant le test de la tâche 6 → `10.1.20.20` traduit en `203.0.113.4`
> - [ ] `telnet 203.0.113.3 80 /source-interface Loopback1` (INET) → `Open`
> - [ ] `packet-tracer input outside tcp 198.51.100.1 12345 203.0.113.3 22` → `Action: drop`, refus par l'ACL
> - [ ] `show ntp associations` (WEB) → Synchronisé sur `10.1.1.1`
> - [ ] `show access-list DMZ-IN` (ASA) → Compteurs sur les lignes NTP, refus et HTTP
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Cisco ASAv 9.22 : `nameif` et niveaux de sécurité · routage statique · objets réseau · NAT d'objet (*object NAT*) et NAT double (*twice NAT*) · ordre des sections NAT · proxy ARP · ACL d'interface (adresses réelles) · MPF (`class-map`, `policy-map`, `service-policy`, `inspect icmp`) · `packet-tracer` · `capture` · `show conn` · `show xlate` · uRPF · administration SSH.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 2 : deux raisons</summary>

L'une est côté Internet : INET connaît-il le chemin du retour vers `10.1.10.10` ? L'autre est dans l'ASA : il suit les connexions TCP et UDP, mais par défaut pas ICMP.
</details>

<details>
<summary>Tâche 5 : l'adresse dans l'ACL</summary>

Depuis la version 8.3, l'ASA traduit **avant** de consulter l'ACL d'entrée : les ACL utilisent les adresses **réelles** (non traduites).
</details>

## Pour aller plus loin

- Ajoute un second serveur publié par redirection de port (*static PAT*) sur `203.0.113.2:8080`.
- Remplace l'inspection globale par une politique propre à l'interface `outside`, avec une limite de connexions (`set connection`).
- Gère l'ASA avec ASDM depuis un poste Windows.

## Questions d'entretien

1. Que signifient les niveaux de sécurité ? Que se passe-t-il entre deux interfaces de même niveau ?
2. Différence entre *object NAT* et *twice NAT* ? Dans quel ordre l'ASA évalue-t-il la NAT ?
3. Pourquoi les ACL d'un ASA utilisent-elles les adresses réelles ?
4. Pourquoi un *ping* sortant échoue-t-il sur un ASA neuf ?
5. Qu'est-ce que `packet-tracer` apporte au dépannage ?
6. Mode routé ou transparent : quand choisir lequel ?

## Solution

[SOLUTION.md](SOLUTION.md) et la configuration de l'[ASA](configs/solution/ASA.cfg).
