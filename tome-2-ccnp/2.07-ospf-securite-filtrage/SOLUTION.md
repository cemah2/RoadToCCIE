# Solution · Lab 2.07 · OSPF : lien virtuel, authentification et filtrage

> Sorties abrégées, données à titre indicatif.

## Partie 1 : l'usine invisible

### Tâche 1

```
R1# ping 192.168.40.1
.....
R1# show ip route ospf
O        10.255.0.2/32 [110/11] via 10.1.2.2, Ethernet0/0
O IA     10.2.3.0/24 [110/20] via 10.1.2.2, Ethernet0/0
O IA     10.255.0.3/32 [110/21] via 10.1.2.2, Ethernet0/0
```

R1 et R2 voient la zone 1 (préfixes `10.2.3.0/24` et `10.255.0.3/32`) mais **rien** de la zone 2.

R3 a des interfaces dans les zones 1 et 2, mais aucune dans la zone 0. La zone 2 viole la règle de base : **toute zone doit toucher la zone 0**.

- Avec l'implémentation Cisco (RFC 3509), R3 ne se comporte pas en ABR, faute d'adjacence dans la zone 0 : il ne génère pas de LSA de type 3 entre les zones 1 et 2.
- Même s'il le faisait, R2, qui est ABR, ignorerait pour le routage les LSA de type 3 reçus d'une zone autre que la zone 0. C'est ce qui empêche les boucles entre zones.

R4 ne voit que la zone 2.

### Tâche 2

Le lien virtuel relie **R2** (ABR de la zone 0) et **R3**, à travers la **zone 1** (zone de transit), en désignant chaque extrémité par son **identifiant de routeur** :

```
R2(config)# router ospf 1
R2(config-router)#  area 1 virtual-link 10.255.0.3
R3(config)# router ospf 1
R3(config-router)#  area 1 virtual-link 10.255.0.2

R2# show ip ospf virtual-links
Virtual Link OSPF_VL0 to router 10.255.0.3 is up
  Run as demand circuit
  DoNotAge LSA allowed.
  Transit area 1, via interface Ethernet0/1
  Transmit Delay is 1 sec, State POINT_TO_POINT,
    Adjacency State FULL (Hello suppressed)

R2# show ip ospf neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
10.255.0.3        0   FULL/  -           -        10.2.3.3        OSPF_VL0
10.255.0.3        0   FULL/  -        00:00:35    10.2.3.3        Ethernet0/1
10.255.0.1        0   FULL/  -        00:00:31    10.1.2.1        Ethernet0/0
```

R3 a maintenant une adjacence dans la zone 0 : il devient ABR. R1 reçoit `192.168.40.0/24` à `192.168.43.0/24` en `O IA`, avec une métrique de 31 (3 liens à 10, plus la loopback). Le lien virtuel est un **circuit à la demande** : pas de *hellos* périodiques, les LSA y portent le bit *DoNotAge*.

### Tâche 3

Le lien virtuel fait dépendre la zone 0 de la zone 1 : une panne dans la zone de transit coupe la zone 2. Il complique aussi le dépannage, l'authentification (partie 2) et les zones de transit, qui ne peuvent pas être *stub*. On l'utilise pour une **migration** (fusion de deux domaines OSPF, rachat) ou pour réparer une zone 0 coupée en deux. La solution propre : un **lien physique** (ou un tunnel GRE) entre R3 et la zone 0, ou intégrer le lien R2–R3 dans la zone 0.

## Partie 2 : l'authentification

### Tâche 4

```
R1(config)# interface Ethernet0/0
R1(config-if)#  ip ospf message-digest-key 1 md5 Ospf!Backbone
R1(config)# router ospf 1
R1(config-router)#  area 0 authentication message-digest
```

Même chose sur R2. Le voisinage R1–R2 remonte dès que les deux côtés sont configurés. Mais le **lien virtuel tombe** :

```
R2#
%OSPF-5-ADJCHG: Process 1, Nbr 10.255.0.3 on OSPF_VL0 from FULL to DOWN, Neighbor Down: Dead timer expired
```

Le lien virtuel est une interface de la **zone 0** : sur R2, `area 0 authentication message-digest` s'applique aussi à lui, alors que R3 n'utilise aucune authentification et qu'aucune clé n'est définie pour le lien virtuel. Correction sur les deux extrémités :

```
R2(config-router)#  area 1 virtual-link 10.255.0.3 message-digest-key 1 md5 Ospf!Backbone
R3(config-router)#  area 0 authentication message-digest
R3(config-router)#  area 1 virtual-link 10.255.0.2 message-digest-key 1 md5 Ospf!Backbone
```

R3 n'a pourtant aucune interface physique dans la zone 0, mais il a le lien virtuel : il doit connaître le mode d'authentification de la zone 0.

### Tâche 5

