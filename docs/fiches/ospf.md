# Fiche · OSPF (v2 et v3)

> Le minimum vital à relire la veille d'un lab. Les pièges détaillés sont dans l'encadré de chaque lab ; ici, l'ordre des opérations, les valeurs par défaut et ce que `show` doit afficher. Retour à [l'index des fiches](README.md).

## L'essentiel en dix lignes

- Protocole à état de liens : chaque routeur connaît la **topologie** de sa zone (LSDB), calcule SPF, et ne voit des autres zones que des **résumés** (LSA 3) via les ABR.
- Zone 0 = *backbone* ; toute zone doit y être rattachée (physiquement ou par lien virtuel).
- Coût = `reference-bandwidth / bande passante` ; référence par défaut **100 Mb/s**, donc Gigabit = 1 = FastEthernet : mets `auto-cost reference-bandwidth 100000` **partout**.
- Voisins ≠ adjacents : sur un réseau broadcast, FULL seulement avec DR et BDR, `2WAY` avec les autres (normal).
- Types de LSA : 1 routeur, 2 réseau (DR), 3 résumé interzone, 4 ASBR, 5 externe, 7 externe NSSA. Types de routes : O, O IA, O E1/E2, O N1/N2.
- E2 (défaut) : métrique **fixe** de bout en bout ; E1 : métrique + coût interne. Préfère E1 si deux ASBR annoncent le même préfixe.
- Zones spéciales : *stub* (pas de LSA 5, défaut injecté par l'ABR), *totally stubby* (ni 3 ni 5, Cisco `no-summary`), NSSA (LSA 7 autorisés, **pas** de défaut automatique sauf `default-information-originate`), *totally NSSA*.
- Résumé interzone sur l'**ABR** (`area X range`), externe sur l'**ASBR** (`summary-address`).
- OSPFv3 : mêmes mécanismes, adjacences en lien-local, Router-ID 32 bits obligatoire, `ipv6 unicast-routing`, familles d'adresses possibles (`router ospfv3`).
- Authentification : MD5 (`ip ospf message-digest-key`) historique, **SHA** via `key chain` + `ip ospf authentication key-chain` ; OSPFv3 via IPsec (`ipv6 ospf authentication ipsec spi`) ou key chain.

## Ordre de configuration

```
router ospf 1
 router-id 10.255.0.1
 auto-cost reference-bandwidth 100000
 passive-interface default
 no passive-interface e0/0
 network 10.0.0.0 0.0.255.255 area 0        ! ou, sur l'interface : ip ospf 1 area 0
 area 10 stub [no-summary]                  ! sur TOUS les routeurs de la zone
 area 20 nssa [default-information-originate]
 area 10 range 10.10.0.0 255.255.0.0        ! ABR
 summary-address 172.16.0.0 255.255.0.0     ! ASBR
 default-information originate [always] [metric 10] [metric-type 1]
!
interface e0/0
 ip ospf network point-to-point              ! des DEUX côtés, sur les liens à deux routeurs
 ip ospf hello-interval 1 / dead-interval 3  ! ou bfd
 ip ospf cost 10
 ip ospf priority 0                          ! jamais DR
```

Ordre conseillé : Router-ID → référence de coût → interfaces passives → `network`/`ip ospf area` → vérifier les voisins → types de réseau et coûts → zones spéciales → résumés → redistribution/défaut → authentification en dernier (un côté à la fois).

## Valeurs par défaut à connaître

| Paramètre | Défaut | Remarque |
|---|---|---|
| Hello / Dead | 10 s / 40 s (broadcast, p2p) ; 30 s / 120 s (NBMA) | doivent être identiques entre voisins |
| Priorité DR | 1 | 0 = jamais DR ; plus haute gagne, puis RID ; **pas de préemption** |
| Distance administrative | 110 | ajustable par type : `distance ospf external 120` |
| Métrique redistribuée | 20 (E2), 1 pour BGP | `metric-type 1` pour tenir compte du coût interne |
| Référence de coût | 100 Mb/s | `auto-cost reference-bandwidth` en Mb/s, identique partout |
| Temporisateurs SPF (IOS XE) | `timers throttle spf 50 200 5000` | les augmenter stabilise, les baisser accélère |
| Retransmission LSA | 5 s | `ip ospf retransmit-interval` |
| MaxAge LSA | 3600 s, rafraîchi toutes les 1800 s | |

## Vérifier : les cinq commandes et ce qu'elles doivent montrer

| Commande | À lire | Bon signe |
|---|---|---|
| `show ip ospf neighbor` | état, rôle, interface | `FULL/DR`, `FULL/BDR`, `FULL/ -` (p2p) ; `2WAY/DROTHER` entre deux non-DR est normal |
| `show ip ospf interface brief` | zone, coût, état, nombre de voisins | coût cohérent avec la bande passante ; `P2P`/`BDR`… |
| `show ip ospf database` | LSA par type et par zone | un LSA 1 par routeur ; LSA 2 seulement sur les segments avec DR ; LSA 3 sur les ABR |
| `show ip route ospf` | types O / O IA / O E2 / O N2 | les résumés en O IA, les externes en E2 ; pas de doublon /32 inutile |
| `show ip ospf` | RID, zones, type (stub/NSSA), nombre de SPF | le compteur SPF **ne doit pas tourner** sur un réseau stable (lien qui bat) |

Compléments : `show ip ospf border-routers` (ABR/ASBR), `show ip ospf database external`, `show ip ospf rib`, `debug ip ospf adj` (le seul debug OSPF utile en dépannage d'adjacence), `show ip ospf statistics` (SPF).

## Dépanner en cinq questions

1. **Aucun voisin ?** Même sous-réseau, même zone, mêmes Hello/Dead, même authentification, même type de réseau, interface non passive, pas d'ACL qui bloque 224.0.0.5/6 (protocole 89). → `debug ip ospf adj`.
2. **Bloqué en EXSTART/EXCHANGE ?** MTU différente. Aligne les MTU (ou `ip ospf mtu-ignore` en dépannage seulement).
3. **FULL mais route absente ?** Type de réseau différent des deux côtés (broadcast/p2p), zone stub sans défaut, filtrage (`distribute-list` ne filtre que la RIB locale, `area filter-list` filtre les LSA 3), résumé qui absorbe (route vers Null0).
4. **Route présente mais mauvais chemin ?** Coût (référence !), E1/E2, coût vers l'ASBR, `maximum-paths`.
5. **Instabilité ?** Lien qui bat (`show ip ospf statistics`, Syslog), Hello trop courts sur un lien saturé, deux routeurs avec le **même RID** (`%OSPF-4-DUP_RTRID`).

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [1.06 · OSPFv2 en zone unique](../../tome-1-ccna/1.06-ospfv2/)
- [1.09 · Listes de contrôle d'accès IPv4](../../tome-1-ccna/1.09-acl/)
- [1.12 · IPv6 : EUI-64, SLAAC, DHCPv6 et OSPFv3](../../tome-1-ccna/1.12-ipv6/)
- [1.14 · VPN IPsec site à site : crypto map et VTI](../../tome-1-ccna/1.14-vpn-ipsec/)
- [NC.03 · NetCorp 03 : le siège de Paris](../../fil-rouge-netcorp/netcorp-03-le-siege/)
- [NC.04 · NetCorp 04 : deux opérateurs](../../fil-rouge-netcorp/netcorp-04-deux-operateurs/)
- [NC.05 · NetCorp 05 : les agences](../../fil-rouge-netcorp/netcorp-05-les-agences/)
- [2.05 · OSPF multizone : rôles des routeurs et types de LSA](../../tome-2-ccnp/2.05-ospf-multizone/)
- [2.06 · OSPF : zones stub, totally stubby, NSSA et résumés](../../tome-2-ccnp/2.06-ospf-zones-speciales/)
- [2.07 · OSPF : lien virtuel, authentification et filtrage](../../tome-2-ccnp/2.07-ospf-securite-filtrage/)
- [2.08 · OSPFv3 avec familles d'adresses (IPv4 et IPv6)](../../tome-2-ccnp/2.08-ospfv3-af/)
- [2.10 · Redistribution mutuelle et contrôle des routes](../../tome-2-ccnp/2.10-redistribution/)
- [2.12 · VRF-Lite : tables de routage séparées et fuite de routes](../../tome-2-ccnp/2.12-vrf-lite/)
- [2.16 · BGP : double raccordement Internet en double pile](../../tome-2-ccnp/2.16-bgp-double-raccordement/)
- [2.17 · BGP : réflecteurs de routes et MP-BGP IPv6](../../tome-2-ccnp/2.17-bgp-rr-ipv6/)
- [2.20 · Tunnels GRE : routage par-dessus, routage récursif et MTU](../../tome-2-ccnp/2.20-gre/)
- [M.02 · Gérer un changement : MOP, fenêtre de maintenance, retour arrière](../../parcours-metier/m02-gerer-un-changement/)
- [3.07 · NX-OS : fabric spine-leaf, OSPF, BFD et BGP en bordure](../../tome-3-ccie/3.07-nxos-ospf-bgp/)
- [3.16 · MPLS L3VPN : TransitNet ouvre ses services](../../tome-3-ccie/3.16-mpls-l3vpn/)
- [3.23 · Intégration continue réseau : Git, Batfish et pyATS](../../tome-3-ccie/3.23-ci-reseau/)
- [3.26 · Supervision : LibreNMS, SNMPv3, Syslog et alertes](../../tome-3-ccie/3.26-supervision-librenms/)
- [4.01 · OSPF en profondeur : NSSA, adresse de transfert, aires isolées et filtrage](../../tome-4-objectif-ccie/4.01-ospf-profondeur/)
- [4.04 · Redistribution multipoint : étiquettes, distances administratives et domaines imbriqués](../../tome-4-objectif-ccie/4.04-redistribution-multipoint/)
- [4.06 · IPv6 de bout en bout : délégation de préfixe, SLAAC et DHCPv6, sécurité du premier saut, OSPFv3 et tunnel 6in4](../../tome-4-objectif-ccie/4.06-ipv6-bout-en-bout/)
- [4.08 · DMVPN double hub et front-door VRF : IKEv2, BGP dynamique et raccourcis de phase 3](../../tome-4-objectif-ccie/4.08-dmvpn-double-hub-fvrf/)
- [4.12 · Migration sans coupure : EIGRP vers OSPF, retrait d'un cœur et procédure écrite](../../tome-4-objectif-ccie/4.12-migration-sans-coupure/)
- [4.13 · Haute disponibilité et convergence : HSRP rapide, BFD, LFA et BGP PIC](../../tome-4-objectif-ccie/4.13-haute-disponibilite-convergence/)
<!-- labgen:fiche-labs:end -->
