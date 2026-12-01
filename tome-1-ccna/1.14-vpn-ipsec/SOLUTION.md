# Solution · Lab 1.14 · VPN IPsec site à site : crypto map et VTI

> Sorties abrégées, données à titre indicatif.

Configurations finales (partie 3, VTI et OSPF) : [R1](configs/solution/R1.cfg) et [R2](configs/solution/R2.cfg).

## Partie 1

### Tâche 1

Vers `198.51.100.1`, le PAT traduit la source en `203.0.113.2`, une adresse que l'ISP sait joindre. Vers `192.168.2.10`, R1 envoie aussi le paquet à l'ISP (route par défaut, après PAT). L'ISP n'a **aucune route** vers `192.168.2.0/24` et le jette.

## Partie 2 : crypto map

### Tâche 2 (R1 ; sur R2, inverser les adresses et les noms)

```
R1(config)# crypto ikev2 proposal PROP-AES256
R1(config-ikev2-proposal)#  encryption aes-cbc-256
R1(config-ikev2-proposal)#  integrity sha256
R1(config-ikev2-proposal)#  group 19
R1(config)# crypto ikev2 policy POL-VPN
R1(config-ikev2-policy)#  proposal PROP-AES256
R1(config)# crypto ikev2 keyring KR-VPN
R1(config-ikev2-keyring)#  peer AGENCE
R1(config-ikev2-keyring-peer)#   address 203.0.113.6
R1(config-ikev2-keyring-peer)#   pre-shared-key Vpn!Lab2026
R1(config)# crypto ikev2 profile PROF-AGENCE
R1(config-ikev2-profile)#  match identity remote address 203.0.113.6 255.255.255.255
R1(config-ikev2-profile)#  authentication remote pre-share
R1(config-ikev2-profile)#  authentication local pre-share
R1(config-ikev2-profile)#  keyring local KR-VPN
```

| Élément | Rôle |
|---|---|
| Proposition | Les algorithmes acceptés pour protéger la négociation elle-même (SA IKE) |
| Politique | Associe les propositions aux pairs (ici, à tous) |
| Trousseau | Les clés prépartagées, par pair |
| Profil | Identifie le pair distant et la méthode d'authentification |

### Tâche 3

```
R1(config)# crypto ipsec transform-set TS-AES256 esp-aes 256 esp-sha256-hmac
R1(cfg-crypto-trans)#  mode tunnel
R1(config)# ip access-list extended VPN-SIEGE-AGENCE
R1(config-ext-nacl)#  permit ip 192.168.1.0 0.0.0.255 192.168.2.0 0.0.0.255
R1(config)# crypto map CMAP 10 ipsec-isakmp
R1(config-crypto-map)#  set peer 203.0.113.6
R1(config-crypto-map)#  set transform-set TS-AES256
R1(config-crypto-map)#  set ikev2-profile PROF-AGENCE
R1(config-crypto-map)#  match address VPN-SIEGE-AGENCE
R1(config)# interface GigabitEthernet2
R1(config-if)#  crypto map CMAP
```

Sur R2, l'ACL est le **miroir** de celle de R1 : `permit ip 192.168.2.0 0.0.0.255 192.168.1.0 0.0.0.255`. Des ACL qui ne sont pas symétriques sont une cause fréquente d'échec : la négociation de la phase IPsec propose des « sélecteurs de trafic » qui doivent correspondre.

### Tâche 4 : NAT contre VPN

```
R1# show ip nat translations
Pro  Inside global         Inside local          Outside local         Outside global
icmp 203.0.113.2:1         192.168.1.10:1        192.168.2.10:1        192.168.2.10:1
```

Le paquet est **traduit avant d'être chiffré**. Avec la source `203.0.113.2`, il ne correspond plus à `VPN-SIEGE-AGENCE` et part en clair vers l'ISP. Correction, sur chaque routeur :

```
R1(config)# no ip nat inside source list NAT-LAN interface GigabitEthernet2 overload
R1(config)# no ip access-list standard NAT-LAN
R1(config)# ip access-list extended NAT-LAN
R1(config-ext-nacl)#  deny   ip 192.168.1.0 0.0.0.255 192.168.2.0 0.0.0.255
R1(config-ext-nacl)#  permit ip 192.168.1.0 0.0.0.255 any
R1(config)# ip nat inside source list NAT-LAN interface GigabitEthernet2 overload
R1# clear ip nat translation *
```

> IOS refuse de supprimer la règle de NAT tant que des traductions existent : vide-les d'abord, ou ajoute le mot-clé `forced`.

