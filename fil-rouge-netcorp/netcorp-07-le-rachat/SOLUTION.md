# Solution · NetCorp 07 · Le rachat

Configurations complètes : [`configs/solution/`](configs/solution/) et [la configuration d'ISE](configs/solution/ISE.md) (deux équipements réseau ajoutés). Changent LYO-RTR1 et les trois routeurs de Grenoble ; le reste de NetCorp est inchangé.

> Sorties abrégées, données à titre indicatif.

## 1. L'audit (A1)

| Constat | Risque |
|---|---|
| `10.1.0.0/16` partout : bureaux `10.1.10.0/24` (= VLAN 10 ADMIN de Lyon), liens `10.1.0.0/30` (= lien LYO-RTR1–LYO-CORE1), loopbacks `10.1.255.1` à `.3` (= LYO-RTR1, LYO-CORE1, LYO-CORE2) | Une seule annonce, et Lyon est détourné vers Grenoble |
| `network 10.0.0.0` dans EIGRP | Toute nouvelle interface en `10.x` entre dans EIGRP, y compris la liaison vers NetCorp |
| Route par défaut redistribuée dans EIGRP | Elle partirait vers NetCorp avec le reste |
| Identifiants de routeur EIGRP implicites (`10.1.255.x`) | GRE-RTR1 et LYO-RTR1 prendraient tous deux `10.1.255.1` |
| Telnet, mots de passe en clair, compte partagé, pas de bannière, pas de journaux | Écarts de sécurité classiques |

## 2. Exemple de plan d'intervention

Le principe : **Grenoble n'est raccordé qu'une fois que NetCorp est protégé**, et l'interconnexion ne transporte que des préfixes sans conflit.

| Étape | Équipement | Action | Impact | Vérification |
|---|---|---|---|---|
| 1 | Tous | Sauvegarde, commit | Aucun | - |
| 2 | GRE-RTR1 à 3 | Standard NetCorp (SSH, comptes, journaux), EIGRP réécrit (`network` précis, *router-id* `10.21.255.x`, MD5 lien par lien) | Coupure EIGRP de quelques secondes par lien à Grenoble | `show ip eigrp neighbors` |
| 3 | GRE-RTR1 | NAT statiques, routes `10.21/16` et `10.31/16`, *prefix-list*, `distribute-list out` sur e0/0, puis adressage de e0/0 | Aucun (lien de l'autre côté éteint) | `show ip nat translations`, `show run \| section eigrp` |
| 4 | LYO-RTR1 | *Prefix-lists*, *route-maps*, EIGRP 200 avec `distribute-list in`, **puis** adressage et activation de e1/0 | Voisinage établi ; seuls 2 préfixes reçus | R1, R2 |
| 5 | LYO-RTR1 | Redistribution vers OSPF et vers EIGRP 200, résumé de Paris | Paris apprend `10.21/16` | R3, R4 |
| 6 | Tous | Tests R5 à R12, ISE (NAD de Grenoble), commit | - | Procès-verbal |

**Retour arrière** : `shutdown` de LYO-RTR1 e1/0 isole Grenoble ; NetCorp retrouve sa table d'origine (les deux redistributions ne portent que sur des préfixes de Grenoble).

## A. Mise au standard

### A2 : MGMT-ACCESS vue de Grenoble

```
ip access-list standard MGMT-ACCESS
 permit 10.31.10.0 0.0.0.255
 permit 10.31.99.0 0.0.0.255
 permit host 10.31.30.10
 permit 10.2.10.0 0.0.0.255
 permit 10.2.99.0 0.0.0.255
 deny   any log
```

Un administrateur de Lyon (`10.1.10.x`) arrive sur GRE-RTR2 avec l'adresse `10.31.10.x` : la NAT de GRE-RTR1 a traduit sa source. Autoriser `10.1.10.0/24` ouvrirait l'accès aux **bureaux de Grenoble**, qui utilisent ce même réseau.

### A3 : ISE à travers la NAT

```
tacacs server ISE
 address ipv4 10.31.30.20
aaa group server tacacs+ ISE-TACACS
 server name ISE
 ip tacacs source-interface Loopback0        (Ethernet0/0 sur GRE-RTR1)
```

ISE (`10.1.30.20`) se joint en `10.31.30.20` depuis Grenoble, et voit GRE-RTR2 et GRE-RTR3 arriver de `10.21.255.2` et `10.21.255.3` : d'où le NAD `GRENOBLE` en `10.21.0.0/16`. GRE-RTR1 émet ses requêtes par son interface d'interconnexion (`10.0.21.2`), qui n'est pas traduite.

## B. Routage

### B1 : EIGRP de Grenoble réécrit

```
GRE-RTR1
key chain EIGRP-200
 key 1
  key-string Eigrp!Gre2026
interface Ethernet0/0
 ip authentication mode eigrp 200 md5
 ip authentication key-chain eigrp 200 EIGRP-200
router eigrp 200
 eigrp router-id 10.21.255.1
 passive-interface default
 no passive-interface Ethernet0/0
 no passive-interface Ethernet0/1
 no passive-interface Ethernet0/2
 network 10.0.21.0 0.0.0.3
 network 10.1.0.0 0.0.0.7
 network 10.1.255.1 0.0.0.0
```

**Le piège de l'identifiant** : sans `eigrp router-id`, GRE-RTR1 prend `10.1.255.1` (sa plus haute loopback), comme LYO-RTR1. Un routeur EIGRP **ignore toute route externe** dont l'identifiant d'origine est le sien : LYO-RTR1 rejetterait `10.21.0.0/16` (externe, redistribuée par GRE-RTR1), et GRE-RTR1 rejetterait Paris. Symptôme : voisins établis, mais routes externes absentes, sans message d'erreur.

### B2 : redistribution mutuelle sur LYO-RTR1

```
ip prefix-list PL-DE-GRENOBLE seq 5 permit 10.21.0.0/16
ip prefix-list PL-DE-GRENOBLE seq 10 permit 192.168.100.0/24
ip prefix-list PL-VERS-GRENOBLE seq 5 permit 10.2.0.0/16 le 32
ip prefix-list PL-VERS-GRENOBLE seq 10 permit 192.0.2.0/24 le 32
!
route-map OSPF-VERS-EIGRP200 deny 10
 match tag 100 200
route-map OSPF-VERS-EIGRP200 permit 20
 match ip address prefix-list PL-VERS-GRENOBLE
 set metric 10000 100 255 1 1500
 set tag 110
!
route-map EIGRP200-VERS-OSPF deny 10
 match tag 110
route-map EIGRP200-VERS-OSPF permit 20
 match ip address prefix-list PL-DE-GRENOBLE
 set metric 30
 set tag 200
!
router eigrp 200
 redistribute ospf 1 route-map OSPF-VERS-EIGRP200
router ospf 1
 redistribute eigrp 200 subnets route-map EIGRP200-VERS-OSPF
```

- Chaque sens ne laisse passer qu'une **liste explicite** : jamais Lyon (`10.1/16`, en conflit), jamais les agences (étiquette 100, posée par les hubs à l'étape 5), jamais la route par défaut.
- Les étiquettes empêchent une route de **revenir** dans le protocole d'où elle vient : avec un seul point de redistribution, c'est une précaution ; avec deux (voir « Pour aller plus loin »), c'est indispensable.
- EIGRP exige une **métrique d'amorçage** pour les routes redistribuées (`set metric` ou `default-metric`) : sans elle, rien n'est annoncé.

```
PAR-DIST1# show ip route 10.21.0.0 255.255.0.0
Routing entry for 10.21.0.0/16
  Known via "ospf 1", distance 110, metric 30, type extern 2
  Route tag 200
```

### B3 : filtrage des deux côtés

```
LYO-RTR1
router eigrp 200
 distribute-list prefix PL-DE-GRENOBLE in Ethernet1/0
GRE-RTR1
ip prefix-list PL-VERS-NETCORP seq 5 permit 10.21.0.0/16
ip prefix-list PL-VERS-NETCORP seq 10 permit 192.168.100.0/24
router eigrp 200
 distribute-list prefix PL-VERS-NETCORP out Ethernet0/0

LYO-RTR1# show ip route eigrp
D EX     10.21.0.0/16 [170/...] via 10.0.21.2, 00:05:12, Ethernet1/0
D        192.168.100.0/24 [90/...] via 10.0.21.2, 00:05:12, Ethernet1/0
```

Deux filtres valent mieux qu'un : une erreur de l'un (ou de l'administrateur de Grenoble) ne suffit pas à détourner Lyon. La distance d'EIGRP interne (90) est plus faible que celle d'OSPF (110) : un `10.1.10.0/24` de Grenoble accepté par LYO-RTR1 **remplacerait** le VLAN 10 de Lyon.

### B4 : ce que voit Grenoble

```
LYO-RTR1
interface Ethernet1/0
 ip summary-address eigrp 200 10.2.0.0 255.255.0.0

GRE-RTR3# show ip route | include D
D*EX  0.0.0.0/0 [170/...] via 10.1.0.9, Ethernet0/1
D EX  10.2.0.0/16 [170/...] via 10.1.0.5, Ethernet0/0
D EX  10.21.0.0/16 [170/...] via 10.1.0.5, Ethernet0/0
D EX  10.31.0.0/16 [170/...] via 10.1.0.5, Ethernet0/0
D EX  192.0.2.0/26 [170/...] via 10.1.0.5, Ethernet0/0
```

Le résumé installe aussi sur LYO-RTR1 une route `10.2.0.0/16` vers `Null0` (distance 5) : elle ne capte que les adresses de Paris qui n'existent pas, toutes les routes réelles étant plus précises.

## C. Traduction d'adresses sur GRE-RTR1

```
interface Ethernet0/0
 ip nat outside
interface Ethernet0/1
 ip nat inside
interface Ethernet0/2
 ip nat inside
ip nat inside source static network 10.1.0.0 10.21.0.0 /16
ip nat outside source static network 10.1.0.0 10.31.0.0 /16
ip route 10.21.0.0 255.255.0.0 Null0
ip route 10.31.0.0 255.255.0.0 10.0.21.1
```

Suivons un *ping* de PC-GRE (`10.1.10.10`) vers LYO-SRV1, que Grenoble appelle `10.31.30.10` :

| Étape | Où | Source | Destination |
|---|---|---|---|
| 1 | Sur le réseau de Grenoble | `10.1.10.10` | `10.31.30.10` |
| 2 | GRE-RTR1 : routage (avant la NAT, sens intérieur vers extérieur) : `10.31/16` vers `10.0.21.1` | | |
| 3 | GRE-RTR1 : traduction des deux adresses | `10.21.10.10` | `10.1.30.10` |
| 4 | Sur la liaison louée et à Lyon | `10.21.10.10` | `10.1.30.10` |
| 5 | Retour sur GRE-RTR1 : traduction d'abord (sens extérieur vers intérieur) | `10.31.30.10` | `10.1.10.10` |
| 6 | GRE-RTR1 : routage vers les bureaux de Grenoble | | |

```
GRE-RTR1# show ip nat translations
Pro Inside global      Inside local       Outside local      Outside global
icmp 10.21.10.10:1     10.1.10.10:1       10.31.30.10:1      10.1.30.10:1
---  10.21.0.0         10.1.0.0           ---                ---
---  ---               ---                10.31.0.0          10.1.0.0
```

- `ip route 10.31.0.0/16` donne à GRE-RTR1 une route vers ce réseau **fictif** ; redistribuée dans EIGRP, elle l'apprend à tout Grenoble.
- `ip route 10.21.0.0/16 Null0` sert d'ancre à l'annonce de `10.21.0.0/16` vers NetCorp.
- L'ERP (`192.168.100.0/24`), Paris et la DMZ ne correspondent à aucune règle : ils passent sans traduction.
- GRE-RTR2 garde sa PAT vers GRE-ISP : elle ne s'applique qu'au trafic qui sort par e0/2, vers Internet.

## Points d'attention pour la suite

- La double NAT est une **solution d'attente** : elle complique le dépannage, les journaux et toute application qui transporte des adresses. La renumérotation de Grenoble doit la remplacer.
- Les agences ne joignent pas Grenoble (choix de la direction) ; à revoir si besoin.
- NetCorp 08 : le datacenter de Paris ; NetCorp 09 : l'opérateur TransitNet propose un WAN MPLS pour relier les sites, puis la migration vers le SD-WAN.
