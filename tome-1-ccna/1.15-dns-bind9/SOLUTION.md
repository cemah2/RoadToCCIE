# Solution · Lab 1.15 · Un vrai serveur DNS : bind9

> Sorties abrégées, données à titre indicatif.

Fichiers de DNS1 : [`named.conf.options`](configs/solution/DNS1/named.conf.options), [`named.conf.local`](configs/solution/DNS1/named.conf.local), [`db.netcorp.lab`](configs/solution/DNS1/db.netcorp.lab), [`db.192.168.100`](configs/solution/DNS1/db.192.168.100), [`db.192.168.2`](configs/solution/DNS1/db.192.168.2). Configurations finales : [R1](configs/solution/R1.cfg), [R2](configs/solution/R2.cfg).

## Partie 1 : un serveur récursif

### Tâche 1

```
$ dig @127.0.0.1 www.cisco.com
;; flags: qr rd ra; QUERY: 1, ANSWER: 4, AUTHORITY: 0, ADDITIONAL: 1
;; ANSWER SECTION:
www.cisco.com.          3600  IN  CNAME  www.cisco.com.akadns.net.
...
;; Query time: 212 msec
;; SERVER: 127.0.0.1#53(127.0.0.1)
```

Dès son installation, bind9 est un **serveur récursif** : il part des serveurs racine et suit les délégations (`.com`, puis `cisco.com`…) jusqu'à la réponse. `ra` (*recursion available*) indique qu'il accepte de faire ce travail pour le client. La seconde requête répond en 0 à 1 ms : la réponse est dans le **cache**, pour la durée de son TTL.

### Tâche 2

Voir [`named.conf.options`](configs/solution/DNS1/named.conf.options).

```
$ sudo named-checkconf
$ sudo systemctl reload named
```

Un serveur récursif ouvert à tous peut servir d'amplificateur dans une attaque par déni de service (petite requête, grosse réponse, adresse source usurpée) : on le réserve aux réseaux internes.

## Partie 2 : la zone netcorp.lab

### Tâche 3

[`named.conf.local`](configs/solution/DNS1/named.conf.local) et [`db.netcorp.lab`](configs/solution/DNS1/db.netcorp.lab).

```
$ sudo named-checkzone netcorp.lab /etc/bind/db.netcorp.lab
zone netcorp.lab/IN: loaded serial 2026120102
OK
$ dig @127.0.0.1 www.netcorp.lab
;; flags: qr aa rd ra; QUERY: 1, ANSWER: 2
;; ANSWER SECTION:
www.netcorp.lab.        3600  IN  CNAME  intranet.netcorp.lab.
intranet.netcorp.lab.   3600  IN  A      192.168.2.80
```

`aa` (*authoritative answer*) : la réponse vient d'un serveur qui **fait autorité** pour la zone, pas d'un cache. Pour un CNAME, le serveur ajoute de lui-même la résolution du nom cible.

### Tâche 4

[`db.192.168.100`](configs/solution/DNS1/db.192.168.100) et [`db.192.168.2`](configs/solution/DNS1/db.192.168.2).

```
$ dig -x 192.168.2.80 +short
intranet.netcorp.lab.
```

Les zones inverses servent aux journaux, aux outils de supervision et au `traceroute`, qui affichent des noms plutôt que des adresses. Elles servent aussi à certains contrôles de sécurité (serveurs de messagerie).

### Tâche 5

```
$ dig @127.0.0.1 ftp.netcorp.lab
;; status: NXDOMAIN
;; ANSWER SECTION:
ftp.netcorp.lab.   3600 IN CNAME intranet.netcorp.lab.netcorp.lab.
```

Sans point final, `intranet.netcorp.lab` est un nom **relatif** : bind9 y ajoute la zone et obtient `intranet.netcorp.lab.netcorp.lab.`, qui n'existe pas. Correction : `intranet.netcorp.lab.` (avec le point), ou simplement `intranet`. C'est l'erreur de zone la plus fréquente, et `named-checkzone` ne la voit pas, car la syntaxe est correcte.

L'oubli : le **numéro de série**. Un serveur secondaire compare le numéro de série du SOA (toutes les `refresh` secondes, ou à réception d'un `NOTIFY`) et ne transfère la zone que s'il a augmenté. D'où la convention `AAAAMMJJnn` : `2026120101`, puis `2026120102` pour la deuxième modification du jour.

