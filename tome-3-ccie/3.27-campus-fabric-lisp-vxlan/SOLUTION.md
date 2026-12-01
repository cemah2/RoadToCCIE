# Solution · Lab 3.27 · Campus fabric LISP/VXLAN sur Catalyst 9000v (SD-Access à la main)

> Sorties abrégées, données à titre indicatif. La syntaxe LISP d'IOS-XE évolue d'une version à l'autre ; elle suit ici celle qu'emploie Catalyst Center sur IOS-XE 17.x.

## Partie 1 : l'underlay

### Tâche 1

```
router isis
 net 49.0001.0102.5000.0002.00
 is-type level-2-only
 metric-style wide
 passive-interface Loopback0
interface GigabitEthernet1/0/1
 no switchport
 ip address 10.250.1.1 255.255.255.254
 ip router isis
 isis network point-to-point
```

L'*underlay* ne sert qu'à relier les RLOC (loopbacks) entre eux : tout y est routé, sans VLAN étendu ni *spanning-tree* entre commutateurs. VXLAN ajoute 50 octets (Ethernet interne, VXLAN, UDP, IP) : avec une MTU de 9100, les trames de 1500 octets des postes passent sans fragmentation. IS-IS est le choix de Catalyst Center : un protocole d'état de liens, indépendant d'IP, sans zones à concevoir.

## Partie 2 : le plan de contrôle

### Tâche 2

```
router lisp
 service ipv4
  map-server
  map-resolver
 site CAMPUS
  authentication-key Lisp!NC2026
  eid-record instance-id 4099 10.60.0.0/16 accept-more-specifics

BCP1# show lisp site
LISP Site Registration Information
Site Name      Last      Up     Who Last             Inst     EID Prefix
               Register         Registered           ID
CAMPUS         never     no     --                   4099     10.60.0.0/16
```

Le *map-server* reçoit les enregistrements des *edges* (« cet EID est derrière tel RLOC ») ; le *map-resolver* répond aux demandes (« où est tel EID ? »). Le site n'accepte que les EID prévus, avec la clé : un commutateur inconnu ne peut pas détourner une adresse.

## Partie 3 : les edges

### Tâche 3

Configuration complète : [EDGE1](configs/solution/EDGE1.cfg). Les points clés :

```
router lisp
 locator-set RLOC
  IPv4-interface Loopback0 priority 10 weight 10
 service ipv4
  encapsulation vxlan
  itr map-resolver 10.250.0.1
  etr map-server 10.250.0.1 key Lisp!NC2026
  etr map-server 10.250.0.1 proxy-reply
  etr
  itr
 instance-id 4099
  dynamic-eid UTILISATEURS-IPV4
   database-mapping 10.60.10.0/24 locator-set RLOC
  service ipv4
   eid-table vrf CAMPUS
   map-cache 0.0.0.0/0 map-request
interface Vlan10
 mac-address 0000.0c9f.f010
 vrf forwarding CAMPUS
 ip address 10.60.10.1 255.255.255.0
 ip local-proxy-arp
 lisp mobility UTILISATEURS-IPV4
```

Même adresse et même MAC de passerelle sur tous les *edges* : un poste qui change d'étage garde son cache ARP valide, sans rien réapprendre. `proxy-reply` demande au *map-server* de répondre à la place des *edges* (réponses plus rapides, moins de charge sur les commutateurs d'accès).

### Tâche 4

```
BCP1# show lisp site detail
Site name: CAMPUS
  EID-prefix: 10.60.10.11/32 instance-id 4099
    First registered:     00:00:41
    Origin:               Dynamic, more specific of 10.60.0.0/16
    ETR 10.250.0.2:4342, last registered 00:00:41, proxy-reply, map-notify
      Locator      Local  State      Pri/Wgt  Scope
      10.250.0.2   yes    up          10/10   IPv4 none

EDGE1# show lisp instance-id 4099 dynamic-eid
Dynamic-EID UTILISATEURS-IPV4
  Database-mapping EID-prefix: 10.60.10.0/24, locator-set RLOC
  Registering more-specific dynamic-EIDs
  Map-Server(s): 10.250.0.1  (proxy-replying)
  Number of roaming dynamic-EIDs discovered: 1
  Last dynamic-EID discovered: 10.60.10.11, 00:00:41 ago
```

L'*edge* découvre l'hôte (premier paquet, ARP ou DHCP), crée un EID `/32` et l'enregistre auprès du *map-server*. Aucune route n'est diffusée : seul le plan de contrôle sait où est chaque hôte.

### Tâche 5

```
EDGE1# show lisp instance-id 4099 ipv4 map-cache
LISP IPv4 Mapping Cache for LISP 0 EID-table vrf CAMPUS (IID 4099), 2 entries
0.0.0.0/0, uptime: 00:12:04, expires: never, via static-send-map-request
  Negative cache entry, action: send-map-request
10.60.10.12/32, uptime: 00:00:05, expires: 23:59:54, via map-reply, complete
  Locator     Uptime    State  Pri/Wgt     Encap-IID
  10.250.0.3  00:00:05  up      10/10        -
```

