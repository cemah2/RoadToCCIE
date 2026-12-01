# Livrable · NetCorp · Étape 10 : l'automatisation et l'épreuve finale

> Modèle à compléter. La section 3 se remplit **pendant** l'épreuve de dépannage (deux heures).

| | |
|---|---|
| **Client** | NetCorp, direction des systèmes d'information |
| **Intervenant** | _ton nom_ |
| **Dates** | _plateforme : jj/mm/aaaa ; épreuve : jj/mm/aaaa, hh:mm à hh:mm_ |
| **Dépôt Git** | _adresse du dépôt et hash du dernier commit_ |

## 1. Architecture de la plateforme d'automatisation

### 1.1 Composants

| Composant | Rôle | Où (conteneur, service) | Données qu'il lit | Données qu'il écrit |
|---|---|---|---|---|
| NetBox | | | | |
| Ansible | | | | |
| Telegraf | | | | |
| InfluxDB | | | | |
| Grafana | | | | |
| rsyslog | | | | |

### 1.2 Flux

_Schéma ou description : d'où vient chaque donnée, qui la modifie, et dans quel ordre on traite un changement._

### 1.3 Secrets

| Secret | Où il est rangé | Qui y a accès |
|---|---|---|
| Jeton NetBox | | |
| Mot de passe des équipements | | |
| Mot de passe SNMPv3 | | |

## 2. Procédures d'exploitation

### 2.1 Ajouter un routeur d'agence

| Étape | Outil | Action | Vérification |
|---|---|---|---|
| 1 | | | |

### 2.2 Changer un serveur de journaux

| Étape | Outil | Action | Vérification |
|---|---|---|---|
| 1 | | | |

## 3. Épreuve de dépannage

| N° | Heure de début | Équipement en cause | Cause (une ou deux phrases) | Correction | Vérification côté utilisateur |
|---|---|---|---|---|---|
| B1 | | | | | |
| B2 | | | | | |
| B3 | | | | | |
| B4 | | | | | |
| B5 | | | | | |

**Bilan** : _ordre de traitement, temps passé, ce que tu ferais différemment._

## 4. Procès-verbal de recette

| N° | Test | Résultat attendu | Résultat obtenu | Conforme (O/N) | Preuve |
|---|---|---|---|---|---|
| R1 | Chargement NetBox idempotent | 0 création, 0 modification | | | |
| R2 | Inventaire dynamique | 6 routeurs | | | |
| R3 | `supervision.yml` idempotent | `changed=0` | | | |
| R4 | Rapport de conformité | Tout à « oui » | | | |
| R5 | SNMPv3 vers NTE-RTR1 | `sysName` | | | |
| R6 | Journal de LIL-RTR1 | Reçu, avec le nom | | | |
| R7 | Coupure MPLS de Lyon dans Grafana | Lien « down », bascule | | | |
| R8 | Signalements B1 à B5 | Résolus | | | |
| R9 | Non-régression NetCorp 09 | Conforme | | | |

## 5. Réserves et suite

| N° | Réserve | Impact | Action proposée | Échéance |
|---|---|---|---|---|
| | | | | |
