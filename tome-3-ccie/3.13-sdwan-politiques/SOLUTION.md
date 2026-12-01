# Solution · Lab 3.13 · SD-WAN Cisco : politiques centralisées (contrôle, données, routage applicatif)

> Sorties abrégées, données à titre indicatif. Politique complète, telle que le Controller la reçoit : [VSMART-politique.cfg](configs/solution/VSMART-politique.cfg).

## Mise en place

Une politique centralisée est **envoyée au Controller** par NETCONF ; le Manager ne peut le faire que si le Controller est en mode géré (modèle attaché). Sans modèle, l'activation échoue avec un message indiquant que le Controller n'est pas en mode *vManage*.

## Partie 1 : la topologie

### Tâches 1 et 2

Avant : maillage complet, Lyon a des sessions BFD vers Paris **et** Bordeaux, et `trace 10.111.10.10` va directement de EDGE-LYO à EDGE-BDX.

Construction dans SD-WAN Manager :

1. **Lists** : *VPN* `VPN-10` (10) ; *Site* `SITE-HUB` (2), `SITES-SPOKES` (1, 11) ; *TLOC* `TLOC-HUB` (`10.255.1.2` en `biz-internet` et `mpls`).
2. **Topology > Hub-and-Spoke** : VPN `VPN-10`, hub `SITE-HUB`, spokes `SITES-SPOKES`.
3. **Centralized Policy** `NETCORP-CENTRALE` regroupant les éléments, puis **Activate**.

Après :

```
EDGE-LYO# show sdwan bfd sessions
SYSTEM IP     SITE ID  STATE  SOURCE TLOC COLOR  REMOTE TLOC COLOR
10.255.1.2    2        up     biz-internet       biz-internet
10.255.1.2    2        up     mpls               mpls

EDGE-LYO# show sdwan omp routes vrf 10
VPN  PREFIX           FROM PEER    STATUS  TLOC IP      COLOR
10   10.102.10.0/24   10.255.0.3   C,I,R   10.255.1.2   biz-internet
10   10.102.10.0/24   10.255.0.3   C,I,R   10.255.1.2   mpls
10   10.111.10.0/24   10.255.0.3   C,I,R   10.255.1.2   biz-internet
10   10.111.10.0/24   10.255.0.3   C,I,R   10.255.1.2   mpls

PC-LYO> trace 10.111.10.10
 1   10.101.10.1
 2   10.102.10.1
 3   10.111.10.1
 4   10.111.10.10
```

La politique agit **sur le Controller** : il n'envoie aux spokes que les TLOC du hub, et remplace le TLOC de chaque route par ceux du hub. Les spokes ne connaissent plus les TLOC des autres spokes : ils ne montent plus de tunnel entre eux. Le hub, lui, reçoit toujours les vraies routes et les vrais TLOC : il sait acheminer vers chaque spoke.

### Tâche 3

```
VSMART# show running-config apply-policy
apply-policy
 site-list SITES-SPOKES
  control-policy HUB-AND-SPOKE out
```

- `out` : la politique filtre et modifie ce que le Controller **envoie** aux sites de la liste. (`in` agirait sur ce qu'il reçoit d'eux, pour tout le réseau.)
- La séquence 10 n'accepte que les TLOC du hub ; la séquence 20 accepte les routes du VPN 10 en leur imposant `TLOC-HUB` ; `default-action reject` supprime tout le reste (autres TLOC).
- Paris n'est pas dans `SITES-SPOKES` : il reçoit la vue complète, indispensable au hub.

## Partie 2 : le filtrage

### Tâche 4

```
data-policy ICMP-BDX-VERS-LYO
 vpn-list VPN-10
  sequence 10
   match
    source-data-prefix-list LAN-BDX
    destination-data-prefix-list LAN-LYO
    protocol 1
   action drop
    count ICMP-BDX-LYO
  default-action accept
apply-policy
 site-list SITE-BDX
  data-policy ICMP-BDX-VERS-LYO from-service

EDGE-BDX# show sdwan policy data-policy-filter
data-policy-filter _VPN-10_ICMP-BDX-VERS-LYO
 data-policy-vpnlist VPN-10
  data-policy-counter ICMP-BDX-LYO
   packets 5
   bytes   490
  data-policy-counter default_action_count
   packets 12
   bytes   1176
```

