# Solution · NetCorp 03 · Le siège de Paris

Configurations complètes : [`configs/solution/`](configs/solution/) (les cinq équipements de Lyon, les sept de Paris) et les commandes Linux de [LYO-SRV1](configs/solution/LYO-SRV1.md). ISP1 n'est pas modifié. Ce document propose un plan de migration, puis explique les choix et les pièges, exigence par exigence.

> Sorties abrégées, données à titre indicatif.

## 1. Exemple de plan de migration

Paris n'est pas en production : on le construit et on le valide entièrement **sans la liaison louée**. Le seul vrai risque concerne Lyon, qui change de zone OSPF.

Le piège : une zone *stub* ne reçoit sa route par défaut que de son ABR, et IOS ne se comporte en ABR que s'il a une adjacence active dans la zone 0 (RFC 3509). Si l'on passe la zone 1 en *stub* avant que la liaison louée ne soit établie, LYO-RTR1 n'est pas ABR : il n'injecte pas de défaut, et son défaut externe (type 5) est interdit dans la zone. Lyon perd alors Internet. **La liaison louée doit être établie avant la migration de Lyon.**

| Étape | Équipement | Action | Impact | Vérification |
|---|---|---|---|---|
| **Préparation, hors fenêtre** | | | | |
| 1 | Lyon | Sauvegarde et commit Git des configurations | Aucun | Fichiers présents |
| 2 | Paris (niveau 2) | Réception : contrôle, correction de Po1 et du VLAN natif de PAR-ACC2 | Aucun (Paris hors production) | `show etherchannel summary`, `show cdp neighbors detail`, `show spanning-tree inconsistentports` |
| 3 | Paris | Liens routés, loopbacks, OSPF zones 0 et 2, résumés de la zone 2, HSRP, suivi, STP, DHCP, NAT, IPv6 | Aucun | Recette R1, R2, R7, R9 sur Paris seul ; Internet depuis Paris |
| **Fenêtre de maintenance (Lyon)** | | | | |
| 4 | LYO-RTR1, PAR-RTR1 | Liaison louée : adresses, authentification, `network 10.0.12.0 0.0.0.3 area 0`, OSPFv3 zone 0 | Aucun : Lyon et Paris partagent temporairement la zone 0 | `show ip ospf neighbor` sur la liaison ; Paris voit les réseaux de Lyon |
| 5 | LYO-RTR1, LYO-CORE2, puis LYO-CORE1 | Passage en zone 1 (`network … area 1`, `ipv6 ospf 1 area 1`), en commençant par CORE2 | Coupure **vers l'extérieur** de quelques secondes par cœur, le temps que les deux côtés soient d'accord ; le routage entre VLAN de Lyon continue (il est local aux cœurs) | `show ip ospf neighbor` : tout `FULL` ; `show ip ospf interface brief` : zones |
| 6 | LYO-RTR1, puis les deux cœurs | `area 1 stub no-summary` sur RTR1, `area 1 stub` sur les cœurs (IPv4 et IPv6) | Nouvelle réinitialisation des adjacences (bit d'option), quelques secondes | Cœurs : `O*IA 0.0.0.0/0` seul (R6) |
| 7 | LYO-RTR1 | Résumés `10.1.0.0/16` et `2001:db8:1::/48`, métrique 100 des défauts | Aucun | R5 et R8 sur Paris |
| **Après la fenêtre** | | | | |
| 8 | Tous | `MGMT-ACCESS` complétée (console ouverte) | Aucun | R11 |
| 9 | Tous | Recette complète, sauvegarde, commit | - | Procès-verbal |

**Retour arrière** : à l'étape 4, on éteint la liaison louée (moins d'une minute). Aux étapes 5 à 7, on remet les commandes de zone 0 (commandes préparées à l'avance) ; ou bien on recharge les configurations sauvegardées à l'étape 1, liaison éteinte. Paris n'est pas affecté par un retour arrière de Lyon, sauf la perte de la connectivité entre sites.

**Coupure estimée** : moins de 2 minutes d'interruption de l'accès Internet et inter-sites pour Lyon (étapes 5 et 6), aucune interruption des échanges internes à Lyon.

## A. Réception de la livraison

Deux défauts dans la livraison de l'intégrateur.

**Défaut 1 : Po1 ne fonctionne que sur un lien.** Le membre e0/3 est en `channel-group 1 mode passive` **des deux côtés** : aucun des deux ne lance la négociation LACP.

```
PAR-DIST1# show etherchannel summary | include Po1
1      Po1(SU)         LACP        Et0/2(P)    Et0/3(I)
```

`(I)` : port autonome (*stand-alone*), hors du bundle. Il fonctionne comme un trunk isolé, parallèle à Po1, que le spanning tree bloque. Correction : `channel-group 1 mode active` sur e0/3 des deux distributions (le standard NetCorp est `active` partout).

**Défaut 2 : VLAN natif incohérent entre PAR-DIST1 et PAR-ACC2.** Le trunk e0/1 de PAR-ACC2 n'a pas `switchport trunk native vlan 999`.

```
PAR-DIST1#
%CDP-4-NATIVE_VLAN_MISMATCH: Native VLAN mismatch discovered on Ethernet1/1 (999), with PAR-ACC2 Ethernet0/1 (1).
PAR-DIST1# show spanning-tree inconsistentports
Name                 Interface              Inconsistency
VLAN0999             Ethernet1/1            Port VLAN ID Mismatch
```

Le spanning tree bloque le port dans les VLAN natifs concernés (`*PVID_Inc`). Les VLAN étiquetés passent, ce qui rend le défaut facile à manquer. Correction sur PAR-ACC2 : `switchport trunk native vlan 999` sur e0/1.

Ces deux défauts vont dans les réserves du livrable (A2), avec la sortie qui les prouve.

## B. Cœur et bloc de distribution de Paris

- **B1** : sur les cœurs, tous les ports utilisés sont routés (`no switchport`). Les /30 sont numérotés dans `10.2.250.0/24`, hors de la plage `10.2.0.0/17` résumée pour la zone 2 : un résumé ne doit jamais couvrir des préfixes d'une autre zone.
- **B4** : le suivi d'une interface ne suffit pas (les interfaces IOL restent *up* quand l'autre côté est coupé, et c'est vrai aussi d'une panne en amont). On suit deux sondes IP SLA, une par lien montant, et on les combine en **OU** logique : l'objet 10 n'est *down* que si les deux le sont.

