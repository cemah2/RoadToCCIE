# Solution · Lab 3.06 · NX-OS : prise en main et vPC

> Sorties abrégées, données à titre indicatif.

## Partie 1 : NX-OS

### Tâche 1

```
N9K-1# show vrf
VRF-Name                           VRF-ID State   Reason
default                                 1 Up      --
management                              2 Up      --
```

- `mgmt0` (la première carte de la VM) vit dans la VRF **`management`** : le trafic d'administration hors bande ne se mélange jamais aux tables de production, et une route par défaut de gestion ne détourne pas le trafic des serveurs. Ce lab ne l'utilise pas.
- Selon la plateforme et la version, les ports d'un Nexus 9000 démarrent en niveau 3 (`no switchport`) ou en niveau 2 : la configuration de la solution indique `switchport` ou `no switchport` sur **chaque** interface, pour ne dépendre d'aucune valeur par défaut.
- Différences d'écriture avec IOS : masques en notation `/30`, `ip router ospf 1 area 0.0.0.0` **sous l'interface**, plages `interface Ethernet1/1-2`, `show running-config interface …` ou `show running-config ospf` pour une seule section.

### Tâche 2

```
N9K-1(config)# router ospf 1
                 ^
% Invalid command at '^' marker.
N9K-1(config)# feature ospf
N9K-1(config)# feature interface-vlan
N9K-1(config)# feature hsrp
N9K-1(config)# feature lacp
N9K-1(config)# feature vpc
```

Chaque fonction est un processus distinct : on n'active que ce qui sert (mémoire, surface d'attaque). `no feature ospf` efface **toute** la configuration OSPF.

### Tâche 3

```
N9K-1# checkpoint AVANT-VPC
interface Ethernet1/6
  no switchport
  ip address 10.60.0.2/30
  ip ospf network point-to-point
  ip router ospf 1 area 0.0.0.0
  no shutdown
interface loopback0
  ip address 10.60.255.11/32
  ip router ospf 1 area 0.0.0.0
router ospf 1
  router-id 10.60.255.11

N9K-1# show diff rollback-patch checkpoint AVANT-VPC running-config
...
#Generating Rollback Patch
!!
interface Ethernet1/6
  no switchport
  ip address 10.60.0.2/30
...
```

`rollback running-config checkpoint AVANT-VPC` revient à cet état en appliquant le différentiel, avec un mode atomique par défaut : si une commande échoue, rien n'est appliqué.

## Partie 2 : le vPC

### Tâche 4

```
vrf context KEEPALIVE
interface Ethernet1/3
  no switchport
  vrf member KEEPALIVE
  ip address 10.255.255.1/30
vpc domain 10
  peer-switch
  role priority 10
  peer-keepalive destination 10.255.255.2 source 10.255.255.1 vrf KEEPALIVE
  delay restore 60
  peer-gateway
  auto-recovery
  ip arp synchronize
interface port-channel1
  switchport
  switchport mode trunk
  switchport trunk allowed vlan 10,20,3999
  spanning-tree port type network
  vpc peer-link
interface Ethernet1/1-2
  switchport
  switchport mode trunk
  switchport trunk allowed vlan 10,20,3999
  channel-group 1 mode active

N9K-1# show vpc
vPC domain id                     : 10
Peer status                       : peer adjacency formed ok
vPC keep-alive status             : peer is alive
Configuration consistency status  : success
Per-vlan consistency status       : success
Type-2 consistency status         : success
vPC role                          : primary
Number of vPCs configured         : 1
Peer Gateway                      : Enabled
Auto-recovery status              : Enabled, timer is off.(timeout = 240s)
Delay-restore status              : Timer is off.(timeout = 60s)

vPC Peer-link status
---------------------------------------------------------------------
id    Port   Status Active vlans
--    ----   ------ -------------------------------------------------
1     Po1    up     10,20,3999
```

La priorité de rôle la plus **basse** gagne : N9K-1 (10) est primaire. Le *keepalive* passe par un lien dédié dans sa propre VRF : il doit rester joignable quand le *peer-link* tombe, sinon chaque Nexus croirait l'autre mort.

### Tâche 5

```
interface port-channel20
  switchport
  switchport mode trunk
  switchport trunk allowed vlan 10,20
  vpc 20
interface Ethernet1/4
  switchport
  switchport mode trunk
  switchport trunk allowed vlan 10,20
  channel-group 20 mode active

N9K-1# show vpc 20
id    Port   Status Consistency Reason                Active vlans
--    ----   ------ ----------- ------                ------------
20    Po20   up     success     success               10,20

ACC1# show etherchannel summary
1      Po1(SU)         LACP      Et0/0(P)    Et0/1(P)
```

ACC1 voit **un seul** voisin LACP : les deux Nexus annoncent le même identifiant de système LACP, dérivé du domaine vPC. Avec `peer-switch`, ils annoncent aussi le **même pont racine** : ACC1 n'a qu'une racine, et aucun de ses ports vers les Nexus n'est bloqué.

### Tâche 6

```
N9K-1# show vpc consistency-parameters vpc 20
    Name                        Type  Local Value            Peer Value
    -------------               ----  ---------------------- -----------------------
    STP Mode                    1     Rapid-PVST             MST
    ...
N9K-1# show vpc 20
20    Po20   down*  failed      Global compat check failed  -
```

