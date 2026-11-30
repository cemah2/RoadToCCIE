# Procès-verbal de recette · NetCorp Lyon · Étape 1

> Modèle à compléter (exigence F1). En entreprise, ce document est signé par l'intégrateur et le client. Il prouve que le réseau livré est conforme au cahier des charges.

| | |
|---|---|
| **Client** | NetCorp, site de Lyon |
| **Intervenant** | _ton nom_ |
| **Date** | _jj/mm/aaaa_ |
| **Version des configurations** | _hash du commit Git_ |

## 1. Résumé

_En 3 à 5 lignes : ce qui a été livré, les écarts éventuels et les réserves._

## 2. Résultats des tests

| N° | Test | Résultat attendu | Résultat obtenu | Conforme (O/N) | Preuve (commande, extrait) |
|---|---|---|---|---|---|
| R1 | DHCP sur chaque PC | Adresse dans le bon VLAN, GW .254, DNS 198.51.100.53 | | | |
| R2 | PC-USR1 → PC-USR2 | Ping OK | | | |
| R3 | Inter-VLAN | Ping OK | | | |
| R4 | Résolution et accès à `www.example.lab` | OK | | | |
| R5 | VLAN 99 vers Internet | Échec | | | |
| R6 | Réception Syslog | Messages horodatés | | | |
| R7 | NTP des switchs | Synchronisé, strate 4 | | | |
| R8 | SSH OK, telnet refusé | OK | | | |
| R9 | Perte d'un membre de Po1 | 0 ou 1 perte | | | |
| R10 | Perte complète de Po1 | Bascule en moins de 3 s | | | |

## 3. Écarts et réserves

| N° | Description | Impact | Action corrective | Échéance |
|---|---|---|---|---|
| | | | | |

## 4. Points d'attention pour l'exploitation

_Exemples : le mot de passe local est commun à tous les équipements (à remplacer par du TACACS+/RADIUS, prévu à l'étape 6) ; le routeur est un point unique de défaillance (prévu à l'étape 2)._
