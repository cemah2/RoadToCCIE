# Solution · Lab 2.02 · MST : région, instances et interopérabilité avec Rapid PVST+

> Sorties abrégées, données à titre indicatif. Adresses MAC IOL : DS1 = `aabb.cc00.0100`, DS2 = `.0200`, AS1 = `.0300`, AS2 = `.0400`, LEGACY = `.0500`.

## Partie 1 : l'état de départ

### Tâche 1

DS1 fait tourner **7 instances** Rapid PVST+ : VLAN 1, 10, 20, 30, 40, 99 et 999. Toutes les priorités sont à 32768 (plus le numéro de VLAN) : c'est donc la plus petite adresse MAC qui gagne, et **DS1** (`aabb.cc00.0100`) est racine de **tous** les VLAN, par hasard.

Sur chaque trunk, DS1 envoie un BPDU **par VLAN autorisé** toutes les 2 secondes, soit 7 BPDU. Avec 30 VLAN, ce serait 30 BPDU par trunk et 30 calculs indépendants.

### Tâche 2

DS1 étant racine partout, AS1 a son port racine sur e0/1 (vers DS1) pour tous les VLAN, et **e0/2 est bloqué pour tous les VLAN**. Le lien AS1–DS2 ne transporte aucun trafic : c'est de la bande passante payée et inutilisée.

## Partie 2 : la région MST

### Tâche 3

Sur DS1, DS2, AS1 et AS2 :

```
SWx(config)# spanning-tree mst configuration
SWx(config-mst)#  name NETCORP
SWx(config-mst)#  revision 1
SWx(config-mst)#  instance 1 vlan 10,20
SWx(config-mst)#  instance 2 vlan 30,40
SWx(config-mst)#  show pending
SWx(config-mst)#  exit
SWx(config)# spanning-tree mode mst
```

Le changement de mode provoque une reconvergence : en production, on le fait dans une fenêtre de maintenance.

### Tâche 4

```
DS1(config)# spanning-tree mst 0-1 priority 4096
DS1(config)# spanning-tree mst 2 priority 8192
DS2(config)# spanning-tree mst 0-1 priority 8192
DS2(config)# spanning-tree mst 2 priority 4096
```

### Tâche 5

```
AS1# show spanning-tree mst configuration
Name      [NETCORP]
Revision  1     Instances configured 3
Instance  Vlans mapped
--------  ---------------------------------------------------------------------
0         1-9,11-19,21-29,31-39,41-4094
1         10,20
2         30,40

AS1# show spanning-tree mst 1
##### MST1    vlans mapped:   10,20
Bridge        address aabb.cc00.0300  priority      32769 (32768 sysid 1)
Root          address aabb.cc00.0100  priority      4097  (4096 sysid 1)
              port    Et0/1           cost          2000000   rem hops 19
Interface        Role Sts Cost      Prio.Nbr Type
---------------- ---- --- --------- -------- --------------------------------
Et0/1            Root FWD 2000000   128.2    P2p
Et0/2            Altn BLK 2000000   128.3    P2p

AS1# show spanning-tree mst 2
Root          address aabb.cc00.0200  priority      4098  (4096 sysid 2)
              port    Et0/2           cost          2000000   rem hops 19
Et0/1            Altn BLK 2000000   128.2    P2p
Et0/2            Root FWD 2000000   128.3    P2p
```

Les VLAN 10 et 20 montent vers DS1, les VLAN 30 et 40 vers DS2 : les deux liens montants servent. La valeur du coût (2 000 000) correspond à une interface à 10 Mb/s, la vitesse annoncée par les interfaces IOL.

### Tâche 6

Trois instances : 0, 1 et 2. Et surtout, **un seul BPDU** par trunk toutes les 2 secondes : le BPDU MST transporte les informations de toutes les instances dans des enregistrements *M-record*. Le nombre de VLAN n'a plus d'effet sur la charge du plan de contrôle.

## Partie 3 : sortir de la région

