# Solution · Lab 3.19 · Segment Routing et TI-LFA sur le cœur de TransitNet

> Sorties abrégées, données à titre indicatif.

## Partie 1 : Segment Routing

### Tâche 1

Avec LDP, chaque routeur choisit ses étiquettes : `172.20.255.3/32` a par exemple l'étiquette 24004 sur PE1 (plage d'IOS XR) et 19 sur P2 (plage d'IOS-XE). Le `traceroute mpls` montre l'étiquette de P2 imposée par PE1.

### Tâche 2

IOS XR (PE1) :

```
segment-routing
 global-block 16000 23999
router isis TRANSIT
 address-family ipv4 unicast
  segment-routing mpls
 interface Loopback0
  address-family ipv4 unicast
   prefix-sid index 1
```

IOS-XE (P2) :

```
segment-routing mpls
 global-block 16000 23999
 connected-prefix-sid-map
  address-family ipv4
   172.20.255.12/32 index 12 range 1
  exit-address-family
router isis TRANSIT
 segment-routing mpls
 segment-routing prefix-sid-map advertise-local
```

```
RP/0/RP0/CPU0:PE1# show isis database verbose PE3.00-00
  Router Cap:     172.20.255.3 D:0 S:0
    Segment Routing: I:1 V:0, SRGB Base: 16000 Range: 8000
  Metric: 10         IS-Extended P2.00
    ADJ-SID: F:0 B:0 V:1 L:1 S:0 P:0 weight:0 Adjacency-sid:17
  Metric: 0          IP-Extended 172.20.255.3/32
    Prefix-SID Index: 3, Algorithm:0, R:0 N:1 P:0 E:0 V:0 L:0
```

L'index est porté par le TLV de préfixe (sous-TLV *Prefix-SID*, bit N : c'est un nœud) ; le SRGB par la capacité du routeur (TLV 242) ; les *adjacency-SID* par le TLV de voisin. Les *adjacency-SID* sont locaux (pris hors du SRGB, ici 17 sur IOS-XE, 24000 et plus sur IOS XR) et alloués automatiquement.

### Tâche 3

Un *prefix-SID* est un **index** dans le SRGB : avec le même SRGB partout, l'étiquette `16000 + index` est identique sur chaque routeur, et le cœur n'a plus besoin d'échanger d'étiquettes (IS-IS diffuse l'index, c'est tout). Avec un SRGB différent, chaque routeur calcule l'étiquette de son voisin à partir du SRGB annoncé par ce voisin : cela fonctionne encore, mais on perd la lisibilité (une même destination, des étiquettes différentes) et les outils de dépannage deviennent trompeurs.

## Partie 2 : la migration

### Tâche 4

Par défaut, LDP reste préféré quand les deux existent : rien ne change pour le trafic. Ordre sans risque : SR partout (tâche 2), puis préférence SR routeur par routeur :

```
! IOS XR
router isis TRANSIT
 address-family ipv4 unicast
  segment-routing mpls sr-prefer
! IOS-XE
segment-routing mpls
 set-attributes
  address-family ipv4
   sr-label-preferred
  exit-address-family
```

