# Solution · Lab 4.06 · IPv6 de bout en bout

> Sorties abrégées, données à titre indicatif. Configurations complètes : [`configs/solution/`](configs/solution/).

## Partie 1 : le lien opérateur

### Tâche 1 : l'ACL IPv6

Une ACL IPv6 se termine implicitement par `permit icmp any any nd-na`, `permit icmp any any nd-ns`, puis `deny ipv6 any any`. Le `deny ipv6 any any log` explicite de l'état initial s'applique **avant** ces autorisations : R1 ne reçoit plus les sollicitations et annonces de voisin d'ISP (plus de résolution d'adresse), ni les annonces de routeur (plus d'adresse SLAAC ni de route par défaut), ni les réponses DHCPv6 (port 547 vers 546 : plus de délégation).

```
R1# show ipv6 access-list ACL6-WAN-IN
    permit tcp any any established sequence 10
    permit icmp any any echo-reply sequence 20
    deny ipv6 any any log (57 matches) sequence 30
```

ACL corrigée :

```
ipv6 access-list ACL6-WAN-IN
 deny ipv6 2001:DB8:A00::/48 any log
 permit icmp any any nd-na
 permit icmp any any nd-ns
 permit icmp any any router-advertisement
 permit icmp any any packet-too-big
 permit icmp any any time-exceeded
 permit icmp any any unreachable
 permit icmp any any parameter-problem
 permit icmp any any echo-reply
 permit udp any eq 547 any eq 546
 permit tcp any any established
 deny ipv6 any any log
```

`packet-too-big` est indispensable : IPv6 ne fragmente pas en route, la découverte de la MTU du chemin repose sur ce message. La première ligne rejette toute source de notre `/48` arrivant de l'extérieur.

Le client DHCPv6 a peut-être espacé ses tentatives : `clear ipv6 dhcp client Ethernet0/0` (ou `shutdown` / `no shutdown` sur l'interface) relance l'échange immédiatement.

### Tâche 2 : préfixe général

```
R1# show ipv6 general-prefix
IPv6 Prefix HQ-PD, acquired via DHCP PD
  2001:DB8:A00::/48 Valid lifetime 86400, preferred lifetime 43200
    Loopback0 (Address command)
    Ethernet0/1 (Address command)
```

`ipv6 address HQ-PD ::FF:0:0:0:1/64` combine le préfixe délégué et la partie locale : `2001:db8:a00:ff::1/64`. Si l'opérateur délègue un autre `/48`, les adresses de R1 suivent d'elles-mêmes. SW1, adressé à la main (`2001:db8:a00:ff::2`, SVI, pool DHCPv6, préfixes annoncés), ne suit pas : c'est la question de la tâche 7. Côté opérateur, le serveur DHCPv6 a installé une route vers le préfixe délégué, par l'adresse *link-local* de R1 (`show ipv6 route static` sur ISP).

## Partie 2 : le campus

### Tâche 3 : OSPFv3 et Router-ID

```
SW1#
%OSPFv3-4-NORTRID: Process OSPFv3-1-IPv6 could not pick a router-id, please configure manually
```

OSPFv3 garde un Router-ID sur 32 bits ; il le prend sur une adresse IPv4 du routeur. SW1 n'en a aucune : le processus ne démarre pas. Correction : `router-id 10.255.0.2` sous `router ospfv3 1`.

```
router ospfv3 1                ! R1
 address-family ipv6 unicast
  default-information originate
```

La route par défaut de R1 est installée par `ipv6 address autoconfig default` à partir de l'annonce de routeur d'ISP (prochain saut : son adresse *link-local*). Elle est dynamique : elle disparaît si ISP cesse d'annoncer. `default-information originate` (sans `always`) ne l'annonce que tant qu'elle existe.

### Tâche 4 : drapeaux M, O et A

| | VLAN 10 | VLAN 20 |
|---|---|---|
| Annonce de routeur (SW1) | O = 1, préfixe avec A = 1 | M = 1, préfixe avec A = 0 (`no-autoconfig`) |
| Adresse | SLAAC | DHCPv6 avec état (pool `SRV-V20`) |
| DNS, domaine | DHCPv6 sans état (pool `INFO-V10`) | DHCPv6 |
| Passerelle | Adresse *link-local* de SW1, par l'annonce de routeur | Idem |

Sur `Vlan20`, `ipv6 nd ra suppress all` supprime toutes les annonces, périodiques et sollicitées. SRV1 (`ipv6 address dhcp`) sollicite DHCPv6 de lui-même et obtient une adresse, mais DHCPv6 ne transporte pas de passerelle : sans annonce de routeur, SRV1 n'a pas de route par défaut. Correction : `no ipv6 nd ra suppress all` sur `Vlan20`.

```
SRV1# show ipv6 route ::/0
ND  ::/0 [2/0]
     via FE80::A8BB:CCFF:FE00:..., Ethernet0/0
```

### Tâche 5 : RA Guard et DHCPv6 Guard

`show ipv6` sur PC1 montre une adresse dans `2001:db8:bad::/64` et un second routeur ; `show ipv6 neighbors` sur SW1 et `show mac address-table` sur SW2 mènent à `Ethernet0/2` : ROGUE, un routeur oublié qui annonce son préfixe.

```
ipv6 nd raguard policy RA-HOTES             ! SW2
 device-role host
ipv6 nd raguard policy RA-ROUTEUR
 device-role router
ipv6 dhcp guard policy DHCP-CLIENTS
 device-role client
ipv6 dhcp guard policy DHCP-SERVEUR
 device-role server
interface range Ethernet0/1 - 3
 ipv6 nd raguard attach-policy RA-HOTES
 ipv6 dhcp guard attach-policy DHCP-CLIENTS
interface Ethernet0/0
 ipv6 nd raguard attach-policy RA-ROUTEUR
 ipv6 dhcp guard attach-policy DHCP-SERVEUR
```

Les ports d'accès ne laissent plus passer ni annonce de routeur ni réponse de serveur DHCPv6 ; le lien montant vers SW1 les laisse passer. Mais PC1 garde ce qu'il a appris : l'adresse en `2001:db8:bad::/64` reste valide jusqu'à la fin de sa durée de vie (30 jours par défaut), et ROGUE reste routeur par défaut 30 minutes. Il faut relancer la configuration de PC1 (`ip auto`) ou attendre. RA Guard a des limites connues : il ne voit pas une annonce cachée derrière des en-têtes d'extension ou fragmentée ; les versions récentes rejettent ces paquets suspects.

## Partie 3 : l'agence

### Tâche 6 : tunnel

R1 est en `tunnel mode gre ip` (protocole IP 47), BR en `tunnel mode ipv6ip` (protocole 41). Un tunnel point à point est `up/up` dès que sa destination est routable : aucun contrôle de l'autre extrémité. BR jette les paquets GRE de R1 et R1 les paquets 6in4 de BR. Correction : `tunnel mode ipv6ip` sur R1.

La MTU IPv6 d'un tunnel 6in4 est de 1480 octets (1500 moins l'en-tête IPv4), contre 1476 en GRE. OSPFv3 compare la MTU dans ses paquets DBD : avec deux modes différents, l'adjacence resterait bloquée en `EXSTART` même si l'encapsulation passait.

```
R1# show ospfv3 neighbor
Neighbor ID     Pri   State           Dead Time   Interface ID    Interface
10.255.0.2        1   FULL/DR         00:00:35    3               Ethernet0/1
10.255.0.3        0   FULL/  -        00:00:32    9               Tunnel0
```

### Tâche 7 : renumérotation (papier)

- **Délégation en cascade** : R1 délègue à son tour des `/64` (ou un `/56`) à SW1 par DHCPv6-PD ; SW1 numérote ses SVI avec un préfixe général. Tout suit le préfixe de l'opérateur, mais le plan d'adressage devient dynamique (ACL, DNS, supervision à adapter).
- **ULA et NPTv6** : adresses internes stables en `fd00::/8`, traduction de préfixe 1:1 sans état à la sortie. Interne stable, mais traduction (journalisation, applications qui embarquent l'adresse).
- **Préfixe PI** : un préfixe à soi, annoncé en BGP. Rien ne change jamais, mais il faut un RIR, un AS et du BGP.

Pour des postes seulement IPv6 vers des serveurs IPv4 : NAT64 (traduction avec état, préfixe `64:ff9b::/96`) et DNS64 (le DNS fabrique des enregistrements AAAA pour les noms qui n'ont qu'un A).

## Réponses aux questions d'entretien

1. M (*managed*) : les adresses viennent de DHCPv6 ; O (*other*) : les autres paramètres viennent de DHCPv6 ; A (*autonomous*, par préfixe) : SLAAC autorisé sur ce préfixe. Combinaisons courantes : A seul (SLAAC sans DNS, ou DNS par l'option RDNSS), A + O (SLAAC et DHCPv6 sans état), M sans A (DHCPv6 avec état).
2. Le choix du routeur est confié au Neighbor Discovery (annonces de routeur, préférences, durée de vie), qui sait détecter la disparition d'un routeur.
3. Un préfixe nommé, appris par délégation ou configuré, à partir duquel on construit des adresses ; quand le préfixe change, les adresses suivent.
4. NS et NA (résolution d'adresse), RS et RA (routeurs), *Packet Too Big* (découverte de la MTU), *Time Exceeded* et *Destination Unreachable* (diagnostic), et les messages DHCPv6 si l'on en dépend.
5. Le commutateur classe chaque port (hôte ou routeur) et rejette les annonces de routeur reçues sur les ports hôtes. Limites : en-têtes d'extension et fragmentation, attaques entre deux hôtes d'un même port, besoin d'une politique par port.
6. Le format des LSA et l'élection DR/BDR reposent sur un identifiant de 32 bits, hérité d'OSPFv2.
