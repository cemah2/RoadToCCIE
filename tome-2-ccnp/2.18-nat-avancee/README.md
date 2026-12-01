# Lab 2.18 · NAT avancée : NAT dans les VRF et NAT64

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 3 h|
| **Blueprint** | ENCOR v1.2 3.3.b (NAT/PAT) ; ENARSI v1.2 1.7 (VRF-Lite) ; CCIE EI 4.5.d (NAT dans les VRF) |
| **Prérequis** | Lab 1.08 (NAT), lab 2.12 (VRF-Lite) |
| **Technologies** | NAT dans les VRF (`ip nat inside source … vrf`), routes statiques vers la table globale (`global`), pools d'adresses, `show ip nat translations vrf`, `debug ip nat`, NAT64 avec état (préfixe `64:ff9b::/96`), NVI (en théorie), paire VASI entre VRF (`vasileft`/`vasiright`), NAT statique par VRF (`match-in-vrf`) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : NAT dans les VRF (`ip nat inside source … vrf`) · routes statiques vers la table globale (`global`) · pools d'adresses · `show ip nat translations vrf` · `debug ip nat` · NAT64 avec état (préfixe `64:ff9b::/96`) · NVI (en théorie) · paire VASI entre VRF (`vasileft`/`vasiright`) · NAT statique par VRF (`match-in-vrf`)
> - **Points du blueprint** : ENCOR v1.2 3.3.b (NAT/PAT) ; ENARSI v1.2 1.7 (VRF-Lite) ; CCIE EI 4.5.d (NAT dans les VRF)
> - **Avant de commencer** : Lab 1.08 (NAT), lab 2.12 (VRF-Lite)
> - **Au programme** : 11 tâches, 8 tests de validation, 6 questions d'entretien
> - **Fiches de révision** : [NAT / PAT](../../docs/fiches/nat.md) · [VRF-Lite et segmentation](../../docs/fiches/vrf.md) · [IPv6](../../docs/fiches/ipv6.md) · [Adressage et routage statique](../../docs/fiches/routage-statique.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

NetCorp héberge sur un même routeur Catalyst 8000V deux clients, A et B, qui utilisent **les mêmes adresses** (`10.1.1.0/24`) dans deux VRF. Tous deux doivent accéder à Internet, chacun avec sa propre adresse publique, pour que les plaintes pour abus puissent être attribuées au bon client. En parallèle, un nouveau réseau de test est en **IPv6 seulement** : ses postes doivent quand même joindre un serveur web d'Internet qui, lui, n'existe qu'en IPv4.

## Objectifs

- Faire sortir des VRF vers la table globale.
- Traduire des adresses identiques venant de deux VRF, sans confusion au retour.
- Lire et dépanner une table de traduction.
- Mettre en place NAT64 et comprendre l'adresse IPv6 qui « contient » une adresse IPv4.

## Topologie

![Topologie du lab 2.18](topology.svg)

<!-- labgen:resources:start -->
**5 nœuds** : 1 × Routeur opérateur (IOL-XE), 1 × Catalyst 8000V 17.9.4a, 3 × PC virtuel (VPCS)  
**RAM estimée** : ~4.6 Go · Fichier EVE : [`eve/Lab-2-18-NAT-Avancee.zip`](eve/Lab-2-18-NAT-Avancee.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | IPv6 | Connecté à / rôle |
|---|---|---|---|---|
| **ISP** | Ethernet0/0 | `203.0.113.1/28` | - | R1 Gi2 |
| **ISP** | Loopback1 | `198.51.100.80/32` | - | Serveur web (IPv4 seulement) |
| **R1** | GigabitEthernet1 | `10.1.1.1/24` | - | PC-A eth0 |
| **R1** | GigabitEthernet2 | `203.0.113.2/28` | - | ISP e0/0 |
| **R1** | GigabitEthernet3 | `10.1.1.1/24` | - | PC-B eth0 |
| **R1** | GigabitEthernet4 | - | `2001:db8:64::1/64` | PC6 eth0 |
| **PC-A** | eth0 | `10.1.1.10/24` | - | R1 Gi1 |
| **PC-B** | eth0 | `10.1.1.10/24` | - | R1 Gi3 |
| **PC6** | eth0 | - | `2001:db8:64::10/64` | R1 Gi4 |
<!-- labgen:addressing:end -->

| Adresse publique (`203.0.113.0/28`) | Usage |
|---|---|
| `.1` | Opérateur |
| `.2` | R1 Gi2, et adresse de traduction du client A |
| `.4` | Adresse de traduction NAT64 |
| `.5` | Adresse de traduction du client B |

## Mise en place

1. Importe `eve/Lab-2-18-NAT-Avancee.zip` et démarre tous les nœuds (le Catalyst 8000V met quelques minutes à démarrer).
2. Les VRF, les interfaces et la route par défaut de la table globale sont en place. Aucune traduction.
3. L'opérateur route `.4` et `.5` vers R1.

## Règles

- Ne modifie que R1.
- Client A : traduction vers l'adresse de Gi2. Client B : traduction vers `203.0.113.5`.
- NAT64 : préfixe bien connu `64:ff9b::/96`, adresse IPv4 `203.0.113.4`.

## Tâches

### Partie 1 : sortir des VRF

**Tâche 1.** Depuis PC-A, pingue `198.51.100.80`. Où le paquet s'arrête-t-il ? Ajoute dans chaque VRF une route par défaut qui sort par la table globale. Le ping passe-t-il maintenant ? Pourquoi ?

### Partie 2 : traduire deux fois la même adresse

**Tâche 2.** Configure la traduction du client A, puis celle du client B (avec un pool). Lance un ping continu vers `198.51.100.80` depuis PC-A **et** PC-B en même temps.

**Tâche 3.** Affiche `show ip nat translations`, puis la même chose par VRF. Comment R1 sait-il, au retour, à quel PC renvoyer chaque réponse, alors qu'ils ont la même adresse ?

**Tâche 4.** Active `debug ip nat` quelques secondes. Repère une traduction aller et une traduction retour. Puis affiche `show ip nat statistics` : que signifient `hits` et `misses` ?

**Tâche 5.** *(Papier)* Pourquoi donner une adresse publique différente à chaque client plutôt que la même ?

### Partie 3 : NAT64

**Tâche 6.** *(Papier)* Écris l'adresse IPv6 qui représente `198.51.100.80` dans le préfixe `64:ff9b::/96`.

**Tâche 7.** Configure NAT64 avec état sur R1. Depuis PC6, pingue cette adresse. Affiche `show nat64 translations` : quelles adresses voit-on des deux côtés ?

**Tâche 8.** *(Papier)* Dans la vraie vie, un poste ne tape pas `64:ff9b::…` : quel service lui fournit cette adresse ? Quelles applications cassent malgré tout avec NAT64 ?

### Partie 4 : culture NAT

**Tâche 9.** *(Papier)* Un utilisateur interne veut joindre un serveur interne **par son adresse publique** (épingle à cheveux, *hairpinning*). Pourquoi la NAT classique *inside/outside* ne le permet-elle pas ? Qu'apportait NVI (`ip nat enable`) sur IOS classique, et pourquoi ne l'utilise-t-on pas sur IOS-XE ? Quelle solution utilise-t-on à la place ?

### Partie 5 : faire communiquer deux VRF qui ont le même plan d'adressage (complément CCIE EI 1.2.f et 4.5.d)

**Tâche 10.** Le client A doit joindre un serveur du client B (PC-B), alors que les deux clients utilisent `10.1.1.0/24`. Sans toucher aux PC, relie les deux VRF **à l'intérieur de R1** par une paire d'interfaces VASI (`vasileft1` dans `CLIENT-A`, `vasiright1` dans `CLIENT-B`, `192.0.2.0/30`), et fais en sorte que PC-A joigne PC-B à l'adresse `172.16.2.10` tandis que PC-B voit PC-A sous l'adresse `172.16.1.10`. Vérifie avec `ping 172.16.2.10` depuis PC-A, `show ip nat translations vrf CLIENT-A` et `vrf CLIENT-B`, et `show interfaces vasileft1`. Pourquoi une fuite de routes classique (`route-target`, ou `ip route vrf … global`) ne pouvait-elle pas résoudre ce cas ? Pourquoi faut-il traduire **des deux côtés** ?

**Tâche 11.** *(Papier)* On te demande la même chose pour quarante clients, dont une dizaine ont le même plan d'adressage, et avec un pare-feu qui doit inspecter les échanges. Que proposerais-tu à la place des paires VASI, et qu'est-ce que VASI résout vraiment bien (un cas d'usage typique chez les opérateurs ou dans le SD-WAN) ?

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
> - **VRF-Lite et segmentation** ([fiche](../../docs/fiches/vrf.md))
>   - Attribuer une interface à une VRF (`vrf forwarding`) **efface son adresse IP** : remets-la juste après, dans la même session.
>   - Chaque protocole doit être lancé dans la VRF : `router ospf 2 vrf CLIENT`, `address-family ipv4 vrf CLIENT` en BGP/EIGRP ; un `network` dans le processus global ne voit pas les interfaces de la VRF.
>   - `ping`, `traceroute`, `telnet`, `show ip route` : tous ont besoin de `vrf NOM` ; un ping sans VRF qui échoue ne prouve rien.
>   - La fuite de routes par `route-target import/export` n'a d'effet que si BGP est configuré avec les `address-family ipv4 vrf` concernées, même sans voisin ; sinon utilise des routes statiques inter-VRF (`ip route vrf A … <next-hop> global`).
> - **IPv6** ([fiche](../../docs/fiches/ipv6.md))
>   - `ipv6 unicast-routing` : sans lui, pas de RA envoyés, pas de routage, pas d'OSPFv3. Première chose à vérifier.
>   - SLAAC n'a lieu que si le drapeau **A** du préfixe est à 1 et le préfixe est un /64 : un /120 sur l'interface ne sera jamais autoconfiguré.
>   - Drapeaux M et O (`ipv6 nd managed-config-flag`, `other-config-flag`) : sans O, les hôtes SLAAC n'interrogent pas le DHCPv6 et n'ont pas de DNS.
>   - Une adresse IPv6 statique sur un hôte ou un routeur a besoin d'une route par défaut vers l'adresse **lien-local** du routeur, avec l'interface : `ipv6 route ::/0 e0/0 fe80::1`.
> - **Tunnels et transition IPv6** ([fiche](../../docs/fiches/ipv6.md))
>   - Tunnel 6in4 : `tunnel mode ipv6ip`, adresse IPv6 sur le tunnel, et une route IPv6 vers le tunnel ; la MTU est 1480, vérifie avec un ping de taille 1500 `df-bit`.
>   - NAT64 avec état : le préfixe `64:ff9b::/96` doit être **routé** vers le routeur NAT64 depuis le côté IPv6, et un DNS64 doit synthétiser les AAAA ; sans DNS64, seuls les accès par adresse IPv4 littérale fonctionnent.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip route vrf CLIENT-A` | `S* 0.0.0.0/0 [1/0] via 203.0.113.1, GigabitEthernet2` |
| `show ip nat translations vrf CLIENT-A` | `203.0.113.2` ↔ `10.1.1.10` |
| `show ip nat translations vrf CLIENT-B` | `203.0.113.5` ↔ `10.1.1.10` |
| `show nat64 translations` | `64:ff9b::c633:6450` ↔ `198.51.100.80`, `2001:db8:64::10` ↔ `203.0.113.4` |
| PC-A, PC-B → `198.51.100.80` ; PC6 → `64:ff9b::c633:6450` | Ping OK |
| `ping 172.16.2.10` (PC-A) | Réponses |
| `show ip nat translations vrf CLIENT-A` (R1) | `10.1.1.10` → `172.16.1.10`, destination `172.16.2.10` ; miroir dans `vrf CLIENT-B` |
| `show interfaces vasileft1 \| include line protocol\|packets` | `up/up`, compteurs qui montent |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip route vrf CLIENT-A` → `S* 0.0.0.0/0 [1/0] via 203.0.113.1, GigabitEthernet2`
> - [ ] `show ip nat translations vrf CLIENT-A` → `203.0.113.2` ↔ `10.1.1.10`
> - [ ] `show ip nat translations vrf CLIENT-B` → `203.0.113.5` ↔ `10.1.1.10`
> - [ ] `show nat64 translations` → `64:ff9b::c633:6450` ↔ `198.51.100.80`, `2001:db8:64::10` ↔ `203.0.113.4`
> - [ ] PC-A, PC-B → `198.51.100.80` ; PC6 → `64:ff9b::c633:6450` → Ping OK
> - [ ] `ping 172.16.2.10` (PC-A) → Réponses
> - [ ] `show ip nat translations vrf CLIENT-A` (R1) → `10.1.1.10` → `172.16.1.10`, destination `172.16.2.10` ; miroir dans `vrf CLIENT-B`
> - [ ] packets` → `up/up`, compteurs qui montent
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : NAT dans les VRF (`ip nat inside source … vrf`) · routes statiques vers la table globale (`global`) · pools d'adresses · `show ip nat translations vrf` · `debug ip nat` · NAT64 avec état (préfixe `64:ff9b::/96`) · NVI (en théorie) · paire VASI entre VRF (`vasileft`/`vasiright`) · NAT statique par VRF (`match-in-vrf`).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : une route qui change de table</summary>

`ip route vrf CLIENT-A 0.0.0.0 0.0.0.0 GigabitEthernet2 203.0.113.1 global` : le mot-clé `global` indique que le prochain saut est dans la table globale.
</details>

<details>
<summary>Tâche 6 : du décimal à l'hexadécimal</summary>

Chaque octet de l'adresse IPv4 devient deux chiffres hexadécimaux, placés dans les 32 derniers bits de l'adresse IPv6.
</details>

## Pour aller plus loin

- Ajoute une traduction statique avec redirection de port vers un serveur du client A (`ip nat inside source static tcp … vrf CLIENT-A extendable`).
- Configure un DNS64 sur un Linux (bind9, lab 1.15) pour le réseau IPv6.
- Compare avec NAT66 (NPTv6) : traduction de préfixe IPv6 à IPv6.

## Questions d'entretien

1. Comment la NAT distingue-t-elle deux adresses identiques venant de deux VRF ?
2. Que fait le mot-clé `global` dans une route statique de VRF ?
3. Différence entre NAT64 avec et sans état ?
4. Qu'est-ce que DNS64 ?
5. Qu'est-ce que le *hairpinning* ?
6. Quels protocoles posent problème avec la NAT, et pourquoi ?

## Solution

[SOLUTION.md](SOLUTION.md) et la configuration de [R1](configs/solution/R1.cfg).
