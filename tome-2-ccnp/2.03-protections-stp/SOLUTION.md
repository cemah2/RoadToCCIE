# Solution · Lab 2.03 · Spanning tree : optimisation, protections et dépannage

> Sorties abrégées, données à titre indicatif. Adresses MAC IOL : DSW1 = `aabb.cc00.0100`, DSW2 = `.0200`, ASW1 = `.0300`, ASW2 = `.0400`, ROGUE = `.0500`.

## Partie 1 : les anomalies de l'audit

### Tâche 1

```
ASW1# show spanning-tree root
                                        Root    Hello Max Fwd
Vlan                   Root ID          Cost    Time  Age Dly  Root Port
---------------- -------------------- --------- ----- --- ---  ------------
VLAN0010             10 aabb.cc00.0400       200    2   20  15  Et0/1
VLAN0020           4116 aabb.cc00.0100       100    2   20  15  Et0/1
VLAN0099           4195 aabb.cc00.0100       100    2   20  15  Et0/1
VLAN0999           5095 aabb.cc00.0100       100    2   20  15  Et0/1
```

La racine du VLAN 10 a pour priorité 10 (0 + numéro de VLAN) et pour adresse celle de **ASW2**. Sa configuration contient un reste d'essai :

```
ASW2# show running-config | include priority
spanning-tree vlan 10 priority 0
ASW2(config)# no spanning-tree vlan 10 priority 0
```

DSW1 redevient racine du VLAN 10. Une priorité explicite (4096) sur la racine ne protège pas d'une priorité 0 ailleurs : seul **Root Guard** l'empêche (partie 2).

### Tâche 2

```
ASW1# show spanning-tree interface Ethernet1/0 portfast
VLAN0010            disabled
```

Le port de PC1 n'est pas *edge*. Après `no shutdown`, il est désigné, envoie une proposition à laquelle le PC ne répond pas, et passe donc par les états :

- *discarding*, puis *learning* pendant 15 s (*forward delay*) ;
- *forwarding* après 15 s de plus.

Soit environ **30 s de coupure** : une quinzaine de pings perdus. Le client DHCP d'un vrai poste échoue souvent pendant ce temps.

Correction globale (tous les ports en mode accès deviennent *edge*) :

```
ASW1(config)# spanning-tree portfast edge default
%Warning: this command enables portfast by default on all interfaces. You
 should now disable portfast explicitly on switched ports leading to hubs,
 switches and bridges as they may create temporary bridging loops.
```

Cette commande ne touche que les ports en mode **accès**, pas les trunks. Après correction, le `no shutdown` ne coupe plus rien de perceptible.

## Partie 2 : les protections

### Tâche 3

```
ASWx(config)# spanning-tree portfast edge default
ASWx(config)# spanning-tree portfast edge bpduguard default
ASWx(config)# spanning-tree loopguard default

ASW1# show spanning-tree summary
Switch is in rapid-pvst mode
Root bridge for: none
EtherChannel misconfig guard            is enabled
Portfast Default                        is edge
PortFast BPDU Guard Default             is enabled
Portfast BPDU Filter Default            is disabled
Loopguard Default                       is enabled
```

BPDU Guard global ne s'applique qu'aux ports **PortFast** : il protège les ports de postes sans toucher aux liens montants. Loop Guard global s'applique aux ports point à point non *edge* : les liens montants.

### Tâche 4

```
DSWx(config)# interface range Ethernet0/1 - 2
DSWx(config-if-range)#  spanning-tree guard root
DSW2(config)# interface Ethernet0/3
DSW2(config-if)#  spanning-tree guard root
```

Root Guard dit : « ce port doit rester **désigné** ; s'il reçoit un BPDU supérieur, il ne devient pas port racine, il se bloque ». On le met là où la racine ne doit **jamais** se trouver : vers l'accès. Sur le lien DSW1–DSW2, DSW2 **doit** pouvoir recevoir les BPDU supérieurs de DSW1 : c'est son chemin vers la racine. Pareil sur DSW1, qui doit pouvoir accepter DSW2 comme racine si DSW1 perd sa priorité.

