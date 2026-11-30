# Solution · Lab 2.35 · Architectures : conception, SD-Access, SD-WAN et raccordement au cloud

> Partie A : éléments de réponse, à adapter à ton argumentation. Partie B : sorties abrégées, données à titre indicatif.

## Partie A : atelier de conception

### Tâche 1

| Architecture | Principe | Pour qui |
|---|---|---|
| Deux niveaux (cœur fusionné) | Accès + distribution et cœur confondus | Un bâtiment, quelques centaines à quelques milliers de postes |
| Trois niveaux | Accès, distribution par bâtiment ou par zone, cœur commun | Plusieurs bâtiments : le cœur relie les distributions sans grossir à chaque ajout |
| *Fabric* (SD-Access) | *Underlay* routé simple + *overlay* VXLAN piloté par un contrôleur | Grands campus qui veulent la mobilité des postes et une segmentation automatisée |

Pour Paris (2 500 postes, quatre bâtiments) : **trois niveaux** (une distribution par bâtiment, un cœur redondant), avec un *underlay* routé jusqu'à la distribution, voire l'accès, ce qui prépare une éventuelle *fabric*.

Haute disponibilité : à l'accès, deux liaisons montantes en EtherChannel multi-châssis ou routées, empilement (StackWise) ; à la distribution, paires d'équipements, FHRP (HSRP, VRRP) si la couche 2 s'arrête là, SSO/NSF pour survivre à la panne d'un superviseur ; au cœur, deux équipements, liens routés en ECMP, convergence rapide (BFD, résumés).

Pousser le routage vers l'accès supprime le Spanning Tree des liaisons montantes (pas de liens bloqués, tous les liens actifs en ECMP), réduit les domaines de diffusion et accélère la convergence. Le prix : un VLAN ne peut plus s'étendre entre deux commutateurs d'accès, sauf avec un *overlay* (VXLAN), ce qu'apporte justement SD-Access.

### Tâche 2

1. **Contrôle : LISP.** Un serveur de cartographie (*map-server / map-resolver*) sait derrière quel commutateur d'accès se trouve chaque poste. **Données : VXLAN.** Le trafic est encapsulé entre commutateurs, ce qui étend les réseaux virtuels sur un *underlay* routé. **Politique : TrustSec.** Chaque paquet porte la SGT de sa source (dans l'en-tête VXLAN), et les SGACL s'appliquent à la sortie.
2. *Control plane node* : la base LISP des postes. *Border node* : la sortie vers l'extérieur de la *fabric* (interne ou externe). *Edge node* : le commutateur d'accès, qui authentifie les postes et encapsule leur trafic. *Intermediate node* : le transport IP de l'*underlay*, qui ignore tout de l'*overlay*. Contrôleur sans fil de la *fabric* : il gère les bornes, qui envoient leur trafic directement dans la *fabric*.
3. Par les **border nodes** : chaque réseau virtuel (VN) sort dans une VRF, transmise en VRF-Lite (sous-interfaces par VN) ou par BGP vers un **routeur de fusion**, qui interconnecte les VN avec les services partagés (DHCP, DNS, ISE), le centre de données et Internet. C'est exactement le rôle de FUSION au lab 2.33. Une *L2 border* permet aussi de prolonger un VLAN vers l'ancien réseau pendant la migration.
4. Catalyst Center automatise toute la *fabric* (provisionnement, intégration avec ISE, politiques), et fournit l'assurance. Sans lui, on peut construire une *fabric* LISP/VXLAN à la main (lab 3.27, « campus fabric » en CLI), mais on perd l'automatisation et l'intégration, qui sont l'intérêt principal de SD-Access.

### Tâche 3

1. | Élément | Plan | Rôle |
   |---|---|---|
   | SD-WAN Manager (vManage) | Administration | Interface, modèles, supervision |
   | SD-WAN Controller (vSmart) | Contrôle | Distribue routes et politiques par OMP |
   | SD-WAN Validator (vBond) | Orchestration | Authentifie les équipements, aide à traverser la NAT, présente les contrôleurs |
   | WAN Edge (c8000v, ISR, vEdge) | Données | Tunnels IPsec entre sites, application des politiques |
