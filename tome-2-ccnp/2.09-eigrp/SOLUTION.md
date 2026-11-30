# Solution · Lab 2.09 · EIGRP classique puis nommé : DUAL, partage inégal, stub et résumés

> Sorties abrégées, données à titre indicatif. Les valeurs calculées reposent sur les caractéristiques des interfaces IOL : Ethernet à 10 Mb/s et 1000 µs, loopback à 8 Gb/s et 5000 µs.

## Partie 1 : DUAL à la main

### Tâche 1

Métrique classique = 256 × (10⁷ / BP minimale + Σ délais / 10).

| Chemin de R1 vers `192.168.40.0/24` | BP minimale | Délais (µs) | Métrique |
|---|---|---|---|
| Par R2 | 100 000 kb/s → 100 | 1000 (R1 e0/0) + 1000 (R2 e0/1) + 5000 (R4 Lo1) = 7000 → 700 | 256 × 800 = **204 800** |
| Par R3 | 10 000 kb/s (lien R1–R3) → 1000 | 1000 + 1000 + 5000 = 7000 → 700 | 256 × 1700 = **435 200** |

Distances annoncées :

- **R2** : 100 000 kb/s → 100 ; 1000 + 5000 = 6000 µs → 600, donc 256 × 700 = **179 200** ;
- **R3** : 100 000 kb/s (le lien R3–R4 est rapide) → 100 ; 600, donc **179 200**.

Successeur : **R2** (FD = 204 800). Condition de faisabilité pour R3 : RD 179 200 < FD 204 800 → R3 est **successeur faisable**.

```
R1# show ip eigrp topology 192.168.40.0/24
EIGRP-IPv4 Topology Entry for AS(100)/ID(10.255.0.1) for 192.168.40.0/24
  State is Passive, Query origin flag is 1, 1 Successor(s), FD is 204800
  Descriptor Blocks:
  10.1.2.2 (Ethernet0/0), from 10.1.2.2, Send flag is 0x0
      Composite metric is (204800/179200), route is Internal
  10.1.3.3 (Ethernet0/1), from 10.1.3.3, Send flag is 0x0
      Composite metric is (435200/179200), route is Internal
```

### Tâche 2

| Chemin de R1 vers `10.2.4.0/24` | Métrique | RD |
|---|---|---|
| Par R2 | 256 × (100 + 200) = **76 800** | 256 × (100 + 100) = 51 200 |
| Par R3 | 256 × (1000 + 300) = 332 800 | 256 × (100 + 200) = **76 800** |

RD de R3 = 76 800, égale à la FD, et non strictement inférieure : R3 n'est **pas** successeur faisable. Pour aller vers `10.2.4.0/24`, R3 doit traverser R4 : du point de vue de R1, rien ne garantit que son chemin ne repasse pas par R1. DUAL refuse de prendre le risque.

### Tâche 3

```
R1# debug eigrp fsm
(coupure de R1 e0/0 et R2 e0/0)
DUAL: Find FS for dest 192.168.40.0/24. FD is 204800, RD is 204800
DUAL:    10.1.3.3 metric 435200/179200 found Dmin is 435200
DUAL: Removing dest 192.168.40.0/24, nexthop 10.1.2.2
...
DUAL: Find FS for dest 10.2.4.0/24. FD is 76800, RD is 76800
DUAL:    10.1.3.3 metric 332800/76800 not found Dmin is 332800
DUAL: Dest 10.2.4.0/24 entering active state for tid 0.
DUAL: Going from state 1 to state 3
...
DUAL: Dest 10.2.4.0/24 (0) not active anymore
```

- `192.168.40.0/24` : un successeur faisable existe, la bascule est **immédiate et locale**, sans aucun échange.
- `10.2.4.0/24` : pas de successeur faisable, la route passe en état **actif**. R1 envoie des **requêtes** (*queries*) à tous ses voisins et attend toutes les réponses avant de choisir. La convergence dépend alors du réseau entier.

On rétablit ensuite le lien (`no shutdown` des deux côtés), puis `undebug all`.

### Partie 2 : partage de charge

### Tâche 4

