# Solution · Lab 1.03 · Spanning Tree : Rapid PVST+ et protections

> Sorties abrégées, données à titre indicatif. Les adresses MAC, donc le pont racine élu par défaut, changent d'un lab à l'autre.

Configurations finales : [`configs/solution/`](configs/solution/).

## Partie 1 : état des lieux

### Tâche 1

```
SW3# show spanning-tree summary
Switch is in pvst mode            <- ou "rapid-pvst mode" selon la version
Root bridge for: none
...
SW1(config)# spanning-tree mode pvst      <- seulement si nécessaire, sur les trois switchs
```

### Tâche 2

```
SW3# show spanning-tree vlan 10

VLAN0010
  Spanning tree enabled protocol ieee
  Root ID    Priority    32778
             Address     aabb.cc00.0100
             Cost        100
             Port        3 (Ethernet0/2)
  Bridge ID  Priority    32778  (priority 32768 sys-id-ext 10)
             Address     aabb.cc00.0300

Interface           Role Sts Cost      Prio.Nbr Type
------------------- ---- --- --------- -------- -----
Et0/2               Root FWD 100       128.3    P2p
Et0/3               Altn BLK 100       128.4    P2p
Et1/0               Desg FWD 100       128.5    P2p
```

Toutes les priorités sont à la valeur par défaut (32768 + numéro de VLAN). **Le pont racine est donc le switch qui a la plus petite adresse MAC.** Dans EVE, c'est souvent SW1, car les adresses MAC IOL sont dérivées de l'identifiant du nœud. Rien ne garantit ce résultat : c'est exactement ce qu'on veut éviter en production, où le switch racine pourrait être le plus ancien et le moins puissant du réseau.

Lecture des colonnes : **Role** (Root, Desg = désigné, Altn = alternatif, Back = secours), **Sts** (FWD, BLK, LIS, LRN), **Prio.Nbr** = Port ID (priorité de port + numéro de port).

### Tâche 3 : convergence en PVST+

En PVST+ (802.1D), quand le port racine tombe, le port *Alternate* passe successivement par *listening* (15 s) et *learning* (15 s) avant *forwarding* : on perd une **trentaine de pings**. Si la panne était indirecte, c'est-à-dire que le switch ne voyait pas lui-même le lien tomber, il faudrait ajouter l'attente du *max age* (20 s), soit jusqu'à 50 s.

## Partie 2 : Rapid PVST+ et placement des racines

### Tâche 4

```
SW1(config)# spanning-tree mode rapid-pvst      <- sur les trois switchs
```

Nouvelle mesure : **0 à 2 pings perdus**. En RSTP, le port *Alternate* est un port racine de secours précalculé : il passe immédiatement en *forwarding* quand le port racine tombe. Entre switchs, la négociation *proposal/agreement* sur les liens point à point remplace les temporisateurs.

### Tâche 5

```
SW1(config)# spanning-tree vlan 10 priority 4096
SW1(config)# spanning-tree vlan 20 priority 8192
SW2(config)# spanning-tree vlan 20 priority 4096
SW2(config)# spanning-tree vlan 10 priority 8192
```

```
SW1# show spanning-tree vlan 10 | include Priority|root
  Root ID    Priority    4106
             This bridge is the root
  Bridge ID  Priority    4106   (priority 4096 sys-id-ext 10)
```

La priorité affichée est **4106 = 4096 + 10**. Depuis l'*extended system ID*, les 12 bits de poids faible du champ priorité contiennent le numéro de VLAN. C'est pour ça qu'on ne peut configurer que des multiples de 4096.

Sur SW3 : port racine **Et0/2** (vers SW1) pour le VLAN 10, **Et0/3** (vers SW2) pour le VLAN 20. Chaque lien montant transporte un VLAN en forwarding : la charge est répartie.

## Partie 3 : influencer le choix des ports

### Tâche 6 : priorité de port

Pour le VLAN 10, SW1 est racine et SW2 reçoit des BPDU identiques (même coût, même pont émetteur) sur e0/0 et e0/1. Le départage se fait sur le **Port ID de l'émetteur**, celui de SW1 : 128.1 pour e0/0 est plus petit que 128.2 pour e0/1. Il faut donc agir **sur SW1**, en diminuant la priorité de son port e0/1 :

```
SW1(config)# interface Ethernet0/1
SW1(config-if)#  spanning-tree vlan 10 port-priority 64
```

```
SW2# show spanning-tree vlan 10 | begin Interface
Interface           Role Sts Cost      Prio.Nbr Type
Et0/0               Altn BLK 100       128.1    P2p
Et0/1               Root FWD 100       128.2    P2p
Et0/3               Desg FWD 100       128.4    P2p
```

Remarque : SW2 affiche **ses propres** Port ID (128.1, 128.2). Celui qui a changé est le Port ID annoncé par SW1 sur e0/1 (64.2), visible dans `show spanning-tree vlan 10 interface e0/1 detail` sur SW2 (ligne `Designated port id is 64.2`).

### Tâche 7 : coût de port

Pour le VLAN 20 (racine SW2), les coûts depuis SW3 :
- par e0/3 (direct) : **100** ;
- par e0/2 : 100 (SW3 e0/2) + 100 (SW1 vers SW2) = **200**.

Pour que e0/2 l'emporte, le coût de e0/3 doit dépasser 200 :

```
SW3(config)# interface Ethernet0/3
SW3(config-if)#  spanning-tree vlan 20 cost 300
SW3# show spanning-tree vlan 20 | include Et0
Et0/2               Root FWD 100       128.3    P2p
Et0/3               Altn BLK 300       128.4    P2p
SW3(config-if)#  no spanning-tree vlan 20 cost 300
```

