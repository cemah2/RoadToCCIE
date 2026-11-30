# Lab 1.11 · Sécurité L2 : DHCP snooping, DAI et port-security

| | |
|---|---|
| **Niveau** | ★★☆☆☆ |
| **Durée estimée** | 2 h 30 |
| **Blueprint** | CCNA v2.0 : 4.7 (DHCP snooping, Dynamic ARP Inspection, port-security) |
| **Prérequis** | Labs 1.01 et 1.07 |
| **Technologies** | Serveur DHCP pirate, DHCP snooping (ports de confiance, table des baux, limitation de débit, option 82), usurpation ARP, Dynamic ARP Inspection, port-security (maximum, *sticky*, modes de violation), err-disabled et récupération automatique |

## Contexte

Lundi matin, plusieurs utilisateurs n'ont plus accès à Internet. L'enquête est rapide : un stagiaire a branché son routeur personnel sur la prise de son bureau, et celui-ci distribue des adresses. Dans le bureau 13, quelqu'un a installé un petit switch pour brancher deux postes sur une seule prise. La direction te demande de durcir le switch d'accès pour que ces situations ne puissent plus perturber le réseau.

## Objectifs

- Comprendre les attaques par serveur DHCP pirate et par usurpation ARP.
- Configurer le DHCP snooping et lire sa table de baux.
- Résoudre le problème classique de l'option 82.
- Configurer la Dynamic ARP Inspection (DAI) et comprendre sa dépendance au DHCP snooping.
- Limiter le nombre d'adresses MAC par port avec port-security et choisir le mode de violation.
- Remettre en service un port err-disabled, à la main puis automatiquement.

## Topologie

![Topologie du lab 1.11](topology.svg)

