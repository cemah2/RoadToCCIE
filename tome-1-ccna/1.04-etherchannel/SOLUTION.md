# Solution · Lab 1.04 · EtherChannel

> Sorties abrégées, données à titre indicatif.

Configurations finales : [`configs/solution/`](configs/solution/).

## Partie 1 : EtherChannel L2

### Tâche 1 : Po1 en LACP

```
SW1(config)# interface range Ethernet0/0 - 1
SW1(config-if-range)#  switchport trunk encapsulation dot1q
SW1(config-if-range)#  switchport trunk native vlan 999
SW1(config-if-range)#  switchport trunk allowed vlan 10
SW1(config-if-range)#  switchport mode trunk
SW1(config-if-range)#  switchport nonegotiate
SW1(config-if-range)#  channel-group 1 mode active
Creating a port-channel interface Port-channel 1

SW2(config)# interface range Ethernet0/0 - 1
SW2(config-if-range)#  ... (mêmes paramètres trunk)
SW2(config-if-range)#  channel-group 1 mode passive
```

Ensuite, configure les mêmes paramètres trunk sur `interface Port-channel1` des deux côtés : c'est l'interface logique que l'on gère au quotidien. **LACP** (IEEE 802.3ad, désormais 802.1AX) est le standard : `active` envoie des LACPDU, `passive` se contente d'y répondre. Il faut au moins un côté actif.

### Tâche 2 : Po2 en PAgP

```
SW1(config)# interface range Ethernet0/2 - 3
SW1(config-if-range)#  ... (paramètres trunk)
SW1(config-if-range)#  channel-group 2 mode desirable
SW3(config)# interface range Ethernet0/2 - 3
SW3(config-if-range)#  ... (paramètres trunk)
SW3(config-if-range)#  channel-group 2 mode auto
```

**PAgP** est le protocole propriétaire Cisco : `desirable` négocie activement, `auto` répond. On le rencontre encore sur les vieux parcs Cisco.

### Tâche 3 : Po3 statique

```
SW2(config)# interface range Ethernet1/0 - 1
SW2(config-if-range)#  ... (paramètres trunk)
SW2(config-if-range)#  channel-group 3 mode on
SW3 : identique
```

Aucun protocole n'est échangé : chaque côté considère le groupe comme actif, quoi qu'il y ait en face.

### Tâche 4

```
SW3# show etherchannel summary
Flags:  D - down        P - bundled in port-channel
        I - stand-alone s - suspended
        R - Layer3      S - Layer2
        U - in use      ...
Group  Port-channel  Protocol    Ports
------+-------------+-----------+------------------------
2      Po2(SU)         PAgP      Et0/2(P)    Et0/3(P)
3      Po3(SU)          -        Et1/0(P)    Et1/1(P)

SW3# show spanning-tree vlan 10 | begin Interface
Interface           Role Sts Cost      Prio.Nbr Type
Po2                 Root FWD 56        128.65   P2p
Po3                 Altn BLK 56        128.66   P2p
Et1/2               Desg FWD 100       128.7    P2p Edge
```

Spanning Tree ne voit plus que les **interfaces logiques** Po2 et Po3 : il n'y a plus de câble bloqué à l'intérieur d'un groupe. Le coût d'un Port-channel est calculé sur la bande passante agrégée (2 × 10 Mb/s), donc inférieur à celui d'un port seul (100). La valeur exacte dépend de la plateforme et de la méthode de calcul.

### Tâche 5

Couper un membre de Po3 (des deux côtés) ne fait perdre **aucun ping, ou un seul** : le trafic est redistribué sur le membre restant, et Spanning Tree ne recalcule rien puisque Po3 reste *up*.

Si tu ne désactives qu'un côté, l'autre switch continue d'envoyer une partie des flux sur ce membre, et ces flux sont perdus. Avec LACP, l'absence de LACPDU finit par retirer le membre (environ 90 s avec les temporisateurs par défaut, 3 s avec `lacp rate fast`). En mode `on`, rien ne le détecte jamais : encore une raison de préférer LACP.

## Partie 2 : EtherChannel L3

### Tâche 6

