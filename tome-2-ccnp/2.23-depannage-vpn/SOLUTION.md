# Solution · Lab 2.23 · Dépannage des VPN : DMVPN, NHRP, IKEv2 et IPsec

> Sorties abrégées, données à titre indicatif.

| Ticket | Symptôme | Commande décisive | Cause | Correction |
|---|---|---|---|---|
| 1 | SP1 absent de `show dmvpn` sur le hub | `debug nhrp` (hub) | Authentification NHRP `Dmvpn!25` au lieu de `Dmvpn!26` | Corriger la chaîne sur SP1 |
| 2 | Pas de SA IKEv2 entre SP2 et le hub | `debug crypto ikev2` (SP2) | Clé partagée IKEv2 erronée sur SP2 | Corriger la clé du *keyring* |
| 3 | SA IKE `READY`, `decaps` à zéro sur SP3 | `show crypto ipsec sa` des deux côtés | L'opérateur filtre ESP (protocole 50) sur l'accès de l'agence 3 | Demande à l'opérateur ; en attendant, `nat force-encap` |
| 4 | Certaines agences injoignables | `show ip route eigrp` (agences) | Résumé du hub en `/23` au lieu de `/22` | Corriger le résumé |
| 5 | Trafic entre agences par le hub | `traceroute` répétés, `show ip nhrp` | `ip nhrp redirect` absent sur le hub | Ajouter la redirection |

## Ticket 1

```
SP1# ping 100.64.0.2 source Ethernet0/1
!!!!!
SP1# show crypto ikev2 sa
1          100.64.1.2/500        100.64.0.2/500        none/none            READY
SP1# show dmvpn
     1 100.64.0.2           10.100.0.1  NHRP 00:05:12     S

HUB# debug nhrp
NHRP: Receive Registration Request via Tunnel0 vrf 0, packet size: 108
NHRP: Tu0: Authentication string mismatch (rcvd Dmvpn!25)
```

Transport et IPsec fonctionnent ; l'agence reste à l'état `NHRP` (enregistrement non confirmé). Le hub rejette ses demandes : la chaîne d'authentification NHRP diffère.

```
SP1(config)# interface Tunnel0
SP1(config-if)#  ip nhrp authentication Dmvpn!26
```

L'authentification NHRP circule en clair dans le tunnel : elle ne protège que contre les erreurs de configuration, pas contre un attaquant. C'est IPsec qui assure la sécurité.

## Ticket 2

```
SP2# debug crypto ikev2
IKEv2:(SESSION ID = 3,SA ID = 1):Sending Packet [To 100.64.0.2:500/From 100.64.2.2:500/VRF i0:f0]
IKEv2 IKE_AUTH Exchange REQUEST
IKEv2:(SESSION ID = 3,SA ID = 1):Received Packet [From 100.64.0.2:500/To 100.64.2.2:500/VRF i0:f0]
IKEv2 IKE_AUTH Exchange RESPONSE
Payload contents: NOTIFY(AUTHENTICATION_FAILED)
```

IKE_SA_INIT réussit (algorithmes compatibles), IKE_AUTH échoue : `AUTHENTICATION_FAILED`, l'indice classique d'une clé partagée différente.

```
SP2(config)# crypto ikev2 keyring DMVPN-KR
SP2(config-ikev2-keyring)#  peer TOUS
SP2(config-ikev2-keyring-peer)#   pre-shared-key Dmvpn!Lab2026
```

À retenir : un échec en IKE_SA_INIT (`NO_PROPOSAL_CHOSEN`) indique des algorithmes incompatibles ; un échec en IKE_AUTH, une authentification (clé, identité, certificat).

## Ticket 3

```
SP3# show crypto ikev2 sa
1          100.64.3.2/500        100.64.0.2/500        none/none            READY
SP3# show crypto ipsec sa | include encaps|decaps
    #pkts encaps: 152, #pkts encrypt: 152, #pkts digest: 152
    #pkts decaps: 0, #pkts decrypt: 0, #pkts verify: 0
HUB# show crypto ipsec sa peer 100.64.3.2 | include encaps|decaps
    #pkts encaps: 148, #pkts encrypt: 148, #pkts digest: 148
    #pkts decaps: 0, #pkts decrypt: 0, #pkts verify: 0
```

