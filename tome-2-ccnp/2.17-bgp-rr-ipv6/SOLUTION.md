# Solution · Lab 2.17 · BGP : réflecteurs de routes et MP-BGP IPv6

> Sorties abrégées, données à titre indicatif.

## Partie 1 : le problème

### Tâche 1

```
C3# show ip bgp 100.100.0.0
% Network not in table
RR1# show ip bgp 100.100.0.0 | include from
    10.255.0.11 from 10.255.0.11 (10.255.0.11)
EXT1# show ip bgp 203.0.113.0
% Network not in table
```

RR1 apprend les routes de C1 et de C2, mais ne les transmet à personne : **une route apprise d'un voisin iBGP n'est jamais réannoncée à un autre voisin iBGP**. Un « routeur central » iBGP ordinaire est un cul-de-sac. Il faudrait soit le maillage complet (C1–C2, C1–C3, C2–C3…), soit faire de RR1 un réflecteur.

## Partie 2 : un réflecteur

### Tâche 2

```
RR1(config)# router bgp 65001
RR1(config-router)#  address-family ipv4
RR1(config-router-af)#   neighbor 10.255.0.11 route-reflector-client
RR1(config-router-af)#   neighbor 10.255.0.12 route-reflector-client
RR1(config-router-af)#   neighbor 10.255.0.13 route-reflector-client
```

Rien à changer sur les clients : ils ne savent même pas qu'ils parlent à un réflecteur.

```
C3# show ip bgp 100.100.0.0
  65100
    10.255.0.11 (metric 21) from 10.255.0.1 (10.255.0.1)
      Origin IGP, metric 0, localpref 100, valid, internal, best
      Originator: 10.255.0.11, Cluster list: 10.255.0.1
```

- **`ORIGINATOR_ID`** : l'identifiant du routeur qui a injecté la route dans l'AS (C1). Si une route revient à son auteur, il la rejette.
- **`CLUSTER_LIST`** : la liste des clusters (réflecteurs) traversés. Un réflecteur qui voit son propre identifiant de cluster dans la liste rejette la route.

Ces deux attributs remplacent, à l'intérieur de l'AS, la détection de boucles que l'AS-path assure entre les AS.

### Tâche 3

Le prochain saut reste **C1** (`10.255.0.11`, grâce au `next-hop-self` de C1) : un réflecteur **ne modifie pas** le prochain saut. Les paquets de C3 vers `100.100.0.0/16` suivent donc le chemin OSPF le plus court vers C1, qui passe ici par RR1 ou RR2 selon les coûts. Le réflecteur n'est qu'un relais d'informations de contrôle : il pourrait même être hors du chemin des données.

## Partie 3 : deux réflecteurs

### Tâche 4

Sur RR1 (même chose sur RR2) :

```
router bgp 65001
 neighbor CLIENTS peer-group
 neighbor CLIENTS remote-as 65001
 neighbor CLIENTS update-source Loopback0
 neighbor 10.255.0.11 peer-group CLIENTS
 neighbor 10.255.0.12 peer-group CLIENTS
 neighbor 10.255.0.13 peer-group CLIENTS
 neighbor 10.255.0.2 remote-as 65001
 neighbor 10.255.0.2 update-source Loopback0
 address-family ipv4
  neighbor CLIENTS route-reflector-client
  neighbor 10.255.0.11 activate
  neighbor 10.255.0.12 activate
  neighbor 10.255.0.13 activate
  neighbor 10.255.0.2 activate
```

Sur chaque client, une seconde session vers `10.255.0.2`. Un *peer-group* regroupe la configuration commune : on la tape une fois, et IOS calcule les mises à jour une seule fois pour tout le groupe.

```
C3# show ip bgp 100.100.0.0
Paths: (2 available, best #1)
  65100
    10.255.0.11 (metric 21) from 10.255.0.1 (10.255.0.1)
      Originator: 10.255.0.11, Cluster list: 10.255.0.1
  65100
    10.255.0.11 (metric 21) from 10.255.0.2 (10.255.0.2)
      Originator: 10.255.0.11, Cluster list: 10.255.0.2
```

Deux chemins identiques, un par réflecteur. Le départage se fait sur l'identifiant du voisin (RR1).

### Tâche 5

```
RR1(config-router)#  neighbor CLIENTS shutdown
```

Les clients reçoivent une notification, retirent les chemins de RR1 et utilisent immédiatement ceux de RR2 : le trafic n'est pas interrompu, puisque le prochain saut (C1) n'a pas changé. On rétablit avec `no neighbor CLIENTS shutdown`.

### Tâche 6

