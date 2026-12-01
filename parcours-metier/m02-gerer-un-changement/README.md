# Module M.02 · Gérer un changement : MOP, fenêtre de maintenance, retour arrière

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h |
| **Blueprint** | Métier ; ENCOR 3.2.b (OSPF), 3.3.b (NAT), 4.4 (IP SLA) ; ENARSI 1.10 |
| **Prérequis** | Module M.01 (le réseau Durand et son dossier) ; labs 1.06 (OSPF), 1.08 (NAT) et 2.11 (PBR et IP SLA) |
| **Technologies** | Demande de changement, procédure pas à pas (MOP), go / no go, point d'arrêt et heure limite, photos avant / après, `configure replace`, migration du statique vers OSPF sans coupure, IP SLA et route suivie, NAT par route-map vers deux opérateurs, test de bascule |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Demande de changement · procédure pas à pas (MOP) · go / no go · point d'arrêt et heure limite · photos avant / après · `configure replace` · migration du statique vers OSPF sans coupure · IP SLA et route suivie · NAT par route-map vers deux opérateurs · test de bascule
> - **Points du blueprint** : Métier ; ENCOR 3.2.b (OSPF), 3.3.b (NAT), 4.4 (IP SLA) ; ENARSI 1.10
> - **Avant de commencer** : Module M.01 (le réseau Durand et son dossier) ; labs 1.06 (OSPF), 1.08 (NAT) et 2.11 (PBR et IP SLA)
> - **Au programme** : 12 tâches, 7 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 40 · P2 ≈ 40 min · P3 ≈ 1 h 00 · P4 ≈ 40 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Pratiques métier](../../docs/fiches/depannage.md) · [IP SLA, routes suivies et PBR](../../docs/fiches/ipsla-pbr.md) · [OSPF](../../docs/fiches/ospf.md) · [NAT / PAT](../../docs/fiches/nat.md) · [Conception et architecture](../../docs/fiches/conception.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le dossier réseau du module M.01 a fait son effet : M. Durand a lu la section des risques. Deux points l'ont convaincu, dont un qu'il a vécu en mars (une journée entière sans Internet, en pleine période fiscale) :

- **un seul accès Internet** : le second opérateur, ISP2, a livré son lien. Son technicien a posé le câble sur le routeur du siège et t'a laissé un bon de livraison : sous-réseau `192.0.2.0/30`, passerelle `192.0.2.1`, ton adresse `192.0.2.2`. Le côté opérateur est configuré ;
- **le routage statique** : tu lui as expliqué que chaque nouveau réseau demande trois modifications à la main ; il veut que ce soit réglé « avant qu'on installe la téléphonie ».

Le cabinet travaille de 8 h à 19 h, y compris le samedi matin en période fiscale. M. Durand t'accorde **une soirée : jeudi, de 20 h à 22 h**, et te demande deux choses : que lundi matin tout marche, et de lui expliquer ce que tu vas faire « avec des mots que je comprends ».

## Objectifs

- Rédiger une demande de changement qui se défend devant un non-technicien.
- Écrire une procédure (MOP) qu'un collègue pourrait suivre sans toi.
- Préparer le retour arrière, le répéter et le chronométrer.
- Migrer d'un routage statique vers OSPF sans coupure.
- Raccorder un second opérateur avec une bascule automatique, et la tester pour de vrai.
- Prouver ce qui a changé, et seulement cela.

## Topologie

![Topologie du module M.02](topology.svg)

<!-- labgen:resources:start -->
**13 nœuds** : 2 × Routeur opérateur (IOL-XE), 2 × Routeur IOL-XE 17.15, 4 × PC virtuel (VPCS), 1 × Switch L3 IOL-L2-XE 17.15, 3 × Switch IOL-L2-XE 17.15, 1 × Ubuntu Server 24.04  
**RAM estimée** : ~5.9 Go · Fichier EVE : [`eve/Lab-M-02-M02-Changement.zip`](eve/Lab-M-02-M02-Changement.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

ADMIN a 4 Go de RAM (pas de NetBox dans ce module). Le lien ISP2 est câblé ; seul le côté opérateur est configuré.

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **ISP1** | Ethernet0/0 | `198.51.100.1/30` | RTR-SIEGE e0/0 |
| **ISP1** | Ethernet0/1 | `198.51.100.5/30` | RTR-ANNEXE e0/0 |
| **ISP1** | Ethernet0/2 | `100.64.0.1/30` | ISP2 e0/1 |
| **ISP1** | Loopback1 | `8.8.8.8/24` | Internet |
| **ISP1** | Loopback2 | `9.9.9.9/32` | Cible de la sonde IP SLA (M.02) |
| **ISP2** | Ethernet0/0 | `192.0.2.1/30` | RTR-SIEGE e0/3 |
| **ISP2** | Ethernet0/1 | `100.64.0.2/30` | ISP1 e0/2 |
| **ISP2** | Loopback1 | `1.1.1.1/24` | Internet (second opérateur) |
| **RTR-SIEGE** | Ethernet0/0 | `198.51.100.2/30` | ISP1 e0/0 |
| **RTR-SIEGE** | Ethernet0/1 | `10.10.255.1/30` | SW-COEUR e0/0 |
| **RTR-SIEGE** | Ethernet0/3 | `192.0.2.2/30` | ISP2 e0/0 |
| **RTR-SIEGE** | Tunnel0 | `10.10.254.1/30` | RTR-ANNEXE tu0 |
| **RTR-ANNEXE** | Ethernet0/0 | `198.51.100.6/30` | ISP1 e0/1 |
| **RTR-ANNEXE** | Ethernet0/1 | `10.20.10.1/24` | PC-ANNEXE eth0 |
| **RTR-ANNEXE** | Tunnel0 | `10.10.254.2/30` | RTR-SIEGE tu0 |
| **PC-ANNEXE** | eth0 | - | RTR-ANNEXE e0/1 |
| **SW-COEUR** | Ethernet0/0 | `10.10.255.2/30` | RTR-SIEGE e0/1 |
| **SW-COEUR** | Ethernet0/1 | - | SW-ETG1 e0/0 |
| **SW-COEUR** | Ethernet0/2 | - | SW-ETG2 e0/0 |
| **SW-COEUR** | Vlan10 | `10.10.10.1/24` | VLAN 10 BUREAUX |
| **SW-COEUR** | Vlan20 | `10.10.20.1/24` | VLAN 20 TELEPHONIE |
| **SW-COEUR** | Vlan30 | `10.10.30.1/24` | VLAN 30 IMPRIMANTES |
| **SW-COEUR** | Vlan99 | `10.10.99.1/24` | VLAN 99 ADMINISTRATION |
| **SW-ETG1** | Ethernet0/0 | - | SW-COEUR e0/1 |
| **SW-ETG1** | Ethernet0/1 | - | PC-COMPTA eth0 |
| **SW-ETG1** | Ethernet0/2 | - | ADMIN e0 |
| **SW-ETG1** | Vlan99 | `10.10.99.11/24` | Administration |
| **SW-ETG2** | Ethernet0/0 | - | SW-COEUR e0/2 |
| **SW-ETG2** | Ethernet0/1 | - | PC-ACCUEIL eth0 |
| **SW-ETG2** | Ethernet0/3 | - | SW-ACCUEIL e0/0 |
| **SW-ETG2** | Vlan99 | `10.10.99.12/24` | Administration |
| **SW-ACCUEIL** | Ethernet0/0 | - | SW-ETG2 e0/3 |
| **SW-ACCUEIL** | Ethernet0/1 | - | IMPRIMANTE eth0 |
| **SW-ACCUEIL** | Vlan99 | `10.10.99.13/24` | Administration |
| **PC-COMPTA** | eth0 | - | SW-ETG1 e0/1 |
| **ADMIN** | e0 | `10.10.99.10/24` | SW-ETG1 e0/2 |
| **ADMIN** | e1 | - | INTERNET (réseau) |
| **PC-ACCUEIL** | eth0 | - | SW-ETG2 e0/1 |
| **IMPRIMANTE** | eth0 | `10.10.30.50/24` | SW-ACCUEIL e0/1 |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe [`eve/Lab-M-02-M02-Changement.zip`](eve/Lab-M-02-M02-Changement.zip) et démarre tous les nœuds. Les équipements sont dans l'état final du module M.01 (noms et descriptions normalisés, routage statique, un seul opérateur).
2. Sur ADMIN, copie et lance [`configs/initial/ADMIN/preparation-admin.sh`](configs/initial/ADMIN/preparation-admin.sh) : réseau, outils, Python, serveur Syslog (il servira en M.04).
3. Sur les trois PC, `show ip` puis `ping 8.8.8.8`.

## Règles du module

- **Rien ne se configure avant la partie 3.** Les parties 1 et 2 se font sur papier et avec des commandes `show`.
- Les routeurs des opérateurs (ISP1, ISP2) ne t'appartiennent pas. Tu n'y touches que pour le test de bascule, en jouant le rôle de l'opérateur, et seulement les commandes prévues par ta procédure.
- La fenêtre de maintenance dure **deux heures** en tout. Note l'heure de début et de fin de chaque étape de la partie 3.

## Tâches

### Partie 1 : préparer

**Tâche 1.** Faut-il faire les deux changements dans la même soirée ? Si oui, dans quel ordre, et que se passe-t-il pour le second si le premier échoue ? Comment les découpes-tu en demandes de changement ?

**Tâche 2.** Rédige la demande de changement (première partie du gabarit [`demande-de-changement.md`](../modeles/demande-de-changement.md)) pour le passage à OSPF : pourquoi, quoi, risques, critères de réussite, critères et heure limite du retour arrière, communication. M. Durand doit pouvoir lire les sections « Pourquoi » et « Quoi » sans te demander de traduction.

**Tâche 3.** Écris la procédure du passage à OSPF (seconde partie du gabarit), avec les commandes exactes. Contraintes : aucune coupure ; tu ne dois à aucun moment perdre ta session d'administration sans l'avoir prévu ; il doit exister un **point d'arrêt** au-delà duquel le retour arrière change de nature.

**Tâche 4.** Même travail (demande et procédure) pour le raccordement d'ISP2 avec bascule automatique : sonde IP SLA vers une adresse de l'opérateur ISP1 (`9.9.9.9`, convenue avec lui), route par défaut suivie, route de secours, NAT vers l'un ou l'autre opérateur selon l'interface de sortie. Ta procédure doit contenir un **test de bascule réel**. Que devient l'annexe pendant une panne d'ISP1 ? Faut-il le dire à M. Durand avant le changement, ou après ?

**Tâche 5.** Rédige le courriel d'annonce aux utilisateurs (cinq lignes au plus) et décide qui prévenir d'autre, et quand.

### Partie 2 : s'outiller et répéter

**Tâche 6.** Le script [`photo.py`](configs/solution/ADMIN/outils/photo.py) relève l'état de tous les équipements (routes, voisins, VLAN, NAT, suivi…) et compare deux relevés en masquant ce qui change tout seul (durées, compteurs). Copie-le sur ADMIN avec [`equipements.yaml`](configs/solution/ADMIN/outils/equipements.yaml), prends deux photos à une minute d'intervalle et compare-les : que doit afficher la comparaison ? Pourquoi masquer les durées ?

**Tâche 7.** Sur RTR-ANNEXE, enregistre la configuration en cours dans un fichier local (`copy running-config unix:repetition.cfg`). Applique le bloc OSPF de ta procédure prévu pour RTR-ANNEXE, puis reviens en arrière avec `configure replace unix:repetition.cfg`, et chronomètre. Que montre `configure replace … list` ? En quoi est-ce plus sûr que de taper les commandes `no` à la main ? Ta répétition t'a-t-elle fait corriger ta procédure ?

### Partie 3 : la fenêtre de maintenance

**Tâche 8.** Il est 20 h. Exécute ta procédure du passage à OSPF, étape par étape, en cochant chaque vérification. Respecte ton point d'arrêt.

**Tâche 9.** Exécute ta procédure du raccordement d'ISP2.

**Tâche 10.** Fais le test de bascule prévu par ta procédure : coupe ISP1 (côté opérateur : `shutdown` de son interface `Ethernet0/0`), observe, mesure le temps d'interruption vu d'un PC du siège, puis rétablis. Vérifie aussi ce que voit l'annexe.

### Partie 4 : clore

**Tâche 11.** Prends les photos « après » et compare-les aux photos « avant ». Toutes les différences sont-elles expliquées par ta procédure ?

**Tâche 12.** Mets à jour ce qui doit l'être (dossier réseau, schémas, NetBox si tu l'as gardé) et envoie à M. Durand un compte rendu de cinq lignes : réussi, réussi avec réserves ou annulé ? Quelles réserves ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Pratiques métier** ([fiche](../../docs/fiches/depannage.md))
>   - Un schéma sans date ni version n'est pas une documentation : indique la source de vérité (NetBox, Git) et la date de dernière vérification sur le terrain.
>   - Une MOP sans **critères de succès mesurables** et sans point de non-retour ne permet ni de décider de continuer ni de décider de revenir en arrière.
>   - Documenter après coup : la moitié des informations sont oubliées en 48 h ; le journal se remplit pendant l'intervention, pas le lendemain.
>   - Une sortie d'IA ou de forum se **vérifie** sur un lab avant la production : les commandes inventées (ou d'une autre plateforme) ont une syntaxe plausible et ne fonctionnent pas.
>   - En entretien, « je ne sais pas, mais voilà comment je le trouverais » vaut mieux qu'une invention : le recruteur teste la méthode autant que la mémoire.
> - **IP SLA, routes suivies et PBR** ([fiche](../../docs/fiches/ipsla-pbr.md))
>   - `ip sla schedule 1 life forever start-time now` : sans la planification, la sonde est définie mais ne s'exécute jamais (`show ip sla statistics` à `0`).
>   - La sonde doit **sortir par le lien surveillé** : précise `source-interface`/`source-ip` et, si besoin, une route statique /32 vers la cible via ce lien, sinon elle emprunte le meilleur chemin et ne détecte rien.
>   - `track 1 ip sla 1 reachability` (et non `state`) pour une sonde ICMP ; et ajoute `delay down 10 up 30` pour éviter le battement.
>   - Une route statique suivie (`ip route … track 1`) disparaît quand le track tombe : la route flottante doit exister avec une distance plus grande, sinon trou noir.
> - **OSPF** ([fiche](../../docs/fiches/ospf.md))
>   - Adjacence bloquée en `EXSTART`/`EXCHANGE` : presque toujours un écart de **MTU** (`ip ospf mtu-ignore` masque le problème, aligne les MTU à la place).
>   - Pas de voisin du tout : zone, `hello`/`dead`, type de réseau, authentification, masque sur un réseau non-broadcast ou sous-réseau différent. `debug ip ospf adj` dit lequel.
>   - Les deux côtés d'un lien doivent avoir le **même type de réseau** (broadcast ↔ point-to-point : voisins FULL mais routes absentes à cause des LSA de type 2 incohérents).
>   - `network 10.0.0.0 0.0.0.255 area 0` utilise un masque **inversé** ; et une interface comptée dans deux `network` prend le premier qui correspond (le plus précis).
> - **NAT / PAT** ([fiche](../../docs/fiches/nat.md))
>   - Sans `ip nat inside` **et** `ip nat outside` sur les bonnes interfaces, la règle existe mais rien n'est traduit : `show ip nat statistics` montre les interfaces.
>   - L'ACL du NAT décrit le trafic à traduire : avec `permit ip any any`, le trafic entre LAN internes passe aussi par le NAT ; exclure les réseaux internes (`deny`) avant le `permit`.
>   - `ip nat inside source list 1 interface e0/0 overload` : sans `overload`, un seul hôte à la fois sort (NAT dynamique un pour un sur une adresse).
>   - Une traduction en cours bloque la suppression de la règle (`%Dynamic mapping in use`) : `clear ip nat translation *` d'abord.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Vérification | Résultat attendu |
|---|---|
| RTR-SIEGE, `show ip ospf neighbor` | Deux voisins `FULL` : SW-COEUR et RTR-ANNEXE |
| Routes statiques restantes | RTR-SIEGE : sonde `9.9.9.9/32`, défaut suivie vers ISP1, défaut de secours en 250 vers ISP2 ; RTR-ANNEXE : sa route par défaut ; SW-COEUR : aucune |
| SW-COEUR, `show ip route 0.0.0.0` | `O*E2` via `10.10.255.1` |
| RTR-SIEGE, `show track 1` | `Up` (ISP1 en service) |
| Test de bascule | Interruption de 30 à 45 s vue de PC-COMPTA, puis sortie par `192.0.2.1` avec traduction vers `192.0.2.2` ; retour sur ISP1 environ une minute après le rétablissement |
| Annexe pendant la panne d'ISP1 | Internet par son propre lien : oui ; accès au siège : non |
| Comparaison des photos | Seules les différences prévues par les deux procédures |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] RTR-SIEGE, `show ip ospf neighbor` → Deux voisins `FULL` : SW-COEUR et RTR-ANNEXE
> - [ ] Routes statiques restantes → RTR-SIEGE : sonde `9.9.9.9/32`, défaut suivie vers ISP1, défaut de secours en 250 vers ISP2 ; RTR-ANNEXE : sa route par défaut ; SW-COEUR : aucune
> - [ ] SW-COEUR, `show ip route 0.0.0.0` → `O*E2` via `10.10.255.1`
> - [ ] RTR-SIEGE, `show track 1` → `Up` (ISP1 en service)
> - [ ] Test de bascule → Interruption de 30 à 45 s vue de PC-COMPTA, puis sortie par `192.0.2.1` avec traduction vers `192.0.2.2` ; retour sur ISP1 environ une minute après le rétablissement
> - [ ] Annexe pendant la panne d'ISP1 → Internet par son propre lien : oui ; accès au siège : non
> - [ ] Comparaison des photos → Seules les différences prévues par les deux procédures
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Demande de changement · procédure pas à pas (MOP) · go / no go · point d'arrêt et heure limite · photos avant / après · `configure replace` · migration du statique vers OSPF sans coupure · IP SLA et route suivie · NAT par route-map vers deux opérateurs · test de bascule.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 3 : l'ordre qui ne coupe rien</summary>

