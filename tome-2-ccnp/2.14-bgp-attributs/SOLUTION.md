# Solution · Lab 2.14 · BGP : attributs et choix du meilleur chemin

> Sorties abrégées, données à titre indicatif.

## Partie 1 : l'algorithme

### Tâche 1

Après avoir écarté les chemins inutilisables (prochain saut inaccessible, boucle d'AS), IOS compare dans l'ordre :

1. **Weight** le plus élevé (local au routeur, propre à Cisco).
2. **Local preference** la plus élevée (dans tout l'AS).
3. Chemin **originé localement** (`network`, `aggregate`, redistribution).
4. **AS-path** le plus court.
5. **Origine** la plus basse : `i` (IGP) < `e` (EGP) < `?` (incomplet).
6. **MED** le plus bas (seulement entre chemins venant du même AS voisin, par défaut).
7. **eBGP** avant **iBGP**.
8. **Coût IGP** le plus bas vers le prochain saut.
9. (Partage de charge si `maximum-paths` le permet.)
10. Pour des chemins eBGP : le plus **ancien**.
11. **Identifiant de routeur** le plus bas.
12. Longueur de la liste de clusters la plus courte (réflecteurs de routes).
13. Adresse du voisin la plus basse.

### Tâche 2

```
R3# show ip bgp 8.8.8.0
Paths: (2 available, best #2, table default)
  65200 65300
    10.255.0.2 (metric 11) from 10.255.0.2 (10.255.0.2)
      Origin IGP, localpref 100, valid, internal
  65100 65300
    10.255.0.1 (metric 11) from 10.255.0.1 (10.255.0.1)
      Origin IGP, localpref 100, valid, internal, best
```

Weight 0 et préférence 100 des deux côtés, aucun n'est local, AS-path de longueur 2 des deux côtés, origine `i`, MED non comparé (AS voisins différents), deux chemins iBGP, même coût IGP (11) : la décision se fait sur l'**identifiant de routeur** le plus bas, R1. Même chose pour `1.1.1.0/24`.

## Partie 2 : weight

### Tâche 3

```
R3(config)# ip prefix-list PL-1111 permit 1.1.1.0/24
R3(config)# route-map POIDS-R2 permit 10
R3(config-route-map)#  match ip address prefix-list PL-1111
R3(config-route-map)#  set weight 500
R3(config)# route-map POIDS-R2 permit 20
R3(config)# router bgp 65001
R3(config-router)#  address-family ipv4
R3(config-router-af)#   neighbor 10.255.0.2 route-map POIDS-R2 in
R3# clear ip bgp 10.255.0.2 soft in

R3# show ip bgp 1.1.1.0 | include best|weight
    10.255.0.2 (metric 11) from 10.255.0.2 (10.255.0.2)
      Origin IGP, localpref 100, weight 500, valid, internal, best
```

R1 et R2 n'ont rien remarqué : le *weight* n'est **jamais** transmis. C'est un outil purement local, à utiliser quand un seul routeur doit dévier de la politique commune. On le retire ensuite (`no neighbor 10.255.0.2 route-map POIDS-R2 in`, puis `clear ip bgp 10.255.0.2 soft in`).

## Partie 3 : local preference

### Tâche 4

Sur les routeurs de bordure, en **entrée** des sessions eBGP :

```
R1(config)# route-map ISPA-ENTRANT permit 10
R1(config-route-map)#  set local-preference 200
R1(config)# router bgp 65001
R1(config-router)#  address-family ipv4
R1(config-router-af)#   neighbor 100.64.1.1 route-map ISPA-ENTRANT in

R2(config)# ip prefix-list PL-SAUVEGARDE seq 5 permit 9.9.9.0/24
R2(config)# route-map ISPB-ENTRANT permit 10
R2(config-route-map)#  match ip address prefix-list PL-SAUVEGARDE
R2(config-route-map)#  set local-preference 300
R2(config)# route-map ISPB-ENTRANT permit 20
R2(config-router-af)#   neighbor 100.64.2.1 route-map ISPB-ENTRANT in

R1# clear ip bgp 100.64.1.1 soft in
R2# clear ip bgp 100.64.2.1 soft in
```

La séquence 20 de `ISPB-ENTRANT`, sans condition, est indispensable : sans elle, le refus implicite de la *route-map* rejetterait toutes les autres routes de l'opérateur B.

### Tâche 5

```
R3# show ip bgp
     Network          Next Hop            Metric LocPrf Weight Path
 *>i 1.1.1.0/24       10.255.0.1               0    200      0 65100 65300 i
 *>i 8.8.8.0/24       10.255.0.1               0    200      0 65100 65300 i
 *>i 9.9.9.0/24       10.255.0.2               0    300      0 65200 65300 i
 *>i 100.100.0.0/16   10.255.0.1               0    200      0 65100 i
 *>i 100.200.0.0/16   10.255.0.1               0    200      0 65100 65300 65200 i
 *>  203.0.113.0/24   0.0.0.0                  0         32768 i
```

Un seul chemin par préfixe. Sur R2, le chemin interne via R1 (préférence 200) bat son propre chemin eBGP (préférence 100) : le meilleur chemin de R2 est **interne**, et un routeur n'annonce que son meilleur chemin, jamais un chemin iBGP à un voisin iBGP. R2 n'annonce donc plus rien à R3, sauf `9.9.9.0/24`.

Effet notable : même `100.200.0.0/16`, le réseau de l'opérateur B, est joint **par l'opérateur A** et le transitaire. La *local preference* passe avant la longueur de l'AS-path : c'est exactement ce qu'on a demandé (« tout par l'opérateur A »), mais il faut en être conscient.

### Tâche 6

Après la coupure, la session eBGP de R1 tombe au bout du *hold time* (180 s par défaut, puisque l'interface IOL reste *up*). R1 retire alors ses routes, R2 réannonce ses chemins eBGP, et le trafic sort par l'opérateur B. Jusqu'à 3 minutes de coupure : d'où l'intérêt de minuteries plus courtes (`neighbor … timers 10 30`) ou de BFD (lab 2.16).

## Partie 4 : le trafic entrant

### Tâche 7

```
R2(config)# route-map ISPB-SORTANT permit 10
R2(config-route-map)#  set as-path prepend 65001 65001
R2(config-router-af)#   neighbor 100.64.2.1 route-map ISPB-SORTANT out
R2# clear ip bgp 100.64.2.1 soft out

TRANSIT# show ip bgp 203.0.113.0
  65100 65001
    100.65.1.1 from 100.65.1.1 (100.64.1.1)
      Origin IGP, localpref 100, valid, external, best
  65200 65001 65001 65001
    100.65.2.1 from 100.65.2.1 (100.64.2.1)
      Origin IGP, localpref 100, valid, external
```

On allonge avec **son propre** numéro d'AS : un autre numéro fausserait la détection de boucles.

### Tâche 8

```
ISPB# show ip bgp 203.0.113.0
  65001 65001 65001
    100.64.2.2 from 100.64.2.2 (10.255.0.2)
      Origin IGP, localpref 100, valid, external, best
  65300 65100 65001
    100.65.2.2 from 100.65.2.2 (100.65.0.1)
      Origin IGP, localpref 100, valid, external
```

Pour l'opérateur B, les deux chemins ont la même longueur (3). Le départage se fait plus loin dans l'algorithme : ici le plus ancien chemin eBGP, souvent le chemin direct. Et beaucoup d'opérateurs donnent de toute façon une préférence locale plus élevée aux routes de leurs **clients** qu'à celles de leurs transitaires : l'AS-path n'est alors même pas comparé. Les clients de l'opérateur B continuent donc d'entrer par R2. La solution propre est de **demander** à l'opérateur B de baisser sa préférence locale, par une communauté BGP : lab 2.15.

### Tâche 9

- Origine `i` : préfixe injecté par `network` ou `aggregate-address`. `e` : appris par l'ancien protocole EGP (historique). `?` : injecté par redistribution.
- Le **MED** est comparé seulement entre des chemins reçus du **même AS voisin** (par défaut). Il sert à un AS qui a plusieurs liens vers un même voisin à lui indiquer par quel lien entrer. Ici, NetCorp a un seul lien vers chaque opérateur, et les deux opérateurs sont des AS différents : un MED envoyé à l'un ne serait jamais comparé à un chemin venant de l'autre. `bgp always-compare-med` force la comparaison, mais seulement chez le routeur qui l'active (ici, les opérateurs).

## Réponses aux questions d'entretien

1. Voir la tâche 1.
2. *Weight* : local au routeur, propre à Cisco, jamais transmis. *Local preference* : attribut standard, transmis à tout l'AS par l'iBGP, jamais envoyé aux voisins eBGP.
3. Sortant : *local preference* (ou *weight* sur un seul routeur). Entrant : AS-path (*prepend*), MED vers un même voisin, annonces plus spécifiques, communautés interprétées par l'opérateur.
4. Parce que chaque AS applique d'abord sa propre politique (préférence locale envers ses clients, ses pairs, ses transitaires) : l'AS-path n'est qu'un critère tardif, que les autres peuvent ignorer.
5. Entre chemins venant du même AS voisin. `always-compare-med` compare le MED quel que soit l'AS voisin.
6. Parce que BGP est un protocole à vecteur de chemin : chaque routeur annonce sa propre décision. (L'extension *Add-Path* permet d'en annoncer plusieurs, mais n'est pas activée par défaut.)
