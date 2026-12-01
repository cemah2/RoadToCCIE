# Lab 1.03 · Spanning Tree : Rapid PVST+ et protections

| | |
|---|---|
| **Niveau** | ★★☆☆☆ |
| **Durée estimée** | 2 h |
| **Blueprint** | CCNA v2.0 : 2.5.a (pont racine, noms des ports), 2.5.b (états et rôles), 2.5.c (PortFast), 2.5.d (Root Guard, Loop Guard, BPDU Guard) |
| **Prérequis** | Labs 1.01 et 1.02 |
| **Technologies** | PVST+, Rapid PVST+, priorité de pont, coût et priorité de port, PortFast, BPDU Guard, Root Guard, Loop Guard, err-disable recovery |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : PVST+ · Rapid PVST+ · priorité de pont · coût et priorité de port · PortFast · BPDU Guard · Root Guard · Loop Guard · err-disable recovery
> - **Points du blueprint** : CCNA v2.0 : 2.5.a (pont racine, noms des ports), 2.5.b (états et rôles), 2.5.c (PortFast), 2.5.d (Root Guard, Loop Guard, BPDU Guard)
> - **Avant de commencer** : Labs 1.01 et 1.02
> - **Au programme** : 13 tâches, 9 tests de validation, 5 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 30 min · P2 ≈ 20 min · P3 ≈ 20 min · P4 ≈ 30 min · P5 ≈ 30 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Spanning Tree](../../docs/fiches/spanning-tree.md) · [Supervision et gestion](../../docs/fiches/services-ip.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le réseau du site repose sur deux switchs de distribution redondants (SW1, SW2), reliés entre eux par deux câbles, et un switch d'accès (SW3) raccordé aux deux. Cette redondance crée des boucles physiques que Spanning Tree doit gérer. Aujourd'hui, personne ne sait quel switch est racine : l'élection s'est faite au hasard des adresses MAC. Tu dois reprendre le contrôle de la topologie logique, accélérer la convergence et protéger le réseau des erreurs de branchement. Un utilisateur du bureau 12 a d'ailleurs ramené un petit switch de chez lui (SW4)…

## Objectifs

- Lire l'état Spanning Tree : pont racine, rôles et états des ports.
- Passer en Rapid PVST+ et mesurer le gain de convergence.
- Placer le pont racine par VLAN pour répartir la charge.
- Influencer le choix des ports avec le coût et la priorité de port.
- Protéger la périphérie avec PortFast et BPDU Guard, et le cœur avec Root Guard et Loop Guard.

## Topologie

![Topologie du lab 1.03](topology.svg)

<!-- labgen:resources:start -->
**6 nœuds** : 4 × Switch IOL-L2-XE 17.15, 2 × PC virtuel (VPCS)  
**RAM estimée** : ~2.4 Go · Fichier EVE : [`eve/Lab-1-03-Rapid-PVST.zip`](eve/Lab-1-03-Rapid-PVST.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **SW1** | Ethernet0/0 | - | SW2 e0/0 |
| **SW1** | Ethernet0/1 | - | SW2 e0/1 |
| **SW1** | Ethernet0/2 | - | SW3 e0/2 |
| **SW1** | Vlan10 | `192.168.10.251/24` | Cible de ping VLAN 10 |
| **SW1** | Vlan20 | `192.168.20.251/24` | Cible de ping VLAN 20 |
| **SW2** | Ethernet0/0 | - | SW1 e0/0 |
| **SW2** | Ethernet0/1 | - | SW1 e0/1 |
| **SW2** | Ethernet0/3 | - | SW3 e0/3 |
| **SW2** | Vlan10 | `192.168.10.252/24` | Cible de ping VLAN 10 |
| **SW2** | Vlan20 | `192.168.20.252/24` | Cible de ping VLAN 20 |
| **SW3** | Ethernet0/2 | - | SW1 e0/2 |
| **SW3** | Ethernet0/3 | - | SW2 e0/3 |
| **SW3** | Ethernet1/0 | - | PC1 eth0 |
| **SW3** | Ethernet1/1 | - | PC2 eth0 |
| **SW3** | Ethernet1/3 | - | SW4 e0/0 |
| **SW4** | Ethernet0/0 | - | SW3 e1/3 |
| **PC1** | eth0 | `192.168.10.1/24` | SW3 e1/0 |
| **PC2** | eth0 | `192.168.20.2/24` | SW3 e1/1 |
<!-- labgen:addressing:end -->

VLAN : 10 UTILISATEURS, 20 TELEPHONIE, 999 NATIF. Tous les liens entre switchs sont des trunks 802.1Q (VLAN 10 et 20 autorisés, natif 999), déjà configurés.

## Mise en place

1. Importe `eve/Lab-1-03-Rapid-PVST.zip` et démarre tous les nœuds **sauf SW4** pour l'instant.
2. Les VLAN, les trunks, les ports des PC et les SVI de SW1 et SW2 sont déjà configurés. Le mode Spanning Tree est celui par défaut.

## Règles

- Ne modifie pas la configuration de SW4 : c'est l'équipement d'un utilisateur.
- Pour placer les ponts racine, utilise des valeurs de priorité explicites, pas les macros `root primary` / `root secondary`.

## Tâches

### Partie 1 : état des lieux

**Tâche 1.** Sur les trois switchs, relève le mode Spanning Tree actif (`show spanning-tree summary`). S'il ne s'agit pas de `pvst`, passe les trois switchs en `spanning-tree mode pvst` pour la suite de cette partie.

**Tâche 2.** Pour les VLAN 10 et 20, identifie le pont racine et explique pourquoi c'est lui. Sur une feuille, dessine la topologie et indique pour chaque port son rôle (*Root*, *Designated*, *Alternate*) et son état.

**Tâche 3.** Mesure la convergence en PVST+ classique :
1. Depuis PC1, lance un ping continu vers SW1 : `ping 192.168.10.251 -t`.
2. Désactive le port racine de SW3 pour le VLAN 10.
3. Compte les pings perdus, puis réactive le port.

### Partie 2 : Rapid PVST+ et placement des racines

**Tâche 4.** Passe les trois switchs en **Rapid PVST+**. Refais la mesure de la tâche 3 et compare.

**Tâche 5.** Place les ponts racine pour répartir la charge :

| VLAN | Racine primaire | Racine secondaire |
|---|---|---|
| 10 | SW1 (priorité 4096) | SW2 (priorité 8192) |
| 20 | SW2 (priorité 4096) | SW1 (priorité 8192) |

Vérifie sur SW3 que le port racine du VLAN 10 mène à SW1 et celui du VLAN 20 à SW2. Quelle valeur de priorité est affichée, et pourquoi n'est-ce pas exactement 4096 ?

### Partie 3 : influencer le choix des ports

**Tâche 6.** Entre SW1 et SW2, le trafic du VLAN 10 passe par défaut sur le lien e0/0. Fais-le passer sur le lien **e0/1**, sans toucher aux coûts. Sur quel switch dois-tu agir, et pourquoi ?

**Tâche 7.** Sur SW3, fais passer le VLAN 20 par SW1 (port e0/2) en modifiant uniquement un **coût de port** sur SW3. Avant de configurer, calcule le coût de chemin de chaque solution. Vérifie, puis supprime la modification pour revenir au design de la tâche 5.

### Partie 4 : protéger la périphérie

**Tâche 8.** Sur SW3, configure les ports de PC1 et PC2 en **PortFast** avec **BPDU Guard**.

**Tâche 9.** La prise du bureau 12 (SW3 e1/3) doit devenir un port d'accès du VLAN 10, avec les mêmes protections. Démarre SW4 puis active e1/3. Que se passe-t-il ? Quel message apparaît, et dans quel état est le port ?

**Tâche 10.** Configure une réactivation automatique des ports bloqués par BPDU Guard au bout de **30 secondes**. Observe le comportement tant que SW4 est branché, puis désactive définitivement e1/3 (l'utilisateur a été prévenu).

### Partie 5 : protéger le cœur

**Tâche 11.** SW3 ne doit jamais pouvoir devenir racine. Configure **Root Guard** sur les ports de SW1 et SW2 qui descendent vers SW3. Teste en donnant à SW3 la priorité 0 pour le VLAN 10. Observe, puis annule le test.

**Tâche 12.** Active **Loop Guard** sur SW3 et explique en deux phrases quelle panne il prévient.

**Tâche 13.** Sauvegarde les configurations.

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
> - **Supervision et gestion** ([fiche](../../docs/fiches/services-ip.md))
>   - SNMPv3 : `snmp-server group … v3 priv` **puis** `snmp-server user … v3 auth sha … priv aes 128 …` ; l'utilisateur n'apparaît pas dans la *running-config* (c'est normal), vérifie avec `show snmp user`.
>   - `snmp-server community public RO` sans ACL = lecture de toute la configuration depuis n'importe où ; et SNMPv2c ne chiffre rien.
>   - Avec une VRF de gestion, chaque service doit la connaître : `logging host … vrf MGMT`, `ntp server … vrf MGMT` (ou `ntp source`), `snmp-server host … vrf MGMT`, `ip tftp source-interface`, `ip ssh source-interface`.
>   - SPAN : une session a une seule destination ; le port de destination ne transmet plus de trafic normal ; et RSPAN exige un VLAN `remote-span` sur **tous** les switches traversés.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu (fin de lab) |
|---|---|
| `show spanning-tree summary` | Mode `rapid-pvst` sur les trois switchs. Sur SW3 : Loop Guard activé, BPDU Guard et PortFast selon ta méthode. |
| `show spanning-tree vlan 10` (SW1) | `This bridge is the root`. Priorité 4106. Tous les ports *Desg FWD*. |
| `show spanning-tree vlan 20` (SW2) | `This bridge is the root`. Priorité 4116. |
| `show spanning-tree vlan 10` (SW2) | Port racine **Et0/1** (tâche 6), Et0/0 en *Altn BLK*. |
| `show spanning-tree vlan 10` (SW3) | Root port Et0/2, Et0/3 en *Altn BLK*. Les ports des PC en *Desg FWD … P2p Edge*. |
| `show spanning-tree vlan 20` (SW3) | Root port Et0/3, Et0/2 en *Altn BLK*. |
| `show interfaces status err-disabled` | Vide en fin de lab (e1/3 est `disabled`). |
| `show spanning-tree inconsistentports` | Vide en fin de lab. |
| Ping continu pendant une panne du port racine | PVST+ : environ 30 s de pertes. Rapid PVST+ : 0 à 2 pings perdus. |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show spanning-tree summary` → Mode `rapid-pvst` sur les trois switchs. Sur SW3 : Loop Guard activé, BPDU Guard et PortFast selon ta méthode.
> - [ ] `show spanning-tree vlan 10` (SW1) → `This bridge is the root`. Priorité 4106. Tous les ports *Desg FWD*.
> - [ ] `show spanning-tree vlan 20` (SW2) → `This bridge is the root`. Priorité 4116.
> - [ ] `show spanning-tree vlan 10` (SW2) → Port racine Et0/1 (tâche 6), Et0/0 en *Altn BLK*.
> - [ ] `show spanning-tree vlan 10` (SW3) → Root port Et0/2, Et0/3 en *Altn BLK*. Les ports des PC en *Desg FWD … P2p Edge*.
> - [ ] `show spanning-tree vlan 20` (SW3) → Root port Et0/3, Et0/2 en *Altn BLK*.
> - [ ] `show interfaces status err-disabled` → Vide en fin de lab (e1/3 est `disabled`).
> - [ ] `show spanning-tree inconsistentports` → Vide en fin de lab.
> - [ ] Ping continu pendant une panne du port racine → PVST+ : environ 30 s de pertes. Rapid PVST+ : 0 à 2 pings perdus.
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 5 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : PVST+ · Rapid PVST+ · priorité de pont · coût et priorité de port · PortFast · BPDU Guard · Root Guard · Loop Guard · err-disable recovery.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 2 : l'élection en trois questions</summary>

1. Qui est le pont racine ? Le plus petit Bridge ID (priorité, puis adresse MAC).
2. Pour chaque switch non racine, quel est le port racine ? Le plus petit coût vers la racine, puis le plus petit Bridge ID de l'émetteur, puis le plus petit Port ID de l'émetteur.
3. Pour chaque segment, quel est le port désigné ? Celui du switch qui a le plus petit coût vers la racine (même ordre de départage). Les autres ports sont *Alternate* (ou *Backup*).
</details>

<details>
<summary>Tâche 6 : pourquoi agir sur l'autre switch ?</summary>

Quand deux ports de SW2 reçoivent des BPDU de même coût du même pont, SW2 départage avec le **Port ID annoncé par l'émetteur**, donc celui de SW1. La priorité de port se configure par VLAN : `spanning-tree vlan 10 port-priority <valeur>` (multiple de 16).
</details>

<details>
<summary>Tâche 7 : quel coût pour un port ?</summary>

Regarde la colonne `Cost` de `show spanning-tree vlan 20` sur SW3. Avec la méthode de calcul courte, un port à 10 Mb/s (les interfaces IOL) coûte 100. Le coût d'un chemin est la somme des coûts des ports **racine et entrants** jusqu'à la racine.
</details>

<details>
<summary>Tâche 8 : syntaxe PortFast selon les versions</summary>

Par interface : `spanning-tree portfast` et `spanning-tree bpduguard enable`. Globalement, pour tous les ports d'accès : `spanning-tree portfast default` et `spanning-tree portfast bpduguard default`. Certaines versions préfèrent le mot-clé `edge` (`spanning-tree portfast edge …`) : utilise l'aide `?`.
</details>

## Pour aller plus loin

- Capture les BPDU sur un trunk avec Wireshark. Repère l'adresse MAC de destination PVST+ (`01:00:0c:cc:cc:cd`), le champ VLAN et les drapeaux *proposal/agreement* de RSTP.
- Branche SW4 sur un port sans BPDU Guard, mais avec **BPDU Filter**. Pourquoi est-ce dangereux ?
- Comment MST (Tome 2) réduit-il le nombre d'instances Spanning Tree par rapport à PVST+ ?

## Questions d'entretien

1. Comment le pont racine est-il élu ? Comment forcer le choix ?
2. Quelle est la différence entre un port *Alternate* et un port *Backup* ?
3. Pourquoi Rapid PVST+ converge-t-il plus vite que PVST+ ?
4. Différence entre BPDU Guard et Root Guard ? Où place-t-on chacun ?
5. Que se passe-t-il si on active PortFast sur un port relié à un switch ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
