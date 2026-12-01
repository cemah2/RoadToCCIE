# Demande de changement <CHG-AAAA-NNN> : <titre court>

> Gabarit du Parcours Métier (module M.02). La première partie (la **demande**) sert à faire valider le changement ; la seconde (la **procédure**, ou MOP, *Method of Procedure*) sert à l'exécuter. Une bonne procédure peut être suivie par un collègue qui n'a pas participé à sa rédaction, à 22 h, fatigué.

## Partie 1 : la demande

| | |
|---|---|
| **Demandeur** | <nom, service> |
| **Rédacteur / exécutant** | <nom> |
| **Type** | <standard (pré-approuvé) · normal · urgent> |
| **Équipements concernés** | <liste> |
| **Fenêtre proposée** | <date, heure de début, heure de fin> |
| **Durée d'interruption prévue** | <aucune · n minutes, pour qui> |

### Pourquoi

<Le besoin, en une ou deux phrases compréhensibles par la direction. Ce qui se passe si on ne fait rien.>

### Quoi

<Ce qui change, sans le détail des commandes.>

### Risques et impacts

| Risque | Probabilité | Impact | Parade |
|---|---|---|---|
| <…> | <faible · moyenne · forte> | <…> | <…> |

### Critères de réussite

<Ce qu'on vérifie pour déclarer le changement réussi : des tests précis, avec le résultat attendu.>

### Critères de retour arrière

<Ce qui déclenche le retour arrière, et l'heure limite au-delà de laquelle on revient en arrière quoi qu'il arrive, pour avoir le temps de le faire dans la fenêtre.>

### Communication

| Quand | Qui prévenir | Par quel moyen | Message |
|---|---|---|---|
| <J-5> | <utilisateurs concernés> | <courriel> | <annonce de la coupure> |
| <début> | <…> | <…> | <…> |
| <fin> | <…> | <…> | <compte rendu> |

### Validation

| Rôle | Nom | Décision | Date |
|---|---|---|---|
| <Responsable technique> | <…> | <accepté · refusé · à revoir> | <…> |
| <Responsable métier> | <…> | <…> | <…> |

## Partie 2 : la procédure (MOP)

### 0. Préparation (avant la fenêtre)

- [ ] <Configurations sauvegardées, photo « avant » prise (sorties de commandes enregistrées)>
- [ ] <Accès vérifiés : console de secours, identifiants, fichiers de configuration prêts>
- [ ] <Opérateur ou tiers prévenu, contact joignable pendant la fenêtre>

### 1. Vérifications préalables (go / no go)

| # | Équipement | Commande | Résultat attendu | OK |
|---|---|---|---|---|
| 1.1 | <…> | `<…>` | <…> | ☐ |

Si une vérification échoue : on ne commence pas.

### 2. Exécution

| # | Équipement | Action (commandes exactes) | Vérification immédiate | OK |
|---|---|---|---|---|
| 2.1 | <…> | `<…>` | <…> | ☐ |

### 3. Vérifications finales

| # | Test | Résultat attendu | Résultat obtenu |
|---|---|---|---|
| 3.1 | <…> | <…> | <…> |

### 4. Retour arrière

| # | Équipement | Action (commandes exactes) | Vérification |
|---|---|---|---|
| 4.1 | <…> | `<…>` | <…> |

Durée estimée du retour arrière : <n minutes>. Heure limite pour le déclencher : <hh:mm>.

### 5. Clôture

- [ ] Configurations enregistrées (`write memory`) et sauvegardées
- [ ] Photo « après » prise et comparée à la photo « avant »
- [ ] Documentation mise à jour (dossier réseau, NetBox, schémas)
- [ ] Compte rendu envoyé : réussi, réussi avec réserves, ou annulé (et pourquoi)
