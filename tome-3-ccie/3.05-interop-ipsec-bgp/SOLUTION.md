# Solution · Lab 3.05 · Interopérabilité : IPsec et BGP entre Cisco, FortiGate et VyOS

> Sorties abrégées, données à titre indicatif : elles varient selon les versions.

## La même chose, trois syntaxes

| Notion | Cisco IOS-XE | FortiGate | VyOS |
|---|---|---|---|
| Algorithmes IKE | `crypto ikev2 proposal` + `policy` | `set proposal` de `phase1-interface` | `ike-group … proposal` |
| Algorithmes ESP | `transform-set` + `ipsec profile` | `set proposal` de `phase2-interface` | `esp-group … proposal` |
| PFS | `set pfs group14` (profil IPsec) | `set dhgrp 14` (phase 2, PFS active par défaut) | `esp-group … pfs dh-group14` |
| Clé et identités | `keyring` + `ikev2 profile` (`match identity`) | `set psksecret` (identité = adresse par défaut) | `authentication psk … id` et `secret` |
| Interface de tunnel | `interface Tunnel` + `tunnel protection` | Interface créée par `phase1-interface` | `interfaces vti` + `vti bind` |
| Voir l'IKE | `show crypto ikev2 sa` | `diagnose vpn ike gateway list` | `show vpn ike sa` |
| Voir l'ESP | `show crypto ipsec sa` | `get vpn ipsec tunnel summary` | `show vpn ipsec sa` |
| Déboguer | `debug crypto ikev2` | `diagnose debug application ike -1` | `show log ipsec` (journal de strongSwan) |

## Partie 1 : Cisco et VyOS

### Tâche 1

Configuration complète : [HUB-C](configs/solution/HUB-C.cfg) et [VYOS](configs/solution/VYOS.cfg). L'essentiel côté VyOS :

```
set interfaces vti vti1 address '169.254.20.2/30'
set vpn ipsec interface 'eth0'
set vpn ipsec options disable-route-autoinstall
set vpn ipsec ike-group IKE-CISCO key-exchange 'ikev2'
set vpn ipsec ike-group IKE-CISCO proposal 1 dh-group '14'
set vpn ipsec ike-group IKE-CISCO proposal 1 encryption 'aes256'
set vpn ipsec ike-group IKE-CISCO proposal 1 hash 'sha256'
set vpn ipsec esp-group ESP-CISCO pfs 'dh-group14'
set vpn ipsec esp-group ESP-CISCO proposal 1 encryption 'aes256'
set vpn ipsec esp-group ESP-CISCO proposal 1 hash 'sha256'
set vpn ipsec authentication psk PSK-HUB id '100.64.30.2'
set vpn ipsec authentication psk PSK-HUB id '203.0.113.2'
set vpn ipsec authentication psk PSK-HUB secret 'Interop!Vyos26'
set vpn ipsec site-to-site peer HUB-C remote-address '203.0.113.2'
set vpn ipsec site-to-site peer HUB-C local-address '100.64.30.2'
set vpn ipsec site-to-site peer HUB-C vti bind 'vti1'
...
commit
save

vyos@VYOS:~$ show vpn ike sa
Peer ID / IP                            Local ID / IP
------------                            -------------
203.0.113.2 203.0.113.2                 100.64.30.2 100.64.30.2
    State  IKEVer  Encrypt  Hash    D-H Group      NAT-T  A-Time  L-Time
    -----  ------  -------  ------  -------------  -----  ------  ------
    up     IKEv2   AES_CBC  SHA2    MODP_2048      no     120     86280

HUB-C# show crypto ikev2 sa
 Tunnel-id Local                 Remote                fvrf/ivrf            Status
2          203.0.113.2/500       100.64.30.2/500       none/none            READY
      Encr: AES-CBC, keysize: 256, PRF: SHA256, Hash: SHA256, DH Grp:14, Auth sign: PSK, Auth verify: PSK
```

Avec VyOS, rien n'est actif avant `commit`, et rien ne survit au redémarrage sans `save`.

### Tâche 2

Sans `disable-route-autoinstall`, strongSwan installe lui-même des routes vers les sélecteurs du tunnel. Avec une VTI, les sélecteurs sont `0.0.0.0/0` : VyOS installerait une route par défaut vers le tunnel, y compris pour joindre son pair… dont le trafic chiffré doit justement passer par `eth0`. Le routage doit rester l'affaire de la table de routage (statique, BGP).

## Partie 2 : Cisco et FortiGate

### Tâche 3

Sur HUB-C, `encryption des` n'est accepté qu'après `crypto engine compliance shield disable`, `write` et `reload` (IOS-XE 17.11 et suivants). Une même politique IKEv2 porte les deux propositions : HUB-C, répondeur, retient celle qui correspond à l'offre du pair (DES pour le FortiGate, AES pour VyOS).

```
FGT # get vpn ipsec tunnel summary
'HUB-C' 203.0.113.2:0  selectors(total,up): 1/1  rx(pkt,err): 15/0  tx(pkt,err): 15/0

HUB-C# show crypto ikev2 sa
1          203.0.113.2/500       198.51.100.2/500      none/none            READY
      Encr: DES, PRF: SHA256, Hash: SHA256, DH Grp:14, Auth sign: PSK, Auth verify: PSK
```

## Partie 3 : BGP dans les tunnels

### Tâche 4

