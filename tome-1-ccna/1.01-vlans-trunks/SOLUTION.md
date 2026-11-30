# Solution · Lab 1.01 · VLAN, trunks 802.1Q et CDP/LLDP

> Les sorties de commandes ci-dessous sont abrégées et données à titre indicatif : les adresses MAC, les compteurs et l'ordre des lignes varient d'un lab à l'autre.

Configurations finales complètes : [`configs/solution/SW1.cfg`](configs/solution/SW1.cfg) et [`configs/solution/SW2.cfg`](configs/solution/SW2.cfg).

## Partie 1 : VLAN et ports d'accès

### Tâches 1 et 2 : VTP transparent et création des VLAN

```
SW1(config)# vtp mode transparent
SW1(config)# vlan 10
SW1(config-vlan)#  name COMPTA
SW1(config-vlan)# vlan 20
SW1(config-vlan)#  name RH
SW1(config-vlan)# vlan 99
SW1(config-vlan)#  name MGMT
SW1(config-vlan)# vlan 666
SW1(config-vlan)#  name PARKING
SW1(config-vlan)# vlan 999
SW1(config-vlan)#  name NATIF
```

**Pourquoi le mode transparent ?** En mode serveur (le mode par défaut), un switch qui reçoit une annonce VTP avec un numéro de révision plus élevé peut écraser toute la base VLAN du domaine. C'est un incident réel et fréquent. En mode transparent, le switch gère ses VLAN localement et les écrit dans la `running-config`, donc dans tes sauvegardes. VTPv3 apporte des garde-fous, on le verra au Tome 2.

### Tâche 3 : ports d'accès

```
SW1(config)# interface Ethernet1/0
SW1(config-if)#  description PC1 - COMPTA
SW1(config-if)#  switchport mode access
SW1(config-if)#  switchport access vlan 10
SW1(config-if)#  switchport nonegotiate
```

`switchport mode access` fige le port en accès. `switchport nonegotiate` coupe l'émission des trames DTP. Sans ça, un attaquant peut négocier un trunk depuis un poste et accéder à tous les VLAN (*switch spoofing*).

### Tâche 4 : ports inutilisés

```
SW1(config)# interface range Ethernet0/1 - 3, Ethernet1/2 - 3
SW1(config-if-range)#  description INUTILISE
SW1(config-if-range)#  switchport mode access
SW1(config-if-range)#  switchport access vlan 666
SW1(config-if-range)#  shutdown
```

Un port inutilisé est désactivé **et** placé dans un VLAN « parking » sans aucune SVI ni route. Si quelqu'un le réactive par erreur, il n'atterrit dans aucun VLAN utile.

## Partie 2 : le trunk

### Tâche 5

```
SW1(config)# interface Ethernet0/0
SW1(config-if)#  description TRUNK vers SW2 e0/0
SW1(config-if)#  switchport trunk encapsulation dot1q
SW1(config-if)#  switchport mode trunk
SW1(config-if)#  switchport nonegotiate
SW1(config-if)#  switchport trunk native vlan 999
SW1(config-if)#  switchport trunk allowed vlan 10,20,99
```

- `switchport trunk encapsulation dot1q` n'existe que sur les plateformes qui gèrent aussi ISL. Si la commande est refusée, la plateforme ne connaît que le 802.1Q.
- Le VLAN natif est le seul VLAN transmis **sans étiquette** sur le trunk. Il doit être identique des deux côtés, et on le place dans un VLAN qui ne transporte aucun hôte.
- Attention : `switchport trunk allowed vlan 10,20,99` **remplace** la liste. Pour ajouter un VLAN plus tard, utilise `switchport trunk allowed vlan add 30`. Oublier le mot-clé `add` est l'une des erreurs les plus coûteuses en production : on coupe d'un coup tous les autres VLAN du trunk.

### Tâche 6 : vérification

```
SW1# show interfaces trunk

Port        Mode             Encapsulation  Status        Native vlan
Et0/0       on               802.1q         trunking      999

Port        Vlans allowed on trunk
Et0/0       10,20,99

Port        Vlans allowed and active in management domain
Et0/0       10,20,99

Port        Vlans in spanning tree forwarding state and not pruned
Et0/0       10,20,99
```

Les trois blocs se lisent du plus large au plus restrictif :
1. **allowed** : ce que la configuration autorise ;
2. **allowed and active** : les VLAN autorisés **qui existent** sur le switch ;
3. **forwarding and not pruned** : ceux que Spanning Tree laisse effectivement passer.

Un VLAN autorisé mais absent de la base VLAN n'apparaît pas dans le deuxième bloc. C'est un piège classique quand on oublie de créer le VLAN d'un côté.

## Partie 3 : management (tâche 7)

```
SW1(config)# interface Vlan99
SW1(config-if)#  ip address 192.168.99.51 255.255.255.0
SW1(config-if)#  no shutdown

SW1# ping 192.168.99.52
!!!!!
```

Une SVI ne monte (`up/up`) que si le VLAN existe et qu'au moins un port actif le transporte, en accès ou sur un trunk en forwarding. Ici, c'est le trunk e0/0 qui maintient Vlan99 active.

