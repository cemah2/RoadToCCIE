# Solution · Lab 2.04 · Campus : HSRP avec suivi IP SLA, VRRPv3 et GLBP

> Sorties abrégées, données à titre indicatif. Adresses MAC IOL : CORE = `aabb.cc00.0100`, DIST1 = `.0200`, DIST2 = `.0300`, ASW1 = `.0400`, ASW2 = `.0500`.

## Partie 1 : l'existant

### Tâche 1

```
DIST1# show etherchannel summary | include Po1
1      Po1(SU)         LACP      Et0/1(P)    Et0/2(P)
DIST1# show ip ospf neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
10.255.0.3        1   FULL/DR         00:00:35    10.1.3.3        Ethernet0/0
10.255.0.2        1   FULL/BDR        00:00:33    10.1.99.253     Vlan99
DIST1# show ip route 8.8.8.8
  Known via "ospf 1", distance 110, metric 11, type intra area
  * 10.1.3.3, from 10.255.0.3, via Ethernet0/0
```

Deux voisins par distribution : CORE par le lien montant, l'autre distribution par le VLAN 99. Les autres SVI sont passives.

Racine : aucune priorité n'est configurée, c'est donc la plus petite adresse MAC parmi les switchs, **DIST1**, qui est racine de tous les VLAN. C'est conforme au hasard, pas à une conception : le VLAN 20, dont la passerelle sera DIST2, est aussi enraciné sur DIST1.

## Partie 2 : suivi de la liaison montante

### Tâche 2

```
DIST1(config)# ip sla 1
DIST1(config-ip-sla)#  icmp-echo 10.1.3.3 source-interface Ethernet0/0
DIST1(config-ip-sla-echo)#   frequency 5
DIST1(config)# ip sla schedule 1 life forever start-time now
DIST1(config)# track 1 ip sla 1 reachability
DIST1(config-track)#  delay down 5 up 10
```

Sur DIST2, la cible est `10.2.3.3`.

```
DIST1# show track 1
Track 1
  IP SLA 1 reachability
  Reachability is Up
  Delay up 10 secs, down 5 secs
```

### Tâche 3

L'état de l'interface ne voit que le lien **local**. Pannes invisibles :

- un équipement intermédiaire (convertisseur de média, switch de transport, multiplexeur) en panne de l'autre côté, avec le lien local toujours *up* ;
- un équipement en face qui ne transmet plus (plan de contrôle figé, ACL appliquée par erreur) ;
- un lien optique coupé dans un seul sens.

Dans EVE, c'est même le cas général : couper un côté ne fait pas tomber l'autre (voir les conventions du workbook).

## Partie 3 : HSRP sur le VLAN 10

### Tâche 4

```
DIST1(config)# interface Vlan10
DIST1(config-if)#  standby version 2
DIST1(config-if)#  standby 10 ip 10.1.10.254
DIST1(config-if)#  standby 10 priority 110
DIST1(config-if)#  standby 10 preempt delay minimum 30
DIST1(config-if)#  standby 10 track 1 decrement 20

DIST2(config)# interface Vlan10
DIST2(config-if)#  standby version 2
DIST2(config-if)#  standby 10 ip 10.1.10.254
DIST2(config-if)#  standby 10 preempt

DIST1# show standby brief
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Vl10        10   110 P Active  local           10.1.10.253     10.1.10.254
```

Adresse MAC virtuelle HSRPv2 : `0000.0c9f.f00a` (`0000.0c9f.fXXX`, avec XXX = numéro de groupe en hexadécimal).

## Partie 4 : VRRPv3 sur le VLAN 20

### Tâche 5

```
DISTx(config)# fhrp version vrrp v3

DIST2(config)# interface Vlan20
DIST2(config-if)#  vrrp 20 address-family ipv4
DIST2(config-if-vrrp)#   address 10.1.20.254 primary
DIST2(config-if-vrrp)#   priority 110
DIST2(config-if-vrrp)#   track 1 decrement 20

DIST1(config)# interface Vlan20
DIST1(config-if)#  vrrp 20 address-family ipv4
DIST1(config-if-vrrp)#   address 10.1.20.254 primary

DIST2# show vrrp brief
Interface          Grp  A-F Pri  Time Own Pre State   Master addr/Group addr
Vl20                20 IPv4 110     0  N   Y  MASTER  10.1.20.253(local) 10.1.20.254
```

