# Livrable · NetCorp · Étape 9 : le WAN opérateur

> Modèle à compléter. Les sections 1 et 2 se rédigent **avant** d'intervenir (exigence D1), les sections 3 à 5 après.

| | |
|---|---|
| **Client** | NetCorp, direction des systèmes d'information |
| **Intervenant** | _ton nom_ |
| **Date de la fenêtre de maintenance** | _jj/mm/aaaa, hh:mm à hh:mm_ |
| **Version des configurations avant / après** | _hash Git avant_ / _hash Git après_ |

## 1. Conception

### 1.1 Annonces et filtres

| Site | Routeur | Annoncé à TransitNet | Accepté de TransitNet | Mécanisme (`network`, redistribution, filtre) |
|---|---|---|---|---|
| Paris | PAR-RTR1 | | | |
| Lyon | LYO-RTR1 | | | |
| Bordeaux | BDX-RTR1 | | | |

### 1.2 Pourquoi le MPLS sera préféré

| Sens | Routeur qui décide | Route concurrente (protocole, masque, distance) | Ce qui fait gagner le MPLS |
|---|---|---|---|
| Lyon → Paris | | | |
| Paris → Lyon | | | |
| Bordeaux → Paris | | | |
| Paris → Bordeaux | | | |
| Lyon ↔ Bordeaux | | | |

### 1.3 Effets de bord

_Ce que l'arrivée de routes BGP internes change pour : les annonces vers ISP1 et ISP2, l'iBGP, les redistributions existantes (Grenoble, agences)._

## 2. Plan d'intervention

| Étape | Équipement | Action | Impact | Vérification | Durée |
|---|---|---|---|---|---|
| 1 | | | | | |
| … | | | | | |

**Retour arrière** : _par site, en une commande._

## 3. Procès-verbal de recette

| N° | Test | Résultat attendu | Résultat obtenu | Conforme (O/N) | Preuve |
|---|---|---|---|---|---|
| R1 | Sessions et BFD | 3 sessions, BFD Up | | | |
| R2 | Annonces vers TransitNet | Conformes au tableau | | | |
| R3 | Annonces vers ISP1 et ISP2 | PI seul | | | |
| R4 | Tables de routage | BGP par TransitNet | | | |
| R5 | Lyon ↔ Paris | MPLS dans les deux sens | | | |
| R6 | Bordeaux ↔ Paris et datacenter | MPLS dans les deux sens | | | |
| R7 | Grenoble, Nantes | Joignables | | | |
| R8 | Coupure MPLS à Lyon | Liaison louée, puis retour | | | |
| R9 | Coupure MPLS à Bordeaux | DMVPN, puis retour | | | |
| R10 | Non-régression NetCorp 08 | Conforme | | | |

## 4. Étude de migration vers le SD-WAN

### 4.1 Architecture cible

| Élément | Choix | Justification |
|---|---|---|
| Contrôleurs (où, combien) | | |
| Transports et couleurs par site | | |
| VPN de service | | |
| Topologie (maillage, hub) | | |
| Routage applicatif (SLA) | | |
| Accès Internet | | |

### 4.2 Migration et coexistence

_Ordre des sites, et chemin du trafic entre un site migré et un site qui ne l'est pas : par quel équipement, avec quel protocole et quels filtres._

| Phase | Sites | Ce qui change | Chemin entre anciens et nouveaux sites | Retour arrière |
|---|---|---|---|---|
| 1 | | | | |
| … | | | | |

### 4.3 Ressources, licences et risques

| Élément | Estimation ou risque | Mesure |
|---|---|---|
| | | |

## 5. Fiche du contrat TransitNet et réserves

| Élément | Valeur |
|---|---|
| Référence du contrat | |
| AS, VRF, raccordements | |
| Sécurité des sessions | |
| Limites | |
| Support et escalade | |

| N° | Réserve | Impact | Action | Échéance |
|---|---|---|---|---|
| | | | | |