Le premier ping perd souvent un ou deux paquets : le temps de la négociation IKE.

### Tâche 5

```
R1# show crypto ikev2 sa
 Tunnel-id Local                 Remote                fvrf/ivrf            Status
1          203.0.113.2/500       203.0.113.6/500       none/none            READY
      Encr: AES-CBC, keysize: 256, PRF: SHA256, Hash: SHA256, DH Grp:19, Auth sign: PSK, Auth verify: PSK
      Life/Active Time: 86400/52 sec

R1# show crypto ipsec sa
interface: GigabitEthernet2
    Crypto map tag: CMAP, local addr 203.0.113.2
   local  ident (addr/mask/prot/port): (192.168.1.0/255.255.255.0/0/0)
   remote ident (addr/mask/prot/port): (192.168.2.0/255.255.255.0/0/0)
   current_peer 203.0.113.6 port 500
    #pkts encaps: 9, #pkts encrypt: 9, #pkts digest: 9
    #pkts decaps: 9, #pkts decrypt: 9, #pkts verify: 9
     inbound esp sas:
      spi: 0x8A1C2F3B(2317102907)
        transform: esp-256-aes esp-sha256-hmac ,
        in use settings ={Tunnel, }
```

Dans la capture, l'opérateur ne voit que des paquets **ESP** (protocole IP 50) entre `203.0.113.2` et `203.0.113.6`, et l'échange IKE initial (UDP 500). Les adresses des PC et le contenu des pings sont chiffrés : il ne peut voir ni qui communique à l'intérieur des LAN, ni ce qui est échangé.

## Partie 3 : VTI

### Tâche 6

```
R1(config)# interface GigabitEthernet2
R1(config-if)#  no crypto map CMAP
R1(config)# crypto ipsec profile IPSEC-VTI
R1(ipsec-profile)#  set transform-set TS-AES256
R1(ipsec-profile)#  set ikev2-profile PROF-AGENCE
R1(config)# interface Tunnel0
R1(config-if)#  ip address 172.16.12.1 255.255.255.252
R1(config-if)#  tunnel source GigabitEthernet2
R1(config-if)#  tunnel destination 203.0.113.6
R1(config-if)#  tunnel mode ipsec ipv4
R1(config-if)#  tunnel protection ipsec profile IPSEC-VTI
R1(config)# ip route 192.168.2.0 255.255.255.0 Tunnel0
```

Avec une VTI, **c'est le routage qui décide** de ce qui est chiffré : tout ce qui sort par `Tunnel0` est protégé. Plus d'ACL de trafic intéressant à maintenir en miroir des deux côtés.

### Tâche 7

```
R1(config)# no ip route 192.168.2.0 255.255.255.0 Tunnel0
R1(config)# router ospf 1
R1(config-router)#  router-id 10.255.0.1
R1(config-router)#  passive-interface GigabitEthernet1
R1(config-router)#  network 172.16.12.0 0.0.0.3 area 0
R1(config-router)#  network 192.168.1.0 0.0.0.255 area 0

R1# show ip ospf neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
10.255.0.2        0   FULL/  -        00:00:35    172.16.12.2     Tunnel0
```

Une crypto map ne chiffre que de l'unicast décrit par son ACL. Les *hellos* OSPF sont envoyés en **multicast** (`224.0.0.5`), que la crypto map ne transporte pas. On contournait historiquement le problème avec GRE sur IPsec. La VTI est une vraie interface point à point, qui transporte le multicast : les protocoles de routage y fonctionnent directement. Le réseau point à point sur un tunnel explique aussi l'absence de DR (`FULL/ -`).

### Tâche 8

Non. La NAT ne s'applique qu'au trafic qui passe d'une interface *inside* à une interface *outside*. Le trafic vers l'agence sort désormais par `Tunnel0`, qui n'est pas *outside* : il n'est pas traduit. L'exemption reste sans effet, et sans danger. Le paquet chiffré, lui, sort bien par `GigabitEthernet2`, mais avec les adresses publiques des routeurs comme source et destination.

## Partie 4 : dépannage

### Tâche 9

```
R2# show crypto ikev2 sa
(vide, ou SA en état IN-NEG puis supprimée)
R1# debug crypto ikev2
IKEv2:(SESSION ID = 3,SA ID = 1):Verification of peer's authentication data FAILED
IKEv2:(SESSION ID = 3,SA ID = 1):Auth exchange failed
```

IKE_SA_INIT réussit (mêmes algorithmes, échange Diffie-Hellman), mais **IKE_AUTH** échoue : le contrôle d'authentification calculé avec la clé locale ne correspond pas.

