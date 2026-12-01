# Solution · Lab 3.25 · Programmabilité à l'échelle : transactions NETCONF et RESTCONF en parallèle

> Sorties abrégées, données à titre indicatif.

## Partie 1 : la base candidate

### Tâche 1

```
(venv) auto$ python3 01_capacites.py
R1    602 capacites  candidate=NON  validate=NON  confirmed-commit=NON  rollback-on-error=oui
...
R1(config)# netconf-yang feature candidate-datastore
(venv) auto$ python3 01_capacites.py
R1    605 capacites  candidate=oui  validate=oui  confirmed-commit=oui  rollback-on-error=oui
R2    605 capacites  candidate=oui  validate=oui  confirmed-commit=oui  rollback-on-error=oui
R3    605 capacites  candidate=oui  validate=oui  confirmed-commit=oui  rollback-on-error=oui
```

L'activation redémarre le service NETCONF du routeur (sessions coupées quelques secondes).

### Tâche 2

Avec la base candidate, IOS-XE n'accepte plus d'`edit-config` vers `running` en NETCONF : toute modification se prépare dans `candidate`, se valide (`validate`), puis se publie (`commit`). C'est ce qui rend possibles les transactions : la configuration active ne change qu'au `commit`, d'un seul coup.

### Tâche 3

```python
>>> from outils import netconf
>>> m = netconf("10.255.0.1")
>>> m.lock("candidate")
>>> m.edit_config(target="candidate", config=open("modeles/loopback100.xml.j2").read().replace("{{ adresse }}", "10.100.0.1"))
>>> "Loopback" in m.get_config("candidate", filter=("xpath", "/native/interface/Loopback")).xml   # True
>>> "<name>100</name>" in m.get_config("running", filter=("xpath", "/native/interface/Loopback")).xml   # False
>>> m.discard_changes(); m.unlock("candidate")
```

La modification n'existe que dans `candidate` ; `discard-changes` la jette. Le verrou empêche un autre outil (ou une autre session) de modifier la base candidate pendant ce temps.

## Partie 2 : en parallèle

### Tâche 4

```
== NETCONF : sequentiel 6.8 s, parallele 2.4 s
== RESTCONF : sequentiel 3.1 s, parallele 1.2 s
```

L'essentiel du temps est passé à **attendre** (établissement SSH ou TLS, réponse du routeur) : des fils d'exécution en parallèle se recouvrent. À 500 routeurs : de l'ordre de 20 minutes en séquentiel, une à deux minutes avec 20 fils. Les limites : le collecteur (mémoire, descripteurs, CPU du chiffrement), les serveurs d'authentification (TACACS+ sollicité 500 fois en même temps), les plans de contrôle des routeurs (si tous les routeurs d'un site redémarrent un service en même temps, par exemple). On borne le nombre de travailleurs (`max_workers`).

## Partie 3 : la transaction

### Tâche 5

```
== 1. Verrou de la base candidate
  R1 : verrou OK
  R2 : verrou OK
  R3 : verrou OK
== 2. Modification et validation dans la base candidate
  R1 : preparation OK
  R2 : preparation OK
  R3 : preparation ECHEC (invalid value for: address in /native/interface/Loopback[name='100']/ip/address/primary)
== Echec : abandon de la transaction PARTOUT (discard-changes)
  R1 : abandon OK
  R2 : abandon OK
  R3 : abandon OK
```

R1 et R2 n'avaient modifié que leur base **candidate** : rien n'était publié. L'échec d'un seul routeur provoque l'abandon partout, avant la moindre modification de la configuration active. C'est le principe du *two-phase commit* : préparer et valider partout, puis publier partout.

### Tâche 6

```
== 3. Commit confirme (60 s) sur tous les routeurs
== 4. Verification de bout en bout : AUTO joint chaque Loopback100
== 5. Confirmation sur tous les routeurs
  R1 : confirmation OK
  ...
```

Sans confirmation, chaque routeur serait revenu à son état précédent au bout de 60 secondes. `persist` donne un identifiant à la transaction : la confirmation (ou l'annulation) peut venir d'une **autre** session, ce qui protège aussi contre la perte de la session du script.

### Tâche 7

Les `Loopback100` apparaissent, puis disparaissent seules au bout de 60 secondes (le routeur annule le *commit* confirmé non confirmé et journalise le retour arrière). C'est la protection classique contre la modification qui coupe l'accès : une ACL ou une route d'administration fausse coupe le script, qui ne peut plus confirmer ; le routeur revient de lui-même à l'état où il était joignable.

### Tâche 8

Le second script échoue à l'étape 1 (`lock-denied` : la base candidate est verrouillée par la session du premier) et s'arrête sans rien toucher : deux transactions ne peuvent pas se croiser.

## Partie 4 : RESTCONF à l'échelle

### Tâche 9

```
(venv) auto$ python3 04_restconf_descriptions.py
R1 : GigabitEthernet2, GigabitEthernet3
R2 : GigabitEthernet1
R3 : GigabitEthernet1
(venv) auto$ python3 04_restconf_descriptions.py
R1 : rien a changer
R2 : rien a changer
R3 : rien a changer
```

Le script lit la valeur actuelle avant d'écrire : la seconde exécution ne modifie rien. `PATCH` sur la feuille `description` ne touche **que** la description ; un `PUT` sur l'interface remplacerait toute la ressource : adresse, état, tout ce qui n'est pas dans le corps de la requête serait supprimé. Le nouvel essai sur les codes 409 et 503 couvre un routeur momentanément occupé (verrou, validation en cours).

### Tâche 10

Il manque : une journalisation structurée (qui, quoi, résultat par équipement), la reprise après interruption (où en était la transaction ?), le découpage en lots (un site, puis les autres), une durée de verrou maîtrisée (ne pas verrouiller 500 routeurs pendant une heure), des tests après déploiement plus complets que le *ping*, et une source de vérité pour les données. Nornir apporte l'inventaire, le parallélisme et la gestion des résultats en Python ; NSO apporte de vraies transactions réseau (modèle de service, retour arrière global) ; Catalyst Center apporte des modèles et des processus de déploiement gérés.

## Réponses aux questions d'entretien

1. À préparer et valider une modification sans toucher à la configuration active, puis à la publier d'un coup.
2. Une publication provisoire, annulée automatiquement si elle n'est pas confirmée à temps ; `persist` permet de confirmer ou d'annuler depuis une autre session.
3. Verrouiller, préparer et valider partout, publier partout en *commit* confirmé, vérifier, puis confirmer partout ; au moindre échec, abandonner ou annuler partout.
4. NETCONF pour les transactions (bases, verrous, validation, *commit* confirmé) ; RESTCONF pour des lectures et des modifications simples, ciblées, depuis n'importe quel langage HTTP.
5. Parce que le temps est surtout de l'attente réseau ; jusqu'à la limite du collecteur, des serveurs d'authentification et des équipements.
6. Une écriture qui produit le même résultat si on la répète : comparer avant d'écrire, et écrire seulement la ressource visée (`PATCH` ciblé).
