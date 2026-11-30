# Solution · Lab 2.21 · DMVPN : phases 1, 2 et 3, protégé par IPsec

> Sorties abrégées, données à titre indicatif. Les configurations du dossier `solution` correspondent à l'état final (phase 3 avec IPsec) ; les phases 1 et 2 sont détaillées ci-dessous.

## Partie 1 : phase 1

### Tâche 1

```
HUB(config)# interface Tunnel0
HUB(config-if)#  ip address 10.100.0.1 255.255.255.0
HUB(config-if)#  ip mtu 1400
HUB(config-if)#  ip tcp adjust-mss 1360
HUB(config-if)#  ip nhrp authentication Dmvpn!26
HUB(config-if)#  ip nhrp network-id 100
HUB(config-if)#  ip nhrp holdtime 300
HUB(config-if)#  ip nhrp map multicast dynamic
HUB(config-if)#  tunnel source Ethernet0/1
HUB(config-if)#  tunnel mode gre multipoint

SP1(config)# interface Tunnel0
SP1(config-if)#  ip address 10.100.0.11 255.255.255.0
SP1(config-if)#  ip mtu 1400
SP1(config-if)#  ip tcp adjust-mss 1360
SP1(config-if)#  ip nhrp authentication Dmvpn!26
SP1(config-if)#  ip nhrp network-id 100
SP1(config-if)#  ip nhrp holdtime 300
SP1(config-if)#  ip nhrp nhs 10.100.0.1 nbma 100.64.0.2 multicast
SP1(config-if)#  tunnel source Ethernet0/1
SP1(config-if)#  tunnel destination 100.64.0.2

HUB# show dmvpn
Interface: Tunnel0, IPv4 NHRP Details
Type:Hub, NHRP Peers:3,
 # Ent  Peer NBMA Addr Peer Tunnel Add State  UpDn Tm Attrb
 ----- --------------- --------------- ----- -------- -----
     1 100.64.1.2          10.100.0.11    UP 00:01:12     D
     1 100.64.2.2          10.100.0.12    UP 00:01:05     D
     1 100.64.3.2          10.100.0.13    UP 00:00:58     D
```

Chaque agence envoie une **demande d'enregistrement** NHRP au hub : « l'adresse de tunnel `10.100.0.11` est joignable à l'adresse publique `100.64.1.2` ». Le hub construit ainsi sa table (`D` : dynamique) sans connaître les agences à l'avance.

### Tâche 2

```
router eigrp 100
 network 10.100.0.0 0.0.0.255
 network 192.168.X.0
```

Sur chaque routeur. SP1 voit le LAN du hub, mais **pas** celui de SP2 : le hub apprend `192.168.2.0/24` par Tunnel0, et le *split horizon* lui interdit de le réannoncer par la même interface. Correction :

```
HUB(config)# interface Tunnel0
HUB(config-if)#  no ip split-horizon eigrp 100
```

Sur un réseau multipoint, « même interface » ne veut pas dire « même voisin ».

### Tâche 3

```
SP1# traceroute 192.168.2.1 source Loopback1
  1 10.100.0.1
  2 10.100.0.12
```

Tout passe par le hub : en phase 1, les agences ont un tunnel GRE **point à point** vers le hub. Elles n'ont aucun moyen d'encapsuler un paquet vers une autre agence, et le hub annonce les routes avec lui-même comme prochain saut.

## Partie 2 : phase 2

### Tâche 4

Sur les agences :

```
SP1(config)# interface Tunnel0
SP1(config-if)#  no tunnel destination 100.64.0.2
SP1(config-if)#  tunnel mode gre multipoint
```

Sur le hub, il faut que SP1 reçoive le LAN de SP2 avec **SP2** comme prochain saut :

```
HUB(config-if)#  no ip next-hop-self eigrp 100
```

(*split horizon* toujours désactivé).

```
SP1# show ip route 192.168.2.0
  Known via "eigrp 100", distance 90, metric 28288000
  * 10.100.0.12, from 10.100.0.1, via Tunnel0
```

### Tâche 5

```
SP1# traceroute 192.168.2.1 source Loopback1
  1 10.100.0.1
  2 10.100.0.12
SP1# traceroute 192.168.2.1 source Loopback1
  1 10.100.0.12

SP1# show dmvpn
 # Ent  Peer NBMA Addr Peer Tunnel Add State  UpDn Tm Attrb
     1 100.64.0.2           10.100.0.1    UP 00:12:41     S
     1 100.64.2.2          10.100.0.12    UP 00:00:07     D
```

Pour envoyer vers `10.100.0.12`, SP1 doit connaître l'adresse publique de SP2 : il envoie une **demande de résolution** NHRP au hub (pendant ce temps, les premiers paquets passent par le hub). Une fois la réponse obtenue, il encapsule directement vers `100.64.2.2` : un tunnel dynamique entre agences. L'entrée expire au bout de 300 s sans trafic.

### Tâche 6