### Tâche 10

Avec des groupes Diffie-Hellman différents, aucune proposition commune n'est trouvée : c'est **IKE_SA_INIT**, le premier échange, qui échoue (`NO_PROPOSAL_CHOSEN`). Dans les messages, cette erreur pointe toujours vers un désaccord sur les algorithmes.

## Partie 5 : les autres VPN

### Tâche 11

| VPN | Protocoles | Mode IPsec | Qui termine | Cas d'usage |
|---|---|---|---|---|
| Site à site IPsec | IKEv2 (UDP 500, 4500 avec NAT-T), ESP (protocole IP 50) | **Tunnel** : tout le paquet d'origine est encapsulé dans un nouveau paquet entre les deux passerelles | Les deux routeurs ou pare-feu | Relier deux réseaux en permanence (siège, agence, cloud) |
| Accès distant IPsec/IKEv2 | IKEv2 avec authentification EAP ou certificat, ESP, souvent dans UDP 4500 | Tunnel (le poste reçoit une adresse interne virtuelle) | Le poste (client natif Windows, macOS, iOS, Android ou Cisco Secure Client) et une passerelle (ASA, FTD, FortiGate, routeur FlexVPN) | Télétravail, techniciens en déplacement ; profite du client intégré aux systèmes |
| Accès distant SSL/TLS | TLS sur TCP 443 (DTLS sur UDP 443 pour les performances) | Pas d'IPsec : le tunnel est dans TLS | Le poste (client, ou navigateur en mode « sans client » pour des applications web) et une passerelle | Télétravail quand les pare-feu de l'hôtel ou du client bloquent tout sauf le 443 ; postes non gérés |
| GRE + IPsec, DMVPN | GRE (protocole IP 47) encapsulé par ESP ; NHRP et mGRE pour DMVPN | **Transport** suffit : GRE a déjà créé un paquet entre les deux passerelles, inutile de rajouter un en-tête IP | Routeurs | Faire passer du multicast et des protocoles de routage (OSPF, EIGRP) dans le VPN ; réseaux maillés d'agences (lab 2.21) |
| WireGuard | UDP, cryptographie moderne à clés fixes (Curve25519, ChaCha20) | Pas d'IPsec | Serveurs Linux, routeurs libres, postes | Simplicité et performance ; pas de négociation à la IKE, donc peu de paramètres à faire correspondre, mais pas de gestion d'identités intégrée |

Le mode **transport** protège la charge utile mais garde l'en-tête IP d'origine : il ne convient que quand les deux extrémités IPsec **sont** la source et la destination des paquets (deux hôtes, ou deux routeurs qui protègent un tunnel GRE qu'ils terminent eux-mêmes). Il économise 20 octets par paquet. Entre deux passerelles qui protègent le trafic d'autres machines, l'en-tête d'origine porte les adresses privées des hôtes : il faut un nouvel en-tête avec les adresses publiques des passerelles pour traverser Internet, d'où le mode tunnel obligatoire ; c'est aussi lui qui cache le plan d'adressage interne.

## Réponses aux questions d'entretien

1. **Confidentialité** (chiffrement), **intégrité** (les données n'ont pas été modifiées), **authentification** de l'origine (elles viennent bien du pair) et **protection contre le rejeu**.
2. **ESP** chiffre et authentifie la charge utile. **AH** authentifie le paquet entier, en-tête IP compris, mais ne chiffre rien. Il est incompatible avec la NAT, puisque la modification des adresses invalide son contrôle d'intégrité. ESP couvre presque tous les besoins.
3. **IKE_SA_INIT** : choix des algorithmes, échange Diffie-Hellman et nonces, création d'un canal chiffré. **IKE_AUTH** : authentification mutuelle (clé prépartagée ou certificats) et création de la première SA IPsec (*CHILD_SA*) avec ses sélecteurs de trafic.
4. Parce que la NAT est appliquée **avant** le chiffrement sur l'interface de sortie. Le paquet traduit ne correspond plus au trafic à protéger, et il part en clair vers Internet.
5. Routage dynamique et multicast dans le tunnel, configuration plus simple (plus d'ACL miroir), une interface qui a un état et des compteurs, et qui peut recevoir de la QoS, des ACL ou de la NAT.
6. **Site à site** : deux passerelles relient deux réseaux, de façon permanente et invisible pour les utilisateurs. **Accès distant** : un poste isolé, équipé d'un client VPN, se connecte au réseau de l'entreprise, à la demande, avec une authentification individuelle.
