# Solution du lab 4.22 · Multicast de couche 2, PIM bidirectionnel, chemins multiples et PIMv6

Configurations complètes : [`configs/solution/`](configs/solution/). Les sorties ci-dessous sont abrégées ; les minuteurs et compteurs varient.

## Partie 1 : ce que voit le switch

### Tâche 1

```
SW1#show ip igmp snooping groups
Vlan      Group                    Type        Version     Port List
1         239.10.1.1               igmp        v2          Et0/0, Et0/1, Et0/2
1         239.100.1.1              igmp        v2          Et0/0, Et0/2
1         239.200.1.1              igmp        v2          Et0/0, Et0/3
SW1#show ip igmp snooping mrouter
Vlan    ports
----    -----
   1    Et0/0(dynamic)
```

Le port `Et0/0` figure dans toutes les listes : c'est le port *mrouter*, appris dynamiquement parce que le switch y a vu des **hellos PIM** et des **requêtes IGMP** venant de R3. Le switch y envoie tous les rapports (pour que le routeur les reçoive) et tout le trafic multicast émis dans le VLAN (pour que le routeur puisse le router).

Sans snooping (`no ip igmp snooping vlan 1`), le switch traite `239.10.1.1` comme une diffusion : RCV3 reçoit le flux alors qu'il n'est pas abonné (`packets input` augmente au rythme du ping). C'est la raison d'être du snooping : limiter le multicast aux ports qui l'ont demandé.

### Tâche 2

Après `no ip igmp join-group`, l'hôte envoie un message *Leave* (IGMPv2). Par défaut, le switch ne retire pas le port tout de suite : il transmet le *Leave* au routeur, qui envoie une requête spécifique au groupe (`group-specific query`), et attend les réponses pendant le *last member query interval* (1 s, répété deux fois). Si personne ne répond, le port est retiré : environ 2 à 3 secondes.

```
SW1(config)#ip igmp snooping vlan 1 immediate-leave
```

Avec le *fast leave*, le port est retiré **dès le Leave**, sans question. Dangereux quand plusieurs hôtes partagent un port (hub, téléphone avec PC derrière, machine virtuelle) : le départ d'un seul coupe les autres. À réserver aux ports qui n'ont qu'un hôte.

## Partie 2 : l'îlot sans routeur

### Tâche 3

