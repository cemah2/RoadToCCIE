# Lab 1.06 · OSPFv2 en zone unique

| | |
|---|---|
| **Niveau** | ★★☆☆☆ |
| **Durée estimée** | 2 h |
| **Blueprint** | CCNA v2.0 : 3.1 (table de routage), 3.3.a (adjacences), 3.3.b (point à point), 3.3.c (DR/BDR en broadcast), 3.3.d (router-id) |
| **Prérequis** | Lab 1.05 |
| **Technologies** | OSPFv2 zone 0, router-id, `network` et `ip ospf area`, interfaces passives, élection DR/BDR, type de réseau point à point, coût et bande passante de référence, ECMP, route par défaut annoncée, LSDB |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : OSPFv2 zone 0 · router-id · `network` et `ip ospf area` · interfaces passives · élection DR/BDR · type de réseau point à point · coût et bande passante de référence · ECMP · route par défaut annoncée · LSDB
> - **Points du blueprint** : CCNA v2.0 : 3.1 (table de routage), 3.3.a (adjacences), 3.3.b (point à point), 3.3.c (DR/BDR en broadcast), 3.3.d (router-id)
> - **Avant de commencer** : Lab 1.05
> - **Au programme** : 14 tâches, 7 tests de validation, 5 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 25 min · P2 ≈ 15 min · P3 ≈ 25 min · P4 ≈ 10 min · P5 ≈ 45 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [OSPF](../../docs/fiches/ospf.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Après l'expérience du lab 1.05, la direction a compris les limites du routage statique : NetCorp passe à **OSPF**. Trois routeurs de cœur partagent un LAN commun (un segment multi-accès), et deux d'entre eux sont reliés au routeur de bordure R4, qui porte la connexion Internet. Tu dois déployer OSPF proprement, maîtriser qui est DR sur le LAN de cœur, faire passer le trafic Internet par le bon chemin, et savoir diagnostiquer une adjacence qui ne monte pas.

## Objectifs

- Activer OSPF avec les deux méthodes : `network` et commande d'interface.
- Fixer le router-id et comprendre son rôle.
- Sécuriser et alléger OSPF avec `passive-interface default`.
- Contrôler l'élection DR/BDR, et éviter qu'elle ait lieu sur les liens point à point.
- Ajuster la bande passante de référence et les coûts pour choisir un chemin.
- Annoncer une route par défaut dans OSPF.
- Lire les états des voisins, la LSDB, et diagnostiquer une adjacence bloquée.

## Topologie

![Topologie du lab 1.06](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 4 × Routeur IOL-XE 17.15, 1 × Routeur opérateur (IOL-XE), 2 × PC virtuel (VPCS)  
**RAM estimée** : ~2.9 Go · Fichier EVE : [`eve/Lab-1-06-OSPFv2.zip`](eve/Lab-1-06-OSPFv2.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **R1** | Ethernet0/0 | `10.0.123.1/24` | CORE (réseau) |
| **R1** | Ethernet0/2 | `192.168.1.254/24` | PC1 eth0 |
| **R1** | Loopback0 | `10.255.0.1/32` | Router-ID |
| **R2** | Ethernet0/0 | `10.0.123.2/24` | CORE (réseau) |
| **R2** | Ethernet0/1 | `10.2.4.2/24` | R4 e0/2 |
| **R2** | Loopback0 | `10.255.0.2/32` | Router-ID |
| **R3** | Ethernet0/0 | `10.0.123.3/24` | CORE (réseau) |
| **R3** | Ethernet0/1 | `10.3.4.3/24` | R4 e0/1 |
| **R3** | Ethernet0/2 | `192.168.3.254/24` | PC2 eth0 |
| **R3** | Loopback0 | `10.255.0.3/32` | Router-ID |
| **R4** | Ethernet0/1 | `10.3.4.4/24` | R3 e0/1 |
| **R4** | Ethernet0/2 | `10.2.4.4/24` | R2 e0/1 |
| **R4** | Ethernet0/3 | `203.0.113.2/30` | ISP e0/3 |
| **R4** | Loopback0 | `10.255.0.4/32` | Router-ID |
| **ISP** | Ethernet0/3 | `203.0.113.1/30` | R4 e0/3 |
| **ISP** | Loopback1 | `198.51.100.1/24` | Simule Internet |
| **PC1** | eth0 | `192.168.1.10/24` | R1 e0/2 |
| **PC2** | eth0 | `192.168.3.10/24` | R3 e0/2 |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-1-06-OSPFv2.zip` et démarre tous les nœuds.
2. Toutes les interfaces sont adressées. Aucun routage n'est configuré.
3. L'**ISP** est configuré (routes de retour vers 10.0.0.0/8 et 192.168.0.0/16) : ne le modifie pas. Il ne parle pas OSPF.

## Règles

- Processus OSPF n°1, tout en zone 0.
- Aucune route statique, sauf la route par défaut de R4 vers l'ISP.
- Les adjacences OSPF ne doivent se former **que** sur les liens entre routeurs NetCorp.

## Tâches

### Partie 1 : activation

**Tâche 1.** Sur R1 et R2, active OSPF avec des commandes `network` qui ne couvrent **que** les interfaces voulues (masque générique `0.0.0.0`). Sur R3 et R4, utilise la commande d'interface `ip ospf 1 area 0`. Sur tous les routeurs, fixe le router-id à l'adresse de la Loopback0, et annonce la Loopback0 et les LAN utilisateurs et serveurs.

**Tâche 2.** Sur tous les routeurs, configure `passive-interface default`, puis réactive OSPF uniquement sur les interfaces de transit. Quelle différence fais-tu entre une interface passive et une interface absente d'OSPF ?

**Tâche 3.** Vérifie les adjacences. Sur le LAN de cœur, quel routeur est DR, lequel est BDR, et lequel est *DROTHER* ? Pourquoi ce routeur-là a-t-il été élu DR ? Dans quel état R1 voit-il ses deux voisins ?

### Partie 2 : DR/BDR et types de réseau

**Tâche 4.** Sur le LAN de cœur, R2 doit être DR et R1 ne doit **jamais** participer à l'élection. Applique la configuration et force la nouvelle élection. Qui est BDR ?

**Tâche 5.** Les liens R2–R4 et R3–R4 n'ont que deux routeurs : configure-les en type **point à point**. Quels sont les avantages ? Vérifie que plus aucun DR n'est élu sur ces liens.

### Partie 3 : coûts et chemins

**Tâche 6.** Regarde le coût OSPF d'une interface Ethernet IOL. Sur **tous** les routeurs, configure une bande passante de référence de 100 Gb/s. Quel est le nouveau coût d'une interface à 10 Mb/s ? Pourquoi cette commande doit-elle être identique partout ?

**Tâche 7.** Depuis R1, observe la route vers `10.255.0.4` : combien de chemins ? Avec quel coût total ?

**Tâche 8.** Le lien R2–R4 est un lien de secours, moins performant. Fais passer **tout** le trafic entre le cœur et R4 par R3, dans les deux sens, en ne modifiant que des coûts d'interfaces. R2–R4 ne doit servir qu'en cas de panne de R3–R4.

### Partie 4 : sortie Internet

**Tâche 9.** Sur R4, crée une route par défaut vers l'ISP et annonce-la dans OSPF. Vérifie sur R1 le type et la métrique de la route reçue. PC1 et PC2 doivent pinguer `198.51.100.1`.

### Partie 5 : dépannage et LSDB

**Tâche 10.** Sur R3, change l'intervalle *hello* de e0/1 à 5 secondes. Que deviennent l'adjacence et le chemin vers Internet ? Retrouve la cause avec `show ip ospf interface e0/1` des deux côtés (et `debug ip ospf hello` si tu le souhaites). Rétablis.

**Tâche 11.** Sur R3, rends e0/1 passive par erreur. Que se passe-t-il, et en combien de temps ? Rétablis.

**Tâche 12.** Affiche la LSDB de R1 (`show ip ospf database`). Combien y a-t-il de LSA de type 1, 2 et 5 ? Qui a généré chacun d'eux, et pourquoi ce nombre ?

**Tâche 13.** Coupe le lien R3–R4 **des deux côtés**. Le trafic bascule-t-il sur R2–R4 ? Combien de temps dure la coupure ? Compare avec le lab 1.05, puis rétablis.

**Tâche 14.** Sauvegarde les configurations.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **OSPF** ([fiche](../../docs/fiches/ospf.md))
>   - Adjacence bloquée en `EXSTART`/`EXCHANGE` : presque toujours un écart de **MTU** (`ip ospf mtu-ignore` masque le problème, aligne les MTU à la place).
>   - Pas de voisin du tout : zone, `hello`/`dead`, type de réseau, authentification, masque sur un réseau non-broadcast ou sous-réseau différent. `debug ip ospf adj` dit lequel.
>   - Les deux côtés d'un lien doivent avoir le **même type de réseau** (broadcast ↔ point-to-point : voisins FULL mais routes absentes à cause des LSA de type 2 incohérents).
>   - `network 10.0.0.0 0.0.0.255 area 0` utilise un masque **inversé** ; et une interface comptée dans deux `network` prend le premier qui correspond (le plus précis).
>   - Dans une zone *stub* ou *totally stubby*, **tous** les routeurs de la zone doivent avoir `area X stub` ; un seul oublié et les adjacences tombent (bit E du Hello).
>   - `default-information originate` n'injecte la route par défaut que si le routeur en possède une ; avec `always`, il l'annonce même sans, ce qui crée un trou noir si l'opérateur tombe.
>   - `passive-interface default` coupe aussi les Hello sur les liens vers les voisins : il faut ensuite `no passive-interface` sur chacun d'eux.
>   - Une route redistribuée en NSSA (type 7) n'est traduite en type 5 que par l'ABR qui a le **plus grand Router-ID** ; et l'adresse de transfert (FA) doit être joignable dans la zone 0, sinon la route est ignorée.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu (fin de lab) |
|---|---|
| `show ip ospf neighbor` (R1) | R2 en `FULL/DR`, R3 en `FULL/BDR` (R1, de priorité 0, est `DROTHER`) |
| `show ip ospf neighbor` (R4) | R2 et R3 en `FULL/  -` (point à point, pas de DR) |
| `show ip ospf interface brief` (R4) | e0/1 et e0/2 en état `P2P`, coûts 10000 et 50000 |
| `show ip route ospf` (R1) | `10.255.0.4/32` par une seule route via 10.0.123.3, `O*E2 0.0.0.0/0 [110/1]` via 10.0.123.3 |
| `show ip protocols` (R2) | Router ID 10.255.0.2, interfaces passives listées |
| `show ip ospf database` (R1) | 4 LSA de type 1, 1 de type 2 (annoncé par 10.255.0.2), 1 de type 5 (annoncé par 10.255.0.4) |
| `ping 198.51.100.1` (PC1) | Succès |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip ospf neighbor` (R1) → R2 en `FULL/DR`, R3 en `FULL/BDR` (R1, de priorité 0, est `DROTHER`)
> - [ ] `show ip ospf neighbor` (R4) → R2 et R3 en `FULL/  -` (point à point, pas de DR)
> - [ ] `show ip ospf interface brief` (R4) → e0/1 et e0/2 en état `P2P`, coûts 10000 et 50000
> - [ ] `show ip route ospf` (R1) → `10.255.0.4/32` par une seule route via 10.0.123.3, `O*E2 0.0.0.0/0 [110/1]` via 10.0.123.3
> - [ ] `show ip protocols` (R2) → Router ID 10.255.0.2, interfaces passives listées
> - [ ] `show ip ospf database` (R1) → 4 LSA de type 1, 1 de type 2 (annoncé par 10.255.0.2), 1 de type 5 (annoncé par 10.255.0.4)
> - [ ] `ping 198.51.100.1` (PC1) → Succès
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 5 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : OSPFv2 zone 0 · router-id · `network` et `ip ospf area` · interfaces passives · élection DR/BDR · type de réseau point à point · coût et bande passante de référence · ECMP · route par défaut annoncée · LSDB.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : router-id</summary>

`router-id 10.255.0.1` dans `router ospf 1`. Un changement de router-id n'est pris en compte qu'après `clear ip ospf process`. Sans configuration manuelle, OSPF prend la plus haute adresse de loopback active, sinon la plus haute adresse d'interface active.
</details>

<details>
<summary>Tâche 4 : l'élection n'est pas préemptive</summary>

Changer une priorité ne déclenche pas de nouvelle élection : le DR en place le reste. Il faut réinitialiser l'adjacence, avec `clear ip ospf process` sur les routeurs concernés, en commençant par le DR actuel.
</details>

<details>
<summary>Tâche 8 : quel côté modifier ?</summary>

Le coût OSPF est **sortant** : il compte quand on quitte un routeur par cette interface. Pour influencer les deux sens, il faut agir aux deux extrémités du lien.
</details>

<details>
<summary>Tâche 10 : paramètres qui doivent correspondre</summary>

Hello et dead intervals, numéro de zone, masque de sous-réseau (sauf en point à point), authentification, drapeaux de type de zone (stub). Le MTU doit aussi correspondre, mais il bloque plus tard dans l'échange (état EXSTART/EXCHANGE).
</details>

## Pour aller plus loin

- Ajoute l'authentification SHA-256 sur le LAN de cœur (`ip ospf authentication key-chain`, Tome 2).
- Modifie le MTU de R3 e0/1 (`ip mtu 1400`) : dans quel état reste l'adjacence ?
- Réduis le temps de détection des pannes avec `ip ospf dead-interval minimal hello-multiplier 4`, ou mieux, avec BFD.

## Questions d'entretien

1. Citez les états d'une adjacence OSPF dans l'ordre.
2. Pourquoi un DR sur un réseau multi-accès ? Comment est-il élu ?
3. Pourquoi deux routeurs *DROTHER* restent-ils en `2WAY` ?
4. Comment OSPF calcule-t-il le coût d'une interface ? Pourquoi changer la bande passante de référence ?
5. Que signifie `O*E2` dans une table de routage ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
