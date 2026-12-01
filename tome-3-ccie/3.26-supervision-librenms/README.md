# Lab 3.26 · Supervision : LibreNMS, SNMPv3, Syslog et alertes

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h |
| **Blueprint** | ENCOR v1.2 4.1 (SNMP, Syslog), 5.1.a (sécurisation de l'accès) ; CCNA 4.4 (Syslog) ; pratique d'exploitation |
| **Prérequis** | Lab 2.27 (SNMPv3 et Syslog avancés), lab 3.21 (même réseau) |
| **Technologies** | LibreNMS sous Docker (base, ordonnanceur, réception Syslog et interruptions SNMP), découverte SNMPv3 `authPriv`, `lnms` en ligne de commande, cartes LLDP, ports et OSPF, journaux centralisés par équipement, interruptions (`linkDown`, OSPF, configuration), règles d'alerte et transport par courriel (Mailpit), maintenance planifiée, comparaison avec la télémétrie du lab 3.24 |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : LibreNMS sous Docker (base, ordonnanceur, réception Syslog et interruptions SNMP) · découverte SNMPv3 `authPriv` · `lnms` en ligne de commande · cartes LLDP · ports et OSPF · journaux centralisés par équipement · interruptions (`linkDown`, OSPF, configuration) · règles d'alerte et transport par courriel (Mailpit) · maintenance planifiée · comparaison avec la télémétrie du lab 3.24
> - **Points du blueprint** : ENCOR v1.2 4.1 (SNMP, Syslog), 5.1.a (sécurisation de l'accès) ; CCNA 4.4 (Syslog) ; pratique d'exploitation
> - **Avant de commencer** : Lab 2.27 (SNMPv3 et Syslog avancés), lab 3.21 (même réseau)
> - **Au programme** : 8 tâches, 5 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 30 · P2 ≈ 1 h 00 · P3 ≈ 1 h 30 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

NetCorp veut une supervision **classique**, opérationnelle tout de suite et sans développement : inventaire automatique, graphiques de trafic, journaux centralisés et alertes par courriel quand un lien ou un voisin tombe. Le choix s'est porté sur **LibreNMS**, libre, centré réseau, et capable de recevoir Syslog et les interruptions SNMP. Il est installé sur AUTO.

## Objectifs

- Déployer LibreNMS et y raccorder les équipements en SNMPv3 sécurisé.
- Centraliser les journaux et les interruptions.
- Écrire des alertes utiles, et les tester.
- Savoir ce que la supervision par sondage voit, et ce qu'elle ne voit pas.

## Topologie

![Topologie du lab 3.26](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 1 × Ubuntu Server 24.04, 3 × Routeur IOL-XE 17.15, 1 × Switch IOL-L2-XE 17.15, 2 × PC virtuel (VPCS)  
**RAM estimée** : ~3.5 Go · Fichier EVE : [`eve/Lab-3-26-Supervision.zip`](eve/Lab-3-26-Supervision.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **AUTO** | e0 | `10.0.99.20/24` | R1 e0/0 |
| **AUTO** | e1 | - | INTERNET (réseau) |
| **R1** | Ethernet0/0 | `10.0.99.254/24` | AUTO e0 |
| **R1** | Ethernet0/1 | `10.0.12.1/30` | R2 e0/0 |
| **R1** | Ethernet0/2 | `10.0.13.1/30` | R3 e0/0 |
| **R1** | Loopback0 | `10.255.0.1/32` | Administration |
| **R2** | Ethernet0/0 | `10.0.12.2/30` | R1 e0/1 |
| **R2** | Loopback0 | `10.255.0.2/32` | Administration |
| **R3** | Ethernet0/0 | `10.0.13.2/30` | R1 e0/2 |
| **R3** | Ethernet0/1 | `10.3.99.254/24` | SW1 e0/0 |
| **R3** | Ethernet0/1.10 | `10.3.10.254/24` | VLAN 10 UTILISATEURS |
| **R3** | Ethernet0/1.20 | `10.3.20.254/24` | VLAN 20 IMPRIMANTES |
| **R3** | Loopback0 | `10.255.0.3/32` | Administration |
| **SW1** | Ethernet0/0 | - | R3 e0/1 |
| **SW1** | Ethernet0/1 | - | PC31 eth0 |
| **SW1** | Ethernet0/2 | - | PC32 eth0 |
| **SW1** | Vlan99 | `10.3.99.11/24` | Administration |
| **PC31** | eth0 | - | SW1 e0/1 |
| **PC32** | eth0 | - | SW1 e0/2 |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| LibreNMS | `http://10.0.99.20:8000` (`admin` / `NetCorp!2026`) ; Syslog UDP 514, interruptions UDP 162 |
| Mailpit | `http://10.0.99.20:8025` ; SMTP `10.0.99.20:1025` |
| SNMPv3 | Utilisateur `librenms`, groupe `SUPERVISION`, SHA et AES 128, `Snmp!NC2026`, lecture seule, depuis AUTO seulement |

## Mise en place

1. Importe `eve/Lab-3-26-Supervision.zip` ; les équipements sont dans l'état final du lab 3.21.
2. Sur AUTO : lance [`preparation-auto.sh`](configs/initial/AUTO/preparation-auto.sh) (LibreNMS et Mailpit sous Docker), puis crée le compte administrateur (commande affichée à la fin).

## Tâches

### Partie 1 : raccorder le parc

**Tâche 1.** Configure SNMPv3 sur R1, R2, R3 et SW1 : vue, groupe `authPriv` restreint à AUTO par une ACL, utilisateur, localisation, contact, `ifindex persist`. Vérifie depuis AUTO : `snmpwalk -v3 -l authPriv -u librenms -a SHA -A 'Snmp!NC2026' -x AES -X 'Snmp!NC2026' 10.255.0.1 sysDescr`. Pourquoi l'utilisateur n'apparaît-il pas dans `show running-config` ?

**Tâche 2.** Ajoute les quatre équipements à LibreNMS (interface web, ou `lnms device:add --v3 …`). Lance une découverte et un sondage complets. Qu'a-t-il découvert seul (ports, voisins, OSPF, matériel) ? Pourquoi ajouter les routeurs par leur **loopback** ?

**Tâche 3.** Active LLDP partout et affiche la carte du réseau. D'où viennent les liens dessinés ?

### Partie 2 : journaux et interruptions

**Tâche 4.** Active la réception Syslog dans LibreNMS, et vérifie que les quatre équipements envoient leurs journaux à AUTO (niveau informatif, source loopback ou VLAN d'administration, horodatage précis). Fais un changement de configuration sur R2 : où le retrouves-tu ?

**Tâche 5.** Active les interruptions SNMPv3 vers AUTO (liens, démarrage, configuration, OSPF). Éteins puis rallume R1 Ethernet0/1 : dans quel ordre arrivent l'interruption, le journal, et le changement d'état vu par le sondage ?

### Partie 3 : alertes

**Tâche 6.** Configure le transport « courriel » vers Mailpit, puis crée des règles d'alerte (bibliothèque de règles ou constructeur) : équipement injoignable, port d'infrastructure tombé (description commençant par `Vers`), voisin OSPF perdu. Teste chacune.

**Tâche 7.** Planifie une **maintenance** de 30 minutes sur R2, puis coupe son lien : que se passe-t-il pour les alertes ? Pourquoi est-ce indispensable dans la vraie vie ?

**Tâche 8.** *(Papier)* Avec un sondage toutes les 5 minutes, quelle coupure peut passer inaperçue ? Que complètent les interruptions, et que complète la télémétrie (lab 3.24) ? Que superviser en priorité sur un réseau d'entreprise ?

## Vérifications et résultats attendus

| Vérification | Résultat attendu |
|---|---|
| `snmpwalk … authPriv` depuis AUTO | `sysDescr` du routeur ; refus en `authNoPriv` ou depuis une autre adresse |
| LibreNMS, liste des équipements | R1, R2, R3, SW1 « up », ports et voisins découverts |
| LibreNMS, journaux | Messages des quatre équipements, dont `%SYS-5-CONFIG_I` de R2 |
| Coupure de R1 Ethernet0/1 | Interruption `linkDown`, journal `%LINK-3-UPDOWN`, alerte « port » et alerte OSPF dans Mailpit |
| Maintenance sur R2 | Aucune alerte envoyée pendant la fenêtre |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `snmpwalk … authPriv` depuis AUTO → `sysDescr` du routeur ; refus en `authNoPriv` ou depuis une autre adresse
> - [ ] LibreNMS, liste des équipements → R1, R2, R3, SW1 « up », ports et voisins découverts
> - [ ] LibreNMS, journaux → Messages des quatre équipements, dont `%SYS-5-CONFIG_I` de R2
> - [ ] Coupure de R1 Ethernet0/1 → Interruption `linkDown`, journal `%LINK-3-UPDOWN`, alerte « port » et alerte OSPF dans Mailpit
> - [ ] Maintenance sur R2 → Aucune alerte envoyée pendant la fenêtre
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : LibreNMS sous Docker (base, ordonnanceur, réception Syslog et interruptions SNMP) · découverte SNMPv3 `authPriv` · `lnms` en ligne de commande · cartes LLDP · ports et OSPF · journaux centralisés par équipement · interruptions (`linkDown`, OSPF, configuration) · règles d'alerte et transport par courriel (Mailpit) · maintenance planifiée · comparaison avec la télémétrie du lab 3.24.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 4 : le port 514</summary>

Le conteneur Syslog de LibreNMS écoute le port 514 de AUTO : le service `rsyslog` d'Ubuntu ne doit pas l'occuper (le script de préparation l'arrête).
</details>

## Pour aller plus loin

- Ajoute Oxidized (sauvegarde des configurations) et relie-le à LibreNMS.
- Importe la liste des équipements depuis NetBox (lab 3.21) au lieu de les ajouter à la main.
- Compare avec Zabbix : modèles, découverte, alertes.

## Questions d'entretien

1. Qu'apporte SNMPv3 par rapport à SNMPv2c ?
2. Sondage, interruptions, Syslog : à quoi sert chacun ?
3. Pourquoi superviser par la loopback ?
4. Qu'est-ce qu'une bonne alerte ? Une mauvaise ?
5. Pourquoi des fenêtres de maintenance ?
6. Supervision par sondage ou télémétrie : comment choisir ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
