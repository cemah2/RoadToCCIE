# Fiche · MPLS, L3VPN, L2VPN, Segment Routing

> Retour à [l'index des fiches](README.md).

## L'essentiel

- Étiquette MPLS : 32 bits (20 bits d'étiquette, 3 EXP, 1 S *bottom of stack*, 8 TTL), entre L2 et L3. Opérations **push / swap / pop** ; **PHP** (*penultimate hop popping*, étiquette implicite-null 3) ; explicite-null 0 pour conserver l'EXP.
- Rôles : **CE** (client), **PE** (bordure opérateur : VRF, MP-BGP), **P** (cœur : étiquettes seulement, pas de routes client). Le P n'a besoin que de l'IGP et de LDP/SR.
- **LDP** : découverte UDP 646 (multicast), session TCP 646 ; une étiquette par préfixe IGP (**/32 des loopbacks PE indispensables, jamais résumés**) ; `mpls ip` sur les interfaces, `mpls ldp router-id Loopback0 force`, `mpls ldp autoconfig` sous l'IGP, synchronisation IGP-LDP (`mpls ldp sync`), session protection. Alternative : **Segment Routing** (SR-MPLS) : étiquettes = index + SRGB (16000–23999 par défaut), distribuées **par l'IGP** (prefix-SID, adjacency-SID), pas de LDP, **TI-LFA** pour la protection locale à 100 %.
- **L3VPN** : VRF sur le PE (RD rend unique, RT import/export décide), MP-BGP **VPNv4/VPNv6** entre PE (ou via RR), deux étiquettes (transport + VPN). PE-CE : statique, eBGP (le plus courant, `as-override`/`allowas-in` si même AS des deux côtés), OSPF (domain-id, sham-link, bit DN), EIGRP (SoO). MTU du cœur ≥ 1508.
- Topologies L3VPN : **any-to-any** (RT symétrique), **hub and spoke** (RT asymétriques, deux VRF sur le hub ou `import map`), **extranet** (import croisé), **Internet en VRF** (défaut importée, NAT sur le PE ou pare-feu central).
- **L2VPN** : **VPWS** point à point (pseudowire LDP ciblé `xconnect`, ou EVPN-VPWS avec BGP), **VPLS** (multipoint, LDP ou BGP), **EVPN** (MAC apprises par BGP, multi-homing actif/actif). Sur IOS XR : `l2vpn` → `xconnect group` → `p2p` → `interface` + `neighbor … pw-id` ou `neighbor evpn evi X target Y source Z`.
- **IS-IS** dans le cœur : niveaux 1/2, NET (`49.0001.0000.0000.0001.00`), `metric-style wide` obligatoire pour SR/TE, `is-type level-2-only` sur un cœur plat, interfaces `point-to-point` ; équivalent OSPF possible.
- **IOS XR** : configuration en mode *candidate* + `commit` ; `show configuration failed` ; `route-policy` obligatoire sur eBGP ; `router static` / `address-family` ; `show mpls forwarding`, `show cef`.
- **BGP opérateur** : réflecteurs hiérarchiques, communautés (informatives, d'action : `local-pref`, `prepend`, `blackhole`), filtres aux clients (prefix-list, `maximum-prefix`, IRR), **RPKI** (`bgp rpki server`, validation `valid/invalid/not found`, `bgp bestpath prefix-validate`), BCP 38 (uRPF), *bogons*.

## Modèle (PE IOS XE, L3VPN)

```
mpls ldp router-id Loopback0 force
router ospf 1
 mpls ldp autoconfig
 mpls ldp sync
vrf definition CLIENT-A
 rd 65000:100
 route-target both 65000:100
 address-family ipv4
interface e0/1
 vrf forwarding CLIENT-A
 ip address 192.168.1.1 255.255.255.252
router bgp 65000
 neighbor 10.0.0.2 remote-as 65000
 neighbor 10.0.0.2 update-source Loopback0
 address-family vpnv4
  neighbor 10.0.0.2 activate
  neighbor 10.0.0.2 send-community extended
 address-family ipv4 vrf CLIENT-A
  neighbor 192.168.1.2 remote-as 65100
  neighbor 192.168.1.2 activate
  neighbor 192.168.1.2 as-override
```

Segment Routing (IOS XE, OSPF) : `segment-routing mpls` → `connected-prefix-sid-map` (`address-family ipv4` → `10.0.0.1/32 index 1`) → `router ospf 1` : `segment-routing mpls`, `segment-routing area 0 mpls`, `fast-reroute per-prefix enable area 0 prefix-priority high`, `fast-reroute per-prefix ti-lfa area 0`.

## Vérifier

| Commande | Bon signe |
|---|---|
| `show mpls ldp neighbor` / `show mpls ldp discovery` | sessions `Oper`, un voisin par lien ; XR : `show mpls ldp neighbor brief` |
| `show mpls forwarding-table [10.0.0.3 32]` | étiquette locale/sortante par préfixe, `Pop Label` au dernier saut ; XR : `show mpls forwarding` |
| `show ip cef 10.0.0.3 detail` / `show ip cef vrf CLIENT-A 172.16.1.0` | pile d'étiquettes `{transport VPN}` |
| `show bgp vpnv4 unicast all [summary]` | sessions PE/RR `Up`, préfixes avec RD, prochain saut = loopback PE **avec étiquette** |
| `show bgp vpnv4 unicast vrf CLIENT-A 172.16.1.0` | RT, étiquette VPN, origine |
| `show ip route vrf CLIENT-A` | routes `B` depuis l'autre site, routes PE-CE locales |
| `traceroute vrf CLIENT-A 172.16.2.1` / `traceroute mpls ipv4 10.0.0.3/32` | étiquettes affichées saut par saut, pas de `!Q`/`!` |
| `show segment-routing mpls connected-prefix-sid-map ipv4` / `show isis segment-routing` / `show ospf segment-routing` | index, SRGB identique |
| `show l2vpn atom vc` / XR `show l2vpn xconnect` | pseudowire `UP`, MTU identique |
| `show bgp ipv4 unicast rpki servers` / `… rpki table` | serveur connecté, ROA chargés ; routes `V`/`I`/`N` |

## Dépanner en cinq questions

1. **Trafic VPN perdu dans le cœur, routes présentes ?** LSP cassé : un /32 de PE résumé ou filtré, LDP absent sur un lien (étiquette `No Label`/`Untagged` dans `show mpls forwarding-table`), MTU.
2. **Routes VPNv4 reçues mais pas dans la VRF ?** RT import ≠ RT export, `address-family` non activée, prochain saut non étiqueté/injoignable.
3. **Session VPNv4 UP, aucune route ?** PE-CE non redistribué / non activé ; `send-community extended` manquant ; `route-policy` manquante côté XR.
4. **Boucle ou route absente en PE-CE eBGP ?** Même AS client sur les deux sites : `as-override` (PE) ou `allowas-in` (CE) ; SoO si lien de secours.
5. **SR : étiquettes incohérentes ?** SRGB différents entre nœuds, index dupliqués, `metric-style wide` absent (IS-IS), TI-LFA sans `prefix-priority`.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [NC.09 · NetCorp 09 : le WAN opérateur](../../fil-rouge-netcorp/netcorp-09-le-wan-operateur/)
- [3.09 · VXLAN BGP EVPN : routes de type 2, 3 et 5, passerelle anycast](../../tome-3-ccie/3.09-vxlan-bgp-evpn/)
- [3.15 · Cœur MPLS de TransitNet : IS-IS et LDP entre IOS XR et IOS-XE](../../tome-3-ccie/3.15-mpls-isis-ldp/)
- [3.16 · MPLS L3VPN : TransitNet ouvre ses services](../../tome-3-ccie/3.16-mpls-l3vpn/)
- [3.17 · L3VPN avancé : hub and spoke, extranet et Internet en VRF](../../tome-3-ccie/3.17-l3vpn-avance/)
- [3.18 · L2VPN : VPWS par LDP et EVPN VPWS entre IOS XR et IOS-XE](../../tome-3-ccie/3.18-l2vpn-vpws-evpn/)
- [3.19 · Segment Routing et TI-LFA sur le cœur de TransitNet](../../tome-3-ccie/3.19-segment-routing-ti-lfa/)
- [3.20 · BGP opérateur : réflecteurs hiérarchiques, communautés et RPKI](../../tome-3-ccie/3.20-bgp-operateur/)
- [3.27 · Campus fabric LISP/VXLAN sur Catalyst 9000v (SD-Access à la main)](../../tome-3-ccie/3.27-campus-fabric-lisp-vxlan/)
- [4.11 · Atelier de conception : du besoin à l'architecture (Helios)](../../tome-4-objectif-ccie/4.11-atelier-conception/)
- [4.14 · Conception SD-WAN : de DMVPN à Catalyst SD-WAN chez Helios](../../tome-4-objectif-ccie/4.14-conception-sdwan/)
<!-- labgen:fiche-labs:end -->
