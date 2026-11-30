# Solution · Lab 0.04 · Linux pour l'ingénieur réseau

> Le nom de l'interface (`ens3`, `eth0`…) et celui de la connexion NetworkManager dépendent de l'image. Les sorties sont données à titre indicatif.

Récapitulatif des commandes : [`configs/solution/LNX1-commandes.sh`](configs/solution/LNX1-commandes.sh).

## Partie 1

**Tâche 1.**

```
$ ip -br link
lo     UNKNOWN 00:00:00:00:00:00
ens3   UP      50:00:00:04:00:00
$ ip -br addr
$ ip route
$ cat /etc/os-release
```

**Tâche 2.**

```
$ nmcli con show
$ sudo nmcli con mod "Wired connection 1" ipv4.method manual \
       ipv4.addresses 192.168.10.10/24 ipv4.gateway 192.168.10.254
$ sudo nmcli con up "Wired connection 1"
$ ip -br addr
ens3   UP   192.168.10.10/24
$ ip route
default via 192.168.10.254 dev ens3 proto static metric 100
192.168.10.0/24 dev ens3 proto kernel scope link src 192.168.10.10
```

La configuration est enregistrée dans un fichier de connexion NetworkManager : elle survit au redémarrage. Sur Ubuntu Server, on utiliserait plutôt **netplan** (`/etc/netplan/*.yaml`, puis `sudo netplan apply`).

## Partie 2

**Tâche 3.**

```
$ ping -c 3 10.255.0.2
64 bytes from 10.255.0.2: icmp_seq=1 ttl=254 time=1.9 ms
$ ping -c 3 -s 1400 10.255.0.2
$ ip neigh
192.168.10.254 dev ens3 lladdr aa:bb:cc:00:02:00 REACHABLE
```

> **Piège fréquent** : si l'adresse a été ajoutée sur `lo` au lieu de `ens3` (`ip addr add 192.168.10.10/24 dev lo`), tout le préfixe 192.168.10.0/24 devient local, comme 127.0.0.0/8. LNX1 répond alors lui-même aux pings vers 192.168.10.254 : `ttl=64`, temps d'environ 0,02 ms, et le ping continue même si R1 est éteint. Correction : `sudo ip addr del 192.168.10.10/24 dev lo`, puis configurer `ens3`.

Une seule entrée ARP : pour joindre 10.255.0.2, hors de son réseau, LNX1 envoie la trame à **sa passerelle**. Il n'a besoin que de l'adresse MAC de R1. Le TTL de 254 (255 − 1) indique que la réponse a traversé un routeur : IOS émet ses réponses avec un TTL initial de 255.

**Tâche 4.**

```
$ tracepath -n 10.255.0.2
 1?: [LOCALHOST]                      pmtu 1500
 1:  192.168.10.254                    1.1ms
 2:  10.255.0.2                        1.8ms reached
```

Deux sauts. **pmtu** (*Path MTU*) est la plus grande taille de paquet transmissible sans fragmentation sur tout le chemin.

**Tâche 5.**

```
$ sudo ss -tulpn          # t=TCP u=UDP l=en écoute p=processus n=numérique
$ ss -tn
State  Recv-Q Send-Q  Local Address:Port      Peer Address:Port
ESTAB  0      0       192.168.10.10:41532     192.168.10.254:22
```

## Partie 3

**Tâche 6.** À la première connexion, SSH affiche l'**empreinte de la clé d'hôte** de R1 et demande de la valider. C'est la protection contre l'usurpation (*man-in-the-middle*) : on doit la comparer à une valeur connue (`show crypto key mypubkey rsa` sur R1). Une fois acceptée, elle est stockée dans `~/.ssh/known_hosts`. Si elle change un jour (clé régénérée, équipement remplacé… ou attaque), SSH refuse la connexion avec un avertissement.

**Tâche 7.**

```
$ scp admin@192.168.10.254:running-config ./R1.cfg
$ grep "ip address" R1.cfg
 ip address 192.168.10.254 255.255.255.0
 ip address 10.1.2.1 255.255.255.0
```

> Deux pièges classiques :
> - depuis **OpenSSH 9.0**, `scp` utilise le protocole SFTP par défaut, que le serveur SCP d'IOS ne parle pas. Ajoute l'option **`-O`** (ancien protocole SCP) : `scp -O admin@192.168.10.254:running-config ./R1.cfg`. Lubuntu 20.04 (OpenSSH 8.2) n'est pas concerné ;
> - si le client refuse les algorithmes d'un ancien IOS, on ajoute des options du type `-o KexAlgorithms=+diffie-hellman-group14-sha1`. Ce n'est normalement pas nécessaire avec IOS-XE 17.

**Tâche 8.**

```
$ echo "192.168.10.254 r1 r1.lab.local" | sudo tee -a /etc/hosts
$ ssh admin@r1
```

**Tâche 9.**

```
$ mkdir ~/partage && cd ~/partage && echo "Bonjour depuis LNX1" > notes.txt
$ python3 -m http.server 8000

R1# copy http://192.168.10.10:8000/notes.txt unix:notes.txt
Destination filename [notes.txt]?
Accessing http://192.168.10.10:8000/notes.txt...
R1# more unix:notes.txt
Bonjour depuis LNX1
```

C'est la méthode la plus simple pour amener une image logicielle sur un équipement lors d'une mise à jour. HTTPS ou SCP la sécurisent.

## Partie 4

**Tâche 10.**

```
$ sudo tcpdump -ni ens3 icmp
IP 10.1.2.2 > 192.168.10.10: ICMP echo request, id 1, seq 0, length 80
IP 192.168.10.10 > 10.1.2.2: ICMP echo reply, id 1, seq 0, length 80
$ sudo tcpdump -ni ens3 -c 20 -w capture.pcap
```

Le fichier `.pcap` s'ouvre ensuite dans Wireshark.

**Tâche 11.**

```bash
for ip in 192.168.10.254 10.1.2.1 10.1.2.2 10.255.0.2; do
  if ping -c1 -W1 "$ip" >/dev/null; then echo "$ip OK"; else echo "$ip KO"; fi
done
```

**Tâche 12.** Voir le script de la solution. Le port 22 est **ouvert sur R1** et **fermé sur R2**. R2 n'a ni SSH configuré ni clés RSA : il répond par un TCP RST (*connection refused*), ce qui prouve qu'il est joignable. Un *timeout* aurait plutôt indiqué un filtrage ou un problème de routage. Ces trois lignes de Python sont le germe de l'automatisation réseau, que tu approfondiras avec Netmiko et Ansible (labs 1.20 et 2.39).

## Réponses aux questions d'entretien

1. La suite **iproute2** : `ip addr`, `ip route` et `ip neigh` (et `ss` remplace `netstat`).
2. `ss -tlnp` liste les sockets TCP **en écoute**, avec le processus. `ss -tn` liste les connexions TCP **établies**.
3. **SCP et SFTP** chiffrent les données et les identifiants, et authentifient le serveur. TFTP n'a aucune authentification ; FTP transmet les identifiants en clair.
4. **known_hosts** mémorise l'empreinte de la clé de chaque serveur déjà contacté, pour détecter un changement suspect.
5. `ss -tlnp | grep :22` sur le serveur. À distance : `nc -zv hôte 22`, `nmap -p 22 hôte`, ou un petit script Python.
