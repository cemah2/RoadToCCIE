# Solution · Lab 2.33 · Segmentation : VRF-Lite, routeur de fusion et pare-feu à zones

> Sorties abrégées, données à titre indicatif.

## Partie 1 : le réseau plat

### Tâche 1

| Test | Avant | Après |
|---|---|---|
| Employé → intranet (web) | ✓ | ✓ |
| Employé → intranet (Telnet) | ✓ (réponse RST : le serveur refuse, mais le paquet est arrivé) | ✗ |
| Employé → Internet | ✓ | ✓ |
| Caméra → employé | ✓ | ✗ |
| Caméra → enregistreur (RTSP) | ✓ | ✓ |
| Caméra → intranet | ✓ | ✗ |
| Caméra → Internet | ✓ | ✗ |
| Invité → Internet | ✓ | ✓ |
| Invité → intranet | ✓ | ✗ |
| Invité → employé | ✓ | ✗ |

Avant : tout passe. Une caméra compromise peut attaquer les postes, et un invité se promener dans l'intranet.

### Tâche 2

- **Macro-segmentation** : séparer de grandes populations (employés, objets connectés, invités) dans des domaines de routage distincts (VRF, ou réseaux virtuels en SD-Access). Entre elles, aucun chemin sans passer par un point de contrôle.
- **Micro-segmentation** : contrôler les échanges **à l'intérieur** d'une population, selon le rôle de chacun (comptabilité, RH, développeurs…), indépendamment de l'adresse IP : c'est TrustSec (SGT) ou, dans le centre de données, les pare-feu distribués.
- Des ACL sur les SVI de DIST deviennent vite illisibles (une ligne par couple de réseaux et de services), sont sans état (problème des retours, lab 2.29), et une seule erreur ouvre tout. Avec des VRF, l'isolement est le comportement **par défaut** ; seules les exceptions sont écrites, à un seul endroit.

## Partie 2 : VRF-Lite et routeur de fusion

### Tâche 3

```
vrf definition EMPLOYES
 address-family ipv4
vrf definition IOT
 address-family ipv4
vrf definition INVITES
 address-family ipv4
!
interface Vlan30
 vrf forwarding IOT
% Interface Vlan30 IPv4 disabled and address(es) removed due to enabling VRF IOT
 ip address 10.1.30.254 255.255.255.0
interface Vlan102
 vrf forwarding IOT
 ip address 172.16.1.5 255.255.255.252
 no shutdown
!
ip route vrf EMPLOYES 0.0.0.0 0.0.0.0 172.16.1.2
ip route vrf IOT 0.0.0.0 0.0.0.0 172.16.1.6
ip route vrf INVITES 0.0.0.0 0.0.0.0 172.16.1.10
no ip route 0.0.0.0 0.0.0.0 172.16.1.2
```

(Idem pour les VLAN 10, 40, 101 et 103.) `vrf forwarding` **efface** l'adresse IP de l'interface : il faut la ressaisir.

```
DIST# show ip route vrf IOT
S*    0.0.0.0/0 [1/0] via 172.16.1.6
C     10.1.30.0/24 is directly connected, Vlan30
C     172.16.1.4/30 is directly connected, Vlan102
```

La VRF `IOT` ne connaît ni `10.1.10.0/24` ni `10.1.40.0/24` : DIST ne peut plus router entre les populations.

### Tâche 4

```
interface GigabitEthernet1.102
 description Transit IOT
 encapsulation dot1Q 102
 ip address 172.16.1.6 255.255.255.252
 ip nat inside
interface GigabitEthernet1.103
 description Transit INVITES
 encapsulation dot1Q 103
 ip address 172.16.1.10 255.255.255.252
 ip nat inside
!
no ip route 10.1.0.0 255.255.0.0 172.16.1.1
ip route 10.1.10.0 255.255.255.0 172.16.1.1
ip route 10.1.30.0 255.255.255.0 172.16.1.5
ip route 10.1.40.0 255.255.255.0 172.16.1.9
```

FUSION est **dans la table globale** et connaît les réseaux de toutes les VRF : c'est là que les domaines de routage, séparés partout ailleurs, se rejoignent (« fusionnent »). C'est donc le seul point de passage entre eux, et l'endroit où placer le contrôle.

### Tâche 5

```
CAM> trace 10.1.10.11
trace to 10.1.10.11, 8 hops max, press Ctrl+C to stop
 1   10.1.30.254   1.012 ms
 2   172.16.1.6    2.114 ms
 3   172.16.1.1    3.007 ms
 4   *10.1.10.11   3.881 ms
```

