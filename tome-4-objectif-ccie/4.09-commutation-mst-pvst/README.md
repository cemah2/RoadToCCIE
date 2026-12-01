# Lab 4.09 · Commutation en profondeur : région MST, frontière avec Rapid PVST+, EtherChannel et protections

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 4 h 30|
| **Blueprint** | CCIE EI v1.1 1.1 (commutation), ENCOR 3.1.b, ENCOR 3.1.c |
| **Prérequis** | Labs 2.01 à 2.03 |
| **Technologies** | Région MST (nom, révision, table VLAN-instance, *digest*), IST et CIST, ports de frontière, simulation PVST+ et incohérence `PVST_Inc`, priorités et `sys-id-ext`, coût de chemin externe et interne, LACP et garde contre les mauvaises configurations d'EtherChannel, `errdisable`, Root Guard, BPDU Guard, Loop Guard, UDLD, élagage manuel des trunks, MTU système, table MAC (entrées statiques, vieillissement) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Région MST (nom, révision, table VLAN-instance, *digest*) · IST et CIST · ports de frontière · simulation PVST+ et incohérence `PVST_Inc` · priorités et `sys-id-ext` · coût de chemin externe et interne · LACP et garde contre les mauvaises configurations d'EtherChannel · `errdisable` · Root Guard · BPDU Guard · Loop Guard · UDLD · élagage manuel des trunks · MTU système · table MAC (entrées statiques, vieillissement)
> - **Points du blueprint** : CCIE EI v1.1 1.1 (commutation), ENCOR 3.1.b, ENCOR 3.1.c
> - **Avant de commencer** : Labs 2.01 à 2.03
> - **Au programme** : 11 tâches, 9 tests de validation, 6 questions d'entretien
> - **Fiches de révision** : [Spanning Tree](../../docs/fiches/spanning-tree.md) · [EtherChannel](../../docs/fiches/etherchannel.md) · [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le campus a été migré en MST… en partie. Le bâtiment A (SW1, SW2, SW3) est en MST, le bâtiment B (SW4, SW5) est resté en Rapid PVST+, géré par une équipe locale. Depuis la migration, le bâtiment B est coupé du reste, le lien entre les deux commutateurs de distribution ne monte pas, et la téléphonie du bâtiment A fait un détour. À toi de rétablir le service, puis de rendre la conception robuste.

## Règles

- **SW4** et **SW5** appartiennent à l'équipe du bâtiment B : tu peux les consulter, pas les modifier.
- Pas de `spanning-tree pvst-simulation disable`, pas de `bpdufilter`.
- Le bâtiment B reste en Rapid PVST+.

## Topologie

![Topologie du lab 4.09](topology.svg)

<!-- labgen:resources:start -->
**9 nœuds** : 5 × Switch IOL-L2-XE 17.15, 4 × PC virtuel (VPCS)  
**RAM estimée** : ~3.0 Go · Fichier EVE : [`eve/Lab-4-09-MST-PVST.zip`](eve/Lab-4-09-MST-PVST.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **SW1** | Ethernet0/0 | - | SW2 e0/0 |
| **SW1** | Ethernet0/1 | - | SW2 e0/1 |
| **SW1** | Ethernet0/2 | - | SW3 e0/0 |
| **SW1** | Ethernet0/3 | - | SW4 e0/0 |
| **SW2** | Ethernet0/0 | - | SW1 e0/0 |
| **SW2** | Ethernet0/1 | - | SW1 e0/1 |
| **SW2** | Ethernet0/2 | - | SW3 e0/1 |
| **SW2** | Ethernet0/3 | - | SW5 e0/0 |
| **SW3** | Ethernet0/0 | - | SW1 e0/2 |
| **SW3** | Ethernet0/1 | - | SW2 e0/2 |
| **SW3** | Ethernet0/2 | - | PC1 eth0 |
| **SW3** | Ethernet0/3 | - | PC3 eth0 |
| **SW4** | Ethernet0/0 | - | SW1 e0/3 |
| **SW4** | Ethernet0/1 | - | SW5 e0/1 |
| **SW4** | Ethernet0/2 | - | PC2 eth0 |
| **SW5** | Ethernet0/0 | - | SW2 e0/3 |
| **SW5** | Ethernet0/1 | - | SW4 e0/1 |
| **SW5** | Ethernet0/2 | - | PC4 eth0 |
| **PC1** | eth0 | - | SW3 e0/2 |
| **PC1** | eth0 | `10.10.10.1/24` | Poste de test |
| **PC3** | eth0 | - | SW3 e0/3 |
| **PC3** | eth0 | `10.10.20.3/24` | Poste de test |
| **PC2** | eth0 | - | SW4 e0/2 |
| **PC2** | eth0 | `10.10.10.2/24` | Poste de test |
| **PC4** | eth0 | - | SW5 e0/2 |
| **PC4** | eth0 | `10.10.20.4/24` | Poste de test |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| Région MST | Nom `CAMPUS`, révision 1, instance 1 = VLAN 10, instance 2 = VLAN 20, le reste dans l'instance 0 |
| Racines voulues | CIST et MST1 : SW1 (secours SW2) ; MST2 : SW2 (secours SW1) |
| EtherChannel | `Port-channel1` entre SW1 et SW2 (e0/0 et e0/1), LACP |
| VLAN | 10 UTILISATEURS (`10.10.10.0/24`), 20 TELEPHONIE (`10.10.20.0/24`) |

Pour tester : `ping` entre les PC d'un même VLAN (PC1 ↔ PC2 dans le VLAN 10, PC3 ↔ PC4 dans le VLAN 20).

## Mise en place

Importe `eve/Lab-4-09-MST-PVST.zip` et démarre tout. L'état initial est dans [`configs/initial/`](configs/initial/).

## Tâches

### Partie 1 : rétablir le service

**Tâche 1.** PC2 ne joint pas PC1, PC4 ne joint pas PC3. Montre l'état des ports de frontière sur SW1 et SW2 et les messages associés. Explique le mécanisme de simulation PVST+ et la règle qu'enfreint le bâtiment B. Corrige sans toucher à SW4 ni à SW5, et de façon à ce que la correction tienne si SW1 tombe.

**Tâche 2.** Le `Port-channel1` ne monte pas. Que montre chaque côté ? Corrige en LACP, et explique le mécanisme qui a protégé le réseau d'une boucle.

**Tâche 3.** Le trafic du VLAN 20 entre SW3 et SW2 passe par SW1. Pourquoi ? Trouve la cause en comparant ce que chaque commutateur pense de la région, et corrige.

### Partie 2 : une conception robuste

**Tâche 4.** Fixe les priorités selon le tableau, avec des valeurs qui garantissent qu'aucune annonce du bâtiment B ne peut jamais rendre la frontière incohérente, même si SW1 tombe. Vérifie les racines de chaque instance, puis coupe SW1 et vérifie de nouveau.

**Tâche 5.** Le bâtiment B ne doit jamais devenir racine de quoi que ce soit, même si son équipe change ses priorités ; aucun port d'accès ne doit accepter de BPDU ; et un lien devenu unidirectionnel ne doit pas créer de boucle. Mets en place les protections adaptées, chacune au bon endroit.

**Tâche 6.** L'équipe du bâtiment B voudrait que le VLAN 10 entre dans la région par SW1 et le VLAN 20 par SW2. Montre les rôles des ports de frontière pour chaque VLAN. Est-ce possible tant que le bâtiment B reste en Rapid PVST+ ? Que faudrait-il ?

**Tâche 7.** *(Papier)* Pourquoi faut-il, dans une région MST, préparer l'affectation des VLAN à l'avance ? Que se passe-t-il au moment où l'on ajoute `instance 3 vlan 30` sur un commutateur, puis sur les autres ?

### Partie 3 : exploitation de la couche 2 (complément CCIE EI 1.1.a, 1.1.b, 1.1.c)

**Tâche 8.** Les liens de frontière (SW1–SW4, SW2–SW5) sont des fibres : un défaut sur un seul brin laisserait le port `up` d'un côté et créerait une boucle que le spanning tree ne verrait pas. Protège ces liens, et tous les liens de la région, avec UDLD en mode agressif, de façon globale sur les switchs MST et port par port sur SW4 et SW5. Vérifie `show udld neighbors`. Quelle différence entre les modes *normal* et *aggressive*, et pourquoi UDLD n'est-il pas activé par défaut sur les ports cuivre ?

**Tâche 9.** Les trunks de frontière ne doivent transporter que les VLAN 10 et 20 (élagage manuel), sans toucher au VLAN natif. Après coup, `show interfaces trunk` sur SW1 : quelle différence entre la colonne *allowed*, la colonne *active* et la colonne *forwarding* ? Pourquoi élaguer un trunk vers une autre région MST change-t-il les rôles de ports calculés pour la CIST ? Et si on retirait le VLAN natif ?

**Tâche 10.** Le réseau doit transporter des trames de 1 600 octets (étiquettes supplémentaires d'une future encapsulation) dans la région MST. Règle la MTU de couche 2 des trois switchs, vérifie-la (`show system mtu`), et observe ce qu'il se passe pour la MTU des SVI et le moment où le changement s'applique. Pourquoi est-ce une opération à planifier ?

**Tâche 11.** Sur SW3, fixe en dur l'adresse MAC de PC1 sur son port (entrée statique dans le VLAN 10 : relève la MAC avec `show ip` sur PC1 ou `show mac address-table interface Ethernet0/2`), et porte le vieillissement des adresses dynamiques à 10 minutes sur les trois switchs de la région. Que se passe-t-il si PC1 est déplacé sur un autre port ? Dans quel cas réel allonge-t-on le vieillissement des MAC, et en lien avec quel autre minuteur ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Spanning Tree** ([fiche](../../docs/fiches/spanning-tree.md))
>   - `spanning-tree portfast` sur un port vers un autre switch crée une boucle temporaire ; associe toujours PortFast à BPDU Guard (`spanning-tree portfast bpduguard default`).
>   - Un port mis en `err-disabled` par BPDU Guard ne revient pas seul : `shutdown` / `no shutdown` ou `errdisable recovery cause bpduguard`.
>   - La priorité de pont se règle par multiples de 4096 ; `spanning-tree vlan 10 root primary` recalcule la priorité **à l'instant t** et ne protège pas contre un futur switch de priorité plus basse : préfère Root Guard sur les ports vers l'accès.
>   - En MST, région = nom + révision + **table VLAN→instance** identiques ; une seule différence (même un VLAN non utilisé) crée deux régions. Vérifie `show spanning-tree mst configuration` et son *digest*.
>   - Une frontière MST / Rapid PVST+ : la racine CIST doit être dans la région MST, sinon les ports de frontière passent en `root inconsistent` (PVST Simulation).
>   - Rapid PVST+ ne converge vite que sur les liens point à point full-duplex ; un lien half-duplex est traité en `shared` et attend les temporisateurs classiques.
> - **EtherChannel** ([fiche](../../docs/fiches/etherchannel.md))
>   - `active`/`active` ou `active`/`passive` pour LACP, `desirable`/`auto` pour PAgP ; `on` des deux côtés seulement, et jamais `on` face à un protocole : le lien monte d'un côté et boucle.
>   - Tous les ports membres doivent être identiques : vitesse, duplex, mode trunk/access, VLAN natif, liste de VLAN autorisés. Un écart suspend le port (`show etherchannel summary`, drapeau `s`).
>   - Configure le `port-channel` (trunk, VLAN) sur l'interface logique **après** sa création ; une configuration posée sur un seul membre avant le `channel-group` crée l'incohérence.
>   - En L3, `no switchport` sur les membres **avant** `channel-group`, puis l'adresse IP sur le port-channel, jamais sur un membre.
> - **VLAN et trunks** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Un port en `switchport mode dynamic auto` des deux côtés ne formera **jamais** de trunk : au moins un côté doit être `desirable` ou `trunk`. Vérifie avec `show interfaces trunk`, pas seulement `show vlan`.
>   - Le VLAN natif doit être identique aux deux extrémités d'un trunk (`%CDP-4-NATIVE_VLAN_MISMATCH`) ; sinon le trafic non étiqueté change de VLAN en silence.
>   - Un VLAN qui n'existe pas dans la base du switch n'est pas transporté même s'il est autorisé sur le trunk : `show vlan brief` avant `show interfaces trunk`.
>   - `switchport trunk allowed vlan 10` **remplace** la liste ; pour ajouter, c'est `allowed vlan add 10`. Erreur classique qui coupe tous les autres VLAN.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show spanning-tree mst 0` (SW3) | Racine CIST : SW1 (priorité 0) |
| `show spanning-tree mst 2` (SW3) | Racine : SW2 ; `Ethernet0/1` en `Root FWD` |
| `show spanning-tree mst configuration digest` (SW1, SW2, SW3) | Même *digest* |
| `show etherchannel summary` (SW1, SW2) | `Po1(SU)`, deux ports `(P)` |
| `show spanning-tree inconsistentports` (SW1, SW2) | Aucun port |
| `ping 10.10.10.1` (PC2), `ping 10.10.20.3` (PC4) | OK |
| `show udld neighbors` (SW1) | SW4 vu sur `Et0/3`, état `Bidirectional` |
| `show interfaces Ethernet0/3 trunk` (SW1) | VLAN autorisés `10,20` |
| `show mac address-table static vlan 10` (SW3) | La MAC de PC1 en `STATIC` sur `Et0/2` ; `show mac address-table aging-time` : 600 |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show spanning-tree mst 0` (SW3) → Racine CIST : SW1 (priorité 0)
> - [ ] `show spanning-tree mst 2` (SW3) → Racine : SW2 ; `Ethernet0/1` en `Root FWD`
> - [ ] `show spanning-tree mst configuration digest` (SW1, SW2, SW3) → Même *digest*
> - [ ] `show etherchannel summary` (SW1, SW2) → `Po1(SU)`, deux ports `(P)`
> - [ ] `show spanning-tree inconsistentports` (SW1, SW2) → Aucun port
> - [ ] `ping 10.10.10.1` (PC2), `ping 10.10.20.3` (PC4) → OK
> - [ ] `show udld neighbors` (SW1) → SW4 vu sur `Et0/3`, état `Bidirectional`
> - [ ] `show interfaces Ethernet0/3 trunk` (SW1) → VLAN autorisés `10,20`
> - [ ] `show mac address-table static vlan 10` (SW3) → La MAC de PC1 en `STATIC` sur `Et0/2` ; `show mac address-table aging-time` : 600
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Région MST (nom, révision, table VLAN-instance, *digest*) · IST et CIST · ports de frontière · simulation PVST+ et incohérence `PVST_Inc` · priorités et `sys-id-ext` · coût de chemin externe et interne · LACP et garde contre les mauvaises configurations d'EtherChannel · `errdisable` · Root Guard · BPDU Guard · Loop Guard · UDLD · élagage manuel des trunks · MTU système · table MAC (entrées statiques, vieillissement).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1</summary>

Quand la racine CIST est dans la région, chaque BPDU PVST+ reçu sur un port de frontière, pour **chaque** VLAN, doit être inférieur aux informations de la racine CIST. Compare `show spanning-tree vlan 20` sur SW4 avec la priorité de la CIST.
</details>

<details>
<summary>Tâche 3</summary>

Deux commutateurs n'appartiennent à la même région que si le nom, la révision et la table VLAN-instance sont identiques.
</details>

## Pour aller plus loin

- Migre SW4 et SW5 dans la région `CAMPUS` sans interruption, puis répartis le trafic du bâtiment B par instance.
- Ajoute `lacp rate fast` et `port-channel min-links 2` et observe la bascule.
- Remplace la frontière par un lien routé (L3) entre les deux bâtiments, et compare.

## Questions d'entretien

1. Qu'est-ce qui définit une région MST ?
2. Qu'est-ce que l'IST, la CIST, et un port de frontière ?
3. Comment MST interagit-il avec PVST+, et pourquoi la racine doit-elle se trouver dans la région ?
4. Quelle différence entre Root Guard, Loop Guard et BPDU Guard ?
5. Que fait la garde contre les mauvaises configurations d'EtherChannel ?
6. Pourquoi ne peut-on pas répartir les VLAN à la frontière d'une région ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
