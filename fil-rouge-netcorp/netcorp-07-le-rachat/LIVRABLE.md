# Livrable · NetCorp · Étape 7 : le rachat

> Modèle à compléter. Les sections 1 et 2 se rédigent **avant** d'intervenir (exigences A1 et D1), les sections 3 à 5 après.

| | |
|---|---|
| **Client** | NetCorp et la société rachetée de Grenoble |
| **Intervenant** | _ton nom_ |
| **Date de la fenêtre de maintenance** | _jj/mm/aaaa, hh:mm à hh:mm_ |
| **Version des configurations avant / après** | _hash Git avant_ / _hash Git après_ |

## 1. Audit du réseau de Grenoble

### 1.1 Inventaire

| Équipement | Rôle | Interfaces et adresses | Protocoles | Accès d'administration |
|---|---|---|---|---|
| grenoble-gw | | | | |
| grenoble-r2 | | | | |
| grenoble-r3 | | | | |

### 1.2 Conflits avec NetCorp

| Préfixe de Grenoble | Préfixe de NetCorp en conflit | Conséquence si les deux se rencontrent |
|---|---|---|
| | | |

### 1.3 Écarts de sécurité

| N° | Écart | Risque | Correction prévue |
|---|---|---|---|
| | | | |

## 2. Plan d'intervention

### 2.1 Objectif et principe de la solution

_En quelques lignes : où se fait la traduction, où se fait la redistribution, et pourquoi._

### 2.2 Étapes

| Étape | Équipement | Action | Impact | Vérification | Durée |
|---|---|---|---|---|---|
| **Grenoble, sans lien vers NetCorp** | | | | | |
| 1 | | | | | |
| **Protection de NetCorp** | | | | | |
| … | | | | | |
| **Activation de la liaison** | | | | | |
| … | | | | | |

### 2.3 Retour arrière

_Comment isoler Grenoble en une commande, et vérifier que NetCorp est revenu à l'état initial._

## 3. Procès-verbal de recette

| N° | Test | Résultat attendu | Résultat obtenu | Conforme (O/N) | Preuve |
|---|---|---|---|---|---|
| R1 | Voisinage EIGRP | MD5, voisin établi | | | |
| R2 | Routes reçues par LYO-RTR1 | 2 préfixes seulement | | | |
| R3 | Grenoble dans OSPF | E2, 30, étiquette 200 | | | |
| R4 | Routes de Grenoble | Résumé de Paris, DMZ, 10.31, défaut local | | | |
| R5 | Lyon vers l'intranet | Via 10.21.20.10 | | | |
| R6 | Grenoble vers LYO-SRV1 | Via 10.31.30.10 | | | |
| R7 | Paris vers Grenoble | ERP et 10.21 | | | |
| R8 | Internet de Grenoble | Par GRE-ISP seulement | | | |
| R9 | Lyon intact | Routes et défaut inchangés | | | |
| R10 | Administration par ISE | Source 10.21.255.2 | | | |
| R11 | Coupure de la liaison | Retrait propre | | | |
| R12 | Non-régression NetCorp 06 | Conforme | | | |

## 4. Table de correspondance et renumérotation

### 4.1 Table de correspondance (à publier pour les équipes)

| Service | Adresse réelle | Adresse depuis NetCorp | Adresse depuis Grenoble |
|---|---|---|---|
| Intranet de Grenoble | `10.1.20.10` | | |
| LYO-SRV1 | `10.1.30.10` | | |
| ISE | `10.1.30.20` | | |
| _…_ | | | |

### 4.2 Esquisse du plan de renumérotation

_Nouveau plan de Grenoble, ordre des opérations, et moment où la NAT pourra être retirée._

## 5. Réserves, écarts et points d'attention

| N° | Description | Preuve | Impact | Action corrective | Échéance |
|---|---|---|---|---|---|
| | | | | | |
