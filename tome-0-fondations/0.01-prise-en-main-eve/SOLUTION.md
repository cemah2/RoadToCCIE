# Solution · Lab 0.01 · Prise en main d'EVE-NG

> Les noms exacts des menus peuvent légèrement varier selon la version d'EVE-NG Pro.

## Partie 1

### Tâche 1

R1 est un nœud **IOL** (template `iol`, image `x86_64_crb_linux-adventerprisek9-ms.iol.bin`, 1024 Mo de RAM configurés, 1 groupe de 4 ports Ethernet). LNX1 est un nœud **QEMU** (template `linux`, image `linux-lubuntu-20.04`, 2048 Mo, 1 vCPU). IOL est un **binaire Linux** qui s'exécute comme un simple processus sur le serveur EVE. QEMU lance une **machine virtuelle complète**, accélérée par KVM, avec son propre noyau.

### Tâche 2

Le lab consomme environ 3 Go de RAM : les trois nœuds IOL en utilisent quelques centaines de Mo chacun, la VM Lubuntu environ 1,5 Go.

### Tâche 3

Les nœuds IOL utilisent une console **telnet** (port série virtuel). LNX1 utilise **VNC** (écran graphique). En mode HTML5, EVE relaie les deux dans le navigateur.

### Tâche 4

Les interfaces IOL s'appellent `Ethernet<groupe>/<port>`. IOL simule des groupes de 4 ports, et `e0/3` est le quatrième port du premier groupe. Dans EVE, on règle le nombre de groupes avec le paramètre *Ethernet portgroups* du nœud.

## Partie 2

### Tâche 5

```
R1(config)# interface Ethernet0/3
R1(config-if)#  description OOB-MGMT
R1(config-if)#  ip address 172.31.0.1 255.255.255.0
R1(config-if)#  no shutdown

SW1(config)# vlan 99
SW1(config-vlan)#  name MGMT
SW1(config)# interface Ethernet0/3
SW1(config-if)#  description OOB-MGMT
SW1(config-if)#  switchport mode access
SW1(config-if)#  switchport access vlan 99
SW1(config)# interface Vlan99
SW1(config-if)#  ip address 172.31.0.11 255.255.255.0
SW1(config-if)#  no shutdown
```

LNX1 : voir l'indice de la tâche 5. Ensuite, `ping -c 3 172.31.0.1` depuis le terminal.

### Tâche 6

Depuis LNX1, `10.1.2.1` est **injoignable** : LNX1 n'a ni passerelle par défaut ni route vers 10.1.2.0/24. C'est **voulu** : le réseau de management est isolé du réseau de production. Pour l'atteindre, il faudrait une route, ou mieux, administrer R1 par son adresse de management (172.31.0.1).

### Tâche 7

Un réseau OOB permet d'administrer les équipements **même quand le réseau de production est en panne** ou mal configuré. C'est justement là qu'on en a besoin. Il isole aussi les flux d'administration (SSH, SNMP, Syslog) des utilisateurs, ce qui réduit la surface d'attaque. Il simplifie enfin l'automatisation, avec un chemin stable et connu vers chaque équipement. En production, il prend la forme d'un port de management dédié (souvent dans un VRF `Mgmt-intf`), d'un réseau séparé et de serveurs de console.

## Partie 3

### Tâches 8 à 11

| Action | Effet sur la configuration |
|---|---|
| `write memory` puis Stop/Start | **Conservée** : la NVRAM du nœud (dans son dossier de travail) contient la startup-config. |
| **Wipe** puis Start | **Perdue** : le dossier de travail est supprimé. Le nœud redémarre sur sa configuration de démarrage EVE, ici la configuration initiale intégrée au lab. |
| **Export CFG** puis Wipe et Start | **Restaurée** : EVE a copié la configuration dans le fichier du lab (`.unl`) et l'applique au démarrage. |

À retenir : `write memory` protège contre un **redémarrage**, l'**Export CFG** protège contre un **Wipe**, et l'export du lab (zip) protège contre la **perte du serveur**. Dans ce workbook, les configurations initiales de chaque lab sont livrées comme des configurations exportées : un Wipe remet donc toujours le lab dans son état de départ.

## Partie 4

### Tâche 12

1. **Proxmox** est un hyperviseur de **type 1** (*bare-metal*, basé sur KVM). EVE-NG installé dans une VM Proxmox est lui-même un hyperviseur (QEMU/KVM) qui s'exécute **dans une VM** : c'est de la virtualisation imbriquée.
2. Les nœuds QEMU d'EVE utilisent les instructions de virtualisation du processeur (Intel VT-x). Elles doivent être exposées à la VM EVE : type de CPU `host` dans Proxmox et module `kvm_intel` avec `nested=1` sur l'hôte. Sans elles, QEMU émule le processeur en logiciel, ce qui est extrêmement lent, et certains nœuds refusent de démarrer.
3. **QEMU** = VM, **Docker** = conteneur (il partage le noyau du serveur EVE), **IOL** = processus Linux.
4. IOL ne fait tourner que le logiciel IOS compilé pour Linux. Le Catalyst 8000V embarque un système complet (noyau Linux, IOS-XE, plans de contrôle et de données) dans une VM.

## Réponses aux questions d'entretien

1. Un hyperviseur de **type 1** s'exécute directement sur le matériel (ESXi, Proxmox/KVM, Hyper-V). Un hyperviseur de **type 2** s'exécute comme une application d'un système d'exploitation (VirtualBox, VMware Workstation).
2. Une **VM** virtualise une machine complète, avec son propre noyau. Un **conteneur** isole des processus qui partagent le noyau de l'hôte : il est plus léger et démarre plus vite, mais il est moins isolé.
3. Pour garder l'accès aux équipements en cas de panne de production, isoler les flux d'administration (sécurité) et séparer les tables de routage (VRF de management).
