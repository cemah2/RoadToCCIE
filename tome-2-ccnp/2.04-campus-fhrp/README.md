# Lab 2.04 · Campus : HSRP avec suivi IP SLA, VRRPv3 et GLBP

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 3 h |
| **Blueprint** | ENCOR v1.2 3.3.c (HSRP, VRRP), 1.1.b (haute disponibilité), 4.4 (IP SLA) ; CCIE EI 4.5.a (HSRP, GLBP, VRRP) |
| **Prérequis** | Lab 1.13 (HSRP et VRRP), labs 2.02 et 2.03 |
| **Technologies** | HSRPv2, VRRPv3, GLBP (AVG, AVF, poids, partage de charge), IP SLA `icmp-echo`, objets de suivi (*track*) avec délais, alignement de la racine spanning tree sur la passerelle active, EtherChannel LACP |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : HSRPv2 · VRRPv3 · GLBP (AVG, AVF, poids, partage de charge) · IP SLA `icmp-echo` · objets de suivi (*track*) avec délais · alignement de la racine spanning tree sur la passerelle active · EtherChannel LACP
> - **Points du blueprint** : ENCOR v1.2 3.3.c (HSRP, VRRP), 1.1.b (haute disponibilité), 4.4 (IP SLA) ; CCIE EI 4.5.a (HSRP, GLBP, VRRP)
> - **Avant de commencer** : Lab 1.13 (HSRP et VRRP), labs 2.02 et 2.03
> - **Au programme** : 12 tâches, 9 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 15 min · P2 ≈ 30 min · P3 ≈ 15 min · P4 ≈ 15 min · P5 ≈ 45 min · P6 ≈ 1 h 00 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Redondance de passerelle (HSRP/VRRP/GLBP)](../../docs/fiches/fhrp.md) · [IP SLA, routes suivies et PBR](../../docs/fiches/ipsla-pbr.md) · [EtherChannel](../../docs/fiches/etherchannel.md) · [Spanning Tree](../../docs/fiches/spanning-tree.md) · [Supervision et gestion](../../docs/fiches/services-ip.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le bâtiment principal de Lyon passe à une architecture de campus classique : un cœur, deux switchs de distribution (DIST1 et DIST2) qui portent les passerelles des VLAN, des switchs d'accès de niveau 2. Trois VLAN, trois protocoles de redondance de passerelle : l'équipe veut les comparer avant de choisir un standard pour tout le campus. Au passage, le comité d'architecture exige que la perte du lien montant d'une distribution soit détectée même quand l'interface reste *up*.

## Objectifs

- Mettre en place HSRPv2, VRRPv3 et GLBP sur des SVI.
- Détecter une panne en amont avec IP SLA et un objet de suivi, et faire basculer chaque protocole.
- Comprendre le partage de charge de GLBP : AVG, AVF, poids, adresses MAC virtuelles.
- Aligner la racine spanning tree sur la passerelle active, et voir ce qui se passe quand on ne le fait pas.
- Mesurer les temps de bascule et de retour.

## Topologie

![Topologie du lab 2.04](topology.svg)

<!-- labgen:resources:start -->
**9 nœuds** : 1 × Routeur IOL-XE 17.15, 2 × Switch L3 IOL-L2-XE 17.15, 2 × Switch IOL-L2-XE 17.15, 4 × PC virtuel (VPCS)  
**RAM estimée** : ~3.0 Go · Fichier EVE : [`eve/Lab-2-04-Campus-FHRP.zip`](eve/Lab-2-04-Campus-FHRP.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **CORE** | Ethernet0/1 | `10.1.3.3/24` | DIST1 e0/0 |
| **CORE** | Ethernet0/2 | `10.2.3.3/24` | DIST2 e0/0 |
| **DIST1** | Ethernet0/0 | `10.1.3.1/24` | CORE e0/1 |
| **DIST1** | Ethernet0/1 | - | DIST2 e0/1 |
| **DIST1** | Ethernet0/2 | - | DIST2 e0/2 |
| **DIST1** | Ethernet1/0 | - | ASW1 e0/1 |
| **DIST1** | Ethernet1/1 | - | ASW2 e0/1 |
| **DIST2** | Ethernet0/0 | `10.2.3.2/24` | CORE e0/2 |
| **DIST2** | Ethernet0/1 | - | DIST1 e0/1 |
| **DIST2** | Ethernet0/2 | - | DIST1 e0/2 |
| **DIST2** | Ethernet1/0 | - | ASW1 e0/2 |
| **DIST2** | Ethernet1/1 | - | ASW2 e0/2 |
| **ASW1** | Ethernet0/1 | - | DIST1 e1/0 |
| **ASW1** | Ethernet0/2 | - | DIST2 e1/0 |
| **ASW1** | Ethernet1/0 | - | PC1 eth0 |
| **ASW1** | Ethernet1/1 | - | PC2 eth0 |
| **ASW2** | Ethernet0/1 | - | DIST1 e1/1 |
| **ASW2** | Ethernet0/2 | - | DIST2 e1/1 |
| **ASW2** | Ethernet1/0 | - | PC3 eth0 |
| **ASW2** | Ethernet1/1 | - | PC4 eth0 |
| **PC1** | eth0 | `10.1.10.10/24` | ASW1 e1/0 |
| **PC2** | eth0 | `10.1.20.10/24` | ASW1 e1/1 |
| **PC3** | eth0 | `10.1.30.10/24` | ASW2 e1/0 |
| **PC4** | eth0 | `10.1.30.11/24` | ASW2 e1/1 |
<!-- labgen:addressing:end -->

| VLAN | Réseau | DIST1 | DIST2 | Passerelle virtuelle | Protocole | Active visée |
|---|---|---|---|---|---|---|
| 10 UTILISATEURS | `10.1.10.0/24` | .252 | .253 | .254 | HSRPv2, groupe 10 | DIST1 |
| 20 VOIX | `10.1.20.0/24` | .252 | .253 | .254 | VRRPv3, groupe 20 | DIST2 |
| 30 INVITES | `10.1.30.0/24` | .252 | .253 | .254 | GLBP, groupe 30 | Les deux (AVG : DIST1) |
| 99 MGMT | `10.1.99.0/24` | .252 | .253 | - | Voisinage OSPF entre distributions | - |

Loopback0 : DIST1 `10.255.0.1`, DIST2 `10.255.0.2`, CORE `10.255.0.3`. CORE porte aussi `8.8.8.8/32`, qui simule Internet.

## Mise en place

1. Importe `eve/Lab-2-04-Campus-FHRP.zip` et démarre tous les nœuds.
2. Le niveau 2 (VLAN, trunks, Po1 en LACP), les SVI et OSPF sont en place. Aucune passerelle virtuelle n'existe : les PC, configurés avec la passerelle `.254`, ne sortent pas de leur VLAN.
3. GLBP n'existe pas sur tous les switchs Cisco. Si ton image IOL-L2 refuse les commandes `glbp`, note-le dans les [points à vérifier](../../docs/points-a-verifier.md) et fais la partie 5 en lecture, avec la solution.

## Règles

- DIST1 est la passerelle principale des VLAN 10 et 30 et l'AVG de GLBP ; DIST2 celle du VLAN 20.
- Priorités : 110 pour la principale, 100 (défaut) pour l'autre. Décrément de suivi : 20 pour HSRP et VRRP, 30 pour le poids GLBP.
- La perte du lien montant est détectée par un ping toutes les 5 s vers l'adresse de CORE sur ce lien.

## Tâches

### Partie 1 : l'existant

**Tâche 1.** Vérifie Po1, les voisinages OSPF (combien par distribution ?) et la table de routage de DIST1 vers `8.8.8.8`. Qui est racine spanning tree des VLAN 10, 20 et 30, et pourquoi ?

### Partie 2 : suivi de la liaison montante

**Tâche 2.** Sur chaque distribution, crée une sonde IP SLA qui pingue toutes les 5 s l'adresse de CORE sur le lien montant, depuis `Ethernet0/0`. Crée l'objet de suivi 1 sur l'accessibilité de cette sonde, avec un délai de 5 s à la baisse et de 10 s à la hausse.

**Tâche 3.** *(Papier)* Pourquoi suivre une sonde plutôt que l'état de l'interface `Ethernet0/0` ? Donne deux pannes réelles que le suivi d'interface ne verrait pas.

### Partie 3 : HSRP sur le VLAN 10

**Tâche 4.** Configure HSRPv2, groupe 10, adresse `10.1.10.254`. DIST1 actif, préemption avec un délai minimal de 30 s, suivi de l'objet 1. DIST2 en préemption simple. Vérifie avec `show standby brief` et note l'adresse MAC virtuelle.

### Partie 4 : VRRPv3 sur le VLAN 20

**Tâche 5.** Configure VRRPv3, groupe 20, adresse `10.1.20.254`, DIST2 maître avec suivi de l'objet 1. Quelle commande globale faut-il d'abord ? La préemption est-elle active par défaut ?

### Partie 5 : GLBP sur le VLAN 30

**Tâche 6.** Configure GLBP, groupe 30, adresse `10.1.30.254`. DIST1 AVG (priorité 110, préemption), répartition en *round-robin*. Poids : 100, seuil bas 75, seuil haut 90, décrément de 30 sur l'objet 1, sur les deux distributions.

**Tâche 7.** Sur PC3 et PC4, pingue `8.8.8.8`, puis affiche la table ARP (`arp`). Quelles adresses MAC ont-ils reçues pour `.254` ? Quel switch répond à chacune ? Explique le rôle de l'AVG et des AVF.

**Tâche 8.** Sur ASW2, par quel port partent les trames vers chacune des deux adresses MAC virtuelles ? Qu'en penses-tu ?

### Partie 6 : alignement et bascule

**Tâche 9.** Aligne le spanning tree : DIST1 racine (4096) des VLAN 10, 30, 99 et 999, et secours (8192) du VLAN 20 ; l'inverse pour DIST2. Protège les ports qui descendent vers l'accès avec Root Guard.

**Tâche 10.** Lance un ping continu vers `8.8.8.8` sur PC1, PC2, PC3 et PC4. Puis simule une panne **en amont** de DIST1 : `shutdown` sur CORE e0/1 **seulement** (DIST1 e0/0 reste *up*). Pour chaque VLAN, qui est passerelle, combien de pings sont perdus, et pourquoi ?

**Tâche 11.** Que se passe-t-il pour le routage de DIST1 pendant les 40 premières secondes ? Pourquoi cela n'a-t-il plus d'importance pour les PC une fois la bascule faite ?

**Tâche 12.** Rétablis CORE e0/1. Dans quel ordre et après combien de temps chaque protocole revient-il à son état nominal ? Pourquoi un délai de préemption ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Redondance de passerelle (HSRP/VRRP/GLBP)** ([fiche](../../docs/fiches/fhrp.md))
>   - Sans `preempt`, le routeur de priorité la plus haute ne reprend **pas** la main après son retour : HSRP n'est pas préemptif par défaut (VRRP l'est).
>   - Le `track` doit **décrémenter** la priorité en dessous de celle du secondaire : priorité 110 moins décrément 10 = 100 = priorité par défaut du voisin, égalité résolue par l'adresse IP la plus haute, pas forcément celui que tu veux.
>   - HSRPv1 et HSRPv2 ne se parlent pas (adresses multicast et plages de groupes différentes) : même version des deux côtés.
>   - Si STP ne fait pas racine le même switch que le routeur HSRP actif, le trafic fait un détour par le lien inter-cœurs : aligne racine STP et priorité HSRP par VLAN.
>   - Avec HSRP, l'ARP de la passerelle virtuelle renvoie l'adresse MAC virtuelle `0000.0c07.acXX` : si les hôtes voient une MAC physique, le groupe n'est pas actif sur ce VLAN.
>   - `standby 1 timers msec 200 msec 750` est nécessaire pour une convergence inférieure à la seconde ; les temporisateurs par défaut (3 s / 10 s) donnent 10 s de coupure.
> - **IP SLA, routes suivies et PBR** ([fiche](../../docs/fiches/ipsla-pbr.md))
>   - `ip sla schedule 1 life forever start-time now` : sans la planification, la sonde est définie mais ne s'exécute jamais (`show ip sla statistics` à `0`).
>   - La sonde doit **sortir par le lien surveillé** : précise `source-interface`/`source-ip` et, si besoin, une route statique /32 vers la cible via ce lien, sinon elle emprunte le meilleur chemin et ne détecte rien.
>   - `track 1 ip sla 1 reachability` (et non `state`) pour une sonde ICMP ; et ajoute `delay down 10 up 30` pour éviter le battement.
>   - Une route statique suivie (`ip route … track 1`) disparaît quand le track tombe : la route flottante doit exister avec une distance plus grande, sinon trou noir.
> - **EtherChannel** ([fiche](../../docs/fiches/etherchannel.md))
>   - `active`/`active` ou `active`/`passive` pour LACP, `desirable`/`auto` pour PAgP ; `on` des deux côtés seulement, et jamais `on` face à un protocole : le lien monte d'un côté et boucle.
>   - Tous les ports membres doivent être identiques : vitesse, duplex, mode trunk/access, VLAN natif, liste de VLAN autorisés. Un écart suspend le port (`show etherchannel summary`, drapeau `s`).
>   - Configure le `port-channel` (trunk, VLAN) sur l'interface logique **après** sa création ; une configuration posée sur un seul membre avant le `channel-group` crée l'incohérence.
>   - En L3, `no switchport` sur les membres **avant** `channel-group`, puis l'adresse IP sur le port-channel, jamais sur un membre.
> - **Spanning Tree** ([fiche](../../docs/fiches/spanning-tree.md))
>   - `spanning-tree portfast` sur un port vers un autre switch crée une boucle temporaire ; associe toujours PortFast à BPDU Guard (`spanning-tree portfast bpduguard default`).
>   - Un port mis en `err-disabled` par BPDU Guard ne revient pas seul : `shutdown` / `no shutdown` ou `errdisable recovery cause bpduguard`.
>   - La priorité de pont se règle par multiples de 4096 ; `spanning-tree vlan 10 root primary` recalcule la priorité **à l'instant t** et ne protège pas contre un futur switch de priorité plus basse : préfère Root Guard sur les ports vers l'accès.
>   - En MST, région = nom + révision + **table VLAN→instance** identiques ; une seule différence (même un VLAN non utilisé) crée deux régions. Vérifie `show spanning-tree mst configuration` et son *digest*.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip sla statistics` | `Latest operation return code: OK` |
| `show track 1` | `Reachability is Up`, délais 5 et 10 s |
| `show standby brief` (DIST1) | `Vl10  10  110 P Active  local  10.1.10.253  10.1.10.254` |
| `show vrrp brief` (DIST2) | Groupe 20, `MASTER`, priorité 110 |
| `show glbp brief` (DIST1) | AVG `Active` ; deux forwarders, chacun `Active` sur un switch |
| `arp` (PC3 et PC4) | Deux adresses `0007.b400.1e0x` différentes |
| `show spanning-tree root` (ASW1) | Racine DIST1 pour 10/30/99/999, DIST2 pour 20 |
| Après la panne : `show standby brief` (DIST2) | `Active`, DIST1 à 90 |
| Après la panne : `show glbp` (DIST2) | Les deux forwarders actifs sur DIST2 |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip sla statistics` → `Latest operation return code: OK`
> - [ ] `show track 1` → `Reachability is Up`, délais 5 et 10 s
> - [ ] `show standby brief` (DIST1) → `Vl10  10  110 P Active  local  10.1.10.253  10.1.10.254`
> - [ ] `show vrrp brief` (DIST2) → Groupe 20, `MASTER`, priorité 110
> - [ ] `show glbp brief` (DIST1) → AVG `Active` ; deux forwarders, chacun `Active` sur un switch
> - [ ] `arp` (PC3 et PC4) → Deux adresses `0007.b400.1e0x` différentes
> - [ ] `show spanning-tree root` (ASW1) → Racine DIST1 pour 10/30/99/999, DIST2 pour 20
> - [ ] Après la panne : `show standby brief` (DIST2) → `Active`, DIST1 à 90
> - [ ] Après la panne : `show glbp` (DIST2) → Les deux forwarders actifs sur DIST2
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : HSRPv2 · VRRPv3 · GLBP (AVG, AVF, poids, partage de charge) · IP SLA `icmp-echo` · objets de suivi (*track*) avec délais · alignement de la racine spanning tree sur la passerelle active · EtherChannel LACP.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 2 : la sonde et le suivi</summary>

`ip sla 1`, `icmp-echo <adresse> source-interface <if>`, `frequency 5`, puis `ip sla schedule 1 life forever start-time now`. Ensuite `track 1 ip sla 1 reachability`, avec `delay down … up …`.
</details>

<details>
<summary>Tâche 5 : VRRPv3</summary>

Les commandes VRRPv3 ne sont disponibles qu'après `fhrp version vrrp v3`. La configuration se fait dans un sous-mode : `vrrp 20 address-family ipv4`.
</details>

<details>
<summary>Tâche 6 : le poids de GLBP</summary>

Le poids décide si un switch peut être **AVF** (transmettre). Sous le seuil bas, il cesse de transmettre ; il ne reprend qu'au-dessus du seuil haut. La priorité, elle, décide de l'**AVG**. Le suivi agit sur le poids, pas sur la priorité.
</details>

<details>
<summary>Tâche 8 : GLBP et spanning tree</summary>

Regarde `show spanning-tree vlan 30` et `show mac address-table vlan 30` sur ASW2.
</details>

## Pour aller plus loin

- Ajoute BFD sur les liens montants (lab 2.11) : le routage de DIST1 converge alors aussi vite que les passerelles.
- Fais la même chose en IPv6 : HSRPv2 et VRRPv3 savent gérer IPv6.
- Remplace les liens montants des switchs d'accès par des liens routés (accès en niveau 3) : il n'y a plus besoin de FHRP ni de spanning tree vers l'accès.

## Questions d'entretien

1. Compare HSRP, VRRP et GLBP : standard, rôles, adresses MAC virtuelles, partage de charge.
2. Pourquoi la préemption n'est-elle pas active par défaut en HSRP ? Pourquoi un délai ?
3. À quoi sert IP SLA dans une architecture de campus ?
4. Pourquoi aligner la racine spanning tree sur la passerelle active ?
5. Dans quelle topologie GLBP a-t-il un vrai intérêt ?
6. Comment répartir la charge avec HSRP ou VRRP, qui n'ont qu'un routeur actif par groupe ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [DIST1](configs/solution/DIST1.cfg), [DIST2](configs/solution/DIST2.cfg), [ASW1](configs/solution/ASW1.cfg), [ASW2](configs/solution/ASW2.cfg) et [CORE](configs/solution/CORE.cfg).
