# Solution · Lab 2.37 · Python et Netmiko : inventaire, sauvegarde, déploiement et conformité

> Les scripts complets sont dans [`configs/solution/LNX1/automatisation/`](configs/solution/LNX1/automatisation/). Sorties abrégées, données à titre indicatif.

```
lnx1$ source ~/netcorp-auto/bin/activate
lnx1$ export NETCORP_USER=admin
lnx1$ read -rs NETCORP_PASS && export NETCORP_PASS
```

`read -s` évite que le mot de passe apparaisse à l'écran et dans l'historique du terminal.

## Partie 1 : premiers pas

### Tâche 1

[`inventaire.yaml`](configs/solution/LNX1/automatisation/inventaire.yaml) et [`commun.py`](configs/solution/LNX1/automatisation/commun.py). Séparer les **données** (l'inventaire) du **code** (les scripts) permet d'ajouter un équipement sans toucher au code, et de faire relire l'inventaire par quelqu'un qui ne programme pas.

### Tâche 2

```
lnx1$ python 01_premier_contact.py
Invite : R1#
Sortie brute (texte), premiere ligne : Cisco IOS Software [IOSXE], Linux Software (X86_64BI_LINUX-ADVENTERPRISEK9-M), Version 17.15.1, RELEASE SOFTWARE (fc4)
Sortie analysee (liste de dictionnaires) :
  software_image       X86_64BI_LINUX-ADVENTERPRISEK9-M
  version              17.15.1
  hostname             R1
  uptime               2 hours, 14 minutes
  ...
```

`send_command()` renvoie une **chaîne** (`str`) ; avec `use_textfsm=True`, une **liste de dictionnaires** (`list` de `dict`), une entrée par « enregistrement » de la sortie. Si aucun modèle ne correspond (sortie inhabituelle, comme celle d'IOL), c'est de nouveau une chaîne : d'où les `isinstance()` dans les scripts.

## Partie 2 : inventaire et sauvegarde

### Tâche 3

```
lnx1$ python 02_inventaire.py
R1    10.255.0.1      17.15.1, 4 interfaces actives
R2    10.255.0.2      17.15.1, 2 interfaces actives
R3    10.255.0.3      17.15.1, 3 interfaces actives
SW1   10.3.99.11      injoignable
lnx1$ head -3 inventaire.csv
nom,adresse,version,uptime,interfaces_actives,erreur
R1,10.255.0.1,17.15.1,2 hours 16 minutes,4,
R2,10.255.0.2,17.15.1,2 hours 16 minutes,2,
```

Les exceptions de Netmiko (`NetmikoTimeoutException`, `NetmikoAuthenticationException`) sont interceptées **par équipement** : une panne n'arrête pas l'inventaire, elle y est consignée.

### Tâche 4

```
lnx1$ time python 02_inventaire.py      (séquentiel)
real    0m24.8s
lnx1$ time python 02_inventaire.py      (ThreadPoolExecutor, 4 fils)
real    0m7.1s
```

Le script passe presque tout son temps à **attendre** les équipements (réseau, SSH). Le GIL n'empêche qu'une exécution simultanée de code Python ; pendant une attente d'entrée-sortie, il est relâché, et les autres fils avancent. Pour un travail de calcul, il faudrait des processus.

### Tâche 5

```
lnx1$ python 03_sauvegarde.py
== R2 : sauvegardes/R2/20261130-153012.cfg
--- 20261130-152841.cfg
+++ 20261130-153012.cfg
@@ -18,7 +18,7 @@
 interface Ethernet0/0
- description Vers R1
+ description Vers R1 (lien principal)
  ip address 10.0.12.2 255.255.255.252
== R3 : sauvegardes/R3/20261130-153014.cfg
   aucune modification
```

Sans le filtre `IGNORER`, chaque sauvegarde différerait de la précédente (date de dernière modification, `ntp clock-period`), et la vraie modification serait noyée.

## Partie 3 : déploiement et conformité

### Tâche 6

```
lnx1$ python 05_conformite.py; echo "code $?"
NON CONFORME  R1    Banniere de connexion
NON CONFORME  R2    SSH seulement sur les lignes VTY
NON CONFORME  R2    Chiffrement des mots de passe
NON CONFORME  R2    Banniere de connexion
NON CONFORME  R3    Journaux vers le serveur Syslog
NON CONFORME  R3    Banniere de connexion
NON CONFORME  SW1   Banniere de connexion
7 ecart(s). Rapport : conformite.json
code 1
```

Les trois écarts cachés : **R2** accepte Telnet et n'a pas `service password-encryption` ; **R3** n'envoie pas ses journaux. La bannière manque partout (le standard est nouveau). Chaque règle dit ce qui doit être présent ou absent ; l'expression `^ transport input .*telnet` (avec l'espace) ne cherche qu'à l'intérieur d'une section `line`.

### Tâche 7

```
lnx1$ python 04_deploiement.py --equipement R2
== R2
   banner login ^Acces reserve au personnel autorise de NetCorp.^
   service password-encryption
   logging host 10.0.99.20
   ntp server 10.255.0.1
   line vty 0 4
    transport input ssh

Simulation seulement : relance avec --appliquer pour envoyer la configuration.
lnx1$ python 04_deploiement.py --appliquer
...
lnx1$ python 05_conformite.py; echo "code $?"
0 ecart(s). Rapport : conformite.json
code 0
```

Garde-fous : la simulation par défaut, la possibilité de viser un seul équipement (`--equipement`), `StrictUndefined` (une variable absente de l'inventaire fait échouer le rendu au lieu de produire une ligne vide), et une sauvegarde (tâche 5) **avant** tout déploiement. Le modèle est **idempotent** : le relancer ne change rien.

### Tâche 8

```
lnx1$ python 06_sante_ospf.py; echo "code $?"
OK       R1    2/2 voisin(s) FULL
OK       R2    1/1 voisin(s) FULL
OK       R3    1/1 voisin(s) FULL
code 0

(lien R1–R3 coupé côté R3)
lnx1$ python 06_sante_ospf.py; echo "code $?"
ANOMALIE R1    1/2 voisin(s) FULL
OK       R2    1/1 voisin(s) FULL
ERREUR R3 : NetmikoTimeoutException
code 1
```

R3 n'est plus joignable : sa seule route vers LNX1 passait par ce lien. Le script le signale au lieu de planter.

### Tâche 9

- **Intégration continue** : à chaque modification proposée dans le dépôt Git (inventaire, modèles), la chaîne exécute la génération en simulation, puis, sur un lab ou après déploiement, `05_conformite.py`. Le code de retour non nul fait échouer l'étape, et `conformite.json` est conservé comme artefact.
- **Avec agent** : un logiciel installé sur chaque machine gérée, qui contacte un serveur et applique l'état voulu (Puppet, Chef). **Sans agent** : l'outil se connecte avec les accès existants (SSH, API) et pousse les changements (Ansible, Netmiko, Nornir).
- Les équipements réseau n'acceptent généralement pas d'agents tiers, mais offrent tous SSH, et de plus en plus NETCONF, RESTCONF ou gNMI : le modèle sans agent s'impose.

## Réponses aux questions d'entretien

1. Pour isoler les bibliothèques et leurs versions de celles du système et des autres projets, et pouvoir reproduire l'environnement (`requirements.txt`).
2. Une liste pour une collection ordonnée d'éléments de même nature (les équipements, les voisins) ; un dictionnaire pour accéder à des valeurs par un nom (les attributs d'un équipement, les résultats par équipement).
3. Il finit dans Git, dans les sauvegardes, dans l'historique : il est vite connu de tous et ne change jamais. Variables d'environnement, coffre-fort (Vault), ou saisie au lancement.
4. Une bibliothèque qui transforme une sortie texte en données à l'aide de modèles. Des données structurées se comparent, se filtrent et s'exportent ; du texte, il faut le relire.
5. Simulation par défaut, ciblage progressif (un équipement, puis un site), sauvegarde avant, modèles idempotents, vérifications automatiques après, et possibilité de retour arrière.
6. Avec agent, un logiciel tourne sur chaque élément géré ; sans agent, l'outil utilise les accès standard (SSH, API) depuis un poste central.
