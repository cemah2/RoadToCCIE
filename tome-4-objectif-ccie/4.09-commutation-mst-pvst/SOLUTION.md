# Solution · Lab 4.09 · Commutation en profondeur

> Sorties abrégées, données à titre indicatif (les adresses MAC dépendent de ton lab). Configurations complètes : [`configs/solution/`](configs/solution/).

## Partie 1 : rétablir le service

### Tâche 1 : simulation PVST+

```
SW1#
%SPANTREE-2-PVSTSIM_FAIL: Blocking designated port Et0/3: Inconsitent superior PVST BPDU received on VLAN 20, claiming root 4116:aabb.cc00.0400
SW1# show spanning-tree mst 0 | include Et0/3
Et0/3            Desg BKN*100       128.4    P2p Bound(PVST) *PVST_Inc
```

Un port de frontière MST parle aux commutateurs PVST+ en **simulant** PVST+ : il envoie les informations de la CIST dans chaque VLAN, et reçoit un BPDU par VLAN. Pour que la région se comporte comme un seul pont cohérent pour tous les VLAN, une règle s'impose : si la racine CIST est dans la région, les BPDU PVST+ reçus, pour **tous** les VLAN, doivent être inférieurs à ceux de la racine CIST. Sinon, le port passe en incohérence (`PVST_Inc`) et bloque tous les VLAN.

SW4 a `spanning-tree vlan 20 priority 4096` : sa priorité pour le VLAN 20 vaut 4096 + 20 = 4116, meilleure que celle de la racine CIST (SW1, 8192). SW1 bloque sa frontière vers SW4 ; SW5 relaie l'information de SW4 et SW2 bloque aussi. Le bâtiment B est isolé.