Le premier paquet déclenche une demande (*map-request*) et peut être perdu ; les suivants sont encapsulés vers `10.250.0.3`. Sans VLAN étendu, la requête ARP de PC-A1 pour `10.60.10.12` n'atteindrait jamais PC-A2 : `ip local-proxy-arp` fait répondre la passerelle locale avec sa propre MAC (celle de l'*anycast*), puis l'*edge* **route** le paquet, même s'il reste dans le même sous-réseau (`ip route-cache same-interface`).

### Tâche 6

En-tête externe IP `10.250.0.2` → `10.250.0.3`, UDP vers le port **4789** (VXLAN), VNI **4099** : le numéro d'instance LISP devient l'identifiant VXLAN. Le paquet du poste (`10.60.20.21` → `10.60.20.22`) est intact à l'intérieur. Catalyst Center utilise en plus le champ « groupe » de l'en-tête VXLAN (VXLAN-GPO) pour transporter l'étiquette SGT.

## Partie 4 : la bordure

### Tâche 7

```
! BCP1
router lisp
 service ipv4
  proxy-etr
  proxy-itr 10.250.0.1
 instance-id 4099
  service ipv4
   eid-table vrf CAMPUS
   map-cache 10.60.0.0/16 map-request
   route-export site-registrations
   distance site-registrations 250
router bgp 65060
 address-family ipv4 vrf CAMPUS
  aggregate-address 10.60.0.0 255.255.0.0 summary-only
  redistribute lisp metric 10
  neighbor 10.250.9.2 remote-as 65100
  neighbor 10.250.9.2 route-map RM-VERS-FUSION out
! EDGE1 et EDGE2
router lisp
 service ipv4
  use-petr 10.250.0.1
```

Dans la fabric, une destination inconnue du plan de contrôle (Internet) reçoit une réponse négative : l'*edge* encapsule alors vers son **PETR**, la bordure, qui décapsule et route dans la VRF `CAMPUS` (route par défaut de FUSION). Dans l'autre sens, la bordure est **PITR** : elle cherche dans LISP l'*edge* de destination (`map-cache 10.60.0.0/16 map-request`). Les enregistrements exportés dans la table permettent d'annoncer la fabric en BGP ; l'agrégat évite d'envoyer chaque hôte `/32` au reste du réseau.

```
FUSION# show ip bgp
     Network          Next Hop            Metric LocPrf Weight Path
 *>  10.60.0.0/16     10.250.9.1                             0 65060 i
 *>  198.51.100.0/24  0.0.0.0                  0         32768 i
```

## Partie 5 : la mobilité

### Tâche 8

Dès que l'hôte `10.60.10.11` se manifeste sur EDGE2, celui-ci l'enregistre ; le *map-server* met à jour le site (RLOC `10.250.0.3`) et envoie un *map-notify* à EDGE1, qui retire l'EID local. EDGE1, s'il reçoit encore un paquet pour `10.60.10.11` (d'un *map-cache* périmé ailleurs), répond par un **SMR** (*Solicit Map-Request*) : l'expéditeur redemande et met à jour son cache. Le poste a « changé d'étage » sans changer d'adresse ni de passerelle.

### Tâche 9

Il manque : la segmentation par groupes (SGT attribués par ISE, politiques SGACL appliquées à la sortie de la fabric), le réseau virtuel de niveau 2 (instance `service ethernet` liée à un VLAN, pour la diffusion et les applications non IP), l'intégration du contrôleur Wi-Fi comme nœud de la fabric, l'authentification des postes (802.1X, profils), et surtout l'automatisation : Catalyst Center écrit ces configurations, les maintient cohérentes et les vérifie. LISP *Pub/Sub* remplace le modèle « demande et réponse » par des abonnements : les bordures et les *edges* reçoivent les mises à jour du plan de contrôle dès qu'elles ont lieu, ce qui accélère la convergence et simplifie la bordure (plus de `route-export` ni de PITR classique).

## Réponses aux questions d'entretien

1. *Edge* (raccorde les hôtes, découvre et enregistre les EID, passerelle *anycast*), *control plane* (MS/MR, base des EID), *border* (sortie vers le reste du réseau, PxTR), plus le contrôleur Wi-Fi et Catalyst Center.
2. LISP sépare l'identité (EID) et la localisation (RLOC) et ne publie que ce qui est demandé ; VXLAN transporte la trame complète et l'identifiant de réseau virtuel (et le groupe).
3. EID : adresse d'un hôte ; RLOC : adresse du nœud de fabric derrière lequel il se trouve ; *map-cache* : correspondances EID-RLOC apprises à la demande.
4. Le nouvel *edge* enregistre l'EID, le *map-server* notifie l'ancien, les caches périmés sont corrigés par SMR.
5. Elle relie la fabric au reste du réseau, en traduisant entre LISP/VXLAN et le routage classique ; un PxTR est un *proxy* d'entrée et de sortie pour les destinations hors fabric.
6. Pour que chaque *edge* soit la passerelle locale de tous les réseaux, et qu'un hôte qui bouge garde la même passerelle.
