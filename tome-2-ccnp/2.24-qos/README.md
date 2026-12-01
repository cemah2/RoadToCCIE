# Lab 2.24 · QoS : classification, marquage, files d'attente et lissage

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 3 h 30 |
| **Blueprint** | ENCOR v1.2 1.4 (interpréter des configurations QoS) ; bases du lab 4.07 (CCIE) |
| **Prérequis** | Lab 2.11 (IP SLA), lab 2.13 (BGP) |
| **Technologies** | MQC (`class-map`, `policy-map`, `service-policy`), DSCP et PHB, frontière de confiance, marquage, LLQ, CBWFQ, `bandwidth remaining`, WRED, *fair-queue*, *policing*, *shaping*, QoS hiérarchique (HQoS), IP SLA `udp-jitter` avec codec |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : MQC (`class-map`, `policy-map`, `service-policy`) · DSCP et PHB · frontière de confiance · marquage · LLQ · CBWFQ · `bandwidth remaining` · WRED · *fair-queue* · *policing* · *shaping* · QoS hiérarchique (HQoS) · IP SLA `udp-jitter` avec codec
> - **Points du blueprint** : ENCOR v1.2 1.4 (interpréter des configurations QoS) ; bases du lab 4.07 (CCIE)
> - **Avant de commencer** : Lab 2.11 (IP SLA), lab 2.13 (BGP)
> - **Au programme** : 13 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 50 min · P2 ≈ 1 h 05 · P3 ≈ 1 h 20 · P4 ≈ 15 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [QoS](../../docs/fiches/qos.md) · [IP SLA, routes suivies et PBR](../../docs/fiches/ipsla-pbr.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

L'agence de NetCorp est raccordée au siège par un opérateur avec un contrat de **1 Mbit/s**. Les utilisateurs se plaignent : dès qu'une sauvegarde ou un gros transfert démarre, les appels sont hachés. Le routeur de l'agence a pourtant une interface à 10 Mbit/s qui « n'est jamais saturée ».

Le « téléphone » de l'agence (VOIP-BR) mesure en permanence la qualité d'un appel G.711 vers le serveur du siège (IP SLA `udp-jitter`). Tu vas d'abord constater le problème, puis déployer la politique QoS de NetCorp de bout en bout.

## Objectifs

- Comprendre pourquoi un lien « non saturé » perd des paquets (*policing* de l'opérateur).
- Classer et marquer le trafic à la frontière de confiance.
- Construire une politique de files d'attente (LLQ et CBWFQ) sous un lisseur (HQoS).
- Lisser par site au siège.
- Lire `show policy-map interface` et interpréter une politique QoS inconnue (ENCOR 1.4).

## Topologie

![Topologie du lab 2.24](topology.svg)

<!-- labgen:resources:start -->
**6 nœuds** : 3 × Serveur simulé (IOL-XE), 2 × Routeur IOL-XE 17.15, 1 × Routeur opérateur (IOL-XE)  
**RAM estimée** : ~3.5 Go · Fichier EVE : [`eve/Lab-2-24-QoS.zip`](eve/Lab-2-24-QoS.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **VOIP-BR** | Ethernet0/0 | `192.168.10.10/24` | BR e0/0 |
| **PC-BR** | Ethernet0/0 | `192.168.20.10/24` | BR e0/1 |
| **BR** | Ethernet0/0 | `192.168.10.254/24` | VOIP-BR e0/0 |
| **BR** | Ethernet0/1 | `192.168.20.254/24` | PC-BR e0/0 |
| **BR** | Ethernet0/2 | `100.64.10.2/30` | PE e0/0 |
| **PE** | Ethernet0/0 | `100.64.10.1/30` | BR e0/2 |
| **PE** | Ethernet0/1 | `100.64.0.1/30` | HQ e0/2 |
| **HQ** | Ethernet0/0 | `10.0.0.254/24` | SRV e0/0 |
| **HQ** | Ethernet0/2 | `100.64.0.2/30` | PE e0/1 |
| **SRV** | Ethernet0/0 | `10.0.0.10/24` | HQ e0/0 |
| **SRV** | Loopback1 | `10.0.1.20/32` | Service de sauvegarde |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-2-24-QoS.zip` et démarre tous les nœuds.
2. Les sessions BGP sont établies, tout est joignable. L'IP SLA 10 de VOIP-BR tourne (une mesure toutes les 30 s) et SRV y répond.
3. PE appartient à l'opérateur : tu peux le consulter (`show`), pas le modifier.

## La politique QoS de NetCorp

| Classe | Trafic | Marquage (DSCP) | Traitement sur le WAN |
|---|---|---|---|
| VOIX | RTP (UDP 16384 à 32767) du LAN voix, déjà marqué EF par le téléphone | EF (46) | File prioritaire, 30 % du débit lissé |
| SIGNAL-ROUTAGE | SIP (5060) et contrôle IP SLA (UDP 1967) du LAN voix ; protocoles de routage | CS3 (24) ; CS6 (48) | 10 % du débit restant |
| APPLI | Intranet métier : TCP 80 et 443 vers `10.0.0.10` | AF21 (18) | 40 % du débit restant, WRED |
| FOND | Sauvegardes vers `10.0.1.20` | CS1 (8) | 5 % du débit restant |
| Par défaut | Tout le reste | 0 | 45 % du débit restant, *fair-queue* |

Règles complémentaires :

- **Frontière de confiance** : le routeur de l'agence ne fait confiance au marquage EF du téléphone **que** pour les flux RTP. Tout autre marquage venant des LAN est réécrit selon le tableau.
- Le lien WAN de l'agence est lissé à **950 kbit/s** (un peu sous le contrat, pour absorber les écarts de comptage).
- Au siège, seul le trafic **vers l'agence** est lissé ; le reste de l'accès du siège n'est pas limité.

## Tâches

### Partie 1 : état des lieux

**Tâche 1.** Sur VOIP-BR, relève les statistiques de l'IP SLA 10 sans charge : RTT, gigue, pertes dans chaque sens, MOS.

**Tâche 2.** Sur PC-BR, lance un gros transfert vers le siège :

```
PC-BR# ping 10.0.0.10 size 1400 repeat 1000000 timeout 0
```

Attends deux mesures IP SLA (une minute), puis relève à nouveau les statistiques. Sur PE, regarde `show policy-map interface Ethernet0/0`. Arrête le *ping* (`Ctrl+Maj+6`).

**Tâche 3.** *(Papier)* Pourquoi la voix souffre-t-elle alors que l'interface de BR n'est pas saturée ? Que fait PE de l'excédent ? Pourquoi est-ce le pire endroit pour perdre des paquets ?

### Partie 2 : classification et marquage

**Tâche 4.** Sur BR, crée la politique `MARQUAGE-VOIX` et applique-la en entrée sur le LAN voix.

**Tâche 5.** Sur BR, crée la politique `MARQUAGE-DONNEES` et applique-la en entrée sur le LAN données. Vérifie la frontière de confiance : depuis PC-BR, envoie un *ping* étendu vers `10.0.0.10` avec un ToS de 184 (EF). Dans quelle classe tombe-t-il ? Avec quel marquage part-il ?

**Tâche 6.** Sur HQ, crée la politique `MARQUAGE-SERVEURS` pour le trafic qui revient du serveur (voix, intranet, sauvegardes), et applique-la en entrée sur le LAN serveurs.

**Tâche 7.** *(Papier)* Quelles sont les valeurs décimales et binaires d'EF, AF21, CS3 et CS1 ? Pourquoi le téléphone configure-t-il un ToS de 184 pour obtenir EF ? Où placerais-tu la frontière de confiance dans un vrai campus avec des téléphones Cisco ?

### Partie 3 : files d'attente et lissage

**Tâche 8.** Sur BR, crée `WAN-ENFANT` (les files d'attente) et `WAN-PARENT` (le lisseur qui la contient), puis applique `WAN-PARENT` en sortie sur le WAN.

**Tâche 9.** Sur HQ, crée `WAN-SIEGE` : une classe qui reconnaît le trafic à destination de l'agence, lissée à 950 kbit/s et qui contient `WAN-ENFANT`. Applique-la en sortie sur le WAN.

**Tâche 10.** Relance le transfert de la tâche 2. Compare les statistiques IP SLA. Sur BR, lis `show policy-map interface Ethernet0/2 output` : où sont les pertes maintenant ? Et sur PE ?

**Tâche 11.** Combien d'appels G.711 la file prioritaire peut-elle accepter ? (Un appel G.711 à 20 ms par paquet consomme environ 87 kbit/s avec les en-têtes Ethernet.) Que se passe-t-il pour le quatrième appel quand le lien est saturé ? Et quand il ne l'est pas ?

**Tâche 12.** Lance seul un transfert vers la sauvegarde (`ping 10.0.1.20 size 1400 repeat 1000000 timeout 0`). Combien de débit obtient-il alors que sa classe n'a que 5 % ? Qu'est-ce que cela dit de `bandwidth` ?

### Partie 4 : interpréter une configuration (style ENCOR)

**Tâche 13.** *(Papier)* Un collègue te montre cette politique, appliquée en sortie d'un lien WAN :

```
policy-map ENFANT
 class VOIX
  priority level 1
  police cir 512000
 class VIDEO
  priority level 2
  police cir 1024000
 class CRITIQUE
  bandwidth remaining ratio 4
 class class-default
  bandwidth remaining ratio 1
  random-detect dscp-based
policy-map PARENT
 class class-default
  shape average 10000000
  service-policy ENFANT
```

1. Quel est le débit maximal sur le lien ?
2. Entre VOIX et VIDEO, qui est servi en premier ?
3. Que devient la vidéo au-delà de 1 Mbit/s ?
4. Lien saturé, VOIX et VIDEO à leur maximum : combien de débit pour CRITIQUE et pour le reste ?
5. Dans `class-default`, qui est détruit en premier entre AF11 et AF13 quand la file se remplit ?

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
| `show ip sla statistics 10` (VOIP-BR), sous charge | Pertes nulles ou presque dans les deux sens, MOS supérieur à 4 |
| `show policy-map interface Ethernet0/0 input` (BR) | Paquets du téléphone dans `VOIX-RTP` |
| `show policy-map interface Ethernet0/1 input` (BR) | *Ping* ToS 184 de PC-BR dans `class-default`, marqué 0 |
| `show policy-map interface Ethernet0/2 output` (BR) | Lisseur actif, pertes dans `class-default`, aucune dans `VOIX` |
| `show policy-map interface Ethernet0/2 output` (HQ) | Classe `AGENCE-BR` lissée, mêmes classes filles |
| `show policy-map interface Ethernet0/0` (PE) | Le compteur `exceeded` n'augmente plus |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip sla statistics 10` (VOIP-BR), sous charge → Pertes nulles ou presque dans les deux sens, MOS supérieur à 4
> - [ ] `show policy-map interface Ethernet0/0 input` (BR) → Paquets du téléphone dans `VOIX-RTP`
> - [ ] `show policy-map interface Ethernet0/1 input` (BR) → *Ping* ToS 184 de PC-BR dans `class-default`, marqué 0
> - [ ] `show policy-map interface Ethernet0/2 output` (BR) → Lisseur actif, pertes dans `class-default`, aucune dans `VOIX`
> - [ ] `show policy-map interface Ethernet0/2 output` (HQ) → Classe `AGENCE-BR` lissée, mêmes classes filles
> - [ ] `show policy-map interface Ethernet0/0` (PE) → Le compteur `exceeded` n'augmente plus
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : MQC (`class-map`, `policy-map`, `service-policy`) · DSCP et PHB · frontière de confiance · marquage · LLQ · CBWFQ · `bandwidth remaining` · WRED · *fair-queue* · *policing* · *shaping* · QoS hiérarchique (HQoS) · IP SLA `udp-jitter` avec codec.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 2 : lire l'IP SLA</summary>

`show ip sla statistics 10` affiche le RTT, la gigue dans chaque sens (*Source to Destination*, *Destination to Source*), les pertes dans chaque sens et une estimation du MOS (*Mean Opinion Score*, de 1 à 5 ; 4,3 est l'excellence pour G.711).
</details>

<details>
<summary>Tâche 5 : ping avec ToS</summary>

Le *ping* étendu (`ping` sans argument) propose un champ *Type of service*.
</details>

<details>
<summary>Tâche 8 : HQoS</summary>

Une file d'attente n'agit que s'il y a congestion **sur l'interface**. Le lisseur crée cette congestion artificiellement, au bon débit : `shape average` dans la politique parente, et `service-policy` de la politique fille sous la même classe.
</details>

## Pour aller plus loin

- Remplace les ACL par NBAR2 (`match protocol`), si l'image le permet.
- Ajoute un Linux avec `iperf3` des deux côtés pour générer des flux TCP et UDP mieux contrôlés.
- Étudie AutoQoS (`auto qos voip trust`) sur un commutateur Catalyst, et compare avec ta politique.

## Questions d'entretien

1. Quels sont les trois modèles de QoS ? Lequel est utilisé en entreprise ?
2. Différence entre *policing* et *shaping* ?
3. Qu'est-ce que LLQ ? Pourquoi la file prioritaire est-elle limitée ?
4. Où placer la frontière de confiance ?
5. Que fait WRED, et pourquoi n'en met-on pas sur la voix ?
6. Pourquoi un lien Ethernet à 1 Gbit/s vendu 100 Mbit/s par l'opérateur a-t-il besoin d'un lisseur ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [BR](configs/solution/BR.cfg) et [HQ](configs/solution/HQ.cfg).