Le coût s'applique sur le switch **qui reçoit** les BPDU (il augmente son coût vers la racine), alors que la priorité de port s'applique sur le switch **qui émet**. Si tes ports affichent un coût de 2 000 000, le switch utilise la méthode longue (`spanning-tree pathcost method long`) : le raisonnement est identique, avec des valeurs plus grandes.

## Partie 4 : protéger la périphérie

### Tâche 8

```
SW3(config)# interface range Ethernet1/0 - 1
SW3(config-if-range)#  spanning-tree portfast
SW3(config-if-range)#  spanning-tree bpduguard enable
```

Alternative globale, qui s'applique à tous les ports en mode accès :

```
SW3(config)# spanning-tree portfast default
SW3(config)# spanning-tree portfast bpduguard default
```

**PortFast** fait passer un port d'accès directement en *forwarding* : le poste obtient son adresse DHCP sans attendre 30 s. Le port est vu comme un port **edge** (`P2p Edge` dans `show spanning-tree`). **BPDU Guard** coupe le port dès qu'il reçoit une BPDU : un port edge ne doit jamais voir de switch.

### Tâche 9

```
SW3(config)# interface Ethernet1/3
SW3(config-if)#  switchport mode access
SW3(config-if)#  switchport access vlan 10
SW3(config-if)#  switchport nonegotiate
SW3(config-if)#  spanning-tree portfast
SW3(config-if)#  spanning-tree bpduguard enable
SW3(config-if)#  no shutdown

%SPANTREE-2-BLOCK_BPDUGUARD: Received BPDU on port Et1/3 with BPDU Guard enabled. Disabling port.
%PM-4-ERR_DISABLE: bpduguard error detected on Et1/3, putting Et1/3 in err-disable state

SW3# show interfaces status err-disabled
Port      Name                 Status       Reason
Et1/3     Prise du bureau 12   err-disabled bpduguard
```

SW4 émet des BPDU (Spanning Tree est actif par défaut) : le port passe en **err-disabled**. Sans BPDU Guard, SW4 serait entré dans la topologie, et s'il avait eu une priorité basse, il aurait pu devenir racine.

### Tâche 10

```
SW3(config)# errdisable recovery cause bpduguard
SW3(config)# errdisable recovery interval 30
```

Tant que SW4 est branché, le port est réactivé toutes les 30 s puis recoupé aussitôt (`show errdisable recovery` montre le décompte). On désactive finalement le port :

```
SW3(config)# interface Ethernet1/3
SW3(config-if)#  shutdown
```

> Sans récupération automatique, il faut un `shutdown` puis un `no shutdown` manuels pour sortir de l'état err-disabled.

## Partie 5 : protéger le cœur

### Tâche 11 : Root Guard

```
SW1(config)# interface Ethernet0/2
SW1(config-if)#  spanning-tree guard root
SW2(config)# interface Ethernet0/3
SW2(config-if)#  spanning-tree guard root
```

Test :

```
SW3(config)# spanning-tree vlan 10 priority 0

SW1# show spanning-tree inconsistentports
Name                 Interface              Inconsistency
VLAN0010             Ethernet0/2            Root Inconsistent

SW3(config)# no spanning-tree vlan 10 priority 0
```

Root Guard refuse les BPDU **supérieures** sur un port qui doit rester désigné, et met le port en *root-inconsistent* (bloqué) pour le VLAN concerné. Dès que les BPDU supérieures cessent, le port se rétablit tout seul. On le place sur les ports de distribution qui descendent vers l'accès.

### Tâche 12 : Loop Guard

```
SW3(config)# spanning-tree loopguard default
```

Si un port *Alternate* ou racine **cesse de recevoir des BPDU** sans que le lien tombe (lien unidirectionnel, processus planté chez le voisin), le Spanning Tree classique finirait par le faire passer en *designated*, puis en *forwarding*, ce qui crée une boucle. Loop Guard le met à la place en état *loop-inconsistent* (bloqué) jusqu'au retour des BPDU. Il est complémentaire de **UDLD**, vu au Tome 2.

### Tâche 13

`write memory` (ou `copy running-config startup-config`) sur chaque équipement modifié, puis **Export CFG** dans EVE pour qu'un Wipe te rende cet état final.

## Réponses aux questions d'entretien

1. Le **pont racine** est le switch qui a le plus petit Bridge ID (priorité, puis adresse MAC). On force le choix en baissant la priorité (`spanning-tree vlan X priority`) sur le switch voulu, et on prévoit un secondaire.
2. Un port **Alternate** est un chemin de secours vers la racine via un **autre** switch. Un port **Backup** est un second port sur le **même** segment que le port désigné du même switch (cas d'un hub ou d'un câble en boucle sur soi-même).
3. **RSTP** précalcule les ports de secours (Alternate et Backup) et utilise une négociation *proposal/agreement* sur les liens point à point au lieu d'attendre des temporisateurs. Les ports edge passent immédiatement en forwarding.
4. **BPDU Guard** coupe un port qui reçoit **n'importe quelle** BPDU : on le met sur les ports d'accès. **Root Guard** ne bloque que les BPDU **supérieures**, pour empêcher un équipement en aval de devenir racine : on le met sur les ports de distribution vers l'accès.
5. Avec PortFast, le port passe immédiatement en forwarding sans phase d'écoute. Relié à un switch, il peut créer une **boucle temporaire** (tempête de diffusion) avant que Spanning Tree ne réagisse. Sur IOS, un port PortFast qui reçoit une BPDU perd son statut edge, mais le mal peut déjà être fait : d'où BPDU Guard.
