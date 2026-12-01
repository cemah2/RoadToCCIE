# Solution · Lab 3.21 · NetBox, source de vérité du réseau

> Sorties abrégées, données à titre indicatif. Les écrans de NetBox changent d'une version à l'autre ; le modèle reste le même.

## Partie 1 : le modèle de données

### Tâche 1

L'ordre est imposé par les dépendances : un **équipement** exige un site, un type (qui exige un fabricant) et un rôle ; la plateforme est facultative mais indispensable plus tard pour les outils (elle dit à Ansible quel système parle l'équipement). On crée donc : site, fabricant, type (avec ses gabarits), rôle, plateforme, puis l'équipement.

À la création de R3, NetBox **instancie** les gabarits du type : R3 naît avec ses quatre interfaces `Ethernet0/0` à `Ethernet0/3`. Les interfaces virtuelles (loopbacks, sous-interfaces, SVI) n'existent pas dans le matériel : on les ajoute à l'équipement.

### Tâche 2

L'adresse `10.255.0.3/32` est **assignée** à l'interface `Loopback0`, puis choisie comme adresse principale de l'équipement (champ `primary_ip4`) : c'est elle que les outils utiliseront pour s'y connecter. Dans l'IPAM, un **préfixe** est un réseau (`10.3.10.0/24`), une **plage** (*IP range*) un intervalle d'adresses dans un préfixe (un pool DHCP, par exemple), une **adresse** une adresse précise avec son masque, généralement rattachée à une interface.

## Partie 2 : l'API

### Tâche 3

```
$ export NETBOX_TOKEN=0123456789abcdef0123456789abcdef01234567
$ curl -s -H "Authorization: Token $NETBOX_TOKEN" http://127.0.0.1:8000/api/dcim/devices/ | jq '.count, .results[].name'
1
"R3"
$ curl -s -X POST -H "Authorization: Token $NETBOX_TOKEN" -H "Content-Type: application/json" \
    -d '{"prefix": "10.0.12.0/30", "description": "Liaison R1 - R2", "status": "active"}' \
    http://127.0.0.1:8000/api/ipam/prefixes/ | jq '.id, .prefix'
```

La documentation interactive de l'API est intégrée : `/api/docs/` (OpenAPI), et l'API se parcourt dans un navigateur à partir de `/api/`. Selon la version, le jeton s'envoie en `Token` ou en `Bearer` : l'écran de création du jeton l'indique.

### Tâche 4

```
(venv) auto$ python3 peupler_netbox.py
== Organisation
  + site Siege
  + site Agence 2
  ...
Bilan : 61 cree(s), 3 modifie(s), 9 inchange(s)
(venv) auto$ python3 peupler_netbox.py
...
Bilan : 0 cree(s), 0 modifie(s), 73 inchange(s)
```

L'idempotence vient de la fonction `synchroniser` : pour chaque objet, elle **cherche** d'abord (par une clé stable : le *slug*, le nom, le couple site et VLAN…), crée seulement s'il manque, et ne met à jour que les champs qui diffèrent de l'état voulu. Les objets créés à la main en partie 1 sont repris sans doublon. Un script qui crée sans chercher échouerait à la seconde exécution (contraintes d'unicité), ou créerait des doublons là où il n'y en a pas (adresses).

### Tâche 5

Le chemin de câbles (*trace*) de SW1 Ethernet0/0 mène à R3 Ethernet0/1. L'interface est en mode `tagged`, VLAN natif 99, VLAN 10 et 20 autorisés. Les préfixes de l'agence 3 affichent leur utilisation : `10.3.10.0/24` contient une seule adresse documentée (la passerelle), alors que le DHCP de R3 en distribue d'autres : NetBox ne voit que ce qu'on lui dit.

## Partie 3 : les données de configuration

### Tâche 6

Le contexte rendu de R3 est la fusion de tous les contextes qui s'appliquent à lui, par ordre de poids. Un contexte `ntp-agence-3` de poids 2000, limité au site `Agence 3`, avec `{"ntp": ["10.255.0.3"]}` : le contexte rendu de SW1 (site `Agence 3`) a `ntp: [10.255.0.3]`, ses autres clés viennent de `standard-netcorp` ; celui de R1 (site `Siege`) est inchangé. La fusion se fait clé par clé : une liste est **remplacée**, pas complétée.

## Partie 4 : le réseau réel contre la source de vérité

### Tâche 7

```
(venv) auto$ python3 controle_ecarts.py

== R1 (10.255.0.1) : 0 ecart(s)

== R2 (10.255.0.2) : 1 ecart(s)
  Loopback1          interface non documentee   ip 10.255.1.2/32, « test »

== R3 (10.255.0.3) : 1 ecart(s)
  Ethernet0/1.20     description                reseau « IMPRIMANTES ET COPIEURS » / NetBox « IMPRIMANTES »

== SW1 (10.3.99.11) : 0 ecart(s)

Total : 2 ecart(s)
```

### Tâche 8

- `Loopback1` de R2 : un reste de test, sans ticket ni usage. Le réseau a tort : on la supprime sur R2 (`no interface Loopback1`).
- Description de R3 : le standard de nommage veut le nom du VLAN, `IMPRIMANTES`. Le réseau a tort : on remet la description. Si l'équipe avait décidé de renommer le VLAN, c'est NetBox (le fichier YAML, puis le script) qu'il aurait fallu changer, **avant** le réseau.

Pour que les écarts ne réapparaissent pas : toute modification passe d'abord par la source de vérité, puis est déployée par l'outil (lab 3.22) ; le contrôle des écarts tourne chaque nuit et ouvre un ticket s'il trouve quelque chose ; les accès manuels en écriture sur les équipements deviennent l'exception, tracée.

### Tâche 9

La **source de vérité** décrit l'état **voulu** : ce que le réseau doit être (adresses, VLAN, câblage prévu). Une **source d'enregistrement** constate l'état **réel** à un instant (inventaire découvert, configurations sauvegardées). Ce sont les humains (et les processus de changement) qui écrivent dans NetBox ; les outils y lisent et, au plus, y enregistrent des faits constatés (numéros de série). Une fois l'automatisation en place, on ne modifie plus à la main les objets qui génèrent la configuration… sur les équipements : c'est NetBox qu'on modifie.

## Réponses aux questions d'entretien

1. La configuration dit ce que le réseau **est**, pas ce qu'il **doit** être : une erreur s'y installe comme une vérité. Une source de vérité unique évite les copies divergentes dans chaque outil, et permet de contrôler le réseau.
2. DCIM : l'infrastructure physique et logique (sites, baies, équipements, interfaces, câbles, alimentation). IPAM : l'adressage (agrégats, préfixes, plages, adresses, VLAN, VRF).
3. Un gabarit d'interface décrit les ports d'un type d'équipement, instanciés à la création de chaque équipement. Un contexte de configuration est un ensemble de données JSON rattaché à des équipements selon des critères (site, rôle, plateforme…), fusionné par poids.
4. Chercher par une clé stable avant de créer, comparer avant de modifier, et ne jamais supposer l'état de départ.
5. Décider qui a raison, corriger du bon côté, et corriger le processus qui l'a produit.
6. Jetons par outil avec des droits minimaux (lecture seule pour l'inventaire), HTTPS, expiration des jetons, journalisation des modifications (*changelog*).
