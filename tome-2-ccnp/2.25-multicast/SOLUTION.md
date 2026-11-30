# Solution · Lab 2.25 · Multicast : IGMP, PIM-SM, RPF et SSM

> Sorties abrégées, données à titre indicatif.

## Partie 1 : PIM-SM

### Tâche 1

Sur R2 (le RP) :

```
ip multicast-routing
interface Loopback0
 ip pim sparse-mode
interface Ethernet0/1
 ip pim sparse-mode
interface Ethernet0/2
 ip pim sparse-mode
interface Ethernet0/3
 ip pim sparse-mode
ip pim rp-address 10.255.0.2
```

Sur R1 : `ip pim sparse-mode` sur `Ethernet0/0` (la source) et `Ethernet0/1` ; **pas** sur `Ethernet0/2`. Sur R3 : `Ethernet0/0` et `Ethernet0/2`, **pas** `Ethernet0/1`. Sur R4 : `Ethernet0/0` et `Ethernet0/1`. Partout : `ip multicast-routing` et `ip pim rp-address 10.255.0.2`.

```
R2# show ip pim neighbor
Neighbor          Interface                Uptime/Expires    Ver   DR
Address                                                            Prio/Mode
10.0.12.1         Ethernet0/1              00:02:11/00:01:33 v2    1 / S P G
10.0.23.3         Ethernet0/2              00:02:05/00:01:38 v2    1 / DR S P G
10.0.24.4         Ethernet0/3              00:02:01/00:01:42 v2    1 / DR S P G
```

L'interface vers la source doit avoir PIM : sinon R1 ne se considère pas comme DR de ce LAN et n'enregistre pas la source auprès du RP. Activer PIM sur la Loopback du RP est une bonne pratique (elle devient une interface multicast connue de R2).

### Tâche 2

```
R4# show ip igmp groups
IGMP Connected Group Membership
Group Address    Interface                Uptime    Expires   Last Reporter   Group Accounted
239.1.1.1        Ethernet0/0              00:03:40  00:02:22  10.4.10.10
224.0.1.40       Loopback0                00:04:02  00:02:13  10.255.0.4

R4# show ip igmp interface Ethernet0/0 | include querier|version
  Current IGMP host version is 2
  Current IGMP router version is 2
  IGMP querying router is 10.4.10.254 (this system)
```

(`224.0.1.40` est le groupe de découverte Auto-RP, rejoint automatiquement par IOS.)

- **Querier IGMP** : en IGMPv2, le routeur de **plus petite** adresse du LAN. Ici R3 et R4 sont seuls sur leur LAN : ce sont eux.
- **DR PIM** : le routeur de plus haute priorité, puis de **plus haute** adresse. Sur le LAN de la source, seul R1 parle PIM : c'est le DR, qui enregistre la source auprès du RP.

### Tâche 3

```
SRC# ping 239.1.1.1 repeat 100
Reply to request 0 from 10.4.10.10, 6 ms
Reply to request 0 from 10.3.10.10, 7 ms
Reply to request 1 from 10.4.10.10, 2 ms
Reply to request 2 from 10.4.10.10, 2 ms
...
```

RCV2 répond à tout ; RCV1 répond au mieux au tout premier paquet, puis plus rien. La partie 2 explique pourquoi.

### Tâche 4