### Tâche 7

```
AS2(config)# spanning-tree mst configuration
AS2(config-mst)#  revision 2
AS2(config-mst)#  exit

AS2# show spanning-tree mst
##### MST0    vlans mapped:   1-9,11-19,21-29,31-39,41-4094
Interface        Role Sts Cost      Prio.Nbr Type
Et0/1            Root FWD 2000000   128.2    P2p Bound(RSTP)
Et0/2            Altn BLK 2000000   128.3    P2p Bound(RSTP)

##### MST2    vlans mapped:   30,40
Root          this switch for MST2
Et0/1            Mstr FWD 2000000   128.2    P2p Bound(RSTP)
Et0/2            Altn BLK 2000000   128.3    P2p Bound(RSTP)
```

Le libellé exact du type de frontière varie selon les versions ; ce qui compte, c'est le mot `Bound`. Pour les autres switchs, AS2 est une **autre région**. Entre deux régions, seul le CIST existe : les instances 1 et 2 de AS2 ne sont pas reliées à celles de la région NETCORP. AS2 est racine de « ses » instances 1 et 2, et ses ports de frontière prennent pour toutes les instances le rôle qu'ils ont dans l'instance 0. Le port e0/1 devient `Mstr` (*master* : le port qui mène vers la racine du CIST), e0/2 est bloqué pour **toutes** les instances.

Conséquence : le trafic du VLAN 30 de AS2 passe par DS1 (e0/1), puis par le lien DS1–DS2. Le partage de charge est perdu et un lien de plus est traversé. Sur DS2, `show spanning-tree mst 2` montre e0/2 comme port de frontière.

### Tâche 8

Une modification de la table de correspondance sort temporairement de la région chaque switch modifié. Bonnes pratiques :

1. préparer la **nouvelle table complète** à l'avance, en créant au besoin des instances pour des VLAN qui n'existent pas encore, pour ne plus avoir à y toucher ;
2. faire le changement dans une **fenêtre de maintenance**, sur tous les switchs à la suite, en commençant par les switchs d'accès les plus éloignés de la racine ;
3. ou, mieux, le **distribuer** avec VTPv3 (`vtp primary mst`), qui applique la même table partout en même temps.

## Partie 4 : cohabitation avec Rapid PVST+

### Tâche 9

```
DS2# show spanning-tree mst 0 | include Et0/3
Et0/3            Desg FWD 2000000   128.4    P2p Bound(PVST)

LEGACY# show spanning-tree vlan 30
VLAN0030
  Root ID    Priority    4096
             Address     aabb.cc00.0100
             Cost        100
             Port        2 (Ethernet0/1)
Interface           Role Sts Cost      Prio.Nbr Type
Et0/1               Root FWD 100       128.2    P2p
Et0/2               Altn BLK 100       128.3    P2p
```

Les ports vers LEGACY sont des ports de **frontière** de type PVST. La région envoie sur chaque VLAN une copie des BPDU de l'instance 0 (**simulation PVST**) : pour LEGACY, la racine de **tous** les VLAN est la racine du CIST, DS1 (priorité 4096), même pour le VLAN 30 que la région fait pourtant passer par DS2 en interne. Vue de l'extérieur, toute la région est un seul switch.

LEGACY reçoit des deux côtés des BPDU identiques (même racine, même coût externe, même identifiant de région) : le départage se fait sur les identifiants de port. Il bloque le plus souvent **e0/2**, vers AS2. Les coûts de LEGACY sont en mode *short* (100 pour 10 Mb/s), ceux de MST en mode *long*.

### Tâche 10

```
LEGACY(config)# spanning-tree vlan 30 priority 0

DS2#
%SPANTREE-2-PVSTSIM_FAIL: Superior PVST BPDU received on VLAN 30 port Et0/3, claiming root 30:aabb.cc00.0500. Invoking root guard to block the port
DS2# show spanning-tree mst 0 | include Et0/3
Et0/3            Desg BKN*2000000   128.4    P2p Bound(PVST) *PVST_Inc
```

