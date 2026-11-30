# Solution · Lab 2.20 · Tunnels GRE : routage par-dessus, routage récursif et MTU

> Sorties abrégées, données à titre indicatif.

## Partie 1 : la liaison qui tombe

### Tâche 1

```
R1#
%LINEPROTO-5-UPDOWN: Line protocol on Interface Tunnel0, changed state to up
%OSPF-5-ADJCHG: Process 1, Nbr 10.255.0.2 on Tunnel0 from LOADING to FULL, Loading Done
%TUN-5-RECURDOWN: Tunnel0 temporarily disabled due to recursive routing
%LINEPROTO-5-UPDOWN: Line protocol on Interface Tunnel0, changed state to down
%OSPF-5-ADJCHG: Process 1, Nbr 10.255.0.2 on Tunnel0 from FULL to DOWN, Neighbor Down: Interface down or detached

R1# show ip route 198.51.100.2
Routing entry for 198.51.100.0/30
  Known via "ospf 1", distance 110, metric 1010, type intra area
  * 172.16.12.2, via Tunnel0
```

`network 0.0.0.0 255.255.255.255 area 0` active OSPF sur **toutes** les interfaces, y compris le lien vers l'opérateur. R2 annonce donc son réseau public `198.51.100.0/30` dans OSPF, par le tunnel. Le cycle :

1. Le tunnel monte, l'adjacence OSPF s'établit.
2. R1 apprend `198.51.100.0/30` par OSPF via Tunnel0. Ce `/30` est plus précis que la route par défaut statique : il l'emporte, même avec une distance plus élevée.
3. Pour joindre la destination du tunnel (`198.51.100.2`), R1 devrait passer… par le tunnel. IOS détecte la boucle et coupe le tunnel (`RECURDOWN`).
4. Le tunnel tombe, la route OSPF disparaît, la route par défaut reprend, le tunnel remonte : retour à l'étape 1.

### Tâche 2

```
R1(config)# router ospf 1
R1(config-router)#  no network 0.0.0.0 255.255.255.255 area 0
R1(config-router)#  network 172.16.12.0 0.0.0.3 area 0
R1(config-router)#  network 192.168.1.0 0.0.0.255 area 0
R1(config-router)#  passive-interface Ethernet0/0
```

