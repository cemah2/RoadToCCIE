# Solution · Lab 2.01 · Trunks et VTP : DTP, VTPv3 et VLAN étendus

> Sorties abrégées, données à titre indicatif.

Configurations finales : [SW1](configs/solution/SW1.cfg), [SW2](configs/solution/SW2.cfg), [SW3](configs/solution/SW3.cfg), [SW4](configs/solution/SW4.cfg).

## Partie 1 : DTP

### Tâche 1

| Lien | Côté A | Côté B | Résultat | Encapsulation |
|---|---|---|---|---|
| SW1–SW2 | dynamic auto | dynamic auto | **accès / accès** | - |
| SW1–SW3 | dynamic desirable | dynamic auto | **trunk / trunk** | négociée (`n-isl` si les deux switchs savent faire de l'ISL, sinon `n-802.1q`) |
| SW3–SW4 | trunk | access | **trunk / accès** | 802.1Q côté SW3 |

- **auto/auto** : chaque côté attend une proposition qui ne vient jamais. Le lien reste en accès dans le VLAN 1 : il fonctionne pour le VLAN 1… et pour rien d'autre.
- **desirable/auto** : SW1 propose, SW3 accepte. Si les deux switchs savent faire de l'ISL, c'est **ISL** qui est négocié, une encapsulation propriétaire et obsolète.
- **trunk/access** : le plus dangereux. SW3 envoie des trames étiquetées que SW4 rejette, tandis que les trames non étiquetées passent dans le VLAN 1. Le lien a l'air de fonctionner (CDP, ping de management dans le VLAN 1), mais tous les autres VLAN sont coupés, sans aucun message d'erreur.

```
SW1# show interfaces trunk
Port        Mode             Encapsulation  Status        Native vlan
Et0/2       desirable        n-isl          trunking      1
SW1# show interfaces Ethernet0/1 switchport | include Mode
Administrative Mode: dynamic auto
Operational Mode: static access
```

### Tâche 2

```
SW3(config)# interface Ethernet1/3
SW3(config-if)# switchport mode trunk
Command rejected: An interface whose trunk encapsulation is "Auto" can not be configured to "trunk" mode.
```

Sur un switch qui sait faire de l'ISL et du 802.1Q, l'encapsulation est négociée par défaut. Un trunk forcé doit d'abord avoir une encapsulation explicite : `switchport trunk encapsulation dot1q`.

### Tâche 3

```
SWx(config-if)#  switchport trunk encapsulation dot1q
SWx(config-if)#  switchport trunk native vlan 999
SWx(config-if)#  switchport trunk allowed vlan 10,20,99,999,2000
SWx(config-if)#  switchport mode trunk
SWx(config-if)#  switchport nonegotiate
```

`nonegotiate` arrête l'émission des trames DTP : un équipement branché par erreur ou malveillant ne peut plus négocier un trunk (attaque par usurpation de switch).

## Partie 2 : VTPv3

### Tâche 4

```
SW1(config)# vtp domain NETCORP
SW1(config)# vtp version 3
SW1(config)# vtp mode server
SW1(config)# vtp password Vtp!Lab2026 hidden
SW1# vtp primary vlan
This system is becoming primary server for feature vlan
No conflicting VTP3 devices found.
Do you want to continue? [confirm]
Enter VTP Password:

SW2(config)# vtp domain NETCORP
SW2(config)# vtp version 3
SW2(config)# vtp mode client
SW2(config)# vtp password Vtp!Lab2026 hidden
```

SW4 comme SW2. SW3 : `vtp domain NETCORP`, `vtp version 3`, `vtp mode transparent`.

> Configure le domaine **avant** la version 3 : un switch sans domaine refuse de passer en version 3.

### Tâche 5

```
SW1(config)# vlan 10
SW1(config-vlan)#  name COMPTA
...
SW1(config)# vlan 2000
SW1(config-vlan)#  name IOT

SW2# show vtp status
VTP Version capable             : 1 to 3
VTP version running             : 3
VTP Domain Name                 : NETCORP
VTP Operating Mode              : Client
Feature VLAN:
--------------
VTP Operating Mode                : Client
Number of existing VLANs          : 9
Number of existing extended VLANs : 1
Configuration Revision            : 5
Primary ID                        : aabb.cc00.0100
Primary Description               : SW1
```

Le VLAN 2000 est bien arrivé : VTPv3 transporte les **VLAN étendus** (1006 à 4094), ce que v1 et v2 ne savent pas faire.

### Tâche 6

Les trames du VLAN 10 doivent traverser **SW3**, qui est transparent. Il relaie les annonces VTP vers SW4, mais n'applique pas leur contenu : il n'a pas de VLAN 10 ni de VLAN 2000, et jette donc ces trames.

```
SW3(config)# vlan 10
SW3(config-vlan)#  name COMPTA
SW3(config)# vlan 2000
SW3(config-vlan)#  name IOT
```

En pratique, on crée sur le switch transparent tous les VLAN qu'il transporte. C'est l'un des inconvénients du mode transparent : il faut maintenir la cohérence à la main.

## Partie 3 : les protections de VTPv3

### Tâche 7

```
SW4(config)# vlan 50
VTP VLAN configuration not allowed when device is in CLIENT mode.

SW4(config)# vtp mode server
SW4(config)# vlan 50
VTP VLAN configuration not allowed when device is not the primary server for vlan database.
```

En VTPv3, plusieurs switchs peuvent être **serveurs**, mais un seul est **primaire** : lui seul modifie la base. Les serveurs **secondaires** se contentent de la recevoir et de la relayer. Ils peuvent devenir primaires, mais seulement sur une action volontaire et avec le mot de passe.

### Tâche 8

```
SW4# vtp primary vlan
This system is becoming primary server for feature vlan
Enter VTP Password:
%SW_VLAN-4-VTP_PRIMARY_SERVER_CHG: aabb.cc00.0400 has become the primary server for the VLAN VTP feature

SW4(config)# vlan 50
SW4(config-vlan)#  name TEST
SW2# show vlan brief | include 50
50   TEST                             active

SW1# vtp primary vlan
SW1(config)# no vlan 50
SW4(config)# vtp mode client
```

### Tâche 9

En VTP v1 et v2, **n'importe quel serveur** (et même un client) qui annonce un **numéro de révision plus élevé** impose sa base VLAN à tout le domaine. Un switch récupéré d'un autre site, avec le même nom de domaine et une révision élevée, peut ainsi remplacer la base VLAN par la sienne. Si ses VLAN sont différents, les ports des utilisateurs se retrouvent dans des VLAN qui n'existent plus et tout le site est coupé. En VTPv3, seul le **primaire** peut publier une base : un switch rebranché est au mieux secondaire, et ne change rien tant qu'on ne lui donne pas volontairement le rôle de primaire.

Avec v1 ou v2, la parade consiste à remettre la révision à zéro avant de rebrancher un switch (changer de domaine ou passer en transparent, puis revenir).

## Partie 4 : élagage

### Tâche 10

```
SW1(config)# vtp pruning
SW1# show interfaces trunk
Port        Vlans in spanning tree forwarding state and not pruned
Et0/1       10,2000
Et0/2       10,20,99,999,2000
```

SW2 n'envoie de messages *join* que pour les VLAN où il a des ports actifs (10 et 2000) : SW1 cesse de lui envoyer la diffusion et les trames inconnues des VLAN 20, 99 et 999. Selon les versions, le VLAN natif peut rester affiché. Vers SW3, rien n'est élagué : un switch transparent ne participe pas à l'élagage, SW1 doit donc tout lui envoyer.

Ne peuvent pas être élagués : le **VLAN 1** et, selon les versions, les VLAN étendus. La liste se règle avec `switchport trunk pruning vlan`.

### Tâche 11

La base VLAN des serveurs et des clients est stockée dans le fichier **`vlan.dat`** (en mémoire flash, ou dans la NVRAM sur IOL), et **pas** dans la configuration. Une sauvegarde de la configuration ne suffit donc pas pour restaurer les VLAN. En mode transparent, les VLAN sont aussi écrits dans la configuration.

## Réponses aux questions d'entretien

1. **auto/auto** : le lien reste en accès. **trunk/access** : désaccord, le côté trunk étiquette des trames que l'autre côté rejette. Seul le VLAN natif passe.
2. Pour un comportement **prévisible** (pas de trunk qui apparaît ou disparaît) et pour la **sécurité** : un attaquant qui négocie un trunk accède à tous les VLAN.
3. VTPv3 apporte le **serveur primaire** (protection contre les écrasements accidentels), le **mot de passe caché**, les **VLAN étendus**, la distribution de la configuration **MST** et des VLAN privés, et la possibilité de désactiver VTP par port.
4. Un switch avec une révision plus élevée écrase la base VLAN du domaine (v1/v2). On l'évite avec VTPv3, ou en remettant la révision à zéro avant tout raccordement, ou en mode transparent.
5. Parce qu'il **transporte** des trames de ces VLAN : il ne peut commuter que dans des VLAN de sa propre base.
6. À ne pas envoyer la diffusion et les trames inconnues d'un VLAN vers un switch qui n'a aucun port dans ce VLAN. Le VLAN 1 et les VLAN réservés ne sont jamais élagués.
