# Solution · Lab 2.42 · Examen blanc pratique CCNP : la clinique Saint-Éloi

> Les configurations complètes sont dans [`configs/solution/`](configs/solution/). Cette page donne le barème, les points délicats et les réponses écrites.

## Barème

| Partie | Points | Seuil conseillé | Labs à revoir en cas d'échec |
|---|---|---|---|
| A. Commutation | 15 | 12 | 2.01 à 2.03 |
| B. Passerelles redondantes | 8 | 6 | 2.04 |
| C. OSPF | 15 | 12 | 2.05 à 2.07 |
| D. VPN | 10 | 8 | 2.20, 2.22 |
| E. Redistribution | 10 | 8 | 2.10 |
| F. BGP et Internet | 12 | 10 | 2.13 à 2.16, 2.18 |
| G. Services et administration | 12 | 9 | 2.27, 2.28 |
| H. Sécurité | 8 | 6 | 2.29, 1.11 |
| I. IPv6 | 5 | 4 | 2.08, 2.19 |
| J. Questions écrites | 5 | 4 | 2.24, 2.35 à 2.40 |
| **Total** | **100** | **80** | |

Une exigence ne rapporte ses points que si **tous** ses éléments sont vérifiés par la recette ou par une commande `show`.

## Points délicats

### A4 et A5 : MST

Les trois commutateurs doivent avoir **exactement** la même configuration MST (nom, révision, correspondance des VLAN) : sinon ils sont dans des régions différentes, et tout passe par l'instance 0 (CIST). Vérifie avec `show spanning-tree mst configuration digest`, qui doit être identique partout.

```
spanning-tree mst configuration
 name CLINIQUE
 revision 1
 instance 1 vlan 10
 instance 2 vlan 20
spanning-tree mst 0-1 priority 4096          (DS1 ; 8192 sur DS2)
spanning-tree mst 2 priority 8192            (DS1 ; 4096 sur DS2)
```

### B2 : suivi du lien vers R1

```
track 1 interface Ethernet0/0 line-protocol
interface Vlan10
 standby 10 track 1 decrement 20
```

110 − 20 = 90 < 100 : DS2 (priorité 100, préemption) reprend. Sans `preempt` sur DS2, le suivi ne servirait à rien.

### C3 : le résumé du site 2

Le résumé se fait sur l'**ABR** qui relie la zone 2 à la zone 0, c'est-à-dire R1 (pas R2) : `area 2 range 10.20.0.0 255.255.0.0`. Les réseaux d'EIGRP (`10.20.60.0/24`, `10.20.250.0/30`) restent visibles séparément : ce sont des routes **externes** (type 5), que `area range` ne résume pas (il faudrait `summary-address` sur l'ASBR, R2).

### D2 : la récursion du tunnel

R2 apprend la route par défaut **par le tunnel** (OSPF). Si c'était sa seule route vers `203.0.113.2`, le tunnel chercherait à joindre sa destination… par lui-même : récursion, le tunnel tombe et remonte sans cesse (lab 2.20). La route statique précise vers le lien de R1 (`ip route 203.0.113.0 255.255.255.252 203.0.113.5`) l'évite. R1, lui, joint `203.0.113.6` par la route par défaut reçue en BGP de l'opérateur, qui ne passe pas par le tunnel.

### E2 : seulement la route par défaut vers LEG1

```
ip prefix-list PL-DEFAUT seq 5 permit 0.0.0.0/0
route-map OSPF-VERS-EIGRP permit 10
 match ip address prefix-list PL-DEFAUT
router eigrp 100
 redistribute ospf 1 metric 10000 100 255 1 1500 route-map OSPF-VERS-EIGRP
```

La route par défaut existe sur R2 (`O*E2` apprise de R1) : elle peut être redistribuée. Une alternative élégante : `ip summary-address eigrp 100 0.0.0.0 0.0.0.0` sur `Ethernet0/2`, qui n'annonce que le résumé par défaut à LEG1.

### F2 : les filtres BGP

```
neighbor 203.0.113.1 prefix-list PL-DEFAUT in
neighbor 203.0.113.1 prefix-list PL-PI out
neighbor 203.0.113.1 maximum-prefix 10
ip route 192.0.2.0 255.255.255.0 Null0
```

Sans le filtre de sortie, R1 annoncerait aussi la route par défaut… à l'opérateur qui la lui a donnée (il la refuserait, son AS étant dans le chemin, mais c'est une faute de conception).

### F3 : PAT et tunnel

`ip nat inside` sur les liens vers DS1, DS2 **et** sur `Tunnel0` : le trafic Internet du site 2 arrive par le tunnel et doit être traduit à la sortie de R1. La liste `10.0.0.0/8` couvre les deux sites.

### G1 : DHCP relayé par deux passerelles

DS1 et DS2 relaient tous les deux (`ip helper-address 10.10.255.1` sur les SVI) : R1 reçoit la requête deux fois et répond à chaque relais. C'est normal et sans conséquence (le client garde la première offre). Le relais insère l'adresse de sa SVI (`giaddr`) : R1 doit avoir une route vers `10.10.10.0/24` et `10.10.20.0/24` (OSPF).

### H1 : DHCP Snooping et option 82

AS1 insère par défaut l'option 82 avec un `giaddr` nul ; le relais (DS1, DS2), qui ne fait pas confiance à cette option, détruirait les requêtes. D'où `no ip dhcp snooping information option` sur AS1 (lab 1.11).

### H2 : CoPP et VPN

IKE (UDP 500 et 4500) et ESP arrivent au plan de contrôle de R1 : ils doivent être dans une classe généreuse, sinon un flot d'ICMP sur `class-default` pourrait faire tomber le VPN.

## Réponses aux questions écrites

1. La file prioritaire a 20 % de… **1 Gbit/s** (le débit de l'interface), soit 200 Mbit/s : plus que l'accès lui-même. Et l'interface n'est jamais congestionnée à 1 Gbit/s, donc **aucune** file d'attente ne se forme : c'est le *policer* de l'opérateur qui détruira l'excédent, sans tenir compte des classes. Il manque un **lisseur** parent à 50 Mbit/s (`shape average`) qui contienne cette politique (lab 2.24).
2. Contrôle : LISP. Données : VXLAN. Politique : TrustSec (SGT, transportée dans VXLAN-GPO).
3. Le SD-WAN Controller (vSmart), par OMP.
4. VXLAN ajoute 50 octets (IP 20, UDP 8, VXLAN 8, Ethernet d'origine 14) à une trame de 1 500 octets d'IP.
5. Recevoir les demandes de résolution (*Map-Request*) des ITR et les transmettre au Map-Server ou à l'ETR qui connaît l'EID demandé.
6. Un conflit : en général, une création (`POST`) d'une ressource qui existe déjà, ou une ressource verrouillée.
7. Non : en JSON, les chaînes s'écrivent entre **guillemets doubles** (`"SOINS"`).
8. `event syslog pattern "Nbr 10.10.255.2 .* from FULL to DOWN"` (sous `event manager applet …`).
9. NETCONF : XML sur SSH (port 830), opérations RPC, bases multiples (*candidate*), verrous et transactions. RESTCONF : HTTP(S), JSON ou XML, méthodes HTTP (CRUD), sans transaction sur plusieurs ressources.
10. Un pare-feu de nouvelle génération (NGFW) : il ajoute à l'inspection à états l'identification des applications et des utilisateurs, la prévention d'intrusion, le filtrage d'URL et souvent le déchiffrement TLS.
