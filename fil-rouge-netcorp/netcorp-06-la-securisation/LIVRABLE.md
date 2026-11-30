# Livrable · NetCorp · Étape 6 : la sécurisation

> Modèle à compléter. La section 1 se rédige **avant** d'intervenir (exigence E1), les sections 2 et 3 après (E2 et E3).

| | |
|---|---|
| **Client** | NetCorp, tous les sites |
| **Intervenant** | _ton nom_ |
| **Date de la fenêtre de maintenance** | _jj/mm/aaaa, hh:mm à hh:mm_ |
| **Version des configurations avant / après** | _hash Git avant_ / _hash Git après_ |

## 1. Plan d'intervention

### 1.1 Objectif et périmètre

_En 2 ou 3 lignes._

### 1.2 Prérequis

- [ ] Configurations sauvegardées et versionnées
- [ ] ISE installé, à l'heure, joignable par son nom ; comptes de test créés
- [ ] Une session console ouverte sur chaque équipement modifié
- [ ] _…_

### 1.3 Étapes

| Étape | Équipement | Action | Impact utilisateurs | Vérification | Durée |
|---|---|---|---|---|---|
| **Administration (TACACS+)** | | | | | |
| 1 | | | | | |
| **Accès au réseau (802.1X, MAB)** | | | | | |
| … | | | | | |
| **Plan de contrôle** | | | | | |
| … | | | | | |
| **Réseau invité de Lille** | | | | | |
| … | | | | | |

### 1.4 Retour arrière

_Pour chaque bloc : comment revenir en arrière, et comment récupérer un équipement sur lequel tu t'es bloqué dehors._

### 1.5 Coupure estimée

_Par population : administrateurs, postes de Lyon, postes de Paris, invités._

## 2. Procès-verbal de recette

| N° | Test | Résultat attendu | Résultat obtenu | Conforme (O/N) | Preuve |
|---|---|---|---|---|---|
| R1 | `test aaa` | Authentifié | | | |
| R2 | Droits du support | Lecture seule | | | |
| R3 | Administrateur et comptabilité | Commandes journalisées | | | |
| R4 | ISE injoignable | Compte local seul | | | |
| R5 | 802.1X de LYO-PC3 | VLAN 20, puis 10 | | | |
| R6 | MAB des VPCS de Lyon | VLAN 10 et 20 | | | |
| R7 | Poste inconnu | VLAN 666 | | | |
| R8 | ISE injoignable, nouveau poste | VLAN 20 | | | |
| R9 | Paris en surveillance | Journalisé, non bloqué | | | |
| R10 | CoPP | ICMP limité, routage intact | | | |
| R11 | Invités de Lille | Internet seulement | | | |
| R12 | Non-régression NetCorp 05 | R1 à R12 conformes | | | |

## 3. Procédure de secours (ISE perdu)

_Qui détient le mot de passe du compte local `admin`, où il est conservé, comment s'en servir, que devient l'accès des postes de Lyon (VLAN *critical*), et comment restaurer ISE à partir de sa sauvegarde._

## 4. Réserves, écarts et points d'attention

| N° | Description | Preuve | Impact | Action corrective | Échéance |
|---|---|---|---|---|---|
| | | | | | |

_Exemples : ISE est unique ; le secret `enable` et le compte local restent communs à tous les équipements ; Paris n'est pas encore en mode fermé ; seule Lille a un réseau invité._
