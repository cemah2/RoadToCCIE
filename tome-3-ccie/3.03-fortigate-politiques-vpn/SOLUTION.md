# Solution · Lab 3.03 · FortiGate : politiques, NAT, publication et VPN IPsec

> Sorties abrégées, données à titre indicatif : la présentation varie selon la version de FortiOS.

## Partie 1 : mise en service

### Tâche 1

```
FGT-BX # get system status
Version: FortiGate-VM64-KVM v7.6.8,build...
Serial-Number: FGVMEV...
License Status: Valid
VM Resources: 1 CPU/1 allowed, 2007 MB RAM/2048 MB allowed
...
FGT-BX # get router info routing-table all
S*      0.0.0.0/0 [10/0] via 198.51.100.1, port1, [1/0]
C       10.9.0.0/24 is directly connected, port2
C       198.51.100.0/29 is directly connected, port1
```

Le rôle (`wan`, `lan`) d'une interface ne change rien au filtrage : il adapte seulement l'interface web (options proposées, tableaux de bord).

### Tâche 2

```
FGT-BX # diagnose debug reset
FGT-BX # diagnose debug flow filter addr 192.0.2.1
FGT-BX # diagnose debug flow show function-name enable
FGT-BX # diagnose debug flow trace start 5
FGT-BX # diagnose debug enable
id=65308 trace_id=1 func=print_pkt_detail msg="vd-root:0 received a packet(proto=1, 10.9.0.10:3->192.0.2.1:2048) tun_id=0.0.0.0 from port2. type=8, code=0, id=3, seq=1."
id=65308 trace_id=1 func=init_ip_session_common msg="allocate a new session-00001a2b"
id=65308 trace_id=1 func=__vf_ip_route_input_rcu msg="find a route: flag=04000000 gw-198.51.100.1 via port1"
id=65308 trace_id=1 func=fw_forward_handler msg="Denied by forward policy check (policy 0)"
FGT-BX # diagnose debug disable
```

Le FortiGate trouve une route, puis cherche une politique de `port2` vers `port1` : il n'y en a aucune, la **politique implicite 0** refuse. Contrairement à l'ASA, il n'y a pas de niveaux de sécurité : **rien** ne passe d'une interface à une autre sans politique.

### Tâche 3

```
config firewall address
    edit "LAN-BX"
        set subnet 10.9.0.0 255.255.255.0
    next
end
config firewall policy
    edit 1
        set name "LAN-vers-Internet"
        set srcintf "port2"
        set dstintf "port1"
        set srcaddr "LAN-BX"
        set dstaddr "all"
        set action accept
        set schedule "always"
        set service "ALL"
        set nat enable
        set logtraffic all
    next
end

FGT-BX # diagnose sys session filter dst 192.0.2.1
FGT-BX # diagnose sys session list
session info: proto=6 proto_state=01 duration=3 expire=3597 timeout=3600 ...
policy_id=1 ...
hook=post dir=org act=snat 10.9.0.10:51234->192.0.2.1:80(198.51.100.2:51234)
hook=pre dir=reply act=dnat 192.0.2.1:80->198.51.100.2:51234(10.9.0.10:51234)
```

La source est traduite en `198.51.100.2`, l'adresse de l'interface de sortie (`act=snat`). Sur un FortiGate, la NAT de sortie est une **option de la politique** ; l'ASA la configure à part (lab 3.01). Le trafic vers le vrai Internet est traduit une seconde fois par INET vers `Cloud0`.

## Partie 2 : le VPN vers le siège

### Tâche 4 (SIEGE)

IOS-XE refuse `encryption des` (selon la version, la commande est rejetée ou acceptée avec un avertissement, mais la négociation échoue) : depuis IOS-XE 17.11, les algorithmes faibles sont interdits par défaut dans IPsec. On les autorise, on sauvegarde et on redémarre :

```
crypto engine compliance shield disable
do write memory
do reload
```

Puis :

```
crypto ikev2 proposal PROP-BX
 encryption des
 integrity sha256
 group 14
crypto ikev2 policy POL-BX
 proposal PROP-BX
crypto ikev2 keyring KR-BX
 peer BORDEAUX
  address 198.51.100.2
  pre-shared-key Bordeaux!2026
crypto ikev2 profile PROF-BX
 match identity remote address 198.51.100.2 255.255.255.255
 authentication remote pre-share
 authentication local pre-share
 keyring local KR-BX
 dpd 10 3 on-demand
crypto ipsec transform-set TS-BX esp-des esp-sha256-hmac
 mode tunnel
crypto ipsec profile IPSEC-BX
 set transform-set TS-BX
 set pfs group14
 set ikev2-profile PROF-BX
interface Tunnel0
 ip address 169.254.100.1 255.255.255.252
 tunnel source Ethernet0/0
 tunnel mode ipsec ipv4
 tunnel destination 198.51.100.2
 tunnel protection ipsec profile IPSEC-BX
ip route 10.9.0.0 255.255.255.0 Tunnel0
```

