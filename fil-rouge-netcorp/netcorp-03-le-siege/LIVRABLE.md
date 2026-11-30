# Livrable · NetCorp · Étape 3 : le siège de Paris

> Modèle à compléter. La section 1 se rédige **avant** de toucher à Lyon (exigence F1), la section 2 après (exigence F2). La section 3 commence dès la réception du matériel de Paris (exigence A2).

| | |
|---|---|
| **Client** | NetCorp, sites de Lyon et de Paris |
| **Intervenant** | _ton nom_ |
| **Date de la fenêtre de maintenance (Lyon)** | _jj/mm/aaaa, hh:mm à hh:mm_ |
| **Version des configurations avant / après** | _hash Git avant_ / _hash Git après_ |

## 1. Plan de migration

### 1.1 Objectif et périmètre

_En 2 ou 3 lignes : ce qui change à Lyon, ce qui est créé à Paris, ce qui relie les deux._

### 1.2 Prérequis

- [ ] Configurations de Lyon sauvegardées et versionnées
- [ ] Paris construit et validé de façon isolée (liste des tests passés)
- [ ] _…_

### 1.3 Étapes

| Étape | Équipement | Action | Impact utilisateurs | Vérification | Durée |
|---|---|---|---|---|---|
| **Hors fenêtre** | | | | | |
| 1 | | | Aucun | | |
| … | | | | | |
| **Fenêtre de maintenance** | | | | | |
| … | | | | | |
| **Après la fenêtre** | | | | | |
| … | | | | | |

### 1.4 Retour arrière

_À partir de quelle étape ? Comment, et en combien de temps ? Que se passe-t-il pour Paris si Lyon revient en arrière ?_

### 1.5 Coupure estimée

_Durée et périmètre de l'interruption de service à Lyon. Paris n'est pas encore en production._

## 2. Procès-verbal de recette

| N° | Test | Résultat attendu | Résultat obtenu | Conforme (O/N) | Preuve |
|---|---|---|---|---|---|
| R1 | DHCP à Paris | Bon VLAN, passerelle .254, bail sur PAR-RTR1 | | | |
| R2 | SLAAC à Paris | Préfixe du VLAN | | | |
| R3 | Paris ↔ Lyon, IPv4 et IPv6 | Ping OK | | | |
| R4 | Sortie Internet par site | Chacun par son routeur de bordure | | | |
| R5 | Vue de Lyon depuis Paris | `10.1.0.0/16` seul, défaut métrique 10 | | | |
| R6 | Zone 1 *totally stubby* | Défaut seul, aucun type 5 | | | |
| R7 | Résumé de la zone 2 | Deux chemins | | | |
| R8 | Résumés IPv6 | `/48` de Lyon, `/56` de la zone 2 | | | |
| R9 | Perte des liens d'une distribution | Bascule HSRP seulement après la 2e coupure | | | |
| R10 | Authentification de la liaison louée | HMAC-SHA-256, adjacence perdue avec une clé fausse | | | |
| R11 | Accès d'administration | Conforme à E4 | | | |
| R12 | NTP et Syslog | Strate 5, journaux de Paris reçus | | | |

## 3. Réserves, écarts et points d'attention

| N° | Description | Preuve (commande et sortie) | Impact | Action corrective | Échéance |
|---|---|---|---|---|---|
| | | | | | |

_Commence par les défauts de la livraison de l'intégrateur. Exemples de points d'attention : chaque site dépend d'un seul accès Internet ; la liaison louée est un point unique de défaillance entre les sites ; LYO-SRV1 centralise les journaux des deux sites à travers cette liaison._
