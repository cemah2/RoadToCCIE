# Fiche · Datacenter : NX-OS, vPC, VXLAN EVPN, LISP

> Retour à [l'index des fiches](README.md).

## L'essentiel

- **NX-OS** : tout est une `feature` ; `show run` n'affiche que ce qui diffère du défaut ; VRF `management` native (mgmt0) ; `checkpoint`/`rollback` ; `show … | json` ; interfaces L3 par défaut sur Nexus 9000 (`switchport` pour passer en L2) ; `interface vlan` nécessite `feature interface-vlan`.
- **vPC** : deux Nexus présentent un port-channel unique à un voisin. Composants : *peer-keepalive* (lien dédié ou mgmt, UDP 3200, dans sa VRF), *peer-link* (port-channel 10 Gb+ entre pairs, trunk), domaine (`vpc domain 1`, `role priority`, `peer-switch`, `peer-gateway`, `auto-recovery`), même numéro `vpc N` sur les deux pairs. Règles : cohérence de type 1 (bloquante) / type 2 ; *orphan ports* ; le trafic reçu sur le peer-link ne ressort pas par un vPC (règle de bouclage).
- **Spine-leaf** : chaque leaf relié à chaque spine, ECMP (OSPF/IS-IS ou eBGP), pas de STP dans la fabric, MTU 9216, loopbacks pour les VTEP et le RP.
- **VXLAN** : encapsulation UDP 4789, VNI 24 bits (16 M), VTEP = `interface nve1` (`source-interface loopback1`), mappage VLAN→VNI (`vn-segment`). Trafic **BUM** : multicast (un groupe par VNI, PIM dans l'underlay, RP anycast sur les spines) ou **ingress replication** (liste de VTEP, ou automatique via EVPN).
- **BGP EVPN** (plan de contrôle) : AF `l2vpn evpn`, spines réflecteurs ; routes **type 2** (MAC/IP des hôtes, apprises par ARP/ND locaux, annoncées), **type 3** (découverte des VTEP par VNI, remplace le flooding pour la liste), **type 5** (préfixes IP : routes externes, résumés, sorties), type 1/4 pour le multi-homing EVPN. `nv overlay evpn`, `evpn` + `vni X l2` (RD/RT auto), VRF avec `vni Y` (L3VNI) + `address-family ipv4 unicast` `advertise l2vpn evpn`.
- **Passerelle anycast distribuée** : même IP/MAC de SVI sur tous les leafs (`fabric forwarding anycast-gateway-mac`, `fabric forwarding mode anycast-gateway`) ; routage symétrique **IRB** par le L3VNI de la VRF.
- Multi-locataire : une VRF = un L3VNI ; routes de type 5 pour l'externe via le **border leaf** (eBGP/OSPF vers le pare-feu ou le WAN en VRF-Lite) ; fuite entre locataires via RT ou pare-feu.
- **LISP** (SD-Access, campus fabric) : séparation EID (hôtes) / RLOC (localisateurs = switches fabric) ; **MS/MR** (map-server/resolver, le *control plane node*), **xTR** (ITR+ETR, *edge nodes*), **PxTR** (*border*) ; le plan de données est VXLAN-GPO (SGT dans l'en-tête). Résolution : map-request → map-reply → cache ; mobilité d'hôte par mise à jour de la carte.
- Convergence et HA : vPC + HSRP/anycast, BFD sur les liens de fabric, `graceful-restart`, ISSU ; capacité : tables TCAM (MAC, hôtes, routes) dimensionnent la fabric.

## Modèle (leaf NX-OS, EVPN, BUM par ingress replication)

```
feature ospf | feature bgp | feature pim | feature interface-vlan
feature vn-segment-vlan-based | feature nv overlay | nv overlay evpn
fabric forwarding anycast-gateway-mac 0000.2222.3333
vlan 10
 vn-segment 10010
vlan 999                           ! VLAN du L3VNI
 vn-segment 50001
vrf context LOCATAIRE-A
 vni 50001
 rd auto
 address-family ipv4 unicast
  route-target both auto
  route-target both auto evpn
interface Vlan10
 vrf member LOCATAIRE-A
 ip address 10.10.10.1/24
 fabric forwarding mode anycast-gateway
 no shutdown
interface Vlan999
 vrf member LOCATAIRE-A
 ip forward
 no shutdown
interface nve1
 source-interface loopback1
 host-reachability protocol bgp
 member vni 10010
  ingress-replication protocol bgp
 member vni 50001 associate-vrf
 no shutdown
evpn
 vni 10010 l2
  rd auto
  route-target import auto
  route-target export auto
router bgp 65000
 neighbor 10.0.0.1 remote-as 65000      ! spine RR
  update-source loopback0
  address-family l2vpn evpn
   send-community extended
 vrf LOCATAIRE-A
  address-family ipv4 unicast
   advertise l2vpn evpn
```

## Vérifier

| Commande | Bon signe |
|---|---|
| `show vpc` / `show vpc consistency-parameters global` | `peer status: peer adjacency formed ok`, keepalive `alive`, pas de `Type-1` en échec, vPC `up` |
| `show nve peers` / `show nve vni` | pairs VTEP `Up`, VNI `Up` avec le bon mode (mcast/IR), L3VNI `associate-vrf` |
| `show bgp l2vpn evpn summary` | sessions avec les spines, préfixes reçus |
| `show bgp l2vpn evpn [vni-id X]` | routes type 2 (`[2]:[0]:[0]:[48]:<MAC>:[32]:<IP>`), type 3 (`[3]:…`), type 5 (`[5]:…`) |
| `show l2route evpn mac all` / `show l2route evpn mac-ip all` | MAC locales (`Local`) et distantes (`BGP`) avec le VTEP de prochain saut |
| `show ip route vrf LOCATAIRE-A` | hôtes distants en /32 via le L3VNI (`%LOCATAIRE-A`), externes via le border |
| `show ip arp vrf …`, `show mac address-table vlan 10` | hôtes appris ; `nve-peer` comme port pour les distants |
| `show ip pim neighbor` / `show ip mroute` (underlay multicast) | voisins, groupes des VNI |
| LISP : `show lisp site`, `show ip lisp map-cache`, `show lisp instance-id X ethernet database` | EID enregistrés, RLOC `up` |

## Dépanner en cinq questions

1. **vPC `down` ou VLAN suspendus ?** Keepalive injoignable (VRF, ACL), peer-link down, incohérence type 1 (`show vpc consistency-parameters vpc N`), numéros `vpc` différents.
2. **Pairs NVE absents ?** Loopback source non annoncée dans l'underlay, sessions EVPN down, type 3 absentes (VNI non déclaré `l2`), MTU.
3. **Hôte local OK, distant injoignable dans le même VLAN ?** Type 2 non reçue (RT import), VNI non mappé des deux côtés, BUM cassé (multicast/IR : ARP ne traverse pas).
4. **Même VRF, autres sous-réseaux injoignables ?** L3VNI manquant ou différent sur un leaf, `advertise l2vpn evpn` absent, Vlan du L3VNI `shutdown` ou sans `ip forward`.
5. **Sortie vers l'extérieur impossible ?** Type 5 non générée sur le border (pas de redistribution dans la VRF), route par défaut non importée, pare-feu sans route de retour vers les /32 ou le résumé de la fabric.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [NC.08 · NetCorp 08 : le datacenter](../../fil-rouge-netcorp/netcorp-08-le-datacenter/)
- [NC.09 · NetCorp 09 : le WAN opérateur](../../fil-rouge-netcorp/netcorp-09-le-wan-operateur/)
- [2.35 · Architectures : conception, SD-Access, SD-WAN et raccordement au cloud](../../tome-2-ccnp/2.35-architectures-cloud/)
- [2.36 · Virtualisation du réseau : LISP et VXLAN](../../tome-2-ccnp/2.36-lisp-vxlan/)
- [3.06 · NX-OS : prise en main et vPC](../../tome-3-ccie/3.06-nxos-vpc/)
- [3.07 · NX-OS : fabric spine-leaf, OSPF, BFD et BGP en bordure](../../tome-3-ccie/3.07-nxos-ospf-bgp/)
- [3.08 · VXLAN en flood and learn : multicast et réplication à la source](../../tome-3-ccie/3.08-vxlan-flood-learn/)
- [3.09 · VXLAN BGP EVPN : routes de type 2, 3 et 5, passerelle anycast](../../tome-3-ccie/3.09-vxlan-bgp-evpn/)
- [3.10 · Fabric VXLAN EVPN multi-locataire : VRF, routes de type 5 et leaf de bordure](../../tome-3-ccie/3.10-fabric-multi-locataire/)
- [3.18 · L2VPN : VPWS par LDP et EVPN VPWS entre IOS XR et IOS-XE](../../tome-3-ccie/3.18-l2vpn-vpws-evpn/)
- [3.27 · Campus fabric LISP/VXLAN sur Catalyst 9000v (SD-Access à la main)](../../tome-3-ccie/3.27-campus-fabric-lisp-vxlan/)
- [4.11 · Atelier de conception : du besoin à l'architecture (Helios)](../../tome-4-objectif-ccie/4.11-atelier-conception/)
- [4.14 · Conception SD-WAN : de DMVPN à Catalyst SD-WAN chez Helios](../../tome-4-objectif-ccie/4.14-conception-sdwan/)
<!-- labgen:fiche-labs:end -->
