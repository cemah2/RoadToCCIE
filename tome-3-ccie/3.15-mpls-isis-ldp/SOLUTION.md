# Solution · Lab 3.15 · Cœur MPLS de TransitNet : IS-IS et LDP entre IOS XR et IOS-XE

> Sorties abrégées, données à titre indicatif ; les étiquettes réelles dépendent de l'ordre de démarrage.

## Partie 1 : IS-IS

### Tâche 1

IOS XR (P1) :

```
router isis TRANSIT
 is-type level-2-only
 net 49.0001.1720.2025.5011.00
 log adjacency changes
 address-family ipv4 unicast
  metric-style wide
 !
 interface Loopback0
  passive
  address-family ipv4 unicast
 !
 interface GigabitEthernet0/0/0/0
  point-to-point
  address-family ipv4 unicast
commit
```

IOS-XE (P2) :

```
router isis TRANSIT
 net 49.0001.1720.2025.5012.00
 is-type level-2-only
 metric-style wide
 log-adjacency-changes
 passive-interface Loopback0
interface Ethernet0/0
 ip router isis TRANSIT
 isis network point-to-point
```

Différence notable : sur IOS XR, tout se configure **sous le processus** (interfaces comprises), et une interface n'annonce ses préfixes que si elle a une `address-family`. Sur IOS-XE, c'est l'interface qui rejoint le processus (`ip router isis`).

```
RP/0/RP0/CPU0:PE1# show isis adjacency
IS-IS TRANSIT Level-2 adjacencies:
System Id      Interface                SNPA           State Hold Changed  NSF IPv4 BFD
P1             Gi0/0/0/0                *PtoP*         Up    27   00:12:04 Yes None None
P2             Gi0/0/0/1                *PtoP*         Up    25   00:11:58 Yes None None

P2# show isis neighbors
Tag TRANSIT:
System Id       Type Interface     IP Address      State Holdtime Circuit Id
PE1             L2   Et0/0         172.20.0.2      UP    28       00
P1              L2   Et0/1         172.20.0.4      UP    29       00
PE2             L2   Et0/2         172.20.0.9      UP    27       00
PE3             L2   Et0/3         172.20.0.11     UP    26       00
```

Les noms d'hôte remplacent les *System-ID* grâce au TLV 137 (*dynamic hostname*), actif par défaut.

### Tâche 2

En *broadcast*, IS-IS élit un DIS et crée un pseudo-nœud : deux LSP de plus pour chaque lien, des CSNP toutes les 10 secondes, et une élection qui peut changer sans préemption douce. Sur un lien qui ne relie que deux routeurs, tout cela est inutile ; le point à point simplifie la base de données et accélère la convergence. Les deux côtés doivent être d'accord, sinon l'adjacence ne monte pas.

### Tâche 3

Le **bit de surcharge** (*overload*, OL) : `set-overload-bit` sous le processus, sur les trois PE (même commande sur XR et XE). Un routeur en surcharge reste joignable (ses préfixes sont toujours utilisés) mais aucun autre routeur ne calcule de chemin **à travers** lui.

Lien P1–P2 coupé : sans le bit, P1 joindrait PE3 par PE1 ou PE2, puis P2 (métrique 30). Avec le bit, ces chemins sont interdits : P1 perd `172.20.255.3/32` et `172.20.255.12/32`. Les PE, eux, joignent toujours tout le monde, et aucun trafic client ne passe par P1 vers PE3 (les PE ont leurs propres liens vers P2) : la perte ne concerne que le trafic **émis** par P1 (supervision, par exemple). Pour un vrai cœur, on doublerait le lien P–P ou on relierait chaque PE aux deux P ; une variante courante ne lève le bit qu'au démarrage (`set-overload-bit on-startup wait-for-bgp`), le temps que BGP converge.

Les métriques larges (*wide*) restent nécessaires pour dépasser 63 par lien et pour les extensions de TE et de Segment Routing.

### Tâche 4

Avec l'authentification des LSP sur P2 seulement : les adjacences restent `Up` (les *hellos* ne sont pas concernés), mais P2 rejette les LSP non authentifiés de ses voisins, et ses voisins rejettent les siens. Sa base de données ne contient bientôt plus que lui-même : routes perdues sans aucune adjacence tombée. Sur IOS-XE, `debug isis update-packets` ou les compteurs d'erreurs d'authentification le montrent.

Configuration finale :