2. **OMP** transporte, entre WAN Edges et Controllers, les routes des sites, les **TLOC** (les points d'attache au transport : adresse, couleur du transport, encapsulation) et les clés IPsec. Les **tunnels IPsec** (plan de données) relient directement les WAN Edges, sans IKE : les clés sont distribuées par le Controller.
3. Avantages : choix dynamique du transport selon la qualité mesurée (latence, perte, gigue) par application, administration centralisée, mise en service sans intervention (*zero-touch*), segmentation de bout en bout, rampes vers le cloud. Limites : coût des licences et des contrôleurs (ou de leur hébergement), dépendance au contrôleur pour tout changement, nouvelles compétences, plateformes compatibles nécessaires.

### Tâche 4

- **Traditionnel** : PnP (un équipement neuf récupère sa configuration à la mise sous tension), gestion des images (image de référence, mises à jour planifiées), modèles de configuration, inventaire, topologie.
- **Assurance par IA** : collecte massive (télémétrie, NetFlow, journaux) ; lignes de base apprises par site et par heure ; détection d'anomalies (pics d'échecs d'authentification, de DHCP, de latence applicative) ; regroupement des incidents et suggestions de cause.
- **Pour trois personnes** : moins de tâches répétitives, des problèmes vus avant les utilisateurs, une configuration homogène. **Risques** : dépendance à l'outil et à ses licences, perte de la compétence CLI, automatisations mal maîtrisées qui propagent une erreur à tout le parc, et suggestions de l'IA à vérifier (comme au lab 1.21).

### Tâche 5

1. **IaaS** : le fournisseur loue l'infrastructure (calcul, stockage, réseau virtuel) ; le client gère les systèmes, les applications et leur sécurité. **PaaS** : le fournisseur gère aussi les systèmes et l'environnement d'exécution ; le client gère son code et ses données. **SaaS** : le client utilise une application ; il reste responsable de ses données, de ses comptes et de leurs droits. La sécurité est **partagée** : le fournisseur sécurise le cloud, le client sécurise ce qu'il y met.
2. | Raccordement | Pour |
   |---|---|
   | VPN IPsec par Internet | Démarrer vite, faibles débits, secours |
   | Liaison dédiée (Direct Connect, ExpressRoute) | Débit et latence garantis, gros volumes, trafic qui ne passe pas par Internet |
   | SD-WAN avec rampes vers le cloud | Beaucoup d'agences qui accèdent directement au cloud avec le choix dynamique du meilleur chemin |
   | SASE | Utilisateurs nomades et agences : sécurité (pare-feu, proxy, ZTNA) fournie dans le cloud, au plus près des utilisateurs |

### Tâche 6

Une proposition possible :

1. **Étape 1 (année 1)** : campus de Paris en trois niveaux avec un *underlay* routé, ISE et 802.1X généralisés (labs 2.31 et 2.32), VPN vers le cloud (partie B). Risque : la migration des bâtiments, à faire bâtiment par bâtiment.
2. **Étape 2 (années 2 et 3)** : SD-WAN pour les agences, en double transport (MPLS et Internet), avec sortie Internet locale filtrée et rampes vers le cloud ; DMVPN maintenu le temps de la migration. Risques : coûts et compétences ; prévoir une formation et un pilote.
3. **Étape 3 (années 3 à 5)** : *fabric* SD-Access pour le campus de Paris, en s'appuyant sur ISE et les SGT déjà en place. Risque : complexité et dépendance à Catalyst Center ; ne le faire que si la mobilité et la segmentation le justifient.

## Partie B : raccordement au cloud

### Tâche 7

```
crypto ikev2 proposal PROP-CLOUD
 encryption aes-cbc-256
 integrity sha256
 group 14
crypto ikev2 policy POL-CLOUD
 match address local 203.0.113.6
 proposal PROP-CLOUD
crypto ikev2 keyring KR-CLOUD
 peer CLOUD-T1
  address 198.51.100.2
  pre-shared-key Cloud!Tunnel1
 peer CLOUD-T2
  address 198.51.100.6
  pre-shared-key Cloud!Tunnel2
crypto ikev2 profile PROF-CLOUD
 match identity remote address 198.51.100.2 255.255.255.255
 match identity remote address 198.51.100.6 255.255.255.255
 authentication remote pre-share
 authentication local pre-share
 keyring local KR-CLOUD
 dpd 10 3 on-demand
crypto ipsec transform-set TS-CLOUD esp-aes 256 esp-sha256-hmac
 mode tunnel
crypto ipsec profile IPSEC-CLOUD
 set transform-set TS-CLOUD
 set pfs group14
 set security-association lifetime seconds 3600
 set ikev2-profile PROF-CLOUD
!
interface Tunnel1
 ip address 169.254.10.2 255.255.255.252
 ip mtu 1400
 ip tcp adjust-mss 1360
 tunnel source Ethernet0/1
 tunnel mode ipsec ipv4
 tunnel destination 198.51.100.2
 tunnel protection ipsec profile IPSEC-CLOUD
interface Tunnel2
 ip address 169.254.11.2 255.255.255.252
 ip mtu 1400
 ip tcp adjust-mss 1360
 tunnel source Ethernet0/1
 tunnel mode ipsec ipv4
 tunnel destination 198.51.100.6
 tunnel protection ipsec profile IPSEC-CLOUD

EDGE# show crypto ikev2 sa
 Tunnel-id Local                 Remote                fvrf/ivrf            Status
1          203.0.113.6/500       198.51.100.2/500      none/none            READY
2          203.0.113.6/500       198.51.100.6/500      none/none            READY
```

### Tâche 8

```
router bgp 65001
 bgp router-id 10.2.255.10
 neighbor 169.254.10.1 remote-as 64512
 neighbor 169.254.10.1 timers 10 30
 neighbor 169.254.11.1 remote-as 64512
 neighbor 169.254.11.1 timers 10 30
 address-family ipv4
  network 10.2.0.0 mask 255.255.0.0
  neighbor 169.254.10.1 activate
  neighbor 169.254.11.1 activate
ip route 10.2.0.0 255.255.0.0 Null0

EDGE# show ip bgp summary | begin Neighbor
Neighbor        V           AS MsgRcvd MsgSent   TblVer  InQ OutQ Up/Down  State/PfxRcd
169.254.10.1    4        64512      12      11        3    0    0 00:01:41        1
169.254.11.1    4        64512      12      11        3    0    0 00:01:39        1

PC-HQ> ping 172.31.0.10
84 bytes from 172.31.0.10 icmp_seq=1 ttl=62 time=2.214 ms
```

EDGE reçoit `172.31.0.0/16` deux fois et annonce `10.2.0.0/16`. Sans filtre, il renverrait aussi au fournisseur, par l'autre tunnel, le préfixe du VPC (le fournisseur l'ignorerait, car son propre AS figure dans le chemin) et, plus tard, tout ce qu'il apprendrait d'ailleurs. C'est pourquoi la solution finale filtre en sortie : seulement les préfixes de NetCorp.

