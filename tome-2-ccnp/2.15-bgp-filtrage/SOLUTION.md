# Solution · Lab 2.15 · BGP : filtrage, listes de préfixes, AS-path et communautés

> Sorties abrégées, données à titre indicatif.

## Partie 1 : la fuite de transit

### Tâche 1

```
ISPB# show ip bgp neighbors 100.64.2.2 routes
     Network          Next Hop            Metric LocPrf Weight Path
 *   1.1.1.0/24       100.64.2.2                             0 65001 65001 65001 65100 65300 i
 *   8.8.8.0/24       100.64.2.2                             0 65001 65001 65001 65100 65300 i
 *   100.100.0.0/16   100.64.2.2                             0 65001 65001 65001 65100 i
 *>  203.0.113.0/24   100.64.2.2                             0 65001 65001 65001 i
```

L'opérateur B reçoit de NetCorp toutes les routes de l'opérateur A. Depuis le lab 2.14, le meilleur chemin de R2 pour ces préfixes passe par R1 (préférence 200) : R2 annonce son meilleur chemin à son voisin eBGP, même s'il l'a appris en iBGP. Pour l'instant, ces chemins sont plus longs que ceux du transitaire, donc inutilisés.

### Tâche 2

Transitaire coupé côté ISPB :

```
ISPB# traceroute 100.100.1.1 source Loopback1
  1 100.64.2.2
  2 10.1.2.1
  3 100.64.1.1
```

Le seul chemin restant de l'opérateur B vers l'opérateur A passe par **NetCorp** : R2, R1, puis l'opérateur A. NetCorp transporte le trafic des deux opérateurs, sur ses liens et à ses frais. C'est une **fuite de route** : elle peut saturer les liens de NetCorp, et des fuites de ce genre ont déjà provoqué des incidents majeurs sur Internet.

### Tâche 3

```
R1(config)# ip as-path access-list 1 permit ^$
R1(config)# route-map ISPA-SORTANT permit 10
R1(config-route-map)#  match as-path 1
R1(config-router-af)#   neighbor 100.64.1.1 route-map ISPA-SORTANT out

R2(config)# ip as-path access-list 1 permit ^$
R2(config)# route-map ISPB-SORTANT permit 10
R2(config-route-map)#  match as-path 1
R1# clear ip bgp 100.64.1.1 soft out
R2# clear ip bgp 100.64.2.1 soft out
```

`^$` : AS-path vide, c'est-à-dire une route originée dans l'AS 65001 (le filtre sortant est évalué **avant** l'ajout de 65001 et de l'allongement). Sur R2, la *route-map* `ISPB-SORTANT` existe déjà : on y ajoute la condition, l'allongement est remplacé à la tâche 8. Les opérateurs ne reçoivent plus que `203.0.113.0/24`. Le test de la tâche 2 échoue désormais : c'est le comportement attendu.

### Tâche 4

| Expression | Signification |
|---|---|
| `^65100_` | Routes reçues directement de l'AS 65100 (premier AS du chemin) |
| `_65300$` | Routes originées par l'AS 65300 (dernier AS) |
| `^65100$` | Routes originées par l'AS 65100 et reçues directement de lui |
| `_65200_` | Routes qui ont traversé l'AS 65200, n'importe où dans le chemin |
| `^[0-9]+$` | Routes originées par le voisin direct, quel qu'il soit (un seul AS) |

`_` représente un séparateur (espace, début ou fin), `^` le début, `$` la fin.

## Partie 2 : le filtre d'entrée

### Tâche 5

```
ip prefix-list PL-ENTRANT seq 5 deny 203.0.113.0/24 le 32
ip prefix-list PL-ENTRANT seq 10 deny 10.0.0.0/8 le 32
ip prefix-list PL-ENTRANT seq 15 deny 172.16.0.0/12 le 32
ip prefix-list PL-ENTRANT seq 20 deny 192.168.0.0/16 le 32
ip prefix-list PL-ENTRANT seq 25 deny 0.0.0.0/0
ip prefix-list PL-ENTRANT seq 30 permit 0.0.0.0/0 le 24
!
! R1
route-map ISPA-ENTRANT permit 10
 match ip address prefix-list PL-ENTRANT
 set local-preference 200
!
! R2
route-map ISPB-ENTRANT permit 10
 match ip address prefix-list PL-SAUVEGARDE
 set local-preference 300
route-map ISPB-ENTRANT permit 20
 match ip address prefix-list PL-ENTRANT
```

- `deny 203.0.113.0/24 le 32` : notre préfixe **et** tout ce qu'il contient.
- `deny 0.0.0.0/0` (sans `le`) : la route par défaut seule.
- `permit 0.0.0.0/0 le 24` : tout préfixe de longueur 0 à 24, donc rien de plus spécifique que /24.

L'ordre compte à deux niveaux. Dans la liste, la première ligne qui correspond l'emporte : les refus doivent précéder l'autorisation générale. Dans la *route-map* de R2, `9.9.9.0/24` est traité par la séquence 10 (préférence 300) avant la séquence 20 : il doit donc respecter les règles du filtre, ce qui est le cas. Une *route-map* sans aucune séquence `permit` qui corresponde rejette la route (refus implicite).

### Tâche 6