```
! IOS XR
key chain ISIS-TRANSIT
 key 1
  accept-lifetime 00:00:00 january 01 2026 infinite
  key-string clear Isis!Tn2026
  send-lifetime 00:00:00 january 01 2026 infinite
  cryptographic-algorithm HMAC-MD5
router isis TRANSIT
 lsp-password keychain ISIS-TRANSIT level 2
 interface GigabitEthernet0/0/0/0
  hello-password keychain ISIS-TRANSIT

! IOS-XE
key chain ISIS-TRANSIT
 key 1
  key-string Isis!Tn2026
router isis TRANSIT
 authentication mode md5 level-2
 authentication key-chain ISIS-TRANSIT level-2
interface Ethernet0/0
 isis authentication mode md5 level-2
 isis authentication key-chain ISIS-TRANSIT level-2
```

### Tâche 5

```
RP/0/RP0/CPU0:PE1# show isis database detail PE3.00-00
IS-IS TRANSIT (Level-2) Link State Database
LSPID                 LSP Seq Num  LSP Checksum  LSP Holdtime/Rcvd  ATT/P/OL
PE3.00-00             0x00000009   0x6c2e        1103 /1199         0/0/1
  Area Address:   49.0001
  NLPID:          0xcc
  IP Address:     172.20.255.3
  Hostname:       PE3
  Metric: 10         IS-Extended P2.00
  Metric: 10         IP-Extended 172.20.0.10/31
  Metric: 10         IP-Extended 172.20.255.3/32
```

`OL` à 1 : PE3 est en surcharge (tâche 3), il n'accepte pas de transit. `IS-Extended` et `IP-Extended` sont les TLV 22 et 135 des métriques larges.

## Partie 2 : LDP

### Tâche 6

`mpls ldp auto-config` (XR, sous l'`address-family` d'IS-IS) et `mpls ldp autoconfig` (XE, sous `router isis`) activent LDP sur toutes les interfaces IS-IS. *Router-id* : `router-id 172.20.255.1` (XR), `mpls ldp router-id Loopback0 force` (XE).

```
RP/0/RP0/CPU0:PE1# show mpls ldp neighbor brief
Peer               GR  NSR  Up Time     Discovery   Addresses     Labels
                                        ipv4  ipv6  ipv4  ipv6  ipv4   ipv6
-----------------  --  ---  ----------  ----------  ----------  ------------
172.20.255.11:0    N   Y    00:08:41       1     0     4     0     5      0
172.20.255.12:0    N   N    00:08:35       1     0     5     0     5      0
```

Découverte par *hellos* UDP 646 en multicast (`224.0.0.2`), puis session TCP 646 ouverte par le routeur dont l'adresse de transport (sa loopback) est la plus **haute** : P2 vers PE1, par exemple. Les loopbacks doivent donc être joignables par IS-IS avant que LDP monte.

### Tâche 7

```
RP/0/RP0/CPU0:PE1# show mpls forwarding prefix 172.20.255.3/32
Local  Outgoing    Prefix             Outgoing     Next Hop        Bytes
Label  Label       or ID              Interface                    Switched
------ ----------- ------------------ ------------ --------------- --------
24004  19          172.20.255.3/32    Gi0/0/0/1    172.20.0.3      1260

P2# show mpls forwarding-table 172.20.255.3 32
Local      Outgoing   Prefix             Bytes Label   Outgoing   Next Hop
Label      Label      or Tunnel Id       Switched      interface
19         Pop Label  172.20.255.3/32    1260          Et0/3      172.20.0.11
```

PE3 annonce pour sa propre loopback l'étiquette **implicit-null** (3) : le saut précédent retire l'étiquette (PHP) et PE3 n'a qu'une recherche IP à faire. IOS XR alloue à partir de 24000 ; IOS-XE à partir de 16.

### Tâche 8

`allocate for host-routes` (XR) et `mpls ldp label` / `allocate global host-routes` (XE). Sur P2, on passe d'une douzaine d'entrées (loopbacks et liens) à quatre (les loopbacks distantes). Les services (L3VPN, L2VPN) ne pointent que vers les **loopbacks** des PE (le *next-hop* BGP) : les réseaux de liens n'ont jamais besoin de LSP. Moins d'étiquettes, c'est moins de mémoire et de messages LDP.

### Tâche 9