### Tâche 5

```
SWx(config)# errdisable recovery cause bpduguard
SWx(config)# errdisable recovery interval 300
```

## Partie 3 : les attaques

### Tâche 6

```
ASW2#
%SPANTREE-2-BLOCK_BPDUGUARD: Received BPDU on port Et1/1 with BPDU Guard enabled. Disabling port.
%PM-4-ERR_DISABLE: bpduguard error detected on Et1/1, putting Et1/1 in err-disable state

ASW2# show interfaces status err-disabled
Port      Name               Status       Reason               Err-disabled Vlans
Et1/1     Prise bureau 112   err-disabled bpduguard
```

Le port est **éteint** au premier BPDU reçu. Un port de bureau n'a aucune raison de recevoir des BPDU : couper est la réaction la plus sûre. Le switch du stagiaire ne participe jamais au spanning tree du campus, et ne peut pas devenir racine malgré sa priorité 0.

> Sur la console de ROGUE, l'interface e0/0 reste *up* : IOL ne propage pas l'état d'un côté à l'autre. Sur du matériel réel, ROGUE verrait son lien tomber.

### Tâche 7

Au bout de 300 s, `errdisable recovery` réactive le port :

```
%PM-4-ERR_RECOVER: Attempting to recover from bpduguard err-disable state on Et1/1
```

Si ROGUE est toujours branché, le premier BPDU remet le port en *err-disabled* : le port oscille toutes les 5 minutes. La reprise automatique est confortable pour les erreurs ponctuelles, mais il faut **surveiller** ces messages (syslog, lab 1.16). Sans reprise automatique, on relance à la main avec `shutdown` puis `no shutdown`.

### Tâche 8

```
DSW2#
%SPANTREE-2-ROOTGUARD_BLOCK: Root guard blocking port Ethernet0/3 on VLAN0010.
%SPANTREE-2-ROOTGUARD_BLOCK: Root guard blocking port Ethernet0/3 on VLAN0020.
...
DSW2# show spanning-tree inconsistentports
Name                 Interface              Inconsistency
-------------------- ---------------------- ------------------
VLAN0010             Ethernet0/3            Root Inconsistent
VLAN0020             Ethernet0/3            Root Inconsistent
VLAN0099             Ethernet0/3            Root Inconsistent
VLAN0999             Ethernet0/3            Root Inconsistent
Number of inconsistent ports (segments) in the system : 4

DSW2# show spanning-tree vlan 10 | include Et0/3
Et0/3               Desg BKN*100       128.4    P2p *ROOT_Inc
```

Le port n'est **pas** éteint : il reste *up*, mais bloqué (`BKN*`, *broken*) pour chaque VLAN où il reçoit des BPDU supérieurs. DSW1 reste racine du VLAN 10. Root Guard convient à un port vers un switch **légitime** qu'on veut garder raccordé, mais sans le laisser prendre le pouvoir.

### Tâche 9

```
ROGUE(config)# no spanning-tree vlan 1-4094 priority 0

DSW2#
%SPANTREE-2-ROOTGUARD_UNBLOCK: Root guard unblocking port Ethernet0/3 on VLAN0010.
```

Dès que les BPDU supérieurs cessent, le port se **débloque tout seul**, sans aucune action, et ROGUE devient un switch d'accès normal. Contrairement à BPDU Guard, Root Guard ne met pas le port en *err-disabled*.

### Tâche 10

```
DSW1(config)# interface Ethernet0/0
DSW1(config-if)#  shutdown
DSW2(config)# interface Ethernet0/0
DSW2(config-if)#  shutdown

DSW2#
%SPANTREE-2-ROOTGUARD_BLOCK: Root guard blocking port Ethernet0/1 on VLAN0010.
%SPANTREE-2-ROOTGUARD_BLOCK: Root guard blocking port Ethernet0/2 on VLAN0010.
```

