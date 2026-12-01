# Lab 4.12 · Migration sans coupure : EIGRP vers OSPF, retrait d'un cœur et procédure écrite

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 4 h |
| **Blueprint** | CCIE EI v1.1 1.2 (distance administrative, redistribution), 1.3, 1.4 ; ENARSI 1.2 |
| **Prérequis** | Labs 2.09, 2.10, 4.04 |
| **Technologies** | Protocoles en parallèle (*ships in the night*), distance administrative par protocole et par type de route, alignement des coûts, bascule routeur par routeur, déplacement d'un point de redistribution, retrait de protocole, drainage d'un routeur (`max-metric router-lsa`), mesure de la perte par IP SLA, procédure de changement (MOP) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Protocoles en parallèle (*ships in the night*) · distance administrative par protocole et par type de route · alignement des coûts · bascule routeur par routeur · déplacement d'un point de redistribution · retrait de protocole · drainage d'un routeur (`max-metric router-lsa`) · mesure de la perte par IP SLA · procédure de changement (MOP)
> - **Points du blueprint** : CCIE EI v1.1 1.2 (distance administrative, redistribution), 1.3, 1.4 ; ENARSI 1.2
> - **Avant de commencer** : Labs 2.09, 2.10, 4.04
> - **Au programme** : 7 tâches, 5 tests de validation, 5 questions d'entretien
> - **Fiches de révision** : [OSPF](../../docs/fiches/ospf.md) · [Redistribution](../../docs/fiches/redistribution.md) · [Pratiques métier](../../docs/fiches/depannage.md) · [EIGRP](../../docs/fiches/eigrp.md) · [IP SLA, routes suivies et PBR](../../docs/fiches/ipsla-pbr.md) · [Conception et architecture](../../docs/fiches/conception.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le réseau tourne en EIGRP depuis dix ans. La nouvelle politique impose OSPF (standard, multi-constructeur), et l'ancien routeur de cœur **OLD**, en fin de support, doit être retiré. Contrainte de l'exploitation : **aucune perte de paquet visible** pendant les opérations, en heures ouvrées. Un hôte (H1) mesure en permanence la joignabilité de H2, une sonde par seconde.

Ce lab se joue comme en production : avant chaque phase, tu écris ce que tu vas faire, comment tu vérifies, et comment tu reviens en arrière.

## Règles

- Le compteur d'échecs de la sonde IP SLA de H1 est ton juge : note-le avant et après chaque phase.
- Pas de route statique (hormis celle de R2 vers le partenaire, déjà en place).
- **EXT**, **H1** et **H2** ne changent pas.

## Topologie

![Topologie du lab 4.12](topology.svg)

<!-- labgen:resources:start -->
**8 nœuds** : 7 × Routeur IOL-XE 17.15, 1 × Routeur opérateur (IOL-XE)  
**RAM estimée** : ~4.7 Go · Fichier EVE : [`eve/Lab-4-12-Migration-Sans-Coupure.zip`](eve/Lab-4-12-Migration-Sans-Coupure.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **H1** | Ethernet0/0 | `10.10.1.10/24` | R1 e0/3 |
| **R1** | Ethernet0/0 | `10.1.12.1/30` | R2 e0/0 |
| **R1** | Ethernet0/1 | `10.1.13.2/30` | R3 e0/1 |
| **R1** | Ethernet0/2 | `10.1.19.1/30` | OLD e0/0 |
| **R1** | Ethernet0/3 | `10.10.1.1/24` | H1 e0/0 |
| **R1** | Loopback0 | `10.0.0.1/32` | Router-ID |
| **R2** | Ethernet0/0 | `10.1.12.2/30` | R1 e0/0 |
| **R2** | Ethernet0/1 | `10.1.24.1/30` | R4 e0/1 |
| **R2** | Ethernet0/2 | `192.168.100.1/30` | EXT e0/0 |
| **R2** | Loopback0 | `10.0.0.2/32` | Router-ID |
| **EXT** | Ethernet0/0 | `192.168.100.2/30` | R2 e0/2 |
| **EXT** | Loopback1 | `172.30.1.1/24` | Réseau du partenaire |
| **EXT** | Loopback2 | `172.30.2.1/24` | Réseau du partenaire |
| **OLD** | Ethernet0/0 | `10.1.19.2/30` | R1 e0/2 |
| **OLD** | Ethernet0/1 | `10.1.49.1/30` | R4 e0/2 |
| **OLD** | Loopback0 | `10.0.0.9/32` | Router-ID |
| **R3** | Ethernet0/0 | `10.1.34.2/30` | R4 e0/0 |
| **R3** | Ethernet0/1 | `10.1.13.1/30` | R1 e0/1 |
| **R3** | Loopback0 | `10.0.0.3/32` | Router-ID |
| **R4** | Ethernet0/0 | `10.1.34.1/30` | R3 e0/0 |
| **R4** | Ethernet0/1 | `10.1.24.2/30` | R2 e0/1 |
| **R4** | Ethernet0/2 | `10.1.49.2/30` | OLD e0/1 |
| **R4** | Ethernet0/3 | `10.10.4.1/24` | H2 e0/0 |
| **R4** | Loopback0 | `10.0.0.4/32` | Router-ID |
| **H2** | Ethernet0/0 | `10.10.4.10/24` | R4 e0/3 |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| Anneau | Liens R1–R2, R2–R4, R4–R3, R3–R1 à 4 Mb/s (`bandwidth 4000`) |
| Ancien cœur | OLD relie R1 et R4 à 10 Mb/s : c'est aujourd'hui le chemin de H1 vers H2 |
| EIGRP actuel | AS 100, `network 10.0.0.0` ; R2 redistribue la route statique du partenaire (`172.30.0.0/16`) |
| OSPF cible | Processus 1, aire 0, référence 100 Gb/s, liens point à point ; la route du partenaire porte l'étiquette 3030 |

## Mise en place

Importe `eve/Lab-4-12-Migration-Sans-Coupure.zip` et démarre tout. Attends que la sonde de H1 réussisse (`show ip sla statistics 1`). L'état initial est dans [`configs/initial/`](configs/initial/).

## Tâches

### Phase 0 : préparer

**Tâche 1.** Relève l'état de référence : tables de routage, chemin de H1 vers H2 (`traceroute`), compteurs de la sonde. Sauvegarde les configurations de chaque routeur dans leur mémoire flash. Rédige le squelette de ta procédure (MOP) : une ligne par étape, avec la vérification et le retour arrière.

### Phase 1 : OSPF en parallèle, sans effet

**Tâche 2.** Déploie OSPF sur les cinq routeurs (OLD compris), sans **aucun** changement de chemin. Vérifie que les adjacences et la base sont complètes, que les routes OSPF existent mais ne sont pas installées, et que les deux protocoles choisiraient les **mêmes** chemins. Pourquoi ce dernier point est-il essentiel pour la suite ?

### Phase 2 : basculer

**Tâche 3.** Fais passer le réseau sur OSPF, routeur par routeur. Dans quel ordre ? Que deviennent pendant ce temps les routes du partenaire ? Relève les compteurs de la sonde après chaque routeur.

### Phase 3 : déplacer la redistribution

**Tâche 4.** La route du partenaire doit être redistribuée dans OSPF (étiquette 3030), puis plus du tout dans EIGRP. Dans quel ordre faire les deux opérations, et pourquoi ?

### Phase 4 : retirer EIGRP

**Tâche 5.** Prouve qu'EIGRP ne sert plus à rien, puis retire-le. Quels contrôles font partie du « Go / No-Go » ?

### Phase 5 : retirer OLD

**Tâche 6.** OLD porte le trafic de H1 vers H2. Vide-le de son trafic avant de l'arrêter, sans perte. Vérifie le nouveau chemin, puis arrête OLD et les interfaces qui y mènent. Que faudrait-il vérifier avant, au sujet de la capacité de l'anneau ?

### Phase 6 : la procédure

**Tâche 7.** *(Papier)* Rédige la procédure complète, telle que tu la remettrais au responsable du changement : prérequis, fenêtre, étapes, points de contrôle, critères d'arrêt, retours arrière, communication.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **OSPF** ([fiche](../../docs/fiches/ospf.md))
>   - Adjacence bloquée en `EXSTART`/`EXCHANGE` : presque toujours un écart de **MTU** (`ip ospf mtu-ignore` masque le problème, aligne les MTU à la place).
>   - Pas de voisin du tout : zone, `hello`/`dead`, type de réseau, authentification, masque sur un réseau non-broadcast ou sous-réseau différent. `debug ip ospf adj` dit lequel.
>   - Les deux côtés d'un lien doivent avoir le **même type de réseau** (broadcast ↔ point-to-point : voisins FULL mais routes absentes à cause des LSA de type 2 incohérents).
>   - `network 10.0.0.0 0.0.0.255 area 0` utilise un masque **inversé** ; et une interface comptée dans deux `network` prend le premier qui correspond (le plus précis).
>   - Dans une zone *stub* ou *totally stubby*, **tous** les routeurs de la zone doivent avoir `area X stub` ; un seul oublié et les adjacences tombent (bit E du Hello).
>   - `default-information originate` n'injecte la route par défaut que si le routeur en possède une ; avec `always`, il l'annonce même sans, ce qui crée un trou noir si l'opérateur tombe.
>   - `passive-interface default` coupe aussi les Hello sur les liens vers les voisins : il faut ensuite `no passive-interface` sur chacun d'eux.
>   - Une route redistribuée en NSSA (type 7) n'est traduite en type 5 que par l'ABR qui a le **plus grand Router-ID** ; et l'adresse de transfert (FA) doit être joignable dans la zone 0, sinon la route est ignorée.
> - **Redistribution** ([fiche](../../docs/fiches/redistribution.md))
>   - En redistribuant **dans** EIGRP, sans `default-metric` ou `metric` dans la commande, les routes ne sont pas injectées (métrique infinie) ; OSPF prend 20 par défaut, EIGRP rien.
>   - Redistribution mutuelle en deux points = boucle de routage ou mauvais chemin : marquer (`set tag`) à l'entrée et filtrer (`match tag` + `deny`) au retour, sur les deux routeurs.
>   - Un protocole ne redistribue que les routes **présentes dans la table de routage** par le protocole source : si un préfixe est appris à la fois par EIGRP (distance 90) et OSPF (110), seule l'entrée EIGRP est dans la table, et `redistribute ospf` ne le verra pas ; raisonne toujours en distance administrative.
>   - `redistribute connected` injecte toutes les interfaces, y compris le management et les loopbacks de test : utilise une route map.
> - **Pratiques métier** ([fiche](../../docs/fiches/depannage.md))
>   - Un schéma sans date ni version n'est pas une documentation : indique la source de vérité (NetBox, Git) et la date de dernière vérification sur le terrain.
>   - Une MOP sans **critères de succès mesurables** et sans point de non-retour ne permet ni de décider de continuer ni de décider de revenir en arrière.
>   - Documenter après coup : la moitié des informations sont oubliées en 48 h ; le journal se remplit pendant l'intervention, pas le lendemain.
>   - Une sortie d'IA ou de forum se **vérifie** sur un lab avant la production : les commandes inventées (ou d'une autre plateforme) ont une syntaxe plausible et ne fonctionnent pas.
> - **EIGRP** ([fiche](../../docs/fiches/eigrp.md))
>   - Les **valeurs K** doivent être identiques entre voisins ; et le numéro d'AS (ou le `autonomous-system` du mode nommé) aussi : sinon aucun voisin, sans message clair.
>   - Le résumé automatique (`auto-summary`) est désactivé par défaut sur les IOS récents mais pas sur tous : vérifie `show ip protocols` avant de chercher ailleurs une route manquante.
>   - `variance` ne répartit que sur des chemins qui satisfont la **condition de faisabilité** (RD < FD) : un chemin non faisable n'apparaît jamais, quelle que soit la variance.
>   - Un routeur `eigrp stub` n'annonce que ses routes connectées et résumées : si un stub est au milieu d'un chemin (transit), les routes derrière lui disparaissent ; d'où le `leak-map`.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip sla statistics 1` (H1), à la fin | Aucun nouvel échec depuis l'état de référence |
| `show ip protocols` (R1 à R4) | OSPF seulement |
| `show ip route 172.30.0.0` (R1) | `O E2`, étiquette 3030 |
| `traceroute 10.10.4.10` (H1), à la fin | Par l'anneau (R1, puis R2 ou R3, puis R4) |
| `show ip interface brief` (OLD) | Interfaces arrêtées |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip sla statistics 1` (H1), à la fin → Aucun nouvel échec depuis l'état de référence
> - [ ] `show ip protocols` (R1 à R4) → OSPF seulement
> - [ ] `show ip route 172.30.0.0` (R1) → `O E2`, étiquette 3030
> - [ ] `traceroute 10.10.4.10` (H1), à la fin → Par l'anneau (R1, puis R2 ou R3, puis R4)
> - [ ] `show ip interface brief` (OLD) → Interfaces arrêtées
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 5 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Protocoles en parallèle (*ships in the night*) · distance administrative par protocole et par type de route · alignement des coûts · bascule routeur par routeur · déplacement d'un point de redistribution · retrait de protocole · drainage d'un routeur (`max-metric router-lsa`) · mesure de la perte par IP SLA · procédure de changement (MOP).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 2</summary>

OSPF (110) perd déjà contre EIGRP interne (90), mais il gagnerait contre EIGRP externe (170). Une distance OSPF temporaire plus élevée que tout le reste rend OSPF invisible jusqu'à la bascule.
</details>

<details>
<summary>Tâche 6</summary>

Un routeur OSPF peut annoncer ses liens avec une métrique maximale : il reste dans la topologie, mais plus personne ne passe par lui.
</details>

## Pour aller plus loin

- Refais la migration en sens inverse (OSPF vers EIGRP), puis vers IS-IS.
- Désaligne volontairement un coût pendant la phase 2 et provoque une boucle temporaire, pour la voir.
- Automatise les contrôles de chaque phase avec un script Python (lab 3.25).

## Questions d'entretien

1. Comment migrer d'un IGP à un autre sans coupure ?
2. Pourquoi les deux protocoles doivent-ils choisir les mêmes chemins pendant la migration ?
3. Pourquoi les routes externes sont-elles le piège classique de ces migrations ?
4. Comment retirer un routeur du chemin sans perte ?
5. Que contient une bonne procédure de changement ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
