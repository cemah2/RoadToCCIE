# Fiche · EIGRP

> Retour à [l'index des fiches](README.md).

## L'essentiel

- Vecteur de distance avancé : **DUAL** garantit l'absence de boucle grâce à la **condition de faisabilité** : un voisin est *feasible successor* si sa distance annoncée (RD) est **strictement inférieure** à ma distance de faisabilité (FD).
- Métrique composite : par défaut bande passante (la plus faible du chemin) et délai (somme) ; K1 = K3 = 1, les autres à 0. Mode nommé : *wide metrics* (64 bits), nécessaires au-delà du Gigabit.
- Voisins découverts par Hello multicast 224.0.0.10 ; conditions : même AS, mêmes K, même sous-réseau, authentification identique. **Les temporisateurs peuvent différer.**
- Requêtes (*queries*) quand une route perd son successeur sans FS : la route passe *Active* ; un voisin qui ne répond pas en 3 min → **SIA**. Les routeurs `stub` et les résumés limitent la portée des requêtes.
- `stub` (connected summary par défaut) : n'est jamais interrogé, n'annonce que ce qu'il possède ; `leak-map` pour laisser passer des exceptions.
- Partage de charge inégal : `variance N` autorise les chemins **faisables** dont la FD ≤ N × meilleure FD.
- Résumé sur interface (`summary-address`), route vers Null0 distance 5 ; `auto-summary` à proscrire.
- Mode nommé (`router eigrp NOM` + `address-family ipv4 unicast autonomous-system 100`) : tout au même endroit, IPv4 et IPv6, authentification SHA-256, obligatoire pour les wide metrics.

## Ordre de configuration (mode nommé)

```
key chain KC-EIGRP
 key 1
  key-string <secret>
router eigrp NETCORP
 address-family ipv4 unicast autonomous-system 100
  eigrp router-id 10.255.0.1
  network 10.0.0.0 0.255.255.255
  af-interface default
   passive-interface
   authentication mode hmac-sha-256 <secret>     ! ou authentication key-chain KC-EIGRP (MD5)
  af-interface e0/0
   no passive-interface
   hello-interval 1 / hold-time 3
   summary-address 10.10.0.0 255.255.0.0
  topology base
   variance 2
   maximum-paths 4
   redistribute ospf 1 metric 100000 10 255 1 1500
   distribute-list route-map RM-FILTRE out e0/1
  eigrp stub connected summary leak-map LM-EXCEPTIONS
```

Mode classique : `router eigrp 100`, `no auto-summary`, `network`, `passive-interface` ; sur l'interface : `ip summary-address eigrp 100 …`, `ip authentication mode eigrp 100 md5`, `ip hello-interval eigrp 100 1`.

## Valeurs par défaut

| Paramètre | Défaut |
|---|---|
| Hello / Hold | 5 s / 15 s (60 s / 180 s sous 1,5 Mb/s) ; peuvent différer entre voisins |
| Distance administrative | interne 90, externe 170, résumé 5 |
| Valeurs K | K1=1 K2=0 K3=1 K4=0 K5=0 ; doivent être identiques |
| Métrique de redistribution | **aucune** (route non injectée) sauf `default-metric` ou `metric` ; entre EIGRP ↔ EIGRP, conservée |
| `maximum-paths` | 4 ; `variance` 1 |
| SIA | 3 min (`timers active-time`) ; SIA-Query à 1 min 30 |
| Stub | désactivé ; `connected summary` quand activé |

## Vérifier

| Commande | Bon signe |
|---|---|
| `show ip eigrp neighbors` | `Q Cnt` = 0 ; `Uptime` qui ne se remet pas à zéro ; `SRTT` raisonnable |
| `show ip eigrp topology [all-links]` | `P` (passive) partout ; FS listés avec FD/RD ; aucun `A` (active) persistant |
| `show ip eigrp topology 10.1.1.0/24` | détail : pourquoi un voisin n'est pas FS (RD ≥ FD) |
| `show ip route eigrp` | `D` interne, `D EX` externe, résumés `D` vers Null0 |
| `show ip protocols` | K, AS, interfaces passives, filtrage, `auto-summary`, stub |
| `show ip eigrp interfaces detail` | authentification, Hello, nombre de pairs |

## Dépanner en cinq questions

1. **Pas de voisin ?** AS, K, sous-réseau, authentification, `passive-interface`, ACL sur 224.0.0.10 (protocole 88). `%DUAL-5-NBRCHANGE … K-value mismatch` est explicite.
2. **Voisin qui bat ?** `Hold` trop court sur un lien saturé, MTU/unicast cassé (`show ip eigrp neighbors` : `Q Cnt` qui monte, `retries`), authentification avec `accept-lifetime` expiré.
3. **Route manquante ?** Stub en transit, résumé qui absorbe, `distribute-list`, `split horizon` sur un hub (DMVPN : `no ip split-horizon eigrp 100`), route redistribuée sans métrique.
4. **Partage de charge absent ?** Chemin non faisable (RD ≥ FD) : `variance` ne peut rien ; corriger le délai (`delay`) pour rendre le chemin faisable.
5. **SIA ?** Chercher le voisin qui ne répond pas (`show ip eigrp topology active`), souvent un routeur distant surchargé ou un lien lent : résumés et stubs pour borner les requêtes.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [NC.07 · NetCorp 07 : le rachat](../../fil-rouge-netcorp/netcorp-07-le-rachat/)
- [2.09 · EIGRP classique puis nommé : DUAL, partage inégal, stub et résumés](../../tome-2-ccnp/2.09-eigrp/)
- [2.10 · Redistribution mutuelle et contrôle des routes](../../tome-2-ccnp/2.10-redistribution/)
- [2.21 · DMVPN : phases 1, 2 et 3, protégé par IPsec](../../tome-2-ccnp/2.21-dmvpn/)
- [4.02 · EIGRP en profondeur : mode nommé, stub et leak-map, variance, résumés et filtrage par étiquette](../../tome-4-objectif-ccie/4.02-eigrp-profondeur/)
- [4.03 · BGP en profondeur : confédération, local-as, communautés et politiques des opérateurs](../../tome-4-objectif-ccie/4.03-bgp-profondeur/)
- [4.04 · Redistribution multipoint : étiquettes, distances administratives et domaines imbriqués](../../tome-4-objectif-ccie/4.04-redistribution-multipoint/)
- [4.12 · Migration sans coupure : EIGRP vers OSPF, retrait d'un cœur et procédure écrite](../../tome-4-objectif-ccie/4.12-migration-sans-coupure/)
<!-- labgen:fiche-labs:end -->