```
SW1(config)# interface range Ethernet1/2 - 3
SW1(config-if-range)#  no switchport
SW1(config-if-range)#  no ip address
SW1(config-if-range)#  channel-group 10 mode active
SW1(config)# interface Port-channel10
SW1(config-if)#  no switchport
SW1(config-if)#  ip address 10.0.1.2 255.255.255.252

R1(config)# interface Port-channel10
R1(config-if)#  ip address 10.0.1.1 255.255.255.252
R1(config)# interface range Ethernet0/0 - 1
R1(config-if-range)#  no ip address
R1(config-if-range)#  channel-group 10 mode active
R1(config-if-range)#  no shutdown
```

Le drapeau `R` (*Layer3*) remplace `S` dans `show etherchannel summary` : `Po10(RU)`.

### Tâche 7

```
SW1(config)# ip route 0.0.0.0 0.0.0.0 10.0.1.1
R1(config)# ip route 192.168.10.0 255.255.255.0 10.0.1.2
PC1> ping 10.255.0.1
84 bytes from 10.255.0.1 icmp_seq=1 ttl=254 time=...
```

TTL 254 : deux routeurs ont été traversés (SW1, puis R1 qui répond).

## Partie 3 : répartition de charge et dépannage

### Tâche 8

```
SW1# show etherchannel load-balance
EtherChannel Load-Balancing Configuration:
        src-mac                       <- valeur par défaut fréquente
SW1(config)# port-channel load-balance src-dst-ip       <- sur les trois switchs
```

Le choix du lien se fait par **hachage** des champs choisis : un même flux reste toujours sur le même lien, ce qui évite le déséquilibre des paquets. Avec `src-mac`, tout le trafic qui remonte vers SW1 a la même adresse MAC source pour un hôte donné, et après routage, tout le trafic qui redescend depuis SW1 porte l'adresse MAC de la SVI : un seul lien serait utilisé. `src-dst-ip` répartit selon les couples d'adresses IP, beaucoup plus variés.

### Tâche 9

```
SW3(config)# interface Ethernet1/1
SW3(config-if)#  channel-group 3 mode active
```

SW3 refuse généralement de mélanger un membre LACP dans un groupe statique : il demande d'abord de retirer le membre (`no channel-group`), puis crée le groupe avec le nouveau protocole. Une fois le changement forcé, le membre en LACP ne reçoit aucune LACPDU de SW2 (qui est en `on`). Il reste hors du groupe : drapeau `I` (*stand-alone*) ou `s` (*suspended*) selon la version. Côté SW2, le port est toujours vu comme membre du groupe statique. Une telle asymétrie peut créer une boucle ou un trou noir : c'est pour ça qu'on préfère LACP partout. Rétablis `channel-group 3 mode on`.

### Tâche 10

```
SW2(config)# interface Ethernet0/1
SW2(config-if)#  switchport trunk native vlan 1

%EC-5-CANNOT_BUNDLE2: Et0/1 is not compatible with Po1 and will be suspended (native vlan of Et0/1 is 1, Po1 id 999)

SW2# show etherchannel summary
1      Po1(SU)         LACP      Et0/0(P)    Et0/1(s)
```

Le membre est **suspendu** (`s`) : sa configuration diffère de celle du Port-channel. Rétablis avec `switchport trunk native vlan 999`. C'est la raison de la règle « on configure le Port-channel, pas les membres ».

### Tâche 11

`write memory` (ou `copy running-config startup-config`) sur chaque équipement modifié, puis **Export CFG** dans EVE pour qu'un Wipe te rende cet état final.

## Réponses aux questions d'entretien

1. Vitesse et duplex, mode du port (accès ou trunk), VLAN d'accès ou VLAN natif, VLAN autorisés, encapsulation, et le type (L2 ou L3).
2. **LACP**, parce qu'il est normalisé et interopérable avec tous les constructeurs (serveurs, hyperviseurs, pare-feu). PAgP ne se justifie que dans un parc Cisco ancien.
3. **Non** : un flux est haché sur un seul lien. Le gain est global, sur l'ensemble des flux, et la redondance est immédiate.
4. En **L2**, le Port-channel est un port de switch (accès ou trunk) qui participe aux VLAN et à Spanning Tree. En **L3**, c'est une interface routée avec une adresse IP, typiquement entre deux équipements de niveau 3.
5. Sans protocole, aucun contrôle n'est fait de l'autre côté : une erreur de câblage ou de configuration n'est pas détectée et peut provoquer une boucle ou une perte de trafic. LACP détecte ces erreurs et retire les liens défaillants.
