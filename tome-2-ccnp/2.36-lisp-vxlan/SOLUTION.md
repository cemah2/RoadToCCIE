# Solution · Lab 2.36 · Virtualisation du réseau : LISP et VXLAN

> Sorties abrégées, données à titre indicatif. La syntaxe LISP d'IOS-XE a évolué entre les versions : en cas de refus, explore la configuration avec `?` sous `router lisp`.

## Partie 1 : LISP

### Tâche 1

```
XTR1# show ip route 10.10.2.10
% Network not in table
```

XTR1 ne connaît que l'*underlay* (`192.168.0.0/16`) et son propre EID. Les EID sont des adresses d'**identité** : elles ne sont annoncées dans aucun protocole de routage. Il faut un moyen de savoir **où** se trouve `10.10.2.0/24` : c'est le rôle de LISP.

### Tâche 2

```
router lisp
 site SITE-A
  authentication-key Lisp!2026
  eid-record 10.10.1.0/24
  exit-site
 site SITE-B
  authentication-key Lisp!2026
  eid-record 10.10.2.0/24
  exit-site
 service ipv4
  map-server
  map-resolver
  exit-service-ipv4
 exit-router-lisp
```

Le Map-Server n'accepte que les enregistrements des EID déclarés pour un site, signés avec sa clé : un routeur ne peut pas revendiquer un préfixe qui ne lui appartient pas.

### Tâche 3

Sur XTR1 (XTR2 avec `10.10.2.0/24` et `RLOC-SITE-B`) :

```
router lisp
 locator-set RLOC-SITE-A
  IPv4-interface Loopback0 priority 1 weight 100
  exit-locator-set
 instance-id 0
  service ipv4
   eid-table default
   database-mapping 10.10.1.0/24 locator-set RLOC-SITE-A
   itr map-resolver 192.168.255.3
   itr
   etr map-server 192.168.255.3 key Lisp!2026
   etr
   exit-service-ipv4
  exit-instance-id
 exit-router-lisp

MSMR# show lisp site
LISP Site Registration Information
Site Name      Last      Up     Who Last             Inst     EID Prefix
               Register         Registered           ID
SITE-A         00:00:21  yes#   192.168.255.1:4342   0        10.10.1.0/24
SITE-B         00:00:18  yes#   192.168.255.2:4342   0        10.10.2.0/24
```

- **ETR** (*Egress Tunnel Router*) : annonce au Map-Server ses EID et ses RLOC (*Map-Register*, toutes les minutes) et décapsule le trafic qui arrive.
- **ITR** (*Ingress Tunnel Router*) : pour une destination inconnue, interroge le Map-Resolver (*Map-Request*), met la réponse en cache et encapsule.
- La priorité et le poids d'un localisateur servent quand un site a plusieurs RLOC : la priorité la plus basse est utilisée, le poids répartit la charge entre RLOC de même priorité.

### Tâche 4

```
H1> ping 10.10.2.10
10.10.2.10 icmp_seq=1 timeout
84 bytes from 10.10.2.10 icmp_seq=2 ttl=62 time=3.412 ms
...

XTR1# show lisp instance-id 0 ipv4 map-cache
LISP IPv4 Mapping Cache for EID-table default (IID 0), 2 entries

0.0.0.0/0, uptime: 00:12:44, expires: never, via static-send-map-request
  Negative cache entry, action: send-map-request
10.10.2.0/24, uptime: 00:00:09, expires: 23:59:50, via map-reply, complete
  Locator        Uptime    State  Pri/Wgt     Encap-IID
  192.168.255.2  00:00:09  up       1/100       -
```

Le premier paquet sert de déclencheur : l'ITR envoie un *Map-Request* au Map-Resolver, qui le transmet à l'ETR du site B, et c'est l'ETR qui répond (*Map-Reply*). Pendant ce temps, le paquet est perdu. La réponse est gardée en cache 24 h. La table de routage de XTR1 **n'a pas changé** : la décision d'encapsuler vient du *map-cache* (l'entrée `0.0.0.0/0` négative signifie : « tout ce qui n'a pas de route, demande au Map-Resolver »).

### Tâche 5

```
Ethernet II, Src: XTR1, Dst: CORE
Internet Protocol, Src: 192.168.255.1, Dst: 192.168.255.2        (RLOC)
User Datagram Protocol, Src Port: 61234, Dst Port: 4341
Locator/ID Separation Protocol (Data)
Internet Protocol, Src: 10.10.1.10, Dst: 10.10.2.10               (EID)
Internet Control Message Protocol, Type 8 (Echo request)
```

Les données LISP sont dans UDP **4341**, les messages de contrôle dans UDP **4342**. Le paquet d'origine est intact à l'intérieur ; l'en-tête externe porte les RLOC.

### Tâche 6

- **Mobilité** : une machine garde son adresse (EID) quand elle change de site ; seul son RLOC change dans la base, sans toucher au routage.
- **Multiconnexion** : un site à plusieurs RLOC (plusieurs opérateurs) répartit le trafic entrant par priorités et poids, sans annoncer de préfixes plus spécifiques sur Internet.
- **Taille des tables** : le cœur ne transporte que les RLOC ; les EID sont dans une base consultée à la demande.
- Un **PxTR** (*Proxy xTR*) relie le monde LISP aux réseaux qui ne le sont pas : il annonce les EID vers l'extérieur et encapsule le trafic entrant.
- Dans **SD-Access**, LISP est le plan de contrôle : le *control plane node* est un Map-Server/Map-Resolver, les commutateurs d'accès (*edge*) et de bordure sont des xTR, et l'encapsulation de données est VXLAN au lieu de LISP.

