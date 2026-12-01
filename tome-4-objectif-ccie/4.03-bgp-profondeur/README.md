# Lab 4.03 · BGP en profondeur : confédération, local-as, communautés et politiques des opérateurs

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 5 h 30|
| **Blueprint** | CCIE EI v1.1 1.5 (BGP), ENARSI 1.11, ENARSI 1.2 |
| **Prérequis** | Labs 2.13 à 2.17 |
| **Technologies** | Confédération (identifiant, pairs, `ebgp-multihop` entre loopbacks, prochain saut conservé), GTSM (`ttl-security`), `local-as` avec `no-prepend`, `replace-as` et `dual-as`, `next-hop-self`, communautés bien connues dans une confédération (`no-export`, `local-AS`), `send-community`, modèles (`template peer-session` / `peer-policy`), préférence locale et expressions régulières d'AS-path, agrégation `summary-only`, communautés d'opérateur, `maximum-prefix`, agrégat `as-set`, ORF (*outbound route filtering*), `remove-private-as`, AS de 4 octets (`AS_TRANS`, `asnotation dot`), expressions régulières d'AS_PATH |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Confédération (identifiant, pairs, `ebgp-multihop` entre loopbacks, prochain saut conservé) · GTSM (`ttl-security`) · `local-as` avec `no-prepend` · `replace-as` et `dual-as` · `next-hop-self` · communautés bien connues dans une confédération (`no-export`, `local-AS`) · `send-community` · modèles (`template peer-session` / `peer-policy`) · préférence locale et expressions régulières d'AS-path · agrégation `summary-only` · communautés d'opérateur · `maximum-prefix` · agrégat `as-set` · ORF (*outbound route filtering*) · `remove-private-as` · AS de 4 octets (`AS_TRANS`, `asnotation dot`) · expressions régulières d'AS_PATH
> - **Points du blueprint** : CCIE EI v1.1 1.5 (BGP), ENARSI 1.11, ENARSI 1.2
> - **Avant de commencer** : Labs 2.13 à 2.17
> - **Au programme** : 16 tâches, 10 tests de validation, 6 questions d'entretien
> - **Fiches de révision** : [BGP](../../docs/fiches/bgp.md) · [EIGRP](../../docs/fiches/eigrp.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

L'AS 65000 est organisé en confédération de deux sous-AS, avec un opérateur principal (ISPA) et un opérateur de secours (ISPB). Le groupe vient de racheter une société (ACQ), dont le routeur est encore configuré pour l'ancien AS de la maison mère. Rien ne marche complètement : à toi de remettre les sessions en place, puis d'appliquer la politique de routage.

## Règles

- **ISPA**, **ISPB** et **ACQ** ne t'appartiennent pas : tu peux y lancer des commandes `show`, jamais les modifier.
- Pas de route statique ; OSPF (le cœur de l'AS 65000) ne change pas.
- Pas de `weight` : la politique doit valoir pour tout l'AS.

## Topologie

![Topologie du lab 4.03](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 2 × Routeur opérateur (IOL-XE), 5 × Routeur IOL-XE 17.15  
**RAM estimée** : ~4.1 Go · Fichier EVE : [`eve/Lab-4-03-BGP-Profondeur.zip`](eve/Lab-4-03-BGP-Profondeur.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **ISPA** | Ethernet0/0 | `100.64.1.1/30` | R1 e0/2 |
| **ISPA** | Ethernet0/1 | `100.64.0.1/30` | ISPB e0/1 |
| **ISPA** | Loopback1 | `8.8.8.8/24` | Internet |
| **ISPA** | Loopback2 | `100.100.0.1/16` | Clients de l'AS 100 |
| **ISPB** | Ethernet0/0 | `100.64.2.1/30` | R4 e0/2 |
| **ISPB** | Ethernet0/1 | `100.64.0.2/30` | ISPA e0/1 |
| **ISPB** | Loopback1 | `100.200.0.1/16` | Clients de l'AS 200 |
| **ISPB** | Loopback2 | `100.30.0.1/16` | Client de l'AS 200 (AS 300) |
| **R1** | Ethernet0/0 | `10.0.12.1/30` | R2 e0/0 |
| **R1** | Ethernet0/1 | `10.0.14.1/30` | R4 e0/1 |
| **R1** | Ethernet0/2 | `100.64.1.2/30` | ISPA e0/0 |
| **R1** | Loopback0 | `10.0.0.1/32` | Router-ID, sessions internes |
| **R2** | Ethernet0/0 | `10.0.12.2/30` | R1 e0/0 |
| **R2** | Ethernet0/1 | `10.0.23.1/30` | R3 e0/1 |
| **R2** | Ethernet0/2 | `100.64.3.1/30` | ACQ e0/0 |
| **R2** | Loopback0 | `10.0.0.2/32` | Router-ID, sessions internes |
| **R2** | Loopback1 | `203.0.113.1/25` | Préfixe public (moitié basse) |
| **R3** | Ethernet0/0 | `10.0.34.1/30` | R4 e0/0 |
| **R3** | Ethernet0/1 | `10.0.23.2/30` | R2 e0/1 |
| **R3** | Loopback0 | `10.0.0.3/32` | Router-ID, sessions internes |
| **R3** | Loopback1 | `203.0.113.129/25` | Préfixe public (moitié haute) |
| **R4** | Ethernet0/0 | `10.0.34.2/30` | R3 e0/0 |
| **R4** | Ethernet0/1 | `10.0.14.2/30` | R1 e0/1 |
| **R4** | Ethernet0/2 | `100.64.2.2/30` | ISPB e0/0 |
| **R4** | Loopback0 | `10.0.0.4/32` | Router-ID, sessions internes |
| **ACQ** | Ethernet0/0 | `100.64.3.2/30` | R2 e0/2 |
| **ACQ** | Loopback1 | `10.99.0.1/16` | Réseaux de la société rachetée |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| AS 65000 | Confédération : sous-AS 65001 (R1, R2) et 65002 (R3, R4), sessions internes entre loopbacks, OSPF aire 0 dans le cœur |
| Préfixe public | `203.0.113.0/24` : `/25` basse sur R2, `/25` haute sur R3 |
| ISPA (AS 100) | Annonce `8.8.8.0/24` et `100.100.0.0/16` |
| ISPB (AS 200) | Annonce `100.200.0.0/16` et `100.30.0.0/16` (son client, AS 300). Politique publiée : préférence locale 150 pour les clients, **80** pour les routes marquées `200:80` |
| ACQ (AS 64512) | Annonce `10.99.0.0/16` marqué `no-export` ; attend un voisin dans l'**AS 65010** (ancien AS de la maison mère) |

## Mise en place

Importe `eve/Lab-4-03-BGP-Profondeur.zip` et démarre tout. L'état initial est dans [`configs/initial/`](configs/initial/).

## Tâches

### Partie 1 : les sessions

**Tâche 1.** La session R1–ISPA ne monte pas. ISPA refuse de changer sa configuration, et a raison. Trouve pourquoi (côté R1 et côté ISPA, en lecture), puis corrige.

**Tâche 2.** La session R1–R4 ne monte pas non plus. Pourquoi, alors que la session R2–R3, configurée de la même manière, fonctionne ?

**Tâche 3.** La session R2–ACQ échoue. Sans toucher à ACQ, fais-la monter. Exigences : ACQ ne doit jamais voir `65000` dans les chemins qu'il reçoit ; aucun autre routeur ne doit voir `65010` dans les chemins venant d'ACQ ; le jour où ACQ passera son voisin en `remote-as 65000`, la session doit remonter sans intervention sur R2. Explique chacun des mots-clés que tu utilises.

### Partie 2 : à l'intérieur de l'AS

**Tâche 4.** R3 et R2 voient les routes d'ISPB, mais ne les utilisent pas. Les routes d'ACQ ne sont utilisables que sur R2. Explique pourquoi la confédération ne règle rien ici, et corrige.

**Tâche 5.** Une fois la tâche 4 faite, ISPB reçoit `10.99.0.0/16`, alors qu'ACQ le marque `no-export`. Pourquoi ? Corrige, puis vérifie que les **deux** sous-AS connaissent toujours `10.99.0.0/16`. Pourquoi la communauté `local-AS` aurait-elle été un mauvais choix pour ACQ ?

**Tâche 6.** Sur R2, regroupe la configuration commune des deux sessions internes dans des modèles (`template peer-session INTERNE`, `template peer-policy INTERNE`). Le résultat doit être identique.

### Partie 3 : la politique

**Tâche 7.** Trafic sortant : tout l'AS 65000 sort par ISPA, sauf vers les réseaux de l'AS 200 et de ses clients directs (AS-path `200` ou `200 300`), qui sortent par ISPB. Vérifie le choix sur R2 et R3, et explique pourquoi l'attribut que tu as choisi traverse la frontière entre sous-AS.

**Tâche 8.** Les opérateurs ne doivent recevoir que `203.0.113.0/24`, de R1 et de R4. Quel effet de bord `summary-only` a-t-il sur les sessions internes ?

**Tâche 9.** Trafic entrant : ISPB ne doit utiliser son lien vers vous qu'en secours ; tant que le peering ISPA–ISPB existe, ISPB doit vous joindre par ISPA. Essaie d'abord un `as-path prepend` vers ISPB : pourquoi ne change-t-il rien ? Applique la bonne méthode.

**Tâche 10.** Protège R4 d'une fuite de routes d'ISPB : au-delà de 50 préfixes, la session tombe ; alerte dès 80 % ; elle remonte seule au bout de 5 minutes.

**Tâche 11.** *(Papier)* Le groupe hésite entre garder la confédération et passer à des réflecteurs de routes. Compare les deux (AS-path, prochain saut, choix du meilleur chemin, MED, migration). Que font `bgp deterministic-med`, `bgp always-compare-med` et `bgp bestpath med confed` ?

### Partie 5 : la boîte à outils BGP de l'épreuve (complément CCIE EI 1.5.a, 1.5.c, 1.5.d, 1.5.e)

**Tâche 12.** ACQ ne doit recevoir du groupe que deux choses : le préfixe public `203.0.113.0/24` (et ses deux moitiés) et **un seul** préfixe `100.0.0.0/8` qui résume tout ce que les opérateurs annoncent (`100.100.0.0/16`, `100.200.0.0/16`, `100.30.0.0/16`). L'agrégat doit conserver dans son AS_PATH la trace des AS d'origine, pour qu'ACQ ne puisse jamais le réapprendre en boucle si elle contracte un jour directement avec l'AS 100 ou 200. Sur ACQ, compare `show ip bgp 100.0.0.0/8` avec et sans cette option : que deviennent l'AS_PATH, l'attribut `ATOMIC_AGGREGATE` et les communautés ? Pourquoi l'agrégat **sans** `summary-only` ici ?

**Tâche 13.** R4 ne veut pas recevoir `8.8.8.0/24` de R1 (il le reçoit par ISPB). Au lieu de le filtrer à l'arrivée, fais en sorte que ce soit **R1 qui ne l'envoie pas**, sans configurer de filtre de sortie sur R1 : R4 transmet sa liste de préfixes à R1 (*Outbound Route Filtering*). Vérifie sur R1 `show ip bgp neighbors 10.0.0.4 received prefix-filter` et, sur R4, `show ip bgp neighbors 10.0.0.1 | section ORF|prefix`. Quel intérêt par rapport à un filtre d'entrée sur R4 ? Que faut-il pour appliquer la liste sans couper la session ?

**Tâche 14.** Aucune route portant un numéro d'AS privé ne doit sortir vers les opérateurs. Configure-le sur R1 et R4, puis vérifie en retirant provisoirement la communauté `no-export` d'ACQ (sur ACQ, `no route-map RM-VERS-GROUPE` sous le voisin ; remets-la ensuite) : que voit ISPA pour `10.99.0.0/16` ? Dans quel cas `remove-private-as` ne retire **rien**, et que font ses options `all` et `replace-as` ?

**Tâche 15.** *(Lecture)* Sur R4, `show ip bgp neighbors 100.64.2.1 | include Four-octets` : les deux routeurs négocient-ils les AS de 4 octets ? Explique ce que verrait ISPB si R4 portait l'AS `4200000000` et qu'ISPB ne supportait pas les AS de 4 octets (`AS_TRANS`, `AS4_PATH`). Que change `bgp asnotation dot` à l'affichage de cet AS ?

**Tâche 16.** Avec les expressions régulières, affiche sur R4 : les routes **originées** par l'AS 300 ; les routes qui ont **traversé** l'AS 200 sans en provenir ; les routes locales à la confédération. Écris ensuite une `ip as-path access-list` qui ne retient que les routes originées par un client direct d'ISPB (une seule AS après le 200), et applique-la en entrée sur la session ISPB de R4 **en plus** du filtre existant, sans couper la session.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **BGP** ([fiche](../../docs/fiches/bgp.md))
>   - Session eBGP entre loopbacks : `ebgp-multihop` (ou `ttl-security hops`) **et** une route vers la loopback du voisin, sinon la session reste `Idle`/`Active`.
>   - Session iBGP : les deux routeurs doivent se joindre par l'IGP et `update-source Loopback0` doit être des **deux** côtés ; sinon le TCP arrive d'une autre adresse et est refusé.
>   - Une route iBGP sans `next-hop-self` garde le prochain saut eBGP : apparaît dans `show ip bgp` avec `r` ou sans `>`, invalide tant que le prochain saut n'est pas joignable.
>   - Règle de *split horizon* iBGP : une route apprise d'un pair iBGP n'est pas renvoyée aux autres pairs iBGP ; il faut un maillage complet, des réflecteurs ou une confédération.
>   - `network 203.0.113.0 mask 255.255.255.0` n'annonce que si **exactement** ce préfixe est dans la table de routage (d'où la route statique vers `Null0`).
>   - Après un changement de route map ou de filtre : `clear ip bgp * soft` (ou `soft in`/`out`), jamais `clear ip bgp *` en production (la session tombe).
>   - Les communautés ne partent pas par défaut : `neighbor … send-community [both]` sur **chaque** voisin concerné, sinon la politique de l'opérateur ne voit rien.
>   - Ordre de choix : weight > local pref > local > AS-path le plus court > origine > MED > eBGP sur iBGP > métrique IGP vers le prochain saut > plus ancien > RID le plus bas. Le MED ne se compare qu'entre routes **du même AS voisin** (sauf `bgp always-compare-med`).
>   - Un `aggregate-address` sans `summary-only` annonce le résumé **et** les composants ; avec `as-set`, le résumé hérite de toutes les communautés (dont éventuellement `no-export`).
> - **EIGRP** ([fiche](../../docs/fiches/eigrp.md))
>   - Les **valeurs K** doivent être identiques entre voisins ; et le numéro d'AS (ou le `autonomous-system` du mode nommé) aussi : sinon aucun voisin, sans message clair.
>   - Le résumé automatique (`auto-summary`) est désactivé par défaut sur les IOS récents mais pas sur tous : vérifie `show ip protocols` avant de chercher ailleurs une route manquante.
>   - `variance` ne répartit que sur des chemins qui satisfont la **condition de faisabilité** (RD < FD) : un chemin non faisable n'apparaît jamais, quelle que soit la variance.
>   - Un routeur `eigrp stub` n'annonce que ses routes connectées et résumées : si un stub est au milieu d'un chemin (transit), les routes derrière lui disparaissent ; d'où le `leak-map`.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip bgp summary` (R1 à R4) | Toutes les sessions établies, préfixes reçus |
| `show ip bgp 8.8.8.0` (R3) | Meilleur chemin `(65001) 100`, préférence locale 200 |
| `show ip bgp 100.30.0.0` (R2) | Meilleur chemin `(65002) 200 300`, préférence locale 300 |
| `show ip bgp 10.99.0.0` (R4) | Présent, `(65001) 64512`, communauté `no-export` |
| `show ip bgp 8.8.8.0` (ACQ) | `65010 100` |
| `show ip bgp` (ISPB) | `203.0.113.0/24` seul de l'AS 65000, meilleur chemin `100 65000` |
| `show ip bgp 100.0.0.0/8` (ACQ) | AS_PATH `65010 {100,200,300}`, `aggregated by 65000 10.0.0.2` |
| `show ip bgp neighbors 10.0.0.4 received prefix-filter` (R1) | La liste `PL-ORF-DEPUIS-R1` de R4, 2 entrées |
| `show ip bgp neighbors 100.64.1.1 \| include Private`  (R1) | `Private AS numbers removed from updates to this neighbor` |
| `show ip bgp regexp _300$` (R4) | `100.30.0.0/16` seulement |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip bgp summary` (R1 à R4) → Toutes les sessions établies, préfixes reçus
> - [ ] `show ip bgp 8.8.8.0` (R3) → Meilleur chemin `(65001) 100`, préférence locale 200
> - [ ] `show ip bgp 100.30.0.0` (R2) → Meilleur chemin `(65002) 200 300`, préférence locale 300
> - [ ] `show ip bgp 10.99.0.0` (R4) → Présent, `(65001) 64512`, communauté `no-export`
> - [ ] `show ip bgp 8.8.8.0` (ACQ) → `65010 100`
> - [ ] `show ip bgp` (ISPB) → `203.0.113.0/24` seul de l'AS 65000, meilleur chemin `100 65000`
> - [ ] `show ip bgp 100.0.0.0/8` (ACQ) → AS_PATH `65010 {100,200,300}`, `aggregated by 65000 10.0.0.2`
> - [ ] `show ip bgp neighbors 10.0.0.4 received prefix-filter` (R1) → La liste `PL-ORF-DEPUIS-R1` de R4, 2 entrées
> - [ ] include Private`  (R1) → `Private AS numbers removed from updates to this neighbor`
> - [ ] `show ip bgp regexp _300$` (R4) → `100.30.0.0/16` seulement
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Confédération (identifiant, pairs, `ebgp-multihop` entre loopbacks, prochain saut conservé) · GTSM (`ttl-security`) · `local-as` avec `no-prepend` · `replace-as` et `dual-as` · `next-hop-self` · communautés bien connues dans une confédération (`no-export`, `local-AS`) · `send-community` · modèles (`template peer-session` / `peer-policy`) · préférence locale et expressions régulières d'AS-path · agrégation `summary-only` · communautés d'opérateur · `maximum-prefix` · agrégat `as-set` · ORF (*outbound route filtering*) · `remove-private-as` · AS de 4 octets (`AS_TRANS`, `asnotation dot`) · expressions régulières d'AS_PATH.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1</summary>

`show ip bgp neighbors 100.64.1.2` sur ISPA : cherche la ligne qui parle de TTL. Le GTSM se configure des deux côtés, car chacun vérifie le TTL des paquets de l'autre.
</details>

<details>
<summary>Tâche 9</summary>

L'ordre du choix du meilleur chemin : *weight*, préférence locale, origine locale, longueur d'AS-path… Où se joue la décision d'ISPB ?
</details>

## Pour aller plus loin

- Ajoute une annonce conditionnelle : R4 n'annonce `203.0.113.0/24` à ISPB que si R1 a perdu `8.8.8.0/24` (`advertise-map` et `non-exist-map`), puis compare avec la méthode des communautés.
- Remplace la confédération par deux réflecteurs de routes, sans coupure.
- Ajoute `bgp bestpath as-path multipath-relax` et du partage de charge vers les deux opérateurs.

## Questions d'entretien

1. Pourquoi faut-il `ebgp-multihop` entre deux pairs de confédération qui utilisent leurs loopbacks ?
2. Qu'est-ce que le GTSM, et pourquoi faut-il le configurer des deux côtés ?
3. À quoi servent `local-as`, `no-prepend`, `replace-as` et `dual-as` lors d'une fusion ?
4. Quelle différence entre les communautés `no-export`, `no-advertise` et `local-AS` dans une confédération ?
5. Pourquoi un `as-path prepend` est-il parfois sans effet chez l'opérateur ?
6. Confédération ou réflecteurs de routes : comment choisir ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