| | Même identifiant de cluster | Identifiants différents (défaut : identifiant de routeur) |
|---|---|---|
| Avantage | Moins de copies : un réflecteur rejette les routes que l'autre lui réfléchit (son identifiant est dans la liste). Moins de mémoire. | Plus robuste : si un client perd sa session avec un réflecteur, il reçoit quand même les routes par l'autre, qui les a reçues du premier. |
| Inconvénient | Un client qui n'a de session qu'avec un seul réflecteur peut perdre des routes si l'autre réflecteur était le seul à les connaître. | Davantage de chemins à stocker et de mises à jour. |

Les recommandations ont évolué : on choisit aujourd'hui le plus souvent des identifiants **différents**, et des clients reliés aux deux réflecteurs.

## Partie 4 : IPv6

### Tâche 7

```
C1(config-router)#  address-family ipv6
C1(config-router-af)#   neighbor 10.255.0.1 activate
C1(config-router-af)#   neighbor 10.255.0.1 next-hop-self

C3# show bgp ipv6 unicast 2001:db8:a::/48
  65100
    ::FFFF:10.255.0.11 (inaccessible) from 10.255.0.1 (10.255.0.1)
      Origin IGP, localpref 100, valid, internal
```

MP-BGP sait transporter IPv6 sur une session IPv4 (c'est juste une famille d'adresses de plus). Mais le prochain saut doit être une adresse **IPv6** : sur une session IPv4, `next-hop-self` met l'adresse IPv4 de C1 sous forme mappée (`::FFFF:10.255.0.11`). Aucune route IPv6 ne mène à cette adresse : la route est inutilisable. Correction possible : `set ipv6 next-hop 2001:DB8:FFFF::11` dans une *route-map* sortante. Plus simple et plus lisible : des sessions IPv6 natives. On retire donc ces activations.

### Tâche 8

Sur les réflecteurs :

```
 neighbor CLIENTS6 peer-group
 neighbor CLIENTS6 remote-as 65001
 neighbor CLIENTS6 update-source Loopback0
 neighbor 2001:DB8:FFFF::11 peer-group CLIENTS6
 neighbor 2001:DB8:FFFF::12 peer-group CLIENTS6
 neighbor 2001:DB8:FFFF::13 peer-group CLIENTS6
 neighbor 2001:DB8:FFFF::2 remote-as 65001
 neighbor 2001:DB8:FFFF::2 update-source Loopback0
 address-family ipv6
  neighbor CLIENTS6 route-reflector-client
  neighbor 2001:DB8:FFFF::11 activate
  ...
```

Sur C1 et C3, `next-hop-self` dans la famille IPv6 : le prochain saut devient leur Loopback0 IPv6, annoncée par OSPFv3.

```
C3# show bgp ipv6 unicast 2001:db8:a::/48
    2001:DB8:FFFF::11 (metric 20) from 2001:DB8:FFFF::1 (10.255.0.1)
      Origin IGP, localpref 100, valid, internal, best
      Originator: 10.255.0.11, Cluster list: 10.255.0.1
C2# ping 2001:db8:a::1 source Loopback1
!!!!!
```

Les identifiants de routeur BGP restent des valeurs sur 32 bits (ici les adresses IPv4) : `Originator` et `Cluster list` aussi, même en IPv6.

### Tâche 9

Si deux bordures annoncent le même préfixe, le réflecteur choisit un meilleur chemin et ne réfléchit **que** celui-là. Les clients ne voient jamais l'autre : pas de partage de charge, et une bascule plus lente (il faut attendre que le réflecteur annonce le chemin de secours). Solutions : **Add-Path** (annoncer plusieurs chemins), des identifiants de route distincts (*route distinguishers* différents par bordure, dans un contexte MPLS VPN), ou des réflecteurs placés de façon à refléter des choix « optimaux » (*BGP Optimal Route Reflection*).

## Réponses aux questions d'entretien

1. Pour éviter le maillage complet iBGP. Ils assouplissent la règle de non-réannonce : un réflecteur peut réannoncer des routes iBGP à ses clients.
2. Route d'un client : vers les clients et les non-clients. Route d'un non-client : vers les clients seulement. Route eBGP : vers tous. Le réflecteur n'annonce que son meilleur chemin.
3. À empêcher les boucles à l'intérieur de l'AS : un routeur rejette une route dont il est l'auteur (`ORIGINATOR_ID`), un réflecteur rejette une route qui contient son identifiant de cluster (`CLUSTER_LIST`).
4. Non, par défaut : les données doivent aller directement vers le routeur de bordure, pas transiter par le réflecteur.
5. Comme une famille d'adresses MP-BGP, de préférence sur des sessions IPv6 entre loopbacks IPv6. Sur une session IPv4, le prochain saut devient une adresse IPv4 mappée, inutilisable sans réécriture.
6. Le fait qu'un réflecteur (ou tout routeur BGP) ne réannonce que son meilleur chemin et masque les autres chemins à ses voisins.
