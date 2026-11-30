# Solution · Lab 2.26 · Observer le trafic : SPAN, RSPAN, ERSPAN, Flexible NetFlow et debug conditionnel

> Sorties abrégées, données à titre indicatif.

## Partie 1 : SPAN local

### Tâche 1

```
$ sudo tcpdump -ni ens3
ARP, Request who-has 10.1.10.254 tell 10.1.10.12, length 46
```

Presque rien : au mieux les ARP et autres trames diffusées dans le VLAN 10. Le switch envoie chaque trame unicast seulement vers le port de son destinataire ; le trafic de PC2 vers sa passerelle ne passe jamais par le port de LNX1.

### Tâche 2

```
SW2(config)# monitor session 1 source interface Ethernet0/1 both
SW2(config)# monitor session 1 destination interface Ethernet0/3

SW2# show monitor session 1
Session 1
---------
Type                     : Local Session
Source Ports             :
    Both                 : Et0/1
Destination Ports        : Et0/3
    Encapsulation        : Native
          Ingress        : Disabled

$ sudo tcpdump -ni ens3 icmp
IP 10.1.10.12 > 8.8.8.8: ICMP echo request, id 41730, seq 1, length 64
IP 8.8.8.8 > 10.1.10.12: ICMP echo reply, id 41730, seq 1, length 64
```

Le port de destination ne fait plus partie du VLAN : il ne transmet plus que les copies, n'apprend plus d'adresse MAC et ignore ce qu'il reçoit (sauf avec l'option `ingress`). C'est pour cela que LNX1 a une autre interface pour communiquer.

### Tâche 3

- **Pertes** : copier les deux sens d'un port à 1 Gbit/s peut produire jusqu'à 2 Gbit/s vers un port de destination à 1 Gbit/s. La copie a la priorité la plus basse : l'excédent est détruit, sans conséquence pour le trafic réel, mais l'analyse est incomplète.
- **Doublons** : un paquet de PC1 vers PC2 copié sur les deux ports (entrée de l'un, sortie de l'autre) arrive deux fois. Il vaut mieux copier un seul sens par port, ou le VLAN entier (`source vlan`).

## Partie 2 : RSPAN

### Tâche 4

Sur les deux switchs :

```
vlan 999
 name RSPAN
 remote-span
interface Ethernet0/2
 switchport trunk allowed vlan 10,999
```

Sur SW1 :

```
monitor session 1 source interface Ethernet0/1 both
monitor session 1 destination remote vlan 999
```

Sur SW2 :

```
no monitor session 1
monitor session 2 source remote vlan 999
monitor session 2 destination interface Ethernet0/3
```

```
SW1# show monitor session 1
Session 1
---------
Type                     : Remote Source Session
Source Ports             :
    Both                 : Et0/1
Dest RSPAN VLAN          : 999

$ sudo tcpdump -ni ens3 icmp
IP 10.1.10.11 > 8.8.8.8: ICMP echo request, id 18522, seq 1, length 64
IP 8.8.8.8 > 10.1.10.11: ICMP echo reply, id 18522, seq 1, length 64
```

### Tâche 5

