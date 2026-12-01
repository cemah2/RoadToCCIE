# Solution · Lab 3.20 · BGP opérateur : réflecteurs hiérarchiques, communautés et RPKI

> Sorties abrégées, données à titre indicatif.

## Partie 1 : l'iBGP hiérarchique

### Tâche 1

```
! P1 (IOS XR)
router bgp 64500
 bgp cluster-id 172.20.255.11
 neighbor-group CLIENTS-RR
  remote-as 64500
  update-source Loopback0
  address-family ipv4 unicast
   route-reflector-client
 neighbor 172.20.255.1
  use neighbor-group CLIENTS-RR
 neighbor 172.20.255.2
  use neighbor-group CLIENTS-RR
 neighbor 172.20.255.12
  use neighbor-group CLIENTS-RR

! P2 (IOS-XE)
router bgp 64500
 bgp cluster-id 172.20.255.12
 neighbor 172.20.255.11 remote-as 64500
 neighbor 172.20.255.3 remote-as 64500
 address-family ipv4
  neighbor 172.20.255.11 activate
  neighbor 172.20.255.11 send-community both
  neighbor 172.20.255.3 activate
  neighbor 172.20.255.3 send-community both
  neighbor 172.20.255.3 route-reflector-client
```

Le `cluster-id` vaut par défaut le *router-id* ; on le fixe pour qu'il soit stable et lisible. Si P1 et P2 avaient le même, chacun rejetterait les routes réfléchies par l'autre (son propre `cluster-id` dans la `cluster-list` signale une boucle) : PE3 serait coupé du reste. Deux réflecteurs **redondants d'un même cluster** partagent volontairement leur identifiant, mais ils ont alors les mêmes clients.

### Tâche 2

```
RP/0/RP0/CPU0:PE1# show bgp 100.100.0.0/16
  65400
    172.20.255.3 (metric 20) from 172.20.255.11 (172.20.255.3)
      Origin IGP, localpref 150, valid, internal, best, group-best
      Received Path ID 0, Local Path ID 1, version 21
      Community: 64500:200
      Originator: 172.20.255.3, Cluster list: 172.20.255.11, 172.20.255.12
```

PE3 a posé le *next-hop* (`next-hop-self`), la *local-preference* et la communauté ; P2 a ajouté son `cluster-id` et l'`originator-id` (PE3) ; P1 a ajouté le sien en tête de la `cluster-list`. Aucun réflecteur ne change le *next-hop*.

### Tâche 3

