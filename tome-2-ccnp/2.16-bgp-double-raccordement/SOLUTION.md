# Solution · Lab 2.16 · BGP : double raccordement Internet en double pile

> Sorties abrégées, données à titre indicatif. Configurations finales : [R1](configs/solution/R1.cfg), [R2](configs/solution/R2.cfg) ; CORE est inchangé.

## Partie 1 : les sessions

### Tâche 1

```
R1(config)# router bgp 65001
R1(config-router)#  bgp router-id 10.255.0.1
R1(config-router)#  no bgp default ipv4-unicast
R1(config-router)#  neighbor 10.255.0.2 remote-as 65001
R1(config-router)#  neighbor 10.255.0.2 update-source Loopback0
R1(config-router)#  neighbor 2001:DB8:100:FFFF::2 remote-as 65001
R1(config-router)#  neighbor 2001:DB8:100:FFFF::2 update-source Loopback0
R1(config-router)#  neighbor 100.64.1.1 remote-as 65100
R1(config-router)#  neighbor 2001:DB8:64:1::1 remote-as 65100
R1(config-router)#  address-family ipv4
R1(config-router-af)#   neighbor 10.255.0.2 activate
R1(config-router-af)#   neighbor 10.255.0.2 next-hop-self
R1(config-router-af)#   neighbor 100.64.1.1 activate
R1(config-router)#  address-family ipv6
R1(config-router-af)#   neighbor 2001:DB8:100:FFFF::2 activate
R1(config-router-af)#   neighbor 2001:DB8:100:FFFF::2 next-hop-self
R1(config-router-af)#   neighbor 2001:DB8:64:1::1 activate
```

Avec `no bgp default ipv4-unicast`, aucun voisin n'est activé implicitement en IPv4 : chaque famille est explicite, ce qui évite d'échanger des routes IPv4 sur une session IPv6 par erreur.

Chaque bordure reçoit **2 préfixes** par famille : la route par défaut et le préfixe de l'opérateur.

