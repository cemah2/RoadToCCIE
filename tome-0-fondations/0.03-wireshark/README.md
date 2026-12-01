# Lab 0.03 · Analyser le trafic avec Wireshark

| | |
|---|---|
| **Niveau** | ★☆☆☆☆ |
| **Durée estimée** | 1 h 30 |
| **Blueprint** | CCNA v2.0 : 2.4 (dépannage avec ping, traceroute et capture de paquets) |
| **Prérequis** | Labs 0.01 et 0.02 |
| **Technologies** | Capture dans EVE-NG, filtres d'affichage Wireshark, Ethernet, ARP, IPv4, ICMP, TTL, traceroute, poignée de main TCP, telnet en clair, CDP, Spanning Tree |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Capture dans EVE-NG · filtres d'affichage Wireshark · Ethernet · ARP · IPv4 · ICMP · TTL · traceroute · poignée de main TCP · telnet en clair · CDP · Spanning Tree
> - **Points du blueprint** : CCNA v2.0 : 2.4 (dépannage avec ping, traceroute et capture de paquets)
> - **Avant de commencer** : Labs 0.01 et 0.02
> - **Au programme** : 7 tâches, 5 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 15 min · P2 ≈ 25 min · P3 ≈ 15 min · P4 ≈ 15 min · P5 ≈ 25 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [Spanning Tree](../../docs/fiches/spanning-tree.md) · [Supervision et gestion](../../docs/fiches/services-ip.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Quand deux équipements « ne se parlent pas », la capture de paquets tranche le débat : soit le paquet est sur le fil, soit il n'y est pas. Ce lab t'apprend à capturer dans EVE-NG et à lire les protocoles de base. C'est l'occasion de voir de tes propres yeux ce que tu as appris en théorie : la réécriture des adresses MAC à chaque saut, le TTL qui décroît, la diffusion ARP… et le mot de passe telnet qui circule en clair.

## Objectifs

- Lancer une capture sur un lien EVE-NG et l'ouvrir dans Wireshark.
- Écrire des filtres d'affichage efficaces.
- Disséquer une trame Ethernet, un échange ARP, un ping et un traceroute.
- Vérifier ce qui change à chaque saut (adresses MAC, TTL) et ce qui ne change pas (adresses IP).
- Observer la poignée de main TCP et la faiblesse de telnet.
- Reconnaître les trames de contrôle CDP et Spanning Tree.

## Topologie

![Topologie du lab 0.03](topology.svg)

<!-- labgen:resources:start -->
**4 nœuds** : 1 × PC virtuel (VPCS), 1 × Switch IOL-L2-XE 17.15, 2 × Routeur IOL-XE 17.15  
**RAM estimée** : ~1.8 Go · Fichier EVE : [`eve/Lab-0-03-Wireshark.zip`](eve/Lab-0-03-Wireshark.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **PC1** | eth0 | - | SW1 e1/0 |
| **SW1** | Ethernet0/0 | - | R1 e0/0 |
| **SW1** | Ethernet1/0 | - | PC1 eth0 |
| **R1** | Ethernet0/0 | `192.168.1.254/24` | SW1 e0/0 |
| **R1** | Ethernet0/1 | `10.1.2.1/24` | R2 e0/1 |
| **R2** | Ethernet0/1 | `10.1.2.2/24` | R1 e0/1 |
| **R2** | Loopback0 | `10.255.0.2/32` | Destination des tests |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-0-03-Wireshark.zip` et démarre tous les nœuds. Tout est déjà configuré : ce lab est un lab d'observation.
2. **Lancer une capture dans EVE-NG Pro** : clic droit sur un nœud, **Capture**, puis choix de l'interface. Deux modes existent :
   - **HTML5** : Wireshark s'ouvre dans un onglet du navigateur (conteneur `eve-wireshark`, installé avec `eve-ng-dockers`) ;
   - **natif** : avec le pack d'intégration client EVE-NG installé sur ton poste, la capture s'ouvre dans ton Wireshark local.

## Tâches

### Partie 1 : ARP et trame Ethernet

**Tâche 1.** Lance une capture sur **C2** (R1 e0/0). Sur R1, vide le cache ARP (`clear arp-cache`). Depuis PC1, pingue `192.168.1.254`. Filtre `arp` et réponds. Si aucune requête de PC1 n'apparaît, c'est qu'il connaissait déjà l'adresse MAC de R1 (commande `arp` sur PC1) : attends deux minutes que son cache expire, puis recommence.
1. Quelle est l'adresse MAC de destination de la requête ARP ? Pourquoi ?
2. Quelle est la valeur du champ *EtherType* d'une trame ARP ? Et d'une trame IPv4 ?
3. La réponse ARP est-elle diffusée ou envoyée en unicast ?

### Partie 2 : ce qui change à chaque saut

**Tâche 2.** Capture **en même temps** sur C2 et C3. Depuis PC1, pingue `10.255.0.2`. Pour un même paquet *echo request*, compare entre C2 et C3 :
- les adresses MAC source et destination ;
- les adresses IP source et destination ;
- le TTL.

Explique ce que tu observes.

**Tâche 3.** Depuis PC1, lance `trace 10.255.0.2 -P 1` (traceroute en ICMP). Sur C2, filtre `icmp` :
1. Quel est le TTL du tout premier paquet envoyé par PC1 ?
2. Qui répond, avec quel type de message ICMP (type et code) ?
3. Comment traceroute découvre-t-il chaque routeur du chemin ?

### Partie 3 : TCP et telnet

**Tâche 4.** Capture sur C3. Depuis R1, ouvre une session telnet vers R2 (`telnet 10.1.2.2`), connecte-toi avec le mot de passe `Telnet!Lab`, tape `show clock`, puis `exit`.
1. Filtre `tcp.flags.syn == 1` : décris les trois paquets de l'ouverture de session (drapeaux, numéros de séquence relatifs).
2. Sur un paquet de la session, fais **Follow › TCP Stream**. Que vois-tu ?
3. Quel port de destination utilise telnet ?

### Partie 4 : trames de contrôle

**Tâche 5.** Reste quelques minutes en capture sur C2 sans générer de trafic. Filtre `cdp or stp` :
1. Quelles adresses MAC de destination utilisent CDP et STP ? Le port e0/0 de SW1 est un port d'accès : pourquoi n'y vois-tu pas de BPDU PVST+ propriétaires (`01:00:0c:cc:cc:cd`) ?
2. Quelle est la fréquence d'émission de CDP ? Et des BPDU ?
3. Quelles informations sur SW1 trouves-tu dans une trame CDP ?

### Partie 5 : boîte à outils

**Tâche 6.** Écris les filtres d'affichage qui n'affichent que :
1. le trafic de ou vers PC1, par son adresse IP ;
2. tout sauf ARP, CDP et STP ;
3. les réponses ICMP *echo reply* ;
4. les trames de plus de 100 octets.

Utilise ensuite **Statistics › Protocol Hierarchy** et **Statistics › Conversations** sur ta capture.

**Tâche 7.** Enregistre une capture au format `pcapng` sur ton poste.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Linux, Wireshark et virtualisation** ([fiche](../../docs/fiches/outils.md))
>   - Dans EVE-NG, un nœud redémarré **perd** sa configuration si tu n'as pas fait `write memory` (startup-config) ; et *Export CFG* ne capture que la startup : les deux étapes sont nécessaires.
>   - Un filtre d'affichage Wireshark (`ip.addr==`) n'est pas un filtre de capture (`host`) : le premier masque, le second ne capture pas ; en dépannage de volume, capture tout puis filtre.
>   - `ip addr add` et `ip route add` sous Linux ne survivent pas au redémarrage ; passe par Netplan/NetworkManager/`/etc/network/interfaces` dès que c'est définitif.
>   - Un conteneur Docker en réseau `bridge` est derrière un NAT : il sort mais n'est joignable qu'avec `-p` ; en `host`, il partage la pile réseau de la VM (et ses ports).
>   - bind9 : un enregistrement modifié sans incrémenter le **serial** de la zone n'est jamais transféré aux secondaires ; et `named-checkzone` avant `rndc reload`.
> - **Spanning Tree** ([fiche](../../docs/fiches/spanning-tree.md))
>   - `spanning-tree portfast` sur un port vers un autre switch crée une boucle temporaire ; associe toujours PortFast à BPDU Guard (`spanning-tree portfast bpduguard default`).
>   - Un port mis en `err-disabled` par BPDU Guard ne revient pas seul : `shutdown` / `no shutdown` ou `errdisable recovery cause bpduguard`.
>   - La priorité de pont se règle par multiples de 4096 ; `spanning-tree vlan 10 root primary` recalcule la priorité **à l'instant t** et ne protège pas contre un futur switch de priorité plus basse : préfère Root Guard sur les ports vers l'accès.
>   - En MST, région = nom + révision + **table VLAN→instance** identiques ; une seule différence (même un VLAN non utilisé) crée deux régions. Vérifie `show spanning-tree mst configuration` et son *digest*.
> - **Supervision et gestion** ([fiche](../../docs/fiches/services-ip.md))
>   - SNMPv3 : `snmp-server group … v3 priv` **puis** `snmp-server user … v3 auth sha … priv aes 128 …` ; l'utilisateur n'apparaît pas dans la *running-config* (c'est normal), vérifie avec `show snmp user`.
>   - `snmp-server community public RO` sans ACL = lecture de toute la configuration depuis n'importe où ; et SNMPv2c ne chiffre rien.
>   - Avec une VRF de gestion, chaque service doit la connaître : `logging host … vrf MGMT`, `ntp server … vrf MGMT` (ou `ntp source`), `snmp-server host … vrf MGMT`, `ip tftp source-interface`, `ip ssh source-interface`.
>   - SPAN : une session a une seule destination ; le port de destination ne transmet plus de trafic normal ; et RSPAN exige un VLAN `remote-span` sur **tous** les switches traversés.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

Ce lab n'a pas de configuration à produire. Les réponses sont dans la [solution](SOLUTION.md). Tu as réussi si tu sais, sans aide, lancer une capture sur n'importe quel lien et retrouver un paquet précis grâce à un filtre.

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] Chaque tâche vérifiée avec les commandes `show` indiquées dans l'énoncé
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 5 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Capture dans EVE-NG · filtres d'affichage Wireshark · Ethernet · ARP · IPv4 · ICMP · TTL · traceroute · poignée de main TCP · telnet en clair · CDP · Spanning Tree.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Filtres de capture et filtres d'affichage</summary>

Le **filtre de capture** (syntaxe BPF : `host 10.1.2.2`, `port 23`) limite ce qui est enregistré. Le **filtre d'affichage** (syntaxe Wireshark : `ip.addr == 10.1.2.2`, `tcp.port == 23`) masque des paquets déjà capturés. Dans ce lab, on n'utilise que des filtres d'affichage.
</details>

<details>
<summary>Tâche 3 : traceroute en UDP ou en ICMP</summary>

Par défaut, VPCS (comme Linux) envoie des sondes **UDP**. Windows (`tracert`) envoie de l'ICMP. L'option `-P 1` de VPCS force l'ICMP. Le principe (TTL croissant) est identique.
</details>

## Pour aller plus loin

- Capture sur C1 pendant que PC1 obtient une adresse par DHCP (lab 1.07) et repère les quatre messages DORA.
- Capture un trunk 802.1Q (lab 1.01) et repère l'étiquette VLAN.
- Compare une session telnet et une session SSH (lab 0.02) : que peut-on encore déduire d'une session chiffrée ?

## Questions d'entretien

1. Que contient un en-tête Ethernet II ?
2. Pourquoi les adresses MAC changent-elles à chaque saut, et pas les adresses IP ?
3. Comment fonctionne traceroute ?
4. Décrivez la poignée de main TCP.
5. Quelle est la différence entre un filtre de capture et un filtre d'affichage ?

## Solution

[SOLUTION.md](SOLUTION.md)