Pendant la transition, un routeur qui préfère SR envoie à son voisin l'étiquette SR de la destination, que ce voisin sait commuter puisqu'il a SR activé (même s'il continue, lui, à utiliser LDP vers le suivant). Chaque routeur choisit son étiquette **sortante** : le passage de l'un à l'autre se fait saut par saut, sans coupure.

### Tâche 5

IOS XR : retirer `mpls ldp auto-config`, `mpls ldp sync` et le bloc `mpls ldp`. IOS-XE : `no mpls ldp autoconfig`, `no mpls ldp sync` sous `router isis`, puis les commandes globales `mpls ldp …`. La commutation MPLS reste active sur les interfaces, activée par SR.

```
RP/0/RP0/CPU0:PE1# traceroute mpls ipv4 172.20.255.3/32
  0 172.20.0.2 MRU 1500 [Labels: 16003 Exp: 0]
L 1 172.20.0.3 MRU 1500 [Labels: implicit-null Exp: 0] 3 ms
! 2 172.20.0.11 4 ms
```

## Partie 3 : la protection

### Tâche 6

Chemin principal : PE1 → P2 → PE3, coût 20. Après la perte de PE1–P2 : PE1 → P1 → PE2 → P2 → PE3, coût 40 (P1 → P2 en direct coûterait 30, plus cher que par PE2).

P1 n'est **pas** un LFA : `dist(P1, PE3)` vaut 30, par **deux** chemins à égalité (P1 → PE1 → P2 → PE3 et P1 → PE2 → P2 → PE3). La condition stricte `30 < 10 + 20` est fausse : P1 pourrait renvoyer le trafic à PE1, d'où une boucle pendant la panne. P2 n'est évidemment pas candidat (il est derrière le lien en panne). PE1 n'a donc **aucun** LFA classique pour PE3.

### Tâche 7

```
router isis TRANSIT
 interface GigabitEthernet0/0/0/0
  address-family ipv4 unicast
   fast-reroute per-prefix
   fast-reroute per-prefix ti-lfa
! IOS-XE
router isis TRANSIT
 fast-reroute per-prefix level-2 all
 fast-reroute ti-lfa level-2

RP/0/RP0/CPU0:PE1# show isis fast-reroute 172.20.255.3/32 detail
L2 172.20.255.3/32 [20/115]
     via 172.20.0.3, GigabitEthernet0/0/0/1, P2, SRGB Base: 16000, Weight: 0
       Backup path: TI-LFA (link), via 172.20.0.1, GigabitEthernet0/0/0/0 P1, SRGB Base: 16000, Weight: 0, Metric: 40
         P node: P1.00 [172.20.255.11], Label: ImpNull
         Q node: PE2.00 [172.20.255.2], Label: 16002
         Prefix label: 16003
         Backup-src: 172.20.255.3.00
```

Espace P de PE1 (nœuds joints sans le lien protégé) : P1. Espace Q de PE3 (nœuds qui joignent PE3 sans ce lien) : PE2, P2. P1 et PE2 sont voisins : PE1 envoie à P1 un paquet portant `16002` (va jusqu'à PE2 : depuis P1, c'est le lien direct), puis `16003` (de PE2 vers PE3 par P2). Le secours suit exactement le chemin **après convergence** : pas de second changement de chemin quand IS-IS a fini de converger.

### Tâche 8

Dès que PE1 détecte la panne, il bascule sur le secours préinstallé dans le plan de données (quelques dizaines de millisecondes sur du matériel ; dans EVE, la détection dépend de la perte de porteuse ou des *hellos*, d'où une perte un peu plus longue). IS-IS reconverge ensuite en quelques secondes, et le chemin final est le même que le secours : le trafic ne bouge plus. Côté P2, la coupure par `shutdown` est immédiate pour P2 ; PE1 ne la voit qu'à l'expiration des *hellos* si le lien ne tombe pas de son côté : c'est là que BFD sur les liens du cœur apporte la vraie rapidité.

### Tâche 9

TI-LFA garantit la protection de **toutes** les destinations contre la perte d'un lien, dès qu'un chemin de secours existe : P1, P2, PE2 et PE3 sont protégés depuis PE1 (directement ou par une liste de segments). En revanche, PE3 n'a qu'un lien (vers P2) : la perte de ce lien, ou de P2, l'isole complètement, et aucun mécanisme ne peut le protéger. Il faut un second raccordement de PE3 (vers P1 par exemple) ; on activerait alors la protection des nœuds pour couvrir aussi la panne de P2.

## Réponses aux questions d'entretien

1. *Prefix-SID* : identifiant global d'un préfixe (souvent la loopback d'un nœud), pris dans le SRGB ; *adjacency-SID* : identifiant local d'un lien, qui force le passage par ce lien.
2. Le bloc d'étiquettes réservé aux SID globaux. Identique partout, une destination a la même étiquette sur tous les routeurs.
3. Activer SR partout en gardant LDP préféré, puis préférer SR routeur par routeur, vérifier, et retirer LDP. Avec des îlots LDP, un *mapping server* donne des SID aux préfixes des routeurs sans SR.
4. Un voisin qui joint la destination sans repasser par la source. Dans les anneaux et beaucoup de topologies réelles, aucun voisin ne remplit la condition.
5. Il calcule le chemin après convergence et y pousse le trafic par une liste de segments, quel que soit le voisin : protection de 100 % des liens si la topologie le permet, et pas de changement de chemin après la convergence.
6. P : les nœuds que la source joint sans passer par l'élément protégé. Q : les nœuds qui joignent la destination sans passer par lui. Un nœud PQ, ou un couple P et Q reliés, donne le point de bascule du secours.