```
ip sla 1
 icmp-echo 10.2.250.13 source-interface Ethernet0/0
  frequency 5
ip sla schedule 1 life forever start-time now
ip sla 2
 icmp-echo 10.2.250.21 source-interface Ethernet0/1
  frequency 5
ip sla schedule 2 life forever start-time now
track 1 ip sla 1 reachability
track 2 ip sla 2 reachability
track 10 list boolean or
 object 1
 object 2
!
interface Vlan10
 standby 10 track 10 decrement 20
```

Avec un seul lien montant, la distribution reste parfaitement capable de router : céder HSRP n'apporterait rien. C'est pourquoi l'on n'utilise pas un suivi par lien (lab 2.04).

- **B5** : DIST1 `spanning-tree vlan 10,99 priority 4096` et `vlan 20,40 priority 8192`, l'inverse sur DIST2. Root Guard sur e1/0 et e1/1 : Po1 entre les distributions est doublé, donc la remarque du lab 2.03 (tâche 10) ne s'applique pas.

## C. OSPF multizone

### C1 : les zones

```
PAR-DIST1# show ip ospf interface brief
Interface    PID   Area            IP Address/Mask    Cost  State Nbrs F/C
Lo0          1     0               10.2.255.4/32      1     LOOP  0/0
Et0/0        1     0               10.2.250.14/30     10    P2P   1/1
Et0/1        1     0               10.2.250.22/30     10    P2P   1/1
Vl10         1     2               10.2.10.252/24     1     DR    0/0
Vl20         1     2               10.2.20.252/24     1     DR    0/0
Vl40         1     2               10.2.40.252/24     1     DR    0/0
Vl99         1     2               10.2.99.252/24     1     DR    1/1
```

Les distributions sont des **ABR** entre les zones 0 et 2. La zone 2 ne contient que leurs SVI et leur adjacence sur le VLAN 99, qui sert aussi au trafic en cas de perte d'un lien montant.

### C2 et C3 : Lyon en zone 1 *totally stubby*

```
LYO-RTR1(config)# router ospf 1
LYO-RTR1(config-router)#  no network 10.1.0.0 0.0.0.7 area 0
LYO-RTR1(config-router)#  no network 10.1.255.1 0.0.0.0 area 0
LYO-RTR1(config-router)#  network 10.1.0.0 0.0.0.7 area 1
LYO-RTR1(config-router)#  network 10.1.255.1 0.0.0.0 area 1
LYO-RTR1(config-router)#  area 1 stub no-summary

LYO-CORE1# show ip route ospf
O*IA  0.0.0.0/0 [110/11] via 10.1.0.1, Ethernet0/0
O        10.1.0.4/30 [110/11] via 10.1.99.253, Vlan99
...
LYO-CORE1# show ip ospf database database-summary | include Summary Net|Type-5
  Summary Net  1
```

Sur les cœurs : `area 1 stub` dans les deux processus, et toutes les commandes de zone 0 → zone 1. Le résultat : la table d'un cœur de Lyon ne grossira plus, quoi qu'il arrive à Paris.

### C4 : les résumés

