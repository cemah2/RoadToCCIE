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
