# Lab 2.26 · Observer le trafic : SPAN, RSPAN, ERSPAN, Flexible NetFlow et debug conditionnel

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 3 h 30 |
| **Blueprint** | ENCOR v1.2 4.1 (debug conditionnel), 4.2 (Flexible NetFlow), 4.3 (SPAN, RSPAN, ERSPAN) |
| **Prérequis** | Lab 1.16 (supervision), lab 0.04 (Linux) |
| **Technologies** | SPAN local, RSPAN (`remote-span`), ERSPAN (GRE), Flexible NetFlow (*record*, *exporter*, *monitor*), NetFlow v9, `tcpdump`, `tshark`, `nfcapd` et `nfdump`, `debug ip packet` avec ACL, *packet trace* IOS-XE (`debug platform condition`) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : SPAN local · RSPAN (`remote-span`) · ERSPAN (GRE) · Flexible NetFlow (*record*, *exporter*, *monitor*) · NetFlow v9 · `tcpdump` · `tshark` · `nfcapd` et `nfdump` · `debug ip packet` avec ACL · *packet trace* IOS-XE (`debug platform condition`)
> - **Points du blueprint** : ENCOR v1.2 4.1 (debug conditionnel), 4.2 (Flexible NetFlow), 4.3 (SPAN, RSPAN, ERSPAN)
> - **Avant de commencer** : Lab 1.16 (supervision), lab 0.04 (Linux)
> - **Au programme** : 14 tâches, 8 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 45 min · P2 ≈ 30 min · P3 ≈ 30 min · P4 ≈ 1 h 00 · P5 ≈ 45 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

L'équipe réseau de NetCorp n'a aucune visibilité sur le trafic : impossible de dire qui consomme la bande passante, ni de capturer une conversation pour l'analyser. Tu installes un poste d'analyse (LNX1) et tu mets en place les trois façons de lui amener du trafic : la copie de ports (SPAN, RSPAN, ERSPAN) pour voir les paquets, et NetFlow pour voir les flux. Pour finir, un ticket : les postes ne résolvent plus les noms.

## Objectifs

- Copier le trafic d'un port vers un analyseur : sur le même switch, à travers des switchs, à travers un réseau routé.
- Collecter et lire des flux avec Flexible NetFlow, sur le routeur et sur un collecteur.
- Dépanner avec un debug ciblé, et savoir pourquoi `debug ip packet` ne voit pas le trafic en transit sur IOS-XE.

## Topologie

