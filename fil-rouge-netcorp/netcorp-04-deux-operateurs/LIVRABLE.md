# Livrable · NetCorp · Étape 4 : deux opérateurs

> Modèle à compléter. La section 1 se rédige **avant** d'intervenir (exigence D1), la section 2 après (exigence D2).

| | |
|---|---|
| **Client** | NetCorp, sites de Lyon et de Paris |
| **Intervenant** | _ton nom_ |
| **Date de la fenêtre de maintenance** | _jj/mm/aaaa, hh:mm à hh:mm_ |
| **Version des configurations avant / après** | _hash Git avant_ / _hash Git après_ |

## 1. Plan de migration

### 1.1 Objectif et périmètre

_En 2 ou 3 lignes._

### 1.2 Prérequis

- [ ] Configurations sauvegardées et versionnées
- [ ] Sessions BGP de test confirmées avec ISP1 et ISP2 (fiches, mots de passe, BFD)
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

_Pour chaque étape de la fenêtre : comment revenir en arrière, et en combien de temps._

### 1.5 Coupure estimée

_Par site : durée, périmètre (Internet, DMZ, inter-sites), sessions en cours perdues ou non._

## 2. Procès-verbal de recette

| N° | Test | Résultat attendu | Résultat obtenu | Conforme (O/N) | Preuve |
|---|---|---|---|---|---|
| R1 | Sessions BGP | eBGP et iBGP établies | | | |
| R2 | BFD | Voisins `Up` | | | |
| R3 | Entrée d'ISP1 | Par Paris (MED) | | | |
| R4 | Annonces de NetCorp | PI seulement | | | |
| R5 | Sorties par site | Paris : ISP2 ; Lyon : ISP1 | | | |
| R6 | DMZ depuis Internet | Joignable | | | |
| R7 | Panne d'ISP2 | Bascule, DMZ joignable | | | |
| R8 | Panne d'ISP1 à Lyon | Lyon sort par Paris | | | |
| R9 | Défauts dans OSPF | Métriques conformes | | | |
| R10 | Pas de défaut iBGP | Aucun | | | |
| R11 | IPv6 | Non-régression | | | |
| R12 | Administration de PAR-RTR2 | SSH, journaux | | | |

## 3. Réserves, écarts et points d'attention

| N° | Description | Preuve | Impact | Action corrective | Échéance |
|---|---|---|---|---|---|
| | | | | | |

_Exemples : IPv6 dépend toujours du seul ISP1 ; le trafic vers la DMZ peut être asymétrique (entrée par un routeur, sortie par un autre) ; PAR-RTR2 n'a qu'un lien vers ISP2._