Oui, les réflecteurs installent ces routes (ils ont un *next-hop* joignable) ; mais le trafic entre PE est **étiqueté** par LDP vers la loopback du PE de sortie : P1 et P2 commutent des étiquettes, sans jamais consulter BGP. Un cœur sans BGP peut donc avoir des P qui ne connaissent pas la table Internet du tout : on peut même placer les réflecteurs hors du chemin du trafic (ou empêcher l'installation dans la table, `table-policy` sur IOS XR, `table-map … filter` sur IOS-XE).

## Partie 2 : la politique commerciale

### Tâche 4

```
prefix-set PS-NETCORP
  192.0.2.0/24
end-set
community-set CS-SECOURS
  64500:80
end-set
route-policy CLIENT-NETCORP-ENTRANT
  if destination in PS-NETCORP then
    if community matches-any CS-SECOURS then
      set local-preference 80
    else
      set local-preference 200
    endif
    set community (64500:100) additive
    pass
  else
    drop
  endif
end-policy
router bgp 64500
 neighbor 172.22.1.2
  remote-as 65001
  address-family ipv4 unicast
   send-community-ebgp
   route-policy CLIENT-NETCORP-ENTRANT in
   route-policy VERS-CLIENT out
   maximum-prefix 10 80
```

`additive` garde les communautés du client (dont `64500:3000`, tâche 7). Sans `send-community-ebgp`, IOS XR n'envoie pas les communautés à un voisin eBGP.

### Tâche 5

```
! PE2 (amont) ; PE3 est identique avec 64500:200, local-preference 150 et un filtre ^65400$
route-map AMONT-ENTRANT deny 5
 match rpki invalid
route-map AMONT-ENTRANT permit 10
 set local-preference 100
 set community 64500:300 additive
route-map VERS-AMONT permit 10
 match community CL-CLIENTS
route-map VERS-AMONT permit 20
 match community CL-TRANSITNET
router bgp 64500
 address-family ipv4
  network 198.18.0.0 mask 255.254.0.0 route-map ORIGINE-TRANSITNET
  neighbor 172.22.2.2 route-map AMONT-ENTRANT in
  neighbor 172.22.2.2 route-map VERS-AMONT out

UPSTREAM# show ip bgp
     Network          Next Hop            Metric LocPrf Weight Path
 *>  192.0.2.0        172.22.2.1                             0 64500 65001 i
 *>  198.18.0.0/15    172.22.2.1                             0 64500 i
```

Les routes du pair (`64500:200`) ne partent pas vers l'amont, celles de l'amont (`64500:300`) ne partent pas vers le pair : TransitNet ne paie jamais pour faire transiter le trafic d'un autre. C'est la règle *valley-free* : une route apprise d'un pair ou d'un fournisseur ne s'annonce qu'aux clients. La séquence `deny 5` (RPKI) n'a d'effet qu'une fois le validateur raccordé (partie 3).

### Tâche 6

Le trafic de CE-NC vers `198.51.100.1` sort par PE1, traverse le cœur en MPLS et sort par PE2 vers l'amont. Retour normal par PE2, puis PE1.

Mais avant RPKI, l'amont annonce **aussi** `192.0.2.0/25`, plus précis que `192.0.2.0/24` de NetCorp : la *local-preference* ne compare que des routes d'un même préfixe, et la recherche du préfixe le plus long l'emporte. Tout le trafic de TransitNet vers `192.0.2.0` à `192.0.2.127` part vers l'amont : un **détournement** (accidentel ici, malveillant ailleurs). Le pair, lui, annonce `192.0.2.0/24` (même préfixe que NetCorp) : sa *local-preference* (150) perd face au client (200), le trafic n'est pas détourné, mais l'annonce invalide est propagée.

### Tâche 7

```
ip bgp-community new-format
route-map VERS-TRANSITNET permit 10
 set community 64500:3000
router bgp 65001
 address-family ipv4
  neighbor 172.22.1.1 send-community
  neighbor 172.22.1.1 route-map VERS-TRANSITNET out
```

PE3 : `route-map VERS-PAIR deny 5` / `match community CL-PAS-AUX-PAIRS` retire NetCorp de ce qui part vers le pair ; l'amont le reçoit toujours. Les communautés d'action laissent le client piloter sa propre politique sans ticket ni changement chez l'opérateur.

## Partie 3 : la sécurité du routage

### Tâche 8

```
router bgp 64500
 bgp rpki server tcp 172.30.1.10 port 3323 refresh 60

PE2# show ip bgp rpki servers
BGP SOVC neighbor is 172.30.1.10/3323 connected to port 3323
  Flags 64, Refresh time is 60, Serial number is 1, Session ID is 4321
  InQ has 0 messages, OutQ has 0 messages, formatted msg 4
  Session IO flags 3, Session flags 4008
    Neighbor Statistics:
      Prefixes 4
PE2# show ip bgp
     Network          Next Hop            Metric LocPrf Weight Path
 V*>  0.0.0.0          172.22.2.2                    100      0 65300 i
 I*>  192.0.2.0/25     172.22.2.2               0    100      0 65300 i
 V*>  198.51.100.0     172.22.2.2               0    100      0 65300 i
 N*>  203.0.113.0      172.22.2.2               0    100      0 65300 i
```

- `192.0.2.0/25` : **invalide**, une ROA couvre ce préfixe (`192.0.2.0/24`, longueur maximale 24, AS 65001) mais ni la longueur ni l'AS d'origine ne correspondent.
- `192.0.2.0/24` du pair : **invalide**, bon préfixe mais mauvais AS d'origine (65400 au lieu de 65001).
- `203.0.113.0/24` : **non trouvé**, aucune ROA ne le couvre.

La route par défaut apparaît selon les versions en `V` ou `N` : aucune ROA ne la couvre en principe, elle est le plus souvent `N`.

### Tâche 9

Avec `match rpki invalid` en `deny`, les deux annonces invalides disparaissent : le trafic vers `192.0.2.10` revient vers NetCorp. On ne rejette pas les routes « non trouvées » : une grande partie d'Internet n'a pas encore de ROA, les rejeter couperait des réseaux légitimes. Selon les versions d'IOS-XE, une route invalide peut aussi être exclue du meilleur chemin dès que la validation est active ; la règle explicite reste la plus claire et la plus portable.

### Tâche 10

La validation d'origine vérifie qu'un AS a le droit d'**annoncer** un préfixe, et jusqu'à quelle longueur. Elle ne vérifie pas le reste du chemin : un attaquant qui ajoute le bon AS d'origine à la fin d'un chemin falsifié passe le contrôle. ASPA (autorisations entre fournisseurs et clients) détecte les fuites et une partie des chemins falsifiés ; BGPsec signe chaque saut, mais reste peu déployé. Les validateurs se placent près des routeurs de bordure, au moins deux (et de deux logiciels différents), avec des sessions RTR depuis chaque routeur de bordure ; si tous tombent, les routes redeviennent « non trouvées » et passent (*fail-open*).

## Réponses aux questions d'entretien

1. `originator-id` : le routeur qui a injecté la route dans l'AS ; `cluster-list` : les clusters traversés. Ils empêchent les boucles de réflexion.
2. Un réflecteur client d'un autre réflecteur : pour les très grands réseaux (régions, points de présence), où un seul niveau ferait trop de sessions.
3. Une route apprise d'un pair ou d'un fournisseur ne s'annonce qu'aux clients ; une route de client s'annonce à tout le monde.
4. Les communautés suivent la route d'un bout à l'autre de l'AS : la politique se décide une fois, à l'entrée, et s'applique partout à la sortie, sans maintenir de listes de préfixes.
5. Que l'AS d'origine est autorisé à annoncer le préfixe à cette longueur : valide, invalide, non trouvé.
6. Parce que l'absence de ROA est encore fréquente : rejeter le « non trouvé » couperait des réseaux légitimes.