Avec une VTI, pas besoin d'exemption de NAT : le trafic vers `10.9.0.0/24` sort par `Tunnel0`, pas par l'interface `ip nat outside`.

### Tâche 5 (FGT-BX)

```
config vpn ipsec phase1-interface
    edit "SIEGE"
        set interface "port1"
        set ike-version 2
        set peertype any
        set net-device disable
        set proposal des-sha256
        set dhgrp 14
        set remote-gw 203.0.113.2
        set psksecret "Bordeaux!2026"
        set dpd on-idle
    next
end
config vpn ipsec phase2-interface
    edit "SIEGE"
        set phase1name "SIEGE"
        set proposal des-sha256
        set dhgrp 14
        set auto-negotiate enable
    next
end
config system interface
    edit "SIEGE"
        set ip 169.254.100.2 255.255.255.255
        set remote-ip 169.254.100.1 255.255.255.252
        set allowaccess ping
    next
end
config router static
    edit 2
        set dst 10.1.0.0 255.255.0.0
        set device "SIEGE"
    next
end
```

`phase1-interface` crée automatiquement une interface virtuelle du même nom : c'est un VPN **par routage**, l'équivalent de la VTI. Les sélecteurs de la phase 2 restent à `0.0.0.0/0` des deux côtés, comme ceux d'une VTI Cisco. Dans FortiOS 7.6, un VPN par politique (`phase1`, sans `-interface`) ne se crée plus qu'en CLI.

```
FGT-BX # get vpn ipsec tunnel summary
'SIEGE' 203.0.113.2:0  selectors(total,up): 1/1  rx(pkt,err): 0/0  tx(pkt,err): 0/0

FGT-BX # diagnose vpn ike gateway list name SIEGE
name: SIEGE
version: 2
interface: port1 3
addr: 198.51.100.2:500 -> 203.0.113.2:500
...
  status: established 42-42s ago = 10ms
  proposal: des-sha256

SIEGE# show crypto ikev2 sa
 Tunnel-id Local                 Remote                fvrf/ivrf            Status
1          203.0.113.2/500       198.51.100.2/500      none/none            READY
      Encr: DES, PRF: SHA256, Hash: SHA256, DH Grp:14, Auth sign: PSK, Auth verify: PSK
```

### Tâche 6

```
config firewall address
    edit "LAN-SIEGE"
        set subnet 10.1.0.0 255.255.0.0
    next
end
config firewall policy
    edit 2
        set name "BX-vers-Siege"
        set srcintf "port2"
        set dstintf "SIEGE"
        set srcaddr "LAN-BX"
        set dstaddr "LAN-SIEGE"
        set action accept
        set schedule "always"
        set service "ALL"
        set logtraffic all
    next
    edit 3
        set name "Siege-vers-BX"
        set srcintf "SIEGE"
        set dstintf "port2"
        set srcaddr "LAN-SIEGE"
        set dstaddr "LAN-BX"
        set action accept
        set schedule "always"
        set service "ALL"
        set logtraffic all
    next
end

PC-SIEGE> ping 10.9.0.20
84 bytes from 10.9.0.20 icmp_seq=1 ttl=253 time=3.212 ms
```