## Partie 2 : VXLAN

### Tâche 7

H3 et H4 sont dans le même sous-réseau, mais rien ne les relie en couche 2 : entre eux, il n'y a qu'un réseau routé. Les requêtes ARP de H3 restent sur le port `Gi3` de XTR1, qui n'est relié à rien.

### Tâche 8

```
interface GigabitEthernet3
 no ip address
 service instance 100 ethernet
  encapsulation untagged
!
bridge-domain 100
 member vni 10100
 member GigabitEthernet3 service-instance 100
!
interface nve1
 no ip address
 source-interface Loopback0
 member vni 10100
  ingress-replication 192.168.255.2
 no shutdown

XTR1# show nve peers
Interface  VNI      Type Peer-IP          RMAC/Num_RTs   eVNI     state flags UP time
nve1       10100    L2CP 192.168.255.2    N/A            10100      UP   N/A  00:01:12

XTR1# show nve vni
Interface  VNI        Multicast-group VNI state  Mode  BD    cfg vrf
nve1       10100      N/A             Up         L2CP  100   CLI N/A
```

### Tâche 9

```
H3> ping 10.20.0.4
84 bytes from 10.20.0.4 icmp_seq=1 ttl=64 time=4.118 ms

XTR1# show bridge-domain 100
Bridge-domain 100 (2 ports in all)
State: UP                    Mac learning: Enabled
    GigabitEthernet3 service instance 100
    vni 10100
   AED MAC address    Policy  Tag       Age  Pseudoport
   0   0050.7966.6804 forward dynamic   297  nve1.VNI10100, VxLAN src: 192.168.255.2 dst: 192.168.255.1
   0   0050.7966.6803 forward dynamic   297  GigabitEthernet3.EFP100
```

C'est le ***flood and learn*** : la requête ARP de H3 (diffusion) est recopiée vers chaque VTEP de la liste de réplication ; XTR2 apprend la MAC de H3 « derrière `192.168.255.1` », la diffuse sur son `Gi3` ; la réponse de H4 revient en unicast, et XTR1 apprend la MAC de H4 derrière `192.168.255.2`. Exactement comme un switch, mais avec des tunnels comme ports.

```
Internet Protocol, Src: 192.168.255.1, Dst: 192.168.255.2
User Datagram Protocol, Src Port: 52114, Dst Port: 4789
Virtual eXtensible Local Area Network
    Flags: 0x0800, VXLAN Network Identifier (VNI)
    VXLAN Network Identifier (VNI): 10100
Ethernet II, Src: 00:50:79:66:68:03, Dst: 00:50:79:66:68:04
Internet Protocol, Src: 10.20.0.3, Dst: 10.20.0.4
```

### Tâche 10

```
H3> ping 10.20.0.4 -l 1472
10.20.0.4 icmp_seq=1 timeout
H3> ping 10.20.0.4 -l 1400
84 bytes from 10.20.0.4 icmp_seq=1 ttl=64 time=3.801 ms
```

Une trame de 1 514 octets (1 500 d'IP) devient, encapsulée, un paquet de 1 550 octets (en-têtes IP 20, UDP 8, VXLAN 8, plus l'Ethernet d'origine 14). Avec une MTU de 1 500 sur l'*underlay*, il ne passe pas : selon les plateformes, il est fragmenté ou détruit. La règle : **MTU de l'*underlay* ≥ MTU des clients + 50** (en pratique, 9 000 ou plus dans les centres de données).

### Tâche 11

- **Flood and learn** : chaque diffusion, chaque destination inconnue est recopiée vers tous les VTEP, et chaque VTEP apprend les adresses MAC en regardant le trafic, comme un switch. Avec des centaines de VTEP et des milliers de machines, la diffusion et l'apprentissage par le trafic ne passent pas à l'échelle, et la convergence après un déplacement est lente.
- **BGP EVPN** sert de **plan de contrôle** : les VTEP s'annoncent les adresses MAC et IP de leurs machines (routes de type 2), et la liste des VTEP par VNI (routes de type 3). Plus besoin d'apprendre par inondation ; ARP peut même être traité localement (*ARP suppression*).
- Un VNI fait **24 bits** : environ 16 millions de segments, contre 4 094 VLAN.
- **VXLAN-GPO** (*Group Policy Option*) ajoute à l'en-tête VXLAN l'identifiant du groupe de la source (la SGT) : c'est ainsi que SD-Access applique la politique TrustSec de bout en bout.

## Réponses aux questions d'entretien

1. EID : l'identité d'une machine (son adresse dans le site). RLOC : l'adresse du routeur derrière lequel elle se trouve, routable dans l'*underlay*.
2. L'ITR encapsule vers le RLOC de la destination ; l'ETR décapsule et enregistre ses EID ; le Map-Server reçoit les enregistrements ; le Map-Resolver reçoit les demandes des ITR.
3. LISP : 4341 (données) et 4342 (contrôle). VXLAN : 4789.
4. VNI : l'identifiant d'un segment VXLAN (24 bits). VTEP : l'équipement qui encapsule et décapsule (point d'extrémité du tunnel).
5. 50 octets (54 si l'*underlay* est étiqueté 802.1Q). Augmenter la MTU de l'*underlay* sur tout le chemin.
6. *Flood and learn* : apprentissage des adresses par inondation et observation du trafic. EVPN : plan de contrôle BGP qui distribue les adresses, ce qui supprime l'inondation inutile et accélère la convergence.
