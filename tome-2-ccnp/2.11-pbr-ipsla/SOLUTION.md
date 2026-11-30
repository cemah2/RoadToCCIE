# Solution · Lab 2.11 · Deux opérateurs : IP SLA, routes suivies, NAT par route map et PBR

> Sorties abrégées, données à titre indicatif.

## Partie 1 : basculement de la route par défaut

### Tâche 1

Une route statique reste installée tant que son prochain saut est joignable **localement**, c'est-à-dire tant que l'interface de sortie est *up*. Une panne chez l'opérateur, au-delà de son routeur, ne change rien à l'état du lien de R1 : la route reste, et le trafic part dans un trou noir.

`8.8.8.8` est une **cible utilisée par les utilisateurs**. Pour que la sonde mesure vraiment l'opérateur A, il faudra l'épingler sur cet opérateur avec une route hôte (tâche 3). Si la cible est `8.8.8.8`, les utilisateurs ne joindront plus `8.8.8.8` que par l'opérateur A, même quand il est en panne. On utilise une cible **dédiée** à la supervision : ici `192.0.2.1` ; en production, une adresse de l'opérateur ou un service public stable, réservé à cet usage.

### Tâche 2

```
R1(config)# ip sla 1
R1(config-ip-sla)#  icmp-echo 192.0.2.1
R1(config-ip-sla-echo)#   frequency 5
R1(config)# ip sla schedule 1 life forever start-time now
R1(config)# track 1 ip sla 1 reachability
R1(config-track)#  delay down 10 up 30
R1(config)# no ip route 0.0.0.0 0.0.0.0 203.0.113.1
R1(config)# ip route 0.0.0.0 0.0.0.0 203.0.113.1 track 1
R1(config)# ip route 0.0.0.0 0.0.0.0 198.51.100.1 250
```

La route vers l'opérateur B, de distance 250, n'est installée que si la route principale disparaît : c'est une **route flottante**.

### Tâche 3

Opérateur A coupé en amont :

```
R1#
%TRACK-6-STATE: 1 ip sla 1 reachability Up -> Down
(la route par défaut bascule vers 198.51.100.1)
... 30 s plus tard
%TRACK-6-STATE: 1 ip sla 1 reachability Down -> Up
(la route par défaut revient vers 203.0.113.1)
... 10 à 15 s plus tard
%TRACK-6-STATE: 1 ip sla 1 reachability Up -> Down
```

La sonde suit la table de routage. Dès que la route par défaut passe par l'opérateur B, la sonde vers `192.0.2.1` part par l'opérateur B, avec l'adresse de e0/2, et **réussit**. L'objet 1 remonte, la route principale revient, la sonde repart par l'opérateur A et échoue : le routage **oscille** indéfiniment, avec une coupure à chaque cycle.

Deux corrections complémentaires :

```
R1(config)# ip route 192.0.2.1 255.255.255.255 203.0.113.1
R1(config)# ip sla 1
R1(config-ip-sla)#  icmp-echo 192.0.2.1 source-interface Ethernet0/1
```

- La **route hôte** épingle la cible sur l'opérateur A : la sonde ne peut plus emprunter un autre chemin tant que e0/1 est *up*.
- L'**adresse source** `203.0.113.2` appartient à l'opérateur A : si la sonde sortait malgré tout par l'opérateur B (lien e0/1 tombé, route hôte retirée), la réponse reviendrait vers l'opérateur A, ou serait rejetée par l'opérateur B (filtrage anti-usurpation). La sonde ne peut réussir que si l'opérateur A fonctionne.

L'objet 1 reste *down* tant que la panne dure.

### Tâche 4

```
ip sla 2
 icmp-echo 192.0.2.2 source-interface Ethernet0/2
  frequency 5
ip sla schedule 2 life forever start-time now
track 2 ip sla 2 reachability
 delay down 10 up 30
ip route 192.0.2.2 255.255.255.255 198.51.100.1
```

## Partie 2 : NAT selon l'opérateur

### Tâche 5

Le PAT actuel ne traduit que vers l'interface e0/1. Quand le trafic sort par e0/2, il n'est pas traduit : les paquets partent avec une source privée `192.168.10.10`, que l'opérateur B jette. De plus, e0/2 n'est pas `ip nat outside`.

```
R1(config)# no ip nat inside source list LAN interface Ethernet0/1 overload
R1(config)# route-map NAT-ISPA permit 10
R1(config-route-map)#  match ip address LAN
R1(config-route-map)#  match interface Ethernet0/1
R1(config)# route-map NAT-ISPB permit 10
R1(config-route-map)#  match ip address LAN
R1(config-route-map)#  match interface Ethernet0/2
R1(config)# ip nat inside source route-map NAT-ISPA interface Ethernet0/1 overload
R1(config)# ip nat inside source route-map NAT-ISPB interface Ethernet0/2 overload
R1(config)# interface Ethernet0/2
R1(config-if)#  ip nat outside

R1# show ip nat translations
Pro Inside global      Inside local       Outside local      Outside global
icmp 203.0.113.2:1     192.168.10.10:1    8.8.8.8:1          8.8.8.8:1
icmp 198.51.100.2:1    192.168.20.10:1    8.8.8.8:1          8.8.8.8:1
```