XR : `mpls ldp` / `neighbor` / `password clear Ldp!Tn2026` ; XE : `mpls ldp password fallback Ldp!Tn2026` (mot de passe par défaut pour tous les voisins). Vérification : `show mpls ldp neighbor detail` (XR, `MD5, OK`) et `show mpls ldp neighbor password` (XE). L'option TCP MD5 doit être présente des deux côtés dès l'ouverture de la session : en changeant le mot de passe, on coupe la session.

### Tâche 10

```
P2# show mpls ldp igp sync
    Ethernet0/0:
        LDP configured; LDP-IGP Synchronization enabled.
        Sync status: sync not achieved; peer reachable.
        IGP holddown time: infinite.
        IGP enabled: ISIS TRANSIT
P2# show isis database detail P2.00-00 | include PE1
  Metric: 16777214   IS-Extended PE1.00
```

Tant que LDP n'est pas prêt sur un lien, IS-IS l'annonce avec la métrique maximale : le trafic ne le prend pas. Sans synchronisation, IS-IS converge en une seconde, le trafic passe sur le lien rétabli **sans étiquette** (LDP est plus lent) : tout ce qui dépend d'un LSP de bout en bout (les VPN) est perdu, pendant que l'IP pure fonctionne. La protection de session garde, elle, la session LDP (par une session ciblée, en passant par un autre chemin) pendant la coupure : les étiquettes du voisin sont déjà connues au rétablissement.

## Partie 3 : vérifier les LSP

### Tâche 11

```
RP/0/RP0/CPU0:PE1# traceroute mpls ipv4 172.20.255.3/32
Tracing MPLS Label Switched Path to 172.20.255.3/32, timeout is 2 seconds
  0 172.20.0.2 MRU 1500 [Labels: 19 Exp: 0]
L 1 172.20.0.3 MRU 1500 [Labels: implicit-null Exp: 0] 3 ms
! 2 172.20.0.11 4 ms
```

Saut 0 : PE1 pousse l'étiquette 19 (celle de P2). Saut 1 : P2 commute (`L`) et retire l'étiquette (implicit-null). Saut 2 : PE3 répond (`!`). Un *ping* IP passerait même si le LSP était cassé quelque part (le routage IP suffit) ; `ping mpls` envoie un paquet **étiqueté** qui ne peut arriver que par le LSP (destination en `127.0.0.0/8`, jamais routée). Sur IOS XR, `mpls oam` doit être configuré.

### Tâche 12

Un PE distant aurait une route `172.20.255.0/24` mais plus de `/32` : LDP n'attribue une étiquette qu'à une FEC présente **exactement** dans la table de routage. Plus d'étiquette pour la loopback de chaque PE, donc plus de LSP de bout en bout : le dernier routeur qui connaît le `/32` reçoit des paquets IP au lieu de paquets étiquetés, et tous les VPN tombent. Les loopbacks des PE ne se résument jamais (sauf avec des mécanismes dédiés : *LDP inter-area*, BGP étiqueté, SR).

### Tâche 13

IS-IS tourne directement sur la couche 2 : pas d'attaque IP possible sur le protocole, pas de dépendance à l'adressage. Ses TLV s'étendent facilement (IPv6, TE, SR) sans nouvelle version du protocole. Une seule zone de niveau 2 suffit pour des centaines de routeurs, et l'historique des grands opérateurs et des constructeurs l'a rendu très mature dans ce rôle.

## Réponses aux questions d'entretien

1. L'adresse NSAP du routeur : zone (ici `49.0001`), *System-ID* unique sur 6 octets, et sélecteur `00`.
2. Le niveau 1 est le routage dans une zone ; le niveau 2 relie les zones (le *backbone*). Un routeur L1 sort de sa zone par le routeur L1-2 le plus proche (bit ATT).
3. Il est transporté directement dans des trames de couche 2 (CLNS) : il ne dépend ni d'IP ni de l'adressage.
4. *Penultimate Hop Popping* : l'avant-dernier routeur retire l'étiquette, le PE de sortie n'a qu'une recherche à faire.
5. Pour qu'un lien ne transporte pas de trafic tant que LDP n'y a pas échangé ses étiquettes, sinon trou noir MPLS.
6. `implicit-null` (3) : l'étiquette est retirée par l'avant-dernier saut. `explicit-null` (0) : une étiquette 0 est gardée jusqu'au PE, pour conserver les bits EXP (QoS).
7. Par défaut, la plus haute loopback (ou interface) au démarrage de LDP ; on le force sur la loopback annoncée par l'IGP, pour que l'adresse de transport soit joignable et stable.
