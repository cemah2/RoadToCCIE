# Solution · Lab 1.05 · Adressage IPv4/IPv6 et routage statique

> Sorties abrégées, données à titre indicatif.

Configurations finales : [`configs/solution/`](configs/solution/) (R4 est inchangé).

## Partie 1 : calculs

### Tâche 1

`/19` = `255.255.224.0`. Dans le troisième octet, le pas est de 32 et le multiple de 32 inférieur ou égal à 130 est 128.

| Élément | Valeur |
|---|---|
| Réseau | 10.45.128.0/19 |
| Diffusion | 10.45.159.255 |
| Première adresse utilisable | 10.45.128.1 |
| Dernière adresse utilisable | 10.45.159.254 |
| Nombre d'hôtes | 2¹³ − 2 = 8 190 |

### Tâche 2

On découpe toujours du plus grand besoin au plus petit, pour rester aligné sur les frontières :

| Besoin | Préfixe | Plage | Hôtes possibles |
|---|---|---|---|
| 100 hôtes | 192.168.50.0/25 | .0 à .127 | 126 |
| 50 hôtes | 192.168.50.128/26 | .128 à .191 | 62 |
| 20 hôtes | 192.168.50.192/27 | .192 à .223 | 30 |
| Lien P2P n°1 | 192.168.50.224/30 | .224 à .227 | 2 |
| Lien P2P n°2 | 192.168.50.228/30 | .228 à .231 | 2 |

Il reste 192.168.50.232/29, .240/28, etc. Sur les liens point à point, un /31 (RFC 3021) est accepté par IOS-XE et économise des adresses.

### Tâche 3

2^(24−20) = **16 réseaux /24**, de 172.16.32.0/24 à **172.16.47.0/24**.

### Tâche 4
- `2001:0db8:0000:0012:0000:0000:0000:0001` → **`2001:db8:0:12::1`** (on supprime les zéros de tête, puis on remplace la plus longue suite de blocs nuls par `::`, une seule fois).
- `2001:db8::cafe:1` → **`2001:0db8:0000:0000:0000:0000:cafe:0001`**.

### Tâche 5

`aabb.cc00.0100` → on coupe en deux (`aabb.cc` | `00.0100`), on insère `fffe` au milieu (`aabb:ccff:fe00:0100`), puis on inverse le 7ᵉ bit du premier octet : `aa` = 1010 1010 → 1010 1000 = `a8`. Résultat : **`a8bb:ccff:fe00:100`**.

## Partie 2 : adressage

### Tâche 6 (extrait de R1)

```
R1(config)# ipv6 unicast-routing
R1(config)# interface Ethernet0/0
R1(config-if)#  ip address 10.1.2.1 255.255.255.0
R1(config-if)#  ipv6 address FE80::1 link-local
R1(config-if)#  ipv6 address 2001:DB8:12::1/64
R1(config-if)#  no shutdown
```

Sans `ipv6 unicast-routing`, le routeur se comporte comme un **hôte** IPv6 : il ne route pas et n'émet pas d'annonces de routeur (RA), donc SLAAC ne fonctionne pas pour les PC.

### Tâche 7

```
PC1> show ipv6
NAME        : PC1[1]
LINK-LOCAL SCOPE    : fe80::250:79ff:fe66:6801/64
GLOBAL SCOPE        : 2001:db8:100::250:79ff:fe66:6801/64
ROUTER LINK-LAYER   : aa:bb:cc:00:01:20
MAC         : 00:50:79:66:68:01
```

L'identifiant d'interface `250:79ff:fe66:6801` est l'EUI-64 de l'adresse MAC `00:50:79:66:68:01` (le bit 0x02 du premier octet est inversé : `00` → `02`, affiché `250`). Le préfixe `2001:db8:100::/64` vient de la RA de R1. La passerelle est l'adresse **link-local** du routeur (`fe80::1`), jamais son adresse globale.

### Tâche 8

