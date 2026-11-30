# Solution · NetCorp 04 · Deux opérateurs

Configurations complètes : [`configs/solution/`](configs/solution/). Ne changent que LYO-RTR1, PAR-RTR1, PAR-RTR2 (nouveau), PAR-CORE1 et PAR-CORE2 ; les autres fichiers sont identiques à NetCorp 03.

> Sorties abrégées, données à titre indicatif.

## 1. Exemple de plan de migration

Le principe : **monter BGP sans rien changer au trafic**, puis basculer en une seule action par site. Une route statique (distance 1) l'emporte sur la route par défaut reçue en eBGP (distance 20) : tant que les statiques existent, BGP ne modifie pas le transfert.

| Étape | Équipement | Action | Impact | Vérification |
|---|---|---|---|---|
| **Préparation, hors fenêtre** | | | | |
| 1 | Tous | Sauvegarde et commit Git | Aucun | - |
| 2 | PAR-CORE1, PAR-CORE2, PAR-RTR2 | Liens routés, OSPF et OSPFv3, DMZ, standard NetCorp. **Pas** de `default-information originate` sur PAR-RTR2 | Aucun | Voisins OSPF, PAR-WEB joint ses passerelles |
| 3 | PAR-RTR2 | Session eBGP avec ISP2, BFD, filtres, PAT | Aucun : rien n'est annoncé dans OSPF | `show ip bgp summary`, `show bfd neighbors` |
| 4 | LYO-RTR1, PAR-RTR1 | Sessions eBGP avec ISP1, BFD, filtres ; statiques **conservées** | Aucun : la statique garde la priorité | `show ip route 0.0.0.0` : toujours `S*` |
| 5 | Les trois | iBGP, filtre du défaut en iBGP, PI avec route d'ancrage, MED, `ip nat inside` sur la liaison louée, ACL de NAT étendue aux deux sites | Aucun (la DMZ devient joignable depuis Internet) | R3, R4, R6 |
| **Fenêtre de maintenance** | | | | |
| 6 | LYO-RTR1, puis PAR-RTR1 | Suppression de la route statique par défaut ; métriques 30 et 20 de la route par défaut dans OSPF | Aucun : la route BGP a le même prochain saut | `show ip route 0.0.0.0` : `B*` |
| 7 | PAR-RTR2 | `default-information originate metric 10` | **Bascule de Paris vers ISP2** : les connexions en cours sont perdues (nouvelle adresse de traduction) | R5 |
| 8 | Tous | Tests de panne R7 et R8 | Coupures provoquées, quelques secondes | R7, R8, R9 |
| **Après la fenêtre** | | | | |
| 9 | Tous | Recette complète, sauvegarde, commit | - | Procès-verbal |

**Retour arrière** : étape 6, on remet la statique (immédiat) ; étape 7, on retire `default-information originate` de PAR-RTR2 (Paris repasse par PAR-RTR1 en quelques secondes). Avant la fenêtre, tout est sans effet sur le trafic : on peut simplement éteindre les sessions BGP.

**Coupure estimée** : aucune à Lyon ; pour Paris, une réinitialisation des connexions vers Internet à l'étape 7.

## A. Raccordement de PAR-RTR2 et DMZ

- PAR-RTR2 suit le modèle de PAR-RTR1 : liens routés en *point-to-point*, interfaces passives par défaut, *link-local* `FE80::2:6`.
- Sur les cœurs, `network 10.2.250.0 0.0.0.31` ne couvre plus les nouveaux liens (`.28/30` oui, `.32/30` non) : on passe à `0.0.0.63`. Et on ajoute `no passive-interface Ethernet1/0` dans les deux processus.
- La DMZ est un **port routé** du cœur (`no switchport`) : pas de VLAN, pas de spanning tree, un domaine de diffusion minimal.

## B. BGP

### B1 et B2 : les sessions

```
LYO-RTR1(config)# router bgp 65001
LYO-RTR1(config-router)#  bgp router-id 10.1.255.1
LYO-RTR1(config-router)#  no bgp default ipv4-unicast
LYO-RTR1(config-router)#  neighbor 10.2.255.1 remote-as 65001
LYO-RTR1(config-router)#  neighbor 10.2.255.1 update-source Loopback0
LYO-RTR1(config-router)#  neighbor 10.2.255.6 remote-as 65001
LYO-RTR1(config-router)#  neighbor 10.2.255.6 update-source Loopback0
LYO-RTR1(config-router)#  neighbor 203.0.113.1 remote-as 65100
LYO-RTR1(config-router)#  neighbor 203.0.113.1 fall-over bfd
```

La Loopback0 de LYO-RTR1 (`10.1.255.1`) est en zone 1 : Paris la joint grâce au résumé `10.1.0.0/16`. Une session iBGP ne demande qu'une route vers l'adresse du voisin, pas une route exacte.

### B3 : le PI

```
ip route 192.0.2.0 255.255.255.0 Null0
router bgp 65001
 address-family ipv4
  network 192.0.2.0 mask 255.255.255.0
```

Sur les trois routeurs. Le trafic pour la DMZ suit la route `192.0.2.0/26` apprise par OSPF.

### B4 et B5 : les filtres