`from-service` : la politique s'applique au trafic qui **arrive du LAN** du site, avant son entrée dans la fabric. Le *ping* vers Paris passe (action par défaut), celui vers Lyon est détruit sur EDGE-BDX.

### Tâche 5

Le Controller ne fait que **distribuer** la politique de données (`show sdwan policy from-vsmart`) : elle s'exécute sur chaque routeur concerné. Si le Controller tombe, les routeurs gardent la politique reçue jusqu'à la fin du *graceful restart* d'OMP ; le filtrage continue de fonctionner.

## Partie 3 : le routage applicatif

### Tâche 6

```
sla-class SLA-CRITIQUE
 loss    2
 latency 150
 jitter  30
app-route-policy AAR-NETCORP
 vpn-list VPN-10
  sequence 10
   match
    protocol 1
   action
    sla-class SLA-CRITIQUE preferred-color mpls

EDGE-LYO# show sdwan policy service-path vpn 10 interface GigabitEthernet3 source-ip 10.101.10.10 dest-ip 10.102.10.10 protocol 1 all
Number of possible next hops: 1
Next Hop: IPsec
  Source: 10.200.1.2 12346 Destination: 10.200.2.2 12346 Local Color: mpls Remote Color: mpls Remote System IP: 10.255.1.2

EDGE-LYO# show sdwan app-route stats
remote-system-ip 10.255.1.2
 local-color  mpls
 remote-color mpls
 mean-loss    0
 mean-latency 1
 mean-jitter  0
 sla-class-index 0,1
```

### Tâche 7

BFD envoie une sonde par seconde ; l'AAR calcule ses moyennes sur des **intervalles** de 10 minutes par défaut (*app-route poll-interval*), découpés en six tranches (*multiplier*) : la bascule n'est pas instantanée, il faut que la moyenne glissante dépasse le seuil, souvent plusieurs minutes. Les mêmes délais s'appliquent au retour. On peut raccourcir l'intervalle (avec plus de charge sur les routeurs) ; une coupure franche, elle, est détectée par BFD en quelques secondes et retire le tunnel immédiatement.

Si **aucun** transport ne respecte le SLA, l'AAR utilise les chemins disponibles (selon la configuration : tous, ou la couleur de secours `backup-sla-preferred-color`), il ne détruit pas le trafic.

### Tâche 8

- **Centralisée** : écrite une fois, distribuée par le Controller ; contrôle (topologie, routes, TLOC), données, AAR, listes d'applications. **Localisée** : envoyée directement à un routeur par son modèle ; QoS, ACL d'interface, filtrage des routes locales (BGP, OSPF du LAN).
- Les **régions** (*Multi-Region Fabric*) découpent le réseau en régions reliées par des routeurs de bordure et un cœur : la topologie hub-and-spoke se fait alors naturellement par région, sans politique de contrôle écrite à la main.

## Réponses aux questions d'entretien

1. Contrôle : modifie les routes et TLOC distribués par le Controller (donc les chemins possibles). Données : agit sur les paquets eux-mêmes (filtrer, choisir un TLOC, marquer, rediriger).
2. Parce qu'elle s'applique aux échanges OMP entre le Controller et les sites : en entrée (ce qu'il reçoit) ou en sortie (ce qu'il envoie à certains sites).
3. Disponibilité, pertes, latence et gigue de chaque tunnel ; l'AAR compare ces mesures aux classes de SLA pour choisir le tunnel de chaque flux.
4. Il continue d'acheminer le trafic par les chemins disponibles, ou par la couleur de secours prévue.
5. Sur les routeurs : le Controller ne fait que les distribuer.
6. Une politique propre à un routeur (QoS, ACL, filtrage local), envoyée par son modèle et non par le Controller.