Une route statique a une distance administrative de 1, une route OSPF de 110. Tant que la route statique existe, la route OSPF ne s'installe pas, même si OSPF la connaît. On peut donc activer OSPF partout sans rien changer au trafic, vérifier les voisins et la base, puis retirer les routes statiques une par une : chacune est aussitôt remplacée par la route OSPF.
</details>

<details>
<summary>Tâche 4 : la sonde qui ment</summary>

Si la route par défaut bascule vers ISP2, par où part la sonde vers `9.9.9.9` ? Si elle revient par ISP2 et que la cible répond par ce chemin, le suivi remonte, la route ISP1 revient… alors qu'ISP1 est toujours en panne. Une route hôte vers la cible, par ISP1, empêche la sonde de prendre un autre chemin.
</details>

<details>
<summary>Tâche 4 : le NAT à deux sorties</summary>

Une règle `ip nat inside source list … interface Ethernet0/0 overload` traduit tout vers l'adresse d'ISP1, même ce qui sort par ISP2 (et qu'ISP2 jettera). Une route-map par opérateur, avec `match interface`, choisit l'adresse selon l'interface de sortie.
</details>

## Pour aller plus loin

- Annulation automatique : avec `archive` et `path` configurés, `configure terminal revert timer 5` annule tout seul les modifications si tu ne confirmes pas par `configure confirm` dans les 5 minutes. Idéal quand on risque de perdre l'accès à distance.
- Second tunnel de l'annexe par ISP2 (source `Ethernet0/3` au siège), avec un coût OSPF plus élevé : l'annexe garde le siège pendant une panne d'ISP1. Rédige la demande de changement correspondante.
- Remplace le test de bascule manuel par un script qui coupe, mesure le temps d'interruption et rétablit.

## Questions d'entretien

1. Qu'est-ce qu'une MOP, et que contient une bonne MOP ?
2. Comment migres-tu un réseau du routage statique vers OSPF sans coupure ?
3. Qu'est-ce qui déclenche un retour arrière ? Qui décide ?
4. Changement standard, normal, urgent : quelle différence ?
5. Comment fais-tu basculer automatiquement la sortie Internet d'un site entre deux opérateurs ? Quels sont les pièges ?
6. Raconte un changement qui s'est mal passé. Qu'as-tu changé dans ta façon de faire ensuite ?

## Solution

[SOLUTION.md](SOLUTION.md), les deux demandes de changement remplies ([CHG-2026-014 : OSPF](chg-2026-014-ospf.md), [CHG-2026-015 : ISP2](chg-2026-015-isp2.md)), les configurations de [`configs/solution/`](configs/solution/) et les outils d'ADMIN ([`outils/`](configs/solution/ADMIN/outils/)).
