# Solution · Lab 1.19 · Virtualisation et conteneurs : VM, Docker et réseaux virtuels

> Sorties abrégées, données à titre indicatif. Récapitulatif des commandes : [`commandes.sh`](configs/solution/LNX1/commandes.sh).

## Partie 1 : notions

### Tâche 1

- **Type 1** (*bare metal*), installé directement sur le matériel : Proxmox VE (KVM), VMware ESXi, Microsoft Hyper-V, KVM.
- **Type 2** (hébergé), application qui tourne dans un système d'exploitation classique : VirtualBox, VMware Workstation.

Un type 1 accède directement au matériel et sert à la production. Un type 2 dépend du système hôte : il est pratique sur un poste de travail, mais moins performant.

### Tâche 2

| | Machine virtuelle | Conteneur |
|---|---|---|
| Ce qui est virtualisé | Le matériel (processeur, mémoire, disques, cartes réseau) | Le système d'exploitation : une vue isolée des processus, du réseau et des fichiers |
| Noyau du système | Le sien | Celui de l'hôte, partagé |
| Temps de démarrage | Dizaines de secondes à minutes | Moins d'une seconde |
| Taille typique | Gigaoctets | Mégaoctets |
| Isolation | Forte (frontière matérielle virtuelle) | Plus faible (même noyau) |

### Tâche 3

L'hyperviseur de type 1 est **Proxmox** (KVM). EVE-NG est une **VM** sur Proxmox, qui lance elle-même des VM (QEMU/KVM pour LNX1, les Catalyst 8000V…) : c'est la **virtualisation imbriquée**. Sans elle, la VM EVE n'aurait pas accès aux instructions de virtualisation du processeur (Intel VT-x), et les nœuds QEMU tourneraient en émulation logicielle, des dizaines de fois plus lentement. Les nœuds IOL, eux, sont de simples processus Linux : ils n'en ont pas besoin.

## Partie 2 : sous le capot d'EVE-NG

### Tâche 4

```
root@eve-ng:~# ps aux --sort=-rss | grep -E "qemu|iol" | head -3
root  41022  ... 1.6g ... /opt/qemu/bin/qemu-system-x86_64 -nographic ... -name LNX1 ...
root  40987  ... 512m ... /opt/unetlab/wrappers/iol_wrapper ... -F /opt/unetlab/addons/iol/bin/x86_64_crb_linux-adventerprisek9-ms.iol.bin ...

root@eve-ng:~# ip -br link | grep vunl0_
vunl0_1_0   UP   ...     <- nœud 1 (LNX1), interface 0
vunl0_1_1   UP   ...     <- nœud 1 (LNX1), interface 1 (vers Cloud0)

root@eve-ng:~# ip link show type bridge
vnet0_2: <BROADCAST,MULTICAST,UP,LOWER_UP> ...
vnet0_3: ...
root@eve-ng:~# bridge link | grep vnet0_2
vunl0_1_0 ... master vnet0_2 state forwarding
```

Chaque lien du lab est un **switch virtuel** (pont Linux) à deux ports. Pour un nœud QEMU, l'interface `vunl` est une interface *tap* ouverte par QEMU. Pour un nœud IOL, c'est le relais `iol_wrapper` qui fait le lien entre le processus IOL et le pont. La mémoire consommée par chaque processus est celle indiquée dans la section *Ressources* des labs.

### Tâche 5

Cloud0 est le pont `pnet0`, auquel est attachée la **carte réseau de la VM EVE** (son accès de management). La VM EVE est elle-même reliée à `vmbr0` sur Proxmox, donc à ton réseau local. LNX1 se retrouve sur le même segment de couche 2 que ta box ou ton routeur : il obtient une adresse de ton serveur DHCP.

## Partie 3 : premiers conteneurs

### Tâche 6

```
$ docker run --rm hello-world
Hello from Docker!
$ docker run -d --name web -p 8080:80 nginx
$ docker ps
CONTAINER ID  IMAGE  COMMAND                 STATUS        PORTS                                   NAMES
3f1c2a9b7d10  nginx  "/docker-entrypoint.…"  Up 5 seconds  0.0.0.0:8080->80/tcp, :::8080->80/tcp  web
$ docker images
REPOSITORY    TAG     IMAGE ID      SIZE
nginx         latest  …             188MB
hello-world   latest  …             13.3kB
```

### Tâche 7

```
$ docker inspect -f '{{.NetworkSettings.IPAddress}}' web
172.17.0.2
$ ip -br addr show docker0
docker0   UP   172.17.0.1/16
$ bridge link
5: veth3a1b2c4@if4: <BROADCAST,MULTICAST,UP,LOWER_UP> master docker0 state forwarding
$ sudo iptables -t nat -L -n -v
Chain POSTROUTING
 MASQUERADE  all  --  172.17.0.0/16  0.0.0.0/0
Chain DOCKER
 DNAT        tcp  --  0.0.0.0/0      0.0.0.0/0    tcp dpt:8080 to:172.17.0.2:80
```

