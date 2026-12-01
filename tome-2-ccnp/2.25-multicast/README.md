# Lab 2.25 · Multicast : IGMP, PIM-SM, RPF et SSM

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 3 h |
| **Blueprint** | ENCOR v1.2 3.3.d (RPF, PIM-SM, IGMPv2 et v3, SSM, bidir, MSDP) ; bases du lab 4.05 (CCIE) |
| **Prérequis** | Lab 2.05 (OSPF) |
| **Technologies** | `ip multicast-routing`, PIM *sparse mode*, RP statique, arbres partagé et de plus court chemin (SPT), enregistrement (*register*), bascule vers le SPT, contrôle RPF, `ip mroute` statique, IGMPv2 et IGMPv3, SSM (232.0.0.0/8) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : `ip multicast-routing` · PIM *sparse mode* · RP statique · arbres partagé et de plus court chemin (SPT) · enregistrement (*register*) · bascule vers le SPT · contrôle RPF · `ip mroute` statique · IGMPv2 et IGMPv3 · SSM (232.0.0.0/8)
> - **Points du blueprint** : ENCOR v1.2 3.3.d (RPF, PIM-SM, IGMPv2 et v3, SSM, bidir, MSDP) ; bases du lab 4.05 (CCIE)
> - **Avant de commencer** : Lab 2.05 (OSPF)
> - **Au programme** : 11 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 05 · P2 ≈ 50 min · P3 ≈ 50 min · P4 ≈ 15 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Multicast](../../docs/fiches/multicast.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

NetCorp veut diffuser en direct les messages de la direction vers tous ses sites, sans envoyer une copie du flux par spectateur. Le serveur de diffusion (SRC) est derrière R1 ; deux sites de réception (RCV1 et RCV2) sont abonnés au flux `239.1.1.1`.

Une contrainte : le lien direct entre R1 et R3 traverse un chiffreur d'un autre fabricant qui ne transporte pas le multicast. PIM ne doit pas y être activé, mais OSPF continue à l'utiliser pour l'unicast.

## Objectifs

- Activer le routage multicast et PIM-SM avec un RP statique.
- Lire la table multicast : (\*,G), (S,G), drapeaux, interfaces entrantes et sortantes.
- Comprendre et réparer un échec de contrôle RPF.
- Déployer SSM avec IGMPv3.

## Topologie

![Topologie du lab 2.25](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 3 × Serveur simulé (IOL-XE), 4 × Routeur IOL-XE 17.15  
**RAM estimée** : ~4.1 Go · Fichier EVE : [`eve/Lab-2-25-Multicast.zip`](eve/Lab-2-25-Multicast.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **SRC** | Ethernet0/0 | `10.1.10.10/24` | R1 e0/0 |
| **R1** | Ethernet0/0 | `10.1.10.254/24` | SRC e0/0 |
| **R1** | Ethernet0/1 | `10.0.12.1/24` | R2 e0/1 |
| **R1** | Ethernet0/2 | `10.0.13.1/24` | R3 e0/1 |
| **R1** | Loopback0 | `10.255.0.1/32` | Router-ID |
| **R2** | Ethernet0/1 | `10.0.12.2/24` | R1 e0/1 |
| **R2** | Ethernet0/2 | `10.0.23.2/24` | R3 e0/2 |
| **R2** | Ethernet0/3 | `10.0.24.2/24` | R4 e0/1 |
| **R2** | Loopback0 | `10.255.0.2/32` | Router-ID, adresse du RP |
| **R3** | Ethernet0/0 | `10.3.10.254/24` | RCV1 e0/0 |
| **R3** | Ethernet0/1 | `10.0.13.3/24` | R1 e0/2 |
| **R3** | Ethernet0/2 | `10.0.23.3/24` | R2 e0/2 |
| **R3** | Loopback0 | `10.255.0.3/32` | Router-ID |
| **R4** | Ethernet0/0 | `10.4.10.254/24` | RCV2 e0/0 |
| **R4** | Ethernet0/1 | `10.0.24.4/24` | R2 e0/3 |
| **R4** | Loopback0 | `10.255.0.4/32` | Router-ID |
| **RCV2** | Ethernet0/0 | `10.4.10.10/24` | R4 e0/0 |
| **RCV1** | Ethernet0/0 | `10.3.10.10/24` | R3 e0/0 |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-2-25-Multicast.zip` et démarre tous les nœuds.
2. OSPF tourne partout. RCV1 et RCV2 sont déjà abonnés à `239.1.1.1` (`ip igmp join-group`) : ce sont des routeurs IOL qui jouent le rôle de postes et répondent aux *pings* envoyés au groupe.
3. Pour simuler le flux, SRC envoie un *ping* au groupe : `ping 239.1.1.1 repeat 100`. Chaque récepteur répond en unicast.

## Règles

- Le RP est la Loopback0 de R2 (`10.255.0.2`), configuré statiquement.
- PIM n'est jamais activé sur le lien R1–R3, et tu ne changes pas le routage unicast.
- La plage SSM est la plage par défaut (`232.0.0.0/8`).

## Tâches

### Partie 1 : PIM-SM

**Tâche 1.** Active le routage multicast sur R1 à R4 et PIM-SM sur toutes les interfaces concernées, sauf le lien R1–R3 (pense à l'interface vers la source, à celles vers les récepteurs et à la Loopback0 du RP). Configure le RP. Vérifie les voisins PIM de chaque routeur.

**Tâche 2.** Sur R3 et R4, vérifie que l'abonnement des récepteurs est connu (`show ip igmp groups`). Qui est le *querier* IGMP sur chaque LAN ? Qui est le DR PIM sur le LAN de la source ?

**Tâche 3.** Depuis SRC, envoie `ping 239.1.1.1 repeat 100`. Qui répond ?

**Tâche 4.** Lis `show ip mroute 239.1.1.1` sur R1, R2 et R4 pendant le *ping*. Explique chaque entrée et chaque drapeau (`S`, `J`, `C`, `F`, `T`). Raconte le chemin du premier paquet, puis des suivants.

### Partie 2 : le contrôle RPF

**Tâche 5.** RCV1 ne reçoit rien (ou seulement le tout premier paquet). Diagnostique avec `show ip rpf 10.1.10.10`, `show ip mroute 239.1.1.1` et `show ip mroute count` sur R3. Quelle est la cause ?

**Tâche 6.** *(Papier)* Cite au moins quatre façons de résoudre ce problème, et indique laquelle respecte les règles. Pourquoi `ip pim spt-threshold infinity` sur R3 semblerait-il fonctionner, et pourquoi est-ce une mauvaise idée ?

**Tâche 7.** Applique la solution retenue. Vérifie `show ip rpf 10.1.10.10` et la table multicast de R2 et de R3. Les réponses de RCV1 prennent-elles le même chemin que le flux ?

### Partie 3 : SSM et IGMPv3

**Tâche 8.** Active SSM sur tous les routeurs. Sur RCV2, abonne-toi au flux `232.1.1.1` **émis par `10.1.10.10`** uniquement (IGMPv3), sans rien changer sur R4. Depuis SRC, envoie `ping 232.1.1.1 repeat 20`. Que se passe-t-il ? Pourquoi ?

**Tâche 9.** Corrige sur R4. Vérifie `show ip igmp groups 232.1.1.1 detail` sur R4 et `show ip mroute 232.1.1.1` sur R4 et R2. Où est le RP dans tout ça ?

**Tâche 10.** *(Papier)* Que se passerait-il si RCV1 s'abonnait à `232.1.1.1` en IGMPv2 ? Pourquoi SSM aurait-il échoué sans la tâche 7 ?

### Partie 4 : pour l'examen

**Tâche 11.** *(Papier)*
1. Quelle adresse MAC correspond au groupe `239.1.1.1` ? Cite un autre groupe qui partage la même adresse MAC. Quel problème cela pose-t-il ?
2. Que fait l'IGMP *snooping* sur un commutateur ?
3. Quand utiliser PIM bidir ? Qu'est-ce que le DF ?
4. À quoi sert MSDP ? Qu'est-ce qu'un *anycast RP* ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Multicast** ([fiche](../../docs/fiches/multicast.md))
>   - `ip multicast-routing` **et** `ip pim sparse-mode` sur **toutes** les interfaces du chemin, y compris celle vers la source et celle vers les récepteurs : une interface oubliée = échec RPF silencieux (`show ip mroute count`, compteur RPF failed).
>   - L'échec RPF : le routeur attend le flux par l'interface de sa **meilleure route unicast vers la source** ; en cas de chemin asymétrique, `ip mroute` statique ou MBGP.
>   - Un RP statique doit être configuré sur **tous** les routeurs PIM, y compris le RP lui-même (`ip pim rp-address`) ; Auto-RP a besoin de `autorp listener` (ou dense) pour que les groupes 224.0.1.39/40 se diffusent en sparse.
>   - Sans récepteur enregistré, `show ip mroute` ne montre que `(*,G)` côté RP : un ping vers le groupe depuis la source ne « marche » pas s'il n'y a personne qui a envoyé de *join* ; `ip igmp join-group` sur une interface de test.
>   - IGMP snooping sur un VLAN sans routeur PIM : il faut un **querier** (`ip igmp snooping querier`) sinon les entrées expirent et le flux est coupé après 260 s.
>   - SSM (232/8) ignore le RP : les récepteurs doivent faire des *joins* IGMPv3 (S,G) ; un hôte IGMPv2 ne recevra jamais un flux SSM (sauf `ip igmp ssm-map`).
>   - PIM bidirectionnel : `ip pim bidir-enable` sur tous les routeurs **avant** de déclarer le RP `bidir`, et il n'y a pas de (S,G) : ne cherche pas un arbre de source dans `show ip mroute`.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip pim neighbor` (R2) | R1, R3 et R4 |
| `show ip pim neighbor` (R3) | R2 seulement |
| `ping 239.1.1.1 repeat 10` (SRC) | Réponses de `10.4.10.10` et de `10.3.10.10` |
| `show ip rpf 10.1.10.10` (R3) | Interface `Ethernet0/2`, voisin `10.0.23.2`, type `multicast (static)` |
| `show ip mroute 232.1.1.1` (R2) | Une entrée (S,G) avec le drapeau `s`, aucune entrée (\*,G) |
| `ping 232.1.1.1 repeat 5` (SRC) | Réponses de `10.4.10.10` seulement |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip pim neighbor` (R2) → R1, R3 et R4
> - [ ] `show ip pim neighbor` (R3) → R2 seulement
> - [ ] `ping 239.1.1.1 repeat 10` (SRC) → Réponses de `10.4.10.10` et de `10.3.10.10`
> - [ ] `show ip rpf 10.1.10.10` (R3) → Interface `Ethernet0/2`, voisin `10.0.23.2`, type `multicast (static)`
> - [ ] `show ip mroute 232.1.1.1` (R2) → Une entrée (S,G) avec le drapeau `s`, aucune entrée (\*,G)
> - [ ] `ping 232.1.1.1 repeat 5` (SRC) → Réponses de `10.4.10.10` seulement
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : `ip multicast-routing` · PIM *sparse mode* · RP statique · arbres partagé et de plus court chemin (SPT) · enregistrement (*register*) · bascule vers le SPT · contrôle RPF · `ip mroute` statique · IGMPv2 et IGMPv3 · SSM (232.0.0.0/8).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : IOS-XE</summary>

Selon les plateformes IOS-XE, la commande est `ip multicast-routing` ou `ip multicast-routing distributed`. Essaie la première ; si elle est refusée, utilise la seconde.
</details>

<details>
<summary>Tâche 5 : le contrôle RPF</summary>

Un routeur n'accepte un paquet multicast que s'il arrive par l'interface qu'il utiliserait pour **joindre la source** en unicast. Par où R3 joint-il `10.1.10.10` ? Par où le flux arrive-t-il ?
</details>

<details>
<summary>Tâche 8 : IGMPv3</summary>

Un hôte qui entend un *querier* IGMPv2 se met en mode de compatibilité v2 : il ne peut plus annoncer de source.
</details>

## Pour aller plus loin

- Remplace le RP statique par Auto-RP puis par BSR (lab 4.05).
- Ajoute un second RP et fais un *anycast RP* avec MSDP.
- Configure le *SSM mapping* sur R3 pour servir des récepteurs IGMPv2 en SSM.

## Questions d'entretien

1. Pourquoi le multicast plutôt que l'unicast ou le *broadcast* ?
2. Différence entre arbre partagé et arbre de plus court chemin ?
3. Qu'est-ce que le contrôle RPF, et à quoi sert-il ?
4. Rôle du RP ? Du DR côté source et côté récepteurs ?
5. Différence entre IGMPv2 et IGMPv3 ? Entre ASM et SSM ?
6. Comment dépanner un récepteur qui ne reçoit rien ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [R1](configs/solution/R1.cfg), [R2](configs/solution/R2.cfg), [R3](configs/solution/R3.cfg), [R4](configs/solution/R4.cfg) et [RCV2](configs/solution/RCV2.cfg).