Le trafic passe **encore**, mais par FUSION : DIST ne route plus entre les VRF, il remonte tout vers FUSION, qui renvoie vers la bonne VRF (un aller-retour sur le trunk, dit « en épingle »). On a gagné un **point de passage unique et obligatoire** ; il manque la politique qui y décide quoi laisser passer.

## Partie 3 : le pare-feu à zones

### Tâche 6

```
zone security Z-EMPLOYES
zone security Z-IOT
zone security Z-INVITES
zone security Z-SERVEURS
zone security Z-INTERNET
!
interface GigabitEthernet1.101
 zone-member security Z-EMPLOYES
interface GigabitEthernet1.102
 zone-member security Z-IOT
interface GigabitEthernet1.103
 zone-member security Z-INVITES
interface GigabitEthernet2
 zone-member security Z-SERVEURS
interface GigabitEthernet3
 zone-member security Z-INTERNET
```

Dès cet instant, **plus rien** ne passe entre les zones : sans `zone-pair`, le trafic entre deux zones est refusé. Le trafic vers FUSION lui-même (zone `self`), lui, reste autorisé tant qu'aucune `zone-pair` n'implique `self`.

### Tâche 7

```
ip access-list extended ACL-NVR
 permit tcp any host 10.1.50.20 eq 554
 permit tcp any host 10.1.50.20 eq 443
!
class-map type inspect match-any CM-WEB-DNS
 match protocol http
 match protocol https
 match protocol dns
 match protocol icmp
class-map type inspect match-any CM-TOUT
 match protocol tcp
 match protocol udp
 match protocol icmp
class-map type inspect match-all CM-CAMERA-NVR
 match access-group name ACL-NVR
!
policy-map type inspect PM-EMPLOYES-SERVEURS
 class type inspect CM-WEB-DNS
  inspect
 class class-default
  drop log
policy-map type inspect PM-EMPLOYES-INTERNET
 class type inspect CM-TOUT
  inspect
 class class-default
  drop log
policy-map type inspect PM-IOT-SERVEURS
 class type inspect CM-CAMERA-NVR
  inspect
 class class-default
  drop log
policy-map type inspect PM-INVITES-INTERNET
 class type inspect CM-WEB-DNS
  inspect
 class class-default
  drop log
!
zone-pair security ZP-EMP-SRV source Z-EMPLOYES destination Z-SERVEURS
 service-policy type inspect PM-EMPLOYES-SERVEURS
zone-pair security ZP-EMP-NET source Z-EMPLOYES destination Z-INTERNET
 service-policy type inspect PM-EMPLOYES-INTERNET
zone-pair security ZP-IOT-SRV source Z-IOT destination Z-SERVEURS
 service-policy type inspect PM-IOT-SERVEURS
zone-pair security ZP-INV-NET source Z-INVITES destination Z-INTERNET
 service-policy type inspect PM-INVITES-INTERNET
```

### Tâche 8

La colonne « Après » du tableau de la tâche 1.

```
FUSION# show policy-map type inspect zone-pair ZP-EMP-SRV sessions
 Zone-pair: ZP-EMP-SRV
  Service-policy inspect : PM-EMPLOYES-SERVEURS
    Class-map: CM-WEB-DNS (match-any)
      Inspect
        Established Sessions
         Session ID 0x00000012 (10.1.10.11:33021)=>(10.1.50.10:80) http SIS_OPEN
          Created 00:00:03, Last heard 00:00:01
          Bytes sent (initiator:responder) [0:0]

FUSION#
%FW-6-DROP_PKT: Dropping tcp pkt from GigabitEthernet1.102 10.1.30.11:41020 => 10.1.50.10:80(target:class)-(ZP-IOT-SRV:class-default) due to Policy drop:classify result with ip ident 0
```

Les refus apparaissent avec la `zone-pair` et la classe qui les a provoqués (le format exact varie selon les versions). Un flux sans `zone-pair` (caméra vers employé) est refusé sans journal par défaut : c'est l'une des raisons de prévoir explicitement des paires avec `drop log`.

### Tâche 9

- `inspect` crée une **session** : les réponses de la destination sont reconnues comme appartenant à cette session et autorisées automatiquement, dans l'autre sens. Une `zone-pair` des serveurs vers les employés ne servirait qu'à autoriser des connexions **ouvertes par les serveurs**, ce que la matrice interdit.
- `pass` laisse passer **sans état**, dans un seul sens (il faudrait une seconde règle pour le retour) ; `drop` détruit (`log` pour journaliser) ; `inspect` est l'action à états.
- Pour protéger FUSION, on crée des paires `zone-pair security … source Z-EMPLOYES destination self` (et inversement si besoin) qui n'autorisent que l'administration depuis un réseau précis. Attention : le trafic de FUSION lui-même (routage, NTP) doit rester autorisé.

