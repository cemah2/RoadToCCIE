# Solution · Lab 1.02 · Routage inter-VLAN

> Sorties abrégées, données à titre indicatif.

Configurations finales (fin de partie B) : [`configs/solution/`](configs/solution/).

## Partie A : router-on-a-stick

### Tâche 1

```
R1(config)# interface Ethernet0/0
R1(config-if)#  no shutdown
R1(config)# interface Ethernet0/0.10
R1(config-subif)#  description Passerelle VLAN 10 UTILISATEURS
R1(config-subif)#  encapsulation dot1Q 10
R1(config-subif)#  ip address 192.168.10.254 255.255.255.0
R1(config)# interface Ethernet0/0.20
R1(config-subif)#  description Passerelle VLAN 20 TELEPHONIE
R1(config-subif)#  encapsulation dot1Q 20
R1(config-subif)#  ip address 192.168.20.254 255.255.255.0
R1(config)# interface Ethernet0/0.30
R1(config-subif)#  description Passerelle VLAN 30 SERVEURS
R1(config-subif)#  encapsulation dot1Q 30
R1(config-subif)#  ip address 192.168.30.254 255.255.255.0
```

Le numéro de sous-interface (`.10`) n'est qu'un nom : c'est `encapsulation dot1Q 10` qui associe la sous-interface au VLAN. Par convention, on fait correspondre les deux pour la lisibilité.

### Tâche 2

```
PC1> trace 192.168.30.3
trace to 192.168.30.3, 8 hops max, press Ctrl+C to stop
 1   192.168.10.254   1.5 ms  1.1 ms  1.0 ms
 2   *192.168.30.3   2.0 ms (ICMP type:3, code:3, Destination port unreachable)
```

Un seul routeur est traversé : la passerelle du VLAN 10. La deuxième ligne correspond à la destination elle-même.

### Tâche 3

```
R1# show ip route connected
C        10.255.0.1/32 is directly connected, Loopback0
C        192.168.10.0/24 is directly connected, Ethernet0/0.10
C        192.168.20.0/24 is directly connected, Ethernet0/0.20
C        192.168.30.0/24 is directly connected, Ethernet0/0.30

R1# show vlans
Virtual LAN ID:  10 (IEEE 802.1Q Encapsulation)
   vLAN Trunk Interface:   Ethernet0/0.10
   Protocols Configured:   Address:          Received:     Transmitted:
           IP              192.168.10.254         ...
```

Chemin d'un paquet de PC1 (VLAN 10) vers PC2 (VLAN 20), branchés sur le même SW2 : PC1 → SW2 → trunk → SW1 → trunk → R1 (sortie e0/0.20) → SW1 → SW2 → PC2. Le lien SW1–R1 est traversé une fois à l'aller vers R1 et une fois au retour. Tout le trafic inter-VLAN du site passe dans ce seul lien, dans les deux sens : c'est le goulot d'étranglement du router-on-a-stick.

## Partie B : migration

### Tâche 4 : plan de migration

1. **Préparer** sur SW1 : `ip routing`, SVI 10/20/30 avec `.254`, en `shutdown`. Aucun impact.
2. **Couper l'ancienne passerelle** : supprimer les sous-interfaces de R1. La coupure commence.
3. **Activer la nouvelle** : `no shutdown` sur les SVI. La coupure s'arrête.
4. **Vérifier** : pings et traceroutes depuis chaque VLAN.
5. **Raccorder et router** : lien routé R1–SW1 et routes statiques. Seul l'accès au reste du réseau (Loopback0) dépend de cette étape.
6. **Nettoyer et sauvegarder.**

Si les étapes 2 et 3 étaient inversées, la même adresse `192.168.x.254` existerait sur deux équipements du même VLAN. Les PC et les équipements recevraient des réponses ARP contradictoires, et la coupure deviendrait aléatoire, donc beaucoup plus difficile à diagnostiquer.

### Tâche 5

```
SW1(config)# ip routing
SW1(config)# interface Vlan10
SW1(config-if)#  ip address 192.168.10.254 255.255.255.0
SW1(config-if)#  shutdown
SW1(config)# interface Vlan20
SW1(config-if)#  ip address 192.168.20.254 255.255.255.0
SW1(config-if)#  shutdown
SW1(config)# interface Vlan30
SW1(config-if)#  ip address 192.168.30.254 255.255.255.0
SW1(config-if)#  shutdown
```

### Tâche 6

```
R1(config)# no interface Ethernet0/0.10
R1(config)# no interface Ethernet0/0.20
R1(config)# no interface Ethernet0/0.30

SW1(config)# interface range Vlan10, Vlan20, Vlan30
SW1(config-if-range)#  no shutdown
```