`remote-span` désactive l'apprentissage des adresses MAC dans ce VLAN : les copies, qui portent les adresses MAC d'autres équipements, sont inondées le long du VLAN jusqu'à la session de destination, sans perturber les tables MAC. Un port d'utilisateur dans ce VLAN recevrait toutes les copies (fuite d'informations) et pourrait y injecter du trafic. RSPAN reste un VLAN : il ne traverse **pas** de routeur. Pour cela, il faut ERSPAN.

## Partie 3 : ERSPAN

### Tâche 6

```
monitor session 1 type erspan-source
 description Copie du lien Internet vers LNX1
 source interface Gi2 both
 destination
  erspan-id 10
  ip address 10.0.100.20
  origin ip address 10.0.100.254
 no shutdown

R1# show monitor session 1
Session 1
---------
Type                   : ERSPAN Source Session
Status                 : Admin Enabled
Source Ports           :
    Both               : Gi2
Destination IP Address : 10.0.100.20
Origin IP Address      : 10.0.100.254
ERSPAN ID              : 10

$ sudo tcpdump -ni ens5 proto gre
IP 10.0.100.254 > 10.0.100.20: GREv0, seq 7, length 110: ERSPAN II, session 10:
    IP 10.1.10.11 > 8.8.8.8: ICMP echo request, id 18530, seq 1, length 64
IP 10.0.100.254 > 10.0.100.20: GREv0, seq 8, length 110: ERSPAN II, session 10:
    IP 8.8.8.8 > 10.1.10.11: ICMP echo reply, id 18530, seq 1, length 64
```

Chaque paquet capturé contient : un en-tête IP (de `10.0.100.254` vers `10.0.100.20`), un en-tête GRE (protocole `0x88BE`, avec un numéro de séquence), un en-tête ERSPAN (version, identifiant de session 10, VLAN, port), puis la **trame Ethernet d'origine complète**. Wireshark et `tshark` décodent tout l'empilement.

Sans interface GRE configurée, Linux peut renvoyer des ICMP *protocol unreachable* à R1 : c'est sans conséquence (on peut les bloquer avec `iptables`).

### Tâche 7

- **Surcoût** : environ 50 octets par paquet (IP externe 20, GRE 8, ERSPAN 8, plus l'en-tête Ethernet de la trame copiée). Une trame de 1 500 octets ne tient plus dans un MTU de 1 500 : selon les plateformes, la copie est fragmentée ou tronquée.
- **Risques** : la copie **double** le trafic de l'interface source sur le chemin vers l'analyseur, et peut saturer un lien WAN. Elle circule en clair : à ne pas faire passer par un réseau non maîtrisé.
- **Limiter** : copier un seul sens, filtrer avec une ACL (`filter access-group` dans la session), choisir des VLAN plutôt qu'une interface entière, ou tronquer les paquets (selon les plateformes).

## Partie 4 : Flexible NetFlow

### Tâche 8

```
flow record NETCORP-ENREG
 match ipv4 tos
 match ipv4 protocol
 match ipv4 source address
 match ipv4 destination address
 match transport source-port
 match transport destination-port
 match interface input
 collect interface output
 collect counter bytes long
 collect counter packets long
 collect timestamp absolute first
 collect timestamp absolute last
!
flow exporter EXPORT-LNX1
 destination 10.0.100.20
 source GigabitEthernet3
 transport udp 2055
 export-protocol netflow-v9
 template data timeout 60
!
flow monitor NETCORP-MONITEUR
 exporter EXPORT-LNX1
 cache timeout active 60
 cache timeout inactive 15
 record NETCORP-ENREG
!
interface GigabitEthernet1.10
 ip flow monitor NETCORP-MONITEUR input
interface GigabitEthernet2
 ip flow monitor NETCORP-MONITEUR input
```

### Tâche 9

```
R1# show flow monitor NETCORP-MONITEUR cache format table
  Cache type:                               Normal (Platform cache)
  Current entries:                                   8

IPV4 SRC ADDR  IPV4 DST ADDR  TRNS SRC PORT  TRNS DST PORT  INTF INPUT  IP TOS  IP PROT  intf output  bytes long  pkts long
=============  =============  =============  =============  ==========  ======  =======  ===========  ==========  =========
10.1.10.11     8.8.8.8                    0           2048  Gi1.10      0x00          1  Gi2                 420          5
8.8.8.8        10.1.10.11                 0              0  Gi2         0x00          1  Gi1.10              420          5
10.1.10.11     8.8.8.8                43211             80  Gi1.10      0x00          6  Gi2                 270          5
8.8.8.8        10.1.10.11                80          43211  Gi2         0x00          6  Gi1.10              200          5
10.1.10.12     8.8.8.8                29034           5000  Gi1.10      0x00         17  Gi2                 420          5
8.8.8.8        10.1.10.12                 0            771  Gi2         0x00          1  Gi1.10              560          5
```

- Pour ICMP, il n'y a pas de port : NetFlow range le **type × 256 + code** dans le champ du port de destination. 2048 = 8 × 256 (*echo request*), 0 (*echo reply*), 771 = 3 × 256 + 3 (*port unreachable*, la réponse d'ISP au flux UDP).
- Un flux est **unidirectionnel** : chaque conversation donne deux flux. En surveillant toutes les interfaces en entrée, chaque paquet est compté **une fois** ; en entrée et en sortie, il le serait deux fois. L'interface de sortie est collectée pour savoir où il est parti.

### Tâche 10

```
R1# show flow exporter EXPORT-LNX1 statistics
Flow Exporter EXPORT-LNX1:
  Packet send statistics (last cleared 00:06:12 ago):
    Successfully sent:         14                    (1876 bytes)
  Client send statistics:
    Client: Flow Monitor NETCORP-MONITEUR
      Records added:           16
        - sent:                16
```

```
$ sudo tshark -i ens5 -f "udp port 2055" -d udp.port==2055,cflow -V
Cisco NetFlow/IPFIX
    Version: 9
    Count: 4
    FlowSet 1 [id=256] (4 flows)
        Flow 1
            IP ToS: 0x00
            Protocol: ICMP (1)
            SrcAddr: 10.1.10.11
            DstAddr: 8.8.8.8
            ...
            Octets: 420
            Packets: 5
```

En v9, les données sont décrites par un ***template*** envoyé à part (ici toutes les 60 s). Tant que le collecteur ne l'a pas reçu, il ne sait pas comment découper les enregistrements : `tshark` affiche *Data (no template found)*. C'est ce qui rend v9 et IPFIX extensibles : un nouveau champ ne demande qu'un nouveau *template*.

### Tâche 11

```
$ nfdump -R ~/netflow -s ip/bytes -n 5
Top 5 IP Addr ordered by bytes:
Date first seen          Duration Proto     IP Addr   Flows(%)  Packets(%)     Bytes(%)
2026-11-30 10:42:11.120   300.411 any       8.8.8.8   18(50.0)   420(50.0)   38640(50.0)
2026-11-30 10:42:11.120   300.411 any    10.1.10.11   12(33.3)   280(33.3)   25480(33.0)
2026-11-30 10:43:02.554   249.977 any    10.1.10.12    6(16.7)   140(16.7)   13160(17.0)

R1# show flow monitor NETCORP-MONITEUR cache sort highest counter bytes long top 5
```

(Avec `nfdump` 1.7, la syntaxe devient `nfcapd -D -w ~/netflow -p 2055`.)

## Partie 5 : le ticket et le debug conditionnel

### Tâche 12

```
R1(config)# access-list 101 permit udp host 10.1.10.11 any eq domain
R1# debug ip packet 101 detail
IP packet debugging is on (detailed) for access list 101
PC1> ping www.exemple.net
R1#
R1# undebug all
```

**Rien.** Sur IOS-XE, le trafic en transit est commuté dans le plan de données (QFP) ; `debug ip packet` ne voit que les paquets traités par le processeur de contrôle (ceux destinés au routeur ou émis par lui, ou remontés pour une raison particulière). L'ACL protège le routeur d'un flot de messages, mais ne rend pas le debug utile ici.

### Tâche 13

```
R1# debug platform condition ipv4 10.1.10.11/32 both
R1# debug platform packet-trace packet 16
R1# debug platform condition start
PC1> ping www.exemple.net
R1# debug platform condition stop

R1# show platform packet-trace summary
Pkt   Input             Output            State  Reason
0     Gi1.10            Gi2               DROP   8   (Ipv4Acl)
1     Gi1.10            Gi2               DROP   8   (Ipv4Acl)

R1# show platform packet-trace packet 0
Packet: 0           CBUG ID: 0
Summary
  Input     : GigabitEthernet1.10
  Output    : GigabitEthernet2
  State     : DROP 8   (Ipv4Acl)
Path Trace
  Feature: IPV4(Input)
    Source      : 10.1.10.11
    Destination : 8.8.8.8
    Protocol    : 17 (UDP)
      DstPort   : 53
  Feature: IPV4_OUTPUT_ACL
    Output      : GigabitEthernet2
```

Les requêtes DNS sont détruites par l'ACL **de sortie** de `GigabitEthernet2` : l'ancienne ACL `ACL-SORTIE` interdit UDP 53 vers `8.8.8.8`.

```
R1(config)# ip access-list extended ACL-SORTIE
R1(config-ext-nacl)#  no deny udp any host 8.8.8.8 eq domain
R1# clear platform condition all

PC1> ping www.exemple.net
www.exemple.net resolved to 8.8.8.8
84 bytes from 8.8.8.8 icmp_seq=1 ttl=254 time=3.112 ms
```

On peut aussi trouver la cause par les compteurs de l'ACL (`show ip access-lists ACL-SORTIE`) ; le *packet trace*, lui, montre l'étape exacte qui détruit le paquet, même quand ce n'est pas une ACL (uRPF, NAT, QoS, routage…).

### Tâche 14

- Envoyer les messages dans le tampon et pas sur la console (`logging buffered 64000 debugging`, `no logging console`), qui peut bloquer le routeur ; en SSH, `terminal monitor`.
- Toujours filtrer : ACL, conditions, voisin ou interface précis.
- Vérifier la charge avant (`show processes cpu sorted`), prévoir l'arrêt (`undebug all`, ou un `reload in` de sécurité), et préférer les commandes `show` quand elles suffisent.
- `debug condition interface <interface>` limite les messages des debugs qui le permettent à ceux qui concernent cette interface (`show debug condition` pour vérifier, `no debug condition all` pour annuler).

## Réponses aux questions d'entretien

1. SPAN : source et destination sur le même switch. RSPAN : à travers des switchs, dans un VLAN dédié. ERSPAN : à travers un réseau routé, dans GRE.
2. NetFlow donne une vue d'ensemble (qui parle à qui, combien, quand) sur de longues durées et à grande échelle. La capture donne le contenu exact des paquets, pour une analyse fine et ponctuelle.
3. Un ensemble de paquets qui partagent les mêmes valeurs pour les champs `match` (la clé du flux). Les champs `collect` sont des informations ajoutées au flux (compteurs, horodatages, interface de sortie), qui n'en créent pas de nouveaux.
4. Pour décrire le format des enregistrements : le collecteur sait les décoder quels que soient les champs choisis, et de nouveaux champs s'ajoutent sans changer de version.
5. Parce qu'il ne voit que les paquets traités par le processeur de contrôle ; le trafic en transit est commuté par CEF ou par le matériel (QFP sur IOS-XE).
6. Avec le *packet trace* (`debug platform condition` et `debug platform packet-trace`), complété par les compteurs de pertes du plan de données (`show platform hardware qfp active statistics drop`).