```
LYO-RTR1(config-router)#  area 1 range 10.1.0.0 255.255.0.0
PAR-DISTx(config-router)#  area 2 range 10.2.0.0 255.255.128.0

PAR-CORE1# show ip route ospf | include 10.1|10.2.0
O IA     10.1.0.0/16 [110/31] via 10.2.250.1, Ethernet0/0
O IA     10.2.0.0/17 [110/11] via 10.2.250.14, Ethernet0/2
                     [110/11] via 10.2.250.18, Ethernet0/3
```

Les deux distributions annoncent le même résumé avec la même métrique : le cœur partage la charge entre elles. Chacune installe une route de rejet `10.2.0.0/17 → Null0`. Les Loopback0 et les /30 de Paris, en zone 0, restent visibles individuellement depuis Lyon : c'est voulu, ils servent à l'administration et au dépannage.

### C5 : les routes par défaut

```
PAR-RTR1(config-router)#  default-information originate metric 10
LYO-RTR1(config-router)#  default-information originate metric 100
```

Chaque routeur de bordure garde sa propre route statique (distance 1) et sort par son propre accès. Les routeurs de Paris reçoivent les deux défauts E2 et choisissent la métrique 10. Lyon, en zone *totally stubby*, n'utilise que le défaut de type 3 de LYO-RTR1. Sans `always`, chaque routeur n'annonce son défaut que s'il en a un dans sa table : c'est la base du secours inter-sites étudié dans NetCorp 04.

### C6 : l'authentification de la liaison louée

```
key chain OSPF-WAN
 key 1
  key-string Wan!NetCorp2026
  cryptographic-algorithm hmac-sha-256
interface Ethernet0/3
 ip ospf authentication key-chain OSPF-WAN
```

## D. IPv6

- Les *link-local* de Paris (`FE80::2:n`) ne doivent pas entrer en conflit avec celles de Lyon **sur la liaison louée** : LYO-RTR1 y garde `FE80::1`, PAR-RTR1 utilise `FE80::2:1`.
- Le VLAN 99 des distributions n'a pas d'adresse globale, mais `ipv6 enable` : OSPFv3 a besoin d'une *link-local* pour former l'adjacence entre distributions (lab 2.08).
- Résumés OSPFv3 : `area 1 range 2001:DB8:1::/48` sur LYO-RTR1, `area 2 range 2001:DB8:2::/56` sur les distributions. Le `/56` couvre les VLAN `10`, `20` et `40` (`2001:db8:2:0::` à `2001:db8:2:ff::`), mais pas les liens `f0xx` ni les loopbacks `ffff`.

```
PAR-RTR1# show ipv6 route ospf | include ::/
OI  2001:DB8:1::/48 [110/21]
OI  2001:DB8:2::/56 [110/21]
```

## E. Services et administration

- **E2** : le PAT est sur PAR-RTR1, `ip nat inside` sur e0/0 et e0/2 seulement. La liaison louée n'est **ni** *inside* **ni** *outside* : le trafic entre sites n'est jamais traduit. Même principe sur LYO-RTR1, qui n'a rien à changer à son NAT.
- **E3** : chaîne NTP : ISP1 (strate 2) → PAR-RTR1 (3) → cœurs et distributions (4) → accès (5).
- **E4** : la même ACL sur les **dix** équipements NetCorp. Oublier Lyon empêcherait les administrateurs de Paris de gérer Lyon, et réciproquement si l'on oublie Paris.

```
ip access-list standard MGMT-ACCESS
 permit 10.1.10.0 0.0.0.255
 permit 10.1.99.0 0.0.0.255
 permit host 10.1.30.10
 permit 10.2.10.0 0.0.0.255
 permit 10.2.99.0 0.0.0.255
 deny   any log
```

## Recette : points notables

- **R4** : `trace 198.51.100.1` depuis PC-PAR1 passe par `10.2.10.252`, un cœur, puis `10.2.250.1` ou `.5` (PAR-RTR1) ; depuis PC-ADM1, par `10.1.10.252` puis `10.1.0.1` (LYO-RTR1).
- **R9** : après la première coupure, l'objet 10 reste *up* (`show track 10` : *Boolean OR is Up*), DIST1 garde ses groupes. Après la seconde, il passe *down*, la priorité de DIST1 tombe à 90, et DIST2 préempte. La coupure dépend de la détection IP SLA : quelques secondes.
- **R10** : avec une clé fausse, l'adjacence tombe au bout de 40 s, et Lyon perd tout ce qui n'est pas local. Prouve-le, puis rétablis la clé.

## Pour la suite

NetCorp 04 ajoute un second opérateur et BGP. Ce que ce lab laisse en suspens : chaque site n'a qu'un accès Internet, et la liaison louée est un point unique de défaillance entre les sites.