`match interface` dans une *route map* de NAT désigne l'interface de **sortie** choisie par le routage (ou par PBR). Pense à vider les traductions existantes (`clear ip nat translation *`) après une bascule : une traduction établie continue d'utiliser l'ancienne adresse jusqu'à son expiration.

## Partie 3 : PBR

### Tâche 6

```
ip access-list extended PBR-INVITES
 permit ip 192.168.20.0 0.0.0.255 any
route-map PBR-LAN permit 10
 match ip address PBR-INVITES
 set ip next-hop verify-availability 198.51.100.1 10 track 2
interface Ethernet0/3
 ip policy route-map PBR-LAN

PC2> trace 8.8.8.8
 1   192.168.20.254
 2   198.51.100.1
 3   100.64.2.2
```

PBR s'applique au trafic qui **entre** par l'interface. `verify-availability … track 2` : le prochain saut n'est utilisé que si l'objet 2 est *up* ; sinon, le paquet est routé normalement.

### Tâche 7

PC2 ne joint plus PC1 : **tout** le trafic des invités est envoyé à l'opérateur B, y compris celui destiné au LAN des utilisateurs. On exclut le trafic interne avec une ligne `deny`, qui signifie « routage normal » dans une ACL de PBR :

```
ip access-list extended PBR-INVITES
 deny   ip 192.168.20.0 0.0.0.255 192.168.0.0 0.0.255.255
 permit ip 192.168.20.0 0.0.0.255 any
```

(Que les invités puissent joindre les utilisateurs est un autre problème, de sécurité celui-là : une ACL de trafic, ou une VRF, lab 2.12.)

### Tâche 8

```
ip access-list extended PBR-SAUVEGARDE
 permit ip 192.168.10.0 0.0.0.255 host 9.9.9.9
route-map PBR-LAN permit 20
 match ip address PBR-SAUVEGARDE
 set ip next-hop verify-availability 198.51.100.1 10 track 2
interface Ethernet0/0
 ip policy route-map PBR-LAN
```

Le trafic qui ne correspond à aucune séquence de la *route map* est routé normalement. Une seule *route map* sert aux deux interfaces.

### Tâche 9

- `set ip next-hop` : prochain saut imposé, utilisé tant qu'il est dans une table ARP ou CDP ; s'il disparaît, routage normal. Aucune détection d'une panne en amont.
- `set ip next-hop verify-availability <ip> <seq> track <n>` : utilisé seulement si l'objet de suivi est *up* ; on peut en lister plusieurs, par ordre de préférence.
- `set ip default next-hop` : utilisé **seulement si la table de routage n'a pas de route** pour la destination (la route par défaut ne compte pas). C'est un « défaut » propre à la politique.

Le trafic généré par R1 n'entre par aucune interface : `ip policy` ne le voit pas. Il faut `ip local policy route-map` pour lui appliquer une politique.

## Partie 4 : recette des pannes

### Tâche 10

| Situation | PC1 → `8.8.8.8` | PC1 → `9.9.9.9` | PC2 → `8.8.8.8` |
|---|---|---|---|
| Nominal | Opérateur A | Opérateur B (PBR) | Opérateur B (PBR) |
| Opérateur A coupé en amont | Opérateur B (route flottante) | Opérateur B | Opérateur B |
| Opérateur B coupé en amont | Opérateur A | Opérateur A (repli PBR) | Opérateur A (repli PBR) |

- **Bascule** : jusqu'à 5 s pour que la sonde échoue (fréquence), puis 10 s de `delay down` : 10 à 15 s de coupure. Il faut ensuite que de nouvelles traductions NAT soient créées.
- **Retour** : 30 s de `delay up` après la première sonde réussie. Ce délai évite d'osciller sur une ligne instable, et laisse le temps à l'opérateur de se stabiliser.

## Réponses aux questions d'entretien

1. Avec une sonde de bout en bout (IP SLA) vers une cible située au-delà de l'opérateur, épinglée sur cet opérateur, et un objet de suivi qui pilote la route.
2. Une route statique avec une distance administrative plus élevée que la route principale : elle n'est installée que si la principale disparaît.
3. Parce qu'il faut traduire vers l'adresse de l'opérateur **de sortie** : avec une seule règle liée à une interface, le trafic qui sort par l'autre opérateur n'est pas traduit, ou l'est avec la mauvaise adresse.
4. À choisir le chemin selon d'autres critères que la destination : source, application, marquage. Limites : configuration statique, difficile à faire évoluer et à dépanner ; seulement sur le trafic entrant (sauf politique locale) ; sur les plateformes modestes, traitement parfois plus coûteux.
5. Elle conditionne l'utilisation d'un prochain saut à l'état d'un objet de suivi, avec repli sur le saut suivant ou sur le routage normal.
6. Pour éviter qu'une perte de quelques paquets ne fasse basculer le trafic, et qu'un lien instable ne provoque des oscillations en rafale.