## Partie 4 : au-delà du pare-feu

### Tâche 10

- Une **SGT** (*Security Group Tag*) est une étiquette de 16 bits qui représente un rôle (« Employés-RH », « Caméras »). ISE l'attribue au moment de l'authentification (802.1X ou MAB), dans le résultat d'autorisation.
- Une **SGACL** est une règle entre deux SGT (« Caméras » vers « Employés » : refus), définie une fois dans la matrice TrustSec d'ISE et téléchargée par les équipements qui l'appliquent. Les règles ne dépendent plus des adresses IP : un poste qui change de VLAN ou de site garde ses droits.
- **Propagation** : *inline tagging* (la SGT est insérée dans la trame Ethernet, champ *Cisco Meta Data*, entre équipements compatibles) ou **SXP** (protocole TCP qui transmet les associations adresse IP ↔ SGT vers les équipements qui ne savent pas étiqueter, comme un pare-feu).
- Au lab 2.32, il aurait suffi d'ajouter une **SGT** au résultat de la règle `Employes` (*Security Group* dans la règle d'autorisation) : ISE l'envoie dans l'`Access-Accept` (attribut `cts:security-group-tag`).

### Tâche 11

MACsec (IEEE 802.1AE) chiffre et authentifie **chaque trame Ethernet**, saut par saut, entre deux équipements directement connectés : un poste et son switch (*downlink*, clés obtenues avec 802.1X), ou deux switchs (*uplink*, clé pré-partagée ou 802.1X). **MKA** (*MACsec Key Agreement*, 802.1X-2010) négocie et renouvelle les clés. MACsec protège les liens physiques (écoute sur une fibre, un câble entre bâtiments) mais les trames sont en clair **dans** chaque équipement : ce n'est pas un chiffrement de bout en bout à travers un réseau routé, contrairement à IPsec. Il demande aussi un matériel compatible (ce qu'IOL et EVE ne simulent pas).

### Tâche 12

Un **NGFW** (Secure Firewall, FortiGate, Palo Alto…) reconnaît les **applications** et les **utilisateurs** au lieu des seuls ports, inspecte le contenu (IPS, antivirus, filtrage d'URL), peut déchiffrer TLS, et partage le contexte avec ISE (pxGrid) ou utilise les SGT. Le ZBFW d'IOS-XE est un pare-feu à états de couche 4 (avec quelques inspections applicatives) : adapté à une agence ou à un routeur de fusion simple.

| Protection | Où dans NetCorp |
|---|---|
| Protection DNS (Umbrella) | Sur le service DNS de tous les sites (les résolveurs internes la consultent) : bloque les domaines malveillants avant toute connexion, même hors du réseau pour les portables |
| Analyse des flux | Les exports NetFlow (lab 2.26) de tous les routeurs vers un outil d'analyse comportementale (Secure Network Analytics) : détecte les mouvements latéraux et les fuites |
| EDR | Sur chaque poste et serveur |
| Posture ISE | À la connexion (802.1X) : un poste non conforme (antivirus absent, correctifs manquants) est mis en quarantaine par un CoA |
| NGFW | Au périmètre Internet et entre les grandes zones (à la place ou en complément de FUSION) |

## Réponses aux questions d'entretien

1. Plusieurs tables de routage indépendantes sur un même équipement, sans MPLS ni MP-BGP : chaque VRF doit être prolongée lien par lien (VLAN de transit, sous-interfaces). MPLS L3VPN transporte les VRF à travers un cœur partagé avec des étiquettes, et MP-BGP échange les routes.
2. Un routeur (ou un pare-feu) qui connaît les routes de plusieurs VRF et permet, de façon contrôlée, les échanges entre elles et vers les services partagés.
3. Il mémorise chaque session ouverte (adresses, ports, état TCP) et n'autorise en retour que les paquets qui appartiennent à une session connue.
4. Tout est refusé.
5. Une étiquette qui représente le rôle d'un utilisateur ou d'un équipement, attribuée par ISE. Les règles s'écrivent entre rôles, une seule fois, quels que soient les adresses, les VLAN et les sites.
6. MACsec chiffre la couche 2 lien par lien, en matériel, à très haut débit. IPsec chiffre la couche 3 de bout en bout à travers des réseaux routés (Internet), avec plus de surcoût.