`ping 10.1.2.2`, `ping 2001:db8:12::2`, `ping FE80::2` (IOS demande alors l'interface de sortie), et ainsi de suite pour chaque voisin. Valider la couche 3 lien par lien **avant** de router évite de chercher une erreur de routage qui est en réalité une erreur d'adressage.

## Partie 3 : routage statique IPv4

### Tâche 9 (R1)

```
ip route 0.0.0.0 0.0.0.0 10.1.2.2
ip route 0.0.0.0 0.0.0.0 10.1.3.3 200
```

La route flottante a une distance administrative (200) supérieure à celle de la route principale (1) : elle n'est installée dans la table que si la principale disparaît.

### Tâche 10 (R2)

```
ip route 192.168.1.0 255.255.255.0 10.1.2.1                 <- réseau, récursive
ip route 192.168.3.0 255.255.255.0 Ethernet0/1 10.2.3.3     <- entièrement spécifiée
ip route 10.255.0.1 255.255.255.255 10.1.2.1                <- hôte
ip route 10.255.0.3 255.255.255.255 10.2.3.3                <- hôte
ip route 0.0.0.0 0.0.0.0 10.2.3.3                           <- par défaut
```

- **Récursive** : le routeur doit chercher dans sa table comment joindre 10.1.2.1 (ici, un réseau connecté).
- **Entièrement spécifiée** : pas de recherche récursive. La route disparaît si e0/1 tombe, même si une autre route mène à 10.2.3.3.
- **Interface seule sur Ethernet** : pour chaque destination, le routeur fait une requête ARP sur le segment et compte sur le **proxy ARP** du voisin. C'est fragile, et lourd en mémoire avec une route par défaut. À éviter.

### Tâche 11 (R3)

```
ip route 192.168.1.0 255.255.255.0 10.1.3.1
ip route 192.168.1.0 255.255.255.0 10.2.3.2 200
ip route 10.255.0.1 255.255.255.255 10.1.3.1
ip route 10.255.0.2 255.255.255.255 10.2.3.2
ip route 10.1.2.0 255.255.255.0 10.2.3.2
ip route 0.0.0.0 0.0.0.0 10.3.4.4
```

### Tâche 12 : routage asymétrique

```
PC1> trace 198.51.100.1
 1   192.168.1.254
 2   10.1.2.2
 3   10.2.3.3
 4   *198.51.100.1

PC2> trace 192.168.1.10
 1   192.168.3.254
 2   10.1.3.1
 3   *192.168.1.10
```

À l'aller, l'agence sort par sa route par défaut principale (via R2). Au retour, R3 utilise sa route principale vers 192.168.1.0/24, le lien direct vers R1. Les deux chemins sont différents : c'est un **routage asymétrique**. Il fonctionne ici, mais il pose problème en présence d'un pare-feu à états, qui ne verrait qu'un sens de la session, et il complique le dépannage.

## Partie 4 : routage statique IPv6

### Tâche 13

```
R1(config)# ipv6 route ::/0 Ethernet0/0 FE80::2
R1(config)# ipv6 route ::/0 Ethernet0/1 FE80::3 200

R3(config)# ipv6 route 2001:DB8:100::/64 Ethernet0/0 FE80::1
R3(config)# ipv6 route 2001:DB8:100::/64 Ethernet0/1 FE80::2 200
R3(config)# ipv6 route ::/0 2001:DB8:34::4
```

La route par défaut de R3 utilise l'adresse **globale** de R4 : c'est autorisé (route récursive), mais par cohérence on préfère souvent les link-local entre voisins directs. L'intérêt des link-local manuelles comme `FE80::2` est qu'elles restent les mêmes même si l'adressage global change. Voir R2 dans les configurations finales.

### Tâche 14

```
PC1> ping 2001:db8:cafe::1
2001:db8:cafe::1 icmp6_seq=1 ttl=61 time=...
```

## Partie 5 : pannes et table de routage

### Tâche 15

**Panne R1–R2 (les deux côtés coupés).** La route connectée 10.1.2.0/24 disparaît de R1, donc la route par défaut principale (récursive via 10.1.2.2) aussi. La flottante s'installe :

```
R1# show ip route static
S*    0.0.0.0/0 [200/0] via 10.1.3.3
```

Le retour fonctionne déjà par le lien direct R3–R1. La coupure se limite à 1 ou 2 pings. Même comportement en IPv6.

**Panne R1–R3.** R3 perd sa route principale vers 192.168.1.0/24 et installe la flottante via R2. R2 joint R1 par e0/0. Les deux pannes sont absorbées.

**La leçon de la note EVE.** Si on ne coupe qu'un côté (par exemple R1 e0/1), R3 garde son interface e0/0 *up* et donc sa route principale vers 10.1.3.1 : le trafic de retour part dans le vide. **Une route statique ne dépend que de l'état local des interfaces.** Elle ne détecte pas une panne qu'elle ne voit pas : un équipement intermédiaire, un lien opérateur, un voisin planté. C'est la limite fondamentale du routage statique. Les protocoles de routage (*hellos*), IP SLA et BFD répondent à ce problème.

### Tâche 16

1. Par la route **d'hôte** `10.255.0.1/32` : à destination égale, le routeur choisit toujours le **préfixe le plus long**, et /32 est plus long que /0. La distance administrative ne départage que deux routes vers **le même préfixe**.
2. `[1/0]` = `[distance administrative / métrique]`. Une route statique a une distance de 1 par défaut et une métrique de 0.
3. Vers **192.168.1.5** : la route /24 via R1 reste choisie, car plus longue que /16. Vers **192.168.2.5** : seule la /16 correspond, donc le paquet part vers R3, qui le renvoie vers R4. Le réseau n'existe nulle part : le paquet finit jeté (ou boucle jusqu'à expiration du TTL si une route renvoie vers R2).