En phase 2, les agences ont besoin de la route **exacte** vers chaque LAN distant, avec le **vrai** prochain saut (l'autre agence) : c'est ce qui déclenche la résolution NHRP. Un résumé annoncé par le hub aurait le hub comme prochain saut, et tout le trafic repasserait par lui. Chaque agence doit donc connaître tous les préfixes de toutes les agences : la phase 2 passe mal à l'échelle, et les tables grossissent.

## Partie 3 : phase 3

### Tâche 7

```
HUB(config)# interface Tunnel0
HUB(config-if)#  ip next-hop-self eigrp 100
HUB(config-if)#  ip split-horizon eigrp 100
HUB(config-if)#  ip nhrp redirect
HUB(config-if)#  ip summary-address eigrp 100 192.168.0.0 255.255.252.0

SPx(config)# interface Tunnel0
SPx(config-if)#  ip nhrp shortcut
```

Avec le *split horizon* rétabli, le hub n'annonce plus les routes individuelles des agences par Tunnel0 : seulement le résumé.

### Tâche 8

```
SP1# show ip route eigrp
D     192.168.0.0/22 [90/27008000] via 10.100.0.1, Tunnel0
SP1# traceroute 192.168.2.1 source Loopback1
  1 10.100.0.1
  2 10.100.0.12
SP1# traceroute 192.168.2.1 source Loopback1
  1 10.100.0.12
SP1# show ip route nhrp
H     192.168.2.0/24 [250/255] via 10.100.0.12, 00:00:12, Tunnel0
```

1. SP1 envoie le premier paquet au hub (route résumée).
2. Le hub le transmet à SP2, et remarque qu'il ressort par l'interface par laquelle il est entré : il envoie à SP1 une **redirection** NHRP (« il existe un meilleur chemin »).
3. SP1 envoie une demande de résolution **pour la destination** (`192.168.2.1`), relayée par le hub jusqu'à SP2.
4. SP2 répond **directement** à SP1 avec son adresse publique et son préfixe (`192.168.2.0/24`).
5. SP1 installe une route NHRP (`H`, distance 250) plus précise que le résumé : les paquets suivants partent directement.

Le hub ne fait que relayer la signalisation : il n'a pas besoin de connaître les besoins de chaque agence à l'avance, et les agences n'ont besoin que d'un résumé.

## Partie 4 : IPsec

### Tâche 9

```
crypto ikev2 keyring DMVPN-KR
 peer TOUS
  address 0.0.0.0 0.0.0.0
  pre-shared-key Dmvpn!Lab2026
crypto ikev2 profile DMVPN-PROF
 match identity remote address 0.0.0.0
 authentication remote pre-share
 authentication local pre-share
 keyring local DMVPN-KR
crypto ipsec transform-set TS-DMVPN esp-aes 256 esp-sha256-hmac
 mode transport
crypto ipsec profile DMVPN
 set transform-set TS-DMVPN
 set ikev2-profile DMVPN-PROF
interface Tunnel0
 tunnel protection ipsec profile DMVPN
```

- **Mode transport** : GRE ajoute déjà un en-tête IP externe (adresses publiques) ; IPsec n'a qu'à protéger le contenu GRE. Le mode tunnel ajouterait un troisième en-tête IP, inutile (20 octets de plus).
- **Clé pour toute adresse** (`0.0.0.0 0.0.0.0`) : les tunnels entre agences se créent à la demande, entre des adresses publiques qu'on ne connaît pas à l'avance. En production, on préfère des **certificats** (une PKI) : une clé partagée unique, si elle fuit, compromet tout le réseau.

```
SP1# show crypto ikev2 sa
 Tunnel-id Local                 Remote                fvrf/ivrf            Status
1          100.64.1.2/500        100.64.0.2/500        none/none            READY
2          100.64.1.2/500        100.64.3.2/500        none/none            READY
```

La SA vers SP3 apparaît après un échange SP1–SP3, et disparaît quand l'entrée NHRP expire.

### Tâche 10

| | Phase 1 | Phase 2 | Phase 3 |
|---|---|---|---|
| Tunnel des agences | GRE point à point | mGRE | mGRE |
| Trafic entre agences | Par le hub | Direct (résolution NHRP) | Direct (redirection, puis raccourci) |
| Routes reçues par les agences | Résumé possible, prochain saut = hub | Toutes, avec le vrai prochain saut | Résumé, prochain saut = hub |
| Passage à l'échelle | Bon, mais hub très chargé | Médiocre (tables complètes) | Bon |
| Hiérarchie de hubs | Oui | Difficile | Oui |

La phase 3 combine le meilleur des deux : des tables de routage réduites (résumés) **et** des tunnels directs entre agences, créés seulement quand il y a du trafic. C'est aussi la base des architectures à plusieurs niveaux de hubs, et elle est indépendante du protocole de routage.

## Réponses aux questions d'entretien

1. **mGRE** : une seule interface tunnel GRE capable d'encapsuler vers plusieurs destinations. **NHRP** : le protocole qui fait correspondre une adresse de tunnel à une adresse publique (NBMA), comme ARP pour un réseau multipoint.
2. Voir le tableau de la tâche 10.
3. Parce que le hub reçoit les routes des agences et doit les réannoncer par la même interface tunnel.
4. Le premier paquet passe par le hub, qui envoie une redirection ; l'agence demande la résolution de la destination, l'autre agence répond directement, et une route NHRP plus précise que le résumé est installée ; IKE monte ensuite les SA entre les deux agences.
5. Parce que GRE fournit déjà l'en-tête externe : le mode transport économise un en-tête IP.
6. Les agences perdent leurs routes (sauf les tunnels directs déjà établis, jusqu'à leur expiration) et ne peuvent plus créer de nouveaux tunnels. D'où les architectures à deux hubs.