```
R1# show ip mroute 239.1.1.1
(*, 239.1.1.1), 00:00:35/stopped, RP 10.255.0.2, flags: SPF
  Incoming interface: Ethernet0/1, RPF nbr 10.0.12.2
  Outgoing interface list: Null

(10.1.10.10, 239.1.1.1), 00:00:35/00:02:56, flags: FT
  Incoming interface: Ethernet0/0, RPF nbr 0.0.0.0
  Outgoing interface list:
    Ethernet0/1, Forward/Sparse, 00:00:34/00:02:55

R2# show ip mroute 239.1.1.1
(*, 239.1.1.1), 00:05:12/00:03:01, RP 10.255.0.2, flags: S
  Incoming interface: Null, RPF nbr 0.0.0.0
  Outgoing interface list:
    Ethernet0/3, Forward/Sparse, 00:05:12/00:03:01
    Ethernet0/2, Forward/Sparse, 00:05:10/00:02:55

(10.1.10.10, 239.1.1.1), 00:00:36/00:02:53, flags: T
  Incoming interface: Ethernet0/1, RPF nbr 10.0.12.1
  Outgoing interface list:
    Ethernet0/3, Forward/Sparse, 00:00:36/00:02:53

R4# show ip mroute 239.1.1.1
(*, 239.1.1.1), 00:06:01/stopped, RP 10.255.0.2, flags: SJC
  Incoming interface: Ethernet0/1, RPF nbr 10.0.24.2
  Outgoing interface list:
    Ethernet0/0, Forward/Sparse, 00:06:01/00:02:11

(10.1.10.10, 239.1.1.1), 00:00:37/00:02:22, flags: JT
  Incoming interface: Ethernet0/1, RPF nbr 10.0.24.2
  Outgoing interface list:
    Ethernet0/0, Forward/Sparse, 00:00:37/00:02:22
```

| Drapeau | Sens |
|---|---|
| `S` | *Sparse* : entrée PIM-SM |
| `C` | *Connected* : un récepteur est directement connecté (IGMP) |
| `J` | *Join SPT* : bascule vers l'arbre de la source dès le premier paquet |
| `F` | *Register* : ce routeur enregistre la source auprès du RP |
| `T` | *SPT* : le trafic arrive bien par l'arbre de la source |
| `P` | *Pruned* : liste de sortie vide |

Le chemin :

1. Avant tout trafic, R4 et R3 ont envoyé un *join* (\*,G) vers le RP : l'**arbre partagé** est construit de R2 vers R3 et R4.
2. Le premier paquet de SRC arrive sur R1, DR de la source. R1 l'encapsule dans un message PIM ***Register*** en unicast vers le RP.
3. Le RP désencapsule, le transmet sur l'arbre partagé, puis envoie un *join* (S,G) vers la source : un arbre natif se construit de R1 vers R2, et R2 envoie un *Register-Stop* à R1.
4. À la réception du premier paquet, les routeurs des récepteurs (seuil SPT à 0 par défaut) rejoignent l'**arbre de la source** (S,G). Pour R4, le chemin le plus court vers la source passe justement par R2 : l'arbre de la source et l'arbre partagé utilisent les mêmes liens.

## Partie 2 : le contrôle RPF

### Tâche 5

```
R3# show ip rpf 10.1.10.10
RPF information for ? (10.1.10.10)
  RPF interface: Ethernet0/1
  RPF neighbor: ? (10.0.13.1)
  RPF route/mask: 10.1.10.0/24
  RPF type: unicast (ospf 1)

R3# show ip mroute 239.1.1.1
(*, 239.1.1.1), 00:08:12/00:02:47, RP 10.255.0.2, flags: SJC
  Incoming interface: Ethernet0/2, RPF nbr 10.0.23.2
  Outgoing interface list:
    Ethernet0/0, Forward/Sparse, 00:08:12/00:02:47

(10.1.10.10, 239.1.1.1), 00:00:40/00:02:19, flags: J
  Incoming interface: Ethernet0/1, RPF nbr 10.0.13.1
  Outgoing interface list:
    Ethernet0/0, Forward/Sparse, 00:00:40/00:02:19

R3# show ip mroute count
Group: 239.1.1.1, Source count: 1, Packets forwarded: 1, Packets received: 25
  Source: 10.1.10.10/32, Forwarding: 1/0/100/0, Other: 25/24/0
```

(Selon la version, l'interface entrante de l'entrée (S,G) peut aussi apparaître à `Null`.)

