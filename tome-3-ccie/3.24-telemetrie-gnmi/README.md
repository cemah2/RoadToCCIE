# Lab 3.24 · Télémétrie : gNMI, MDT, Telegraf, InfluxDB et Grafana

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h |
| **Blueprint** | ENCOR v1.2 4.1 (outils de diagnostic), 6.3 (modèles YANG) ; hors CCIE EI : automatisation (ENAUTO : télémétrie dirigée par les modèles) |
| **Prérequis** | Lab 2.38 (NETCONF, RESTCONF, YANG) |
| **Technologies** | Télémétrie dirigée par les modèles (MDT) : gNMI en abonnement (*dial-in*) et abonnements IETF poussés par l'équipement (*dial-out*, gRPC), modes `sample` et `on_change`, chemins OpenConfig et natifs IOS-XE ; `gnmic` ; pile TIG : Telegraf (`inputs.gnmi`, `inputs.cisco_telemetry_mdt`), InfluxDB 2 (Flux), Grafana (source de données et tableau provisionnés, alerte) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Télémétrie dirigée par les modèles (MDT) : gNMI en abonnement (*dial-in*) et abonnements IETF poussés par l'équipement (*dial-out*, gRPC) · modes `sample` et `on_change` · chemins OpenConfig et natifs IOS-XE ; `gnmic` ; pile TIG : Telegraf (`inputs.gnmi`, `inputs.cisco_telemetry_mdt`) · InfluxDB 2 (Flux) · Grafana (source de données et tableau provisionnés, alerte)
> - **Points du blueprint** : ENCOR v1.2 4.1 (outils de diagnostic), 6.3 (modèles YANG) ; hors CCIE EI : automatisation (ENAUTO : télémétrie dirigée par les modèles)
> - **Avant de commencer** : Lab 2.38 (NETCONF, RESTCONF, YANG)
> - **Au programme** : 9 tâches, 5 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 20 · P2 ≈ 1 h 20 · P3 ≈ 1 h 20 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Automatisation](../../docs/fiches/automatisation.md) · [Supervision et gestion](../../docs/fiches/services-ip.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

La supervision de NetCorp interroge les équipements en SNMP toutes les cinq minutes : une saturation de trente secondes passe inaperçue, et le jour où l'on interroge plus souvent, ce sont les CPU des routeurs qui souffrent. NetCorp teste la **télémétrie en flux** : les routeurs envoient eux-mêmes leurs données, à la cadence voulue ou à chaque changement, dans une base de séries temporelles affichée par Grafana.

## Objectifs

- Interroger un routeur en gNMI et comprendre les chemins et les modes d'abonnement.
- Collecter en *dial-in* (le collecteur s'abonne) et en *dial-out* (le routeur pousse).
- Stocker et afficher les données : débit, CPU, état des interfaces.
- Comparer la télémétrie et SNMP.

## Topologie

![Topologie du lab 3.24](topology.svg)

<!-- labgen:resources:start -->
**3 nœuds** : 1 × Ubuntu Server 24.04, 2 × Catalyst 8000V 17.9.4a  
**RAM estimée** : ~9.2 Go · Fichier EVE : [`eve/Lab-3-24-Telemetrie.zip`](eve/Lab-3-24-Telemetrie.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **AUTO** | e0 | `10.0.99.20/24` | R1 Gi1 |
| **AUTO** | e1 | - | INTERNET (réseau) |
| **R1** | GigabitEthernet1 | `10.0.99.1/24` | AUTO e0 |
| **R1** | GigabitEthernet2 | `10.0.12.1/30` | R2 Gi1 |
| **R1** | Loopback0 | `10.255.0.1/32` | Administration, gNMI |
| **R2** | GigabitEthernet1 | `10.0.12.2/30` | R1 Gi2 |
| **R2** | Loopback0 | `10.255.0.2/32` | Administration, gNMI |
<!-- labgen:addressing:end -->

| Service (sur AUTO) | Adresse |
|---|---|
| Telegraf, réception MDT | `10.0.99.20:57000` (gRPC) |
| InfluxDB 2 | `http://10.0.99.20:8086` : organisation `netcorp`, *bucket* `telemetrie`, jeton `jeton-telemetrie-netcorp` |
| Grafana | `http://10.0.99.20:3000` : `admin` / `NetCorp!2026` |
| gNMI sur les routeurs | Port `50052`, sans TLS (lab seulement) |

## Mise en place

1. Importe `eve/Lab-3-24-Telemetrie.zip`. Les routeurs (Catalyst 8000V) mettent quelques minutes à démarrer.
2. Sur AUTO : copie [`configs/initial/AUTO/`](configs/initial/AUTO/) et lance `preparation-auto.sh` (réseau, Docker, `gnmic`, InfluxDB, Telegraf sans entrée, Grafana avec sa source de données).

## Tâches

### Partie 1 : gNMI à la main

**Tâche 1.** Active le serveur gNMI sur R1 et R2, sans TLS, port 50052. Depuis AUTO : `gnmic -a 10.255.0.1:50052 -u admin -p 'NetCorp!2026' --insecure capabilities`. Quelles versions, quels encodages, combien de modèles ?

**Tâche 2.** `gnmic … get --path "openconfig-interfaces:interfaces/interface[name=GigabitEthernet2]/state/counters" --encoding json_ietf` : repère les compteurs. Refais la même chose avec un chemin natif IOS-XE (`Cisco-IOS-XE-interfaces-oper:interfaces/interface[name=GigabitEthernet2]/statistics`). Différences ?

**Tâche 3.** `gnmic … subscribe --path … --mode stream --stream-mode sample --sample-interval 5s`, puis en `--stream-mode on-change` sur `…/state/oper-status`, en éteignant et rallumant Gi2 de R2. Quand reçois-tu des messages dans chaque mode ?

### Partie 2 : la collecte en continu

**Tâche 4.** Complète `telegraf.conf` : une entrée `inputs.gnmi` vers les deux routeurs, un abonnement `sample` de 10 s aux compteurs d'interfaces, un abonnement `on_change` à leur état. Redémarre Telegraf et vérifie l'arrivée des données dans InfluxDB (explorateur de données, ou `influx query`).

**Tâche 5.** Sur R1 et R2, crée un abonnement IETF **poussé** par le routeur (*dial-out*, gRPC) : CPU sur 5 secondes, toutes les 10 secondes, vers `10.0.99.20:57000`. Ajoute l'entrée `inputs.cisco_telemetry_mdt` à Telegraf. Vérifie l'état de l'abonnement sur le routeur (`show telemetry ietf subscription 101 receiver`, `show telemetry connection all`).

**Tâche 6.** Différences pratiques entre *dial-in* et *dial-out* : qui ouvre la connexion, où se trouve la liste des données collectées, que se passe-t-il au redémarrage du collecteur ou du routeur ?

### Partie 3 : voir et alerter

**Tâche 7.** Dépose le tableau [`netcorp-telemetrie.json`](configs/solution/AUTO/telemetrie/grafana/tableaux/netcorp-telemetrie.json) (ou construis-le) : débit par interface, CPU, état des interfaces. Génère du trafic depuis R2 (`ping 10.0.99.20 size 1400 repeat 100000 timeout 0`) et observe le débit. Pourquoi faut-il une **dérivée** pour obtenir un débit ?

**Tâche 8.** Crée une alerte Grafana : interface opérationnellement *down* sur un routeur. Éteins Gi2 de R2 : en combien de temps l'alerte se déclenche-t-elle ? Comparé à un sondage SNMP toutes les cinq minutes ?

**Tâche 9.** *(Papier)* Avantages et inconvénients de la télémétrie face à SNMP (charge, précision, sécurité, outillage) ? Pourquoi l'encodage `kvgpb` plutôt que `json` pour de gros volumes ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Automatisation** ([fiche](../../docs/fiches/automatisation.md))
>   - RESTCONF/NETCONF exigent `ip http secure-server`, `restconf` / `netconf-yang`, un utilisateur **privilège 15** et `aaa authorization exec default local` : l'authentification seule donne un 401 ou un 403 sans détail.
>   - Un *playbook* qui réapplique une configuration n'est idempotent que s'il compare l'état : `ios_config` avec `lines` est idempotent, `ios_command` ne l'est jamais ; `changed` à chaque passage = quelque chose cloche (souvent l'ordre ou les abréviations IOS).
>   - Netmiko : `send_config_set` ne fait pas de `write memory` ; et une commande qui pose une question (`crypto key generate`, `reload`) bloque la lecture sans `expect_string`.
>   - Ne mets **jamais** un secret dans le dépôt : `ansible-vault`, variables d'environnement, `.env` ignoré par Git. Un mot de passe de lab commité sera copié un jour dans une prod.
>   - JSON n'accepte ni commentaires ni virgule finale ; YAML est sensible à l'indentation et `yes`/`no`/`on` sont des booléens (`description: yes` devient `True`) : guillemets dès qu'il y a un doute.
>   - Sur IOS XE, le modèle YANG natif (`Cisco-IOS-XE-native`) change entre versions : un script écrit pour 17.3 peut casser en 17.9 ; valide avec `yang-explorer`/`pyang` et préfère OpenConfig quand il couvre le besoin.
>   - EEM : un applet déclenché par Syslog qui génère lui-même un message Syslog correspondant boucle ; et `action … cli command` a besoin de `enable` puis `configure terminal` explicites.
> - **Supervision et gestion** ([fiche](../../docs/fiches/services-ip.md))
>   - SNMPv3 : `snmp-server group … v3 priv` **puis** `snmp-server user … v3 auth sha … priv aes 128 …` ; l'utilisateur n'apparaît pas dans la *running-config* (c'est normal), vérifie avec `show snmp user`.
>   - `snmp-server community public RO` sans ACL = lecture de toute la configuration depuis n'importe où ; et SNMPv2c ne chiffre rien.
>   - Avec une VRF de gestion, chaque service doit la connaître : `logging host … vrf MGMT`, `ntp server … vrf MGMT` (ou `ntp source`), `snmp-server host … vrf MGMT`, `ip tftp source-interface`, `ip ssh source-interface`.
>   - SPAN : une session a une seule destination ; le port de destination ne transmet plus de trafic normal ; et RSPAN exige un VLAN `remote-span` sur **tous** les switches traversés.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande ou vérification | Résultat attendu |
|---|---|
| `gnmic … capabilities` | gNMI 0.x, encodages `JSON_IETF` (et `PROTO` selon la version), plusieurs centaines de modèles |
| `show telemetry ietf subscription 101 receiver` (R1) | Récepteur `10.0.99.20:57000`, état `Connected` |
| InfluxDB, mesures | `interfaces`, `etat_interfaces` et une mesure CPU (nom du chemin natif) |
| Tableau Grafana | Débit qui monte pendant le *ping*, CPU, état des interfaces |
| Gi2 de R2 éteinte | Changement d'état reçu en quelques secondes, alerte déclenchée |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `gnmic … capabilities` → gNMI 0.x, encodages `JSON_IETF` (et `PROTO` selon la version), plusieurs centaines de modèles
> - [ ] `show telemetry ietf subscription 101 receiver` (R1) → Récepteur `10.0.99.20:57000`, état `Connected`
> - [ ] InfluxDB, mesures → `interfaces`, `etat_interfaces` et une mesure CPU (nom du chemin natif)
> - [ ] Tableau Grafana → Débit qui monte pendant le *ping*, CPU, état des interfaces
> - [ ] Gi2 de R2 éteinte → Changement d'état reçu en quelques secondes, alerte déclenchée
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Télémétrie dirigée par les modèles (MDT) : gNMI en abonnement (*dial-in*) et abonnements IETF poussés par l'équipement (*dial-out*, gRPC) · modes `sample` et `on_change` · chemins OpenConfig et natifs IOS-XE ; `gnmic` ; pile TIG : Telegraf (`inputs.gnmi`, `inputs.cisco_telemetry_mdt`) · InfluxDB 2 (Flux) · Grafana (source de données et tableau provisionnés, alerte).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 5 : le routeur doit joindre le collecteur</summary>

En *dial-out*, c'est le routeur qui se connecte : il lui faut une route vers `10.0.99.20`, une adresse source joignable en retour (`source-address`), et le port de Telegraf ouvert sur AUTO.
</details>

## Pour aller plus loin

- Active TLS sur gNMI (certificats, `gnxi secure-…`) et sur Telegraf.
- Ajoute un abonnement `on_change` aux voisins OSPF (modèle natif) et affiche leur état.
- Remplace Telegraf par `gnmic` en mode collecteur (sorties Prometheus ou InfluxDB).

## Questions d'entretien

1. Différence entre télémétrie *dial-in* et *dial-out* ?
2. Différence entre les modes `sample` et `on_change` ?
3. Qu'est-ce qu'un chemin gNMI, et que change l'origine (`openconfig`, natif) ?
4. Pourquoi la télémétrie charge-t-elle moins le routeur que SNMP à cadence égale ?
5. Comment calculer un débit à partir de compteurs ?
6. Quels encodages connais-tu, et lequel choisir ?

## Solution

[SOLUTION.md](SOLUTION.md), [`configs/solution/`](configs/solution/) (routeurs) et [`configs/solution/AUTO/telemetrie/`](configs/solution/AUTO/telemetrie/) (Telegraf, tableau).