| Option | Avantages | Inconvénients |
|---|---|---|
| Défaut seul | Routeurs modestes, configuration simple | Aucun choix fin de la sortie, partage de charge grossier |
| Routes partielles (défaut + préfixes de l'opérateur et de ses clients) | Sortie optimale vers les clients de chaque opérateur, mémoire raisonnable | Choix limité au reste d'Internet |
| Table complète | Choix optimal pour chaque destination | Mémoire et CPU importants (environ un million de routes IPv4 et 200 000 IPv6), convergence plus lente |

### Tâche 2

```
R1(config)# interface Ethernet0/1
R1(config-if)#  bfd interval 300 min_rx 300 multiplier 3
R1(config)# router bgp 65001
R1(config-router)#  neighbor 100.64.1.1 fall-over bfd
R1(config-router)#  neighbor 2001:DB8:64:1::1 fall-over bfd

R1# show bfd neighbors
IPv4 Sessions
NeighAddr      LD/RD         RH/RS     State     Int
100.64.1.1     1/1           Up        Up        Et0/1
IPv6 Sessions
NeighAddr                    LD/RD    RH/RS   State     Int
FE80::A8BB:CCFF:FE00:200     2/2      Up      Up        Et0/1
```

## Partie 2 : annoncer le PI

### Tâche 3

```
R1(config)# ip route 203.0.113.0 255.255.255.0 Null0
R1(config)# ipv6 route 2001:DB8:100::/48 Null0
R1(config-router)#  address-family ipv4
R1(config-router-af)#   network 203.0.113.0 mask 255.255.255.0
R1(config-router)#  address-family ipv6
R1(config-router-af)#   network 2001:DB8:100::/48
```

Même chose sur R2. La **route d'ancrage** (*nail-down route*) vers `Null0` garantit que le préfixe exact est toujours dans la table : il est annoncé tant que la bordure vit, même si la DMZ ou OSPF ont un problème passager. Sans elle, une instabilité interne ferait apparaître et disparaître le préfixe sur Internet (*flapping*), avec un risque de pénalité (*route dampening*) chez les opérateurs. Le trafic vers la DMZ suit la route plus spécifique `203.0.113.0/26` apprise par OSPF : le `Null0` ne détruit que les paquets destinés à une partie inutilisée du préfixe.

Annoncer depuis CORE ferait dépendre l'annonce de l'iBGP vers CORE, et CORE ne fait pas de BGP.

### Tâche 4

```
ip prefix-list PL-PI seq 5 permit 203.0.113.0/24
ipv6 prefix-list PL-PI6 seq 5 permit 2001:DB8:100::/48
route-map VERS-OPERATEUR permit 10
 match ip address prefix-list PL-PI
route-map VERS-OPERATEUR6 permit 10
 match ipv6 address prefix-list PL-PI6
!
router bgp 65001
 address-family ipv4
  neighbor 100.64.1.1 route-map VERS-OPERATEUR out
 address-family ipv6
  neighbor 2001:DB8:64:1::1 route-map VERS-OPERATEUR6 out
```

Sans ce filtre, R1 réannoncerait à l'opérateur A le préfixe de l'opérateur B appris en iBGP : la fuite de transit du lab 2.15.

## Partie 3 : la sortie Internet

### Tâche 5

```
R1(config)# router ospf 1
R1(config-router)#  default-information originate metric 10
R1(config)# router ospfv3 1
R1(config-router)#  address-family ipv6 unicast
R1(config-router-af)#   default-information originate metric 10
```

R2 avec la métrique 100. Sans `always`, la route par défaut n'est annoncée que si le routeur **a** une route par défaut dans sa table : celle de BGP.

```
CORE# show ip route ospf | include 0.0.0.0
O*E2  0.0.0.0/0 [110/10] via 10.1.3.1, Ethernet0/0
```

### Tâche 6

Après la coupure côté ISPA, la session eBGP de R1 tombe (avec BFD, aussitôt). Mais CORE garde son défaut vers R1 ! R1 a toujours une route par défaut : celle que R2 lui envoie en **iBGP** (distance 200). Il continue donc de l'annoncer dans OSPF avec la métrique 10. Le trafic va de CORE à R1, puis de R1 à R2 : il passe, mais par un détour, et R1 annonce une sortie qu'il n'a plus.

Correction : les bordures n'utilisent jamais le défaut de l'autre, qu'elles apprendront par OSPF :

```
ip prefix-list PL-DEFAUT seq 5 permit 0.0.0.0/0
ipv6 prefix-list PL-DEFAUT6 seq 5 permit ::/0
route-map IBGP-SANS-DEFAUT deny 10
 match ip address prefix-list PL-DEFAUT
route-map IBGP-SANS-DEFAUT permit 20
route-map IBGP-SANS-DEFAUT6 deny 10
 match ipv6 address prefix-list PL-DEFAUT6
route-map IBGP-SANS-DEFAUT6 permit 20
!
router bgp 65001
 address-family ipv4
  neighbor 10.255.0.2 route-map IBGP-SANS-DEFAUT in
 address-family ipv6
  neighbor 2001:DB8:100:FFFF::2 route-map IBGP-SANS-DEFAUT6 in
```

Maintenant, sans l'opérateur A, R1 n'a plus de défaut dans sa table : il cesse de l'annoncer. CORE (et R1 lui-même) suivent le défaut de R2, métrique 100.

### Tâche 7

- **Sans BFD** : l'interface de R1 reste *up* (IOL, ou une panne en amont dans la réalité). Il faut attendre l'expiration du *hold time* BGP : jusqu'à **180 s**.
- **Avec BFD** : R1 et ISPA échangent des paquets de contrôle toutes les 300 ms. Après 3 pertes consécutives (900 ms), BFD déclare le voisin mort et prévient BGP, qui ferme la session aussitôt : **moins d'une seconde**, puis quelques secondes de reconvergence OSPF.

BFD est un protocole léger, indépendant du protocole de routage, souvent traité dans le plan de données. Il fonctionne même quand la couche physique ne signale rien.

## Partie 4 : le trafic entrant

### Tâche 8

Il faut une route qui n'existe dans la table **que si** l'opérateur A est vivant : son préfixe `100.100.0.0/16`, que R2 apprend de R1 en iBGP (l'opérateur B ne l'envoie pas).

```
R2(config)# ip prefix-list PL-MARQUEUR-A seq 5 permit 100.100.0.0/16
R2(config)# route-map PI-ANNONCE permit 10
R2(config-route-map)#  match ip address prefix-list PL-PI
R2(config)# route-map OPERATEUR-A-PRESENT permit 10
R2(config-route-map)#  match ip address prefix-list PL-MARQUEUR-A
R2(config)# router bgp 65001
R2(config-router)#  address-family ipv4
R2(config-router-af)#   neighbor 100.64.2.1 advertise-map PI-ANNONCE non-exist-map OPERATEUR-A-PRESENT

R2# show ip bgp neighbors 100.64.2.1 | include Condition
  Condition-map OPERATEUR-A-PRESENT, Advertise-map PI-ANNONCE, status: Withdraw
```

- Nominal : `Withdraw`, ISPB ne reçoit pas le préfixe, INET ne voit que `65100 65001`.
- Opérateur A coupé : R1 perd `100.100.0.0/16` et retire la route à R2. Au prochain contrôle (jusqu'à 60 s), `status: Advertise` : R2 annonce le PI, INET le voit par `65200 65001`.

### Tâche 9

```
route-map VERS-OPERATEUR6 permit 10
 match ipv6 address prefix-list PL-PI6
 set as-path prepend 65001 65001 65001
```

| | Annonce conditionnelle (IPv4) | Allongement de l'AS-path (IPv6) |
|---|---|---|
| Préfixe visible par l'opérateur B en temps normal | Non | Oui |
| Délai de bascule du trafic entrant | Jusqu'à 60 s (contrôle périodique) + propagation sur Internet | Seulement la propagation du retrait du chemin principal |
| Maîtrise | Totale : aucun trafic par l'opérateur B | Partielle : les clients de l'opérateur B (et ceux qui ignorent l'AS-path) entrent par B |
| Risque | Si le marqueur disparaît pour une autre raison (l'opérateur A retire son préfixe), R2 annonce à tort | Aucun |

## Réponses aux questions d'entretien

1. Selon le besoin de choisir finement la sortie, la puissance des routeurs et la complexité acceptable : défaut seul pour une PME ; routes partielles pour un bon compromis ; table complète pour un opérateur ou un gros multiconnecté qui veut optimiser chaque destination.
2. Pour que le préfixe soit toujours dans la table de routage, donc toujours annoncé, indépendamment de l'état du réseau interne : on évite les annonces instables.
3. Chaque bordure l'annonce, sans `always`, avec une métrique qui exprime la préférence, et n'utilise jamais le défaut appris de l'autre bordure en iBGP.
4. *Bidirectional Forwarding Detection* : un protocole de détection rapide de panne entre deux voisins, par échange de paquets de contrôle à haute fréquence. BGP s'abonne à BFD et ferme la session dès que BFD signale la panne, au lieu d'attendre son propre *hold time* (180 s par défaut).
5. À n'annoncer une route que si une autre est présente (`exist-map`) ou absente (`non-exist-map`) : actif/secours strict. Limite : contrôle périodique (délai), et le marqueur doit refléter fidèlement l'état de l'opérateur.
6. Les sessions IPv6 se montent sur des adresses IPv6, on active les voisins dans `address-family ipv6`, et `network` prend un préfixe IPv6 sans masque séparé. Le prochain saut doit être une adresse IPv6 globale joignable (d'où `next-hop-self` en iBGP).
