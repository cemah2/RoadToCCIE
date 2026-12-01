# Lab 2.33 · Segmentation : VRF-Lite, routeur de fusion et pare-feu à zones

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h |
| **Blueprint** | ENCOR v1.2 2.2.a (VRF), 5.4 (conception de la sécurité : défense contre les menaces, sécurité des terminaux, NGFW, TrustSec, MACsec) |
| **Prérequis** | Lab 2.12 (VRF-Lite), lab 2.29 (ACL), lab 2.32 (ISE) |
| **Technologies** | Macro-segmentation par VRF-Lite, VLAN de transit, routeur de fusion, pare-feu à zones d'IOS-XE (ZBFW : `zone security`, `zone-pair`, `class-map type inspect`, `inspect`, `drop log`), NAT avec zones, micro-segmentation (TrustSec : SGT, SGACL, SXP), MACsec |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Macro-segmentation par VRF-Lite · VLAN de transit · routeur de fusion · pare-feu à zones d'IOS-XE (ZBFW : `zone security`, `zone-pair`, `class-map type inspect`, `inspect`, `drop log`) · NAT avec zones · micro-segmentation (TrustSec : SGT, SGACL, SXP) · MACsec
> - **Points du blueprint** : ENCOR v1.2 2.2.a (VRF), 5.4 (conception de la sécurité : défense contre les menaces, sécurité des terminaux, NGFW, TrustSec, MACsec)
> - **Avant de commencer** : Lab 2.12 (VRF-Lite), lab 2.29 (ACL), lab 2.32 (ISE)
> - **Au programme** : 12 tâches, 5 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 40 min · P2 ≈ 1 h 00 · P3 ≈ 1 h 20 · P4 ≈ 1 h 00 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [VRF-Lite et segmentation](../../docs/fiches/vrf.md) · [Pare-feu (ASA, FortiGate)](../../docs/fiches/parefeu.md) · [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [NAT / PAT](../../docs/fiches/nat.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Au siège de NetCorp, le switch de distribution route tous les VLAN entre eux : une caméra de surveillance (souvent mal mise à jour) peut joindre les postes des employés, et un invité peut atteindre l'intranet. L'équipe sécurité impose une segmentation en deux niveaux :

- **macro-segmentation** : chaque population dans sa propre VRF, sans aucune route vers les autres ;
- **contrôle des échanges** : tout passage d'une VRF à une autre, ou vers les serveurs et Internet, traverse un **routeur de fusion** qui applique une politique de pare-feu à états.

## Objectifs

- Mesurer ce que permet un réseau « plat ».
- Isoler les populations avec VRF-Lite et un routeur de fusion.
- Écrire une matrice de flux et la traduire en pare-feu à zones.
- Situer TrustSec, MACsec et les pare-feu de nouvelle génération dans une architecture de segmentation.

## Topologie

![Topologie du lab 2.33](topology.svg)

<!-- labgen:resources:start -->
**8 nœuds** : 3 × PC virtuel (VPCS), 1 × Switch L3 IOL-L2-XE 17.15, 1 × Catalyst 8000V 17.9.4a, 1 × Routeur opérateur (IOL-XE), 2 × Serveur simulé (IOL-XE)  
**RAM estimée** : ~6.4 Go · Fichier EVE : [`eve/Lab-2-33-Segmentation.zip`](eve/Lab-2-33-Segmentation.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **PC-EMP** | eth0 | - | DIST e0/1 |
| **CAM** | eth0 | - | DIST e0/2 |
| **GUEST** | eth0 | - | DIST e0/3 |
| **DIST** | Ethernet0/0 | - | FUSION Gi1 |
| **DIST** | Ethernet0/1 | - | PC-EMP eth0 |
| **DIST** | Ethernet0/2 | - | CAM eth0 |
| **DIST** | Ethernet0/3 | - | GUEST eth0 |
| **DIST** | Vlan10 | `10.1.10.254/24` | VRF EMPLOYES |
| **DIST** | Vlan30 | `10.1.30.254/24` | VRF IOT |
| **DIST** | Vlan40 | `10.1.40.254/24` | VRF INVITES |
| **DIST** | Vlan101 | `172.16.1.1/30` | VRF EMPLOYES → FUSION |
| **DIST** | Vlan102 | `172.16.1.5/30` | VRF IOT → FUSION |
| **DIST** | Vlan103 | `172.16.1.9/30` | VRF INVITES → FUSION |
| **FUSION** | GigabitEthernet1 | - | DIST e0/0 |
| **FUSION** | GigabitEthernet1.101 | `172.16.1.2/30` | Zone EMPLOYES |
| **FUSION** | GigabitEthernet1.102 | `172.16.1.6/30` | Zone IOT |
| **FUSION** | GigabitEthernet1.103 | `172.16.1.10/30` | Zone INVITES |
| **FUSION** | GigabitEthernet2 | `10.1.50.254/24` | SERVEURS (réseau) |
| **FUSION** | GigabitEthernet3 | `203.0.113.2/30` | ISP e0/0 |
| **ISP** | Ethernet0/0 | `203.0.113.1/30` | FUSION Gi3 |
| **ISP** | Loopback0 | `8.8.8.8/32` | Serveur Internet |
| **SRV** | Ethernet0/0 | `10.1.50.10/24` | SERVEURS (réseau) |
| **NVR** | Ethernet0/0 | `10.1.50.20/24` | SERVEURS (réseau) |
<!-- labgen:addressing:end -->

| VRF (DIST) | VLAN utilisateurs | VLAN de transit | Zone (FUSION) |
|---|---|---|---|
| `EMPLOYES` | 10 : `10.1.10.0/24` | 101 : `172.16.1.0/30` | `Z-EMPLOYES` |
| `IOT` | 30 : `10.1.30.0/24` | 102 : `172.16.1.4/30` | `Z-IOT` |
| `INVITES` | 40 : `10.1.40.0/24` | 103 : `172.16.1.8/30` | `Z-INVITES` |
| – | Serveurs : `10.1.50.0/24` | – | `Z-SERVEURS` |
| – | Internet | – | `Z-INTERNET` |

## Mise en place

1. Importe `eve/Lab-2-33-Segmentation.zip` et démarre tous les nœuds (FUSION est un Catalyst 8000V : cinq minutes).
2. Aujourd'hui, DIST route les trois VLAN dans sa table globale et sort par le VLAN 101 ; FUSION fait la NAT vers Internet.
3. Si FUSION refuse les commandes `zone security`, vérifie le niveau de licence (`show license summary`) et passe en `license boot level network-advantage`, puis recharge.

## Règles : la matrice de flux

| Source ↓ / Destination → | Employés | Caméras | Invités | Serveurs | Internet |
|---|---|---|---|---|---|
| **Employés** | – | ✗ | ✗ | Web, DNS, *ping* | Tout (TCP, UDP, ICMP) |
| **Caméras** | ✗ | – | ✗ | Seulement l'enregistreur `10.1.50.20`, TCP 554 et 443 | ✗ |
| **Invités** | ✗ | ✗ | – | ✗ | Web, DNS, *ping* |
| **Serveurs** | ✗ (réponses seulement) | ✗ | ✗ | – | ✗ |

Tout refus est journalisé. Les réponses aux flux autorisés passent automatiquement (pare-feu à états).

## Tâches

### Partie 1 : le réseau plat

**Tâche 1.** Remplis la colonne « Avant » du tableau de tests ci-dessous. Avec VPCS, `ping <adresse> -P 6 -p <port>` envoie un segment TCP SYN : une réponse (SYN-ACK ou RST) prouve que le paquet est passé ; un délai dépassé, qu'il a été bloqué.

| Test | Commande | Avant | Après |
|---|---|---|---|
| Employé → intranet (web) | `ping 10.1.50.10 -P 6 -p 80` (PC-EMP) | | |
| Employé → intranet (Telnet) | `ping 10.1.50.10 -P 6 -p 23` (PC-EMP) | | |
| Employé → Internet | `ping 8.8.8.8` (PC-EMP) | | |
| Caméra → employé | `ping 10.1.10.11` (CAM) | | |
| Caméra → enregistreur (RTSP) | `ping 10.1.50.20 -P 6 -p 554` (CAM) | | |
| Caméra → intranet | `ping 10.1.50.10 -P 6 -p 80` (CAM) | | |
| Caméra → Internet | `ping 8.8.8.8` (CAM) | | |
| Invité → Internet | `ping 8.8.8.8` puis `ping 8.8.8.8 -P 6 -p 80` (GUEST) | | |
| Invité → intranet | `ping 10.1.50.10 -P 6 -p 80` (GUEST) | | |
| Invité → employé | `ping 10.1.10.11` (GUEST) | | |

**Tâche 2.** *(Papier)* Quelle est la différence entre macro-segmentation et micro-segmentation ? Pourquoi une ACL sur les SVI de DIST ne suffirait-elle pas à long terme ?

### Partie 2 : VRF-Lite et routeur de fusion

**Tâche 3.** Sur DIST, crée les trois VRF, place chaque SVI d'utilisateurs et chaque SVI de transit dans sa VRF, et ajoute une route par défaut par VRF vers FUSION. Que se passe-t-il pour l'adresse IP d'une SVI quand tu la places dans une VRF ?

**Tâche 4.** Sur FUSION, crée les sous-interfaces de transit manquantes et remplace la route `10.1.0.0/16` par une route par sous-réseau. FUSION reste dans la table globale : pourquoi l'appelle-t-on « routeur de fusion » ?

**Tâche 5.** Recommence le test « Caméra → employé », avec un `trace 10.1.10.11` depuis CAM. Le trafic passe-t-il encore ? Par où ? Qu'a-t-on gagné, et que manque-t-il ?

### Partie 3 : le pare-feu à zones

**Tâche 6.** Sur FUSION, crée les cinq zones et place chaque interface dans sa zone. Sans aucune autre configuration, que deviennent les flux entre les zones ? Et le trafic destiné à FUSION lui-même ?

**Tâche 7.** Traduis la matrice de flux : des `class-map type inspect` (web et DNS ; tout ; caméra vers l'enregistreur), des `policy-map type inspect` (avec `inspect` pour ce qui est autorisé et `drop log` pour le reste), et une `zone-pair` par flux autorisé.

**Tâche 8.** Remplis la colonne « Après » du tableau de tests. Pendant un test autorisé, lis `show policy-map type inspect zone-pair sessions`. Pendant un test refusé, lis les journaux de FUSION.

**Tâche 9.** *(Papier)* Pourquoi n'a-t-on pas besoin d'une `zone-pair` des serveurs vers les employés ? Quelle est la différence entre les actions `inspect`, `pass` et `drop` ? Que faudrait-il pour protéger FUSION lui-même (zone `self`) ?

### Partie 4 : au-delà du pare-feu

**Tâche 10.** *(Papier : TrustSec)* La VRF isole des populations entières. Comment TrustSec permet-il d'aller plus loin, à l'intérieur d'une même VRF ? Explique SGT, SGACL, la propagation (*inline tagging*, SXP) et le rôle d'ISE. Comment ISE aurait-il pu attribuer une SGT à `claire` au lab 2.32 ?

**Tâche 11.** *(Papier : MACsec)* Que chiffre MACsec, et entre quels équipements ? Quel est le rôle de MKA ? Pourquoi ne remplace-t-il pas IPsec ?

**Tâche 12.** *(Papier : conception)* Qu'apporte un pare-feu de nouvelle génération (NGFW) par rapport au ZBFW de ce lab ? Où placerais-tu, dans l'architecture de NetCorp, la protection DNS (type Umbrella), l'analyse des flux NetFlow (lab 2.26), la protection des terminaux (EDR) et la posture d'ISE ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **VRF-Lite et segmentation** ([fiche](../../docs/fiches/vrf.md))
>   - Attribuer une interface à une VRF (`vrf forwarding`) **efface son adresse IP** : remets-la juste après, dans la même session.
>   - Chaque protocole doit être lancé dans la VRF : `router ospf 2 vrf CLIENT`, `address-family ipv4 vrf CLIENT` en BGP/EIGRP ; un `network` dans le processus global ne voit pas les interfaces de la VRF.
>   - `ping`, `traceroute`, `telnet`, `show ip route` : tous ont besoin de `vrf NOM` ; un ping sans VRF qui échoue ne prouve rien.
>   - La fuite de routes par `route-target import/export` n'a d'effet que si BGP est configuré avec les `address-family ipv4 vrf` concernées, même sans voisin ; sinon utilise des routes statiques inter-VRF (`ip route vrf A … <next-hop> global`).
>   - Pare-feu à zones : tout trafic entre deux zones sans `zone-pair` est **jeté** ; le trafic vers le routeur lui-même (zone `self`) est permis par défaut jusqu'à ce qu'une zone-pair l'implique.
>   - Une interface sans zone ne parle pas à une interface avec zone, même sans politique : affecte toutes les interfaces concernées.
> - **Pare-feu (ASA, FortiGate)** ([fiche](../../docs/fiches/parefeu.md))
>   - Sur l'ASA, le trafic d'un niveau de sécurité élevé vers un niveau bas passe sans ACL, l'inverse est bloqué ; dès qu'une ACL est appliquée en entrée d'une interface, elle **remplace** la règle de niveau (et le `deny any` implicite).
>   - `same-security-traffic permit inter-interface` est nécessaire entre deux interfaces de même niveau ; `intra-interface` pour le *hairpin* (VPN vers VPN).
>   - Le NAT ASA 8.3+ se dépanne dans l'ordre des sections (manuel, objet auto, manuel après) : `packet-tracer input inside tcp 10.1.1.10 1234 8.8.8.8 80` répond en une commande ; apprends-le par cœur.
>   - ICMP n'est pas inspecté par défaut sur l'ASA : les pings sortent mais les réponses sont bloquées sans `inspect icmp` dans la politique globale.
> - **VLAN et trunks** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Un port en `switchport mode dynamic auto` des deux côtés ne formera **jamais** de trunk : au moins un côté doit être `desirable` ou `trunk`. Vérifie avec `show interfaces trunk`, pas seulement `show vlan`.
>   - Le VLAN natif doit être identique aux deux extrémités d'un trunk (`%CDP-4-NATIVE_VLAN_MISMATCH`) ; sinon le trafic non étiqueté change de VLAN en silence.
>   - Un VLAN qui n'existe pas dans la base du switch n'est pas transporté même s'il est autorisé sur le trunk : `show vlan brief` avant `show interfaces trunk`.
>   - `switchport trunk allowed vlan 10` **remplace** la liste ; pour ajouter, c'est `allowed vlan add 10`. Erreur classique qui coupe tous les autres VLAN.
> - **NAT / PAT** ([fiche](../../docs/fiches/nat.md))
>   - Sans `ip nat inside` **et** `ip nat outside` sur les bonnes interfaces, la règle existe mais rien n'est traduit : `show ip nat statistics` montre les interfaces.
>   - L'ACL du NAT décrit le trafic à traduire : avec `permit ip any any`, le trafic entre LAN internes passe aussi par le NAT ; exclure les réseaux internes (`deny`) avant le `permit`.
>   - `ip nat inside source list 1 interface e0/0 overload` : sans `overload`, un seul hôte à la fois sort (NAT dynamique un pour un sur une adresse).
>   - Une traduction en cours bloque la suppression de la règle (`%Dynamic mapping in use`) : `clear ip nat translation *` d'abord.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip route vrf IOT` (DIST) | Le réseau `10.1.30.0/24`, le transit et la route par défaut, **rien d'autre** |
| `show zone security` (FUSION) | Cinq zones, chacune avec son interface |
| `show zone-pair security` (FUSION) | Quatre paires : EMP→SRV, EMP→NET, IOT→SRV, INV→NET |
| `show policy-map type inspect zone-pair sessions` (FUSION) | Sessions établies pendant les tests autorisés |
| Tableau de tests | Colonne « Après » conforme à la matrice de flux |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip route vrf IOT` (DIST) → Le réseau `10.1.30.0/24`, le transit et la route par défaut, rien d'autre
> - [ ] `show zone security` (FUSION) → Cinq zones, chacune avec son interface
> - [ ] `show zone-pair security` (FUSION) → Quatre paires : EMP→SRV, EMP→NET, IOT→SRV, INV→NET
> - [ ] `show policy-map type inspect zone-pair sessions` (FUSION) → Sessions établies pendant les tests autorisés
> - [ ] Tableau de tests → Colonne « Après » conforme à la matrice de flux
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Macro-segmentation par VRF-Lite · VLAN de transit · routeur de fusion · pare-feu à zones d'IOS-XE (ZBFW : `zone security`, `zone-pair`, `class-map type inspect`, `inspect`, `drop log`) · NAT avec zones · micro-segmentation (TrustSec : SGT, SGACL, SXP) · MACsec.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 3 : l'adresse disparaît</summary>

`vrf forwarding` efface la configuration IP de l'interface : il faut la ressaisir après.
</details>

<details>
<summary>Tâche 6 : les règles implicites du ZBFW</summary>

Entre deux zones sans `zone-pair`, tout est refusé. Entre une interface dans une zone et une interface sans zone, aussi. Le trafic vers et depuis le routeur (zone `self`) est autorisé tant qu'aucune `zone-pair` ne l'implique.
</details>

## Pour aller plus loin

- Remplace les routes statiques entre DIST et FUSION par OSPF ou BGP par VRF, et filtre ce que chaque VRF apprend.
- Protège le plan de gestion de FUSION avec des `zone-pair` vers la zone `self`.
- Avec ISE (lab 2.32), attribue une SGT aux employés et aux caméras, et lis la matrice TrustSec d'ISE.
- Remplace FUSION par un FortiGate (lab 3.03) : mêmes zones, mêmes règles.

## Questions d'entretien

1. Qu'est-ce que VRF-Lite ? Différence avec MPLS L3VPN ?
2. Qu'est-ce qu'un routeur de fusion ?
3. Comment fonctionne un pare-feu à états ?
4. Que se passe-t-il entre deux zones sans `zone-pair` ?
5. Qu'est-ce qu'une SGT ? Pourquoi est-elle plus souple qu'une ACL par adresse ?
6. Différence entre MACsec et IPsec ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [DIST](configs/solution/DIST.cfg) et [FUSION](configs/solution/FUSION.cfg).