```
FGT
config router bgp
    set as 65020
    set router-id 10.20.0.254
    config neighbor
        edit "169.254.10.1"
            set remote-as 65010
        next
    end
    config network
        edit 1
            set prefix 10.20.0.0 255.255.255.0
        next
    end
end

VYOS
set protocols bgp system-as '65030'
set protocols bgp neighbor 169.254.20.1 remote-as '65010'
set protocols bgp neighbor 169.254.20.1 address-family ipv4-unicast
set protocols bgp address-family ipv4-unicast network '10.30.0.0/24'

HUB-C# show ip bgp summary
Neighbor        V    AS MsgRcvd MsgSent   TblVer  InQ OutQ Up/Down  State/PfxRcd
169.254.10.2    4 65020      12      13        4    0    0 00:05:12        1
169.254.20.2    4 65030      11      12        4    0    0 00:04:58        1
```

- La session BGP vers le FortiGate vise le FortiGate **lui-même** : elle ne demande pas de politique de pare-feu. Le trafic **traversant** (LAN vers tunnel et retour), si : deux politiques, sans NAT.
- Le FortiGate n'a qu'une route statique (la route par défaut) : les routes apprises par BGP ne sont pas des routes statiques.

### Tâche 5

```
vyos@VYOS:~$ show ip bgp 10.20.0.0/24
  65010 65020
    169.254.20.1 from 169.254.20.1 (10.10.0.254)
      Origin IGP, valid, external, best
```

HUB-C réannonce à chaque partenaire ce qu'il apprend de l'autre (eBGP vers eBGP) : le trafic PC-V → ADM-F passe par les deux tunnels, déchiffré puis rechiffré sur HUB-C. Un tunnel direct n'est utile que pour la latence ou la charge du hub ; ici, il serait d'ailleurs impossible avec un FortiGate limité à trois interfaces et à DES (que la version de strongSwan de VyOS peut refuser).

## Partie 4 : dépannage

### Ticket A : `hash sha1` sur VyOS

```
HUB-C# show logging | include IKEV2
%IKEV2-5-RECV_CONNECTION_REQUEST: Received a packet for IKEv2 from 100.64.30.2
HUB-C# debug crypto ikev2 protocol
IKEv2-ERROR:... Failed to find a matching policy
IKEv2-PROTO-...: Sending NO_PROPOSAL_CHOSEN notify
```

L'échange initial échoue : l'intégrité proposée (SHA-1) ne figure dans aucune proposition de la politique. Côté VyOS, `show log ipsec` montre la réception de `NO_PROPOSAL_CHOSEN`.

### Ticket B : PFS désactivée sur le FortiGate

L'IKE_SA monte (`READY` sur HUB-C), mais la SA enfant est refusée : HUB-C exige un groupe DH pour l'ESP (`set pfs group14`), le FortiGate n'en propose pas. `show crypto ipsec sa` sur HUB-C reste vide pour `Tunnel1`, et `debug crypto ikev2` indique l'échec de la négociation de la SA enfant (`NO_PROPOSAL_CHOSEN` pour le `CREATE_CHILD_SA` ou l'`IKE_AUTH`).

### Ticket C : mauvais AS sur le FortiGate

Le tunnel n'est pas touché : il ne connaît pas BGP. Sur HUB-C :

```
%BGP-3-NOTIFICATION: received from neighbor 169.254.10.2 active 2/2 (peer in wrong AS) 2 bytes FDF2
```

Le FortiGate attend l'AS 65001 et reçoit 65010 (`FDF2` en hexadécimal) dans l'OPEN de HUB-C : il ferme la session avec une notification « mauvais AS du pair » (code 2/2), que HUB-C journalise.

### Tâche 6

| À aligner exactement | Négocié |
|---|---|
| Version IKE, méthode et clé d'authentification, identités attendues | Le choix parmi plusieurs propositions (le répondeur prend la première qui correspond) |
| Au moins une proposition commune (chiffrement, intégrité, PRF, groupe DH) en IKE et en ESP | Les durées de vie en IKEv2 (chacun renégocie à son échéance) |
| PFS (présente ou non, et groupe) | NAT-T (détecté automatiquement) |
| Sélecteurs de trafic (`0.0.0.0/0` des deux côtés en VPN par routage) | DPD (chacun le sien) |

## Réponses aux questions d'entretien

1. Version IKE, authentification et identités, une proposition commune en IKE et en ESP, PFS, sélecteurs ; ensuite MTU et NAT-T.
2. Les sélecteurs se réduisent à `0.0.0.0/0` : plus de listes de réseaux à faire correspondre exactement d'un constructeur à l'autre, et le routage (statique ou dynamique) décide de ce qui entre dans le tunnel.
3. *Perfect Forward Secrecy* : un nouvel échange Diffie-Hellman pour chaque SA ESP, pour qu'une clé compromise ne permette pas de déchiffrer les autres. En désaccord, l'IKE monte mais pas l'ESP.
4. Le chiffrement ajoute des en-têtes : sans ajustement, un segment TCP plein (1 460 octets) dépasse la MTU du tunnel, et si ICMP est filtré quelque part, la découverte de la MTU échoue (sessions qui se figent).
5. Ne jamais apprendre l'adresse de l'extrémité du tunnel par le protocole qui tourne dans ce tunnel (route statique ou routage de l'underlay séparé, filtres), sinon on obtient une récursion qui fait tomber le tunnel.