## Partie 3 : les clients

### Tâche 6

```
R1(config)# ip domain lookup
R1(config)# ip domain name netcorp.lab
R1(config)# ip name-server 192.168.100.53

R1# ping intranet
Translating "intranet"...domain server (192.168.100.53) [OK]
Sending 5, 100-byte ICMP Echos to 192.168.2.80, timeout is 2 seconds:
!!!!!
R1# ping www.cisco.com
Translating "www.cisco.com"...domain server (192.168.100.53) [OK]
Sending 5, 100-byte ICMP Echos to 23.x.x.x, timeout is 2 seconds:
.....
```

- `intranet` est complété par le domaine (`intranet.netcorp.lab`), résolu par DNS1, puis joint.
- `www.cisco.com` est **résolu** (DNS1 a accès à Internet), mais le ping échoue : R1 n'a aucune route vers Internet. La résolution et la connectivité sont deux problèmes distincts, et on teste toujours les deux séparément.

### Tâche 7

```
R1(config)# ip dhcp pool LAN1
R1(dhcp-config)#  dns-server 192.168.100.53
R1(dhcp-config)#  domain-name netcorp.lab

PC1> ip dhcp
DDORA IP 192.168.1.1/24 GW 192.168.1.254
PC1> show ip
DNS         : 192.168.100.53
DOMAIN NAME : netcorp.lab
PC1> ping www.netcorp.lab
www.netcorp.lab resolved to 192.168.2.80
84 bytes from 192.168.2.80 icmp_seq=1 ttl=62 time=1.2 ms
```

### Tâche 8

```
R1# telnet www 80
Translating "www"...domain server (192.168.100.53) [OK]
Trying www.netcorp.lab (192.168.2.80, 80)... Open
GET / HTTP/1.0

HTTP/1.1 401 Unauthorized         <- ou 200 OK : le serveur a répondu
```

## Partie 4 : comprendre et dépanner

### Tâche 9

Après `reload`, DNS1 relit la zone : il répond `192.168.2.81` **immédiatement**, même sans changement du numéro de série. Le serveur primaire n'en a pas besoin, ce sont les secondaires qui s'en servent. Un client qui a interrogé le serveur juste avant la modification garde l'ancienne réponse **jusqu'à expiration du TTL**, soit jusqu'à une heure. En prévision d'un changement d'adresse, on baisse le TTL de l'enregistrement quelques heures avant (par exemple à 300 s), puis on le remonte après.

### Tâche 10

Les requêtes et les réponses utilisent **UDP, port 53**. Le DNS passe en **TCP 53** quand la réponse est trop grande pour UDP (drapeau `TC`, *truncated*, dans la réponse UDP) et pour les transferts de zone (AXFR, IXFR). Un pare-feu qui ne laisse passer que l'UDP 53 casse donc certaines résolutions.

## Réponses aux questions d'entretien

1. Un serveur **qui fait autorité** détient les données d'une zone et y répond avec le drapeau `aa`. Un serveur **récursif** cherche la réponse pour le compte du client, en interrogeant les serveurs qui font autorité, et la garde en cache.
2. **SOA** : paramètres de la zone (serveur primaire, contact, numéro de série, minuteries). **NS** : serveurs qui font autorité. **A** / **AAAA** : nom → IPv4 / IPv6. **CNAME** : alias vers un autre nom. **MX** : serveurs de messagerie du domaine, avec leur priorité. **PTR** : adresse → nom (zones inverses).
3. Les serveurs secondaires ne voient pas la modification et continuent à servir l'ancienne version de la zone.
4. UDP 53 pour les requêtes courantes, TCP 53 pour les grandes réponses et les transferts de zone. DNS sur TLS (DoT) utilise TCP 853, et DNS sur HTTPS (DoH) TCP 443.
5. `ping <adresse IP>` d'un site connu : si ça marche, la connectivité est bonne. Puis `nslookup <nom>` (ou `ping <nom>`) : si la résolution échoue, c'est le DNS.
6. Il peut servir d'**amplificateur** dans les attaques DDoS par réflexion, et son cache peut être empoisonné plus facilement.