Sans toucher au bâtiment B : la racine CIST doit battre toutes les priorités PVST+, quel que soit le VLAN. Priorité 0 sur SW1 (0 + 0 pour l'instance 0), et 4096 sur SW2, qui reste inférieur à 4116 si SW1 tombe :

```
spanning-tree mst 0 priority 0         ! SW1
spanning-tree mst 0 priority 4096      ! SW2
```

### Tâche 2 : EtherChannel

```
SW2#
%PM-4-ERR_DISABLE: channel-misconfig (STP) error detected on Po1, putting Et0/0 in err-disable state
SW1# show etherchannel summary
1      Po1(SD)         LACP      Et0/0(s)    Et0/1(s)
```

SW2 forme un canal statique (`mode on`), SW1 attend des LACPDU qui ne viennent pas : ses ports sont suspendus (`s`). Pendant ce temps, SW2 envoie ses BPDU par le canal, mais les reçoit de SW1 sur des ports différents : la garde contre les mauvaises configurations d'EtherChannel (`spanning-tree etherchannel guard misconfig`, active par défaut) détecte l'incohérence et met `Po1` en `err-disabled`, ce qui évite une boucle. Correction sur SW2 : `channel-group 1 mode active` sur `e0/0` et `e0/1`, puis `shutdown` / `no shutdown` sur `Port-channel1` pour sortir de l'état `err-disabled`.

### Tâche 3 : la région

```
SW1# show spanning-tree mst configuration digest
Name      [CAMPUS]
Revision  1     Instances configured 3
Digest          0x...
SW3# show spanning-tree mst configuration digest
Revision  2     Instances configured 3
```

SW3 a la révision 2 : il forme sa propre région. Entre deux régions, seule la CIST existe : les instances MST1 et MST2 s'arrêtent à la frontière, et tous les VLAN suivent la topologie de la CIST, dont la racine est SW1. Le lien SW3–SW2 est bloqué pour tous les VLAN, et le VLAN 20 passe par SW1. Correction : `revision 1` sur SW3. SW3 rejoint la région, l'instance 2 a sa racine sur SW2, et `Ethernet0/1` de SW3 devient port racine de MST2.

## Partie 2 : une conception robuste

### Tâche 4 : priorités

| Instance | SW1 | SW2 |
|---|---|---|
| 0 (CIST) | 0 | 4096 |
| 1 (VLAN 10) | 4096 | 8192 |
| 2 (VLAN 20) | 8192 | 4096 |

La priorité affichée ajoute le numéro d'instance (`sys-id-ext`) : 4097 pour SW1 dans MST1, par exemple. SW1 coupé : SW2 devient racine de toutes les instances, sa priorité CIST (4096) reste inférieure aux 4116 de SW4, la frontière reste cohérente.

### Tâche 5 : protections

```
interface Ethernet0/3                  ! SW1 et SW2 : frontières
 spanning-tree guard root
interface range Ethernet0/2 - 3        ! SW3 : ports d'accès
 spanning-tree portfast
 spanning-tree bpduguard enable
spanning-tree loopguard default        ! SW1, SW2, SW3
```

- **Root Guard**, sur les ports par lesquels la racine ne doit jamais arriver (frontières) : un BPDU supérieur met le port en `root-inconsistent` le temps qu'il dure.
- **BPDU Guard**, sur les ports d'accès : un BPDU, quel qu'il soit, met le port en `err-disabled`.
- **Loop Guard**, global : un port racine ou bloqué qui cesse de recevoir des BPDU passe en `loop-inconsistent` au lieu de devenir désigné (lien unidirectionnel). Il ne s'applique qu'aux ports point à point non *edge*.

### Tâche 6 : pas de répartition à la frontière

```
SW1# show spanning-tree vlan 10
SW1# show spanning-tree mst 1 | include Et0/3
Et0/3            Desg FWD 2000000   128.4    P2p Bound(PVST)
SW5# show spanning-tree vlan 10 | include Et0
Et0/0            Root FWD 100       128.1    P2p
Et0/1            Altn BLK 100       128.2    P2p
```

Vue du bâtiment B, la région est **un seul pont**, qui envoie dans chaque VLAN les informations de la CIST. Les rôles des ports de frontière sont calculés une seule fois, par la CIST, pour tous les VLAN : SW4 entre par SW1, SW5 par SW2, et le lien SW4–SW5 est bloqué d'un côté, pour tous les VLAN. On ne peut pas faire entrer le VLAN 10 par SW1 et le VLAN 20 par SW2 depuis un même commutateur. Il faudrait que le bâtiment B rejoigne la région `CAMPUS` : les instances MST1 et MST2 s'étendraient jusqu'à lui.

### Tâche 7 (papier)

Le *digest* de la région est calculé sur la table VLAN-instance. Ajouter `instance 3 vlan 30` sur un seul commutateur change son *digest* : il quitte la région, tous ses ports internes deviennent des frontières, et la topologie se recalcule (coupures). Il faut ajouter l'instance sur tous les commutateurs, et chaque modification successive provoque un recalcul. La bonne pratique est d'affecter **à l'avance** les plages de VLAN aux instances (`instance 1 vlan 10-19`, `instance 2 vlan 20-29`…), même pour des VLAN qui n'existent pas encore.

## Réponses aux questions d'entretien

1. Le nom, le numéro de révision et la table d'affectation des VLAN aux instances (résumés dans le *digest* des BPDU).
2. L'IST est l'instance 0 à l'intérieur d'une région ; la CIST est l'arbre unique qui relie les régions et les ponts STP/RSTP/PVST+ ; un port de frontière relie la région à un pont d'une autre région ou d'un autre protocole.
3. Le port de frontière simule PVST+ en envoyant la CIST dans chaque VLAN. Si la racine est dans la région, tous les BPDU PVST+ reçus doivent lui être inférieurs ; si elle est côté PVST+, le VLAN 1 doit porter la racine et les autres VLAN des racines égales ou supérieures. En pratique, on garde la racine dans la région.
4. Root Guard : empêche un port de devenir port racine (BPDU supérieurs). Loop Guard : empêche un port racine ou bloqué de devenir désigné faute de BPDU. BPDU Guard : désactive un port d'accès qui reçoit un BPDU.
5. Elle détecte qu'un côté forme un canal et pas l'autre (BPDU reçus sur plusieurs ports) et désactive le canal pour éviter une boucle.
6. Les états des ports de frontière sont calculés par la CIST seule, identiques pour tous les VLAN.
