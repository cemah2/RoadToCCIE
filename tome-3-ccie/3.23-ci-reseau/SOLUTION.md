# Solution · Lab 3.23 · Intégration continue réseau : Git, Batfish et pyATS

> Sorties abrégées, données à titre indicatif. Le dépôt complet : [`configs/solution/AUTO/netcorp-reseau/`](configs/solution/AUTO/netcorp-reseau/).

## Partie 1 : le dépôt

### Tâche 1

```
netcorp-reseau/
├── .gitea/workflows/reseau.yml
├── .gitignore
├── .yamllint
├── ansible/            (projet du lab 3.22)
└── tests/
    ├── batfish/test_configs.py
    └── pyats/testbed.yaml, verifier.py
```

Le [`.gitignore`](configs/solution/AUTO/netcorp-reseau/.gitignore) exclut le coffre-fort **en clair** (`vault.yml`), les configurations générées (des produits, refaits à chaque exécution), les photographies pyATS. Un secret poussé une fois reste dans l'historique : il faut le considérer comme publié et le changer. On écrit donc le `.gitignore` avant le premier commit.

### Tâche 2

Sans *push* direct, tout changement passe par une demande de fusion ; sans la condition « chaîne verte », une demande dont les tests échouent pourrait quand même être fusionnée. Les deux ensemble garantissent que **rien n'arrive sur `main` sans avoir été testé**, et donc que rien n'est déployé sans test.

## Partie 2 : analyser avant de déployer

### Tâche 3

```
(venv) auto$ cd ansible && ansible-playbook 07_generer_configs.yml && cd ..
(venv) auto$ pytest -v tests/batfish
tests/batfish/test_configs.py::test_configurations_generees PASSED
tests/batfish/test_configs.py::test_pas_d_erreur_d_analyse PASSED
tests/batfish/test_configs.py::test_references_definies PASSED
tests/batfish/test_configs.py::test_adresses_uniques PASSED
tests/batfish/test_configs.py::test_sessions_ospf PASSED
tests/batfish/test_configs.py::test_visiteurs_joignent_le_coeur PASSED
tests/batfish/test_configs.py::test_acces_d_administration[10.0.99.20-PERMIT] PASSED
tests/batfish/test_configs.py::test_acces_d_administration[10.3.30.10-DENY] PASSED
```

Batfish construit un **modèle** du réseau à partir des seuls fichiers de configuration : il calcule les adjacences, les tables de routage et les chemins comme le feraient les équipements. Les tests vérifient que les fichiers sont lisibles (pas d'erreur d'analyse), que tout ce qui est référencé existe (une ACL appliquée mais jamais définie, par exemple), qu'aucune adresse n'est en double, que les sessions OSPF peuvent s'établir, qu'un hôte du VLAN 30 atteint le cœur, et que l'ACL d'administration n'autorise que le réseau d'administration.

### Tâche 4

```
FAILED tests/batfish/test_configs.py::test_sessions_ospf
AssertionError:   Interface        Remote_Interface   Session_Status
0  r1[Ethernet0/1]  r2[Ethernet0/0]    AREA_MISMATCH
1  r2[Ethernet0/0]  r1[Ethernet0/1]    AREA_MISMATCH
...
```

Les deux extrémités d'un lien doivent être dans la même zone : Batfish le voit **sans aucun équipement**, avant que l'agence 2 ne perde son routage.

### Tâche 5

`test_adresses_uniques` échoue : `10.3.20.254` appartient à `r3[Ethernet0/1.20]` et `r3[Ethernet0/1.30]`. NetBox l'aurait d'ailleurs signalé si l'unicité était imposée (option `ENFORCE_GLOBAL_UNIQUE`, ou par VRF). Une modification de NetBox ne déclenche **pas** la chaîne : elle n'est pas un commit. Il faut une règle d'événement (*event rule*) dans NetBox, qui appelle l'API de Gitea pour lancer le *workflow* (`workflow_dispatch`), ou une exécution planifiée qui génère et teste chaque nuit.

## Partie 3 : vérifier après avoir déployé

### Tâche 6

```
(venv) auto$ pyats diff avant apres
|  1 files changed
|  Diff can be found at ./diff_interface_iosxe_cli_SW1_ops.txt
--- avant/interface_iosxe_cli_SW1_ops.txt
+++ apres/interface_iosxe_cli_SW1_ops.txt
 info:
  Ethernet0/3:
-  enabled: True
+  enabled: False
-  oper_status: up
+  oper_status: down
```

