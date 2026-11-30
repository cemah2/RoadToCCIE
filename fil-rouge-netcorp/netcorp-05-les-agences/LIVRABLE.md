# Livrable · NetCorp · Étape 5 : les agences

> Modèle à compléter. La section 1 se rédige **avant** d'intervenir (exigence D1), la section 2 après (exigence D2).

| | |
|---|---|
| **Client** | NetCorp, sites de Lyon et de Paris, agences de Bordeaux, Nantes et Lille |
| **Intervenant** | _ton nom_ |
| **Date de la fenêtre de maintenance** | _jj/mm/aaaa, hh:mm à hh:mm_ |
| **Version des configurations avant / après** | _hash Git avant_ / _hash Git après_ |

## 1. Plan d'intervention

### 1.1 Objectif et périmètre

_En 2 ou 3 lignes._

### 1.2 Prérequis

- [ ] Configurations sauvegardées et versionnées
- [ ] Accès Internet des agences livrés par ISP1 et ISP2 (adresses, passerelles)
- [ ] Configuration de PAR-FW1 préparée et relue (matrice de flux)
- [ ] _…_

### 1.3 Étapes

| Étape | Équipement | Action | Impact utilisateurs | Vérification | Durée |
|---|---|---|---|---|---|
| **Pare-feu (la DMZ est coupée)** | | | | | |
| 1 | | | | | |
| … | | | | | |
| **Agences (aucun impact sur la production)** | | | | | |
| … | | | | | |
| **Routeurs de bordure (production)** | | | | | |
| … | | | | | |
| **Après la fenêtre** | | | | | |
| … | | | | | |

### 1.4 Retour arrière

_Pour chaque étape qui touche la production : comment revenir en arrière, et en combien de temps. Pour le pare-feu : que faire si PAR-FW1 ne peut pas être mis en service dans la fenêtre ?_

### 1.5 Coupure estimée

_DMZ : durée et cause. Lyon et Paris : aucune coupure attendue, pourquoi. Agences : sans objet (mise en service)._

## 2. Procès-verbal de recette

| N° | Test | Résultat attendu | Résultat obtenu | Conforme (O/N) | Preuve |
|---|---|---|---|---|---|
| R1 | DMVPN | 3 agences sur chaque hub ; 2 NHS par agence | | | |
| R2 | IPsec | 2 SA par agence | | | |
| R3 | Routes des agences | `10.0.0.0/8` via PAR-RTR1 | | | |
| R4 | Agences dans OSPF | `10.8.0.0/13`, métrique 20 | | | |
| R5 | Trafic entre agences | Direct après le premier échange | | | |
| R6 | Internet des agences | Sortie locale, PAT | | | |
| R7 | DMZ depuis Internet | Joignable par ISP1 et ISP2 | | | |
| R8 | SSH vers PAR-WEB | Administrateurs seulement | | | |
| R9 | Flux depuis la DMZ | Conformes à la matrice | | | |
| R10 | OSPF de PAR-FW1 | Voisin `FULL`, routes apprises | | | |
| R11 | Panne PAR-RTR1–ISP1 | Bascule des agences et de Lyon | | | |
| R12 | Non-régression NetCorp 04 | R1 à R12 conformes | | | |

## 3. Réserves, écarts et points d'attention

| N° | Description | Preuve | Impact | Action corrective | Échéance |
|---|---|---|---|---|---|
| | | | | | |

_Exemples : PAR-FW1 est un point unique de défaillance pour la DMZ ; les agences n'ont pas d'IPv6 ; une agence sans Internet perd tout, faute de second accès ; la clé IPsec est commune à toutes les agences._
