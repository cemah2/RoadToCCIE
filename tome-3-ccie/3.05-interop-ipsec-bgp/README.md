# Lab 3.05 · Interopérabilité : IPsec et BGP entre Cisco, FortiGate et VyOS

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h |
| **Blueprint** | CCIE EI v1.1 3.3 (VPN IPsec) ; 1.5 (BGP) ; hors blueprint : multi-constructeur |
| **Prérequis** | Labs 2.22 (IPsec), 3.03 (FortiGate), 2.13 (BGP) |
| **Technologies** | IKEv2 et ESP entre trois constructeurs, VPN par routage (VTI Cisco, `phase1-interface` FortiGate, `vti` VyOS), identités IKE, PFS, MTU et MSS, eBGP dans les tunnels, transit par le hub, VyOS (CLI `set` / `commit` / `save`, FRR), dépannage croisé |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : IKEv2 et ESP entre trois constructeurs · VPN par routage (VTI Cisco, `phase1-interface` FortiGate, `vti` VyOS) · identités IKE · PFS · MTU et MSS · eBGP dans les tunnels · transit par le hub · VyOS (CLI `set` / `commit` / `save`, FRR) · dépannage croisé
> - **Points du blueprint** : CCIE EI v1.1 3.3 (VPN IPsec) ; 1.5 (BGP) ; hors blueprint : multi-constructeur
> - **Avant de commencer** : Labs 2.22 (IPsec), 3.03 (FortiGate), 2.13 (BGP)
> - **Au programme** : 6 tâches, 5 tests de validation, 5 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 20 · P2 ≈ 40 min · P3 ≈ 1 h 20 · P4 ≈ 40 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [IPsec, IKEv2 et VTI](../../docs/fiches/ipsec.md) · [Pare-feu (ASA, FortiGate)](../../docs/fiches/parefeu.md) · [BGP](../../docs/fiches/bgp.md) · [Méthode de dépannage](../../docs/fiches/depannage.md) · [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Un partenaire de NetCorp a un FortiGate, un autre un routeur VyOS ; NetCorp les relie à son routeur Cisco. Chaque constructeur nomme et présente les mêmes paramètres à sa façon : le travail consiste à **traduire** un même accord (algorithmes, identités, sélecteurs) dans trois syntaxes, puis à faire passer BGP dans les tunnels.

Contrainte du lab : le FortiGate est en licence d'essai, donc **DES uniquement** pour son tunnel ([explications](../../docs/fortigate-essai.md)). Le tunnel Cisco–VyOS, lui, utilise AES-256.

## Objectifs

- Établir une matrice d'interopérabilité et la configurer chez trois constructeurs.
- Lire l'état d'un tunnel des deux côtés, avec les commandes propres à chacun.
- Faire tourner eBGP dans des VTI et faire transiter le trafic entre partenaires par le hub.
- Dépanner une erreur de paramètre à partir des journaux d'un autre constructeur.

## Topologie

![Topologie du lab 3.05](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 1 × Routeur opérateur (IOL-XE), 1 × Routeur IOL-XE 17.15, 1 × FortiGate-VM 7.6.8, 1 × VyOS Stream 2026.03, 2 × PC virtuel (VPCS), 1 × Linux Lubuntu 20.04 (bureau)  
**RAM estimée** : ~5.2 Go · Fichier EVE : [`eve/Lab-3-05-Interop-IPsec-BGP.zip`](eve/Lab-3-05-Interop-IPsec-BGP.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **INET** | Ethernet0/0 | `203.0.113.1/30` | HUB-C e0/0 |
| **INET** | Ethernet0/1 | `198.51.100.1/29` | FGT port1 |
| **INET** | Ethernet0/2 | `100.64.30.1/29` | VYOS eth0 |
| **INET** | Ethernet0/3 | - | CLOUD (réseau) |
| **HUB-C** | Ethernet0/0 | `203.0.113.2/30` | INET e0/0 |
| **HUB-C** | Ethernet0/1 | `10.10.0.254/24` | PC-C eth0 |
| **HUB-C** | Tunnel1 | `169.254.10.1/30` | FGT HUB-C |
| **HUB-C** | Tunnel1 | `169.254.10.1/30` | VTI vers FGT |
| **HUB-C** | Tunnel2 | `169.254.20.1/30` | VYOS vti1 |
| **HUB-C** | Tunnel2 | `169.254.20.1/30` | VTI vers VYOS |
| **FGT** | HUB-C | `169.254.10.2/30` | HUB-C tu1 |
| **FGT** | port1 | `198.51.100.2/29` | INET e0/1 |
| **FGT** | port2 | `10.20.0.254/24` | ADM-F e0 |
| **VYOS** | eth0 | `100.64.30.2/29` | INET e0/2 |
| **VYOS** | eth1 | `10.30.0.254/24` | PC-V eth0 |
| **VYOS** | vti1 | `169.254.20.2/30` | HUB-C tu2 |
| **VYOS** | vti1 | `169.254.20.2/30` | VTI vers HUB-C |
| **PC-C** | eth0 | `10.10.0.10/24` | HUB-C e0/1 |
| **ADM-F** | e0 | `10.20.0.10/24` | FGT port2 |
| **PC-V** | eth0 | `10.30.0.10/24` | VYOS eth1 |
<!-- labgen:addressing:end -->

## Matrice d'interopérabilité

| Paramètre | HUB-C ↔ FGT | HUB-C ↔ VYOS |
|---|---|---|
| Pairs | `203.0.113.2` ↔ `198.51.100.2` | `203.0.113.2` ↔ `100.64.30.2` |
| IKE | v2, DES, SHA-256, groupe 14 | v2, AES-256, SHA-256, groupe 14 |
| ESP | DES, SHA-256, PFS groupe 14, mode tunnel | AES-256, SHA-256, PFS groupe 14, mode tunnel |
| Durées | IKE 86 400 s, ESP 3 600 s | Idem |
| Authentification | Clé `Interop!Fgt26`, identités = adresses IP | Clé `Interop!Vyos26`, identités = adresses IP |
| Sélecteurs | `0.0.0.0/0` des deux côtés (VPN par routage) | Idem |
| Adresses de tunnel | `169.254.10.1/30` ↔ `.2` | `169.254.20.1/30` ↔ `.2` |
| BGP | AS 65010 ↔ AS 65020 | AS 65010 ↔ AS 65030 |
| Réseaux annoncés | `10.10.0.0/24`, `10.20.0.0/24` | `10.10.0.0/24`, `10.30.0.0/24` |

## Mise en place

1. Importe `eve/Lab-3-05-Interop-IPsec-BGP.zip` et démarre tous les nœuds.
2. FortiGate : comme au lab 3.03 (mot de passe, socle [`FGT.cfg`](configs/initial/FGT.cfg), licence d'essai depuis ADM-F en `https://10.20.0.254`). ADM-F : `10.20.0.10/24`, passerelle `.254`.
3. VyOS : connexion `vyos` / `vyos`, puis `configure`, les lignes du socle [`VYOS.cfg`](configs/initial/VYOS.cfg), `commit` et `save`.
4. HUB-C, PC-C et PC-V sont prêts.

## Tâches

### Partie 1 : Cisco et VyOS

**Tâche 1.** Sur HUB-C, configure le tunnel vers VYOS : proposition et politique IKEv2, trousseau, profil, *transform-set*, profil IPsec, `Tunnel2`. Sur VYOS, le groupe IKE, le groupe ESP, la clé, le pair et l'interface `vti1`. Vérifie des deux côtés : `show crypto ikev2 sa` et `show crypto ipsec sa` ; `show vpn ike sa` et `show vpn ipsec sa`.

**Tâche 2.** Pourquoi `disable-route-autoinstall` sur VyOS ? Que se passerait-il sans lui, avec une VTI ?

### Partie 2 : Cisco et FortiGate

**Tâche 3.** Configure le tunnel HUB-C–FGT (`Tunnel1`, `phase1-interface` et `phase2-interface` nommées `HUB-C`). Attention à DES sur IOS-XE. Vérifie : `get vpn ipsec tunnel summary` et `diagnose vpn ike gateway list name HUB-C` sur le FortiGate.

### Partie 3 : BGP dans les tunnels

**Tâche 4.** Monte les deux sessions eBGP et annonce les réseaux locaux. Côté FortiGate, crée les politiques nécessaires au trafic (deux au plus). Vérifie : `show ip bgp summary` ; `get router info bgp summary` ; `show ip bgp summary` en mode opérationnel sur VyOS.

**Tâche 5.** Depuis PC-V, pingue ADM-F (`10.20.0.10`). Quel chemin ? Quel `AS_PATH` voit VYOS pour `10.20.0.0/24` ? Pourquoi les deux partenaires n'ont-ils pas besoin d'un tunnel entre eux ?

### Partie 4 : dépannage

Traite chaque ticket séparément, en partant de la solution, et **diagnostique depuis l'équipement qui n'a pas été modifié**.

**Ticket A.** Sur VYOS, `hash 'sha1'` dans le groupe IKE.

**Ticket B.** Sur le FortiGate, `set pfs disable` dans la phase 2.

**Ticket C.** Sur le FortiGate, le voisin BGP `169.254.10.1` est déclaré avec `remote-as 65001`. Le tunnel est-il touché ? Quel message lis-tu sur HUB-C ?

**Tâche 6.** *(Papier)* Ce qu'il faut toujours aligner entre deux constructeurs, et ce qui est négocié (le plus petit commun, ou celui de l'initiateur).

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **IPsec, IKEv2 et VTI** ([fiche](../../docs/fiches/ipsec.md))
>   - Une crypto map ne monte le tunnel qu'au premier paquet **intéressant** (ACL) : `show crypto isakmp sa` vide avant un ping n'est pas une panne.
>   - Les ACL de crypto map doivent être **miroirs** exacts des deux côtés ; un `any` d'un côté et un sous-réseau de l'autre = phase 2 échoue (`proxy identities not supported`).
>   - Le NAT s'applique avant IPsec : exclure le trafic VPN de l'ACL de NAT (`deny ip LAN-A LAN-B` en tête), sinon les paquets sont traduits et ne correspondent plus à l'ACL de chiffrement.
>   - VTI : le trafic est décidé par le **routage** (route statique ou IGP vers le tunnel), plus par une ACL ; oublier la route = tunnel up, rien ne passe.
>   - MTU : IPsec ajoute 50 à 73 octets ; mets `ip mtu 1400` et `ip tcp adjust-mss 1360` sur l'interface tunnel pour éviter la fragmentation et les sessions TCP figées.
>   - IKEv2 : `crypto ikev2 profile` doit référencer un `keyring` **et** préciser `match identity remote` ; une identité qui ne correspond pas (adresse vs FQDN) se traduit par `AUTH_FAIL` sans autre explication.
>   - Le `crypto ipsec profile` ne s'applique à l'interface tunnel qu'avec `tunnel protection ipsec profile` ; et `tunnel mode ipsec ipv4` pour une VTI (sinon GRE sur IPsec, 24 octets de plus).
> - **Pare-feu (ASA, FortiGate)** ([fiche](../../docs/fiches/parefeu.md))
>   - Sur l'ASA, le trafic d'un niveau de sécurité élevé vers un niveau bas passe sans ACL, l'inverse est bloqué ; dès qu'une ACL est appliquée en entrée d'une interface, elle **remplace** la règle de niveau (et le `deny any` implicite).
>   - `same-security-traffic permit inter-interface` est nécessaire entre deux interfaces de même niveau ; `intra-interface` pour le *hairpin* (VPN vers VPN).
>   - Le NAT ASA 8.3+ se dépanne dans l'ordre des sections (manuel, objet auto, manuel après) : `packet-tracer input inside tcp 10.1.1.10 1234 8.8.8.8 80` répond en une commande ; apprends-le par cœur.
>   - ICMP n'est pas inspecté par défaut sur l'ASA : les pings sortent mais les réponses sont bloquées sans `inspect icmp` dans la politique globale.
> - **BGP** ([fiche](../../docs/fiches/bgp.md))
>   - Session eBGP entre loopbacks : `ebgp-multihop` (ou `ttl-security hops`) **et** une route vers la loopback du voisin, sinon la session reste `Idle`/`Active`.
>   - Session iBGP : les deux routeurs doivent se joindre par l'IGP et `update-source Loopback0` doit être des **deux** côtés ; sinon le TCP arrive d'une autre adresse et est refusé.
>   - Une route iBGP sans `next-hop-self` garde le prochain saut eBGP : apparaît dans `show ip bgp` avec `r` ou sans `>`, invalide tant que le prochain saut n'est pas joignable.
>   - Règle de *split horizon* iBGP : une route apprise d'un pair iBGP n'est pas renvoyée aux autres pairs iBGP ; il faut un maillage complet, des réflecteurs ou une confédération.
> - **Méthode de dépannage** ([fiche](../../docs/fiches/depannage.md))
>   - Changer deux choses à la fois : si ça remarche, tu ne sais pas pourquoi ; si ça casse davantage, tu ne sais pas quoi défaire. Une action, une vérification, une note.
>   - Partir de l'hypothèse avant des faits : le ticket dit « le VPN est tombé », la panne est un câble ; commence par `show ip interface brief`, `show cdp neighbors`, `show logging` **avant** toute commande spécifique.
>   - Oublier le chemin de retour : un ping qui échoue se dépanne depuis les **deux** bouts (`traceroute` dans chaque sens) ; la moitié des « routes manquantes » manquent côté destination.
>   - Un `debug` sans `debug condition` ni ACL sur un routeur chargé peut le faire tomber : `terminal monitor`, `logging buffered debugging`, et `undebug all` prêt dans le presse-papiers.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show crypto ikev2 sa` (HUB-C) | Deux SA `READY`, une en DES, une en AES-256 |
| `show vpn ike sa` (VYOS) | Pair `203.0.113.2` `up` |
| `get vpn ipsec tunnel summary` (FGT) | `'HUB-C' 203.0.113.2:0 selectors(total,up): 1/1` |
| `show ip bgp` (HUB-C) | `10.20.0.0/24` via `169.254.10.2`, `10.30.0.0/24` via `169.254.20.2` |
| `ping 10.20.0.10` (PC-V) | OK, à travers HUB-C |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show crypto ikev2 sa` (HUB-C) → Deux SA `READY`, une en DES, une en AES-256
> - [ ] `show vpn ike sa` (VYOS) → Pair `203.0.113.2` `up`
> - [ ] `get vpn ipsec tunnel summary` (FGT) → `'HUB-C' 203.0.113.2:0 selectors(total,up): 1/1`
> - [ ] `show ip bgp` (HUB-C) → `10.20.0.0/24` via `169.254.10.2`, `10.30.0.0/24` via `169.254.20.2`
> - [ ] `ping 10.20.0.10` (PC-V) → OK, à travers HUB-C
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 5 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : IKEv2 et ESP entre trois constructeurs · VPN par routage (VTI Cisco, `phase1-interface` FortiGate, `vti` VyOS) · identités IKE · PFS · MTU et MSS · eBGP dans les tunnels · transit par le hub · VyOS (CLI `set` / `commit` / `save`, FRR) · dépannage croisé.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Ticket A : où regarder</summary>

Sur HUB-C : `debug crypto ikev2 protocol` et les journaux. La proposition reçue ne correspond à aucune de celles de la politique : le message parle de `NO_PROPOSAL_CHOSEN`.
</details>

<details>
<summary>Ticket B : quelle phase</summary>

L'échange IKE réussit : c'est la négociation de la SA enfant (ESP) qui échoue, car l'un exige un groupe DH pour la PFS et l'autre n'en propose pas.
</details>

## Pour aller plus loin

- Avec une licence FortiGate complète : passe le tunnel en AES-256-GCM et ajoute un tunnel direct FGT–VYOS, puis compare les chemins BGP.
- Remplace les clés par des certificats d'une autorité commune.
- Ajoute BFD sur les sessions BGP dans les tunnels.

## Questions d'entretien

1. Quels paramètres faut-il aligner pour monter IPsec entre deux constructeurs ?
2. VPN par politique ou par routage : pourquoi préférer le second en multi-constructeur ?
3. Qu'est-ce que la PFS, et quel symptôme donne un désaccord sur ce point ?
4. Pourquoi ajuster la MSS dans un tunnel ?
5. Comment éviter les boucles de routage quand on fait tourner un protocole dans un tunnel dont l'extrémité est apprise par ce même protocole ?

## Solution

[SOLUTION.md](SOLUTION.md), avec les configurations de [HUB-C](configs/solution/HUB-C.cfg), du [FortiGate](configs/solution/FGT.cfg) et de [VYOS](configs/solution/VYOS.cfg).