```
ip prefix-list PL-ENTRANT seq 5 deny 192.0.2.0/24 le 32
ip prefix-list PL-ENTRANT seq 10 deny 10.0.0.0/8 le 32
ip prefix-list PL-ENTRANT seq 15 deny 172.16.0.0/12 le 32
ip prefix-list PL-ENTRANT seq 20 deny 192.168.0.0/16 le 32
ip prefix-list PL-ENTRANT seq 25 permit 0.0.0.0/0
ip prefix-list PL-ENTRANT seq 30 permit 0.0.0.0/0 le 24
ip as-path access-list 1 permit ^$
route-map OPERATEUR-ENTRANT permit 10
 match ip address prefix-list PL-ENTRANT
route-map VERS-OPERATEUR permit 10
 match as-path 1
```

Contrairement au lab 2.15, on **accepte** la route par défaut (ligne 25) : c'est elle qui sert à sortir.

### B6 : entrer par Paris chez ISP1

ISP1 reçoit `192.0.2.0/24` par **deux liens du même AS voisin** (65001) : c'est exactement le cas où il compare le **MED**.

```
LYO-RTR1: route-map VERS-OPERATEUR permit 10 / set metric 50
PAR-RTR1: route-map VERS-OPERATEUR permit 10 / set metric 10

ISP1# show ip bgp 192.0.2.0
Paths: (3 available, best #2)
  65001
    203.0.113.2 from 203.0.113.2 (10.1.255.1)
      Origin IGP, metric 50, localpref 100, valid, external
  65001
    203.0.113.6 from 203.0.113.6 (10.2.255.1)
      Origin IGP, metric 10, localpref 100, valid, external, best
  65200 65001
    100.66.0.2 from 100.66.0.2 (100.64.2.1)
      Origin IGP, localpref 100, valid, external
```

Le chemin par ISP2 est plus long d'un AS : il est écarté avant le MED.

## C. Sortie Internet et secours

### C1 et C2

```
LYO-RTR1(config)# no ip route 0.0.0.0 0.0.0.0 203.0.113.1
LYO-RTR1(config)# router ospf 1
LYO-RTR1(config-router)#  default-information originate metric 30
!
route-map IBGP-SANS-DEFAUT deny 10
 match ip address prefix-list PL-DEFAUT
route-map IBGP-SANS-DEFAUT permit 20
router bgp 65001
 address-family ipv4
  neighbor 10.2.255.1 route-map IBGP-SANS-DEFAUT in
  neighbor 10.2.255.6 route-map IBGP-SANS-DEFAUT in
```

Le piège du lab 2.16, avec trois routeurs : sans ce filtre, un routeur de bordure qui perd son opérateur garderait le défaut d'un autre (iBGP, distance 200) et continuerait de l'annoncer dans OSPF avec sa propre métrique.

Pour Lyon, la zone 1 est *totally stubby* : les cœurs de Lyon reçoivent toujours le défaut de type 3 de LYO-RTR1, qui décide ensuite lui-même.

### C3 : qui sort par où

- **Paris** : les cœurs et les distributions reçoivent trois défauts E2 (10, 20, 30) et choisissent PAR-RTR2.
- **Lyon** : LYO-RTR1 utilise son défaut BGP (distance 20), qui bat les défauts E2 de Paris (distance 110).

### C4 : le NAT des deux sites

```
ip access-list standard NAT-LYON          (et NAT-PARIS, identique)
 permit 10.1.10.0 0.0.0.255
 permit 10.1.20.0 0.0.0.255
 permit 10.1.30.0 0.0.0.255
 permit 10.1.40.0 0.0.0.255
 permit 10.2.10.0 0.0.0.255
 permit 10.2.20.0 0.0.0.255
 permit 10.2.40.0 0.0.0.255
!
interface Ethernet0/3
 ip nat inside
```

En secours croisé, les paquets de Lyon arrivent à Paris par la liaison louée : sans `ip nat inside` sur e0/3 de PAR-RTR1, et sans les réseaux de Lyon dans l'ACL de PAR-RTR2, ils partiraient non traduits vers l'opérateur, qui les jetterait. Le trafic **entre** sites va d'une interface *inside* à une autre : il n'est jamais traduit. Le serveur de la DMZ, en adresses publiques, n'est pas dans l'ACL : il sort sans traduction.

### C5 : le secours croisé

- **Lyon sans son lien ISP1** : la session BGP tombe (BFD, moins d'une seconde), LYO-RTR1 perd son défaut BGP. Il lui reste le défaut E2 de PAR-RTR2 (métrique 10), appris par la liaison louée en zone 0. Les cœurs de Lyon continuent de lui envoyer le trafic (défaut de type 3 de la zone *totally stubby*), qu'il relaie vers Paris, où PAR-RTR2 le traduit.
- **Paris sans ISP2** : PAR-RTR2 cesse d'annoncer son défaut ; Paris suit celui de PAR-RTR1 (20), puis celui de Lyon (30) si ISP1 tombe aussi à Paris.

### C6 : IPv6

Rien ne change : routes statiques IPv6 vers ISP1 sur LYO-RTR1 et PAR-RTR1, défauts OSPFv3 inchangés. À consigner dans les réserves : la résilience IPv6 dépend d'ISP1 seul.

## Points d'attention pour la suite

- **Asymétrie** : ISP1 entre vers la DMZ par PAR-RTR1, et PAR-WEB répond par PAR-RTR2 (le défaut de Paris). Sans pare-feu à état, cela fonctionne. Avec un pare-feu en coupure sur un seul des deux chemins (NetCorp 05), les réponses seraient bloquées : il faudra concevoir les flux de la DMZ en conséquence.
- **IPv6 multiconnecté** : voir « Pour aller plus loin ».