| Élément Docker | Équivalent réseau |
|---|---|
| `docker0` | Un **switch** (pont) interne, dont LNX1 est la passerelle (`172.17.0.1`) |
| Paire `veth` | Un **câble** virtuel : un bout dans le conteneur (`eth0`), l'autre branché sur `docker0` |
| `MASQUERADE` | Du **PAT** sur l'adresse de sortie de l'hôte (lab 1.08) |
| `DNAT … dpt:8080` | Une **redirection de port** (NAT statique de port, lab 1.08) |

### Tâche 8

```
PC1> ping 192.168.100.10 -P 6 -p 8080
Connect   8080@192.168.100.10 seq=1 ttl=63 time=2.3 ms

R1# telnet 192.168.100.10 8080
Trying 192.168.100.10, 8080 ... Open
GET / HTTP/1.0

HTTP/1.1 200 OK
Server: nginx/1.27.x
...
<title>Welcome to nginx!</title>
```

PC1 **ne peut pas** joindre `172.17.0.2` : R1 n'a aucune route vers ce réseau, qui n'existe qu'à l'intérieur de LNX1. Même avec une route, le réseau de Docker n'est pas fait pour être joint de l'extérieur : on publie des ports.

## Partie 4 : réseaux Docker

### Tâche 9

```
$ docker network create --subnet 10.200.0.0/24 lab-net
$ docker run -d --name a1 --network lab-net alpine sleep 1d
$ docker run -d --name a2 --network lab-net alpine sleep 1d
$ docker exec a1 ping -c 2 a2
PING a2 (10.200.0.3): 56 data bytes
64 bytes from 10.200.0.3: seq=0 ttl=64 time=0.09 ms
$ docker exec a1 cat /etc/resolv.conf
nameserver 127.0.0.11
$ docker exec a1 ping -c 2 -W 1 172.17.0.2
2 packets transmitted, 0 packets received
```

Dans un réseau défini par l'utilisateur, le **DNS intégré de Docker** (`127.0.0.11`) résout les noms des conteneurs. Chaque réseau Docker est un pont distinct (`br-xxxx`) : Docker ajoute des règles qui empêchent deux réseaux de communiquer, comme deux VLAN sans routage entre eux. `a1` ne joint pas `web`.

## Partie 5 : à la main

### Tâche 10

```
$ sudo ip netns add boite
$ sudo ip link add veth-hote type veth peer name veth-boite
$ sudo ip link set veth-boite netns boite
$ sudo ip addr add 10.99.0.1/24 dev veth-hote && sudo ip link set veth-hote up
$ sudo ip netns exec boite ip addr add 10.99.0.2/24 dev veth-boite
$ sudo ip netns exec boite ip link set veth-boite up
$ sudo ip netns exec boite ping -c 2 10.99.0.1
64 bytes from 10.99.0.1: icmp_seq=1 ttl=64 time=0.05 ms
$ sudo ip netns exec boite ip route
10.99.0.0/24 dev veth-boite proto kernel scope link src 10.99.0.2
$ sudo ip netns exec boite ss -tlnp
State  Recv-Q  Send-Q  Local Address:Port  Peer Address:Port
```

L'espace de noms a ses propres interfaces, sa propre table de routage (sans route par défaut) et ses propres sockets (aucun service à l'écoute). C'est exactement ce que Docker crée pour chaque conteneur, avant d'y ajouter l'isolation des processus et des fichiers. Le principe est le même que les VRF des routeurs (lab 2.12) : plusieurs tables de routage indépendantes sur un même équipement.

### Tâche 11

```
$ docker rm -f a1 a2
$ docker network rm lab-net
$ sudo ip netns del boite        # supprime aussi veth-boite ; l'autre bout de la paire disparaît avec elle
$ docker ps -a ; docker network ls ; ip netns list ; ip link
```

Les quatre dernières commandes doivent ne plus montrer que l'état initial. Nettoyer, c'est aussi vérifier qu'on a bien compris ce qu'on avait créé.

## Réponses aux questions d'entretien

1. Le **type 1** s'installe directement sur le matériel (ESXi, Proxmox, Hyper-V). Le **type 2** est une application sur un système existant (VirtualBox, Workstation).
2. Une **VM** virtualise une machine complète avec son propre noyau : isolation forte, n'importe quel système. Un **conteneur** isole des processus sur le noyau de l'hôte : léger, rapide, idéal pour déployer des applications. Les deux se combinent souvent : des conteneurs dans des VM.
3. Un switch logiciel qui relie les cartes réseau virtuelles des VM entre elles et au réseau physique : vSwitch et vDS de VMware, pont Linux, Open vSwitch.
4. En **publiant un port** : l'hôte traduit son adresse et son port vers ceux du conteneur (DNAT), comme une redirection de port sur un routeur. En production, un répartiteur de charge ou un *ingress* Kubernetes joue ce rôle.
5. Une instance séparée de la pile réseau du noyau : interfaces, adresses, routes, règles de pare-feu et sockets propres.
6. Beaucoup de trafic entre serveurs dans le même datacenter (**est-ouest**), des **trunks** jusqu'aux hyperviseurs, et des VM qui se déplacent d'un serveur à l'autre en gardant leur adresse : il faut le même VLAN partout, ou une superposition comme VXLAN (Tome 3).