## Partie 4 : tests entre hôtes (tâche 8)

```
PC1> ping 192.168.10.3
84 bytes from 192.168.10.3 icmp_seq=1 ttl=64 time=1.2 ms

PC1> ping 192.168.20.2
host (192.168.20.2) not reachable
```

PC1 (192.168.10.1/24) voit que 192.168.20.2 est hors de son réseau. Il doit donc envoyer le paquet à sa passerelle, et il n'en a pas. Même avec une passerelle, aucun équipement ne route entre les VLAN 10 et 20 : **un VLAN est un domaine de diffusion, et passer d'un VLAN à l'autre demande un routeur** (ou un switch de niveau 3). C'est l'objet du lab 1.02.

## Partie 5 : CDP et LLDP (tâches 9 et 10)

```
SW1# show cdp neighbors
Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
SW2              Eth 0/0           150             R S I  Linux Uni Eth 0/0

SW1(config)# interface range Ethernet1/0 - 1
SW1(config-if-range)#  no cdp enable
SW1(config-if-range)#  no lldp transmit
SW1(config-if-range)#  no lldp receive
SW1(config)# lldp run

SW1# show lldp neighbors
Device ID           Local Intf     Hold-time  Capability      Port ID
SW2                 Et0/0          120        B,R             Et0/0
```

- **CDP** est propriétaire Cisco et actif par défaut. **LLDP** (IEEE 802.1AB) est standard, multi-constructeur, et désactivé par défaut sur IOS-XE.
- Ces deux protocoles révèlent le modèle, la version logicielle, les adresses et le VLAN natif de l'équipement. On les garde entre équipements d'infrastructure pour la documentation et le dépannage, et on les coupe côté utilisateurs.
- En production, on garde souvent LLDP vers les téléphones IP et les bornes Wi-Fi : il sert à leur annoncer le VLAN voix et la puissance PoE (LLDP-MED). On le verra au lab 1.17.

## Partie 6 : pannes provoquées

### Tâche 11 : VLAN natif différent

```
SW2(config)# interface Ethernet0/0
SW2(config-if)#  switchport trunk native vlan 1
```

Symptômes typiques :

```
%CDP-4-NATIVE_VLAN_MISMATCH: Native VLAN mismatch discovered on Ethernet0/0 (1), with SW1 Ethernet0/0 (999).
%SPANTREE-2-RECV_PVID_ERR: Received BPDU with inconsistent peer vlan id 999 on Ethernet0/0 VLAN1.
%SPANTREE-2-BLOCK_PVID_LOCAL: Blocking Ethernet0/0 on VLAN0001. Inconsistent local vlan.

SW2# show spanning-tree inconsistentports
Name                 Interface              Inconsistency
-------------------- ---------------------- ------------------
VLAN0001             Ethernet0/0            Port VLAN ID Mismatch
VLAN0999             Ethernet0/0            Port VLAN ID Mismatch
```

Les trames non étiquetées envoyées par SW1 (VLAN 999) arriveraient sur SW2 dans le VLAN 1, ce qui fusionnerait deux domaines de diffusion. PVST+ détecte l'incohérence grâce à ses BPDU et bloque les VLAN natifs concernés. Remets `switchport trunk native vlan 999` sur SW2 : les ports repassent en forwarding tout seuls.

### Tâche 12 : VLAN retiré du trunk

```
SW1(config-if)#  switchport trunk allowed vlan remove 10
```

- PC1 ↔ PC3 échoue. PC2 ↔ PC4 et le ping de management fonctionnent toujours.
- Dans `show interfaces trunk`, le VLAN 10 disparaît de la ligne **Vlans allowed on trunk**, et donc des deux blocs suivants.
- Rétablis avec `switchport trunk allowed vlan add 10`.

Méthode de dépannage à retenir : quand deux hôtes du même VLAN ne se joignent pas d'un switch à l'autre, contrôle dans l'ordre (1) le port d'accès (`show vlan brief`), (2) le trunk (`show interfaces trunk`, les trois blocs), (3) la table MAC des deux côtés (`show mac address-table vlan 10`).

### Tâche 13

```
SW1# write memory
```

## Réponses aux questions d'entretien

1. Un **port d'accès** appartient à un seul VLAN et transmet des trames sans étiquette. Un **port trunk** transporte plusieurs VLAN en ajoutant une étiquette 802.1Q de 4 octets, sauf pour le VLAN natif.
2. Le **VLAN natif** transporte les trames non étiquetées sur un trunk. On évite le VLAN 1 parce qu'il est utilisé par défaut partout, qu'il transporte des protocoles de contrôle, et qu'un VLAN natif utilisé par des hôtes rend possible le *VLAN hopping* par double étiquetage.
3. DTP permet à un poste de **négocier un trunk** et d'accéder à tous les VLAN. On fige les ports en accès et on coupe la négociation.
4. **Autorisé** = permis par la configuration du trunk. **Actif** = autorisé **et** présent dans la base VLAN du switch.
5. **LLDP**, parce qu'il est normalisé IEEE et supporté par tous les constructeurs. CDP reste utile dans un parc 100 % Cisco, car il donne quelques informations supplémentaires.