Les deux côtés chiffrent et envoient, **aucun** ne reçoit : les paquets ESP se perdent entre eux. IKE passe (UDP 500), ESP (protocole 50) non : un filtre chez l'opérateur, sur l'accès de l'agence 3. Ce cas est fréquent (box, pare-feu, opérateurs mobiles).

Correction définitive : demander à l'opérateur d'autoriser ESP. Contournement immédiat de notre côté : encapsuler ESP dans UDP 4500 (NAT-T), même sans NAT :

```
SP3(config)# crypto ikev2 profile DMVPN-PROF
SP3(config-ikev2-profile)#  nat force-encap
SP3# clear crypto session

SP3# show crypto ikev2 sa
1          100.64.3.2/4500       100.64.0.2/4500       none/none            READY
```

Le hub accepte NAT-T sans configuration. Attention aux tunnels **entre agences** : si SP1 initie un tunnel vers SP3 sans `nat force-encap`, ses paquets ESP vers SP3 seront aussi filtrés. La solution retenue applique donc `nat force-encap` sur **toutes** les agences, jusqu'à la correction chez l'opérateur.

## Ticket 4

```
SP1# show ip route eigrp
D     192.168.0.0/23 [90/27008000] via 10.100.0.1, Tunnel0
SP1# ping 192.168.2.1 source Loopback1
.....
```

Le hub annonce `192.168.0.0/23`, qui ne couvre que `192.168.0.0` et `192.168.1.0`. Les agences 2 et 3 (`192.168.2.0/24` et `192.168.3.0/24`) sont hors du résumé, et le *split horizon* empêche le hub d'annoncer leurs routes individuelles.

```
HUB(config)# interface Tunnel0
HUB(config-if)#  no ip summary-address eigrp 100 192.168.0.0 255.255.254.0
HUB(config-if)#  ip summary-address eigrp 100 192.168.0.0 255.255.252.0
```

## Ticket 5

```
SP1# traceroute 192.168.3.1 source Loopback1
  1 10.100.0.1
  2 10.100.0.13
SP1# traceroute 192.168.3.1 source Loopback1
  1 10.100.0.1
  2 10.100.0.13
SP1# show ip route nhrp
SP1#
```

Même au second essai, le trafic passe par le hub, et aucune route NHRP n'est apparue. Les agences ont bien `ip nhrp shortcut`, mais c'est le hub qui doit **déclencher** le raccourci par une redirection :

```
HUB(config)# interface Tunnel0
HUB(config-if)#  ip nhrp redirect

SP1# traceroute 192.168.3.1 source Loopback1
  1 10.100.0.13
SP1# show ip route nhrp
H     192.168.3.0/24 [250/255] via 10.100.0.13, 00:00:08, Tunnel0
```

## Réponses aux questions d'entretien

1. Du bas vers le haut : transport (joignabilité des adresses publiques, filtrage UDP 500, 4500 et ESP), IKE (SA établie), IPsec (compteurs dans les deux sens), puis le protocole porté (GRE, NHRP), puis le routage.
2. Que le trafic chiffré part, mais que rien ne revient : un filtrage d'ESP, un problème de routage de retour, ou une SA désynchronisée (que `clear crypto session` règle).
3. Si la SA IKE et les compteurs IPsec sont bons, le problème est au-dessus (NHRP, routage) ; `show dmvpn` montre un état `NHRP` ou `IKE` selon l'étape bloquante.
4. *NAT Traversal* : l'encapsulation d'ESP dans UDP 4500, normalement activée quand un NAT est détecté entre les pairs. On la force quand ESP est filtré sans NAT.
5. Clé : `AUTHENTICATION_FAILED` pendant IKE_AUTH. Proposition : `NO_PROPOSAL_CHOSEN` pendant IKE_SA_INIT (ou pendant la création de la *child SA* si c'est la partie IPsec qui diffère).
6. Une entrée dynamique dans `show dmvpn` (attribut `D` et `T`), une route `H` dans la table, une SA IKEv2 vers l'autre agence, et un `traceroute` en un seul saut.