AS2 fait de même sur son e0/3. LEGACY est **isolé** : PC4 ne joint plus PC2.

La règle de la simulation PVST : si la racine du CIST est **dans la région**, la région doit être racine de **tous** les VLAN côté PVST+. Un BPDU PVST+ supérieur, sur n'importe quel VLAN, est incohérent avec cette hypothèse, et le port de frontière se bloque, comme avec la protection *root guard*. Le blocage se lève tout seul dès que les BPDU redeviennent cohérents :

```
LEGACY(config)# no spanning-tree vlan 30 priority 0
%SPANTREE-2-PVSTSIM_OK: PVST Simulation inconsistency cleared on port Et0/3.
```

### Tâche 11

Si la racine du CIST est **hors** de la région, elle est désignée par le VLAN 1 de PVST+ (ses BPDU passent non étiquetés, en format IEEE). Il faut alors que la racine PVST+ de **chaque autre VLAN** soit au moins aussi bonne que celle du VLAN 1. En pratique, LEGACY devrait être racine de tous les VLAN, avec une priorité égale ou meilleure pour les VLAN autres que le VLAN 1. C'est contraignant et fragile : on recommande de garder la racine **dans** la région MST.

## Partie 5 : réglage fin

### Tâche 12

AS2 atteint DS1 en direct (coût 2 000 000) ou par DS2 (2 000 000 + 2 000 000 = 4 000 000). Pour que e0/2 gagne dans l'instance 0 seulement, on augmente le coût de e0/1 pour cette instance au-delà de 4 000 000 :

```
AS2(config)# interface Ethernet0/1
AS2(config-if)#  spanning-tree mst 0 cost 5000000

AS2# show spanning-tree mst 0
Root          address aabb.cc00.0100  priority      4096  (4096 sysid 0)
              port    Et0/2           path cost     0
Regional Root address aabb.cc00.0100  priority      4096  (4096 sysid 0)
                                      internal cost 4000000   rem hops 18
Et0/1            Altn BLK 5000000   128.2    P2p
Et0/2            Root FWD 2000000   128.3    P2p

AS2# show spanning-tree mst 1 | include Et0
Et0/1            Root FWD 2000000   128.2    P2p
Et0/2            Altn BLK 2000000   128.3    P2p
```

Dans l'instance 0, le coût *externe* reste 0 (la racine est dans la région) et c'est le coût *interne* qui départage. L'instance 1 n'est pas touchée : le coût est propre à chaque instance.

## Réponses aux questions d'entretien

1. MST regroupe les VLAN dans quelques instances : moins de calcul, un seul BPDU par lien, une convergence rapide (fondée sur RSTP) et un standard IEEE. Inconvénients : la configuration de la région doit être strictement identique partout, et toute modification de la table de correspondance déclenche une reconvergence.
2. Même **nom**, même **révision**, même **table** de correspondance entre VLAN et instances.
3. L'**IST** (instance 0) est l'arbre interne d'une région. Le **CIST** est l'arbre commun qui relie les régions entre elles et avec les domaines STP, RSTP et PVST+ : l'IST en est la partie interne à une région. Les **MSTI** (1 à 4094 selon les plateformes) sont les instances supplémentaires, internes à une région.
4. Elles prennent le même rôle et le même état que l'instance 0 sur ce port : on ne peut pas faire de partage de charge par instance à travers une frontière.
5. Un BPDU PVST+ reçu sur un port de frontière contredit la règle de cohérence : par exemple, un VLAN qui annonce une meilleure racine que le CIST alors que la racine est dans la région. Le port est bloqué (`PVST_Inc`). On corrige les priorités côté PVST+, ou on migre le switch en MST.
6. Parce qu'un switch dont la table diffère sort de la région. Il devient un port de frontière pour ses voisins, avec perte du partage de charge, voire des chemins sous-optimaux, jusqu'à ce que tous les switchs aient la même table.