Si un PC ne répond plus, son cache ARP associe encore `.254` à l'adresse MAC de R1 : `clear arp` sur le VPCS, ou attends l'expiration du cache.

> Note : `no interface` sur une sous-interface la retire de la configuration. Selon les versions, elle peut rester visible à l'état *deleted* dans `show ip interface brief` jusqu'au prochain redémarrage. C'est normal.

### Tâche 7

```
R1(config)# interface Ethernet0/0
R1(config-if)#  description Lien route vers SW1 e0/0
R1(config-if)#  ip address 10.0.1.1 255.255.255.252

SW1(config)# interface Ethernet0/0
SW1(config-if)#  description Lien route vers R1 e0/0
SW1(config-if)#  no switchport
SW1(config-if)#  ip address 10.0.1.2 255.255.255.252
```

`no switchport` transforme le port de switch en interface de niveau 3 : il ne participe plus aux VLAN ni à Spanning Tree, et la configuration trunk disparaît.

### Tâche 8 : routes statiques

Calcul du résumé (troisième octet) :

| Réseau | Binaire |
|---|---|
| 10 | `000`01010 |
| 20 | `000`10100 |
| 30 | `000`11110 |

Les trois premiers bits sont communs, soit 16 + 3 = **/19** : `192.168.0.0/19` (192.168.0.0 à 192.168.31.255). Le résumé couvre 32 réseaux /24 pour 3 réellement utilisés, mais aucun préfixe plus long ne contient les trois.

```
SW1(config)# ip route 0.0.0.0 0.0.0.0 10.0.1.1
R1(config)# ip route 192.168.0.0 255.255.224.0 10.0.1.2
```

### Tâche 9

```
PC1> trace 192.168.20.2
 1   192.168.10.254   0.8 ms ...      <- c'est désormais SW1
 2   *192.168.20.2 ...

PC1> trace 10.255.0.1
 1   192.168.10.254 ...
 2   *10.0.1.1 ...
```

Pour joindre la Loopback0, R1 répond depuis l'adresse de l'interface par laquelle le paquet sort vers PC1, soit `10.0.1.1`. Le trafic entre VLAN ne monte plus jusqu'à R1 : il est commuté et routé dans SW1, matériellement sur un vrai switch (CEF).

### Tâche 10 : autostate

1. Avec e1/0 désactivée, **Vlan30 reste up** : le VLAN 30 est encore autorisé et en forwarding sur le trunk e0/1 vers SW2. Pour le switch, le VLAN est donc toujours « vivant ».
2. Après `switchport trunk allowed vlan 10,20` sur e0/1 des deux côtés, le seul port du VLAN 30 sur SW1 est e1/0 : en le coupant, **Vlan30 passe down/down**. La route connectée 192.168.30.0/24 disparaît de la table de routage.
3. `no shutdown` sur e1/0 : Vlan30 remonte.

Ce comportement est utile : une SVI down retire sa route, ce qui évite d'annoncer un réseau injoignable. C'est aussi pour ça qu'on limite les VLAN autorisés sur chaque trunk à ceux qui sont vraiment présents de l'autre côté.

### Tâche 11

`write memory` (ou `copy running-config startup-config`) sur chaque équipement modifié, puis **Export CFG** dans EVE pour qu'un Wipe te rende cet état final.

## Réponses aux questions d'entretien

1. **Router-on-a-stick** : simple et économique, il ne demande qu'un routeur et un lien. En revanche, tout le trafic inter-VLAN passe dans un seul lien et dans le processeur du routeur, et ce lien est un point unique de défaillance.
2. Une **SVI** est l'interface de niveau 3 d'un VLAN sur un switch. Elle est up/up si le VLAN existe et qu'au moins un port du VLAN (accès ou trunk) est en état forwarding.
3. Une **SVI** sert de passerelle à un VLAN, potentiellement présent sur plusieurs ports. Un **port routé** est un lien de niveau 3 point à point, sans VLAN ni Spanning Tree, idéal entre deux équipements de niveau 3.
4. Sur un switch multicouche, le routage est désactivé par défaut pour qu'il se comporte comme un simple switch : `ip routing` l'active. Sur un routeur, `ip routing` est actif par défaut.
5. Une route de résumé trop large attire du trafic vers des réseaux qui n'existent pas, ou qui existent ailleurs, d'où des trous noirs et du routage asymétrique. Sur l'équipement qui fait le résumé, on ajoute souvent une route vers `Null0` pour éviter les boucles. On le verra avec OSPF et EIGRP.
