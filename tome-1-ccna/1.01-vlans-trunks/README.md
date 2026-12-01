# Lab 1.01 · VLAN, trunks 802.1Q et CDP/LLDP

| | |
|---|---|
| **Niveau** | ★☆☆☆☆ |
| **Durée estimée** | 1 h 30 |
| **Blueprint** | CCNA v2.0 : 2.1.b (trunks 802.1Q), 2.2.a (ports d'extrémité pour hôtes), 2.3 (CDP/LLDP) |
| **Prérequis** | Tome 0 (EVE-NG, CLI IOS-XE) |
| **Technologies** | VLAN, VTP transparent, ports d'accès, trunk 802.1Q, VLAN natif, DTP, SVI de management, CDP, LLDP |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : VLAN · VTP transparent · ports d'accès · trunk 802.1Q · VLAN natif · DTP · SVI de management · CDP · LLDP
> - **Points du blueprint** : CCNA v2.0 : 2.1.b (trunks 802.1Q), 2.2.a (ports d'extrémité pour hôtes), 2.3 (CDP/LLDP)
> - **Avant de commencer** : Tome 0 (EVE-NG, CLI IOS-XE)
> - **Au programme** : 13 tâches, 10 tests de validation, 5 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 30 min · P2 ≈ 15 min · P3 ≈ 10 min · P4 ≈ 10 min · P5 ≈ 15 min · P6 ≈ 20 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Une agence occupe deux étages. Chaque étage a son switch d'accès, et les deux switchs sont reliés par un seul câble. La comptabilité et les RH sont présentes aux deux étages et doivent être isolées l'une de l'autre. On te demande de segmenter le réseau en VLAN, de relier les étages par un trunk propre et sécurisé, et de vérifier le câblage réel avec les protocoles de découverte.

## Objectifs

- Créer des VLAN nommés et affecter des ports d'accès.
- Configurer un trunk 802.1Q statique : VLAN natif dédié, liste de VLAN autorisés, DTP désactivé.
- Mettre en place une SVI de management.
- Comprendre pourquoi deux hôtes de VLAN différents ne communiquent pas sans routeur.
- Valider la topologie avec CDP et LLDP, et savoir les désactiver là où ils n'ont rien à faire.
- Reconnaître les symptômes de deux erreurs classiques : VLAN natif différent et VLAN non autorisé sur le trunk.

## Topologie

![Topologie du lab 1.01](topology.svg)

<!-- labgen:resources:start -->
**6 nœuds** : 2 × Switch IOL-L2-XE 17.15, 4 × PC virtuel (VPCS)  
**RAM estimée** : ~1.2 Go · Fichier EVE : [`eve/Lab-1-01-VLAN-Trunks.zip`](eve/Lab-1-01-VLAN-Trunks.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **SW1** | Ethernet0/0 | - | SW2 e0/0 |
| **SW1** | Ethernet1/0 | - | PC1 eth0 |
| **SW1** | Ethernet1/1 | - | PC2 eth0 |
| **SW2** | Ethernet0/0 | - | SW1 e0/0 |
| **SW2** | Ethernet1/0 | - | PC3 eth0 |
| **SW2** | Ethernet1/1 | - | PC4 eth0 |
| **PC1** | eth0 | `192.168.10.1/24` | SW1 e1/0 |
| **PC2** | eth0 | `192.168.20.2/24` | SW1 e1/1 |
| **PC3** | eth0 | `192.168.10.3/24` | SW2 e1/0 |
| **PC4** | eth0 | `192.168.20.4/24` | SW2 e1/1 |
<!-- labgen:addressing:end -->

**VLAN à créer**

| VLAN | Nom | Usage |
|---|---|---|
| 10 | COMPTA | Postes de la comptabilité, 192.168.10.0/24 |
| 20 | RH | Postes des RH, 192.168.20.0/24 |
| 99 | MGMT | Management des switchs, 192.168.99.0/24 |
| 666 | PARKING | Ports inutilisés (désactivés) |
| 999 | NATIF | VLAN natif des trunks, ne transporte aucun hôte |

**Management** : SW1 `192.168.99.51/24`, SW2 `192.168.99.52/24` (interface Vlan99).

## Mise en place

1. Dans EVE-NG, importe `eve/Lab-1-01-VLAN-Trunks.zip` (menu **Import**), ouvre le lab et démarre tous les nœuds.
2. Les configurations initiales sont intégrées au lab : nom d'hôte et paramètres de console sur les switchs, nom et adresse IP sur les PC. Si un PC démarre sans adresse, configure-la à la main (ex. `ip 192.168.10.1/24` sur PC1, puis `save`).
3. Les configurations initiales sont aussi dans [`configs/initial/`](configs/initial/).

## Règles

- Utilise uniquement les VLAN et adresses du plan.
- Toute configuration doit survivre à un redémarrage : sauvegarde (`write memory`) en fin de lab.
- Les noms de VLAN sont en majuscules, comme dans le tableau.

## Tâches

### Partie 1 : VLAN et ports d'accès

**Tâche 1.** Sur SW1 et SW2, configure VTP en mode **transparent**. Les VLAN doivent apparaître dans la `running-config`.

**Tâche 2.** Sur les deux switchs, crée les VLAN 10, 20, 99, 666 et 999 avec leurs noms.

**Tâche 3.** Configure les ports reliés aux PC en **mode accès statique**, dans le VLAN de leur service, sans négociation DTP. Ajoute une description du type `PC1 - COMPTA`.

**Tâche 4.** Tous les ports non utilisés des deux switchs (e0/1 à e0/3, e1/2 et e1/3) doivent être en mode accès dans le VLAN 666, **désactivés**, avec la description `INUTILISE`.

### Partie 2 : le trunk entre les étages

**Tâche 5.** Configure le lien SW1 e0/0 ↔ SW2 e0/0 comme un trunk 802.1Q **statique** :
- la négociation DTP est désactivée ;
- le VLAN natif est le 999 ;
- seuls les VLAN 10, 20 et 99 sont autorisés.

**Tâche 6.** Vérifie que le trunk est opérationnel et que les trois VLAN y sont actifs et en état *forwarding*.

### Partie 3 : management

**Tâche 7.** Crée l'interface Vlan99 sur chaque switch avec l'adresse du plan. SW1 doit pinger SW2 sur `192.168.99.52`.

### Partie 4 : tests entre hôtes

**Tâche 8.** Vérifie que :
- PC1 joint PC3, et PC2 joint PC4 ;
- PC1 **ne joint pas** PC2.

Explique en une phrase pourquoi le dernier test échoue, puis ce qu'il faudrait ajouter pour qu'il réussisse (c'est l'objet du lab 1.02).

### Partie 5 : découverte des voisins

**Tâche 9.** Avec CDP, vérifie que SW1 voit SW2 sur le bon port. Désactive ensuite CDP sur tous les ports reliés aux PC, mais pas sur le trunk.

**Tâche 10.** Active LLDP sur les deux switchs, vérifie le voisinage LLDP, puis désactive l'émission et la réception LLDP sur les ports des PC.

### Partie 6 : provoquer et diagnostiquer des pannes

**Tâche 11.** Sur SW2 uniquement, remets le VLAN natif du trunk à 1. Note les messages qui apparaissent sur les consoles et ce qu'indiquent `show spanning-tree inconsistentports` et `show cdp neighbors detail`. Remets ensuite le VLAN natif à 999.

**Tâche 12.** Sur SW1, retire le VLAN 10 de la liste des VLAN autorisés sur le trunk. Quels pings échouent ? Quelle ligne de `show interfaces trunk` le montre ? Rétablis la configuration.

**Tâche 13.** Sauvegarde la configuration des deux switchs.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **VLAN et trunks** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Un port en `switchport mode dynamic auto` des deux côtés ne formera **jamais** de trunk : au moins un côté doit être `desirable` ou `trunk`. Vérifie avec `show interfaces trunk`, pas seulement `show vlan`.
>   - Le VLAN natif doit être identique aux deux extrémités d'un trunk (`%CDP-4-NATIVE_VLAN_MISMATCH`) ; sinon le trafic non étiqueté change de VLAN en silence.
>   - Un VLAN qui n'existe pas dans la base du switch n'est pas transporté même s'il est autorisé sur le trunk : `show vlan brief` avant `show interfaces trunk`.
>   - `switchport trunk allowed vlan 10` **remplace** la liste ; pour ajouter, c'est `allowed vlan add 10`. Erreur classique qui coupe tous les autres VLAN.
>   - En VTP serveur/client, un switch avec un numéro de révision supérieur écrase la base de VLAN de tout le domaine : passe les nouveaux switches en `transparent` ou remets la révision à zéro (changer le nom de domaine) avant de les raccorder.
> - **Routage inter-VLAN** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Une SVI reste `down/down` tant qu'aucun port actif n'appartient au VLAN (ou qu'un trunk ne l'autorise) : ce n'est pas un problème de configuration de la SVI.
>   - Sur un switch L3, `ip routing` n'est pas activé par défaut sur toutes les plateformes : sans lui, les SVI répondent au ping mais le routage entre VLAN ne se fait pas.
>   - En router-on-a-stick, `encapsulation dot1Q 10` se tape **avant** l'adresse IP sur la sous-interface, et le port physique doit être `no shutdown` sans adresse.
>   - Le VLAN natif en router-on-a-stick se déclare avec `encapsulation dot1Q 1 native` ; sinon le trafic non étiqueté est ignoré.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Ce que tu dois voir |
|---|---|
| `show vlan brief` | Les VLAN 10, 20, 99, 666 et 999 avec leurs noms. e1/0 dans le VLAN 10, e1/1 dans le 20, les ports inutilisés dans le 666. **e0/0 n'apparaît dans aucun VLAN** : un port trunk n'est pas listé. |
| `show interfaces trunk` | e0/0 en mode `on`, encapsulation `802.1q`, statut `trunking`, VLAN natif 999. Autorisés : `10,20,99`. Actifs et en forwarding : `10,20,99`. |
| `show interfaces e0/0 switchport` | `Negotiation of Trunking: Off`, `Trunking Native Mode VLAN: 999 (NATIF)`. |
| `show interfaces status` | Les ports inutilisés en `disabled`. |
| `show vtp status` | `VTP Operating Mode : Transparent`. |
| `show cdp neighbors` | SW2 vu via `Eth 0/0`, port distant `Eth 0/0`. Aucun voisin sur les ports des PC (VPCS ne parle pas CDP). |
| `show lldp neighbors` | SW2 vu via `Et0/0`. |
| `show mac address-table dynamic` | Les adresses MAC de PC1 et PC3 dans le VLAN 10, celles de PC2 et PC4 dans le VLAN 20, apprises sur e1/x (local) ou e0/0 (distant). |
| Depuis PC1 : `ping 192.168.10.3` | Succès. |
| Depuis PC1 : `ping 192.168.20.2` | Échec : `host (192.168.20.2) not reachable`. |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show vlan brief` → Les VLAN 10, 20, 99, 666 et 999 avec leurs noms. e1/0 dans le VLAN 10, e1/1 dans le 20, les ports inutilisés dans le 666. e0/0 n'apparaît dans aucun VLAN : un port trunk n'est pas listé.
> - [ ] `show interfaces trunk` → e0/0 en mode `on`, encapsulation `802.1q`, statut `trunking`, VLAN natif 999. Autorisés : `10,20,99`. Actifs et en forwarding : `10,20,99`.
> - [ ] `show interfaces e0/0 switchport` → `Negotiation of Trunking: Off`, `Trunking Native Mode VLAN: 999 (NATIF)`.
> - [ ] `show interfaces status` → Les ports inutilisés en `disabled`.
> - [ ] `show vtp status` → `VTP Operating Mode : Transparent`.
> - [ ] `show cdp neighbors` → SW2 vu via `Eth 0/0`, port distant `Eth 0/0`. Aucun voisin sur les ports des PC (VPCS ne parle pas CDP).
> - [ ] `show lldp neighbors` → SW2 vu via `Et0/0`.
> - [ ] `show mac address-table dynamic` → Les adresses MAC de PC1 et PC3 dans le VLAN 10, celles de PC2 et PC4 dans le VLAN 20, apprises sur e1/x (local) ou e0/0 (distant).
> - [ ] Depuis PC1 : `ping 192.168.10.3` → Succès.
> - [ ] Depuis PC1 : `ping 192.168.20.2` → Échec : `host (192.168.20.2) not reachable`.
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 5 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : VLAN · VTP transparent · ports d'accès · trunk 802.1Q · VLAN natif · DTP · SVI de management · CDP · LLDP.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : pourquoi le mode transparent ?</summary>

En mode serveur ou client, les VLAN sont stockés dans `vlan.dat` et n'apparaissent pas dans la `running-config`. En mode transparent, ils y apparaissent, ce qui rend la configuration lisible et sauvegardable. Commande : `vtp mode transparent`.
</details>

<details>
<summary>Tâche 5 : la commande d'encapsulation est refusée</summary>

Certaines plateformes ne connaissent que le 802.1Q. La commande `switchport trunk encapsulation dot1q` y est inutile, voire inexistante. Si elle est refusée, passe directement à `switchport mode trunk`.
</details>

<details>
<summary>Tâche 9 : CDP par interface</summary>

`no cdp run` désactive CDP sur tout l'équipement. Sur une seule interface, c'est `no cdp enable`.
</details>

<details>
<summary>Tâche 11 : où voir le problème ?</summary>

CDP transmet le VLAN natif de chaque côté et le signale par un message `%CDP-4-NATIVE_VLAN_MISMATCH`. De son côté, PVST+ met les ports concernés en état *inconsistent* (type `PVID Inconsistent`) pour éviter des boucles entre VLAN.
</details>

## Pour aller plus loin

- Remplace les VPCS par deux nœuds Linux et observe l'étiquette 802.1Q dans une capture Wireshark sur le trunk (lab 0.03).
- Laisse DTP actif des deux côtés (`dynamic auto` / `dynamic auto`) : le trunk se forme-t-il ? Et en `dynamic desirable` / `dynamic auto` ?
- Pourquoi un VLAN natif inutilisé protège-t-il contre l'attaque *VLAN hopping* par double étiquetage ?

## Questions d'entretien

1. Quelle est la différence entre un port d'accès et un port trunk ?
2. À quoi sert le VLAN natif ? Pourquoi éviter le VLAN 1 ?
3. Pourquoi désactiver DTP sur les ports d'accès ?
4. Quelle est la différence entre « VLAN autorisé » et « VLAN actif » sur un trunk ?
5. CDP ou LLDP : lequel choisir dans un réseau multi-constructeur, et pourquoi ?

## Solution

La solution détaillée et les configurations finales sont dans [SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/). Ne les ouvre qu'après avoir terminé le lab.
