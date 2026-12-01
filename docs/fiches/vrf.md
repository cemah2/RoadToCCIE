# Fiche · VRF-Lite, fuite de routes et pare-feu à zones

> Retour à [l'index des fiches](README.md).

## L'essentiel

- Une **VRF** = une table de routage + ses interfaces + ses instances de protocoles, sur un même routeur. VRF-Lite = sans MPLS : les VRF se prolongent de routeur en routeur par des sous-interfaces 802.1Q (un VLAN par VRF) ou des liens dédiés.
- `vrf definition NOM` + `address-family ipv4`/`ipv6` ; `vrf forwarding NOM` sur l'interface **efface l'adresse** (la remettre). RD obligatoire pour l'import/export BGP (`rd 65001:10`), RT (`route-target import/export`) pour les fuites via BGP.
- Protocoles par VRF : `router ospf 10 vrf NOM`, `address-family ipv4 vrf NOM` sous `router eigrp` (nommé : `address-family ipv4 unicast vrf NOM autonomous-system 100`) et `router bgp` ; routes statiques `ip route vrf NOM …`.
- Toutes les commandes de test prennent `vrf` : `ping vrf NOM`, `traceroute vrf`, `show ip route vrf NOM`, `show ip arp vrf`, `telnet … /vrf`, `ssh -vrf`.
- **Fuite de routes** (*route leaking*) : (a) routes statiques inter-VRF (`ip route vrf A 10.2.0.0 255.255.0.0 e0/1 10.0.0.2` / `… global`), (b) RT import/export avec BGP local (même sans voisin, `address-family ipv4 vrf` suffit), (c) **routeur de fusion** (*fusion router*) : un routeur hors VRF (ou un pare-feu) qui reçoit les VRF sur des sous-interfaces et les route entre elles, avec filtrage. La (c) est le motif SD-Access.
- **VRF de gestion** (`Mgmt-vrf` sur Catalyst) : isole l'OOB ; chaque service doit la nommer.
- **Pare-feu à zones (ZBF)** : `zone security`, interfaces affectées (`zone-member security`), `zone-pair` source→destination avec une `policy-map type inspect` (`inspect` = à états, `pass`, `drop`) ; **tout trafic inter-zones non autorisé est jeté** ; la zone `self` = le routeur ; une interface sans zone ne parle qu'aux interfaces sans zone.
- Sur ASA/FortiGate, les VRF s'appellent contextes/VDOM ; sur NX-OS, `vrf context`, et la VRF `management` est native.

## Modèle

```
vrf definition CLIENT-A
 rd 65001:10
 route-target export 65001:10
 route-target import 65001:10
 route-target import 65001:99      ! services partagés
 address-family ipv4
interface e0/0.10
 encapsulation dot1Q 10
 vrf forwarding CLIENT-A
 ip address 10.10.0.1 255.255.255.0
router ospf 10 vrf CLIENT-A
 router-id 10.10.0.1
 network 10.10.0.0 0.0.255.255 area 0
router bgp 65001
 address-family ipv4 vrf CLIENT-A
  redistribute ospf 10
  redistribute connected
ip route vrf CLIENT-A 0.0.0.0 0.0.0.0 e0/1 203.0.113.1 global   ! sortie Internet depuis la table globale
ip route 10.10.0.0 255.255.0.0 e0/0.10                            ! retour global → VRF
! ZBF
zone security LAN
zone security WAN
class-map type inspect match-any CM-SORTANT
 match protocol tcp
 match protocol udp
 match protocol icmp
policy-map type inspect PM-LAN-WAN
 class type inspect CM-SORTANT
  inspect
 class class-default
  drop log
zone-pair security ZP-LAN-WAN source LAN destination WAN
 service-policy type inspect PM-LAN-WAN
interface e0/0
 zone-member security LAN
interface e0/1
 zone-member security WAN
```

## Vérifier

| Commande | Bon signe |
|---|---|
| `show vrf [detail]` | VRF, RD, RT, **interfaces associées** |
| `show ip route vrf CLIENT-A` | routes attendues ; les fuites apparaissent avec leur origine (`B` si via RT, `S` si statique) |
| `show ip protocols vrf CLIENT-A` | instance IGP dans la VRF, interfaces |
| `show bgp vpnv4 unicast vrf CLIENT-A` | préfixes importés/exportés ; `show bgp vpnv4 unicast all` tous RD |
| `ping vrf CLIENT-A 10.10.5.1 source 10.10.0.1` | depuis la bonne VRF, avec la bonne source |
| `show policy-map type inspect zone-pair sessions` | sessions inspectées ; compteurs `drop` cohérents |
| `show zone-pair security`, `show zone security` | interfaces dans les zones attendues |

## Dépanner en cinq questions

1. **Interface sans adresse après `vrf forwarding` ?** Normal : remets l'adresse.
2. **Protocole sans voisin dans la VRF ?** Processus créé hors VRF ; `network` dans le mauvais processus ; interface dans la mauvaise VRF des deux côtés d'un lien.
3. **Fuite RT sans effet ?** Pas d'`address-family ipv4 vrf` dans BGP pour les deux VRF ; routes non redistribuées dans BGP ; RT import ≠ RT export du voisin.
4. **Ping qui échoue** : sans `vrf` dans la commande ? Route de **retour** dans l'autre VRF/globale ?
5. **ZBF : tout est bloqué** ? Interface sans zone, zone-pair manquante dans **un** sens (l'inspection crée le retour, mais pas le sens inverse spontané), trafic vers le routeur (zone `self`) non autorisé après avoir créé une paire avec `self`.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [NC.06 · NetCorp 06 : la sécurisation](../../fil-rouge-netcorp/netcorp-06-la-securisation/)
- [NC.08 · NetCorp 08 : le datacenter](../../fil-rouge-netcorp/netcorp-08-le-datacenter/)
- [2.12 · VRF-Lite : tables de routage séparées et fuite de routes](../../tome-2-ccnp/2.12-vrf-lite/)
- [2.18 · NAT avancée : NAT dans les VRF et NAT64](../../tome-2-ccnp/2.18-nat-avancee/)
- [2.27 · Gestion sécurisée : VRF de gestion, SSH, NTP authentifié, Syslog et SNMPv3 avancés](../../tome-2-ccnp/2.27-gestion-securisee/)
- [2.33 · Segmentation : VRF-Lite, routeur de fusion et pare-feu à zones](../../tome-2-ccnp/2.33-segmentation/)
- [3.06 · NX-OS : prise en main et vPC](../../tome-3-ccie/3.06-nxos-vpc/)
- [3.09 · VXLAN BGP EVPN : routes de type 2, 3 et 5, passerelle anycast](../../tome-3-ccie/3.09-vxlan-bgp-evpn/)
- [3.10 · Fabric VXLAN EVPN multi-locataire : VRF, routes de type 5 et leaf de bordure](../../tome-3-ccie/3.10-fabric-multi-locataire/)
- [3.14 · SD-WAN Cisco : groupes de configuration, accès Internet local et QoS](../../tome-3-ccie/3.14-sdwan-config-groups-dia-qos/)
- [3.16 · MPLS L3VPN : TransitNet ouvre ses services](../../tome-3-ccie/3.16-mpls-l3vpn/)
- [3.17 · L3VPN avancé : hub and spoke, extranet et Internet en VRF](../../tome-3-ccie/3.17-l3vpn-avance/)
- [3.27 · Campus fabric LISP/VXLAN sur Catalyst 9000v (SD-Access à la main)](../../tome-3-ccie/3.27-campus-fabric-lisp-vxlan/)
- [4.08 · DMVPN double hub et front-door VRF : IKEv2, BGP dynamique et raccourcis de phase 3](../../tome-4-objectif-ccie/4.08-dmvpn-double-hub-fvrf/)
<!-- labgen:fiche-labs:end -->