```
R2(config)# key chain OSPF-ZONE1
R2(config-keychain)#  key 1
R2(config-keychain-key)#   key-string Ospf!Zone1
R2(config-keychain-key)#   cryptographic-algorithm hmac-sha-256
R2(config)# interface Ethernet0/1
R2(config-if)#  ip ospf authentication key-chain OSPF-ZONE1

R2# show ip ospf interface Ethernet0/1 | include uthentication|Sending
  Cryptographic authentication enabled
    Sending SA: Key 1, Algorithm HMAC-SHA-256 - key chain OSPF-ZONE1
```

Même chose sur R3. Les paquets du lien virtuel traversent physiquement le lien R2–R3, mais ils appartiennent à la **zone 0** : ils sont protégés par la clé MD5 du lien virtuel, `Ospf!Backbone`, et pas par la *key chain* de la zone 1.

### Tâche 6

Le voisinage tombe à l'expiration du *dead interval* (40 s au plus) :

```
R2# debug ip ospf adj
OSPF-1 ADJ   Et0/1: Rcv pkt from 10.2.3.3 : Mismatched Authentication Key - Message Digest Key 1
```

Le lien virtuel tombe aussi : il dépend du voisinage dans la zone de transit. On remet la bonne clé, puis `undebug all`.

## Partie 3 : le filtrage

### Tâche 7

Le LSA de type 3 du laboratoire est généré par **R3**, l'ABR de la zone 2. Seul lui peut l'empêcher d'exister :

```
R3(config)# ip prefix-list PL-SANS-LABO seq 5 deny 192.168.43.0/24
R3(config)# ip prefix-list PL-SANS-LABO seq 10 permit 0.0.0.0/0 le 32
R3(config)# router ospf 1
R3(config-router)#  area 2 filter-list prefix PL-SANS-LABO out

R2# show ip ospf database summary 192.168.43.0
            OSPF Router with ID (10.255.0.2) (Process ID 1)
R2#
```

Aucun LSA, ni dans la zone 0 ni dans la zone 1. `out` signifie « à la sortie de la zone 2, vers les autres zones ». On aurait aussi pu écrire `area 0 filter-list prefix … in` et `area 1 filter-list prefix … in` (« à l'entrée de chaque zone »). La seconde ligne de la liste est indispensable : sans elle, le refus implicite bloquerait tout.

### Tâche 8

```
R1(config)# ip prefix-list PL-SANS-SUPERVISION seq 5 deny 192.168.42.0/24
R1(config)# ip prefix-list PL-SANS-SUPERVISION seq 10 permit 0.0.0.0/0 le 32
R1(config)# router ospf 1
R1(config-router)#  distribute-list prefix PL-SANS-SUPERVISION in

R1# show ip ospf database summary 192.168.42.0 | include Link State ID|Advertising
  Link State ID: 192.168.42.0 (summary Network Number)
  Advertising Router: 10.255.0.3
R1# show ip route 192.168.42.0
% Network not in table
```

Le LSA est **toujours dans la base** de R1 : OSPF est un protocole à état de liens, tous les routeurs d'une zone doivent avoir la même base. `distribute-list in` ne fait qu'empêcher l'**installation** de la route dans la table de routage de R1. R2 n'est pas touché : il a toujours la route.

Danger : si R1 était sur le chemin d'autres routeurs vers `192.168.42.0/24`, ceux-ci continueraient à lui envoyer le trafic, que R1 détruirait (ou enverrait vers sa route par défaut) : un **trou noir**.

### Tâche 9

OSPF ne s'échange pas des routes, mais des LSA, que chaque routeur doit relayer tels quels dans sa zone. Un routeur ne peut donc pas « ne pas annoncer » une route interne à ses voisins. `distribute-list out` ne fonctionne que sur un **ASBR**, pour filtrer des routes **redistribuées** avant qu'elles ne deviennent des LSA de type 5 ou 7.

## Réponses aux questions d'entretien

1. Pour raccorder à la zone 0 une zone qui ne la touche pas, ou pour recoller une zone 0 coupée en deux, en général pendant une migration. La zone de transit ne peut pas être *stub* ni NSSA, et doit avoir une connectivité complète.
2. Aucune (type 0), en clair (type 1, à proscrire), MD5 (type 2), et HMAC-SHA (RFC 5709) par *key chain* sur IOS-XE. On recommande HMAC-SHA-256 : MD5 est cryptographiquement faible.
3. Parce que le lien virtuel appartient à la zone 0 : l'authentification de la zone s'applique à lui, et il faut configurer la même méthode et une clé aux deux extrémités.
4. `area filter-list` empêche un ABR de générer des LSA de type 3 (effet sur toute une zone). `distribute-list in` empêche l'installation de routes sur **un** routeur (la base est inchangée). `area range … not-advertise` supprime les préfixes contenus dans une plage, sur un ABR.
5. Parce que les autres routeurs continuent à calculer des chemins qui passent par ce routeur, qui n'a pas la route.
6. Avec une *key chain* et plusieurs clés : on ajoute la nouvelle clé partout (les routeurs envoient alors avec la plus récente et acceptent les deux), on vérifie, puis on retire l'ancienne. En MD5 classique, IOS gère aussi plusieurs `message-digest-key` en parallèle (*rollover*).