## Pour aller plus loin (réponses)

- **Sans la route 10.1.2.0/24 sur R3** : un paquet vers 10.1.2.1 part sur la route par défaut vers R4. R4 le renvoie à R3 par sa route 10.0.0.0/8, R3 le renvoie à R4, et ainsi de suite jusqu'à expiration du TTL : c'est une **boucle de routage**, visible avec `traceroute` qui alterne entre 10.3.4.3 et 10.3.4.4.
- **Résumé des loopbacks** : `10.255.0.0/29` couvre 10.255.0.0 à 10.255.0.7, donc les quatre loopbacks.

### Tâche 17

`write memory` (ou `copy running-config startup-config`) sur chaque équipement modifié, puis **Export CFG** dans EVE pour qu'un Wipe te rende cet état final.

## Réponses aux questions d'entretien

1. La **distance administrative** mesure la confiance accordée à la source d'une route, pour départager deux sources qui annoncent **le même préfixe** : connecté 0, statique 1, eBGP 20, EIGRP 90, OSPF 110, RIP 120, iBGP 200.
2. Le routeur applique la **correspondance la plus longue** : `10.1.0.0/16` l'emporte sur `10.0.0.0/8` pour 10.1.2.3.
3. Une **route statique flottante** a une distance administrative supérieure à la route principale : elle ne s'installe que si la principale disparaît. Elle ne bascule pas si la panne n'est pas visible localement : lien qui reste *up* côté routeur, panne plus loin sur le chemin, voisin planté.
4. Une adresse **link-local** n'est unique que sur un lien : la même adresse `FE80::2` peut exister derrière chaque interface. Le routeur doit donc savoir sur quelle interface la chercher.
5. **SLAAC** : le routeur envoie des annonces RA (périodiquement, ou en réponse à un RS de l'hôte) qui contiennent le préfixe /64. L'hôte construit son identifiant d'interface (EUI-64 ou aléatoire) et prend comme passerelle l'adresse **link-local source** de la RA.
