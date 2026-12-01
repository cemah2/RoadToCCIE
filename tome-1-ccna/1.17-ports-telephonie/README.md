# Lab 1.17 · Ports d'extrémité et téléphonie IP

| | |
|---|---|
| **Niveau** | ★★☆☆☆ |
| **Durée estimée** | 2 h 30|
| **Blueprint** | CCNA v2.0 : 2.2.a à 2.2.e (ports d'extrémité : postes, imprimantes et objets connectés, bornes Wi-Fi, téléphones, hyperviseurs, équipements réseau), 2.3 (LLDP), 1.7 (options DHCP) |
| **Prérequis** | Labs 1.01, 1.02 et 1.07 |
| **Technologies** | VLAN de données et VLAN voix sur un même port, trames étiquetées et non étiquetées, PortFast et BPDU Guard, `interface range`, option DHCP 150, LLDP, PoE et classes de puissance, priorité du trafic voix (CoS/DSCP), ports d'extrémité : bornes Wi-Fi, hyperviseurs, imprimantes, objets connectés (`portfast trunk`) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : VLAN de données et VLAN voix sur un même port · trames étiquetées et non étiquetées · PortFast et BPDU Guard · `interface range` · option DHCP 150 · LLDP · PoE et classes de puissance · priorité du trafic voix (CoS/DSCP) · ports d'extrémité : bornes Wi-Fi · hyperviseurs · imprimantes · objets connectés (`portfast trunk`)
> - **Points du blueprint** : CCNA v2.0 : 2.2.a à 2.2.e (ports d'extrémité : postes, imprimantes et objets connectés, bornes Wi-Fi, téléphones, hyperviseurs, équipements réseau), 2.3 (LLDP), 1.7 (options DHCP)
> - **Avant de commencer** : Labs 1.01, 1.02 et 1.07
> - **Au programme** : 10 tâches, 8 tests de validation, 6 questions d'entretien
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

NetCorp remplace ses vieux téléphones par des **téléphones IP**. Chaque bureau n'a qu'une prise réseau : le téléphone s'y branche, et le PC se branche derrière le téléphone. Le trafic voix doit circuler dans son propre VLAN, le 40, séparé des données, pour être protégé et prioritaire. Les téléphones doivent aussi trouver le serveur qui leur fournit leur configuration.

## Objectifs

- Configurer un port d'accès qui transporte à la fois un VLAN de données et un VLAN voix.
- Comprendre comment le téléphone et le PC partagent le même câble.
- Distribuer l'option DHCP 150 (serveur TFTP) aux téléphones.
- Industrialiser la configuration des ports avec `interface range`.
- Découvrir les voisins avec LLDP.
- Dimensionner un budget PoE.

## Topologie

![Topologie du lab 1.17](topology.svg)

<!-- labgen:resources:start -->
**5 nœuds** : 3 × Routeur IOL-XE 17.15, 1 × Switch IOL-L2-XE 17.15, 1 × PC virtuel (VPCS)  
**RAM estimée** : ~2.4 Go · Fichier EVE : [`eve/Lab-1-17-Ports-Telephonie.zip`](eve/Lab-1-17-Ports-Telephonie.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **R1** | Ethernet0/0 | - | SW1 e0/0 |
| **R1** | Ethernet0/0.10 | `192.168.10.254/24` | VLAN 10 DATA |
| **R1** | Ethernet0/0.40 | `192.168.40.254/24` | VLAN 40 VOIX |
| **SW1** | Ethernet0/0 | - | R1 e0/0 |
| **SW1** | Ethernet1/0 | - | TEL1 e0/0 |
| **SW1** | Ethernet1/1 | - | TEL2 e0/0 |
| **SW1** | Ethernet1/2 | - | PC3 eth0 |
| **TEL1** | Ethernet0/0 | - | SW1 e1/0 |
| **TEL2** | Ethernet0/0 | - | SW1 e1/1 |
| **PC3** | eth0 | - | SW1 e1/2 |
<!-- labgen:addressing:end -->

| VLAN | Nom | Réseau | Passerelle | Adressage |
|---|---|---|---|---|
| 10 | DATA | 192.168.10.0/24 | .254 | DHCP (PC) |
| 40 | VOIX | 192.168.40.0/24 | .254 | DHCP (téléphones) ; serveur de téléphonie fictif en `.10` |

## Mise en place

1. Importe `eve/Lab-1-17-Ports-Telephonie.zip` et démarre tous les nœuds.
2. **TEL1** et **TEL2** sont des routeurs IOL qui simulent chacun un téléphone IP **et** le PC branché derrière lui :
   - l'interface principale `e0/0` représente le PC : ses trames sortent **sans étiquette** ;
   - la sous-interface `e0/0.40` représente le téléphone : ses trames sortent **étiquetées VLAN 40**, comme celles d'un vrai téléphone IP.
   Les deux demandent une adresse par DHCP.
3. R1 route les VLAN 10 et 40 et distribue les adresses. SW1 a des ports d'accès simples dans le VLAN 10.

## Règles

- Ne modifie pas TEL1, TEL2 ni PC3 : ils représentent les équipements des utilisateurs.
- Les ports des bureaux restent des ports **d'accès** : pas de trunk vers un poste de travail.

## Tâches

### Partie 1 : constat

**Tâche 1.** Sur TEL1, affiche `show ip interface brief`. Quelle interface a obtenu une adresse, et laquelle n'en a pas ? Sur SW1, que montrent `show interfaces Ethernet1/0 switchport` et `show mac address-table interface Ethernet1/0` ? Pourquoi les trames voix sont-elles perdues ?

### Partie 2 : le VLAN voix

**Tâche 2.** Configure les ports des bureaux 1 et 2 pour qu'ils transportent le VLAN 10 pour le PC et le VLAN 40 pour le téléphone. Ajoute PortFast et BPDU Guard. Sur TEL1, relance la demande DHCP de la voix (`shutdown` puis `no shutdown` sur `e0/0.40`) et vérifie l'adresse obtenue.

**Tâche 3.** Sur SW1, vérifie de nouveau `show interfaces Ethernet1/0 switchport` et la table MAC du port. Le port est-il devenu un trunk (`show interfaces trunk`) ?

**Tâche 4.** Les téléphones doivent télécharger leur configuration sur le serveur TFTP `192.168.40.10`. Ajoute l'**option 150** au pool `VOIX` de R1, avec un bail de 8 heures. Capture une demande DHCP de TEL2 sur le lien SW1–TEL2 (lab 0.03) et retrouve l'option dans l'offre du serveur.

### Partie 3 : industrialiser

**Tâche 5.** Le port `e1/3` (bureau 4) accueillera bientôt un téléphone. Avec **une seule** commande `interface range`, applique à `e1/0`, `e1/1` et `e1/3` la configuration standard « téléphone + PC » (description, VLAN, voix, PortFast, BPDU Guard, sans DTP). Le port `e1/2` (PC seul) garde une configuration sans VLAN voix.

### Partie 4 : découverte et alimentation

**Tâche 6.** Active **LLDP** sur SW1. Quels voisins voit-il ? Quelles informations donne `show lldp neighbors detail` sur TEL1 ? Pourquoi un vrai téléphone Cisco utiliserait-il plutôt CDP, ou LLDP-MED ?

**Tâche 7.** *(Papier)* Le switch qui remplacera SW1 a 48 ports PoE+ et un budget PoE de **370 W**. Les téléphones sont de classe 2 (7 W au port). Dix bornes Wi-Fi de classe 4 (30 W au port) doivent aussi être alimentées. Le budget suffit-il pour 38 téléphones et 10 bornes ? Que se passe-t-il quand le budget est dépassé ?

**Tâche 8.** Sauvegarde les configurations de R1 et SW1.

### Partie 5 : les autres équipements d'extrémité

**Tâche 9.** Un port de switch ne se configure pas pareil selon ce qu'on y branche. Sur les quatre ports libres `e2/0` à `e2/3` de SW1 (le nœud EVE a trois groupes de ports pour cela ; rien n'y est branché dans ce lab : ce sont des gabarits), prépare la configuration pour, dans l'ordre : une **borne Wi-Fi** pilotée par un contrôleur (ses SSID sont dans les VLAN 60 et 70, la borne elle-même se gère dans le VLAN 50) ; un **hyperviseur** dont les machines virtuelles sont dans les VLAN 10, 30 et 40 et qui étiquette lui-même les trames ; une **imprimante** du VLAN 30 ; une **caméra IP** (objet connecté) du VLAN 70, alimentée par le port. Pour chacun, justifie : accès ou trunk ? VLAN natif ? PortFast, BPDU Guard, port-security : oui ou non, et pourquoi ? Que faut-il savoir d'une borne en mode *FlexConnect* ou autonome avant de choisir ?

**Tâche 10.** *(Papier)* Affiche `show interfaces e2/0 switchport` et `show spanning-tree interface e2/0 portfast` après ta configuration. Pourquoi `spanning-tree portfast trunk` est-il nécessaire sur le port de la borne et de l'hyperviseur, et quel risque prend-on avec BPDU Guard sur le port d'un hyperviseur ?

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show interfaces Ethernet1/0 switchport` | `Administrative Mode: static access`, `Access Mode VLAN: 10 (DATA)`, `Voice VLAN: 40 (VOIX)` |
| `show mac address-table interface Ethernet1/0` | La même adresse MAC dans le VLAN 10 et dans le VLAN 40 (un seul appareil simulé) |
| `show interfaces trunk` | Seul `Et0/0` apparaît |
| `show ip interface brief` sur TEL1 | `Et0/0` en `192.168.10.x`, `Et0/0.40` en `192.168.40.x` |
| `show ip dhcp binding` sur R1 | Deux baux par téléphone simulé, plus celui de PC3 |
| `show lldp neighbors` sur SW1 | TEL1 et TEL2, capacité `R` (routeur, puisqu'il s'agit de routeurs simulés) |
| `show interfaces Ethernet2/0 switchport` (SW1) | `Administrative Mode: trunk`, natif 50, VLAN autorisés 50,60,70 |
| `show spanning-tree interface Ethernet2/1 portfast` | `PortFast is enabled` (mode trunk) |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show interfaces Ethernet1/0 switchport` → `Administrative Mode: static access`, `Access Mode VLAN: 10 (DATA)`, `Voice VLAN: 40 (VOIX)`
> - [ ] `show mac address-table interface Ethernet1/0` → La même adresse MAC dans le VLAN 10 et dans le VLAN 40 (un seul appareil simulé)
> - [ ] `show interfaces trunk` → Seul `Et0/0` apparaît
> - [ ] `show ip interface brief` sur TEL1 → `Et0/0` en `192.168.10.x`, `Et0/0.40` en `192.168.40.x`
> - [ ] `show ip dhcp binding` sur R1 → Deux baux par téléphone simulé, plus celui de PC3
> - [ ] `show lldp neighbors` sur SW1 → TEL1 et TEL2, capacité `R` (routeur, puisqu'il s'agit de routeurs simulés)
> - [ ] `show interfaces Ethernet2/0 switchport` (SW1) → `Administrative Mode: trunk`, natif 50, VLAN autorisés 50,60,70
> - [ ] `show spanning-tree interface Ethernet2/1 portfast` → `PortFast is enabled` (mode trunk)
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : VLAN de données et VLAN voix sur un même port · trames étiquetées et non étiquetées · PortFast et BPDU Guard · `interface range` · option DHCP 150 · LLDP · PoE et classes de puissance · priorité du trafic voix (CoS/DSCP) · ports d'extrémité : bornes Wi-Fi · hyperviseurs · imprimantes · objets connectés (`portfast trunk`).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : que fait un port d'accès d'une trame étiquetée ?</summary>

Un port d'accès attend des trames **sans étiquette**, qu'il range dans son VLAN d'accès. Une trame étiquetée avec un autre VLAN est jetée, sauf si ce VLAN est déclaré comme **VLAN voix** sur le port.
</details>

<details>
<summary>Tâche 2 : une commande de plus</summary>

`switchport voice vlan 40`, en plus de `switchport access vlan 10`. Un vrai téléphone Cisco apprend le numéro du VLAN voix par CDP (ou LLDP-MED), puis étiquette lui-même son trafic. Notre téléphone simulé est préconfiguré.
</details>

<details>
<summary>Tâche 4 : syntaxe de l'option</summary>

Dans le pool : `option 150 ip 192.168.40.10`. La durée du bail : `lease <jours> <heures> <minutes>`.
</details>

<details>
<summary>Tâche 7 : classes PoE</summary>

Classe 1 : 4 W ; classe 2 : 7 W ; classe 3 : 15,4 W (802.3af, PoE) ; classe 4 : 30 W (802.3at, PoE+) ; jusqu'à 60 W et 90 W en 802.3bt (UPoE). Ces valeurs sont réservées **au port** du switch, un peu au-dessus de ce que reçoit l'appareil, car le câble consomme une partie de la puissance.
</details>

## Pour aller plus loin

- Sur un Catalyst récent, `auto qos voip cisco-phone` configure en une commande la confiance des marquages du téléphone. Renseigne-toi sur la différence entre CoS (802.1p, dans l'étiquette) et DSCP (dans l'en-tête IP). C'est le sujet du lab 2.24.
- Ajoute de la **sécurité de port** (lab 1.11) sur les ports des bureaux : combien d'adresses MAC faut-il autoriser avec un téléphone et un PC ?
- Configure du **storm-control** sur les ports d'accès pour limiter la diffusion.

## Questions d'entretien

1. Comment un téléphone IP et un PC partagent-ils un même port de switch ?
2. Pourquoi séparer la voix dans un VLAN dédié ?
3. Comment un téléphone Cisco apprend-il son VLAN voix ?
4. À quoi sert l'option DHCP 150 ? Et l'option 66 ?
5. Quelle est la différence entre PoE, PoE+ et UPoE ?
6. Qu'apporte PortFast sur un port de bureau, et pourquoi l'associer à BPDU Guard ?

## Solution

[SOLUTION.md](SOLUTION.md), [`configs/solution/R1.cfg`](configs/solution/R1.cfg) et [`configs/solution/SW1.cfg`](configs/solution/SW1.cfg).