Le flux arrive à R3 par **Ethernet0/2** (depuis le RP). Mais R3 joint la source par **Ethernet0/1** (OSPF préfère le lien direct vers R1). Dès le premier paquet, R3 crée l'entrée (S,G) avec cette interface entrante et tente de rejoindre l'arbre de la source par R1, qui n'est pas un voisin PIM : le *join* n'aboutit jamais. Les paquets qui arrivent par Ethernet0/2 échouent au **contrôle RPF** (compteur `Other: 25/24/0` : 24 échecs RPF) et sont détruits. R3 a de plus demandé au RP de ne plus lui envoyer cette source sur l'arbre partagé.

### Tâche 6

| Solution | Respecte les règles ? |
|---|---|
| Activer PIM sur le lien R1–R3 | Non : le chiffreur ne transporte pas le multicast |
| Changer les coûts OSPF pour que l'unicast passe par R2 | Non : on ne touche pas à l'unicast |
| **Route multicast statique** (`ip mroute`) sur R3 | **Oui** |
| MP-BGP avec la famille `ipv4 multicast` | Oui, mais lourd pour un seul préfixe |
| Tunnel GRE entre R1 et R3 avec PIM dedans | Oui, mais complexe (et le tunnel passerait par le chiffreur) |

`ip pim spt-threshold infinity` sur R3 empêcherait la bascule vers l'arbre de la source : R3 resterait sur l'arbre partagé, dont le contrôle RPF se fait vers le **RP** (par Ethernet0/2, donc réussi). Le flux passerait. Mais le problème de fond reste : tout ce qui dépend du RPF vers la source échouera, en particulier **SSM**, qui n'a pas d'arbre partagé (tâche 10).

### Tâche 7

```
R3(config)# ip mroute 10.1.10.0 255.255.255.0 10.0.23.2

R3# show ip rpf 10.1.10.10
RPF information for ? (10.1.10.10)
  RPF interface: Ethernet0/2
  RPF neighbor: ? (10.0.23.2)
  RPF route/mask: 10.1.10.0/24
  RPF type: multicast (static)

R2# show ip mroute 10.1.10.10 239.1.1.1
(10.1.10.10, 239.1.1.1), 00:12:01/00:03:21, flags: T
  Incoming interface: Ethernet0/1, RPF nbr 10.0.12.1
  Outgoing interface list:
    Ethernet0/2, Forward/Sparse, 00:00:15/00:03:14
    Ethernet0/3, Forward/Sparse, 00:12:01/00:03:21
```

Une route `ip mroute` (distance administrative 0) ne sert **qu'au contrôle RPF**, jamais à l'acheminement unicast. Les réponses de RCV1 (de l'unicast) continuent de passer par le lien R1–R3 : le multicast et l'unicast suivent des chemins différents, et c'est normal.

## Partie 3 : SSM et IGMPv3

### Tâche 8

Sur R1 à R4 : `ip pim ssm default`. Sur RCV2 :

```
interface Ethernet0/0
 ip igmp version 3
 ip igmp join-group 232.1.1.1 source 10.1.10.10
```

Le *ping* vers `232.1.1.1` ne reçoit **aucune réponse**. R4 est un *querier* IGMPv2 : RCV2 passe en compatibilité v2 et n'annonce que le groupe, sans source. Or dans la plage SSM, un routeur ignore les abonnements sans source :

```
R4# show ip igmp groups 232.1.1.1
R4#
```

### Tâche 9

```
R4(config)# interface Ethernet0/0
R4(config-if)#  ip igmp version 3

R4# show ip igmp groups 232.1.1.1 detail
Interface:      Ethernet0/0
Group:          232.1.1.1
Flags:          SSM
Group mode:     INCLUDE
Last reporter:  10.4.10.10
  Source Address   Uptime    v3 Exp   CSR Exp   Fwd  Flags
  10.1.10.10       00:01:12  00:02:47  stopped   Yes  R

R4# show ip mroute 232.1.1.1
(10.1.10.10, 232.1.1.1), 00:01:12/00:02:47, flags: sTI
  Incoming interface: Ethernet0/1, RPF nbr 10.0.24.2
  Outgoing interface list:
    Ethernet0/0, Forward/Sparse, 00:01:12/00:02:47

R2# show ip mroute 232.1.1.1
(10.1.10.10, 232.1.1.1), 00:01:10/00:03:19, flags: sT
  Incoming interface: Ethernet0/1, RPF nbr 10.0.12.1
  Outgoing interface list:
    Ethernet0/3, Forward/Sparse, 00:01:10/00:03:19
```

Le **RP n'intervient pas** : aucune entrée (\*,G), aucun enregistrement. R4 connaît la source grâce à IGMPv3 (drapeau `I`) et envoie directement un *join* (S,G) vers elle. Le drapeau `s` signale un groupe SSM. R2 n'est sur le chemin que parce qu'il est sur le plus court chemin vers la source.

### Tâche 10

- En IGMPv2, RCV1 ne peut pas indiquer de source : R3 ignorerait l'abonnement dans la plage SSM (sauf avec le *SSM mapping*, qui associe une source à un groupe à partir d'une configuration statique ou du DNS).
- SSM construit **uniquement** l'arbre de la source, en suivant le RPF vers la source. Sans la route `ip mroute`, le *join* de R3 serait parti vers R1 par un lien sans PIM, et RCV1 n'aurait jamais rien reçu, même en IGMPv3.

