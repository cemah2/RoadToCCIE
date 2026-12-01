# Solution · Lab 4.08 · DMVPN double hub et front-door VRF

> Sorties abrégées, données à titre indicatif. Configurations complètes : [`configs/solution/`](configs/solution/).

## Partie 1 : la front-door VRF et IPsec

### Tâche 1 : `tunnel vrf`

```
S2# show ip nhrp nhs detail
Legend: E=Expecting replies, R=Responding, W=Waiting
Tunnel0:
10.0.0.1  E priority = 0 cluster = 0  req-sent 12  req-failed 0  repl-recv 0
10.0.0.2  E priority = 0 cluster = 0  req-sent 12  req-failed 0  repl-recv 0
S2# show ip route 100.64.1.2
% Network not in table
S2# show ip route vrf INET 100.64.1.2
Routing entry for 0.0.0.0/0, supernet
```

Trois tables entrent en jeu. Le paquet NHRP (destination `10.0.0.1`) est routé dans la table globale vers `Tunnel0`. Le tunnel l'encapsule avec une destination NBMA `100.64.1.2` : cette adresse est cherchée dans la table de la **VRF du tunnel**, globale par défaut, où elle n'existe pas. `tunnel vrf INET` indique que l'encapsulation (source et destination NBMA) vit dans la VRF `INET`, tandis que l'interface tunnel et tout ce qu'elle transporte restent dans la table globale.

```
interface Tunnel0
 tunnel vrf INET
```

### Tâche 2 : `match fvrf`

```
S1# show crypto ikev2 sa
S1# debug crypto ikev2
IKEv2:: A supplied parameter is incorrect
IKEv2:(SESSION ID = 1,SA ID = 1):: Failed to locate an item in the database
IKEv2:Could not find a matching profile
```

Un profil IKEv2 est choisi d'après l'identité du pair **et** la VRF dans laquelle arrivent les paquets IKE. Sans `match fvrf`, le profil ne correspond qu'aux pairs de la table globale ; les paquets IKE de S1 arrivent dans `INET` : aucun profil ne correspond. Correction :

```
crypto ikev2 profile IKEV2-DMVPN
 match fvrf INET
```

(`match fvrf any` conviendrait aussi.) Le porte-clés reste global : seule la sélection du profil dépend de la VRF.

## Partie 2 : le routage dans le tunnel

### Tâche 3 : agrégat et préférence

```
router bgp 65000                       ! H1 et H2
 address-family ipv4
  aggregate-address 10.100.0.0 255.255.0.0 summary-only
  neighbor AGENCES default-originate
route-map RM-SECOURS-VERS-AGENCES permit 10    ! H2 seulement
 set local-preference 50
router bgp 65000
 address-family ipv4
  neighbor AGENCES route-map RM-SECOURS-VERS-AGENCES out
```

`summary-only` remplace les LAN des agences par `10.100.0.0/16` vers les agences. La préférence locale peut être fixée **en sortie** vers des pairs iBGP (c'est même la seule façon de décider sur le hub) : les agences reçoivent tout de H2 à 50, de H1 à 100 par défaut.

```
S1# show ip bgp
     Network          Next Hop            Metric LocPrf Weight Path
 *>i 0.0.0.0          10.0.0.1                 0    100      0 i
 * i                  10.0.0.2                 0     50      0 i
 *>i 10.100.0.0/16    10.0.0.1                 0    100      0 i
 * i                  10.0.0.2                 0     50      0 i
 *>  10.100.1.0/24    0.0.0.0                  0         32768 i
```

### Tâche 4 : `bgp redistribute-internal`

```
ip prefix-list PL-AGENCES seq 5 permit 10.100.0.0/16
route-map RM-BGP-VERS-OSPF permit 10
 match ip address prefix-list PL-AGENCES
router bgp 65000
 address-family ipv4
  bgp redistribute-internal
router ospf 1
 redistribute bgp 65000 metric 10 route-map RM-BGP-VERS-OSPF      ! 100 sur H2
```

Les routes des agences sont apprises en **iBGP** : `redistribute bgp` ne reprend par défaut que les routes eBGP, pour éviter qu'une table Internet complète apprise en iBGP n'inonde l'IGP. `bgp redistribute-internal` lève cette restriction ; la route-map n'en laisse passer que l'agrégat. Métrique 10 sur H1, 100 sur H2 : CORE préfère H1 (externes de type 2, seule la métrique compte).

## Partie 3 : la phase 3

### Tâche 5 : redirection et raccourci

1. S1 envoie vers `10.100.3.1` en suivant `10.100.0.0/16` vers H1.
2. H1 renvoie le paquet dans le tunnel par lequel il est arrivé : c'est le signal de la phase 3. Il le transmet à S3 et envoie à S1 une **redirection NHRP** (« il y a mieux que moi pour cette destination »).
3. S1 (`ip nhrp shortcut`) envoie une **demande de résolution** pour `10.100.3.1` ; elle suit le même chemin jusqu'à S3, qui répond directement à S1 avec son adresse NBMA et le préfixe `10.100.3.0/24`.
4. S1 installe une route NHRP plus précise que l'agrégat ; les paquets suivants vont droit à S3 (après une négociation IKEv2 entre agences).

```
S1# show ip route nhrp
H     10.100.3.0/24 [250/1] via 10.0.0.13, 00:01:12, Tunnel0
S1# show dmvpn
 # Ent  Peer NBMA Addr Peer Tunnel Add State  UpDn Tm Attrb
     1 100.64.13.2         10.0.0.13    UP 00:01:12     D
```

S3 n'a pas `ip nhrp shortcut` : il reçoit bien les redirections de H1, mais ne les exploite pas. Son trafic vers S1 passe toujours par le hub, alors que celui de S1 vers S3 est direct. Correction : `ip nhrp shortcut` sur S3 (c'était le cas sur S1 et S2).