```
ISPA(config)# ip route 10.99.0.0 255.255.0.0 Null0
ISPA(config)# ip route 100.100.128.0 255.255.255.128 Null0
ISPA(config)# router bgp 65100
ISPA(config-router)#  address-family ipv4
ISPA(config-router-af)#   network 10.99.0.0 mask 255.255.0.0
ISPA(config-router-af)#   network 100.100.128.0 mask 255.255.255.128

R1# show ip bgp 10.99.0.0/16
% Network not in table
```

Les deux préfixes sont **reçus** (on le verrait avec `soft-reconfiguration inbound` et `received-routes`), mais rejetés par la *route-map* d'entrée : ils n'apparaissent pas dans la table BGP de R1. On retire ensuite les annonces sur ISPA.

### Tâche 7

```
R1(config-router-af)#   neighbor 100.64.1.1 maximum-prefix 1000 80
R2(config-router-af)#   neighbor 100.64.2.1 maximum-prefix 1000 80
```

À 800 préfixes, un message d'avertissement ; au-delà de 1 000, la session est fermée (`%BGP-3-MAXPFXEXCEED`) et reste en `Idle (PfxCt)` jusqu'à un `clear`, ou jusqu'à l'expiration d'un délai si l'on ajoute `restart <minutes>`. Avec `warning-only`, on n'a que des avertissements. Avec la table complète d'Internet (environ un million de préfixes en IPv4 aujourd'hui), la valeur doit bien sûr être adaptée.

## Partie 3 : les communautés

### Tâche 8

```
R2(config)# ip bgp-community new-format
R2(config)# route-map ISPB-SORTANT permit 10
R2(config-route-map)#  no set as-path prepend 65001 65001
R2(config-route-map)#  set community 65200:80
R2(config-router-af)#   neighbor 100.64.2.1 send-community
R2# clear ip bgp 100.64.2.1 soft out

ISPB# show ip bgp 203.0.113.0
  65001
    100.64.2.2 from 100.64.2.2 (10.255.0.2)
      Origin IGP, metric 0, localpref 80, valid, external
      Community: 65200:80
  65300 65100 65001
    100.65.2.2 from 100.65.2.2 (100.65.0.1)
      Origin IGP, localpref 100, valid, external, best
```

Indispensables : `set community` dans la *route-map* **et** `neighbor … send-community` (sinon IOS n'envoie pas les communautés). La *route-map* d'entrée de l'opérateur B (`CLIENT-ENTRANT`) reconnaît la communauté et fixe la préférence à 80 : le chemin direct perd contre le chemin du transitaire (préférence 100), **avant même** de comparer les AS-path. Les clients de l'opérateur B joignent maintenant NetCorp par l'opérateur A. Le lien direct reste utilisable en secours : si l'opérateur A tombe, le chemin du transitaire disparaît et celui de R2 redevient le meilleur.

Pour le transitaire, sans allongement, les deux chemins ont la même longueur (2) : `65100 65001` reste préféré grâce à… un critère tardif (ancienneté ou identifiant). Pour verrouiller aussi ce cas, on peut garder un allongement modéré en plus de la communauté : les deux méthodes se complètent.

### Tâche 9

- `no-export` : la route ne doit pas sortir de l'AS qui la reçoit (ni de la confédération).
- `no-advertise` : la route ne doit être annoncée à **aucun** voisin.
- `local-AS` : la route ne doit pas sortir du sous-AS d'une confédération.

Cas d'usage : NetCorp pourrait annoncer à l'opérateur A, en plus de son `/24`, deux `/25` plus spécifiques avec `no-export`, pour répartir finement le trafic entrant entre ses deux liens vers l'opérateur A (si elle en avait deux), sans polluer la table d'Internet avec ces `/25`.

### Tâche 10

- `clear ip bgp *` : coupe et rétablit toutes les sessions. Brutal : coupure du routage.
- `clear ip bgp * soft in` : redemande au voisin toutes ses routes (*route refresh*) et réapplique la politique d'entrée, sans couper la session. `soft out` : renvoie toutes les annonces en réappliquant la politique de sortie.
- *Route refresh* : capacité négociée à l'ouverture de la session, qui permet de redemander les routes. Avant elle, il fallait stocker une copie non filtrée des routes reçues (`soft-reconfiguration inbound`), ce qui consomme beaucoup de mémoire. Aujourd'hui, on ne l'utilise plus que pour voir les routes reçues **avant** la politique (`received-routes`), pendant un dépannage.

## Réponses aux questions d'entretien

1. Une annonce de routes au-delà de ce que prévoit la relation commerciale : un client qui réannonce les routes d'un opérateur à un autre, par exemple. Le client multiconnecté n'annonce que ses propres préfixes (filtre d'AS-path `^$` ou liste de préfixes en sortie).
2. `ge` : longueur minimale du préfixe comparé ; `le` : longueur maximale. Sans eux, la correspondance est exacte.
3. Une liste d'expressions régulières appliquée à l'AS-path. Exemples : `^$` (origine locale), `^65100_` (reçu de 65100), `_65300$` (originé par 65300).
4. Une étiquette de 32 bits (souvent écrite `ASN:valeur`) attachée à une route. Un opérateur publie la signification des communautés qu'il reconnaît (préférence locale, allongement, non-annonce à certains pairs) : le client marque ses routes pour piloter le traitement chez l'opérateur.
5. À se protéger d'un voisin qui enverrait par erreur beaucoup plus de préfixes que prévu (fuite, désagrégation), au risque de saturer la mémoire du routeur.
6. Avec `clear ip bgp … soft in` ou `soft out`, grâce à la capacité *route refresh*.
