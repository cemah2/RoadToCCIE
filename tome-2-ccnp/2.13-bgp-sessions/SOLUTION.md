# Solution · Lab 2.13 · BGP : sessions eBGP et iBGP

> Sorties abrégées, données à titre indicatif.

## Partie 1 : les sessions eBGP

### Tâche 1

```
R2(config)# router bgp 65001
R2(config-router)#  bgp router-id 10.255.0.2
R2(config-router)#  bgp log-neighbor-changes
R2(config-router)#  neighbor 100.64.2.1 remote-as 65200
R2(config-router)#  address-family ipv4
R2(config-router-af)#   neighbor 100.64.2.1 activate

%BGP-5-ADJCHANGE: neighbor 100.64.2.1 Up

R2# show ip bgp summary
Neighbor        V           AS MsgRcvd MsgSent   TblVer  InQ OutQ Up/Down  State/PfxRcd
100.64.2.1      4        65200       8       5        6    0    0 00:00:41        5
```

5 préfixes : `100.200.0.0/16` (l'opérateur B), les trois préfixes du transitaire, et `100.100.0.0/16` (l'opérateur A, vu à travers le transitaire). La colonne `State/PfxRcd` affiche le **nombre de préfixes reçus** quand la session est établie, sinon l'**état** (`Idle`, `Active`…).

### Tâche 2

```
R1# show ip bgp summary | include 100.64
100.64.1.1      4        65100       0       0        1    0    0 never    Active
ISPA#
%TCP-6-BADAUTH: No MD5 digest from 100.64.1.2(31842) to 100.64.1.1(179) tableid - 0
```