En VRRP, la **préemption est active par défaut** (colonne `Pre` à `Y`), contrairement à HSRP. Adresse MAC virtuelle : `0000.5e00.0114` (`0000.5e00.01XX`, XX = groupe).

## Partie 5 : GLBP sur le VLAN 30

### Tâche 6

```
DIST1(config)# interface Vlan30
DIST1(config-if)#  glbp 30 ip 10.1.30.254
DIST1(config-if)#  glbp 30 priority 110
DIST1(config-if)#  glbp 30 preempt
DIST1(config-if)#  glbp 30 weighting 100 lower 75 upper 90
DIST1(config-if)#  glbp 30 weighting track 1 decrement 30
DIST1(config-if)#  glbp 30 load-balancing round-robin
```

DIST2 : la même chose, sans priorité ni préemption.

```
DIST1# show glbp brief
Interface   Grp  Fwd Pri State    Address         Active router   Standby router
Vl30        30   -   110 Active   10.1.30.254     local           10.1.30.253
Vl30        30   1   -   Active   0007.b400.1e01  local           -
Vl30        30   2   -   Listen   0007.b400.1e02  10.1.30.253     -
```

### Tâche 7

```
PC3> arp
00:07:b4:00:1e:01  10.1.30.254 expires in 115 seconds
PC4> arp
00:07:b4:00:1e:02  10.1.30.254 expires in 117 seconds
```

- L'**AVG** (*Active Virtual Gateway*, DIST1) répond seul aux requêtes ARP pour `.254`. À chaque requête, il donne l'adresse MAC virtuelle d'un forwarder différent (*round-robin*).
- Chaque **AVF** (*Active Virtual Forwarder*) possède une adresse MAC virtuelle (`0007.b400.XXYY` : XX = groupe 30 = `1e`, YY = numéro de forwarder) et transmet le trafic qui lui est adressé.

PC3 envoie donc son trafic à un switch, PC4 à l'autre : les **deux** passerelles transmettent, sans configurer deux groupes. L'ordre exact dépend des requêtes ARP.

### Tâche 8

```
ASW2# show spanning-tree vlan 30 | include Et0
Et0/1               Root FWD 100       128.2    P2p
Et0/2               Altn BLK 100       128.3    P2p
ASW2# show mac address-table vlan 30 | include 0007.b400
  30    0007.b400.1e01    DYNAMIC     Et0/1
  30    0007.b400.1e02    DYNAMIC     Et0/1
```

