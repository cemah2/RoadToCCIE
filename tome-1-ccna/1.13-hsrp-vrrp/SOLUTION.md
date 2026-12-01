# Solution · Lab 1.13 · Redondance de passerelle : HSRP et VRRP

> Sorties abrégées, données à titre indicatif.

Configurations finales : [R1](configs/solution/R1.cfg) et [R2](configs/solution/R2.cfg).

## Partie 1 : HSRP sur le VLAN 10

### Tâche 1

Personne ne porte l'adresse `192.168.10.254` : la requête ARP de PC1 reste sans réponse. Avec `.1` comme passerelle, PC1 fonctionnerait… jusqu'à la panne de R1. R2 a beau être en état de marche, les postes ne s'en servent pas : la passerelle est un **point unique de défaillance**.

### Tâche 2

```
R1(config)# interface Ethernet0/0.10
R1(config-subif)#  standby version 2
R1(config-subif)#  standby 10 ip 192.168.10.254
R1(config-subif)#  standby 10 priority 110
R1(config-subif)#  standby 10 preempt

R2(config)# interface Ethernet0/0.10
R2(config-subif)#  standby version 2
R2(config-subif)#  standby 10 ip 192.168.10.254
R2(config-subif)#  standby 10 preempt
```

```
R1# show standby brief
                     P indicates configured to preempt.
                     |
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Et0/0.10    10   110 P Active  local           192.168.10.2    192.168.10.254

PC1> arp
00:00:0c:9f:f0:0a  192.168.10.254 expires in 115 seconds
```

`0000.0C9F.F00A` est la **MAC virtuelle** d'HSRPv2 : `0000.0C9F.F` + numéro de groupe en hexadécimal (10 = `00A`). En HSRPv1, c'est `0000.0C07.ACxx`. Le routeur actif répond aux requêtes ARP pour l'adresse virtuelle avec cette MAC. En cas de bascule, le nouveau routeur actif reprend la même MAC et envoie un ARP gratuit pour mettre à jour les tables des switchs. Le cache ARP des postes reste valide.

### Tâche 3

```
R1(config-subif)# standby 10 authentication md5 key-string Hsrp!Lab
%HSRP-4-BADAUTH: Bad authentication from 192.168.10.2, group 10, remote state Standby
```

Tant que R2 n'a pas la même clé, chaque routeur ignore les messages de l'autre. **Les deux se déclarent actifs**, deux équipements répondent pour la même adresse, et le switch voit la MAC virtuelle sur deux ports. Il faut donc configurer l'authentification rapidement sur les deux routeurs, ou pendant une fenêtre de maintenance.

### Tâche 4

```
R1(config)# interface Ethernet0/0
R1(config-if)#  shutdown
```

