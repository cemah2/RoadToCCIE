# Lab 1.09 · Listes de contrôle d'accès IPv4

| | |
|---|---|
| **Niveau** | ★★☆☆☆ |
| **Durée estimée** | 2 h 30 |
| **Blueprint** | CCNA v2.0 : 4.6 (configurer et vérifier des ACL) |
| **Prérequis** | Labs 1.05 et 1.06 |
| **Technologies** | ACL standard et étendues, numérotées et nommées, masques génériques (*wildcard*), sens *in* / *out*, placement, numéros de séquence, journalisation, `access-class` sur les lignes VTY, effets de bord sur OSPF |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : ACL standard et étendues · numérotées et nommées · masques génériques (*wildcard*) · sens *in* / *out* · placement · numéros de séquence · journalisation · `access-class` sur les lignes VTY · effets de bord sur OSPF
> - **Points du blueprint** : CCNA v2.0 : 4.6 (configurer et vérifier des ACL)
> - **Avant de commencer** : Labs 1.05 et 1.06
> - **Au programme** : 11 tâches, 8 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 55 min · P2 ≈ 40 min · P3 ≈ 15 min · P4 ≈ 40 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [ACL](../../docs/fiches/acl.md) · [OSPF](../../docs/fiches/ospf.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le réseau fonctionne, mais tout le monde peut tout joindre. La sécurité te transmet une série de règles, de plus en plus précises : isoler un poste du LAN serveurs, n'ouvrir que les services utiles, limiter l'administration des routeurs, puis filtrer ce qui arrive par le cœur de réseau. Chaque règle est l'occasion de faire une erreur classique… et de comprendre pourquoi.

## Objectifs

- Écrire des ACL standard et étendues, numérotées et nommées.
- Choisir l'interface et le sens d'application de chaque ACL.
- Modifier une ACL en place grâce aux numéros de séquence.
- Restreindre l'accès aux lignes VTY.
- Lire les compteurs et les journaux d'une ACL.
- Identifier le trafic de contrôle qu'une ACL peut casser sans prévenir.

## Topologie

![Topologie du lab 1.09](topology.svg)

<!-- labgen:resources:start -->
**8 nœuds** : 3 × PC virtuel (VPCS), 1 × Switch IOL-L2-XE 17.15, 3 × Routeur IOL-XE 17.15, 1 × Serveur simulé (IOL-XE)  
**RAM estimée** : ~3.0 Go · Fichier EVE : [`eve/Lab-1-09-ACL.zip`](eve/Lab-1-09-ACL.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **PC1** | eth0 | `192.168.1.10/24` | SW1 e1/0 |
| **PC2** | eth0 | `192.168.1.20/24` | SW1 e1/1 |
| **SW1** | Ethernet0/0 | - | R1 e0/0 |
| **SW1** | Ethernet1/0 | - | PC1 eth0 |
| **SW1** | Ethernet1/1 | - | PC2 eth0 |
| **R1** | Ethernet0/0 | `192.168.1.254/24` | SW1 e0/0 |
| **R1** | Ethernet0/1 | `10.1.2.1/24` | R2 e0/1 |
| **R1** | Loopback0 | `10.255.0.1/32` | Router-ID, source d'administration |
| **R2** | Ethernet0/0 | `192.168.2.254/24` | SRV1 e0/0 |
| **R2** | Ethernet0/1 | `10.1.2.2/24` | R1 e0/1 |
| **R2** | Ethernet0/2 | `10.2.3.2/24` | R3 e0/2 |
| **R2** | Loopback0 | `10.255.0.2/32` | Router-ID, administration de R2 |
| **SRV1** | Ethernet0/0 | `192.168.2.10/24` | R2 e0/0 |
| **R3** | Ethernet0/0 | `192.168.3.254/24` | PC3 eth0 |
| **R3** | Ethernet0/2 | `10.2.3.3/24` | R2 e0/2 |
| **R3** | Loopback0 | `10.255.0.3/32` | Router-ID |
| **PC3** | eth0 | `192.168.3.10/24` | R3 e0/0 |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-1-09-ACL.zip` et démarre tous les nœuds.
2. Tout est adressé et OSPF tourne entre R1, R2 et R3 : tout le monde joint tout le monde.
3. **SRV1** est un routeur IOL qui joue le rôle de serveur : il écoute en HTTP (TCP 80) et en Telnet (TCP 23).
4. Les lignes VTY des routeurs et de SRV1 acceptent Telnet avec le mot de passe `Cisco!Lab`.

### Tester un port TCP depuis un VPCS

VPCS n'a pas de client Telnet ni de navigateur, mais son `ping` sait ouvrir une connexion TCP :

```
PC2> ping 192.168.2.10 -P 6 -p 80
```

- `Connect 80@192.168.2.10` : le port est joignable et le service répond.
- Une ligne qui commence par `*` avec *ICMP type:3, code:13* (*Communication administratively prohibited*) : **un routeur a filtré le paquet**. L'adresse affichée est celle du routeur qui filtre.
- Un retour avec les drapeaux `<A R>` (RST) : le paquet est bien arrivé, mais aucun service n'écoute sur ce port.
- `timeout` : rien n'est revenu. Les routeurs limitent l'envoi des messages ICMP d'erreur (un toutes les 500 ms) : refais le test avant de conclure.

## Règles

- Pas de modification sur SRV1, PC3 ni R3.
- Respecte les noms et les numéros d'ACL donnés.
- Ne supprime jamais une ligne d'une ACL appliquée en retapant l'ACL entière : modifie-la par ses numéros de séquence.

## Tâches

### Partie 1 : ACL standard

**Tâche 1.** Fais un état des lieux. Depuis PC1 et PC2, pingue SRV1 (`192.168.2.10`) et PC3 (`192.168.3.10`), puis teste les ports TCP 80 et 23 de SRV1. Tout doit fonctionner.

**Tâche 2.** Première règle : **PC2 ne doit plus joindre le LAN serveurs** (`192.168.2.0/24`), mais il doit toujours joindre le partenaire. Utilise l'ACL standard numérotée **10**.

Un collègue te conseille de l'appliquer « au plus près de PC2 », en entrée de R1 e0/0. Fais-le, puis teste depuis PC2 l'accès à SRV1 **et** à PC3. Que constates-tu, et pourquoi ?

**Tâche 3.** Déplace l'ACL 10 au bon endroit et vérifie que la règle est respectée sans dégât collatéral. Regarde les compteurs avec `show access-lists 10`.

**Tâche 4.** La règle va être remplacée par une politique plus fine : retire l'ACL 10 de l'interface et supprime-la.

### Partie 2 : ACL étendue nommée

**Tâche 5.** Crée l'ACL étendue **`LAN1-VERS-SERVEURS`** qui applique la politique suivante au trafic venant du LAN utilisateurs :

| Ordre | Règle |
|---|---|
| 1 | PC1 (administrateur) a un accès complet à SRV1. |
| 2 | Tout le LAN `192.168.1.0/24` peut consulter le serveur web de SRV1 (TCP 80). |
| 3 | Tout le LAN peut pinguer SRV1 (*echo* seulement). |
| 4 | Tout autre trafic vers le LAN serveurs est refusé **et journalisé**. |
| 5 | Le reste du trafic (partenaire, Internet…) est autorisé. |

Applique-la au meilleur endroit et dans le bon sens. Vérifie depuis PC2 : port 80 joignable, port 23 refusé, ping vers SRV1 accepté, PC3 joignable. Vérifie depuis PC1 : port 23 de SRV1 joignable.

**Tâche 6.** Regarde les journaux sur la console de R1 au moment où PC2 tente le port 23. Que contient le message ? Combien de fois apparaît-il si tu répètes le test plusieurs fois de suite ?

**Tâche 7.** Nouvelle demande : le LAN doit aussi accéder au **port TCP 443** de SRV1. Un collègue a ajouté la ligne `permit tcp 192.168.1.0 0.0.0.255 host 192.168.2.10 eq 443` sans numéro de séquence. Fais comme lui, puis teste : pourquoi la règle ne fonctionne-t-elle pas ? Corrige en **insérant** la ligne au bon endroit, sans retaper l'ACL, puis renumérote l'ACL de 10 en 10.

Teste depuis PC2 : que répond désormais SRV1 sur le port 443, et qu'est-ce que cela prouve ?

### Partie 3 : protéger l'administration

**Tâche 8.** Seuls PC1 et la **Loopback0 de R1** peuvent ouvrir une session Telnet sur R2. Toute autre tentative est refusée et journalisée. Utilise l'ACL standard nommée **`VTY-ADMIN`**.

Vérifie :
- depuis R1 : `telnet 10.255.0.2 /source-interface Loopback0` ouvre une session, mais `telnet 10.255.0.2` est refusé ;
- depuis R3 : refusé ;
- depuis PC1 : `ping 10.255.0.2 -P 6 -p 23` établit la connexion ; depuis PC2, non.

Pourquoi a-t-on utilisé `access-class` plutôt qu'une ACL sur chaque interface de R2 ?

### Partie 4 : filtrer un lien de cœur

**Tâche 9.** Dernière règle : sur R2, **n'accepte en entrée de e0/1** (le lien vers R1) que :
- le trafic venant du LAN utilisateurs `192.168.1.0/24` ;
- l'administration de R2 en Telnet depuis la Loopback0 de R1.

Tout le reste est refusé et journalisé. Écris l'ACL étendue **`DEPUIS-R1`** en suivant ces deux règles à la lettre, applique-la, puis observe R2 pendant une minute. Que se passe-t-il ? Quels messages le prouvent ? Corrige l'ACL sans la retaper.

**Tâche 10.** Une fois la tâche 9 corrigée, PC3 peut-il encore pinguer la Loopback0 de R1 (`10.255.0.1`) ? Et PC1 ? Explique.

**Tâche 11.** Sauvegarde les configurations de R1 et R2.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **ACL** ([fiche](../../docs/fiches/acl.md))
>   - Le `deny ip any any` implicite bloque aussi les protocoles de routage et le management : commence toute ACL d'interface par ce qu'il **faut** laisser passer (OSPF, HSRP, SSH depuis l'admin).
>   - Une ACL étendue se place près de la **source**, une standard près de la destination ; une ACL `in` ne filtre pas le trafic émis par le routeur lui-même.
>   - Ordre des lignes : la première correspondance gagne ; `show access-lists` affiche les compteurs par ligne, c'est le meilleur outil de dépannage. Ajouter une ligne sans numéro de séquence la met **à la fin**.
>   - Le masque inversé : `0.0.0.255` = /24 ; `host 10.1.1.1` = `10.1.1.1 0.0.0.0` ; un masque discontinu est légal mais à proscrire.
>   - Pour le trafic de retour TCP, il faut `established` (ou une ACL réflexive / un pare-feu à états) : sinon la session sort mais la réponse est bloquée.
>   - `ip verify unicast source reachable-via rx` (uRPF strict) casse le routage asymétrique : sur un double raccordement, utilise le mode `any` (loose).
>   - CoPP : une classe sans `police` dans la `policy-map` laisse tout passer ; et il faut tester la politique en mode *transmit* (statistiques seules) avant de bloquer réellement, sous peine de perdre SSH.
> - **OSPF** ([fiche](../../docs/fiches/ospf.md))
>   - Adjacence bloquée en `EXSTART`/`EXCHANGE` : presque toujours un écart de **MTU** (`ip ospf mtu-ignore` masque le problème, aligne les MTU à la place).
>   - Pas de voisin du tout : zone, `hello`/`dead`, type de réseau, authentification, masque sur un réseau non-broadcast ou sous-réseau différent. `debug ip ospf adj` dit lequel.
>   - Les deux côtés d'un lien doivent avoir le **même type de réseau** (broadcast ↔ point-to-point : voisins FULL mais routes absentes à cause des LSA de type 2 incohérents).
>   - `network 10.0.0.0 0.0.0.255 area 0` utilise un masque **inversé** ; et une interface comptée dans deux `network` prend le premier qui correspond (le plus précis).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Vérification | Résultat attendu |
|---|---|
| Tâche 3 : PC2 → SRV1 / PC2 → PC3 | Refusé (ICMP code 13 envoyé par R2) / OK |
| Tâche 5 : PC2 → SRV1 port 80 / port 23 / ping | `Connect` / refusé par R1 / OK |
| Tâche 5 : PC1 → SRV1 port 23 | `Connect` |
| Tâche 7 : PC2 → SRV1 port 443 | RST renvoyé par SRV1 (le paquet passe, mais aucun service n'écoute) |
| `show ip access-lists LAN1-VERS-SERVEURS` | Six lignes numérotées 10 à 60, compteurs `(N matches)` qui augmentent |
| `show line vty 0 4` sur R2 | `Incoming access class is VTY-ADMIN` |
| Tâche 9 corrigée : `show ip ospf neighbor` sur R2 | R1 et R3 en `FULL` |
| `show ip interface Ethernet0/1` sur R2 | `Inbound access list is DEPUIS-R1` |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] Tâche 3 : PC2 → SRV1 / PC2 → PC3 → Refusé (ICMP code 13 envoyé par R2) / OK
> - [ ] Tâche 5 : PC2 → SRV1 port 80 / port 23 / ping → `Connect` / refusé par R1 / OK
> - [ ] Tâche 5 : PC1 → SRV1 port 23 → `Connect`
> - [ ] Tâche 7 : PC2 → SRV1 port 443 → RST renvoyé par SRV1 (le paquet passe, mais aucun service n'écoute)
> - [ ] `show ip access-lists LAN1-VERS-SERVEURS` → Six lignes numérotées 10 à 60, compteurs `(N matches)` qui augmentent
> - [ ] `show line vty 0 4` sur R2 → `Incoming access class is VTY-ADMIN`
> - [ ] Tâche 9 corrigée : `show ip ospf neighbor` sur R2 → R1 et R3 en `FULL`
> - [ ] `show ip interface Ethernet0/1` sur R2 → `Inbound access list is DEPUIS-R1`
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : ACL standard et étendues · numérotées et nommées · masques génériques (*wildcard*) · sens *in* / *out* · placement · numéros de séquence · journalisation · `access-class` sur les lignes VTY · effets de bord sur OSPF.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 2 : ce que sait une ACL standard</summary>

Une ACL standard ne regarde **que l'adresse source**. Placée près de la source, elle bloque cette source vers **toutes** les destinations. D'où la règle générale : ACL standard **près de la destination**, ACL étendue **près de la source**.
</details>

<details>
<summary>Tâche 5 : l'ordre compte</summary>

Une ACL est lue de haut en bas et s'arrête à la première ligne qui correspond. Les règles particulières (PC1) viennent avant les règles générales (le LAN). Sans ligne finale `permit`, le refus implicite (`deny any` invisible) bloquerait tout le reste.
</details>

<details>
<summary>Tâche 7 : où arrive une ligne sans numéro ?</summary>

À la fin de l'ACL, avec le numéro suivant le dernier (+10). Elle se retrouve après le `deny` de la règle 4. Pour insérer : `ip access-list extended LAN1-VERS-SERVEURS`, puis `25 permit …`. Pour renuméroter : `ip access-list resequence`.
</details>

<details>
<summary>Tâche 9 : ce qui passe sur un lien entre routeurs</summary>

Entre R1 et R2, il n'y a pas que du trafic utilisateur : les routeurs eux-mêmes échangent des paquets OSPF (protocole IP 89, vers `224.0.0.5`). Regarde les journaux de l'ACL : ils te disent exactement ce qui a été refusé.
</details>

<details>
<summary>Tâche 10 : les ACL n'ont pas de mémoire</summary>

Une ACL IOS ne suit pas les sessions. La **réponse** d'un échange est un paquet comme un autre, qui doit lui aussi être autorisé par toutes les ACL qu'il traverse.
</details>

## Pour aller plus loin

- Écris une ACL IPv6 (`ipv6 access-list`, appliquée avec `ipv6 traffic-filter`). Quelles lignes implicites contient-elle, en plus du refus final ?
- Remplace les lignes 20 et 30 de `LAN1-VERS-SERVEURS` par une seule ligne, grâce à un *object-group* de services.
- Limite l'accès au port 80 aux heures ouvrées avec une ACL temporelle (`time-range`).
- L'option `established` (`permit tcp any any established`) laisse passer les réponses TCP. Pourquoi n'est-ce pas un vrai filtrage à états ?

## Questions d'entretien

1. Quelle est la différence entre une ACL standard et une ACL étendue ? Où place-t-on chacune ?
2. Combien d'ACL peut-on appliquer sur une interface ?
3. Que contient la dernière ligne, invisible, de toute ACL IPv4 ?
4. Une ACL sortante filtre-t-elle le trafic émis par le routeur lui-même ?
5. Comment modifier une ligne d'une ACL en production sans couper le trafic ?
6. Que signifie le masque générique `0.0.0.255` ? Et `0.0.1.255` ?

## Solution

[SOLUTION.md](SOLUTION.md), [`configs/solution/R1.cfg`](configs/solution/R1.cfg) et [`configs/solution/R2.cfg`](configs/solution/R2.cfg).