`pyats learn` interroge chaque équipement et enregistre un modèle structuré (indépendant de l'OS) de chaque fonction ; `pyats diff` compare deux photographies : on voit exactement ce qu'un changement a modifié, et seulement cela.

### Tâche 7

```
  OK    R1 : 2 voisin(s) OSPF FULL, 2 attendu(s)
  OK    R2 : 1 voisin(s) OSPF FULL, 1 attendu(s)
  OK    R3 : 1 voisin(s) OSPF FULL, 1 attendu(s)
  OK    R3 : le VLAN 30 joint le cœur (ping depuis 10.3.30.254)
  OK    SW1 : VLAN 30 present
  OK    SW1 : Ethernet0/3 dans le VLAN 30

0 echec(s)
```

Un analyseur Genie transforme la sortie d'une commande en dictionnaire : le test porte sur des **données** (état d'un voisin, liste des ports d'un VLAN), pas sur une mise en page qui change avec les versions. Il ne reste un texte brut que pour le *ping*, dont le résultat tient en une ligne stable.

## Partie 4 : la chaîne

### Tâche 8

[`reseau.yml`](configs/solution/AUTO/netcorp-reseau/.gitea/workflows/reseau.yml) : une tâche `verifier` (récupération du code, `yamllint`, syntaxe Ansible, génération, Batfish) sur chaque demande de fusion et chaque fusion ; une tâche `deployer` (photographie, Ansible, `verifier.py`, comparaison) seulement après une fusion sur `main`. Les secrets sont injectés en variables d'environnement, le coffre-fort est écrit dans le conteneur, qui disparaît à la fin de la tâche.

L'image locale `netcorp-ci` contient tous les outils : aucune installation à chaque exécution, et aucune dépendance à Internet pendant un déploiement. Le réseau de l'hôte (`network: host`) donne au conteneur l'accès à NetBox, Batfish, Gitea et aux équipements.

### Tâche 9

La tâche `verifier` échoue à l'étape « Analyser les configurations avec Batfish » ; le journal de la tâche montre le test `test_sessions_ospf` et ses `AREA_MISMATCH`. La protection de branche interdit la fusion tant que la chaîne est rouge.

### Tâche 10

Chaîne verte sur la demande ; après la fusion, la tâche `deployer` applique la ligne sur les quatre équipements (`--diff` l'affiche), `verifier.py` passe, et `pyats diff` ne montre **aucune** différence sur les interfaces et OSPF : le changement n'a touché que ce qu'il devait toucher.

### Tâche 11

**Avant** : syntaxe, style, cohérence des données, analyse du modèle (Batfish), simulation (`--check --diff`) ; tout ce qui peut échouer sans toucher au réseau. **Après** : état réel (voisins, interfaces, VLAN), tests de bout en bout (*ping*, accès), comparaison avec l'état d'avant. Retour arrière : redéployer la version précédente (`git revert` puis la même chaîne), ou restaurer les configurations sauvegardées avant le déploiement (à ajouter à la tâche `deployer`), ou, sur IOS-XE, `configure replace` avec la sauvegarde. Le plus sûr est un retour **automatique** quand la vérification échoue.

## Réponses aux questions d'entretien

1. L'historique de chaque changement (qui, quoi, pourquoi), la relecture par un pair, le retour à une version précédente, et le point de départ des tests automatiques.
2. Il modélise le réseau à partir des configurations pour vérifier le routage, le filtrage et la cohérence avant déploiement ; il ne voit pas l'état réel (pannes, voisins inattendus, bogues logiciels, ce qui n'est pas configuré).
3. pyATS se connecte aux équipements, Genie en structure l'état (analyseurs, modèles) : vérifications et comparaisons après un changement, ou surveillance de l'état.
4. Demande de fusion, contrôles (style, syntaxe), génération, analyse, revue, fusion, déploiement, vérification, et retour arrière si besoin.
5. Dans le gestionnaire de secrets de la plateforme (secrets du dépôt) ou un coffre dédié ; jamais dans le dépôt, même chiffrés sans contrôle d'accès.
6. Un environnement de test fidèle, un déploiement progressif (un site d'abord), une vérification automatique et un retour arrière automatique.
