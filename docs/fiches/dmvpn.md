# Fiche · GRE, DMVPN et NHRP

> Retour à [l'index des fiches](README.md).

## L'essentiel

- **GRE** (protocole 47) : tunnel point à point, transporte IPv4/IPv6/multicast, 24 octets d'en-tête (MTU 1476, `ip mtu 1400` avec IPsec), pas de chiffrement, keepalives optionnels. `tunnel source`/`tunnel destination` ; la route vers la destination **ne doit jamais** passer par le tunnel (routage récursif).
- **mGRE** : une interface tunnel pour N pairs (`tunnel mode gre multipoint`) ; les destinations sont résolues par **NHRP** (adresse tunnel → adresse NBMA).
- **NHRP** : hub = NHS (serveur) ; spokes = NHC, s'enregistrent (`ip nhrp nhs`, `ip nhrp map`, `ip nhrp map multicast`) ; `network-id` par nuage ; `authentication` ; `holdtime` (600 s) ; `registration timeout`.
- **Phases DMVPN** : **1** hub and spoke (tunnel `gre ip` point à point côté spokes, tout passe par le hub, résumés OK) ; **2** spoke-to-spoke direct (mGRE partout, les spokes doivent voir le **prochain saut d'origine**, pas de résumé) ; **3** spoke-to-spoke avec résumés (`ip nhrp redirect` sur le hub, `ip nhrp shortcut` sur les spokes : le hub redirige, le spoke installe un raccourci NHRP dans la RIB `%` ou `H`).
- Routage par phase : EIGRP phase 2 = `no ip split-horizon eigrp` + `no ip next-hop-self eigrp` sur le hub ; phase 3 = split-horizon désactivé, next-hop-self autorisé, résumé possible. OSPF : `broadcast` (hub DR, spokes priorité 0) en phase 2, `point-to-multipoint` en phase 3 ; BGP : hub réflecteur ou eBGP avec `dynamic` listen range ; `ip nhrp map multicast dynamic` sur le hub pour tous les Hello.
- IPsec sur DMVPN : profil IPsec en **mode transport**, `tunnel protection ipsec profile X shared` si plusieurs tunnels sur la même source ; IKEv2 avec `match identity remote any` ou par certificat.
- **Front-door VRF** : l'interface WAN dans une VRF (`tunnel vrf FVRF`), le tunnel dans la table globale : plus de routage récursif possible, et l'Internet local reste séparé.
- Double hub : deux tunnels (deux `network-id`) ou un seul mGRE avec deux NHS (priorités) ; préférence par métrique de routage.
- Dépannage : `show dmvpn [detail]`, `show ip nhrp [brief]`, `show ip nhrp traffic`, `debug nhrp`, `show crypto session`.

## Modèle phase 3 (EIGRP, IKEv2)

```
! HUB
interface Tunnel0
 ip address 10.255.0.1 255.255.255.0
 no ip redirects
 ip mtu 1400
 ip tcp adjust-mss 1360
 ip nhrp authentication <clé>
 ip nhrp map multicast dynamic
 ip nhrp network-id 1
 ip nhrp redirect
 no ip split-horizon eigrp 100
 ip summary-address eigrp 100 10.0.0.0 255.0.0.0
 tunnel source e0/0
 tunnel mode gre multipoint
 tunnel key 1
 tunnel protection ipsec profile IPSEC-DMVPN
! SPOKE
interface Tunnel0
 ip address 10.255.0.11 255.255.255.0
 no ip redirects
 ip mtu 1400
 ip tcp adjust-mss 1360
 ip nhrp authentication <clé>
 ip nhrp network-id 1
 ip nhrp nhs 10.255.0.1 nbma 203.0.113.1 multicast
 ip nhrp shortcut
 tunnel source e0/0
 tunnel mode gre multipoint
 tunnel key 1
 tunnel protection ipsec profile IPSEC-DMVPN
```

## Vérifier

| Commande | Bon signe |
|---|---|
| `show dmvpn` | hub : une entrée `D` (dynamique) `UP` par spoke ; spoke : NHS `S … UP` ; après trafic spoke-spoke : entrées `DT1`/`DT2` ou `UP` dynamiques entre spokes |
| `show ip nhrp [brief]` | mappages statiques/dynamiques, `registered`, drapeaux `router nhop rib` (phase 3 : `router rib nho`) |
| `show ip nhrp nhs detail` | NHS `RE` (registered, expecting replies), requêtes/réponses |
| `show ip route` | routes via Tunnel0 ; en phase 3, raccourcis `H` ou `%` après un premier flux spoke-spoke |
| `show ip eigrp neighbors` / `show ip ospf neighbor` | voisins via Tunnel0 (hub seulement en phase 3) |
| `traceroute` spoke → spoke | premier paquet via le hub, les suivants **en direct** (phases 2/3) |
| `show crypto session` / `show crypto ipsec sa` | une session par tunnel actif, compteurs qui montent |
| `show ip nhrp traffic`, `debug nhrp packet` | pas d'`error`, enregistrements acceptés |

## Dépanner en cinq questions

1. **Spoke jamais enregistré (`NHRP`, pas `UP`) ?** NBMA injoignable (route WAN, NAT, IKE), `network-id`/`authentication`/`tunnel key` différents, IPsec qui ne monte pas (`show crypto ikev2 sa`).
2. **Enregistré mais pas de voisin IGP ?** `ip nhrp map multicast` (spoke) / `multicast dynamic` (hub) absents, type de réseau OSPF, MTU.
3. **Voisins OK, pas de routes entre spokes ?** Split-horizon EIGRP sur le hub ; phase 2 sans `no ip next-hop-self` ; OSPF `broadcast` avec un spoke élu DR.
4. **Tout passe par le hub en phase 3 ?** `redirect` manquant sur le hub ou `shortcut` sur le spoke ; les spokes ne se joignent pas en NBMA (NAT symétrique, pare-feu) → ils restent via le hub.
5. **Tunnel qui bat (`RECURDOWN`) ?** Le réseau NBMA du pair est appris via le tunnel : filtre ou résumé qui l'exclut, ou front-door VRF.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [NC.05 · NetCorp 05 : les agences](../../fil-rouge-netcorp/netcorp-05-les-agences/)
- [NC.06 · NetCorp 06 : la sécurisation](../../fil-rouge-netcorp/netcorp-06-la-securisation/)
- [NC.07 · NetCorp 07 : le rachat](../../fil-rouge-netcorp/netcorp-07-le-rachat/)
- [NC.08 · NetCorp 08 : le datacenter](../../fil-rouge-netcorp/netcorp-08-le-datacenter/)
- [NC.09 · NetCorp 09 : le WAN opérateur](../../fil-rouge-netcorp/netcorp-09-le-wan-operateur/)
- [2.20 · Tunnels GRE : routage par-dessus, routage récursif et MTU](../../tome-2-ccnp/2.20-gre/)
- [2.21 · DMVPN : phases 1, 2 et 3, protégé par IPsec](../../tome-2-ccnp/2.21-dmvpn/)
- [2.23 · Dépannage des VPN : DMVPN, NHRP, IKEv2 et IPsec](../../tome-2-ccnp/2.23-depannage-vpn/)
- [2.26 · Observer le trafic : SPAN, RSPAN, ERSPAN, Flexible NetFlow et debug conditionnel](../../tome-2-ccnp/2.26-span-netflow/)
- [4.01 · OSPF en profondeur : NSSA, adresse de transfert, aires isolées et filtrage](../../tome-4-objectif-ccie/4.01-ospf-profondeur/)
- [4.08 · DMVPN double hub et front-door VRF : IKEv2, BGP dynamique et raccourcis de phase 3](../../tome-4-objectif-ccie/4.08-dmvpn-double-hub-fvrf/)
- [4.14 · Conception SD-WAN : de DMVPN à Catalyst SD-WAN chez Helios](../../tome-4-objectif-ccie/4.14-conception-sdwan/)
<!-- labgen:fiche-labs:end -->
