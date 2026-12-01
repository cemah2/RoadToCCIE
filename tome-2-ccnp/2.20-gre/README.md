# Lab 2.20 · Tunnels GRE : routage par-dessus, routage récursif et MTU

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 2 h |
| **Blueprint** | ENCOR v1.2 2.2.b (tunnels GRE et IPsec) ; ENARSI v1.2 2.3 (GRE et mGRE, base du DMVPN) |
| **Prérequis** | Lab 1.14 (VPN IPsec), lab 2.05 (OSPF) |
| **Technologies** | Tunnel GRE point à point, OSPF dans un tunnel, routage récursif (`%TUN-5-RECURDOWN`), *underlay* et *overlay*, MTU et MSS (`ip mtu`, `ip tcp adjust-mss`), *keepalives* GRE |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Tunnel GRE point à point · OSPF dans un tunnel · routage récursif (`%TUN-5-RECURDOWN`) · *underlay* et *overlay* · MTU et MSS (`ip mtu`, `ip tcp adjust-mss`) · *keepalives* GRE
> - **Points du blueprint** : ENCOR v1.2 2.2.b (tunnels GRE et IPsec) ; ENARSI v1.2 2.3 (GRE et mGRE, base du DMVPN)
> - **Avant de commencer** : Lab 1.14 (VPN IPsec), lab 2.05 (OSPF)
> - **Au programme** : 9 tâches, 5 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 40 min · P2 ≈ 40 min · P3 ≈ 40 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [GRE et DMVPN](../../docs/fiches/dmvpn.md) · [OSPF](../../docs/fiches/ospf.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le siège et une agence sont reliés par un tunnel GRE à travers Internet, monté par un ancien administrateur. Les utilisateurs se plaignent : la liaison « tombe toutes les dix secondes », et certains sites web ne s'affichent qu'à moitié. Tu dois comprendre ce qui se passe, réparer, et rendre le tunnel robuste.

## Objectifs

- Distinguer le réseau de transport (*underlay*) du réseau logique (*overlay*).
- Diagnostiquer et corriger un routage récursif.
- Comprendre l'impact de l'encapsulation sur la MTU, et le corriger sans fragmentation.
- Détecter la panne d'un tunnel avec les *keepalives*.

## Topologie

![Topologie du lab 2.20](topology.svg)

<!-- labgen:resources:start -->
**5 nœuds** : 1 × Routeur opérateur (IOL-XE), 2 × Routeur IOL-XE 17.15, 2 × PC virtuel (VPCS)  
**RAM estimée** : ~1.8 Go · Fichier EVE : [`eve/Lab-2-20-GRE.zip`](eve/Lab-2-20-GRE.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **ISP** | Ethernet0/0 | `203.0.113.1/30` | R1 e0/1 |
| **ISP** | Ethernet0/1 | `198.51.100.1/30` | R2 e0/1 |
| **ISP** | Loopback1 | `8.8.8.8/32` | Service Internet |
| **R1** | Ethernet0/0 | `192.168.1.254/24` | PC1 eth0 |
| **R1** | Ethernet0/1 | `203.0.113.2/30` | ISP e0/0 |
| **R1** | Tunnel0 | `172.16.12.1/30` | Tunnel GRE vers R2 |
| **R2** | Ethernet0/0 | `192.168.2.254/24` | PC2 eth0 |
| **R2** | Ethernet0/1 | `198.51.100.2/30` | ISP e0/1 |
| **R2** | Tunnel0 | `172.16.12.2/30` | Tunnel GRE vers R1 |
| **PC1** | eth0 | `192.168.1.10/24` | R1 e0/0 |
| **PC2** | eth0 | `192.168.2.10/24` | R2 e0/0 |
<!-- labgen:addressing:end -->

Le tunnel GRE (non dessiné) relie R1 et R2 entre leurs adresses publiques, avec le réseau `172.16.12.0/30`.

## Mise en place

1. Importe `eve/Lab-2-20-GRE.zip` et démarre tous les nœuds.
2. Le tunnel et OSPF sont configurés tels que l'ancien administrateur les a laissés. L'opérateur ne connaît que les adresses publiques.

## Règles

- Ne modifie pas l'opérateur.
- Les réseaux publics ne doivent jamais être annoncés dans OSPF.
- MTU IP du tunnel : 1400 octets ; MSS TCP ajustée en conséquence.

## Tâches

### Partie 1 : la liaison qui tombe

**Tâche 1.** Observe la console de R1 pendant une minute. Quel message revient ? Affiche `show ip route 198.51.100.2` au moment où le tunnel est actif. Explique précisément le cycle.

**Tâche 2.** Corrige la configuration OSPF de R1 et R2. Vérifie : tunnel stable, adjacence OSPF dans le tunnel, LAN distant appris **par le tunnel**, et route vers l'adresse publique distante **par l'opérateur**.

**Tâche 3.** *(Papier)* Cite deux autres façons d'éviter le routage récursif, utiles quand on ne peut pas tout contrôler dans l'IGP.

### Partie 2 : la MTU

**Tâche 4.** Depuis PC1, pingue PC2 avec des paquets de 1500 octets et le bit *Don't Fragment* (`ping 192.168.2.10 -l 1472 -D`). Que se passe-t-il ? Quelle est la MTU IP par défaut du tunnel, et d'où vient-elle ?

**Tâche 5.** *(Papier)* Pourquoi un site web peut-il « s'afficher à moitié » à travers un tunnel, alors que les pings passent ?

**Tâche 6.** Règle la MTU IP du tunnel à 1400 et la MSS TCP à 1360. Pourquoi 1360 ? Quelle commande agit sur les paquets IP, laquelle sur les connexions TCP ?

### Partie 3 : les keepalives

**Tâche 7.** Coupe le lien entre l'opérateur et R2 **côté opérateur**. Quel est l'état de l'interface Tunnel0 sur R1 ? Combien de temps OSPF met-il à réagir ? Rétablis le lien.

**Tâche 8.** Active les *keepalives* GRE (toutes les 5 s, 3 échecs). Refais le test. Dans quel cas les *keepalives* sont-ils indispensables, alors qu'OSPF détecte déjà la panne ?

**Tâche 9.** *(Papier)* GRE ne chiffre rien. Comment protéger ce tunnel ? Qu'apporte GRE que l'IPsec seul (en mode tunnel, avec crypto map) n'apporte pas ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **GRE et DMVPN** ([fiche](../../docs/fiches/dmvpn.md))
>   - **Routage récursif** : annoncer le réseau de l'adresse de destination du tunnel **à travers** le tunnel le fait battre (`%TUN-5-RECURDOWN`) ; la route vers le pair doit toujours passer par le WAN physique (ou une front-door VRF).
>   - MTU du tunnel GRE : 1476 (24 octets d'en-tête) ; avec IPsec, descends à 1400 et `ip tcp adjust-mss 1360`.
>   - DMVPN phase 2 : les spokes doivent voir le **prochain saut d'origine** (EIGRP `no ip next-hop-self`, `no ip split-horizon`, OSPF en `broadcast` avec le hub DR, priorité 0 sur les spokes) ; en phase 3, c'est `ip nhrp redirect` (hub) + `ip nhrp shortcut` (spokes), et les résumés deviennent possibles.
>   - `ip nhrp map multicast dynamic` sur le hub et `ip nhrp map multicast <hub NBMA>` sur les spokes : sans cela, aucun Hello IGP ne traverse le mGRE.
>   - `ip nhrp network-id` identifie le nuage NHRP **localement** mais doit être cohérent dans la pratique ; et `tunnel key` doit être identique sur tous si on l'utilise (sinon les paquets sont jetés en silence).
>   - Avec IPsec sur DMVPN : `tunnel protection ipsec profile … shared` dès qu'un routeur porte deux tunnels sur la même interface source.
>   - Un spoke derrière un NAT : le hub voit son adresse NBMA traduite ; `show dmvpn detail` et `show ip nhrp` sur le hub montrent `(Claimed NBMA)` différente de l'enregistrée, c'est normal avec NAT-T.
> - **OSPF** ([fiche](../../docs/fiches/ospf.md))
>   - Adjacence bloquée en `EXSTART`/`EXCHANGE` : presque toujours un écart de **MTU** (`ip ospf mtu-ignore` masque le problème, aligne les MTU à la place).
>   - Pas de voisin du tout : zone, `hello`/`dead`, type de réseau, authentification, masque sur un réseau non-broadcast ou sous-réseau différent. `debug ip ospf adj` dit lequel.
>   - Les deux côtés d'un lien doivent avoir le **même type de réseau** (broadcast ↔ point-to-point : voisins FULL mais routes absentes à cause des LSA de type 2 incohérents).
>   - `network 10.0.0.0 0.0.0.255 area 0` utilise un masque **inversé** ; et une interface comptée dans deux `network` prend le premier qui correspond (le plus précis).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip ospf neighbor` (R1) | R2 `FULL` sur `Tunnel0` uniquement |
| `show ip route 192.168.2.0` (R1) | `O` via `172.16.12.2`, Tunnel0 |
| `show ip route 198.51.100.2` (R1) | Route par défaut statique via `203.0.113.1` |
| `show interfaces Tunnel0 \| include MTU\|Keepalive` | `ip mtu 1400` visible dans `show ip interface Tunnel0`, `Keepalive set (5 sec), retries 3` |
| `ping 192.168.2.10 -l 1372 -D` (PC1) | OK ; `-l 1373` : réponse *fragmentation needed* |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip ospf neighbor` (R1) → R2 `FULL` sur `Tunnel0` uniquement
> - [ ] `show ip route 192.168.2.0` (R1) → `O` via `172.16.12.2`, Tunnel0
> - [ ] `show ip route 198.51.100.2` (R1) → Route par défaut statique via `203.0.113.1`
> - [ ] Keepalive` → `ip mtu 1400` visible dans `show ip interface Tunnel0`, `Keepalive set (5 sec), retries 3`
> - [ ] `ping 192.168.2.10 -l 1372 -D` (PC1) → OK ; `-l 1373` : réponse *fragmentation needed*
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Tunnel GRE point à point · OSPF dans un tunnel · routage récursif (`%TUN-5-RECURDOWN`) · *underlay* et *overlay* · MTU et MSS (`ip mtu`, `ip tcp adjust-mss`) · *keepalives* GRE.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : la route vers la destination du tunnel</summary>

Pour envoyer un paquet dans le tunnel, R1 doit d'abord joindre l'adresse **de destination du tunnel**. Si la meilleure route vers cette adresse passe… par le tunnel lui-même, IOS coupe le tunnel.
</details>

<details>
<summary>Tâche 4 : le surcoût de GRE</summary>

En-tête IPv4 externe (20 octets) + en-tête GRE (4 octets) = 24 octets ajoutés à chaque paquet.
</details>

## Pour aller plus loin

- Protège le tunnel avec un profil IPsec (`tunnel protection ipsec profile`) : c'est la base du lab 2.22.
- Fais passer IPv6 dans le même tunnel GRE (`ipv6 address` sur Tunnel0) et compare avec le tunnel 6in4 du lab 2.19.
- Mets le tunnel dans une VRF de transport (*front-door VRF*) : l'underlay et l'overlay ne partagent plus aucune table.

## Questions d'entretien

1. Qu'est-ce que le routage récursif dans un tunnel ? Comment l'éviter ?
2. Pourquoi faire passer un protocole de routage dans un tunnel GRE plutôt que dans un tunnel IPsec pur ?
3. Différence entre `ip mtu` et `ip tcp adjust-mss` ?
4. Qu'est-ce que la découverte de MTU (PMTUD) ? Pourquoi est-elle souvent cassée ?
5. À quoi servent les *keepalives* GRE ?
6. Qu'est-ce qu'une *front-door VRF* ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [R1](configs/solution/R1.cfg) et [R2](configs/solution/R2.cfg).
