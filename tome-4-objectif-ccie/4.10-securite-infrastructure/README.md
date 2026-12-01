# Lab 4.10 · Sécurité de l'infrastructure en profondeur : couche 2, plan de gestion, CoPP, iACL et uRPF

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 5 h 30|
| **Blueprint** | CCIE EI v1.1 4.1 (sécurité des équipements : CoPP, AAA), 4.2 (sécurité du réseau : commutation, routeurs, IPv6), ENCOR 5.1, ENARSI 3.1, ENARSI 3.3 |
| **Prérequis** | Labs 1.11, 2.27 à 2.29 |
| **Technologies** | DHCP snooping (ports de confiance, option 82, limitation), Dynamic ARP Inspection et ACL ARP, IP Source Guard et liaisons statiques, port-security, storm-control, AAA local, `scrypt`, SSH v2 restreint, `login block-for`, vues CLI (*parser views*), CoPP, ACL d'infrastructure (iACL), uRPF strict, VACL, PACL, IPv6 : RA Guard, DHCPv6 Guard, table de liaison et suivi des équipements, source guard |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : DHCP snooping (ports de confiance, option 82, limitation) · Dynamic ARP Inspection et ACL ARP · IP Source Guard et liaisons statiques · port-security · storm-control · AAA local · `scrypt` · SSH v2 restreint · `login block-for` · vues CLI (*parser views*) · CoPP · ACL d'infrastructure (iACL) · uRPF strict · VACL · PACL · IPv6 : RA Guard · DHCPv6 Guard · table de liaison et suivi des équipements · source guard
> - **Points du blueprint** : CCIE EI v1.1 4.1 (sécurité des équipements : CoPP, AAA), 4.2 (sécurité du réseau : commutation, routeurs, IPv6), ENCOR 5.1, ENARSI 3.1, ENARSI 3.3
> - **Avant de commencer** : Labs 1.11, 2.27 à 2.29
> - **Au programme** : 12 tâches, 10 tests de validation, 6 questions d'entretien
> - **Fiches de révision** : [ACL](../../docs/fiches/acl.md) · [Sécurité de couche 2](../../docs/fiches/securite-l2.md) · [IPv6](../../docs/fiches/ipv6.md) · [Accès sécurisé et AAA](../../docs/fiches/aaa.md) · [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Un audit vient de passer sur ce petit site : mots de passe en clair, Telnet ouvert depuis Internet, aucune protection du plan de contrôle. L'équipe a commencé à durcir la couche 2… et plus aucun poste n'obtient d'adresse. Tu reprends le chantier : remettre le service, puis protéger les trois plans de l'infrastructure.

## Règles

- **ISP** sert aussi à simuler des attaques depuis Internet : n'en modifie pas la configuration, mais utilise-le pour tes tests.
- **ATK** est un intrus branché sur un port du VLAN 10 : ne le modifie pas, neutralise-le depuis le réseau.
- **PRN** et **ADMIN** ont des adresses fixes, qui doivent continuer de fonctionner.
- Ne coupe jamais ta propre session : garde une console ouverte sur chaque routeur pendant que tu changes l'accès distant.

## Topologie

![Topologie du lab 4.10](topology.svg)

<!-- labgen:resources:start -->
**8 nœuds** : 1 × Routeur opérateur (IOL-XE), 5 × Routeur IOL-XE 17.15, 1 × Switch IOL-L2-XE 17.15, 1 × PC virtuel (VPCS)  
**RAM estimée** : ~4.1 Go · Fichier EVE : [`eve/Lab-4-10-Securite-Infrastructure.zip`](eve/Lab-4-10-Securite-Infrastructure.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | IPv6 | Connecté à / rôle |
|---|---|---|---|---|
| **ISP** | Ethernet0/0 | `198.51.100.1/30` | - | EDGE e0/0 |
| **ISP** | Loopback1 | `8.8.8.8/24` | - | Internet |
| **EDGE** | Ethernet0/0 | `198.51.100.2/30` | - | ISP e0/0 |
| **EDGE** | Ethernet0/1 | `203.0.113.17/30` | - | CORE e0/0 |
| **EDGE** | Loopback0 | `203.0.113.1/32` | - | Router-ID, gestion |
| **CORE** | Ethernet0/0 | `203.0.113.18/30` | - | EDGE e0/1 |
| **CORE** | Ethernet0/1 | - | - | ACC e0/0 |
| **CORE** | Ethernet0/1.10 | `203.0.113.129/25` | `2001:db8:10::1/64` | Passerelle VLAN 10 UTILISATEURS (IPv6 : 2001:db8:10::1/64, partie 5) |
| **CORE** | Ethernet0/1.99 | `10.99.0.1/24` | - | Passerelle VLAN 99 ADMINISTRATION |
| **CORE** | Loopback0 | `203.0.113.2/32` | - | Router-ID, gestion |
| **ACC** | Ethernet0/0 | - | - | CORE e0/1 |
| **ACC** | Ethernet0/1 | - | - | PC1 eth0 |
| **ACC** | Ethernet0/2 | - | - | PRN e0/0 |
| **ACC** | Ethernet0/3 | - | - | ATK e0/0 |
| **ACC** | Ethernet1/0 | - | - | ADMIN e0/0 |
| **PC1** | eth0 | - | - | ACC e0/1 |
| **PRN** | Ethernet0/0 | - | - | ACC e0/2 |
| **PRN** | Ethernet0/0 | `203.0.113.200/25` | - | Adresse fixe, MAC 0200.0000.0200 |
| **ATK** | Ethernet0/0 | - | - | ACC e0/3 |
| **ATK** | Ethernet0/0 | `203.0.113.250/25` | - | Adresse choisie par l'intrus |
| **ATK** | Loopback0 | `198.18.0.1/32` | - | Adresse usurpable |
| **ADMIN** | Ethernet0/0 | - | - | ACC e1/0 |
| **ADMIN** | Ethernet0/0 | `10.99.0.10/24` | - | Poste d'administration |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| Préfixe public | `203.0.113.0/24` : infrastructure `203.0.113.0/27`, utilisateurs `203.0.113.128/25` (DHCP sur CORE) |
| Administration | VLAN 99, `10.99.0.0/24` (privé, jamais joignable depuis Internet) |
| Comptes | `admin` (niveau 15, `Admin!CCIE2026`), `superviseur` (vue `SUPERVISION`, `Supervision!CCIE2026`), `enable` : `Enable!CCIE2026` |
| CoPP (EDGE) | Routage sans limite ; SSH depuis le VLAN 99 : 128 kb/s ; ICMP : 32 kb/s ; le reste : 64 kb/s |

## Mise en place

Importe `eve/Lab-4-10-Securite-Infrastructure.zip` et démarre tout. Sur PC1 : `ip dhcp` pour redemander une adresse. L'état initial est dans [`configs/initial/`](configs/initial/).

## Tâches

### Partie 1 : la couche 2

**Tâche 1.** PC1 n'obtient pas d'adresse. Montre ce que fait ACC des messages DHCP, et corrige sans désactiver le *snooping*.

**Tâche 2.** PC1 n'a toujours rien. Cette fois, regarde du côté de CORE. Explique le rôle de l'option 82 et pourquoi CORE refuse ces messages. Propose deux corrections et choisis-en une.

**Tâche 3.** PRN (adresse fixe) ne joint plus sa passerelle depuis que DAI est actif. Corrige sans désactiver DAI et sans ouvrir la porte à n'importe qui. Au passage, que sont devenues les tentatives de l'intrus (serveur DHCP pirate, réponses ARP) ?

### Partie 2 : le plan de gestion

**Tâche 4.** Sur EDGE et CORE : comptes locaux et secrets hachés en `scrypt`, AAA local, SSH v2 seulement et uniquement depuis le VLAN 99, déconnexion après 10 minutes d'inactivité, blocage de 2 minutes après 3 échecs en 1 minute. Le compte `superviseur` ne doit pouvoir lancer que `ping`, les `show ip …` et `show interfaces`. Teste depuis ADMIN.

### Partie 3 : le plan de contrôle

**Tâche 5.** Depuis ISP, envoie un flot de `ping` vers `198.51.100.2` (taille 1400, sans délai). Observe l'utilisation du processeur d'EDGE et la session BGP. Mets en place la CoPP du tableau, puis recommence. Pourquoi la classe de routage doit-elle reconnaître les **deux** sens de la session BGP ?

**Tâche 6.** Écris l'ACL d'infrastructure d'EDGE (en entrée de `Ethernet0/0`) : rejet des sources usurpées (notre préfixe, adresses privées et réservées), session BGP autorisée, seulement l'ICMP utile vers l'infrastructure, rien d'autre vers l'infrastructure, transit libre vers les utilisateurs. Teste depuis ISP : `telnet 203.0.113.1`, `ping 203.0.113.1`, `ping 203.0.113.130`.

**Tâche 7.** Depuis ATK, lance `ping 8.8.8.8 source Loopback0` (source usurpée `198.18.0.1`). Où ce trafic est-il arrêté aujourd'hui ? Arrête-le dès son entrée dans le réseau, sans ACL.

### Partie 4 : fermer les accès

**Tâche 8.** Sur les ports d'accès du VLAN 10 : au plus deux adresses MAC, IP Source Guard, DHCP limité à 10 paquets par seconde, diffusion limitée à 5 %. PRN doit continuer de fonctionner. Que peut encore faire ATK ?

**Tâche 9.** *(Papier)* Range chacune des mesures du lab dans le plan qu'elle protège (données, contrôle, gestion). Dans quel ordre un paquet destiné au routeur rencontre-t-il l'iACL, uRPF et la CoPP ? Qu'apporterait la *Management Plane Protection* ?

### Partie 5 : filtrer dans le VLAN et préparer IPv6 (complément CCIE EI 4.2.a et 4.2.c)

**Tâche 10.** L'imprimante PRN ne doit être jointe par les postes du VLAN 10 que pour imprimer (TCP 9100 et 631) et pour le `ping` ; tout autre trafic **à l'intérieur du VLAN** vers l'imprimante doit être jeté et journalisé, sans passer par la passerelle (qui ne voit pas le trafic intra-VLAN). Utilise une ACL de VLAN (VACL). Vérifie depuis ATK : `ping 203.0.113.200` passe, `telnet 203.0.113.200 23` échoue, et PC1 continue d'obtenir son adresse DHCP. Pourquoi faut-il une dernière entrée `forward` sans condition ?

**Tâche 11.** Sur le port d'ATK uniquement, bloque l'émission de réponses DHCP (un serveur DHCP pirate, même si le *snooping* les jette déjà) et tout trafic vers le VLAN d'administration, avec une ACL **de port** appliquée sur ce port de couche 2 (PACL). Dans quel ordre s'appliquent PACL, VACL et ACL routée pour une trame qui entre par ce port et sort par la passerelle ? Quelle différence d'usage entre les trois ?

**Tâche 12.** Le VLAN 10 passe en double pile : CORE annonce `2001:db8:10::/64` (SLAAC). Sur ACC, mets en place la sécurité du premier saut IPv6 : RA Guard (les ports d'accès sont des hôtes, le trunk vers CORE est le seul routeur autorisé), DHCPv6 Guard, la **table de liaison** IPv6 alimentée par l'écoute de ND et DHCPv6 (*IPv6 snooping* avec suivi des équipements), et le filtrage des adresses source IPv6 à partir de cette table. Vérifie `show ipv6 neighbors binding` après un `ping` IPv6 depuis PC1 (`ip auto` puis `ping 2001:db8:10::1`). Depuis ATK, tente d'envoyer des RA (`ipv6 nd ra ... ` : active `ipv6 unicast-routing` et une adresse sur ATK) : que montre `show ipv6 nd raguard` et les journaux d'ACC ? Quel est l'équivalent IPv4 de chacune de ces quatre protections (tâches 1 à 3 et 8) ?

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
> - **Sécurité de couche 2** ([fiche](../../docs/fiches/securite-l2.md))
>   - DHCP snooping sans `ip dhcp snooping trust` sur les ports **vers le serveur ou le relais** (trunks montants) bloque toute attribution : les offres arrivent par un port non fiable.
>   - Avec DHCP snooping, le switch insère l'option 82 et met la *giaddr* à 0 : un relais ou serveur Cisco **rejette** ces requêtes sauf `no ip dhcp snooping information option` (ou `ip dhcp relay information trust-all` sur le relais).
>   - DAI s'appuie sur la table de snooping : les hôtes en adresse **statique** sont rejetés tant qu'un `arp access-list` ne les autorise pas.
>   - `switchport port-security` ne fait rien sans `switchport mode access` explicite (pas de `dynamic auto`) ; et une violation `shutdown` passe le port en err-disabled : surveille `show port-security interface`.
> - **IPv6** ([fiche](../../docs/fiches/ipv6.md))
>   - `ipv6 unicast-routing` : sans lui, pas de RA envoyés, pas de routage, pas d'OSPFv3. Première chose à vérifier.
>   - SLAAC n'a lieu que si le drapeau **A** du préfixe est à 1 et le préfixe est un /64 : un /120 sur l'interface ne sera jamais autoconfiguré.
>   - Drapeaux M et O (`ipv6 nd managed-config-flag`, `other-config-flag`) : sans O, les hôtes SLAAC n'interrogent pas le DHCPv6 et n'ont pas de DNS.
>   - Une adresse IPv6 statique sur un hôte ou un routeur a besoin d'une route par défaut vers l'adresse **lien-local** du routeur, avec l'interface : `ipv6 route ::/0 e0/0 fe80::1`.
> - **Accès sécurisé et AAA** ([fiche](../../docs/fiches/aaa.md))
>   - SSH exige `hostname` + `ip domain-name` **avant** `crypto key generate rsa modulus 2048`, puis `login local` et `transport input ssh` sur les lignes VTY.
>   - `aaa new-model` change immédiatement l'authentification de **toutes** les lignes : garde une session ouverte et prépare `aaa authentication login default local` avant de le taper.
>   - La liste de méthodes `group tacacs+ local` ne bascule sur `local` que si le serveur est **injoignable**, pas si le mot de passe est refusé : un mauvais secret partagé = plus personne ne rentre.
>   - `enable secret` est hashé, `enable password` ne l'est pas ; et `service password-encryption` (type 7) se décode en une seconde : utilise les types 8 ou 9 (`algorithm-type scrypt`).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip dhcp snooping binding` (ACC) | PC1 avec une adresse de `203.0.113.160` et plus |
| `show ip arp inspection statistics vlan 10` (ACC) | Paquets de PRN autorisés par l'ACL, ceux d'ATK rejetés |
| `ssh -l superviseur 10.99.0.1` (ADMIN) puis `configure terminal` | Commande refusée |
| `telnet 203.0.113.1` (ISP) | Refusé par l'iACL |
| `show policy-map control-plane` (EDGE) | Pertes dans la classe ICMP pendant le flot, BGP établi |
| `show ip interface Ethernet0/1.10` (CORE) | Paquets rejetés par la vérification de la source |
| `show vlan filter` et `show vlan access-map` (ACC) | `VACL-UTILISATEURS` appliquée au VLAN 10, trois entrées ; `telnet 203.0.113.200` depuis ATK échoue, `ping` réussit |
| `show ip access-lists ACL-PACL-ATK` (ACC) | Compteurs sur les entrées `deny` après les tests depuis ATK |
| `show ipv6 neighbors binding` (ACC) | Les adresses IPv6 de PC1 (lien local et globale) liées à `Et0/1` |
| `show ipv6 nd raguard` (ACC) | Politique `host` sur `Et0/1-3`, `router` sur `Et0/0` ; RA d'ATK comptés comme jetés |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip dhcp snooping binding` (ACC) → PC1 avec une adresse de `203.0.113.160` et plus
> - [ ] `show ip arp inspection statistics vlan 10` (ACC) → Paquets de PRN autorisés par l'ACL, ceux d'ATK rejetés
> - [ ] `ssh -l superviseur 10.99.0.1` (ADMIN) puis `configure terminal` → Commande refusée
> - [ ] `telnet 203.0.113.1` (ISP) → Refusé par l'iACL
> - [ ] `show policy-map control-plane` (EDGE) → Pertes dans la classe ICMP pendant le flot, BGP établi
> - [ ] `show ip interface Ethernet0/1.10` (CORE) → Paquets rejetés par la vérification de la source
> - [ ] `show vlan filter` et `show vlan access-map` (ACC) → `VACL-UTILISATEURS` appliquée au VLAN 10, trois entrées ; `telnet 203.0.113.200` depuis ATK échoue, `ping` réussit
> - [ ] `show ip access-lists ACL-PACL-ATK` (ACC) → Compteurs sur les entrées `deny` après les tests depuis ATK
> - [ ] `show ipv6 neighbors binding` (ACC) → Les adresses IPv6 de PC1 (lien local et globale) liées à `Et0/1`
> - [ ] `show ipv6 nd raguard` (ACC) → Politique `host` sur `Et0/1-3`, `router` sur `Et0/0` ; RA d'ATK comptés comme jetés
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : DHCP snooping (ports de confiance, option 82, limitation) · Dynamic ARP Inspection et ACL ARP · IP Source Guard et liaisons statiques · port-security · storm-control · AAA local · `scrypt` · SSH v2 restreint · `login block-for` · vues CLI (*parser views*) · CoPP · ACL d'infrastructure (iACL) · uRPF strict · VACL · PACL · IPv6 : RA Guard · DHCPv6 Guard · table de liaison et suivi des équipements · source guard.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 2</summary>

Le commutateur ajoute l'option 82 mais ne renseigne pas l'adresse de relais (`giaddr` à 0). Un serveur DHCP IOS considère ce mélange comme suspect.
</details>

<details>
<summary>Tâche 5</summary>

Une session BGP est faite de paquets vers le port 179 **et** de paquets depuis le port 179, selon le côté qui l'a ouverte.
</details>

## Pour aller plus loin

- Ajoute une authentification NTP et une journalisation vers un serveur Syslog dans le VLAN 99.
- Remplace l'iACL par une politique de pare-feu à zones (ZBFW) et compare.
- Active `control-plane host` et `management-interface` (MPP) si ta version le permet.

## Questions d'entretien

1. Que fait le DHCP snooping, et que construit-il pour DAI et IP Source Guard ?
2. Pourquoi l'option 82 pose-t-elle problème avec un serveur DHCP IOS ?
3. Quelle différence entre une iACL et la CoPP ?
4. Comment concevoir les classes d'une politique CoPP ?
5. uRPF strict ou lâche : lequel, où ?
6. Qu'est-ce qu'une vue CLI, et en quoi diffère-t-elle d'un niveau de privilège ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
