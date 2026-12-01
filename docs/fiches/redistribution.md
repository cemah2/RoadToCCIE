# Fiche · Redistribution et contrôle des routes

> Retour à [l'index des fiches](README.md).

## L'essentiel

- On ne redistribue que ce qui est **dans la table de routage par le protocole source** (plus les interfaces connectées couvertes par ce protocole).
- Chaque protocole a besoin d'une **métrique d'amorçage** compatible : OSPF 20 (E2) par défaut ; EIGRP **aucune** (route ignorée) → `metric bw delay reliability load mtu` ou `default-metric` ; BGP garde la métrique IGP en MED ; RIP infini.
- Redistribution en **deux points** (ou plus) = risque de boucle et de *route feedback* : une route native d'un domaine revient par l'autre avec une meilleure distance administrative (EIGRP externe 170 vs OSPF 110 → OSPF gagne sur une route qui était EIGRP interne !).
- Trois remèdes, à combiner : **étiquettes** (`set tag` à l'entrée, `match tag` + `deny` au retour), **distance administrative** ciblée (`distance 171 0.0.0.0 255.255.255.255 ACL` pour les préfixes concernés), **filtrage par préfixes** (`prefix-list`).
- Les routes externes doivent être reconnaissables : OSPF E1/E2 ou N1/N2, EIGRP `D EX` (170). Utilise-le pour auditer : `show ip route | include EX|E2`.
- `distribute-list … in` filtre ce qui entre dans la **RIB** du routeur (pas les LSA en OSPF, donc pas la LSDB des voisins) ; `… out` sur une redistribution filtre ce qui est redistribué.
- Résumer à la frontière réduit le feedback : résumé externe OSPF (`summary-address`) ou résumé EIGRP sur interface.
- `redistribute connected` et `redistribute static` passent par une route map : jamais à nu.

## Modèle de configuration (deux points, étiquettes)

```
route-map RM-OSPF-VERS-EIGRP deny 10
 match tag 100                     ! revient d'EIGRP : on ne renvoie pas
route-map RM-OSPF-VERS-EIGRP permit 20
 set tag 110
route-map RM-EIGRP-VERS-OSPF deny 10
 match tag 110
route-map RM-EIGRP-VERS-OSPF permit 20
 set tag 100
router eigrp 100
 redistribute ospf 1 metric 100000 100 255 1 1500 route-map RM-OSPF-VERS-EIGRP
router ospf 1
 redistribute eigrp 100 subnets metric-type 1 route-map RM-EIGRP-VERS-OSPF
```

Identique sur le second routeur de frontière. Puis, si une route interne EIGRP peut revenir par OSPF : `distance ospf external 171` sous `router ospf` des frontières.

## Table des distances administratives

| Source | AD | | Source | AD |
|---|---|---|---|---|
| Connectée | 0 | | OSPF (toutes) | 110 |
| Statique | 1 | | IS-IS | 115 |
| Résumé EIGRP | 5 | | RIP | 120 |
| eBGP | 20 | | EIGRP externe | 170 |
| EIGRP interne | 90 | | iBGP | 200 |
| | | | Inconnue / Null | 255 |

## Vérifier

| Commande | Bon signe |
|---|---|
| `show ip route` sur un routeur de chaque domaine | les routes de l'autre domaine en externe, **une seule fois**, par le bon ASBR |
| `show ip route 10.1.1.0 255.255.255.0` | `Tag 100`, type de métrique, distance : c'est ici qu'on voit le feedback |
| `show ip ospf database external` / `show ip eigrp topology` | qui annonce quoi, avec quelle étiquette |
| `show route-map` | compteurs des clauses `deny` qui **montent** : le filtre travaille |
| `traceroute` dans les deux sens | pas de boucle, chemin attendu, symétrie si voulue |

## Dépanner en cinq questions

1. **Route non redistribuée ?** Pas dans la RIB par ce protocole ; métrique manquante (EIGRP) ; `subnets` manquant sur vieux IOS ; route-map qui termine par un `deny` implicite.
2. **Route présente des deux côtés avec le mauvais chemin ?** Feedback : compare les AD, étiquette, applique `distance`.
3. **Boucle ou trou noir intermittent ?** Deux frontières qui s'annoncent mutuellement ; vérifie les étiquettes sur **les deux** routeurs dans **les deux** sens.
4. **Métrique bizarre (E2 toutes égales) ?** Normal pour E2 ; passe en E1 ou ajuste `metric` par route map si tu veux départager.
5. **Route par défaut qui disparaît ?** `default-information originate` sans `always` et la route source a changé de protocole.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [NC.07 · NetCorp 07 : le rachat](../../fil-rouge-netcorp/netcorp-07-le-rachat/)
- [2.05 · OSPF multizone : rôles des routeurs et types de LSA](../../tome-2-ccnp/2.05-ospf-multizone/)
- [2.10 · Redistribution mutuelle et contrôle des routes](../../tome-2-ccnp/2.10-redistribution/)
- [3.10 · Fabric VXLAN EVPN multi-locataire : VRF, routes de type 5 et leaf de bordure](../../tome-3-ccie/3.10-fabric-multi-locataire/)
- [3.16 · MPLS L3VPN : TransitNet ouvre ses services](../../tome-3-ccie/3.16-mpls-l3vpn/)
- [4.02 · EIGRP en profondeur : mode nommé, stub et leak-map, variance, résumés et filtrage par étiquette](../../tome-4-objectif-ccie/4.02-eigrp-profondeur/)
- [4.04 · Redistribution multipoint : étiquettes, distances administratives et domaines imbriqués](../../tome-4-objectif-ccie/4.04-redistribution-multipoint/)
- [4.06 · IPv6 de bout en bout : délégation de préfixe, SLAAC et DHCPv6, sécurité du premier saut, OSPFv3 et tunnel 6in4](../../tome-4-objectif-ccie/4.06-ipv6-bout-en-bout/)
- [4.08 · DMVPN double hub et front-door VRF : IKEv2, BGP dynamique et raccourcis de phase 3](../../tome-4-objectif-ccie/4.08-dmvpn-double-hub-fvrf/)
- [4.12 · Migration sans coupure : EIGRP vers OSPF, retrait d'un cœur et procédure écrite](../../tome-4-objectif-ccie/4.12-migration-sans-coupure/)
<!-- labgen:fiche-labs:end -->
