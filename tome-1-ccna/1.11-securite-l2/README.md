# Lab 1.11 · Sécurité L2 : DHCP snooping, DAI et port-security

| | |
|---|---|
| **Niveau** | ★★☆☆☆ |
| **Durée estimée** | 3 h|
| **Blueprint** | CCNA v2.0 : 4.7 (DHCP snooping, Dynamic ARP Inspection, port-security) |
| **Prérequis** | Labs 1.01 et 1.07 |
| **Technologies** | Serveur DHCP pirate, DHCP snooping (ports de confiance, table des baux, limitation de débit, option 82), usurpation ARP, Dynamic ARP Inspection, port-security (maximum, *sticky*, modes de violation), err-disabled et récupération automatique, storm-control (seuil, action), RA Guard IPv6 |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Serveur DHCP pirate · DHCP snooping (ports de confiance, table des baux, limitation de débit, option 82) · usurpation ARP · Dynamic ARP Inspection · port-security (maximum, *sticky*, modes de violation) · err-disabled et récupération automatique · storm-control (seuil, action) · RA Guard IPv6
> - **Points du blueprint** : CCNA v2.0 : 4.7 (DHCP snooping, Dynamic ARP Inspection, port-security)
> - **Avant de commencer** : Labs 1.01 et 1.07
> - **Au programme** : 13 tâches, 10 tests de validation, 6 questions d'entretien
> - **Fiches de révision** : [Sécurité de couche 2](../../docs/fiches/securite-l2.md) · [IPv6](../../docs/fiches/ipv6.md) · [Services IP (DHCP, DNS, NTP)](../../docs/fiches/services-ip.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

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

### Partie 4 : tempêtes et faux routeurs IPv6

**Tâche 12.** Un poste en panne ou une boucle peuvent noyer le VLAN sous les diffusions. Sur les quatre ports d'accès, limite le trafic de **diffusion** entrant à 1 % de la bande passante du port, et demande au switch de signaler le dépassement (trap SNMP, journal) plutôt que de couper le port. Vérifie avec `show storm-control`. Simule une rafale depuis PC1 (`ping 192.168.10.255 -c 2000 -i 0.001`… ou simplement un `ping` de la diffusion en boucle) et observe le compteur. Quelle est l'autre action possible, et pourquoi ne pas l'activer sur un port qui alimente un petit switch ?

**Tâche 13.** Le réseau passera bientôt en IPv6, et le stagiaire a déjà trouvé comment annoncer une fausse passerelle IPv6 (*Router Advertisement*) depuis son poste. Sans attendre, protège les quatre ports d'accès : seul l'uplink vers R1 a le droit d'émettre des annonces de routeur (**RA Guard**). Teste depuis PIRATE (active `ipv6 unicast-routing` et une adresse IPv6 sur `e0/0`, par exemple `2001:db8:10::254/64`) et observe sur SW1 `show ipv6 nd raguard` et les journaux. Quel est l'équivalent IPv4 de cette attaque, et de cette protection ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Sécurité de couche 2** ([fiche](../../docs/fiches/securite-l2.md))
>   - DHCP snooping sans `ip dhcp snooping trust` sur les ports **vers le serveur ou le relais** (trunks montants) bloque toute attribution : les offres arrivent par un port non fiable.
>   - Avec DHCP snooping, le switch insère l'option 82 et met la *giaddr* à 0 : un relais ou serveur Cisco **rejette** ces requêtes sauf `no ip dhcp snooping information option` (ou `ip dhcp relay information trust-all` sur le relais).
>   - DAI s'appuie sur la table de snooping : les hôtes en adresse **statique** sont rejetés tant qu'un `arp access-list` ne les autorise pas.
>   - `switchport port-security` ne fait rien sans `switchport mode access` explicite (pas de `dynamic auto`) ; et une violation `shutdown` passe le port en err-disabled : surveille `show port-security interface`.
>   - `sticky` apprend les adresses dans la *running-config* : sans `write memory`, tout est perdu au redémarrage.
>   - Storm-control en pourcentage sur un port 1 Gb/s : `1.00` = 10 Mb/s de broadcast, largement au-dessus du légitime, mais une valeur trop basse coupe les mises à jour ARP d'un gros VLAN.
> - **IPv6** ([fiche](../../docs/fiches/ipv6.md))
>   - `ipv6 unicast-routing` : sans lui, pas de RA envoyés, pas de routage, pas d'OSPFv3. Première chose à vérifier.
>   - SLAAC n'a lieu que si le drapeau **A** du préfixe est à 1 et le préfixe est un /64 : un /120 sur l'interface ne sera jamais autoconfiguré.
>   - Drapeaux M et O (`ipv6 nd managed-config-flag`, `other-config-flag`) : sans O, les hôtes SLAAC n'interrogent pas le DHCPv6 et n'ont pas de DNS.
>   - Une adresse IPv6 statique sur un hôte ou un routeur a besoin d'une route par défaut vers l'adresse **lien-local** du routeur, avec l'interface : `ipv6 route ::/0 e0/0 fe80::1`.
> - **Services IP (DHCP, DNS, NTP)** ([fiche](../../docs/fiches/services-ip.md))
>   - Sans `ip helper-address` sur l'interface **côté clients**, le broadcast DHCP ne traverse pas le routeur ; et le serveur doit avoir une route de retour vers le sous-réseau des clients (l'adresse source du relais est l'interface du routeur).
>   - `ip helper-address` relaie aussi TFTP, DNS, NetBIOS, TACACS, etc. (8 ports UDP) : `no ip forward-protocol udp …` pour limiter.
>   - Le pool DHCP du routeur est choisi par le **sous-réseau de l'interface réceptrice** (ou du relais) : un pool dont le `network` ne correspond à aucune interface ne sert jamais.
>   - NTP met plusieurs minutes à se synchroniser (`show ntp associations` : `*` devant le pair) ; `ntp master` sans source externe est une horloge locale, utile en lab, à stratum 8 par défaut.
<!-- labgen:pieges:end -->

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
| `show storm-control` (SW1) | Seuil `1.00%` sur `Et1/0` à `Et1/3`, état `Forwarding` |
| `show ipv6 nd raguard` (SW1) | Politique `POSTES` (rôle `host`) sur les quatre ports d'accès |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip dhcp snooping` → Snooping actif sur le VLAN 10, `Ethernet0/0` en `yes` (trusted), limite de 10 pps sur les ports d'accès
> - [ ] `show ip dhcp snooping binding` → Quatre baux (PC1 à PC4) avec leur adresse MAC, leur adresse IP et leur port
> - [ ] `show ip dhcp snooping statistics` → Des paquets refusés (offres de PIRATE sur un port non fiable)
> - [ ] `show ip arp inspection vlan 10` → Inspection active, des paquets refusés sur `Et1/2`
> - [ ] `show port-security` → `e1/0` à `e1/2` : 1 adresse maximum ; `e1/3` : 2 maximum, action `Restrict`
> - [ ] `show port-security interface e1/3` → `Secure-up`, 2 adresses *sticky*
> - [ ] `show errdisable recovery` → `psecure-violation` activé, intervalle de 60 s
> - [ ] Depuis chaque PC : `ping 10.255.0.1` → Succès
> - [ ] `show storm-control` (SW1) → Seuil `1.00%` sur `Et1/0` à `Et1/3`, état `Forwarding`
> - [ ] `show ipv6 nd raguard` (SW1) → Politique `POSTES` (rôle `host`) sur les quatre ports d'accès
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Serveur DHCP pirate · DHCP snooping (ports de confiance, table des baux, limitation de débit, option 82) · usurpation ARP · Dynamic ARP Inspection · port-security (maximum, *sticky*, modes de violation) · err-disabled et récupération automatique · storm-control (seuil, action) · RA Guard IPv6.
<!-- labgen:bilan:end -->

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