- **Type 1** (mode STP, mode du port-channel, vitesse…) : le vPC (ou tous les vPC, pour un paramètre global) est **suspendu** sur le secondaire. Une erreur de type 1 globale peut couper tous les serveurs d'un côté.
- **Type 2** (liste de VLAN autorisés…) : le vPC reste en service ; seuls les VLAN non cohérents sont suspendus (*graceful consistency check*), et un message prévient.

### Tâche 7

```
interface Vlan10
  no shutdown
  no ip redirects
  ip address 10.60.10.252/24
  ip ospf passive-interface
  ip router ospf 1 area 0.0.0.0
  hsrp version 2
  hsrp 10
    priority 110
    preempt
    ip 10.60.10.254
interface Vlan3999
  no shutdown
  no ip redirects
  ip address 10.60.0.9/30
  ip ospf network point-to-point
  ip router ospf 1 area 0.0.0.0
```

ACC1 répartit les trames de SRV10 sur les deux liens du port-channel : elles arrivent indifféremment sur N9K-1 ou N9K-2. En vPC, **les deux** Nexus routent les paquets destinés à la MAC virtuelle HSRP, même celui qui est en *standby* : pas de détour par le *peer-link*.

`peer-gateway` étend ce principe à la MAC **réelle** de l'autre Nexus : certains serveurs (ou équipements de stockage) répondent à la MAC source du paquet reçu au lieu d'utiliser leur passerelle ; sans `peer-gateway`, ce trafic traverserait le *peer-link*, où un paquet reçu d'un port vPC n'a pas le droit de ressortir par un autre port vPC.

Le VLAN 3999 sert à l'adjacence OSPF entre les deux Nexus : si un Nexus perd son lien vers CORE, il route encore par son voisin.

## Partie 3 : les pannes

### Tâche 8 : *keepalive* coupé

Rien ne change pour le trafic : le *peer-link* fonctionne. `show vpc` indique `peer is not reachable through peer-keepalive`. Le *keepalive* ne sert qu'à départager les Nexus quand le *peer-link* tombe.

### Tâche 9 : *peer-link* coupé

Le *keepalive* prouve que N9K-1 (primaire) est vivant : N9K-2 (secondaire) **suspend ses ports vPC et ses SVI** des VLAN du vPC. ACC1 perd un lien de son port-channel mais garde l'autre : SRV10 et PC20 ne voient qu'une courte perte. ORPH est sur N9K-1 : il ne perd rien. Un orphelin branché sur N9K-2 serait, lui, isolé du reste du VLAN.

```
N9K-2# show vpc
Peer status                       : peer link is down
vPC keep-alive status             : peer is alive
...
20    Po20   down   success     success               -
```

### Tâche 10 : perte de N9K-1

N9K-2 constate la perte du *peer-link* **et** du *keepalive* : il devient primaire opérationnel (`secondary, operational primary`) et garde ses ports vPC actifs. Si les deux Nexus redémarraient ensemble et qu'un seul revenait, `auto-recovery` lui permettrait de lever ses vPC au bout de 240 s sans pair.

Au retour de N9K-1, `delay restore 60` retarde ses ports vPC : il doit d'abord réapprendre ses routes (OSPF) et resynchroniser ARP (`ip arp synchronize`), sinon il recevrait du trafic qu'il ne saurait pas encore acheminer.

### Tâche 11

- Un serveur à une seule carte se branche de préférence sur le **primaire**, ou sur un switch en vPC ; `vpc orphan-port suspend` sur un port orphelin du secondaire le coupe en même temps que les vPC, pour qu'un serveur à deux cartes en actif/passif bascule sur l'autre.
- Un routeur externe qui forme une adjacence OSPF ou BGP **à travers** un port vPC envoie des paquets à destination d'un Nexus qui peuvent arriver sur l'autre et devoir traverser le *peer-link* : les règles de transmission du vPC les détruisent. On raccorde les routeurs par des liens routés dédiés (comme CORE ici) ; `layer3 peer-router` (dans le domaine vPC) lève cette restriction quand c'est inévitable.
- **vPC** : deux plans de contrôle indépendants, un seul switch logique vu en LACP. **VSS** et **StackWise Virtual** (Catalyst) : un seul plan de contrôle pour les deux châssis ; plus simple à gérer, mais une mise à jour ou un bogue touche les deux.

## Réponses aux questions d'entretien

1. Le *peer-link* synchronise les tables (MAC, ARP, IGMP) et transporte le trafic des orphelins et des pannes ; le *keepalive* vérifie que l'autre est vivant quand le *peer-link* tombe. Sur les mêmes liens, une coupure ferait perdre les deux à la fois : chaque Nexus se croirait seul (*dual-active*).
2. *Peer-link* seul : le secondaire suspend ses vPC et ses SVI. *Peer-link* et *keepalive* : chacun se croit seul et reste actif, risque de double actif ; à éviter par la conception (chemins physiques séparés).
3. Type 1 : suspension du vPC (ou de tous). Type 2 : le vPC reste, seuls les éléments incohérents (VLAN) sont suspendus.
4. Un port d'un seul Nexus portant un VLAN du vPC, sans lien vers l'autre Nexus.
5. Parce que chaque Nexus reçoit une partie des trames des serveurs : la MAC virtuelle HSRP est traitée localement par les deux, pour éviter de faire passer le trafic par le *peer-link*.
6. `peer-gateway` : chaque Nexus route aussi pour la MAC réelle de l'autre. `peer-switch` : les deux Nexus forment une seule racine spanning tree. `auto-recovery` : un Nexus seul après redémarrage lève ses vPC sans attendre son pair.
