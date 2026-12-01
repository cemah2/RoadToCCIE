# Lab 4.13 · Haute disponibilité et convergence : HSRP rapide, BFD, LFA et BGP PIC

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 4 h |
| **Blueprint** | CCIE EI v1.1 1.4, 1.5 (convergence BGP), 4.5 (redondance de passerelle), ENARSI 1.10, ENCOR 3.3.c |
| **Prérequis** | Labs 2.04, 4.01, 4.03 |
| **Technologies** | Mesure de la convergence (IP SLA `udp-jitter` à 50 paquets/s), HSRP en millisecondes et délai de préemption, suivi d'objets (liste booléenne), BFD pour OSPF et eBGP, temporisations SPF et LSA, LFA (*IP FRR*) par préfixe, BGP PIC Edge (`additional-paths install`, `advertise-best-external`), redémarrage gracieux (papier) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Mesure de la convergence (IP SLA `udp-jitter` à 50 paquets/s) · HSRP en millisecondes et délai de préemption · suivi d'objets (liste booléenne) · BFD pour OSPF et eBGP · temporisations SPF et LSA · LFA (*IP FRR*) par préfixe · BGP PIC Edge (`additional-paths install`, `advertise-best-external`) · redémarrage gracieux (papier)
> - **Points du blueprint** : CCIE EI v1.1 1.4, 1.5 (convergence BGP), 4.5 (redondance de passerelle), ENARSI 1.10, ENCOR 3.3.c
> - **Avant de commencer** : Labs 2.04, 4.01, 4.03
> - **Au programme** : 8 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 30 min · P2 ≈ 30 min · P3 ≈ 1 h 00 · P4 ≈ 1 h 00 · P5 ≈ 1 h 00 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Haute disponibilité et convergence](../../docs/fiches/fhrp.md) · [BGP](../../docs/fiches/bgp.md) · [OSPF](../../docs/fiches/ospf.md) · [IP SLA, routes suivies et PBR](../../docs/fiches/ipsla-pbr.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

L'application métier, hébergée chez un hébergeur (H2), coupe ses sessions après deux secondes sans réponse. Le réseau de l'agence est redondant partout : deux passerelles, deux routeurs de cœur, deux liens vers l'hébergeur. Et pourtant, chaque panne coupe l'application, parfois plusieurs minutes. Objectif : **moins d'une seconde d'interruption** pour toute panne simple.

Particularité utile : dans EVE, quand une interface IOL est arrêtée, l'interface d'en face reste `up` (comme derrière un commutateur ou un transport opérateur). La détection repose donc sur les protocoles, pas sur la perte de porteuse.

## Règles

- **ISP** est l'hébergeur : BFD est déjà actif de son côté ; n'y touche pas.
- Les pannes se simulent par `shutdown` sur **un seul** côté du lien.
- Pas de route statique (hormis l'ancre BGP de C1 et C2, déjà en place).

## Topologie

![Topologie du lab 4.13](topology.svg)

<!-- labgen:resources:start -->
**8 nœuds** : 6 × Routeur IOL-XE 17.15, 1 × Switch IOL-L2-XE 17.15, 1 × Routeur opérateur (IOL-XE)  
**RAM estimée** : ~4.7 Go · Fichier EVE : [`eve/Lab-4-13-HA-Convergence.zip`](eve/Lab-4-13-HA-Convergence.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **H1** | Ethernet0/0 | - | SW e0/0 |
| **H1** | Ethernet0/0 | `10.1.10.10/24` | Hôte de mesure |
| **SW** | Ethernet0/0 | - | H1 e0/0 |
| **SW** | Ethernet0/1 | - | G1 e0/2 |
| **SW** | Ethernet0/2 | - | G2 e0/2 |
| **G1** | Ethernet0/0 | `10.1.0.1/30` | C1 e0/0 |
| **G1** | Ethernet0/1 | `10.1.0.5/30` | C2 e0/1 |
| **G1** | Ethernet0/2 | - | SW e0/1 |
| **G1** | Ethernet0/2 | `10.1.10.2/24` | LAN (VIP 10.1.10.1) |
| **G1** | Loopback0 | `10.1.255.1/32` | Router-ID |
| **G2** | Ethernet0/0 | `10.1.0.9/30` | C2 e0/0 |
| **G2** | Ethernet0/1 | `10.1.0.13/30` | C1 e0/1 |
| **G2** | Ethernet0/2 | - | SW e0/2 |
| **G2** | Ethernet0/2 | `10.1.10.3/24` | LAN (VIP 10.1.10.1) |
| **G2** | Loopback0 | `10.1.255.2/32` | Router-ID |
| **C1** | Ethernet0/0 | `10.1.0.2/30` | G1 e0/0 |
| **C1** | Ethernet0/1 | `10.1.0.14/30` | G2 e0/1 |
| **C1** | Ethernet0/2 | `10.1.0.17/30` | C2 e0/2 |
| **C1** | Ethernet0/3 | `198.51.100.2/30` | ISP e0/0 |
| **C1** | Loopback0 | `10.1.255.11/32` | Router-ID |
| **C2** | Ethernet0/0 | `10.1.0.10/30` | G2 e0/0 |
| **C2** | Ethernet0/1 | `10.1.0.6/30` | G1 e0/1 |
| **C2** | Ethernet0/2 | `10.1.0.18/30` | C1 e0/2 |
| **C2** | Ethernet0/3 | `198.51.100.6/30` | ISP e0/1 |
| **C2** | Loopback0 | `10.1.255.12/32` | Router-ID |
| **ISP** | Ethernet0/0 | `198.51.100.1/30` | C1 e0/3 |
| **ISP** | Ethernet0/1 | `198.51.100.5/30` | C2 e0/3 |
| **ISP** | Ethernet0/2 | `10.99.0.1/24` | H2 e0/0 |
| **H2** | Ethernet0/0 | `10.99.0.10/24` | ISP e0/2 |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| Passerelle | HSRPv2 groupe 1, VIP `10.1.10.1` ; G1 actif (priorité 110) |
| Cœur | OSPF aire 0, liens point à point, référence 100 Gb/s ; C1 et C2 annoncent la route par défaut (métriques 10 et 20) |
| BGP | AS 65001 (C1, C2, iBGP entre loopbacks) ; ISP AS 64500 annonce `10.99.0.0/24` et la route par défaut ; C1 principal (préférence 200), C2 secours (préfixe allongé deux fois vers ISP) |
| BFD | 100 ms, multiplicateur 3 |

## Mesurer

H1 envoie en continu 1000 paquets espacés de 20 ms vers H2 (une mesure toutes les 30 s) :

```
H1# show ip sla statistics 1 | include Loss|Number of
```

Chaque paquet perdu représente 20 ms d'interruption. Pour les pannes longues (plusieurs dizaines de secondes), un `ping 10.99.0.10 repeat 1000` lancé depuis H1 suffit.

## Mise en place

Importe `eve/Lab-4-13-HA-Convergence.zip` et démarre tout. L'état initial (configurations par défaut, tout fonctionne) est dans [`configs/initial/`](configs/initial/).

## Tâches

### Partie 1 : mesurer l'existant

**Tâche 1.** Mesure l'interruption pour trois pannes, en remettant tout en état entre chacune : (a) arrêt de G1 (toutes ses interfaces) ; (b) `shutdown` de `Ethernet0/0` de C1 (lien G1–C1, vu de C1) ; (c) `shutdown` de `Ethernet0/0` d'ISP (lien vers C1, vu d'ISP). Explique chaque durée par le minuteur responsable.

### Partie 2 : la passerelle

**Tâche 2.** Ramène la bascule de passerelle sous la seconde. Quand G1 revient, il doit reprendre son rôle, mais pas avant que son routage soit prêt. G1 doit aussi céder sa place s'il perd **ses deux** liens vers le cœur (pas un seul).

### Partie 3 : le cœur

**Tâche 3.** Active BFD sur les liens du cœur pour OSPF. Accélère le calcul SPF et la génération des LSA sans risquer l'instabilité en cas de rafale. Mesure la panne (b).

**Tâche 4.** Active LFA sur G1 et G2. Montre, pour la route par défaut, le chemin de secours précalculé. Le gain est-il visible sur la panne (b) ? Dans quel cas LFA ne trouve-t-il pas de chemin sans boucle ?

### Partie 4 : la sortie BGP

**Tâche 5.** Active BFD pour les sessions eBGP. Mesure la panne (c).

**Tâche 6.** Rends la bascule de C1 vers C2 indépendante du temps de calcul de BGP : C1 doit déjà avoir installé un chemin de secours. Pourquoi faut-il agir aussi sur C2 ? Mesure de nouveau la panne (c).

### Partie 5 : bilan

**Tâche 7.** Dresse le tableau des trois pannes, avant et après. Quelle panne simple reste au-dessus d'une seconde, s'il y en a une ?

**Tâche 8.** *(Papier)* Le redémarrage gracieux (NSF/GR) et BFD semblent contradictoires : l'un veut garder les routes pendant un redémarrage, l'autre veut détecter une panne au plus vite. Comment les deux cohabitent-ils sur un routeur à double superviseur ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Haute disponibilité et convergence** ([fiche](../../docs/fiches/fhrp.md))
>   - BFD doit être activé dans le protocole (`bfd all-interfaces` ou `neighbor … fall-over bfd`) **en plus** de `bfd interval` sur l'interface : l'un sans l'autre ne crée aucune session (`show bfd neighbors` vide).
>   - BFD en mode écho a besoin que le voisin réponde aux paquets dont la source est l'adresse locale : `no ip redirects` sur l'interface, et uRPF strict le casse.
>   - Les temporisateurs rapides (OSPF `hello 1 dead 3`, HSRP msec) ne servent à rien si le **lien physique** met 5 s à être détecté down (`carrier-delay`), ou si le switch intermédiaire masque la coupure : BFD existe pour ça.
>   - LFA ne protège que si une **alternative sans boucle** existe topologiquement (triangle, pas carré) ; `show ip ospf rib` / `show ip route … repair-paths` le dit, pas la configuration.
>   - vPC : *peer-link* et *peer-keepalive* sur des liens distincts, mêmes VLAN autorisés des deux côtés, et toujours `vpc` **et** même numéro de port-channel sur les deux peers ; sinon `show vpc consistency-parameters` montre l'incohérence de type 1 qui suspend les VLAN.
> - **BGP** ([fiche](../../docs/fiches/bgp.md))
>   - Session eBGP entre loopbacks : `ebgp-multihop` (ou `ttl-security hops`) **et** une route vers la loopback du voisin, sinon la session reste `Idle`/`Active`.
>   - Session iBGP : les deux routeurs doivent se joindre par l'IGP et `update-source Loopback0` doit être des **deux** côtés ; sinon le TCP arrive d'une autre adresse et est refusé.
>   - Une route iBGP sans `next-hop-self` garde le prochain saut eBGP : apparaît dans `show ip bgp` avec `r` ou sans `>`, invalide tant que le prochain saut n'est pas joignable.
>   - Règle de *split horizon* iBGP : une route apprise d'un pair iBGP n'est pas renvoyée aux autres pairs iBGP ; il faut un maillage complet, des réflecteurs ou une confédération.
> - **OSPF** ([fiche](../../docs/fiches/ospf.md))
>   - Adjacence bloquée en `EXSTART`/`EXCHANGE` : presque toujours un écart de **MTU** (`ip ospf mtu-ignore` masque le problème, aligne les MTU à la place).
>   - Pas de voisin du tout : zone, `hello`/`dead`, type de réseau, authentification, masque sur un réseau non-broadcast ou sous-réseau différent. `debug ip ospf adj` dit lequel.
>   - Les deux côtés d'un lien doivent avoir le **même type de réseau** (broadcast ↔ point-to-point : voisins FULL mais routes absentes à cause des LSA de type 2 incohérents).
>   - `network 10.0.0.0 0.0.0.255 area 0` utilise un masque **inversé** ; et une interface comptée dans deux `network` prend le premier qui correspond (le plus précis).
> - **Redondance de passerelle (HSRP/VRRP/GLBP)** ([fiche](../../docs/fiches/fhrp.md))
>   - Sans `preempt`, le routeur de priorité la plus haute ne reprend **pas** la main après son retour : HSRP n'est pas préemptif par défaut (VRRP l'est).
>   - Le `track` doit **décrémenter** la priorité en dessous de celle du secondaire : priorité 110 moins décrément 10 = 100 = priorité par défaut du voisin, égalité résolue par l'adresse IP la plus haute, pas forcément celui que tu veux.
>   - HSRPv1 et HSRPv2 ne se parlent pas (adresses multicast et plages de groupes différentes) : même version des deux côtés.
>   - Si STP ne fait pas racine le même switch que le routeur HSRP actif, le trafic fait un détour par le lien inter-cœurs : aligne racine STP et priorité HSRP par VLAN.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show standby brief` (G1) | Actif, minuteurs 250/750 ms |
| `show bfd neighbors` (G1, C1) | Sessions `Up` vers chaque voisin OSPF (et ISP pour C1) |
| `show ip ospf fast-reroute prefix-summary` (G1) | Préfixes protégés |
| `show ip route repair-paths 0.0.0.0` (G1) | Chemin de secours par l'autre routeur de cœur |
| `show ip bgp 10.99.0.0` (C1) | Meilleur chemin par ISP, chemin `backup/repair` par C2 |
| Mesures des pannes (a), (b), (c) | Moins d'une seconde chacune |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show standby brief` (G1) → Actif, minuteurs 250/750 ms
> - [ ] `show bfd neighbors` (G1, C1) → Sessions `Up` vers chaque voisin OSPF (et ISP pour C1)
> - [ ] `show ip ospf fast-reroute prefix-summary` (G1) → Préfixes protégés
> - [ ] `show ip route repair-paths 0.0.0.0` (G1) → Chemin de secours par l'autre routeur de cœur
> - [ ] `show ip bgp 10.99.0.0` (C1) → Meilleur chemin par ISP, chemin `backup/repair` par C2
> - [ ] Mesures des pannes (a), (b), (c) → Moins d'une seconde chacune
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Mesure de la convergence (IP SLA `udp-jitter` à 50 paquets/s) · HSRP en millisecondes et délai de préemption · suivi d'objets (liste booléenne) · BFD pour OSPF et eBGP · temporisations SPF et LSA · LFA (*IP FRR*) par préfixe · BGP PIC Edge (`additional-paths install`, `advertise-best-external`) · redémarrage gracieux (papier).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1</summary>

HSRP : minuteur de maintien de 10 s ; OSPF : intervalle de mort de 40 s ; BGP : temps de maintien de 180 s. Aucune interface ne tombe : seuls ces minuteurs détectent la panne.
</details>

<details>
<summary>Tâche 6</summary>

Un routeur BGP n'annonce que son meilleur chemin. Si C2 préfère passer par C1, que peut-il annoncer à C1 comme chemin de secours ?
</details>

## Pour aller plus loin

- Remplace HSRP par VRRPv3 avec BFD, et compare.
- Ajoute `ip event dampening` sur les liens du cœur et provoque des battements.
- Mesure l'effet de `carrier-delay` sur une vraie perte de porteuse (`shutdown` des deux côtés).

## Questions d'entretien

1. Qu'est-ce que BFD, et pourquoi le préférer à des minuteurs de protocole réduits ?
2. Comment fonctionnent les temporisations exponentielles de SPF ?
3. Qu'est-ce qu'un LFA, et quelle condition doit-il remplir ?
4. Qu'est-ce que BGP PIC Edge, et que faut-il pour qu'il ait un chemin de secours ?
5. Pourquoi un délai de préemption HSRP ?
6. Comment NSF/GR et BFD cohabitent-ils ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