<!-- labgen:resources:start -->
**8 nœuds** : 2 × Routeur IOL-XE 17.15, 2 × Switch IOL-L2-XE 17.15, 4 × PC virtuel (VPCS)  
**RAM estimée** : ~2.4 Go · Fichier EVE : [`eve/Lab-1-11-Securite-L2.zip`](eve/Lab-1-11-Securite-L2.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **R1** | Ethernet0/0 | `192.168.10.254/24` | SW1 e0/0 |
| **R1** | Loopback0 | `10.255.0.1/32` | Cible des tests (simule Internet) |
| **SW1** | Ethernet0/0 | - | R1 e0/0 |
| **SW1** | Ethernet1/0 | - | PC1 eth0 |
| **SW1** | Ethernet1/1 | - | PC2 eth0 |
| **SW1** | Ethernet1/2 | - | PIRATE e0/0 |
| **SW1** | Ethernet1/3 | - | SW-BUREAU e0/0 |
| **PC1** | eth0 | - | SW1 e1/0 |
| **PC2** | eth0 | - | SW1 e1/1 |
| **PIRATE** | Ethernet0/0 | `192.168.10.66/24` | SW1 e1/2 |
| **SW-BUREAU** | Ethernet0/0 | - | SW1 e1/3 |
| **SW-BUREAU** | Ethernet0/1 | - | PC3 eth0 |
| **SW-BUREAU** | Ethernet0/2 | - | PC4 eth0 |
| **PC3** | eth0 | - | SW-BUREAU e0/1 |
| **PC4** | eth0 | - | SW-BUREAU e0/2 |
<!-- labgen:addressing:end -->

Les quatre PC obtiennent leur adresse par DHCP (`192.168.10.1` et suivantes, passerelle `192.168.10.254`).

## Mise en place

1. Importe `eve/Lab-1-11-Securite-L2.zip` et démarre tous les nœuds.
2. **R1** est la passerelle et le serveur DHCP du VLAN 10. Sa Loopback0 (`10.255.0.1`) simule Internet.
3. **SW1** a le VLAN 10 sur tous ses ports, sans aucune protection.
4. **PIRATE** est un routeur qui joue le rôle de la box du stagiaire. Il contient un serveur DHCP qui annonce **lui-même** (`192.168.10.66`) comme passerelle. Son interface est désactivée au départ.
5. **SW-BUREAU** joue le petit switch non géré : configuration d'usine, à ne pas modifier.
6. Sur un VPCS, `ip dhcp` relance une demande d'adresse complète et `show ip` affiche l'adresse obtenue. Si un PC a démarré avant R1 et n'a pas d'adresse, relance simplement `ip dhcp`.

## Règles

- Tous les ports d'accès de SW1 (`e1/0` à `e1/3`) sont des ports **non fiables**. Seul l'uplink vers R1 est fiable.
- Ne modifie ni SW-BUREAU, ni la configuration DHCP de PIRATE.

## Tâches

### Partie 1 : le serveur DHCP pirate

**Tâche 1.** Fais l'état des lieux. Sur chaque PC, note l'adresse et la passerelle obtenues, puis pingue `10.255.0.1`. Sur R1, affiche les baux distribués.

**Tâche 2.** Le stagiaire branche sa box : sur PIRATE, active l'interface `e0/0`. Sur PC1 et PC2, relance une demande DHCP. Quelle passerelle obtiennent-ils ? Le ping vers `10.255.0.1` fonctionne-t-il encore ? Pourquoi est-ce PIRATE qui gagne, et quels risques cela représente-t-il ?

**Tâche 3.** Active le **DHCP snooping** sur SW1 pour le VLAN 10. Déclare l'uplink vers R1 comme port de confiance. Relance une demande DHCP sur PC1 : **il n'obtient plus aucune adresse**, ni de PIRATE ni de R1. Trouve pourquoi avec `debug ip dhcp server packet` sur R1, puis corrige.

**Tâche 4.** Relance une demande DHCP sur les quatre PC. Ils doivent tous obtenir une adresse de R1. Vérifie la table des baux du DHCP snooping et les compteurs de paquets refusés. Limite enfin les messages DHCP à **10 par seconde** sur les ports non fiables.

### Partie 2 : l'usurpation ARP

**Tâche 5.** Le stagiaire tente autre chose : sur PIRATE, remplace l'adresse de `e0/0` par **`192.168.10.254`**, l'adresse de la passerelle. Que signale R1 ? Explique comment ce type d'attaque permet d'intercepter le trafic des postes.

**Tâche 6.** Active la **Dynamic ARP Inspection** sur le VLAN 10 de SW1, avec l'uplink vers R1 en port de confiance. Pour simuler un nouveau branchement, désactive puis réactive l'interface `e0/0` de PIRATE. Que journalise SW1 ? R1 signale-t-il encore un conflit ? Les quatre PC joignent-ils toujours `10.255.0.1` ?

**Tâche 7.** Pourquoi la DAI ne bloque-t-elle pas R1, qui a une adresse fixe et n'apparaît pas dans la table du DHCP snooping ? Que se passerait-il pour un poste qui a gardé un bail obtenu **avant** l'activation du DHCP snooping ?

### Partie 3 : port-security

**Tâche 8.** Sur les quatre ports d'accès de SW1, active **port-security** : une seule adresse MAC par port, apprise automatiquement et conservée dans la configuration (*sticky*), mode de violation par défaut. Depuis PC3 **puis** PC4, pingue `10.255.0.1`. Que devient le port `e1/3` ? Quelles commandes le montrent ?

**Tâche 9.** La direction tolère le petit switch du bureau 13, mais avec **deux postes au maximum**. Au-delà, les trames des appareils en trop sont rejetées et l'incident journalisé, **sans couper le port**. Reconfigure `e1/3`, remets-le en service et vérifie que PC3 et PC4 fonctionnent tous les deux.

**Tâche 10.** Pour les autres ports, configure SW1 pour qu'un port coupé par port-security se réactive tout seul après **60 secondes**.

**Tâche 11.** Affiche la configuration de `e1/0`. Que sont devenues les adresses apprises ? Que se passerait-il au redémarrage si tu ne sauvegardais pas ? Sauvegarde.

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip dhcp snooping` | Snooping actif sur le VLAN 10, `Ethernet0/0` en `yes` (trusted), limite de 10 pps sur les ports d'accès |
| `show ip dhcp snooping binding` | Quatre baux (PC1 à PC4) avec leur adresse MAC, leur adresse IP et leur port |
| `show ip dhcp snooping statistics` | Des paquets refusés (offres de PIRATE sur un port non fiable) |
| `show ip arp inspection vlan 10` | Inspection active, des paquets refusés sur `Et1/2` |
| `show port-security` | `e1/0` à `e1/2` : 1 adresse maximum ; `e1/3` : 2 maximum, action `Restrict` |
| `show port-security interface e1/3` | `Secure-up`, 2 adresses *sticky* |
| `show errdisable recovery` | `psecure-violation` activé, intervalle de 60 s |
| Depuis chaque PC : `ping 10.255.0.1` | Succès |

## Indices

<details>
<summary>Tâche 2 : le plus rapide gagne</summary>

Un client DHCP accepte **la première offre** reçue. Par défaut, le serveur DHCP d'IOS pingue l'adresse avant de la proposer, pour vérifier qu'elle est libre : cela prend environ une seconde. La box du stagiaire répond immédiatement.
</details>

<details>
<summary>Tâche 3 : l'option 82</summary>

Quand le DHCP snooping est actif, le switch ajoute l'**option 82** (informations sur le port du client) aux requêtes. Il laisse en revanche le champ *giaddr* (adresse du relais) à `0.0.0.0`. Un serveur IOS reçoit donc une requête « relayée » sans adresse de relais et la jette (*inconsistent relay information*). Deux corrections possibles : empêcher le switch d'ajouter l'option, ou dire au serveur de faire confiance à ces requêtes.
</details>

<details>
<summary>Tâche 6 : sur quoi s'appuie la DAI</summary>

Sur un port non fiable, la DAI compare chaque paquet ARP (adresse IP et adresse MAC de l'émetteur) à la table du DHCP snooping. Un ARP qui ne correspond à aucun bail est jeté.
</details>

<details>
<summary>Tâche 9 : protect, restrict ou shutdown</summary>

**shutdown** (défaut) passe le port en err-disabled. **restrict** rejette les trames des adresses en trop, journalise et incrémente un compteur. **protect** rejette sans rien journaliser. Un port err-disabled se remet en service avec `shutdown`, puis `no shutdown`.
</details>

## Pour aller plus loin

- Active l'**IP Source Guard** (`ip verify source`) sur les ports d'accès : quel trafic bloque-t-il de plus que la DAI ?
- Configure du **storm-control** sur les ports d'accès pour limiter le trafic de diffusion.
- Que devrait faire **BPDU Guard** (lab 1.03) quand le petit switch est branché ? Est-ce souhaitable ici ?
- L'authentification des postes par **802.1X** (Tome 2, avec ISE) remplace avantageusement port-security.

## Questions d'entretien

1. Comment fonctionne une attaque par serveur DHCP pirate ? Et une attaque par épuisement DHCP (*starvation*) ?
2. Quel est le rôle d'un port de confiance en DHCP snooping ?
3. Pourquoi la DAI a-t-elle besoin du DHCP snooping ?
4. Quelle est la différence entre les modes de violation `protect`, `restrict` et `shutdown` ?
5. Qu'est-ce qu'une adresse MAC *sticky* ?
6. Comment remettre en service un port err-disabled ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/SW1.cfg`](configs/solution/SW1.cfg).
