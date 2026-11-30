# Livrable · NetCorp Lyon · Étape 2 : la croissance

> Modèle à compléter. La section 1 se rédige **avant** d'intervenir (exigence F1), la section 2 après (exigence F2). En entreprise, le plan de migration (MOP, *Method of Procedure*) est relu et validé par le client ou par un comité de changement avant la fenêtre de maintenance.

| | |
|---|---|
| **Client** | NetCorp, site de Lyon |
| **Intervenant** | _ton nom_ |
| **Date de la fenêtre de maintenance** | _jj/mm/aaaa, hh:mm à hh:mm_ |
| **Version des configurations avant / après** | _hash Git avant_ / _hash Git après_ |

## 1. Plan de migration

### 1.1 Objectif et périmètre

_En 2 ou 3 lignes : ce qui change, les équipements concernés._

### 1.2 Prérequis

- [ ] Configurations actuelles sauvegardées et versionnées
- [ ] _…_

### 1.3 Étapes

| Étape | Équipement | Action | Impact utilisateurs | Vérification | Durée |
|---|---|---|---|---|---|
| 1 | | | Aucun | | |
| 2 | | | | | |
| … | | | | | |

### 1.4 Retour arrière

_À partir de quelle étape le retour arrière est-il nécessaire ? Comment le fais-tu, et en combien de temps ?_

### 1.5 Coupure estimée

_Durée et périmètre de l'interruption de service, à annoncer aux utilisateurs._

## 2. Procès-verbal de recette

| N° | Test | Résultat attendu | Résultat obtenu | Conforme (O/N) | Preuve |
|---|---|---|---|---|---|
| R1 | DHCP via relais | Bon VLAN, passerelle .254 | | | |
| R2 | SLAAC | Préfixe du VLAN | | | |
| R3 | Inter-VLAN IPv4 et IPv6 | Ping OK | | | |
| R4 | Internet IPv4 et IPv6 | Ping OK | | | |
| R5 | VLAN 99 vers Internet | Échec | | | |
| R6 | Rôles HSRP et racines STP | Conformes à B2 et B4 | | | |
| R7 | Premier saut par VLAN | CORE1 / CORE2 | | | |
| R8 | Arrêt de LYO-CORE2 | < 10 s de coupure | | | |
| R9 | Panne de l'uplink de CORE1 | Bascule HSRP | | | |
| R10 | Accès d'administration | Conforme à E1 | | | |
| R11 | Sécurité d'accès | Baux, DAI, port-security | | | |
| R12 | NTP et Syslog | Strate 5, journaux reçus | | | |

## 3. Écarts, réserves et points d'attention

| N° | Description | Impact | Action corrective | Échéance |
|---|---|---|---|---|
| | | | | |

_Exemples de points d'attention : la passerelle IPv6 n'est pas déterministe ; LYO-RTR1 reste le seul lien vers Internet ; LYO-SRV1 n'est raccordé qu'à CORE1._
