# Livrable · NetCorp · Étape 8 : le datacenter

> Modèle à compléter. Les sections 1 et 2 se rédigent **avant** d'intervenir (exigence D1), les sections 3 à 5 après.

| | |
|---|---|
| **Client** | NetCorp, direction des systèmes d'information |
| **Intervenant** | _ton nom_ |
| **Date de la fenêtre de maintenance** | _jj/mm/aaaa, hh:mm à hh:mm_ |
| **Version des configurations avant / après** | _hash Git avant_ / _hash Git après_ |

## 1. Conception du datacenter

### 1.1 Tableau des segments

| VLAN | Nom | VNI | Réseau | Passerelle | VRF | Leaves |
|---|---|---|---|---|---|---|
| 100 | SUPERVISION | | | | | |
| 110 | APPS | | | | | |
| 120 | BDD | | | | | |
| 3020 | L3VNI | | - | - | | |

### 1.2 Routage entre la fabric et le campus

_Ce que le campus apprend du datacenter, ce que la fabric apprend du campus, et comment une boucle de redistribution est évitée aujourd'hui et le jour où il y aura deux leaves de bordure._

| Sens | Protocoles | Préfixes autorisés | Filtre (*route-map*, étiquette) |
|---|---|---|---|
| Datacenter → campus | | | |
| Campus → datacenter | | | |

### 1.3 Chemin d'un paquet

_De PC-BDX (agence de Bordeaux) à PAR-APP2 : chaque équipement traversé, la table consultée et l'encapsulation (DMVPN, VXLAN)._

## 2. Plan d'intervention

### 2.1 Principe

_En quelques lignes : dans quel ordre, et à quel moment le campus est touché pour la première fois._

### 2.2 Étapes

| Étape | Équipement | Action | Impact | Vérification | Durée |
|---|---|---|---|---|---|
| **Fabric isolée** | | | | | |
| 1 | | | | | |
| **Raccordement au campus** | | | | | |
| … | | | | | |
| **Supervision** | | | | | |
| … | | | | | |

### 2.3 Retour arrière

_Comment retirer le datacenter du campus en deux commandes, et vérifier que la table de routage du campus est revenue à l'état initial._

## 3. Procès-verbal de recette

| N° | Test | Résultat attendu | Résultat obtenu | Conforme (O/N) | Preuve |
|---|---|---|---|---|---|
| R1 | Underlay et BFD | 2 voisins, BFD Up | | | |
| R2 | Overlay EVPN | 2 leaves, pair NVE Up | | | |
| R3 | Serveurs entre eux | L2 étendu et routage | | | |
| R4 | Table de PAR-LEAF2 | Défaut et NetCorp via le bordure | | | |
| R5 | Vue du campus | `10.2.96.0/19` seul, E2, 65020 | | | |
| R6 | Accès depuis NetCorp | Paris, Lyon, agence | | | |
| R7 | Internet | APPS oui, BDD non | | | |
| R8 | Journaux | Un fichier par équipement | | | |
| R9 | SNMPv3 | authPriv seulement | | | |
| R10 | NTP des leaves | Synchronisés | | | |
| R11 | Coupures | Bascule par PAR-CORE2 ; BFD | | | |
| R12 | Non-régression NetCorp 07 | Conforme | | | |

## 4. Inventaire de la supervision

| Équipement | Adresse source | Journaux (PAR-SUP1) | Journaux (LYO-SRV1) | SNMPv3 | *Traps* | NTP |
|---|---|---|---|---|---|---|
| PAR-RTR1 | | | | | | |
| _…_ | | | | | | |
| PAR-SPINE1 | | | | | | |

**Non couvert à ce jour** : _équipements sans journaux ni SNMP, et pourquoi._

## 5. Réserves, écarts et points d'attention

| N° | Description | Preuve | Impact | Action corrective | Échéance |
|---|---|---|---|---|---|
| | | | | | |
