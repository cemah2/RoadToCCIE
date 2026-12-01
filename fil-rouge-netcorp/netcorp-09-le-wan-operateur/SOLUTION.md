# Solution · NetCorp 09 · Le WAN opérateur

Configurations complètes : [`configs/solution/`](configs/solution/). Changent PAR-RTR1, LYO-RTR1, BDX-RTR1 (raccordement) et PAR-RTR2 (étanchéité) ; tous les autres équipements de NetCorp sont inchangés.

> Sorties abrégées, données à titre indicatif.

## 1. Comment le MPLS devient principal

C'est le cœur du lab : pour chaque sens, il faut que le routeur qui décide préfère la route BGP de TransitNet.

| Sens | Ce que le routeur connaissait | Pourquoi le MPLS gagne |
|---|---|---|
| Lyon → Paris (LYO-RTR1) | Chaque réseau de Paris en OSPF (zone 0, par la liaison louée), avec son vrai masque | Paris annonce ses réseaux **en détail** (redistribution d'OSPF) : même masque, et l'eBGP (20) bat OSPF (110). Un simple `10.2.0.0/16` aurait perdu face aux `/24` d'OSPF |
| Paris → Lyon (PAR-RTR1) | `10.1.0.0/16` en inter-zones (résumé de LYO-RTR1) | Lyon annonce ce même `/16` : même masque, 20 contre 110. Les routeurs internes de Paris envoient déjà Lyon vers PAR-RTR1 |
| Lyon ↔ Bordeaux | Lyon : résumé `10.8.0.0/13` en OSPF ; Bordeaux : résumé EIGRP `10.0.0.0/8` | Bordeaux annonce ses `/24` et `/32`, Lyon ses `/16` : plus précis que les résumés |
| Bordeaux → Paris (BDX-RTR1) | Résumé EIGRP `10.0.0.0/8` | Les réseaux de Paris arrivent en détail |
| Paris → Bordeaux | PAR-RTR1 : `10.11.20.0/24` en EIGRP (90) ; routeurs internes : résumé `10.8.0.0/13` E2, métrique 20 par PAR-RTR1 et 30 par PAR-RTR2 (NetCorp 05) | Sur PAR-RTR1, l'eBGP (20) bat EIGRP (90) ; et les routeurs internes envoyaient déjà les agences vers PAR-RTR1. Sans le choix de métriques de NetCorp 05, le retour serait passé par PAR-RTR2 et le DMVPN |

Et un piège BGP : LYO-RTR1 apprend aussi les réseaux de Paris en **iBGP** (de PAR-RTR1, qui les injecte). Entre un chemin eBGP (`64500 64500`) et un chemin iBGP (chemin d'AS vide), BGP préfère le plus court avant de regarder eBGP ou iBGP : il choisirait l'iBGP, que la distance 200 ferait perdre face à OSPF. Deux protections : `local-preference 200` sur ce qui vient de TransitNet, et plus aucune route interne en iBGP (A3).

## 2. Exemple de plan d'intervention

| Étape | Équipement | Action | Impact | Vérification |
|---|---|---|---|---|
| 1 | Tous | Sauvegarde, commit | Aucun | - |
| 2 | PAR-RTR1, PAR-RTR2, LYO-RTR1 | `PL-PI` dans `VERS-OPERATEUR`, `IBGP-SORTANT` sur l'iBGP | Aucun (rien d'interne n'est encore dans BGP) | R3 |
| 3 | Les trois sites | *Prefix-lists*, *route-maps* | Aucun | `show run` |
| 4 | BDX-RTR1 | Interface, BGP, `no shutdown` | Bordeaux passe sur le MPLS | R1, R2, R6 |
| 5 | LYO-RTR1 | Interface, BGP, redistribution vers EIGRP 200 | Lyon ↔ Bordeaux par le MPLS ; Grenoble inchangé | R4, R7 |
| 6 | PAR-RTR1 | Interface, BGP | Tout passe par le MPLS | R4 à R6 |
| 7 | Tous | Recette, commit | - | Procès-verbal |

L'ordre compte : l'étanchéité (étape 2) avant toute injection de routes internes dans BGP. **Retour arrière** : `shutdown` de l'interface TransitNet du site ; les routes BGP disparaissent, OSPF et EIGRP reprennent la main.

## A. Raccordement et étanchéité

### A1 et A2 : LYO-RTR1

```
interface Ethernet1/1
 description MPLS TransitNet (TN-PE2 e0/2), VRF NETCORP
 ip address 172.21.2.2 255.255.255.252
 bfd interval 300 min_rx 300 multiplier 3
!
ip prefix-list PL-VERS-TRANSITNET seq 5 permit 10.1.0.0/16
ip prefix-list PL-VERS-TRANSITNET seq 10 permit 10.21.0.0/16
ip prefix-list PL-VERS-TRANSITNET seq 15 permit 192.168.100.0/24
ip prefix-list PL-DE-TRANSITNET seq 5 permit 10.2.0.0/16 le 32
ip prefix-list PL-DE-TRANSITNET seq 10 permit 10.8.0.0/13
ip prefix-list PL-DE-TRANSITNET seq 15 permit 10.11.0.0/16 le 32
ip prefix-list PL-DE-TRANSITNET seq 20 permit 192.0.2.0/26
route-map TRANSITNET-SORTANT permit 10
 match ip address prefix-list PL-VERS-TRANSITNET
route-map TRANSITNET-ENTRANT permit 10
 match ip address prefix-list PL-DE-TRANSITNET
 set local-preference 200
!
router bgp 65001
 neighbor 172.21.2.1 remote-as 64500
 neighbor 172.21.2.1 password Bgp!Tn2026
 neighbor 172.21.2.1 fall-over bfd
 address-family ipv4
  network 10.1.0.0 mask 255.255.0.0
  network 10.21.0.0 mask 255.255.0.0
  network 192.168.100.0
  neighbor 172.21.2.1 activate
  neighbor 172.21.2.1 route-map TRANSITNET-ENTRANT in
  neighbor 172.21.2.1 route-map TRANSITNET-SORTANT out
  neighbor 172.21.2.1 maximum-prefix 100 80
```

Les trois `network` trouvent leur route exacte dans la table : `10.1.0.0/16` est la route de rejet créée par `area 1 range`, `10.21.0.0/16` et `192.168.100.0/24` arrivent de Grenoble par EIGRP 200.

Le filtre entrant est le vrai garde-fou : avec l'`as-override` de TransitNet, un site qui recevrait ses propres préfixes ne verrait plus son AS dans le chemin, et la prévention de boucle de BGP ne jouerait plus. N'accepter que les préfixes **des autres** joue le rôle du *Site of Origin*.

### Paris et Bordeaux

PAR-RTR1 redistribue OSPF (internes et externes, pour le datacenter) filtré par `PL-VERS-TRANSITNET`, et annonce le résumé des agences par `network 10.8.0.0 mask 255.248.0.0` (la route de rejet de `summary-address`). BDX-RTR1 devient routeur BGP (AS 65001, sans iBGP), annonce `10.11.20.0/24` et `10.11.255.1/32`, et n'accepte pas `10.8.0.0/13` : sinon, Bordeaux enverrait le trafic vers Nantes par Paris (MPLS puis DMVPN) au lieu du raccourci DMVPN direct.

```
PAR-RTR1# show ip bgp neighbors 172.21.1.1 advertised-routes | include /
 *>   10.2.10.0/24     10.2.250.2              20         32768 ?
 *>   10.2.96.0/19     10.2.250.2              20         32768 ?
 *>   10.8.0.0/13      0.0.0.0                  0         32768 i
 *>   192.0.2.0/26     10.2.250.2              20         32768 ?
 ...
Total number of prefixes 27
```

### A3 : l'étanchéité

Depuis NetCorp 04, `VERS-OPERATEUR` n'annonçait que les routes au chemin d'AS vide (`^$`), à l'époque seulement le PI. Désormais, PAR-RTR1 et LYO-RTR1 injectent des routes internes (vides aussi), et PAR-RTR2 les recevrait en iBGP (vides toujours) : sans correction, les trois routeurs les annonceraient à ISP1 et ISP2.

```
ip prefix-list PL-PI seq 5 permit 192.0.2.0/24
route-map VERS-OPERATEUR permit 10
 match as-path 1
 match ip address prefix-list PL-PI
!
ip prefix-list PL-INTERNE seq 5 permit 10.0.0.0/8 le 32
ip prefix-list PL-INTERNE seq 10 permit 192.168.0.0/16 le 32
ip prefix-list PL-INTERNE seq 15 permit 192.0.2.0/26
route-map IBGP-SORTANT deny 10
 match ip address prefix-list PL-INTERNE
route-map IBGP-SORTANT permit 20
router bgp 65001
 address-family ipv4
  neighbor 10.2.255.6 route-map IBGP-SORTANT out
```

Deux `match` dans une même séquence : il faut les **deux** (ET). Vers TransitNet, `TRANSITNET-SORTANT` n'autorise que la liste du site : aucune route d'Internet (ni la route par défaut) ne peut partir.

## B. Routage

### B1 : vérifications

```
LYO-RTR1# show ip route 10.2.10.0
Routing entry for 10.2.10.0/24
  Known via "bgp 65001", distance 20, metric 20
  Tag 64500, type external
  * 172.21.2.1, from 172.21.2.1
      Route metric is 20, traffic share count is 1
      AS Hops 2

LYO-RTR1# show ip bgp 10.2.10.0
  Refresh Epoch 1
  64500 64500
    172.21.2.1 from 172.21.2.1 (172.20.255.2)
      Origin incomplete, metric 0, localpref 200, valid, external, best

PC-BDX> trace 10.2.110.11
 1   10.11.20.254
 2   172.21.3.1
 3   172.21.1.1
 4   172.21.1.2
 5   10.2.250.2
 ...
```

### B2 : les secours

Coupure de LYO-RTR1 e1/1 : BFD fait tomber la session en moins d'une seconde, les routes BGP disparaissent, les routes OSPF (liaison louée) reprennent leur place. Au rétablissement, la session remonte et les routes BGP reprennent la main. Même principe à Bordeaux avec EIGRP sur le DMVPN, et à Paris (vers Bordeaux) où la route EIGRP de PAR-RTR1 revient.

### B3 : Grenoble

Les réseaux de Paris sont maintenant installés par **BGP** sur LYO-RTR1 : la redistribution `ospf 1` vers EIGRP 200 ne les voit plus, le résumé `10.2.0.0/16` vers Grenoble disparaît, Grenoble perd Paris. Correction :

```
route-map BGP-VERS-EIGRP200 permit 10
 match ip address prefix-list PL-VERS-GRENOBLE
 set metric 10000 100 255 1 1500
 set tag 110
router eigrp 200
 redistribute bgp 65001 route-map BGP-VERS-EIGRP200
```

L'étiquette 110 garde la protection de NetCorp 07 (`EIGRP200-VERS-OSPF` refuse l'étiquette 110). Nantes et Lille : Lyon les joint par le résumé `10.8.0.0/13` de Paris, sur le MPLS, puis le DMVPN.

## C. Exemple d'étude SD-WAN

### C1 : architecture cible

| Élément | Choix proposé |
|---|---|
| Contrôleurs | Manager, Validator et Controller au datacenter de Paris (VPN 0 dans une VRF dédiée, joignable depuis Internet par la DMZ) ; à terme, contrôleurs hébergés par Cisco |
| Transports | Paris et Lyon : `mpls` (TransitNet) et `biz-internet` (ISP1, ISP2) ; Bordeaux : `mpls` et `biz-internet` ; Nantes et Lille : `biz-internet` seulement, ou une 4G en `lte` |
| VPN de service | VPN 10 (utilisateurs, serveurs), VPN 50 (invités, sortie Internet locale seulement) |
| Topologie | Maillage complet entre Paris, Lyon et Bordeaux ; agences en *hub-and-spoke* vers Paris |
| Routage applicatif | Voix et ERP sur `mpls` tant que le SLA est tenu ; le reste réparti |
| Internet | Local dans chaque site pour le VPN 50 ; par Paris (pare-feu central) pour le VPN 10, jusqu'à un SSE dans le nuage |

### C2 : migration et coexistence

Un site migré et un site non migré ne se parlent que par un **site hybride** : Paris, où un routeur SD-WAN est relié à la fois au SD-WAN (VPN 10) et au réseau historique (OSPF ou BGP avec PAR-RTR1), et redistribue entre les deux (avec étiquettes et filtres, comme en NetCorp 07). Ordre proposé : Paris (hybride), Bordeaux (deux transports, le plus demandeur), Nantes et Lille (remplacement du DMVPN), Lyon (et Grenoble derrière lui), puis retrait du DMVPN et de la liaison louée. Chaque site garde son ancien raccordement jusqu'à sa recette.

### C3 : ressources et risques

Contrôleurs : environ 16 Go et 8 vCPU pour le Manager, 2 à 4 Go pour les deux autres ; un C8000V par site (licences DNA ou Cisco Networking Subscription à chiffrer). Risques : site hybride unique (point de passage obligé pendant la migration), MTU des tunnels IPsec, certificats. Retour arrière par site : le routeur historique est resté en place.

## D3 : fiche du contrat

Référence NC-2026-07, AS 64500, sessions MD5 et BFD, 100 préfixes par site (NetCorp en annonce 27 à Paris), contacts du support de TransitNet, délais de rétablissement, et procédure d'escalade.