## Partie 4 : pour l'examen

### Tâche 11

1. On garde les 23 bits de poids faible de l'adresse du groupe, derrière le préfixe `01:00:5e` : `239.1.1.1` donne **`01:00:5e:01:01:01`**. Les 5 bits de poids fort perdus font que 32 groupes partagent chaque adresse MAC, par exemple `224.1.1.1` ou `239.129.1.1`. Une carte réseau abonnée à l'un reçoit aussi l'autre, et doit filtrer elle-même.
2. Le commutateur écoute les rapports IGMP et ne transmet chaque groupe que sur les ports qui l'ont demandé (et vers les routeurs), au lieu de l'inonder comme un *broadcast*.
3. PIM bidir n'utilise que des arbres partagés, dans les deux sens, sans aucune entrée (S,G) : idéal pour les applications « tous vers tous » avec beaucoup de sources (visioconférence, marchés financiers). Sur chaque lien, un **DF** (*Designated Forwarder*), élu sur la meilleure route vers le RP, est seul à transmettre vers le RP.
4. MSDP permet à des RP d'échanger la liste de leurs sources actives (messages *Source-Active*) : entre domaines, ou à l'intérieur d'un domaine avec l'***anycast RP*** (plusieurs RP partagent la même adresse ; chaque routeur utilise le plus proche, MSDP les synchronise).

## Réponses aux questions d'entretien

1. Une seule copie par lien, quel que soit le nombre de récepteurs ; contrairement au *broadcast*, seuls les abonnés reçoivent, et le multicast traverse les routeurs.
2. L'arbre partagé passe par le RP, (\*,G), avec un état par groupe ; l'arbre de plus court chemin part de la source, (S,G), avec un état par source mais un chemin optimal.
3. Un paquet multicast n'est accepté que s'il arrive par l'interface menant à la source (ou au RP pour l'arbre partagé). Cela évite les boucles et les doublons.
4. Le RP est le point de rendez-vous entre sources et récepteurs en ASM. Le DR côté source enregistre la source auprès du RP ; le DR côté récepteurs envoie les *joins* vers le RP ou la source.
5. IGMPv3 permet de choisir les sources (INCLUDE, EXCLUDE). L'ASM (*Any-Source Multicast*) a besoin d'un RP pour découvrir les sources ; le SSM, non : le récepteur connaît la source.
6. Du récepteur vers la source : l'abonnement IGMP est-il connu (`show ip igmp groups`) ? Le *querier* et la version sont-ils bons ? Les voisins PIM sont-ils là ? Le RP est-il connu (`show ip pim rp mapping`) ? Le contrôle RPF vers le RP et vers la source est-il bon (`show ip rpf`) ? Les compteurs (`show ip mroute count`) montrent-ils des échecs RPF ? Le TTL est-il suffisant ?