### Tâche 9

```
ip prefix-list PL-NETCORP seq 10 permit 10.2.0.0/16
ip prefix-list PL-CLOUD seq 10 permit 172.31.0.0/16
route-map RM-T1-IN permit 10
 match ip address prefix-list PL-CLOUD
 set local-preference 200
route-map RM-T2-IN permit 10
 match ip address prefix-list PL-CLOUD
route-map RM-T1-OUT permit 10
 match ip address prefix-list PL-NETCORP
route-map RM-T2-OUT permit 10
 match ip address prefix-list PL-NETCORP
 set as-path prepend 65001 65001
router bgp 65001
 address-family ipv4
  neighbor 169.254.10.1 route-map RM-T1-IN in
  neighbor 169.254.10.1 route-map RM-T1-OUT out
  neighbor 169.254.11.1 route-map RM-T2-IN in
  neighbor 169.254.11.1 route-map RM-T2-OUT out

EDGE# clear ip bgp * soft
EDGE# show ip bgp 172.31.0.0
  Refresh Epoch 1
  64512
    169.254.10.1 from 169.254.10.1 (169.254.255.1)
      Origin IGP, metric 0, localpref 200, valid, external, best
  64512
    169.254.11.1 from 169.254.11.1 (169.254.255.1)
      Origin IGP, metric 0, localpref 100, valid, external

CLOUD# show ip bgp 10.2.0.0
  65001
    169.254.10.2 from 169.254.10.2 (10.2.255.10)
      Origin IGP, metric 0, localpref 100, valid, external, best
  65001 65001 65001
    169.254.11.2 from 169.254.11.2 (10.2.255.10)
      Origin IGP, metric 0, localpref 100, valid, external
```