Avec les minuteries par défaut (*hello* 3 s, *hold* 10 s), R2 devient actif après 10 s au plus : **4 à 5 pings perdus** (VPCS pingue toutes les secondes, avec un délai d'attente de 2 s). Au retour de R1, sa priorité 110 et la préemption lui font **reprendre immédiatement** le rôle actif.

### Tâche 5

```
R1(config-subif)# standby 10 timers 1 3
R1(config-subif)# standby 10 preempt delay minimum 30
R2(config-subif)# standby 10 timers 1 3
```

La bascule se fait en 3 s au plus : **2 pings perdus environ**. Au retour de R1, R2 reste actif pendant 30 s, puis R1 reprend la main. Ce délai laisse à R1 le temps de rétablir ses adjacences OSPF avant de recevoir du trafic. Sinon, il recevrait du trafic qu'il ne sait pas encore router.

> Les deux routeurs doivent avoir les mêmes minuteries. Sinon, le routeur en attente utilise celles qu'il apprend du routeur actif.

### Tâche 6

Sans suivi, après la coupure du lien R1–R3, R1 reste actif : PC1 envoie son trafic à R1, qui **n'a plus aucune route vers `198.51.100.1`** (il n'a pas d'adjacence OSPF avec R2 : les sous-interfaces LAN sont passives). C'est un **trou noir**.

```
R1(config)# track 1 interface Ethernet0/1 line-protocol
R1(config)# interface Ethernet0/0.10
R1(config-subif)#  standby 10 track 1 decrement 20

%TRACK-6-STATE: 1 interface Et0/1 line-protocol Up -> Down
%HSRP-5-STATECHANGE: Ethernet0/0.10 Grp 10 state Active -> Speak

R1# show standby Ethernet0/0.10 | include Priority|Track
  Priority 90 (configured 110)
    Track object 1 state Down decrement 20
```

R1 passe à 90. R2 (100), qui préempte, devient actif. Au rétablissement, R1 remonte à 110 et reprend la main après le délai de 30 s.

## Partie 2 : VRRP sur le VLAN 20

### Tâche 7

```
R2(config)# track 2 interface Ethernet0/1 line-protocol
R2(config)# fhrp version vrrp v3
R2(config)# interface Ethernet0/0.20
R2(config-subif)#  vrrp 20 address-family ipv4
R2(config-if-vrrp)#   address 192.168.20.254 primary
R2(config-if-vrrp)#   priority 110
R2(config-if-vrrp)#   track 2 decrement 20

R1(config)# fhrp version vrrp v3
R1(config)# interface Ethernet0/0.20
R1(config-subif)#  vrrp 20 address-family ipv4
R1(config-if-vrrp)#   address 192.168.20.254 primary
```

**Aucune commande à ajouter** : la préemption est **activée par défaut** en VRRP, contrairement à HSRP.

```
R2# show vrrp brief
  Interface          Grp  A-F Pri  Time Own Pre State   Master addr/Group addr
  Et0/0.20            20 IPv4 110     0  N   Y  MASTER  192.168.20.2(local) 192.168.20.254

PC2> arp
00:00:5e:00:01:14  192.168.20.254 expires in 117 seconds
```

MAC virtuelle VRRP : `0000.5E00.01` + numéro de groupe (20 = `14`).

### Tâche 8

```
PC1> trace 198.51.100.1
 1   192.168.10.1   0.9 ms
 2   198.51.100.1   1.6 ms
PC2> trace 198.51.100.1
 1   192.168.20.2   0.8 ms
 2   198.51.100.1   1.5 ms
```

Le premier saut affiché est l'adresse **réelle** du routeur actif ou maître (c'est lui qui renvoie l'ICMP *time exceeded*) : R1 pour le VLAN 10, R2 pour le VLAN 20. Chaque routeur porte un VLAN et sert de secours pour l'autre.

### Tâche 9

```
R2(config)# interface Ethernet0/1
R2(config-if)#  shutdown
R3(config)# interface Ethernet0/2
R3(config-if)#  shutdown

R2# show vrrp brief
  Et0/0.20            20 IPv4  90     0  N   Y  BACKUP  192.168.20.1 192.168.20.254
```

R2 tombe à 90, R1 (100) devient maître. Après le rétablissement, R2 remonte à 110 et redevient maître aussitôt, puisque VRRP n'a pas de délai de préemption par défaut.

## Partie 3 : synthèse

### Tâche 10

| | HSRPv2 | VRRPv3 |
|---|---|---|
| États | Initial, Learn, Listen, Speak, **Standby**, **Active** | Initialize, **Backup**, **Master** |
| Adresse multicast et transport | `224.0.0.102`, UDP 1985 | `224.0.0.18`, protocole IP 112 |
| MAC virtuelle | `0000.0C9F.Fxxx` | `0000.5E00.01xx` |
| Préemption par défaut | Non | Oui |
| Adresse virtuelle = adresse d'une interface | Non | Oui : le routeur propriétaire (*owner*) a la priorité 255 |
| Norme | Propriétaire Cisco (RFC 2281, informative) | Norme IETF (RFC 5798) |

### Tâche 11

`write memory` (ou `copy running-config startup-config`) sur chaque équipement modifié, puis **Export CFG** dans EVE pour qu'un Wipe te rende cet état final.

## Réponses aux questions d'entretien

1. À fournir aux postes une **passerelle par défaut toujours disponible**, alors qu'ils ne savent en utiliser qu'une, configurée statiquement ou par DHCP.
2. L'adresse IP **et** la MAC virtuelles restent les mêmes : seul le routeur qui les porte change. Un ARP gratuit met à jour les tables des switchs.
3. HSRP ne préempte pas par défaut (`standby X preempt` à ajouter). VRRP préempte par défaut.
4. Le routeur actif perd sa connexion vers l'extérieur mais reste actif sur le LAN : il reçoit le trafic des postes et le jette. On l'évite en **suivant** l'uplink ou la joignabilité d'une destination (`track`, IP SLA) pour baisser la priorité, avec la préemption sur l'autre routeur.
5. Avec **un groupe par VLAN**, dont le routeur actif ou maître alterne. Dans un même VLAN, il faudrait plusieurs groupes et donner des passerelles différentes aux postes. GLBP le fait automatiquement.
6. **VRRP** (RFC 5798). HSRP et GLBP sont des protocoles Cisco.