L'opérateur exige une signature MD5 dans chaque segment TCP : il ignore ceux de R1, la connexion TCP ne s'établit jamais, la session reste en `Active` (R1 réessaie d'ouvrir la connexion). Correction :

```
R1(config-router)#  neighbor 100.64.1.1 password Bgp!IspA
```

### Tâche 3

```
%BGP-3-NOTIFICATION: sent to neighbor 100.64.1.1 passive 2/2 (peer in wrong AS) 2 bytes FE4C
```

La connexion TCP s'établit, mais le message OPEN annonce l'AS 65100 alors que R1 attend 65101 : R1 envoie une NOTIFICATION (code 2, sous-code 2) et ferme la session.

Les six états :

1. **Idle** : rien ne se passe, en attente d'un événement de démarrage.
2. **Connect** : ouverture de la connexion TCP vers le port 179.
3. **Active** : la connexion a échoué, le routeur réessaie ou attend une connexion entrante.
4. **OpenSent** : TCP établi, message OPEN envoyé.
5. **OpenConfirm** : OPEN reçu et accepté (AS, identifiant, minuteries), en attente d'un KEEPALIVE.
6. **Established** : échange des UPDATE.

## Partie 2 : le maillage iBGP

### Tâche 4

```
R3(config)# router bgp 65001
R3(config-router)#  bgp router-id 10.255.0.3
R3(config-router)#  neighbor 10.255.0.1 remote-as 65001
R3(config-router)#  neighbor 10.255.0.1 update-source Loopback0
R3(config-router)#  neighbor 10.255.0.2 remote-as 65001
R3(config-router)#  neighbor 10.255.0.2 update-source Loopback0
```

Même chose sur R1 et R2 (R1–R2, R1–R3, R2–R3). Les loopbacks ne tombent jamais : tant qu'OSPF trouve un chemin, la session survit à la panne d'un lien. Sans `update-source`, R3 ouvre la connexion avec l'adresse de son interface de sortie (`10.1.3.3`), que R1 ne reconnaît pas comme voisin (il attend `10.255.0.3`) : la session ne s'établit pas.

### Tâche 5

```
R3# show ip bgp 8.8.8.0
BGP routing table entry for 8.8.8.0/24, version 0
Paths: (2 available, no best path)
  65100 65300
    100.64.1.1 (inaccessible) from 10.255.0.1 (10.255.0.1)
      Origin IGP, localpref 100, valid, internal
  65200 65300
    100.64.2.1 (inaccessible) from 10.255.0.2 (10.255.0.2)
```

En iBGP, le **prochain saut n'est pas modifié** : R3 reçoit `100.64.1.1`, l'adresse de l'opérateur, qu'OSPF ne connaît pas. Une route dont le prochain saut est inaccessible n'est jamais choisie. Correction sur R1 et R2 :

```
R1(config-router-af)#   neighbor 10.255.0.2 next-hop-self
R1(config-router-af)#   neighbor 10.255.0.3 next-hop-self
```

L'autre solution, annoncer les liens des opérateurs dans OSPF (en interface passive), est interdite par la consigne : elle mélange des adresses externes dans l'IGP.

### Tâche 6

Règle de **non-réannonce iBGP** (*iBGP split horizon*) : une route apprise d'un voisin iBGP n'est jamais réannoncée à un autre voisin iBGP. Comme l'AS-path ne change pas à l'intérieur d'un AS, c'est le seul moyen d'éviter les boucles. Pour que chaque routeur apprenne tout, il faut donc que chacun parle à tous. À grande échelle (n × (n−1)/2 sessions), on utilise des **réflecteurs de routes** (lab 2.17) ou des **confédérations**.

## Partie 3 : annoncer le préfixe

### Tâche 7

Avec `mask 255.255.254.0`, rien n'est annoncé : la table de routage de R3 contient `203.0.113.0/24` (Loopback1), pas `203.0.113.0/23`. La correspondance doit être **exacte**.

```
R3(config-router-af)#   no network 203.0.113.0 mask 255.255.254.0
R3(config-router-af)#   network 203.0.113.0 mask 255.255.255.0

TRANSIT# show ip bgp 203.0.113.0
Paths: (2 available, best #1, table default)
  65100 65001
    100.65.1.1 from 100.65.1.1 (100.64.1.1)
      Origin IGP, localpref 100, valid, external, best
  65200 65001
    100.65.2.1 from 100.65.2.1 (100.64.2.1)
      Origin IGP, localpref 100, valid, external
```

### Tâche 8

```
R3# ping 8.8.8.8
.....
R3# ping 8.8.8.8 source Loopback1
!!!!!
```

Sans source, R3 utilise l'adresse de son interface de sortie (`10.1.3.3`) : le transitaire n'a aucune route vers `10.0.0.0/8` et ne peut pas répondre. Seul `203.0.113.0/24` est connu d'Internet. Dans la réalité, les postes internes sortiraient par un NAT vers ce préfixe.

### Tâche 9

Pour `8.8.8.0/24`, R1 et R2 ont chacun un chemin eBGP de même longueur (`65100 65300` et `65200 65300`) : chacun préfère le sien (eBGP plutôt qu'iBGP) et l'annonce à R3. Sur R3, tout est égal (préférence locale, longueur, origine, MED non comparé entre AS différents, iBGP des deux côtés, même coût IGP) jusqu'au critère de **l'identifiant de routeur le plus petit** : R1 (`10.255.0.1`).

Pour `100.200.0.0/16`, R1 connaît `65100 65300 65200` par l'opérateur A et `65200` par R2. Son meilleur chemin est celui de R2 (AS-path plus court), appris en iBGP : il ne le réannonce pas à R3. R3 ne voit donc que le chemin de R2.

## Réponses aux questions d'entretien

1. eBGP : entre AS différents, TTL 1 par défaut, prochain saut remplacé par l'adresse de l'émetteur, distance 20. iBGP : dans le même AS, TTL 255, prochain saut conservé, distance 200, pas de réannonce entre voisins iBGP.
2. Pour que la session ne dépende d'aucune interface physique : tant qu'un chemin IGP existe entre les loopbacks, la session tient.
3. À remplacer, dans les annonces iBGP, le prochain saut externe par l'adresse du routeur de bordure, connue de l'IGP.
4. `Active` : la connexion TCP n'aboutit pas (adresse ou route manquante, filtrage, authentification, mauvais `update-source`). `Idle` : le routeur n'essaie pas (voisin administrativement désactivé, nombre maximal de préfixes atteint, aucune route vers le voisin, ou attente après une erreur).
5. Elle injecte dans BGP un préfixe **présent dans la table de routage** avec exactement ce masque, quelle que soit sa source (connectée, statique, IGP). Elle n'active pas BGP sur des interfaces, contrairement aux IGP.
6. À cause de la règle de non-réannonce iBGP, qui remplace la détection de boucle par l'AS-path à l'intérieur d'un AS.