## Partie 4 : la bascule

### Tâche 6

Interface Internet de H1 coupée : les sessions BGP vers H1 tombent après le temps de maintien (15 s) ; les agences passent par H2 (route par défaut et agrégat de préférence 50). Le `ping` perd environ 15 s. Côté siège, H1 retire l'agrégat (plus aucun composant), donc la route redistribuée : CORE passe par H2 (métrique 100).

Le raccourci S1–S3 survit : l'entrée NHRP et l'association IPsec entre agences ne dépendent pas du hub, tant que la route NHRP n'expire pas. H1 rétabli, les sessions remontent et la préférence 100 ramène tout sur H1 (retour automatique).

Pour descendre sous la seconde : BFD sur le tunnel (avec précaution sur un tunnel chiffré) ou des minuteurs BGP plus courts, au prix de la charge des hubs.

### Tâche 7 (papier)

| | Un nuage, deux hubs | Deux nuages |
|---|---|---|
| Agences | Un tunnel, deux NHS | Deux tunnels (un par hub et par accès) |
| Résilience | Dépend de l'accès Internet unique de l'agence | Chaque nuage peut suivre un opérateur distinct |
| Choix du chemin | Préférence BGP vers un hub | Préférence par tunnel, partage de charge possible |
| Raccourcis entre agences | Dans le seul nuage | Dans chaque nuage, si les agences y sont toutes deux |
| Complexité | Faible | Double (adresses, routage, IPsec) |

Dès qu'une agence a un accès Internet local, sa route par défaut Internet et la route par défaut de l'entreprise (vers le siège) entrent en conflit dans une seule table : la front-door VRF les sépare. Elle évite aussi le routage récursif (la destination NBMA apprise par le tunnel) et protège la table d'entreprise des routes Internet.

## Réponses aux questions d'entretien

1. Une VRF qui ne contient que l'accès Internet (interface et route par défaut) ; le tunnel l'utilise pour l'encapsulation, la table globale reste celle de l'entreprise. Elle règle le conflit des routes par défaut et le routage récursif.
2. Phase 1 : hub-and-spoke (GRE point à point côté agences). Phase 2 : mGRE partout, les agences gardent les routes précises avec le prochain saut de l'agence distante (pas d'agrégat sur le hub). Phase 3 : redirection et raccourci, les hubs peuvent agréger, les agences installent des routes NHRP.
3. Le hub détecte un paquet qui ressort par le tunnel d'entrée et envoie une redirection à la source ; la source demande une résolution, la destination répond directement ; la source installe une route NHRP (`H`) ou modifie le prochain saut (`%`, NHO).
4. Le profil est choisi selon l'identité et la VRF d'arrivée des paquets IKE ; sans `match fvrf`, seule la table globale est concernée.
5. Le hub n'a pas à connaître ses agences : toute adresse de la plage peut ouvrir une session, ce qui simplifie l'ajout d'agences.
6. Pour réduire la table et les mises à jour des agences ; la phase 3 retrouve la route précise par NHRP quand elle est utile.