Le tunnel est une interface comme une autre : chaque sens a besoin de sa politique (une politique n'autorise que les sessions **ouvertes** dans son sens ; les réponses suivent la session). Pas de NAT dans ces politiques : les deux sites se voient avec leurs adresses réelles.

### Tâche 7

```
config router static
    edit 3
        set dst 10.1.0.0 255.255.0.0
        set blackhole enable
        set distance 254
    next
end
```

Quand le tunnel tombe, la route par `SIEGE` disparaît. Sans route *blackhole*, `10.1.10.10` correspond à la route par défaut : le trafic part par `port1`, **en clair**, traduit par la politique 1, vers Internet (et ici jusqu'à ton réseau réel, par INET). Pire : la session créée garde `port1` comme sortie, même quand le tunnel revient. Avec la route *blackhole* (distance 254, donc utilisée seulement en dernier recours), le trafic est détruit tant que le tunnel est absent.

Tunnel coupé :

```
FGT-BX # get router info routing-table all | grep 10.1.0.0
S       10.1.0.0/16 [254/0] is a summary, Null, [1/0]
```

## Partie 3 : publication et limites de la licence

### Tâche 8

```
config firewall vip
    edit "VIP-SRV-WEB"
        set extip 198.51.100.3
        set mappedip "10.9.0.20"
        set extintf "port1"
    next
end
config firewall policy
    edit 4
...
    next
end
```

La quatrième politique est refusée : la licence d'essai en autorise **trois** (le message ressemble à « Maximum number of entries has been reached »). Solution sans perdre de flux : une seule politique pour le VPN, avec deux interfaces et deux objets de chaque côté.

```
config system settings
    set gui-multiple-interface-policy enable
end
config firewall policy
    delete 3
    edit 2
        set name "VPN-Siege"
        set srcintf "port2" "SIEGE"
        set dstintf "SIEGE" "port2"
        set srcaddr "LAN-BX" "LAN-SIEGE"
        set dstaddr "LAN-SIEGE" "LAN-BX"
    next
    edit 3
        set name "Publication-web"
        set srcintf "port1"
        set dstintf "port2"
        set srcaddr "all"
        set dstaddr "VIP-SRV-WEB"
        set action accept
        set schedule "always"
        set service "HTTP" "PING"
        set logtraffic all
    next
end
```

Cette politique autorise aussi `port2` vers `port2` et `SIEGE` vers `SIEGE` pour les adresses listées : sans conséquence ici, mais en production on garde deux politiques lisibles. Le même compte vaut pour les **interfaces** (`port1`, `port2` et le tunnel : c'est pourquoi la VM n'a que deux cartes) et les **routes** (par défaut, VPN, *blackhole*).

### Tâche 9

```
INET# telnet 198.51.100.3 80 /source-interface Loopback1
Trying 198.51.100.3, 80 ... Open
INET# show arp | include 198.51.100
Internet  198.51.100.2            12   5000.0004.0000  ARPA   Ethernet0/0
Internet  198.51.100.3             0   5000.0004.0000  ARPA   Ethernet0/0

FGT-BX # diagnose debug flow filter addr 198.51.100.3
...
msg="received a packet(proto=6, 192.0.2.1:40112->198.51.100.3:80) tun_id=0.0.0.0 from port1. flag [S] ..."
msg="DNAT 198.51.100.3:80->10.9.0.20:80"
msg="find a route: flag=00000000 gw-0.0.0.0 via port2"
msg="Allowed by Policy-3:"
```

Le FortiGate répond à l'ARP pour la VIP (`arp-reply` actif par défaut). La destination est traduite **avant** la recherche de route et le contrôle de la politique, comme sur l'ASA (« un-NAT ») ; mais la politique désigne l'**objet VIP**, pas l'adresse privée du serveur.

### Tâche 10

| | FortiGate | ASA |
|---|---|---|
| Autorisation | Politique (interface d'entrée, de sortie, source, destination, service) ; refus implicite (politique 0) | ACL d'entrée par interface, plus les niveaux de sécurité tant qu'aucune ACL n'est appliquée |
| NAT de sortie | Option `nat enable` de la politique (ou NAT centralisée) | Règles NAT séparées (objet ou manuelle) |
| Publication | VIP, désignée dans la politique | NAT statique ; l'ACL utilise l'adresse réelle |
| Simulation et suivi | `diagnose debug flow` (vrais paquets) | `packet-tracer` (paquet simulé), `capture` |
| VPN par routage | `phase1-interface`, l'usage par défaut | VTI depuis la version 9.7 ; *crypto map* encore très répandue |
| Administration | Interface web très utilisée, CLI, FortiManager | CLI, ASDM ; FMC pour FTD |

## Réponses aux questions d'entretien

1. Il le refuse par la politique implicite 0. `diagnose debug flow` affiche `Denied by forward policy check (policy 0)`.
2. Sur un FortiGate, dans la politique (`set nat enable`, avec un *IP pool* éventuel) ou dans la table de NAT centralisée. Sur un ASA, dans des règles NAT indépendantes des ACL.
3. Une traduction de destination (statique ou par port). La politique désigne l'objet VIP ; l'adresse privée n'apparaît que dans la VIP.
4. Par routage (`phase1-interface`) : interface de tunnel, routage statique ou dynamique, politiques lisibles, redondance possible. Le VPN par politique est un héritage, qui ne se configure plus qu'en CLI dans FortiOS 7.6.
5. À empêcher le trafic destiné au VPN de suivre la route par défaut, en clair, quand le tunnel est absent, et d'y créer des sessions qui resteraient sur la mauvaise sortie.
6. Vérifier que les paramètres correspondent (version IKE, algorithmes, groupe DH, clé, identités, sélecteurs), puis lire les deux côtés : `diagnose vpn ike log filter rem-addr4 <pair>` et `diagnose debug application ike -1` sur le FortiGate, `debug crypto ikev2` sur le Cisco ; enfin `diagnose debug flow` pour le trafic, une fois le tunnel monté.
