# Lab 2.40 · Automatisation embarquée : EEM, Guest Shell et télémétrie

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 3 h 30 |
| **Blueprint** | ENCOR v1.2 6.6 (applets EEM pour automatiser la configuration, le dépannage ou la collecte) ; télémétrie pilotée par les modèles (base du lab 3.24) |
| **Prérequis** | Lab 2.11 (IP SLA et suivi d'objets), lab 2.38 (YANG) |
| **Technologies** | EEM (événements `syslog`, `timer cron`, `cli` avec `sync`, `track`, `none` ; actions `cli`, `syslog`, `puts`, `set`), variables `$_cli_result` et `$_exit_status`, IOx et Guest Shell (VirtualPortGroup, `app-hosting`), module Python `cli`, télémétrie pilotée par les modèles (abonnement `yang-push` périodique, gRPC en *dial-out*, encodage `kvgpb`), Telegraf |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : EEM (événements `syslog`, `timer cron`, `cli` avec `sync`, `track`, `none` ; actions `cli`, `syslog`, `puts`, `set`) · variables `$_cli_result` et `$_exit_status` · IOx et Guest Shell (VirtualPortGroup, `app-hosting`) · module Python `cli` · télémétrie pilotée par les modèles (abonnement `yang-push` périodique, gRPC en *dial-out*, encodage `kvgpb`) · Telegraf
> - **Points du blueprint** : ENCOR v1.2 6.6 (applets EEM pour automatiser la configuration, le dépannage ou la collecte) ; télémétrie pilotée par les modèles (base du lab 3.24)
> - **Avant de commencer** : Lab 2.11 (IP SLA et suivi d'objets), lab 2.38 (YANG)
> - **Au programme** : 11 tâches, 7 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 15 · P2 ≈ 20 min · P3 ≈ 55 min · P4 ≈ 55 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Les scripts des labs 2.37 à 2.39 tournent **hors** des équipements : ils ne voient rien entre deux passages, et ne réagissent pas quand personne ne les lance. Les routeurs IOS-XE peuvent aussi agir **par eux-mêmes** :

- **EEM** (*Embedded Event Manager*) déclenche des actions sur un événement : un message de journal, une heure, une commande tapée, un objet suivi qui change d'état ;
- le **Guest Shell** est un conteneur Linux dans le routeur, avec Python, qui peut lire et configurer IOS-XE ;
- la **télémétrie** pousse en continu les données opérationnelles vers un collecteur, au lieu d'attendre qu'on les interroge.

## Objectifs

- Écrire des applets EEM pour la collecte, la sauvegarde, la protection et la supervision.
- Exécuter un script Python dans le routeur, et l'appeler depuis EEM.
- Configurer un abonnement de télémétrie et le recevoir dans Telegraf.
- Comparer la supervision par interrogation (SNMP) et la télémétrie poussée.

## Topologie

![Topologie du lab 2.40](topology.svg)

<!-- labgen:resources:start -->
**3 nœuds** : 1 × Linux Lubuntu 20.04 (bureau), 1 × Catalyst 8000V 17.9.4a, 1 × Routeur IOL-XE 17.15  
**RAM estimée** : ~6.1 Go · Fichier EVE : [`eve/Lab-2-40-EEM-Telemetrie.zip`](eve/Lab-2-40-EEM-Telemetrie.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **LNX1** | e0 | `10.0.99.20/24` | R1 Gi1 |
| **LNX1** | e1 | - | INTERNET (réseau) |
| **R1** | GigabitEthernet1 | `10.0.99.1/24` | LNX1 e0 |
| **R1** | GigabitEthernet2 | `10.0.12.1/30` | R2 e0/0 |
| **R1** | Loopback0 | `10.255.0.1/32` | Router-ID |
| **R1** | VirtualPortGroup0 | `192.168.35.1/24` | Réseau du Guest Shell |
| **R2** | Ethernet0/0 | `10.0.12.2/30` | R1 Gi2 |
| **R2** | Loopback0 | `10.255.0.2/32` | Router-ID |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-2-40-EEM-Telemetrie.zip` et démarre tous les nœuds (R1 est un Catalyst 8000V).
2. Prépare LNX1 avec le script [`preparation-lnx1.sh`](configs/solution/LNX1/preparation-lnx1.sh) : réseau et Telegraf. Copie aussi [`telegraf-lab.conf`](configs/solution/LNX1/telegraf-lab.conf) et [`rapport.py`](configs/solution/LNX1/rapport.py) sur LNX1.
3. R1 et R2 sont voisins OSPF ; LNX1 joint R1 en `10.0.99.1`.

## Tâches

### Partie 1 : EEM sur R1

**Tâche 1.** Écris l'applet `DIAG-LIEN-R2` : quand le protocole de ligne de `GigabitEthernet2` passe à *down*, enregistrer dans `bootflash:diag-gi2.txt` l'état de l'interface, les voisins OSPF et les messages récents de l'interface, et envoyer deux messages Syslog (début et fin). Teste en éteignant `Ethernet0/0` de R2 **et** en vérifiant que le lien tombe bien côté R1 (sinon, éteins `GigabitEthernet2` de R1). Lis le fichier.

**Tâche 2.** Écris l'applet `SAUVEGARDE-NUIT` : chaque jour à 2 h, copie de la configuration dans `bootflash:sauvegarde-nuit.cfg`. Pourquoi faut-il `file prompt quiet` ? Teste-la sans attendre 2 h.

**Tâche 3.** Écris l'applet `GARDE-FOU-OSPF`, qui bloque toute commande `clear ip ospf … process` avec un message à l'opérateur et une trace Syslog. Teste. Comment l'administrateur peut-il la contourner en cas de vrai besoin ?

**Tâche 4.** *(Papier)* Que fait `sync yes` ? Et `sync no` ? Pourquoi `action 2.0 cli command "enable"` en tête des applets qui tapent des commandes ?

### Partie 2 : EEM sur IOL (R2)

**Tâche 5.** Sur R2, crée une sonde IP SLA vers la Loopback0 de R1 (toutes les 5 s), un objet suivi avec un délai de 10 s, et deux applets : `R1-INJOIGNABLE` (message d'erreur et route vers R1 dans le message) et `R1-REVENU`. Teste en éteignant la Loopback0 de R1.

### Partie 3 : Guest Shell

**Tâche 6.** Sur R1, active IOx, crée `VirtualPortGroup0` (`192.168.35.1/24`) et l'application `guestshell` avec l'adresse `192.168.35.2`, puis `guestshell enable`. Entre dans le conteneur (`guestshell`) : quel système, quelle version de Python ?

**Tâche 7.** Dans le Guest Shell, crée `/bootflash/guest-share/rapport.py` ([modèle](configs/solution/LNX1/rapport.py)) : nombre d'interfaces actives et de voisins OSPF, avec une alerte s'il n'y en a aucun. Exécute-le depuis IOS : `guestshell run python3 /bootflash/guest-share/rapport.py`.

**Tâche 8.** Crée l'applet `RAPPORT` (événement `none`) qui lance ce script et affiche le résultat : `event manager run RAPPORT`. Quel intérêt par rapport à un script sur LNX1 ?

### Partie 4 : télémétrie

**Tâche 9.** Sur LNX1, lance Telegraf avec `telegraf --config telegraf-lab.conf`. Sur R1, crée l'abonnement 101 : utilisation CPU sur 5 s, toutes les 10 s, en gRPC vers LNX1 port 57000. Vérifie `show telemetry ietf subscription 101 receiver` et les lignes reçues par Telegraf.

**Tâche 10.** Ajoute l'abonnement 102 : les compteurs de `GigabitEthernet2`, toutes les 30 s. Lance un *ping* continu de R2 vers R1 et observe l'évolution des compteurs.

**Tâche 11.** *(Papier)* Compare SNMP (interrogation) et la télémétrie (*dial-in* et *dial-out*, périodique et sur changement). Pourquoi la télémétrie convient-elle mieux à la détection fine (micro-pics, pertes) ? Que manque-t-il ici pour un vrai tableau de bord (lab 3.24) ?

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show event manager policy registered` (R1) | Les quatre applets |
| `more bootflash:diag-gi2.txt` (R1), après la panne | État de `GigabitEthernet2`, voisins OSPF, journaux |
| `clear ip ospf process` (R1) | Message de refus, commande non exécutée |
| `show track 10` (R2), Loopback0 de R1 éteinte | `Reachability is Down` ; message `EEM : R1 (10.255.0.1) injoignable` |
| `event manager run RAPPORT` (R1) | Interfaces actives et voisins OSPF |
| `show telemetry ietf subscription 101 receiver` (R1) | État `Connected` |
| Sortie de Telegraf | Lignes `Cisco-IOS-XE-process-cpu-oper:cpu-usage/...` toutes les 10 s |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show event manager policy registered` (R1) → Les quatre applets
> - [ ] `more bootflash:diag-gi2.txt` (R1), après la panne → État de `GigabitEthernet2`, voisins OSPF, journaux
> - [ ] `clear ip ospf process` (R1) → Message de refus, commande non exécutée
> - [ ] `show track 10` (R2), Loopback0 de R1 éteinte → `Reachability is Down` ; message `EEM : R1 (10.255.0.1) injoignable`
> - [ ] `event manager run RAPPORT` (R1) → Interfaces actives et voisins OSPF
> - [ ] `show telemetry ietf subscription 101 receiver` (R1) → État `Connected`
> - [ ] Sortie de Telegraf → Lignes `Cisco-IOS-XE-process-cpu-oper:cpu-usage/...` toutes les 10 s
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : EEM (événements `syslog`, `timer cron`, `cli` avec `sync`, `track`, `none` ; actions `cli`, `syslog`, `puts`, `set`) · variables `$_cli_result` et `$_exit_status` · IOx et Guest Shell (VirtualPortGroup, `app-hosting`) · module Python `cli` · télémétrie pilotée par les modèles (abonnement `yang-push` périodique, gRPC en *dial-out*, encodage `kvgpb`) · Telegraf.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : choisir le bon motif</summary>

Le motif d'`event syslog pattern` est une expression régulière appliquée au texte du message. Copie-le depuis un vrai message (`show logging`), sans l'horodatage.
</details>

<details>
<summary>Tâche 9 : rien n'arrive</summary>

Vérifie l'adresse source de l'abonnement (elle doit être joignable par le collecteur), que Telegraf écoute (`ss -tlnp | grep 57000`), et le chemin XPath (`show telemetry ietf subscription 101 detail` affiche l'état de validité du filtre).
</details>

## Pour aller plus loin

- Écris une applet Tcl, ou une politique EEM en Python (`event manager policy`), pour des traitements plus riches.
- Ajoute un abonnement sur changement (`update-policy on-change`) pour l'état des voisins OSPF.
- Stocke la télémétrie dans InfluxDB et affiche-la dans Grafana (lab 3.24).

## Questions d'entretien

1. Qu'est-ce qu'EEM ? Cite trois types d'événements et trois types d'actions.
2. Comment bloquer une commande avec EEM ?
3. Qu'est-ce que le Guest Shell ? Que peut faire un script qui y tourne ?
4. Différence entre télémétrie *dial-in* et *dial-out* ?
5. Pourquoi la télémétrie remplace-t-elle progressivement SNMP ?
6. Quels risques avec l'automatisation embarquée (boucles, charge, traçabilité) ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [R1](configs/solution/R1.cfg) et [R2](configs/solution/R2.cfg).
