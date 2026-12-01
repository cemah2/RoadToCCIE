# Module M.01 · Documenter un réseau : schémas, plans d'adressage, NetBox

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 4 h (plus le temps d'installation de NetBox) |
| **Blueprint** | Métier ; CCNA 2.3 (CDP et LLDP) ; ENCOR 6.7 (outils d'automatisation) |
| **Prérequis** | Tome 1 (commutation, routage, DHCP, NAT) ; le lab 3.21 (NetBox) aide pour la partie 6, sans être indispensable |
| **Technologies** | Découverte par CDP, tables ARP et MAC, `show` de référence, conventions de nommage et de description, schémas physique et logique, plan d'adressage, NetBox (DCIM et IPAM), découverte automatique avec Netmiko |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Découverte par CDP · tables ARP et MAC · `show` de référence · conventions de nommage et de description · schémas physique et logique · plan d'adressage · NetBox (DCIM et IPAM) · découverte automatique avec Netmiko
> - **Points du blueprint** : Métier ; CCNA 2.3 (CDP et LLDP) ; ENCOR 6.7 (outils d'automatisation)
> - **Avant de commencer** : Tome 1 (commutation, routage, DHCP, NAT) ; le lab 3.21 (NetBox) aide pour la partie 6, sans être indispensable
> - **Au programme** : 13 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 35 min · P2 ≈ 1 h 15 · P3 ≈ 20 min · P4 ≈ 35 min · P5 ≈ 20 min · P6 ≈ 35 min · P7 ≈ 20 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Automatisation](../../docs/fiches/automatisation.md) · [Adressage et routage statique](../../docs/fiches/routage-statique.md) · [Pratiques métier](../../docs/fiches/depannage.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Lundi, 9 h. Tu arrives au **cabinet Durand** pour reprendre le réseau. Marc, le prestataire qui l'a monté et entretenu pendant huit ans, est parti à la retraite ; il ne reste de lui qu'un mot de passe « qui marche partout » (`admin` / `durand`, même mot de passe pour l'enable) et un vieux schéma faux, griffonné au dos d'une facture.

M. Durand, le gérant, te donne trois choses :

- l'accès au **poste d'administration ADMIN**, branché au premier étage (Ubuntu Server, adresse `10.10.99.10`) ;
- la facture de l'opérateur : contrat `FIBRE-PRO 12345`, une adresse publique `198.51.100.2` pour le siège, une autre pour l'annexe ;
- une échéance : **un dossier réseau complet d'ici vendredi**. Le second opérateur doit être raccordé dans quinze jours (module M.02) et le prestataire qui s'en chargera demande « le plan d'adressage et les schémas à jour ».

Ce qu'il sait du réseau tient en une phrase : « il y a le siège, sur deux étages, et l'annexe, qui passe par Internet ; et il y a un petit boîtier quelque part à l'accueil, je crois. »

## Objectifs

- Découvrir un réseau inconnu avec méthode, depuis un seul point d'entrée.
- Localiser les terminaux, y compris ceux qui ne disent rien.
- Produire les deux schémas qui comptent (physique et logique) et un plan d'adressage exploitable.
- Définir et appliquer des conventions de nommage et de description.
- Faire de NetBox la référence, et savoir pourquoi la documentation se périme.

## Règle du jeu

**Fais comme si tu ne voyais pas le schéma EVE.** Dans la vraie vie, personne ne te le donne : tout part de la console d'ADMIN. Ne regarde ni le schéma de ce module ni les noms des nœuds EVE (ce sont les noms que la solution choisit) avant d'avoir fait ton propre schéma. Le schéma complet est dans la [solution](SOLUTION.md).

<!-- labgen:resources:start -->
**13 nœuds** : 2 × Routeur opérateur (IOL-XE), 2 × Routeur IOL-XE 17.15, 4 × PC virtuel (VPCS), 1 × Switch L3 IOL-L2-XE 17.15, 3 × Switch IOL-L2-XE 17.15, 1 × Ubuntu Server 24.04  
**RAM estimée** : ~5.9 Go · Fichier EVE : [`eve/Lab-M-01-M01-Documenter.zip`](eve/Lab-M-01-M01-Documenter.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

ADMIN a 8 Go de RAM et 4 vCPU pour NetBox (en plus de l'estimation ci-dessus). Relie le Cloud0 d'EVE à un réseau qui sort sur Internet.

## Mise en place

1. Importe [`eve/Lab-M-01-M01-Documenter.zip`](eve/Lab-M-01-M01-Documenter.zip) et démarre tous les nœuds.
2. Sur ADMIN, connecte-toi avec les identifiants de l'image EVE, copie [`configs/initial/ADMIN/preparation-admin.sh`](configs/initial/ADMIN/preparation-admin.sh) et lance-le : réseau, outils, Python, NetBox. Il affiche à la fin la commande qui crée le compte administrateur de NetBox.
3. Les PC obtiennent leur adresse par DHCP au démarrage. Sur chacun (PC-COMPTA, PC-ACCUEIL, PC-ANNEXE), vérifie avec `show ip`, puis fais un `ping 8.8.8.8` pour qu'ils apparaissent dans les tables du réseau. L'imprimante, elle, ne fait rien : c'est le principe.

## Tâches

### Partie 1 : le point d'entrée

**Tâche 1.** Depuis ADMIN, sans te connecter à aucun équipement : quelle est ta passerelle ? Quelle est son adresse MAC ? Que t'apprend `nmap -sn 10.10.99.0/24` sur le VLAN d'administration ? Note les adresses trouvées.

**Tâche 2.** Connecte-toi en Telnet à ta passerelle. Avant toute chose, constitue ta « boîte à outils » : la liste des commandes `show` qui répondent à chacune de ces questions, et ce que chacune révèle sur l'équipement en face de toi.

| Question | Commande(s) |
|---|---|
| Qu'est-ce que c'est (modèle, version, numéro de série, depuis quand il tourne) ? | |
| Qui sont ses voisins directs, et par quels ports ? | |
| Quelles adresses IP porte-t-il, sur quelles interfaces ? | |
| Quels VLAN existent, quels ports sont en accès ou en trunk ? | |
| Quelles routes connaît-il, d'où viennent-elles ? | |
| Quels terminaux voit-il (adresses IP, MAC, ports) ? | |
| Quels services rend-il (DHCP, NAT, VPN) ? | |

### Partie 2 : la découverte

**Tâche 3.** De voisin en voisin, découvre **tous** les équipements réseau du cabinet. Pour chacun, note : nom, adresse d'administration, modèle, version, numéro de série, voisins et ports. Combien en trouves-tu ? Lesquels portent le même nom ? Y en a-t-il un qui n'apparaît dans aucune liste de voisins CDP ? Comment l'as-tu trouvé quand même ?

**Tâche 4.** Les terminaux. Trouve sur quel port de quel switch sont branchés PC-COMPTA, PC-ACCUEIL et l'imprimante (`10.10.30.50`). Décris ta méthode pas à pas. Pourquoi l'imprimante n'apparaît-elle d'abord nulle part, et que faut-il faire pour la « réveiller » ?

**Tâche 5.** Le CDP montre aussi un voisin chez l'opérateur, avec son adresse. As-tu le droit de t'y connecter ? Quelle information en tires-tu malgré tout pour ton dossier ?

**Tâche 6.** Automatise. Le script [`decouverte.py`](configs/solution/ADMIN/decouverte/decouverte.py) refait ta découverte par CDP et produit un inventaire et un schéma Mermaid. Copie-le sur ADMIN (ou écris le tien d'abord), lance-le avec ta passerelle comme seule graine, puis compare son résultat au tien. Qu'a-t-il raté, et pourquoi ? Que faut-il lui donner pour qu'il trouve tout ? Pourquoi identifie-t-il les équipements par leur numéro de série plutôt que par leur nom ?

### Partie 3 : les schémas

**Tâche 7.** Dessine deux schémas, avec l'outil de ton choix ([draw.io](https://app.diagrams.net), Mermaid, papier) :

- un **schéma physique** (couches 1 et 2) : chaque équipement, chaque câble avec ses deux noms d'interface, les trunks et les VLAN en accès ;
- un **schéma logique** (couche 3) : les sous-réseaux, les passerelles, les routes, le tunnel, le NAT, les deux accès Internet.

Pourquoi deux schémas plutôt qu'un seul qui dirait tout ? Que mettrais-tu dans la légende ?

### Partie 4 : le plan d'adressage

**Tâche 8.** Construis le plan d'adressage du cabinet : blocs alloués à chaque site, puis un tableau des sous-réseaux (VLAN, nom, sous-réseau, passerelle, plage DHCP et serveur, adresses fixes), puis les liaisons et adresses publiques.

**Tâche 9.** Relève au moins cinq incohérences, oublis ou risques dans ce que tu as découvert (adressage, DHCP, NAT, VLAN, nommage, sécurité, emplacement des équipements). Pour chacun : le constat, le risque, ce que tu proposes. Ne corrige rien pour l'instant, sauf ce que demande la partie 5 : un dossier réseau décrit l'existant, et les corrections passent par des changements (module M.02).

### Partie 5 : les conventions

**Tâche 10.** Propose une convention de nommage des équipements et une convention de description des interfaces. Applique-les sur tous les équipements du cabinet : noms d'hôtes, descriptions de toutes les interfaces en service. Avant de renommer un équipement en production, qu'est-ce qui pourrait casser ?

### Partie 6 : NetBox, la référence

**Tâche 11.** Charge le réseau dans NetBox. Tu peux le saisir à la main pour un équipement (lab 3.21), mais le plus efficace est de remplir un fichier de données et de le charger avec [`peupler_netbox.py`](configs/solution/ADMIN/netbox/peupler_netbox.py) : le format est celui de [`donnees/durand.yaml`](configs/solution/ADMIN/netbox/donnees/durand.yaml). Écris ton propre fichier à partir de tes tâches 3 à 10, puis compare-le à la solution avant de le charger.

**Tâche 12.** Dans NetBox, vérifie : le chemin de câbles de SW-ACCUEIL vers SW-COEUR, les adresses libres dans `10.10.10.0/24`, la plage DHCP de l'annexe, l'imprimante. Qui doit pouvoir modifier NetBox au cabinet, et à quel moment de la vie d'un changement ?

### Partie 7 : le dossier réseau

**Tâche 13.** Remplis le gabarit [`dossier-reseau.md`](../modeles/dossier-reseau.md) pour le cabinet Durand. Il doit permettre à un collègue qui n'a jamais vu le réseau de répondre en cinq minutes à : « l'annexe n'a plus Internet, par où je commence ? »

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Automatisation** ([fiche](../../docs/fiches/automatisation.md))
>   - RESTCONF/NETCONF exigent `ip http secure-server`, `restconf` / `netconf-yang`, un utilisateur **privilège 15** et `aaa authorization exec default local` : l'authentification seule donne un 401 ou un 403 sans détail.
>   - Un *playbook* qui réapplique une configuration n'est idempotent que s'il compare l'état : `ios_config` avec `lines` est idempotent, `ios_command` ne l'est jamais ; `changed` à chaque passage = quelque chose cloche (souvent l'ordre ou les abréviations IOS).
>   - Netmiko : `send_config_set` ne fait pas de `write memory` ; et une commande qui pose une question (`crypto key generate`, `reload`) bloque la lecture sans `expect_string`.
>   - Ne mets **jamais** un secret dans le dépôt : `ansible-vault`, variables d'environnement, `.env` ignoré par Git. Un mot de passe de lab commité sera copié un jour dans une prod.
>   - JSON n'accepte ni commentaires ni virgule finale ; YAML est sensible à l'indentation et `yes`/`no`/`on` sont des booléens (`description: yes` devient `True`) : guillemets dès qu'il y a un doute.
>   - Sur IOS XE, le modèle YANG natif (`Cisco-IOS-XE-native`) change entre versions : un script écrit pour 17.3 peut casser en 17.9 ; valide avec `yang-explorer`/`pyang` et préfère OpenConfig quand il couvre le besoin.
>   - EEM : un applet déclenché par Syslog qui génère lui-même un message Syslog correspondant boucle ; et `action … cli command` a besoin de `enable` puis `configure terminal` explicites.
> - **Adressage et routage statique** ([fiche](../../docs/fiches/routage-statique.md))
>   - Une route statique vers une interface Ethernet sans prochain saut oblige le routeur à faire un ARP pour chaque destination : préfère `ip route … <next-hop>` ou `… <interface> <next-hop>`.
>   - Une route flottante (`ip route … 10`) ne bascule que si la route principale **disparaît** de la table : un lien qui reste up mais ne transmet plus ne déclenche rien (d'où IP SLA et `track`).
>   - Le routage est bidirectionnel : le ping échoue souvent parce que le **retour** n'a pas de route, pas l'aller. `traceroute` depuis les deux extrémités.
>   - `ip route 0.0.0.0 0.0.0.0` n'est pas annoncé par les IGP sans `default-information originate` (OSPF) ou `redistribute static` / route par défaut en EIGRP.
> - **Pratiques métier** ([fiche](../../docs/fiches/depannage.md))
>   - Un schéma sans date ni version n'est pas une documentation : indique la source de vérité (NetBox, Git) et la date de dernière vérification sur le terrain.
>   - Une MOP sans **critères de succès mesurables** et sans point de non-retour ne permet ni de décider de continuer ni de décider de revenir en arrière.
>   - Documenter après coup : la moitié des informations sont oubliées en 48 h ; le journal se remplit pendant l'intervention, pas le lendemain.
>   - Une sortie d'IA ou de forum se **vérifie** sur un lab avant la production : les commandes inventées (ou d'une autre plateforme) ont une syntaxe plausible et ne fonctionnent pas.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Vérification | Résultat attendu |
|---|---|
| Équipements réseau découverts | 6 au cabinet (2 routeurs, 1 switch de cœur, 3 switchs d'accès), plus 1 voisin opérateur non visité |
| Noms en double avant la partie 5 | Deux switchs nommés `Switch` |
| Imprimante | Port d'accès d'un switch d'accès, VLAN 30 |
| `decouverte.py` avec une seule graine | 5 équipements : le routeur de l'annexe manque |
| Après la partie 5 | `show cdp neighbors` sur chaque équipement : noms conformes à la convention ; `show interfaces description` : toutes les interfaces en service décrites |
| Seconde exécution de `peupler_netbox.py` | `0 cree(s), 0 modifie(s)` |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] Équipements réseau découverts → 6 au cabinet (2 routeurs, 1 switch de cœur, 3 switchs d'accès), plus 1 voisin opérateur non visité
> - [ ] Noms en double avant la partie 5 → Deux switchs nommés `Switch`
> - [ ] Imprimante → Port d'accès d'un switch d'accès, VLAN 30
> - [ ] `decouverte.py` avec une seule graine → 5 équipements : le routeur de l'annexe manque
> - [ ] Après la partie 5 → `show cdp neighbors` sur chaque équipement : noms conformes à la convention ; `show interfaces description` : toutes les interfaces en service décrites
> - [ ] Seconde exécution de `peupler_netbox.py` → `0 cree(s), 0 modifie(s)`
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Découverte par CDP · tables ARP et MAC · `show` de référence · conventions de nommage et de description · schémas physique et logique · plan d'adressage · NetBox (DCIM et IPAM) · découverte automatique avec Netmiko.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 3 : l'équipement qu'on ne voit pas</summary>

CDP ne traverse ni un opérateur ni un tunnel. Regarde plutôt les tables de routage : une route statique qui part dans une interface `Tunnel` dit où se trouve l'autre extrémité.
</details>

<details>
<summary>Tâche 4 : suivre une adresse MAC</summary>

Sur la passerelle du VLAN : `show ip arp <adresse>` donne la MAC. Puis, de switch en switch : `show mac address-table address <mac>`. Si le port trouvé est un trunk vers un autre switch, recommence sur ce switch ; si c'est un port d'accès, tu as trouvé.
</details>

<details>
<summary>Tâche 9 : où chercher</summary>

Compare ce qui est configuré et ce qui sert : les VLAN sans ports, les pools DHCP sans clients, les lignes d'ACL qui visent des réseaux qui ne passent jamais par là, les serveurs (DNS, NTP, Syslog) qui manquent, et la façon dont on se connecte aux équipements.
</details>

## Pour aller plus loin

- Active LLDP sur tous les équipements (`lldp run`) et compare ses informations à celles de CDP. Lequel choisirais-tu dans un réseau multi-constructeur ?
- Installe le greffon `netbox-topology-views` : NetBox dessine alors le schéma physique à partir des câbles saisis.
- Écris un script qui compare les descriptions d'interfaces du réseau à celles de NetBox (voir `controle_ecarts.py` du lab 3.21).
- Génère le schéma logique à partir des préfixes de NetBox, au format Mermaid.

## Questions d'entretien

1. Tu arrives dans un réseau sans documentation. Par quoi commences-tu ?
2. Comment trouves-tu le port de switch où est branché un poste dont tu ne connais que l'adresse IP ?
3. Quelle différence entre un schéma physique et un schéma logique ? Que mets-tu dans chacun ?
4. Que contient un bon plan d'adressage ?
5. CDP ou LLDP ? Et faut-il les laisser activés partout ?
6. Pourquoi la documentation d'un réseau est-elle presque toujours fausse, et comment l'éviter ?

## Solution

[SOLUTION.md](SOLUTION.md), les configurations de [`configs/solution/`](configs/solution/) et les outils d'ADMIN : [`decouverte/`](configs/solution/ADMIN/decouverte/) et [`netbox/`](configs/solution/ADMIN/netbox/).