![Topologie du lab 2.26](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 1 × Routeur opérateur (IOL-XE), 1 × Catalyst 8000V 17.9.4a, 1 × Linux Lubuntu 20.04 (bureau), 2 × Switch IOL-L2-XE 17.15, 2 × PC virtuel (VPCS)  
**RAM estimée** : ~7.2 Go · Fichier EVE : [`eve/Lab-2-26-SPAN-NetFlow.zip`](eve/Lab-2-26-SPAN-NetFlow.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **ISP** | Ethernet0/0 | `203.0.113.1/30` | R1 Gi2 |
| **ISP** | Loopback0 | `8.8.8.8/32` | Serveur public (DNS, web) |
| **R1** | GigabitEthernet1 | - | SW1 e0/0 |
| **R1** | GigabitEthernet1.10 | `10.1.10.254/24` | Passerelle VLAN 10 |
| **R1** | GigabitEthernet2 | `203.0.113.2/30` | ISP e0/0 |
| **R1** | GigabitEthernet3 | `10.0.100.254/24` | LNX1 e2 |
| **LNX1** | e0 | - | SW2 e0/3 |
| **LNX1** | e1 | - | INTERNET (réseau) |
| **LNX1** | e2 | `10.0.100.20/24` | R1 Gi3 |
| **SW1** | Ethernet0/0 | - | R1 Gi1 |
| **SW1** | Ethernet0/1 | - | PC1 eth0 |
| **SW1** | Ethernet0/2 | - | SW2 e0/2 |
| **SW2** | Ethernet0/1 | - | PC2 eth0 |
| **SW2** | Ethernet0/2 | - | SW1 e0/2 |
| **SW2** | Ethernet0/3 | - | LNX1 e0 |
| **PC1** | eth0 | - | SW1 e0/1 |
| **PC2** | eth0 | - | SW2 e0/1 |
<!-- labgen:addressing:end -->

| Interface de LNX1 | Rôle |
|---|---|
| `ens3` (e0) | Port d'analyse, **sans adresse** : reçoit les copies SPAN et RSPAN |
| `ens4` (e1) | Accès Internet (DHCP), pour installer les outils |
| `ens5` (e2) | Réseau de supervision `10.0.100.20/24` : reçoit NetFlow et ERSPAN |

## Mise en place

1. Importe `eve/Lab-2-26-SPAN-NetFlow.zip` et démarre tous les nœuds. R1 est un Catalyst 8000V : compte cinq minutes de démarrage.
2. Prépare LNX1 avec le script [`preparation-lnx1.sh`](configs/solution/LNX1/preparation-lnx1.sh) : il configure les trois interfaces et installe `tcpdump`, `tshark`, Wireshark et `nfdump`. Vérifie le nom des interfaces avec `ip -br link` : si elles ne s'appellent pas `ens3`, `ens4` et `ens5`, adapte le script.
3. Vérifie que PC1 et PC2 joignent `8.8.8.8` et que LNX1 joint `10.0.100.254`.

## Règles

- Les sessions de copie utilisent : session 1 sur SW1, sessions 1 puis 2 sur SW2, session 1 sur R1. Le VLAN RSPAN est le **999**.
- Le collecteur NetFlow est LNX1, en UDP **2055**, NetFlow v9, avec R1 comme source `GigabitEthernet3`.
- Pas de `debug` sans filtre sur R1 : on le considère comme un routeur de production.

## Tâches

### Partie 1 : SPAN local

**Tâche 1.** Sur LNX1, lance `sudo tcpdump -ni ens3`. Depuis PC2, pingue `8.8.8.8`. Que vois-tu ? Pourquoi ?

**Tâche 2.** Sur SW2, copie le trafic du port de PC2 (dans les deux sens) vers le port de LNX1. Recommence la capture. Vérifie la session avec `show monitor session 1`. Que devient le port `Ethernet0/3` ?

**Tâche 3.** *(Papier)* Pourquoi une session SPAN peut-elle perdre des paquets ? Pourquoi peut-elle en dupliquer si on copie plusieurs ports d'un même VLAN ?

### Partie 2 : RSPAN

**Tâche 4.** Il faut maintenant analyser PC1, branché sur SW1, depuis LNX1, branché sur SW2. Crée le VLAN RSPAN sur les deux switchs, laisse-le passer sur le trunk, puis crée les sessions : source le port de PC1 sur SW1, destination le port de LNX1 sur SW2. Vérifie avec un *ping* de PC1.

**Tâche 5.** *(Papier)* Que change la commande `remote-span` dans le VLAN ? Pourquoi ne faut-il aucun port d'utilisateur dans ce VLAN ? RSPAN traverse-t-il un routeur ?

### Partie 3 : ERSPAN

**Tâche 6.** Sur R1, crée une session ERSPAN qui copie l'interface Internet (`GigabitEthernet2`, deux sens) vers LNX1 (`10.0.100.20`), avec l'identifiant 10 et l'adresse d'origine `10.0.100.254`. Depuis PC1, pingue `8.8.8.8`, et capture sur `ens5` : `sudo tcpdump -ni ens5 proto gre`, puis `sudo tshark -i ens5 -f "proto gre" -c 6 -V | less`. Qu'y a-t-il dans chaque paquet capturé ?

**Tâche 7.** *(Papier)* Quel est le surcoût d'ERSPAN par paquet ? Quels risques pour le réseau qui le transporte ? Comment limiter ce qui est copié ?

### Partie 4 : Flexible NetFlow

**Tâche 8.** Sur R1, crée :

- un *record* `NETCORP-ENREG` qui identifie un flux par ToS, protocole, adresses, ports et interface d'entrée, et collecte l'interface de sortie, les octets, les paquets et les horodatages ;
- un *exporter* `EXPORT-LNX1` (règles ci-dessus) ;
- un *monitor* `NETCORP-MONITEUR` (expiration active 60 s, inactive 15 s).

Applique le *monitor* en entrée sur `GigabitEthernet1.10` et `GigabitEthernet2`.

**Tâche 9.** Génère du trafic varié : depuis PC1, `ping 8.8.8.8` puis `ping 8.8.8.8 -P 6 -p 80` (TCP vers le port 80) ; depuis PC2, `ping 8.8.8.8 -P 17 -p 5000` (UDP). Lis `show flow monitor NETCORP-MONITEUR cache format table`. Pourquoi le port de destination des flux ICMP vaut-il 2048 ou 0 ? Pourquoi appliquer le *monitor* seulement en entrée ?

**Tâche 10.** Vérifie l'export avec `show flow exporter EXPORT-LNX1 statistics`. Sur LNX1, décode les exports : `sudo tshark -i ens5 -f "udp port 2055" -d udp.port==2055,cflow -V | less`. Pourquoi les premiers paquets ne sont-ils pas décodables tant que le *template* n'est pas arrivé ?

**Tâche 11.** Sur LNX1, lance un vrai collecteur : `mkdir -p ~/netflow && nfcapd -w -D -l ~/netflow -p 2055`. Après cinq minutes de trafic, affiche les flux (`nfdump -R ~/netflow -o long`) et les plus gros consommateurs (`nfdump -R ~/netflow -s ip/bytes -n 5`). Fais de même sur R1 avec `show flow monitor NETCORP-MONITEUR cache sort highest counter bytes long top 5`.

### Partie 5 : le ticket et le debug conditionnel

> **Ticket** : « Depuis ce matin, les postes ne résolvent plus les noms : `ping www.exemple.net` échoue sur PC1, alors que `ping 8.8.8.8` fonctionne. »

**Tâche 12.** Sur R1, crée l'ACL `101` qui ne reconnaît que les requêtes DNS de PC1, active `debug ip packet 101 detail`, et reproduis le problème. Que vois-tu ? Pourquoi ? Désactive le debug.

**Tâche 13.** Utilise le *packet trace* d'IOS-XE : condition sur l'adresse de PC1, trace de 16 paquets, démarrage, reproduction, arrêt, puis `show platform packet-trace summary` et le détail d'un paquet. Trouve la cause, corrige-la sans rien ouvrir d'autre, et vérifie. Nettoie les conditions.

**Tâche 14.** *(Papier)* Quelles précautions prends-tu avant de lancer un `debug` sur un équipement de production ? Que fait `debug condition interface` ?

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show monitor session 1` (SW1) | Source `Et0/1`, destination `Remote VLAN 999` |
| `show monitor session 2` (SW2) | Source `Remote VLAN 999`, destination `Et0/3` |
| `sudo tcpdump -ni ens3 icmp` (LNX1), *ping* de PC1 | Requêtes et réponses de `10.1.10.11` |
| `show monitor session 1` (R1) | Type `ERSPAN Source Session`, état `Admin Enabled` |
| `sudo tcpdump -ni ens5 proto gre` (LNX1) | Paquets GRE de `10.0.100.254` contenant le trafic de `GigabitEthernet2` |
| `show flow monitor NETCORP-MONITEUR cache format table` (R1) | Flux ICMP, TCP et UDP des deux postes |
| `show flow exporter EXPORT-LNX1 statistics` (R1) | Compteur *Successfully sent* qui augmente |
| `ping www.exemple.net` (PC1), après correction | Nom résolu en `8.8.8.8`, réponses |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show monitor session 1` (SW1) → Source `Et0/1`, destination `Remote VLAN 999`
> - [ ] `show monitor session 2` (SW2) → Source `Remote VLAN 999`, destination `Et0/3`
> - [ ] `sudo tcpdump -ni ens3 icmp` (LNX1), *ping* de PC1 → Requêtes et réponses de `10.1.10.11`
> - [ ] `show monitor session 1` (R1) → Type `ERSPAN Source Session`, état `Admin Enabled`
> - [ ] `sudo tcpdump -ni ens5 proto gre` (LNX1) → Paquets GRE de `10.0.100.254` contenant le trafic de `GigabitEthernet2`
> - [ ] `show flow monitor NETCORP-MONITEUR cache format table` (R1) → Flux ICMP, TCP et UDP des deux postes
> - [ ] `show flow exporter EXPORT-LNX1 statistics` (R1) → Compteur *Successfully sent* qui augmente
> - [ ] `ping www.exemple.net` (PC1), après correction → Nom résolu en `8.8.8.8`, réponses
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : SPAN local · RSPAN (`remote-span`) · ERSPAN (GRE) · Flexible NetFlow (*record*, *exporter*, *monitor*) · NetFlow v9 · `tcpdump` · `tshark` · `nfcapd` et `nfdump` · `debug ip packet` avec ACL · *packet trace* IOS-XE (`debug platform condition`).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 4 : deux sessions sur SW2 ?</summary>

Un port ne peut être la destination que d'une seule session. Supprime la session locale de la partie 1 avant de créer la session RSPAN.
</details>

<details>
<summary>Tâche 13 : les commandes du packet trace</summary>

`debug platform condition ipv4 <préfixe> both`, `debug platform packet-trace packet <n>`, `debug platform condition start` puis `stop`, `show platform packet-trace summary`, `show platform packet-trace packet <n>`, et pour finir `clear platform condition all`.
</details>

## Pour aller plus loin

- Ajoute un *record* prédéfini (`netflow ipv4 original-input`) et compare.
- Envoie les exports NetFlow vers un collecteur graphique (ntopng, ElastiFlow) installé sur LNX1.
- Capture directement sur R1 avec Embedded Packet Capture (`monitor capture`) et exporte le fichier `.pcap`.

## Questions d'entretien

1. Différence entre SPAN, RSPAN et ERSPAN ?
2. NetFlow ou capture de paquets : quand utiliser quoi ?
3. Qu'est-ce qu'un flux pour NetFlow ? Différence entre `match` et `collect` ?
4. Pourquoi NetFlow v9 et IPFIX utilisent-ils des *templates* ?
5. Pourquoi `debug ip packet` ne montre-t-il pas tout le trafic ?
6. Comment dépanner une perte de paquets dans le plan de données d'un routeur IOS-XE ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [R1](configs/solution/R1.cfg), [SW1](configs/solution/SW1.cfg) et [SW2](configs/solution/SW2.cfg).
