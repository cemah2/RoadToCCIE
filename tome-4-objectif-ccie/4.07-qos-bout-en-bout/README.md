# Lab 4.07 · QoS de bout en bout : frontière de confiance, marquage, QoS hiérarchique sur tunnel et mesure par IP SLA

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 4 h |
| **Blueprint** | CCIE EI v1.1 4.4 (QoS), ENCOR 1.4 (QoS) |
| **Prérequis** | Lab 2.24 |
| **Technologies** | MQC, frontière de confiance et remarquage, DSCP (EF, CS3, AF21, CS1), police à deux couleurs, QoS hiérarchique (lissage parent, LLQ et CBWFQ enfant), `bandwidth remaining`, WRED par DSCP, QoS sur interface tunnel et `qos pre-classify`, limitation de l'opérateur, mesure par IP SLA `udp-jitter` (gigue, pertes, MOS) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : MQC · frontière de confiance et remarquage · DSCP (EF, CS3, AF21, CS1) · police à deux couleurs · QoS hiérarchique (lissage parent, LLQ et CBWFQ enfant) · `bandwidth remaining` · WRED par DSCP · QoS sur interface tunnel et `qos pre-classify` · limitation de l'opérateur · mesure par IP SLA `udp-jitter` (gigue, pertes, MOS)
> - **Points du blueprint** : CCIE EI v1.1 4.4 (QoS), ENCOR 1.4 (QoS)
> - **Avant de commencer** : Lab 2.24
> - **Au programme** : 8 tâches, 4 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 00 · P2 ≈ 1 h 00 · P3 ≈ 1 h 00 · P4 ≈ 1 h 00 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [QoS](../../docs/fiches/qos.md) · [IP SLA, routes suivies et PBR](../../docs/fiches/ipsla-pbr.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

L'agence a un accès opérateur sur Ethernet à 10 Mb/s, mais un débit garanti (CIR) de 2 Mb/s : au-delà, l'opérateur jette. Les appels entre l'agence et le siège passent par un tunnel GRE. Dès qu'un poste télécharge, la voix devient inaudible, alors qu'une politique « LLQ » est en place sur le routeur de l'agence. Tu dois comprendre pourquoi elle ne sert à rien, puis construire une QoS de bout en bout et la mesurer.

## Règles

- **PE** appartient à l'opérateur : consultation seulement.
- Les hôtes (PCBR, PHBR, SRV) sont des routeurs IOL : n'en modifie pas la configuration, sers-t'en pour générer et mesurer le trafic.
- Le tunnel GRE et OSPF restent tels quels.

## Topologie

![Topologie du lab 4.07](topology.svg)

<!-- labgen:resources:start -->
**6 nœuds** : 5 × Routeur IOL-XE 17.15, 1 × Routeur opérateur (IOL-XE)  
**RAM estimée** : ~3.5 Go · Fichier EVE : [`eve/Lab-4-07-QoS-Bout-En-Bout.zip`](eve/Lab-4-07-QoS-Bout-En-Bout.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **PCBR** | Ethernet0/0 | `10.10.10.10/24` | BR e0/1 |
| **PHBR** | Ethernet0/0 | `10.10.20.20/24` | BR e0/2 |
| **BR** | Ethernet0/0 | `198.51.100.2/30` | PE e0/0 |
| **BR** | Ethernet0/1 | `10.10.10.1/24` | PCBR e0/0 |
| **BR** | Ethernet0/2 | `10.10.20.1/24` | PHBR e0/0 |
| **BR** | Loopback0 | `10.255.0.1/32` | Router-ID |
| **BR** | Tunnel0 | `10.255.255.1/30` | HQ tu0 |
| **PE** | Ethernet0/0 | `198.51.100.1/30` | BR e0/0 |
| **PE** | Ethernet0/1 | `198.51.100.5/30` | HQ e0/0 |
| **HQ** | Ethernet0/0 | `198.51.100.6/30` | PE e0/1 |
| **HQ** | Ethernet0/1 | `10.20.10.1/24` | SRV e0/0 |
| **HQ** | Loopback0 | `10.255.0.2/32` | Router-ID |
| **HQ** | Tunnel0 | `10.255.255.2/30` | BR tu0 |
| **SRV** | Ethernet0/0 | `10.20.10.10/24` | HQ e0/1 |
<!-- labgen:addressing:end -->

| Classe | Trafic | DSCP | Traitement sur le WAN |
|---|---|---|---|
| Voix | RTP depuis le VLAN voix (marqué par le téléphone) | EF | Priorité stricte, 400 kb/s au plus |
| Signalisation | SIP/SCCP depuis le VLAN voix (marqué par le téléphone) | CS3 | 5 % de la bande restante |
| Métier | TCP 443 et 1433 entre les postes et les serveurs | AF21 | 50 % de la bande restante, WRED |
| Sauvegarde | TCP 873 (rsync) vers les serveurs | CS1 | 1 % de la bande restante, jamais plus de 256 kb/s |
| Reste | Tout le reste | 0 | 44 % de la bande restante, files équitables |

Les téléphones sont dignes de confiance pour EF (192 kb/s au plus) et CS3 ; les postes ne le sont jamais.

## Mise en place

Importe `eve/Lab-4-07-QoS-Bout-En-Bout.zip` et démarre tout. PHBR mesure en continu un appel G.711 vers SRV (`show ip sla statistics 10`). Pour charger le lien, lance depuis PCBR : `ping 10.20.10.10 size 1400 repeat 100000 timeout 0` (et depuis SRV vers `10.10.10.10` pour le sens descendant). L'état initial est dans [`configs/initial/`](configs/initial/).

## Tâches

### Partie 1 : pourquoi la politique actuelle ne sert à rien

**Tâche 1.** Sans charge, note la gigue, les pertes et le MOS de l'appel. Charge le lien depuis PCBR et recommence. Puis montre, avec les compteurs de BR et de PE, les **deux** raisons pour lesquelles `PM-WAN` ne protège pas la voix.

**Tâche 2.** Lance depuis PCBR un ping étendu avec un ToS de 184 (EF). Qu'est-ce que cela changerait si BR classait la voix par DSCP sans autre précaution ?

### Partie 2 : marquer à l'entrée

**Tâche 3.** Mets en place la frontière de confiance sur BR, selon le tableau : marquage des postes à l'entrée du VLAN données, confiance limitée à l'entrée du VLAN voix. Vérifie avec le ping de la tâche 2.

**Tâche 4.** Côté siège, les réponses des serveurs métier (ports source 443 et 1433) doivent repartir en AF21 ; le reste garde le marquage des serveurs.

### Partie 3 : la file d'attente au bon endroit

**Tâche 5.** Construis sur BR une politique hiérarchique : un parent qui lisse le trafic vers le siège juste sous le CIR, un enfant qui applique le tableau. Applique-la là où elle voit à la fois le vrai débit vers le siège et les en-têtes d'origine. Justifie la valeur du lissage. Comment ferais-tu si la politique devait rester sur l'interface physique ?

**Tâche 6.** Fais de même sur HQ pour le trafic vers l'agence. Pourquoi HQ, qui a 10 Mb/s, doit-il lisser à 2 Mb/s ?

### Partie 4 : mesurer

**Tâche 7.** Recharge le lien dans les deux sens (avec et sans ToS 184 depuis PCBR). Relève la gigue, les pertes et le MOS, et les compteurs de chaque classe sur `Tunnel0` des deux côtés. Où sont les pertes maintenant ?

**Tâche 8.** *(Papier)* L'opérateur propose un service à quatre classes reconnues par DSCP (EF, AF41, AF21, 0) : comment adapter ta politique à la sortie ? Dans un cœur MPLS, que deviennent les DSCP ? Comment la voix est-elle traitée sur le Wi-Fi (WMM) ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **QoS** ([fiche](../../docs/fiches/qos.md))
>   - `priority` (LLQ) **police** la classe à la bande passante indiquée en cas de congestion : une voix dimensionnée trop juste perd des paquets en pointe ; `bandwidth` ne limite pas.
>   - La QoS en sortie d'un routeur n'agit qu'en **congestion** : sur une interface Gigabit reliée à un lien opérateur de 20 Mb/s, il faut un `shape average 20000000` parent, puis la politique d'ordonnancement en enfant (QoS hiérarchique).
>   - `match dscp ef` dans une classe ne sert à rien si rien ne **marque** à la frontière de confiance ; et un switch d'accès remet souvent DSCP à 0 (`mls qos` non configuré ou `trust` absent).
>   - L'ordre des classes dans la `policy-map` compte pour la classification (première correspondance) ; `class-default` reçoit tout le reste et ne doit pas être oubliée dans le partage (`bandwidth remaining percent`).
>   - Le marquage d'un tunnel GRE/IPsec copie le ToS vers l'en-tête externe par défaut (`qos pre-classify` pour classer sur l'en-tête interne après chiffrement).
>   - `police` avec `conform-action transmit exceed-action drop` sans `violate-action` : en mode à deux couleurs (seau unique), tout ce qui dépasse le CIR + Bc est jeté ; dimensionne Bc à CIR/8 au moins pour TCP.
> - **IP SLA, routes suivies et PBR** ([fiche](../../docs/fiches/ipsla-pbr.md))
>   - `ip sla schedule 1 life forever start-time now` : sans la planification, la sonde est définie mais ne s'exécute jamais (`show ip sla statistics` à `0`).
>   - La sonde doit **sortir par le lien surveillé** : précise `source-interface`/`source-ip` et, si besoin, une route statique /32 vers la cible via ce lien, sinon elle emprunte le meilleur chemin et ne détecte rien.
>   - `track 1 ip sla 1 reachability` (et non `state`) pour une sonde ICMP ; et ajoute `delay down 10 up 30` pour éviter le battement.
>   - Une route statique suivie (`ip route … track 1`) disparaît quand le track tombe : la route flottante doit exister avec une distance plus grande, sinon trou noir.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show policy-map interface Ethernet0/1 input` (BR) | Trafic du poste remarqué en `default`, sauf métier (AF21) et sauvegarde (CS1) |
| `show policy-map interface Tunnel0 output` (BR) | Parent lissé à 1 900 000 b/s ; voix en priorité sans perte ; pertes dans `class-default` |
| `show policy-map interface Ethernet0/0` (PE) | Plus aucun dépassement du débit garanti |
| `show ip sla statistics 10` (PHBR), lien chargé | Aucune perte, gigue de quelques ms, MOS proche de 4,3 |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show policy-map interface Ethernet0/1 input` (BR) → Trafic du poste remarqué en `default`, sauf métier (AF21) et sauvegarde (CS1)
> - [ ] `show policy-map interface Tunnel0 output` (BR) → Parent lissé à 1 900 000 b/s ; voix en priorité sans perte ; pertes dans `class-default`
> - [ ] `show policy-map interface Ethernet0/0` (PE) → Plus aucun dépassement du débit garanti
> - [ ] `show ip sla statistics 10` (PHBR), lien chargé → Aucune perte, gigue de quelques ms, MOS proche de 4,3
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : MQC · frontière de confiance et remarquage · DSCP (EF, CS3, AF21, CS1) · police à deux couleurs · QoS hiérarchique (lissage parent, LLQ et CBWFQ enfant) · `bandwidth remaining` · WRED par DSCP · QoS sur interface tunnel et `qos pre-classify` · limitation de l'opérateur · mesure par IP SLA `udp-jitter` (gigue, pertes, MOS).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1</summary>

Une file d'attente ne se remplit que si l'interface est saturée : à quel débit sort `Ethernet0/0` de BR, et qui jette au-delà de 2 Mb/s ? Que voit un classifieur posé sur `Ethernet0/0` d'un paquet sorti du tunnel ?
</details>

<details>
<summary>Tâche 5</summary>

Une politique de sortie sur une interface tunnel s'applique avant l'encapsulation, et le lissage d'un tunnel ne concerne que le trafic de ce tunnel.
</details>

## Pour aller plus loin

- Ajoute un second tunnel (une autre agence) sur HQ, avec son propre lisseur.
- Remplace la configuration par AutoQoS (`auto qos voip trust`) sur un commutateur Catalyst et compare.
- Utilise `fair-queue` seul, sans LLQ, et mesure la différence sur le MOS.

## Questions d'entretien

1. Qu'est-ce qu'une frontière de confiance, et où la placer ?
2. Différence entre lissage et police ? Quand utiliser l'un ou l'autre ?
3. Pourquoi une LLQ sur une interface rapide ne protège-t-elle pas la voix quand le goulot est chez l'opérateur ?
4. Qu'est-ce que la QoS hiérarchique, et pourquoi le parent lisse-t-il ?
5. Que fait `qos pre-classify`, et quand est-il nécessaire ?
6. Quelles métriques d'IP SLA décrivent la qualité de la voix ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