Même chose sur R2 avec `192.168.2.0`. Les adresses publiques (l'*underlay*) restent hors d'OSPF : seuls le tunnel et les LAN (l'*overlay*) y sont.

```
R1# show ip route 192.168.2.0
  Known via "ospf 1", distance 110, metric 1010
  * 172.16.12.2, via Tunnel0
```

Le coût 1000 du tunnel vient de sa bande passante par défaut (100 kb/s) : on la règle souvent (`bandwidth`) pour que le coût reflète le vrai débit.

### Tâche 3

- Une route statique **hôte** vers la destination du tunnel par l'opérateur (`ip route 198.51.100.2 255.255.255.255 203.0.113.1`) : une `/32` l'emporte toujours sur ce que l'IGP pourrait apprendre.
- Une ***front-door VRF*** : l'interface vers l'opérateur et la source du tunnel sont dans une VRF de transport (`tunnel vrf`), qui n'a aucune route apprise par le tunnel. Les deux tables sont étanches.
- Filtrer à la réception (`distribute-list in`) les préfixes publics sur l'interface tunnel.

## Partie 2 : la MTU

### Tâche 4

```
PC1> ping 192.168.2.10 -l 1472 -D
*192.168.1.254 icmp_seq=1 ttl=255 time=0.5 ms (ICMP type:3, code:4, Don't fragment set (mtu = 1476))

R1# show interfaces Tunnel0 | include MTU
  MTU 17916 bytes, BW 100 Kbit/sec, DLY 50000 usec,
R1# show ip interface Tunnel0 | include MTU
  MTU is 1476 bytes
```

Le paquet IP de 1500 octets doit être encapsulé : 1500 + 20 (IPv4 externe) + 4 (GRE) = 1524 octets, plus que la MTU de 1500 du lien vers l'opérateur. Avec le bit DF, R1 ne peut pas fragmenter : il renvoie un ICMP « fragmentation nécessaire, MTU 1476 ». La MTU IP du tunnel par défaut est **1476** = 1500 − 24.

### Tâche 5

Les pings sont petits. Une page web provoque des segments TCP pleins (1460 octets de données dans 1500 octets de paquet), souvent envoyés avec le bit DF. Si l'ICMP « fragmentation nécessaire » est filtré quelque part (pare-feu, opérateur), le serveur ne réduit jamais la taille de ses segments : les gros paquets sont perdus, les petits passent. La connexion s'ouvre, la page commence, puis se fige. C'est un **trou noir PMTUD**.

### Tâche 6

```
R1(config)# interface Tunnel0
R1(config-if)#  ip mtu 1400
R1(config-if)#  ip tcp adjust-mss 1360
```

1360 = 1400 − 20 (en-tête IP) − 20 (en-tête TCP).

- `ip mtu` agit sur les **paquets IP** routés vers le tunnel : au-delà de 1400 octets, R1 fragmente avant d'encapsuler, ou renvoie l'ICMP si DF est positionné.
- `ip tcp adjust-mss` agit sur les **connexions TCP** : R1 réécrit l'option MSS des segments SYN qui traversent le tunnel. Les deux extrémités ne proposent alors jamais de segments trop gros. C'est ce qui règle le problème du web, même si les ICMP sont filtrés.

La marge (1400 au lieu de 1476) laisse la place d'ajouter IPsec plus tard (jusqu'à environ 60 à 70 octets de plus).

## Partie 3 : les keepalives

### Tâche 7

Sans *keepalive*, Tunnel0 reste ***up/up*** : l'état d'un tunnel GRE ne dépend que de l'existence d'une route vers sa destination, que R1 a toujours (route par défaut). OSPF finit par détecter la panne au bout de son *dead interval* (40 s), puisque ses *hellos* ne passent plus.

### Tâche 8

```
R1(config-if)#  keepalive 5 3

R1#
%LINEPROTO-5-UPDOWN: Line protocol on Interface Tunnel0, changed state to down
```

Au bout de 3 échecs à 5 s d'intervalle (15 s), le tunnel passe *down*. Les *keepalives* sont indispensables quand **aucun protocole de routage** ne tourne dans le tunnel : avec des routes statiques vers le tunnel, rien d'autre ne retirerait la route d'une interface toujours *up*. Ils permettent alors à une route statique flottante de prendre le relais.

### Tâche 9

On le protège avec IPsec : `tunnel protection ipsec profile` (GRE dans IPsec, en mode transport). GRE apporte ce qu'une crypto map seule ne sait pas faire : une **interface** routable, qui transporte le **multicast** (et donc OSPF ou EIGRP) et d'autres protocoles, avec un état *up/down* exploitable par le routage. C'est le principe du DMVPN (lab 2.21) et des VTI (lab 2.22).

## Réponses aux questions d'entretien

1. Le cas où la meilleure route vers la destination du tunnel passe par le tunnel lui-même. On l'évite en n'annonçant pas l'*underlay* dans l'IGP de l'*overlay*, avec une route hôte vers la destination, ou avec une *front-door VRF*.
2. Parce que GRE fournit une interface qui transporte le multicast, et donc les protocoles de routage dynamiques ; un tunnel IPsec pur (crypto map) ne chiffre que de l'unicast désigné par une ACL.
3. `ip mtu` limite la taille des paquets IP (fragmentation ou ICMP) ; `ip tcp adjust-mss` réécrit la MSS des SYN TCP, pour que les extrémités n'envoient jamais de segments trop gros.
4. La découverte de la MTU du chemin : l'émetteur envoie avec DF et réduit sa taille à chaque ICMP « fragmentation nécessaire ». Elle casse quand ces ICMP sont filtrés.
5. À faire passer l'interface tunnel à *down* quand l'autre extrémité ne répond plus, pour que les routes statiques qui en dépendent soient retirées.
6. Une VRF qui contient l'interface physique vers Internet et sert de transport aux tunnels, séparée de la table qui contient l'*overlay* : plus de routage récursif possible, et une meilleure sécurité.