DIST1 étant racine du VLAN 30, le lien ASW2–DIST2 est **bloqué** pour ce VLAN. Les trames vers l'AVF de DIST2 montent donc vers DIST1 puis traversent Po1 jusqu'à DIST2. Le partage de charge de GLBP ajoute un saut et charge le Po1, sans rien gagner sur les liens montants. GLBP n'a de vrai intérêt que si les **deux** liens montants de l'accès transmettent : topologie sans boucle (en U inversé, où chaque VLAN ne s'étend pas entre les deux distributions), ou EtherChannel multichâssis (VSS, StackWise Virtual).

## Partie 6 : alignement et bascule

### Tâche 9

```
DIST1(config)# spanning-tree vlan 10,30,99,999 priority 4096
DIST1(config)# spanning-tree vlan 20 priority 8192
DIST2(config)# spanning-tree vlan 20 priority 4096
DIST2(config)# spanning-tree vlan 10,30,99,999 priority 8192
DISTx(config)# interface range Ethernet1/0 - 1
DISTx(config-if-range)#  spanning-tree guard root
```

Pour le VLAN 20, le chemin entre ASW1 et la passerelle DIST2 est maintenant **direct** : avant l'alignement, il passait par DIST1 et Po1. Po1 est doublé : Root Guard sur les ports d'accès ne présente pas le risque vu au lab 2.03, tâche 10.

### Tâche 10

```
CORE(config)# interface Ethernet0/1
CORE(config-if)#  shutdown

DIST1#
%TRACK-6-STATE: 1 ip sla 1 reachability Up -> Down
%HSRP-5-STATECHANGE: Vlan10 Grp 10 state Active -> Speak
%GLBP-6-FWDSTATECHANGE: Vlan30 Grp 30 Fwd 1 state Active -> Listen
DIST2#
%HSRP-5-STATECHANGE: Vlan10 Grp 10 state Standby -> Active
%GLBP-6-FWDSTATECHANGE: Vlan30 Grp 30 Fwd 1 state Listen -> Active
```

| VLAN | Avant | Après | Pertes (ordre de grandeur) | Raison |
|---|---|---|---|---|
| 10 (HSRP) | DIST1 | DIST2 | 5 à 15 s | Détection IP SLA (jusqu'à 5 s), `delay down` 5 s, puis priorité 110 − 20 = 90 < 100 : DIST2 préempte |
| 20 (VRRP) | DIST2 | DIST2 | aucune | La panne ne touche pas DIST2 |
| 30 (GLBP) | DIST1 et DIST2 | DIST2 seul | 5 à 15 s pour les PC envoyés vers DIST1 | Poids 100 − 30 = 70 < 75 : DIST1 cesse d'être AVF, DIST2 reprend son adresse MAC virtuelle. DIST1 **reste AVG** (la priorité n'a pas changé) |

Les PC ne voient rien d'autre qu'une coupure : l'adresse IP et l'adresse MAC de leur passerelle n'ont pas changé.

### Tâche 11

DIST1 garde son voisinage OSPF avec CORE jusqu'à l'expiration du *dead interval* (40 s) : pendant ce temps, il continue d'envoyer le trafic vers `8.8.8.8` par e0/0, où il est perdu. Une fois le voisinage tombé, la route passe par le VLAN 99 et DIST2 (métrique 21).

Pour les PC, cela n'a plus d'importance dès que les passerelles ont basculé (au bout de 5 à 15 s) : le trafic montant arrive sur DIST2. Le trafic retour ne passe plus par DIST1 non plus, car CORE a retiré tout de suite les routes apprises par son interface éteinte. **Sans** le suivi IP SLA, les PC du VLAN 10 auraient perdu 40 s de trafic, puis seraient passés par DIST1, Po1 et DIST2. BFD (lab 2.11) réduit le délai de détection d'OSPF à moins d'une seconde.

### Tâche 12

```
CORE(config-if)#  no shutdown
```

1. La sonde réussit à nouveau ; le suivi repasse *Up* après le `delay up` de 10 s.
2. **GLBP** : le poids remonte à 100, au-dessus du seuil haut 90 : DIST1 redevient AVF de son forwarder. Il y a préemption par défaut des forwarders, après un délai de 30 s.
3. **HSRP** : priorité 110, mais DIST1 attend au moins 30 s (`preempt delay minimum 30`) avant de reprendre le rôle actif.
4. **VRRP** : rien à faire.

Le délai de préemption laisse le temps au **routage** de converger (voisinage OSPF, apprentissage des routes) avant d'attirer le trafic : sans délai, DIST1 deviendrait actif dès que la sonde répond, peut-être avant d'avoir appris la route vers `8.8.8.8`, et créerait un trou noir. Le délai `up 10` du suivi évite aussi les oscillations sur un lien instable.

## Réponses aux questions d'entretien

1. **HSRP** : Cisco, un actif et un en attente, MAC `0000.0c9f.fXXX` (v2), pas de préemption par défaut. **VRRP** : standard IETF (RFC 5798 pour v3), un maître et des secours, MAC `0000.5e00.01XX`, préemption par défaut, et l'adresse virtuelle peut être celle d'une interface réelle. **GLBP** : Cisco, un AVG et jusqu'à 4 AVF qui transmettent tous, MAC `0007.b400.XXYY`, partage de charge intégré.
2. Pour qu'un routeur qui redémarre ne reprenne pas le trafic sans y avoir été autorisé. Le délai lui laisse le temps de construire ses tables de routage et ARP avant de devenir actif.
3. À mesurer un chemin de bout en bout (ping, latence, gigue, HTTP) et à alimenter des objets de suivi : bascule de passerelle, route statique conditionnelle, déclenchement de PBR.
4. Pour que le trafic des postes atteigne la passerelle par le chemin le plus court, sans traverser l'autre distribution, et que la panne d'un lien affecte de façon cohérente les deux mécanismes.
5. Quand plusieurs passerelles sont joignables **en parallèle** depuis l'accès : liens montants tous actifs (topologie sans boucle, VSS, StackWise Virtual, ou VLAN limité à un seul switch d'accès).
6. En configurant **plusieurs groupes** : un groupe par VLAN avec des actifs différents (ce que fait ce lab avec HSRP et VRRP), ou deux groupes sur le même VLAN avec deux adresses virtuelles distribuées à des moitiés de postes par DHCP.