Sans action dans les deux sens, le trafic pourrait **partir** par le tunnel 1 et **revenir** par le tunnel 2 (routage asymétrique) : difficile à dépanner, et fatal avec un pare-feu à états sur le chemin. La *local preference* ne sort pas de l'AS de NetCorp : pour influencer le fournisseur, il faut un attribut qu'il voit, le chemin d'AS (certains fournisseurs acceptent aussi le MED ou des communautés).

### Tâche 10

```
CLOUD(config)# interface Ethernet0/0
CLOUD(config-if)#  shutdown

EDGE#
%BGP-3-NOTIFICATION: sent to neighbor 169.254.10.1 4/0 (hold time expired) 0 bytes
%BGP-5-ADJCHANGE: neighbor 169.254.10.1 Down BGP Notification sent
PC-HQ> ping 172.31.0.10 -t
...
172.31.0.10 icmp_seq=41 timeout
172.31.0.10 icmp_seq=42 timeout
...
84 bytes from 172.31.0.10 icmp_seq=68 ttl=62 time=2.517 ms
```

Côté CLOUD, la panne est immédiate (interface éteinte, tunnel 1 tombé) : CLOUD bascule tout de suite vers le tunnel 2. Côté EDGE, rien ne signale la panne : c'est le premier des deux mécanismes qui détecte l'absence de réponse, **DPD** (10 s puis 3 essais) ou l'expiration du *hold time* BGP (30 s). On perd donc de l'ordre de 30 secondes de trafic dans le sens NetCorp → cloud. Au rétablissement, le tunnel 1 se renégocie, la session BGP revient, et le trafic repasse par le tunnel 1 (*local preference* et chemin d'AS plus favorables).

### Tâche 11

- **BGP** : les préfixes du VPC et de NetCorp sont appris et retirés automatiquement, et la panne d'un tunnel retire ses routes (avec des routes statiques vers des tunnels qui restent *up* tant que l'interface source l'est, rien ne basculerait).
- **`169.254.0.0/16`** : la plage *link-local* IPv4, jamais routée ni utilisée par les clients : aucun risque de conflit avec les plans d'adressage des clients du fournisseur.
- **Plus de 100 préfixes** : la limite `maximum-prefix` coupe la session BGP. Il faut résumer (ici un seul `/16`).
- **ECMP** : BGP ne choisit qu'un meilleur chemin, et les attributs ont été réglés pour qu'il soit unique. Pour répartir sur les deux tunnels, il faudrait des attributs identiques et `maximum-paths 2` des deux côtés, ce que tous les fournisseurs ne permettent pas sur une passerelle VPN simple.

## Réponses aux questions d'entretien

1. Deux niveaux : la distribution et le cœur sont confondus, pour les campus d'un seul bâtiment. Trois niveaux : un cœur dédié relie plusieurs distributions, ce qui passe à l'échelle.
2. Contrôle : LISP. Données : VXLAN. Politique : TrustSec (SGT dans l'en-tête VXLAN).
3. SD-WAN Manager (administration), Controller (contrôle, OMP), Validator (orchestration), WAN Edge (données).
4. VPN par Internet (rapide, bon marché, sans garantie), liaison dédiée (performances garanties, coût et délais), SD-WAN avec rampes vers le cloud (agences nombreuses), SASE (utilisateurs nomades, sécurité en service).
5. *Local preference* sur les routes reçues pour le sens sortant ; *AS-path prepend* (ou MED, communautés) sur les annonces pour le sens entrant.
6. Le fournisseur sécurise l'infrastructure qu'il opère ; le client reste responsable de ce qu'il configure et dépose : systèmes (en IaaS), données, identités, droits d'accès, règles de filtrage.