Le seul chemin de DSW2 vers DSW1 passe maintenant par ASW1 ou ASW2, donc par un port où Root Guard est actif. Les deux ports deviennent *root inconsistent* : DSW2 est **isolé** du domaine de niveau 2. Les postes ne sont pas touchés, car les accès joignent DSW1 en direct. Mais si DSW2 portait des SVI et du HSRP, il deviendrait actif lui aussi : deux passerelles actives.

Conclusion : le lien entre deux distributions doit être **doublé**, en EtherChannel sur deux liens physiques, ou alors la frontière entre niveaux 2 et 3 descend à l'accès (lab 2.04). Rallume ensuite les deux côtés.

## Partie 4 : Loop Guard et BPDU Filter

### Tâche 11

```
DSW2(config)# interface Ethernet0/1
DSW2(config-if)#  spanning-tree bpdufilter enable

ASW1#
%SPANTREE-2-LOOPGUARD_BLOCK: Loop guard blocking port Ethernet0/2 on VLAN0010.
...
ASW1# show spanning-tree inconsistentports
VLAN0010             Ethernet0/2            Loop Inconsistent
```

ASW1 e0/2 était en *alternate* : il recevait les BPDU de DSW2. Ces BPDU ont disparu : au bout de 3 intervalles *hello* (6 s), l'information expire. **Sans** Loop Guard, ASW1 e0/2 deviendrait port désigné et passerait en *forwarding* : avec DSW2 e0/1 aussi en *forwarding*, la boucle DSW1–ASW1–DSW2 serait ouverte, avec une tempête de diffusion. **Avec** Loop Guard, le port reste bloqué tant que les BPDU ne reviennent pas.

C'est la panne d'un lien **unidirectionnel** (une fibre coupée dans un seul sens), ou d'un équipement qui cesse d'émettre des BPDU. UDLD traite le même problème au niveau du lien physique.

```
DSW2(config-if)#  no spanning-tree bpdufilter enable
%SPANTREE-2-LOOPGUARD_UNBLOCK: Loop guard unblocking port Ethernet0/2 on VLAN0010.
```

### Tâche 12

- **Global**, `spanning-tree portfast edge bpdufilter default` : les ports PortFast n'envoient pas de BPDU. Dès qu'un BPDU est **reçu**, le port perd son statut PortFast et redevient un port spanning tree normal. C'est relativement sûr.
- **Interface**, `spanning-tree bpdufilter enable` : le port n'envoie **ni ne traite** aucun BPDU. Il ignore donc tout ce qui arrive. Un switch branché derrière, avec un second lien vers le réseau, crée une boucle que le spanning tree ne voit jamais. C'est la commande dangereuse : elle désactive en pratique le spanning tree sur ce port.

Si les deux protections sont actives globalement, BPDU Guard l'emporte en pratique : le premier BPDU reçu met le port en *err-disabled*.

## Réponses aux questions d'entretien

1. Le port passe directement en *forwarding* et ne génère pas de notification de changement de topologie (TCN) à chaque montée. Vers un switch, il risquerait d'ouvrir une boucle avant que le spanning tree n'ait convergé.
2. **BPDU Guard** éteint (*err-disabled*) un port PortFast qui reçoit **n'importe quel** BPDU : on le met sur les ports de postes. **Root Guard** bloque un port qui reçoit un BPDU **supérieur** et le relâche ensuite tout seul : on le met sur les ports de distribution qui descendent vers l'accès.
3. Loop Guard protège contre la **disparition des BPDU** sur un port racine ou *alternate* : lien unidirectionnel, équipement bloqué. UDLD détecte le lien unidirectionnel au niveau physique, par échange de messages en écho, et éteint le port.
4. Parce que le port ignore tout BPDU reçu : une boucle derrière ce port est invisible pour le spanning tree.
5. `show interfaces status err-disabled` et les journaux (`%PM-4-ERR_DISABLE`) donnent la cause. On supprime la cause, puis `shutdown` et `no shutdown`, ou bien on attend `errdisable recovery`.
6. Pour que la distribution de secours garde un chemin direct vers la racine. Sinon, son chemin passe par l'accès (Root Guard le bloque) ou par des liens d'accès non dimensionnés pour cela.