Au départ, SW2 a vu le rapport initial de H2 (envoyé à l'abonnement) et créé l'entrée `239.20.1.1 → Et0/2`. Mais une entrée de snooping expire si elle n'est pas rafraîchie par un rapport, et les rapports sont des **réponses à des requêtes générales**, que seul un routeur (ou un querier) envoie. Sur l'îlot, personne n'en envoie :

```
SW2#show ip igmp snooping querier
Vlan      IP Address               IGMP Version   Port
-------------------------------------------------------------
(vide)
SW2#show ip igmp snooping groups
(vide, après expiration)
```

Sans entrée et avec le snooping actif, le switch ne connaît aucun port abonné : il jette le flux (comportement d'IOS sur ce point : le multicast inconnu n'est envoyé que vers les ports mrouter, et il n'y en a pas non plus). H2 ne répond plus.

### Tâche 4

```
SW2(config)#ip igmp snooping querier
SW2(config)#ip igmp snooping querier address 192.168.20.254
SW2(config)#ip igmp snooping querier query-interval 60
SW2#show ip igmp snooping querier
Vlan      IP Address               IGMP Version   Port
-------------------------------------------------------------
1         192.168.20.254           v2             Switch
```

Le switch envoie désormais les requêtes générales ; H2 y répond ; l'entrée reste vivante. Une requête IGMP est un paquet IP : il lui faut une adresse source. IOS prend celle de l'interface VLAN si elle existe, sinon celle donnée par la commande `address` ; sans aucune des deux, le querier ne démarre pas. Si deux querier coexistent sur le segment, l'élection IGMP s'applique : **la plus petite adresse IP gagne**, l'autre se tait (`show ip igmp snooping querier` le montre en *Non-Querier*). On choisit donc l'adresse du querier en connaissance de cause : un querier à `0.0.0.0` gagnerait contre tout le monde, y compris un vrai routeur.

## Partie 3 : filtrer et limiter

### Tâche 5

```
R3(config)#ip access-list standard ACL-IGMP-AUTORISES
R3(config-std-nacl)# permit 239.10.0.0 0.0.255.255
R3(config-std-nacl)# permit 239.100.0.0 0.0.255.255
R3(config-std-nacl)# deny any log
R3(config)#interface Ethernet0/2
R3(config-if)# ip igmp access-group ACL-IGMP-AUTORISES
R3#show ip igmp groups
IGMP Connected Group Membership
Group Address    Interface      Uptime    Expires   Last Reporter
239.10.1.1       Ethernet0/2    00:40:12  00:02:48  10.3.30.12
239.100.1.1      Ethernet0/2    00:40:12  00:02:51  10.3.30.12
```

`239.200.1.1` a disparu de la table du routeur (le rapport est refusé, et l'entrée existante expire), et `%SEC-6-IPACCESSLOGS` apparaît à chaque rapport refusé. Ce filtre ne protège que le **routeur** : si une source de `239.200.1.1` existait dans le VLAN lui-même, le switch continuerait de livrer le flux à RCV3, puisque le snooping a enregistré son rapport. Pour filtrer au plus près, il faut un profil de filtrage sur le port du switch (`ip igmp profile` + `ip igmp filter`, quand la plateforme le propose) ou une ACL de couche 2.

### Tâche 6

```
R3(config-if)# ip igmp limit 20
R3#show ip igmp interface Ethernet0/2 | include limit|states
  Interface IGMP State Limit : 20 active out of 20 max
```

Au-delà de 20 états, les nouveaux rapports sont ignorés (compteur de *Interface IGMP State Limit* à son maximum, et les groupes supplémentaires n'apparaissent pas dans `show ip igmp groups`). Le filtre répond à « quels groupes », la limite à « combien » : un poste qui s'abonne à 500 groupes autorisés passerait le filtre et épuiserait quand même la mémoire et les arbres PIM. Il faut les deux. La limite existe aussi en global (`ip igmp limit` sans interface) pour protéger le routeur entier.

### Tâche 7

```
R3(config-if)# ip igmp version 3
```

Un rapport IGMPv2 est envoyé **à l'adresse du groupe** (`239.10.1.1`) et contient un seul groupe. Un rapport IGMPv3 est envoyé à `224.0.0.22`, contient plusieurs enregistrements de groupes, et pour chacun un **mode de filtrage** (`INCLUDE` ou `EXCLUDE`) et une liste de sources. C'est cette liste de sources qui permet au SSM : l'hôte dit « je veux `232.1.1.1` **depuis** `10.1.10.10` », et le routeur construit directement l'arbre `(S,G)` sans passer par un RP. L'ASM n'a pas besoin de cette information ; IGMPv2 lui suffit. Le DR traduit les deux versions, mais si un seul hôte v2 est présent sur le segment, le routeur retombe en compatibilité v2 pour ce groupe.

## Partie 4 : PIM bidirectionnel

### Tâche 8

En PIM-SM, chaque source d'un groupe crée un état `(S,G)` : 50 postes émetteurs sur 10 groupes, c'est jusqu'à 500 états `(S,G)` sur le RP, sur chaque routeur du chemin, et 500 arbres à maintenir (registres, bascules SPT, minuteurs). En bidir, il n'existe que des états `(*,G)` : 10, quel que soit le nombre de sources. Le trafic d'une source remonte **nativement** vers le RP par l'arbre partagé (pas de message *Register*, pas d'encapsulation), puis redescend par le même arbre. Pour éviter les boucles sur un arbre parcouru dans les deux sens, chaque segment élit un **DF** (*designated forwarder*) : le routeur qui a la meilleure métrique vers le RP, seul autorisé à remonter le trafic de ce segment vers le RP et à y redescendre celui du RP.

### Tâche 9

Sur les trois routeurs :

```
ip pim bidir-enable
ip access-list standard ACL-GROUPES-BIDIR
 permit 239.100.0.0 0.0.255.255
ip pim rp-address 10.0.255.1 ACL-GROUPES-BIDIR bidir
```

```
R1#show ip pim rp mapping
Group(s): 239.10.0.0/16, Static
    RP: 10.0.255.1 (?)
Group(s): 239.100.0.0/16, Static, Bidir Mode
    RP: 10.0.255.1 (?)
R1#show ip mroute 239.100.1.1
(*, 239.100.1.1), 00:03:10/00:02:50, RP 10.0.255.1, flags: BC
  Bidir-Upstream: Loopback0, RPF nbr: 10.0.255.1
  Outgoing interface list:
    Ethernet0/1, Forward/Sparse, ...
    Loopback0, Bidir-Upstream/Sparse, ...
R3#show ip pim interface df
Interface          RP               DF Winner        Metric     Uptime
Ethernet0/0        10.0.255.1       10.0.13.1        0          ...
Ethernet0/1        10.0.255.1       10.0.23.1        11         ...
Ethernet0/2        10.0.255.1       10.3.30.1        21         ...
```

Le drapeau `B` marque l'entrée bidir ; l'interface *Bidir-Upstream* est celle qui mène au RP (sur R1, le RP lui-même, d'où Loopback0). Sur `10.0.13.0/30`, le DF est R1 (`10.0.13.1`) avec une métrique 0 : le RP est sa propre Loopback. Sur `10.0.23.0/30`, R2 gagne contre R3 (métrique 11 contre 21 : R3 passe par un lien à coût 20). Sur le VLAN des postes, R3 est seul candidat.

### Tâche 10

Pour `239.10.1.1` (ASM), R1 montre une entrée `(*, 239.10.1.1)` **et** une entrée `(10.1.10.10, 239.10.1.1)` avec le drapeau `T` (SPT) : la source a été enregistrée, l'arbre source construit. Pour `239.100.1.1`, seule l'entrée `(*, G)` existe : c'est toute l'économie du mode bidir.

Si un routeur n'a pas `ip pim bidir-enable`, il ne participe pas à l'élection du DF et traite le groupe en sparse mode classique : il envoie des *Register* que le RP bidir ignore, ou crée des états `(S,G)` orphelins. Résultat : le flux ne passe pas à travers lui, et les journaux des voisins signalent des messages bidir non compris. La règle : **tous** les routeurs du domaine, ou aucun.

## Partie 5 : le choix du voisin RPF

### Tâche 11

```
R3#show ip route 10.1.10.10
Routing entry for 10.1.10.0/24
  Known via "ospf 1", distance 110, metric 30
  ...
  * 10.0.23.1, from 10.0.255.1, via Ethernet0/1
    10.0.13.1, from 10.0.255.1, via Ethernet0/0
R3#show ip rpf 10.1.10.10
RPF information for ? (10.1.10.10)
  RPF interface: Ethernet0/1
  RPF neighbor: ? (10.0.23.1)
  RPF route/mask: 10.1.10.0/24
  RPF type: unicast (ospf 1)
```

Deux chemins de coût égal. Sans option, PIM choisit le voisin RPF à l'**adresse IP la plus élevée** parmi les prochains sauts : `10.0.23.1` (R2) gagne contre `10.0.13.1` (R1). Toutes les sources passent par R2 ; le lien R1–R3 ne porte aucun multicast.

### Tâche 12

```
R3(config)#ip multicast multipath s-g-hash basic
```

Le voisin RPF est désormais choisi par un hachage de la source et du groupe : des flux différents se répartissent entre les deux chemins. Pour **cette** source et ce groupe, le hachage peut très bien retomber sur R2 ; on le constate avec une seconde source ou un autre groupe. `s-g-hash basic` hache `(S,G)` ; `s-g-hash next-hop-based` ajoute l'adresse du prochain saut au calcul, ce qui donne une meilleure répartition et évite qu'un changement du nombre de chemins ne redistribue tous les flux. Sans mot-clé (`ip multicast multipath` seul), le hachage ne porte que sur la source.

### Tâche 13

```
R3(config)#ip mroute 10.1.10.10 255.255.255.255 10.0.23.1
R3#show ip rpf 10.1.10.10
  RPF interface: Ethernet0/1
  RPF neighbor: ? (10.0.23.1)
  RPF route/mask: 10.1.10.10/32
  RPF type: multicast (static)
R3#traceroute 10.1.10.10
  1 10.0.13.1 ... ou 10.0.23.1 (partage de charge unicast inchangé)
```

Une route multicast statique ne touche qu'au contrôle RPF : l'unicast continue de suivre OSPF. Sa distance administrative par défaut est 0, pour qu'elle l'emporte sur toute route unicast (connectée comprise) : c'est bien ce qu'on veut quand on écrit « pour le multicast, la source est de ce côté ». On peut lui donner une distance plus élevée pour n'en faire qu'un secours.

## Partie 6 : IPv6

### Tâche 14

```
R1(config)#ipv6 multicast-routing
R1#show ipv6 pim interface
Interface          PIM   Nbr   Hello  DR
                         Count Intvl  Prior
Ethernet0/0        on    1     30     1
...
```

En IPv6, `ipv6 multicast-routing` active **PIM sur toutes les interfaces IPv6** et MLD avec. Il n'y a pas d'équivalent de `ip pim sparse-mode` interface par interface (on désactive au besoin avec `no ipv6 pim`). Les voisins PIM apparaissent immédiatement, identifiés par leur adresse de lien local.

### Tâche 15

```
RCV1(config-if)#ipv6 mld join-group ff08::1
R3#show ipv6 mld groups
MLD Connected Group Membership
Group Address      Interface      Uptime    Expires
FF08::1            Ethernet0/2    00:01:02  00:03:17
R3#show ipv6 mld interface Ethernet0/2
  MLD is enabled on interface
  Current MLD version is 2
  MLD query interval is 125 seconds
  MLD querier is FE80::..., ...
```

MLD est à IPv6 ce qu'IGMP est à IPv4 : MLDv1 ≈ IGMPv2, MLDv2 ≈ IGMPv3 (sources, SSM). IOS démarre en MLDv2 ; `ipv6 mld version 2` le fixe explicitement. Le filtre : `ipv6 access-list ACL6-MLD-AUTORISES` (`permit ipv6 any ff08::/16`, `deny ipv6 any any log`) appliquée par `ipv6 mld access-group`. Dans une ACL de filtrage MLD, c'est la **destination** qui est comparée au groupe.

### Tâche 16

Sur R1 (et symétriquement R2) :

```
interface Loopback99
 ipv6 address 2001:db8:ffff::99/128
 ipv6 ospf 1 area 0
!
ipv6 access-list ACL6-GROUPES-ASM
 permit ipv6 any ff08::/16
ipv6 pim rp-address 2001:db8:ffff::99 ACL6-GROUPES-ASM
ipv6 pim anycast-rp 2001:db8:ffff::99 2001:db8:ffff::1
ipv6 pim anycast-rp 2001:db8:ffff::99 2001:db8:ffff::2
```

Sur R3, seule la ligne `ipv6 pim rp-address` (avec l'ACL). R3 joint le RP « le plus proche » selon OSPFv3 : R1 (coût 20 par le lien direct, 20 par R2 : les deux, en fait, selon le hachage).

```
R1#show ipv6 pim anycast-rp
Anycast RP Peers For 2001:DB8:FFFF::99   Last Register/Register-Stop received
  2001:DB8:FFFF::1
  2001:DB8:FFFF::2                        00:00:12/00:00:12
```

En IPv4, deux RP anycast ne connaissent chacun que « leurs » sources : il faut MSDP pour qu'ils s'échangent les annonces de sources actives (lab 4.05). En IPv6, PIM lui-même règle le problème (RFC 4610) : un RP qui reçoit un *Register* le **retransmet aux autres membres** de l'ensemble anycast, qui créent l'état `(S,G)` comme s'ils l'avaient reçu directement. D'où la liste des membres sur chaque RP, lui compris (sinon il ne reconnaît pas son propre rôle).

Quand Loopback99 de R1 tombe, OSPFv3 retire sa route hôte ; les *Join* de R3 convergent vers R2 en quelques secondes, et le flux reprend : `ping ff08::1` depuis SRC récupère les réponses de RCV1 et RCV2 après une brève coupure.

### Tâche 17

L'équivalent est **MLD snooping** (`ipv6 mld snooping` sur les plateformes qui le proposent), avec un querier MLD. Une requête MLD est envoyée depuis l'**adresse de lien local** de l'émetteur (obligatoire : les requêtes avec une autre source sont ignorées par la RFC 3810). Un switch a toujours une adresse de lien local sur son interface VLAN dès qu'IPv6 y est activé, même sans adresse globale : il peut donc être querier sans plan d'adressage IPv6 particulier. Remarque : MLD est transporté dans ICMPv6, et beaucoup d'équipements filtrent ICMPv6 trop largement ; c'est la première cause de multicast IPv6 « qui ne marche pas ».

## Réponses aux questions d'entretien

1. Il écoute les rapports et les requêtes IGMP pour n'envoyer un groupe multicast que vers les ports qui l'ont demandé (et vers les ports routeur). Sur un VLAN sans routeur, personne n'envoie de requêtes : les entrées expirent et le trafic est coupé. Il faut un querier, ou désactiver le snooping dans ce VLAN.
2. Envoyer les requêtes générales qui font répondre les hôtes et entretiennent les tables (routeurs et switchs). Par défaut, c'est le routeur PIM du segment qui a la plus petite adresse IP ; sans routeur, un switch peut jouer ce rôle.
3. `ip igmp access-group` (quels groupes) et `ip igmp limit` (combien d'états) sur l'interface du routeur ; sur le switch, un profil de filtrage IGMP sur les ports d'accès, et le snooping.
4. Quand beaucoup de sources parlent à beaucoup de récepteurs sur les mêmes groupes (collaboration, marchés financiers) : un seul arbre partagé par groupe, pas d'états `(S,G)`, pas de registres. Le DF est le routeur élu sur chaque segment pour remonter le trafic vers le RP, sur la base de la métrique unicast vers le RP.
5. Par défaut, le voisin de plus haute adresse IP ; avec `ip multicast multipath`, un hachage de la source (et du groupe) répartit les flux. Pour forcer un chemin multicast sans toucher à l'unicast : `ip mroute`.
6. MLD remplace IGMP (dans ICMPv6, source de lien local), PIM s'active globalement sur toutes les interfaces, le RP peut être statique, BSR ou embarqué dans l'adresse du groupe, et l'anycast RP se fait en PIM natif (RFC 4610) sans MSDP.