435 200 / 204 800 ≈ 2,13 : il faut `variance 3` (la métrique d'un chemin doit être inférieure à variance × FD, **et** le chemin doit être un successeur faisable).

```
R1(config)# router eigrp 100
R1(config-router)#  variance 3

R1# show ip route 192.168.40.0
Routing entry for 192.168.40.0/24
  Known via "eigrp 100", distance 90, metric 204800, type internal
  Routing Descriptor Blocks:
  * 10.1.2.2, from 10.1.2.2, via Ethernet0/0
      Route metric is 204800, traffic share count is 85
    10.1.3.3, from 10.1.3.3, via Ethernet0/1
      Route metric is 435200, traffic share count is 40
```

Le trafic est réparti à peu près dans le rapport inverse des métriques. Pour `10.2.4.0/24`, R3 n'est pas successeur faisable : il ne sera **jamais** utilisé, quelle que soit la variance. C'est ce qui garantit l'absence de boucle.

## Partie 3 : limiter les requêtes

### Tâche 5

Une route active attend la réponse de **tous** les voisins interrogés, qui interrogent à leur tour leurs propres voisins. Si une réponse ne revient pas dans le délai *active timer* (3 minutes par défaut), la route est **SIA** : le voisin fautif est réinitialisé, avec toutes les routes apprises de lui. Dans un grand réseau plat, les requêtes se propagent partout, et un lien lent ou un routeur surchargé suffit à provoquer des SIA. Les mécanismes SIA-Query et SIA-Reply limitent les dégâts ; les routeurs *stub* et les résumés limitent la **portée** des requêtes.

### Tâche 6

```
R5(config)# router eigrp 100
R5(config-router)#  eigrp stub connected summary

R1# show ip eigrp neighbors detail | include Stub|Suppress
   Stub Peer Advertising (CONNECTED SUMMARY ) Routes
   Suppressing queries
```

R1 n'enverra **plus de requêtes** à R5 : un routeur *stub* n'a par définition aucun chemin de rechange à proposer. Lors de la tâche 3, R1 aurait sinon interrogé R5 et attendu sa réponse. De plus, R5 n'annonce que ses réseaux connectés et ses résumés : il ne peut pas devenir un transit par erreur.

## Partie 4 : le mode nommé

### Tâche 7

```
R1(config)# router eigrp 100
R1(config-router)#  eigrp upgrade-cli NETCORP
Configuration will be converted from router eigrp 100 to router eigrp NETCORP.
Are you sure you want to proceed? ? [yes/no]: yes
EIGRP: Conversion of router eigrp 100 to router eigrp NETCORP - Completed.

R1# show running-config | section router eigrp
router eigrp NETCORP
 !
 address-family ipv4 unicast autonomous-system 100
  !
  topology base
   variance 3
  exit-af-topology
  network 10.0.0.0
  eigrp router-id 10.255.0.1
 exit-address-family
```

La conversion est faite **sans réinitialiser les voisinages** (`show ip eigrp neighbors` : les compteurs *Uptime* continuent). La configuration est regroupée dans trois sous-modes : `address-family` (le processus), `af-interface` (les réglages par interface) et `topology base` (les réglages de la table : variance, redistribution, distance).

### Tâche 8

```
R1# show eigrp address-family ipv4 topology 192.168.40.0/24
EIGRP-IPv4 VR(NETCORP) Topology Entry for AS(100)/ID(10.255.0.1) for 192.168.40.0/24
  State is Passive, Query origin flag is 1, 1 Successor(s), FD is 465305600, RIB is 3635200
  Descriptor Blocks:
  10.1.2.2 (Ethernet0/0), from 10.1.2.2, Send flag is 0x0
      Composite metric is (465305600/399769600), route is Internal
  10.1.3.3 (Ethernet0/1), from 10.1.3.3, Send flag is 0x0
      Composite metric is (524288000/399769600), route is Internal
```

Dès qu'un routeur passe en mode nommé, il annonce des **métriques larges** (64 bits) : débit = 65 536 × 10⁷ / BP, latence = 65 536 × délai en µs. La table de routage reçoit la métrique divisée par 128 (*RIB scale*).

- Par R2 : 6 553 600 + 65 536 × 7000 = 465 305 600.
- Par R3 : 65 536 000 + 458 752 000 = 524 288 000.

En métrique large, le délai pèse **dix fois plus**, relativement au débit, qu'en mode classique : l'écart entre les deux chemins se réduit (rapport 1,13 au lieu de 2,13). R3 reste successeur faisable (RD 399 769 600 < FD). `variance 2` suffit désormais. Avec `variance 3`, le partage de charge continue, mais la valeur ne correspond plus à l'intention. On corrige :

```
R1(config)# router eigrp NETCORP
R1(config-router)#  address-family ipv4 unicast autonomous-system 100
R1(config-router-af)#   topology base
R1(config-router-af-topology)#    variance 2
```

Pendant une migration progressive, des routeurs classiques et nommés cohabitent : la métrique est convertie à la frontière. Il vaut mieux migrer tout un domaine dans la même fenêtre pour garder des métriques cohérentes.

### Tâche 9

```
R4(config-router-af)#   af-interface Ethernet0/0
R4(config-router-af-interface)#    summary-address 192.168.40.0 255.255.254.0
R4(config-router-af)#   af-interface Ethernet0/1
R4(config-router-af-interface)#    summary-address 192.168.40.0 255.255.254.0

R1# show ip route eigrp | include 192.168
D        192.168.40.0/23 [90/3635200] via 10.1.2.2, Ethernet0/0
                         [90/4096000] via 10.1.3.3, Ethernet0/1
D        192.168.50.0/24 [90/3584000] via 10.1.5.5, Ethernet0/2
```

R4 installe une route de rejet `192.168.40.0/23` vers `Null0` (distance 5). Pour les requêtes : si `192.168.40.0/24` disparaît chez R4, R2 et R3 ne connaissent que le `/23`. Une requête sur le `/24` reçoit immédiatement la réponse « inconnu » de leur part, sans se propager plus loin. Les résumés, comme les routeurs *stub*, **bornent** les requêtes.

### Tâche 10

```
Rx(config-router-af)#   af-interface default
Rx(config-router-af-interface)#    authentication mode hmac-sha-256 Eigrp!Lab2026
```

`af-interface default` s'applique à toutes les interfaces du processus. Tant qu'un seul côté est configuré, le voisinage tombe au bout du *hold time* (15 s) et ne remonte pas :

```
%DUAL-5-NBRCHANGE: EIGRP-IPv4 100: Neighbor 10.1.2.2 (Ethernet0/0) is down: holding time expired
R1# debug eigrp packets terse
EIGRP: Et0/0: ignored packet from 10.1.2.2, opcode = 5 (missing authentication)
```

En mode classique, seule l'authentification MD5 par *key chain* existe. HMAC-SHA-256 n'est disponible qu'en mode nommé.

## Réponses aux questions d'entretien

1. **FD** : meilleure métrique connue vers la destination depuis le dernier passage en état passif. **RD** : métrique annoncée par un voisin (sa propre distance). **Successeur** : voisin du meilleur chemin. **Successeur faisable** : voisin dont la RD est strictement inférieure à la FD ; il garantit l'absence de boucle et sert de secours immédiat.
2. La route passe en état actif. Le routeur interroge tous ses voisins et attend toutes les réponses avant de recalculer. En l'absence de réponse, la route devient SIA.
3. Grâce à la condition de faisabilité : un successeur faisable ne peut pas créer de boucle, même avec une métrique plus élevée. OSPF ne dispose d'aucune garantie équivalente pour un chemin plus coûteux.
4. À ne jamais recevoir de requêtes et à ne pas servir de transit. Il peut annoncer ses réseaux connectés, ses résumés, ses routes statiques, ses routes redistribuées, ou seulement une liste filtrée (*leak-map*) ; ou rien du tout (*receive-only*).
5. Toute la configuration au même endroit, les métriques larges (adaptées aux liens au-delà de 1 Gb/s), l'authentification HMAC-SHA-256, IPv4 et IPv6 dans un même processus, et la possibilité de VRF par famille d'adresses.
6. Le numéro de système autonome, les coefficients K, le même sous-réseau primaire sur l'interface, l'authentification. Les minuteries *hello* et *hold* peuvent différer (contrairement à OSPF).
