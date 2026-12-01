# Fiche · Redondance de passerelle, BFD et convergence

> Retour à [l'index des fiches](README.md).

## L'essentiel

- **HSRP** (Cisco) : actif/veille, IP virtuelle, MAC `0000.0c07.acXX` (v1) ou `0000.0c9f.fXXX` (v2) ; groupes 0–255 (v1) / 0–4095 (v2) ; multicast 224.0.0.2 (v1) / 224.0.0.102 (v2), UDP 1985 ; priorité 100, **pas de préemption par défaut** ; Hello 3 s / Hold 10 s ; `track` décrémente la priorité (10 par défaut).
- **VRRP** (standard) : maître/sauvegarde, MAC `0000.5e00.01XX`, 224.0.0.18 (protocole 112) ; **préemption par défaut** ; le propriétaire de l'IP (priorité 255) est maître ; advertisement 1 s ; VRRPv3 = IPv4 **et** IPv6, temporisateurs en centisecondes.
- **GLBP** (Cisco) : partage de charge réel : un AVG attribue jusqu'à 4 MAC virtuelles (AVF) en round-robin / pondéré / par hôte ; 224.0.0.102, UDP 3222.
- Bonnes pratiques : aligner **racine STP** et passerelle active par VLAN ; `preempt delay minimum 60` pour laisser le routage converger au retour ; `track` sur l'uplink ou sur une sonde IP SLA ; temporisateurs rapides (`timers msec 200 msec 750`) si BFD indisponible ; authentification MD5.
- **BFD** : détection de panne en millisecondes, indépendante du protocole : `bfd interval 300 min_rx 300 multiplier 3` sur l'interface + activation dans le protocole (`bfd all-interfaces` OSPF/EIGRP, `neighbor … fall-over bfd` BGP, `standby … bfd` HSRP, `track … bfd`). Mode écho par défaut (le voisin renvoie, `no ip redirects` requis).
- Convergence IGP : détection (BFD, `carrier-delay`) → propagation (LSA/flooding) → calcul (SPF throttle) → installation (FIB). **LFA / rLFA / TI-LFA** précalculent un secours (`fast-reroute per-prefix`).
- **BGP PIC** : *core* (prochain saut qui change sans recalcul BGP) et *edge* (`bgp additional-paths install`, chemin de secours préinstallé).
- Couche 1/2 : `carrier-delay msec 0`, UDLD, `link debounce` ; sur les liens via un switch, le routeur ne voit pas la panne distante : BFD obligatoire.

## Modèles

```
interface vlan 10
 ip address 10.10.10.2 255.255.255.0
 standby version 2
 standby 10 ip 10.10.10.1
 standby 10 priority 110
 standby 10 preempt delay minimum 60
 standby 10 timers msec 200 msec 750
 standby 10 track 1 decrement 20
 standby 10 authentication md5 key-string <secret>
track 1 interface e0/0 line-protocol         ! ou : track 1 ip sla 1 reachability
! VRRPv3
fhrp version vrrp v3
interface vlan 20
 vrrp 20 address-family ipv4
  address 10.10.20.1 primary
  priority 110
  preempt delay minimum 30
  timers advertise 100
  track 1 decrement 20
! BFD
interface e0/0
 bfd interval 250 min_rx 250 multiplier 3
 no ip redirects
router ospf 1
 bfd all-interfaces
router bgp 65001
 neighbor 10.0.12.2 fall-over bfd
```

## Vérifier

| Commande | Bon signe |
|---|---|
| `show standby brief` | un `Active` et un `Standby` par groupe, `P` (preempt), bonne priorité, IP virtuelle |
| `show standby vlan 10` | temporisateurs, track et état, MAC virtuelle, `Preemption enabled` |
| `show vrrp brief` / `show vrrp` | `Master`/`Backup`, préemption, advertisement |
| `show glbp brief` | AVG actif, 4 forwarders répartis |
| `show track` | état `Up`, objet suivi, derniers changements |
| `show bfd neighbors [details]` | sessions `Up`, protocoles clients (`OSPF`, `BGP`), intervalles négociés |
| Depuis un hôte | `arp -a` → la MAC virtuelle ; ping continu pendant la bascule (< 1 s attendu) |

## Dépanner en cinq questions

1. **Deux routeurs actifs (`Active`/`Active`) ?** Ils ne se voient pas : VLAN/trunk coupé entre eux, ACL qui bloque 224.0.0.2/102, versions HSRP différentes, authentification.
2. **Le routeur principal ne reprend pas la main ?** `preempt` absent (HSRP) ; priorité pas assez haute après décrément.
3. **Bascule, mais les hôtes perdent la passerelle 30 s ?** Switch qui garde la MAC virtuelle sur l'ancien port : HSRP envoie un ARP gratuit, mais un STP lent ou un port-channel en reconvergence retarde ; vérifie la convergence STP d'abord.
4. **BFD jamais `Up` ?** Activé sur l'interface mais pas dans le protocole (ou l'inverse) ; `ip redirects` actif en mode écho ; ACL/CoPP qui jette UDP 3784/3785.
5. **Trafic qui boucle entre les deux cœurs ?** Racine STP et passerelle active sur des switches différents : réaligne par VLAN.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [1.13 · Redondance de passerelle : HSRP et VRRP](../../tome-1-ccna/1.13-hsrp-vrrp/)
- [2.04 · Campus : HSRP avec suivi IP SLA, VRRPv3 et GLBP](../../tome-2-ccnp/2.04-campus-fhrp/)
- [2.16 · BGP : double raccordement Internet en double pile](../../tome-2-ccnp/2.16-bgp-double-raccordement/)
- [2.35 · Architectures : conception, SD-Access, SD-WAN et raccordement au cloud](../../tome-2-ccnp/2.35-architectures-cloud/)
- [3.02 · ASAv : VPN site à site IKEv2 et haute disponibilité (failover)](../../tome-3-ccie/3.02-asav-vpn-ha/)
- [3.06 · NX-OS : prise en main et vPC](../../tome-3-ccie/3.06-nxos-vpc/)
- [3.07 · NX-OS : fabric spine-leaf, OSPF, BFD et BGP en bordure](../../tome-3-ccie/3.07-nxos-ospf-bgp/)
- [3.12 · SD-WAN Cisco : raccordement des WAN Edges (Catalyst 8000V)](../../tome-3-ccie/3.12-sdwan-wan-edges/)
- [3.19 · Segment Routing et TI-LFA sur le cœur de TransitNet](../../tome-3-ccie/3.19-segment-routing-ti-lfa/)
- [4.04 · Redistribution multipoint : étiquettes, distances administratives et domaines imbriqués](../../tome-4-objectif-ccie/4.04-redistribution-multipoint/)
- [4.13 · Haute disponibilité et convergence : HSRP rapide, BFD, LFA et BGP PIC](../../tome-4-objectif-ccie/4.13-haute-disponibilite-convergence/)
<!-- labgen:fiche-labs:end -->
