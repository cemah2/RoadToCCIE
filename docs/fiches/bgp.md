# Fiche · BGP

> Le minimum vital à relire avant un lab BGP. Retour à [l'index des fiches](README.md).

## L'essentiel en dix lignes

- Protocole à vecteur de chemin sur **TCP 179** ; les voisins sont déclarés à la main, rien n'est découvert.
- eBGP (AS différents) : TTL 1 par défaut, prochain saut changé, route préférée ; iBGP (même AS) : TTL 255, prochain saut **inchangé**, pas de réannonce entre pairs iBGP (*split horizon*).
- Une route n'est utilisable (`>`) que si son **prochain saut est joignable** et qu'elle n'a pas été synchronisée/filtrée ; `r` = RIB failure (une route meilleure existe déjà en IGP).
- Choix du meilleur chemin : **W**eight > **L**ocal pref > **L**ocal (originated) > **A**S-path court > **O**rigine (i < e < ?) > **M**ED bas > **e**BGP > IGP vers le prochain saut > plus ancien > RID bas > adresse de voisin basse. Mnémonique : *We Love Oranges AS Oranges Mean Pure Refreshment*.
- Influence **sortante** (ce que je reçois des autres) : weight (local), local pref (tout l'AS). Influence **entrante** (ce que les autres choisissent) : AS-path prepend, MED, communautés de l'opérateur.
- `network` annonce ce qui est **exactement** dans la table de routage ; `redistribute` injecte avec origine `?` ; `aggregate-address` résume ce que BGP connaît déjà.
- Communautés : `send-community` obligatoire par voisin ; bien connues : `no-export` (pas hors de l'AS), `no-advertise` (pas à qui que ce soit), `local-as` (pas hors de la sous-confédération).
- Passer à l'échelle : réflecteurs de routes (`route-reflector-client`, `cluster-id`), confédérations, `peer-group` / `peer-template`.
- Filtrage : `prefix-list` (préfixes), `filter-list` + `ip as-path access-list` (regex sur le chemin), `route-map` (tout, avec `set`), `maximum-prefix` (protection), ORF (le voisin applique ma prefix-list).
- MP-BGP : `address-family ipv6 unicast`, `vpnv4`, `l2vpn evpn` ; les voisins sont **activés** par famille (`neighbor X activate`).

## Ordre de configuration

```
router bgp 65001
 bgp router-id 10.255.0.1
 bgp log-neighbor-changes
 no bgp default ipv4-unicast                     ! propre : activer par famille
 neighbor 10.255.0.2 remote-as 65001
 neighbor 10.255.0.2 update-source Loopback0     ! iBGP sur loopbacks
 neighbor 100.64.1.1 remote-as 65100
 neighbor 100.64.1.1 ttl-security hops 1         ! ou ebgp-multihop si loopbacks
 neighbor 100.64.1.1 password <secret>
 address-family ipv4 unicast
  neighbor 10.255.0.2 activate
  neighbor 10.255.0.2 next-hop-self
  neighbor 100.64.1.1 activate
  neighbor 100.64.1.1 prefix-list PL-SORTIE out
  neighbor 100.64.1.1 route-map RM-ISPA-IN in
  neighbor 100.64.1.1 maximum-prefix 1000 90 restart 5
  neighbor 100.64.1.1 send-community both
  network 203.0.113.0 mask 255.255.255.0         ! + ip route 203.0.113.0 255.255.255.0 Null0
  aggregate-address 203.0.112.0 255.255.254.0 summary-only
```

Ordre conseillé : RID → voisins et sessions UP (`show bgp summary`) → `next-hop-self` iBGP → annonces (`network`, route Null0) → vérifier `show ip bgp` des deux côtés → politiques (route-map) → `clear ip bgp * soft` → protections (prefix-list, max-prefix, TTL, mot de passe).

## Valeurs par défaut à connaître

| Paramètre | Défaut |
|---|---|
| Keepalive / Hold | 60 s / 180 s (négocié au plus petit hold) |
| Distance administrative | eBGP 20, iBGP 200, locale 200 |
| Weight | 0 (32768 pour les routes locales) ; local au routeur, non transmis |
| Local preference | 100 ; transmis en iBGP seulement |
| MED | 0 (absent = 0) ; comparé entre routes du **même AS voisin** sauf `always-compare-med` |
| TTL eBGP | 1 (`ebgp-multihop 255` ou `ttl-security hops N`) |
| Mise à jour | incrémentale ; `advertisement-interval` 30 s eBGP, 0 iBGP (IOS XE) |
| Route dampening | désactivé |

## Vérifier

| Commande | Bon signe |
|---|---|
| `show bgp ipv4 unicast summary` | colonne `State/PfxRcd` = un **nombre** (pas `Idle`, `Active`, `Connect`) |
| `show bgp ipv4 unicast` | `*>` devant la route voulue ; `i` = iBGP ; prochain saut joignable |
| `show bgp ipv4 unicast 203.0.113.0/24` | attributs détaillés, qui l'a annoncée, pourquoi elle est meilleure |
| `show bgp ipv4 unicast neighbors X advertised-routes` / `received-routes` (nécessite `soft-reconfiguration inbound`) | ce qui part / ce qui arrive **avant** filtrage |
| `show bgp ipv4 unicast regexp ^65100_` | routes passant par l'AS 65100 |
| `show ip bgp community no-export` | routes marquées |
| `show route-map`, `show ip prefix-list detail` | compteurs qui bougent |

## Dépanner en cinq questions

1. **Session `Idle` ?** Pas de route vers le voisin, ou `remote-as` faux. **`Active` ?** TCP n'aboutit pas : ACL, `update-source` manquant d'un côté, TTL (loopbacks sans multihop), mot de passe différent.
2. **Session UP, 0 préfixe ?** Pas de `activate` par famille, `network` sans route exacte, filtre sortant chez le voisin, `maximum-prefix` dépassé (session en `Idle (PfxCt)`).
3. **Route reçue mais pas `>` ?** Prochain saut injoignable (`next-hop-self`), route déjà dans la RIB via un IGP meilleur (`r`), `bgp` en attente (`bgp bestpath`).
4. **Mauvais chemin choisi ?** Déroule la liste : weight, local pref, AS-path, origine, MED. `show bgp … 203.0.113.0` dit la raison (`best`).
5. **Politique sans effet ?** Oubli de `clear ip bgp * soft`, `send-community`, route-map avec `match` sur une prefix-list vide, `permit` vide en fin de route-map manquant (tout le reste est bloqué).

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [NC.04 · NetCorp 04 : deux opérateurs](../../fil-rouge-netcorp/netcorp-04-deux-operateurs/)
- [NC.08 · NetCorp 08 : le datacenter](../../fil-rouge-netcorp/netcorp-08-le-datacenter/)
- [NC.09 · NetCorp 09 : le WAN opérateur](../../fil-rouge-netcorp/netcorp-09-le-wan-operateur/)
- [2.13 · BGP : sessions eBGP et iBGP](../../tome-2-ccnp/2.13-bgp-sessions/)
- [2.14 · BGP : attributs et choix du meilleur chemin](../../tome-2-ccnp/2.14-bgp-attributs/)
- [2.15 · BGP : filtrage, listes de préfixes, AS-path et communautés](../../tome-2-ccnp/2.15-bgp-filtrage/)
- [2.16 · BGP : double raccordement Internet en double pile](../../tome-2-ccnp/2.16-bgp-double-raccordement/)
- [2.17 · BGP : réflecteurs de routes et MP-BGP IPv6](../../tome-2-ccnp/2.17-bgp-rr-ipv6/)
- [2.35 · Architectures : conception, SD-Access, SD-WAN et raccordement au cloud](../../tome-2-ccnp/2.35-architectures-cloud/)
- [3.05 · Interopérabilité : IPsec et BGP entre Cisco, FortiGate et VyOS](../../tome-3-ccie/3.05-interop-ipsec-bgp/)
- [3.07 · NX-OS : fabric spine-leaf, OSPF, BFD et BGP en bordure](../../tome-3-ccie/3.07-nxos-ospf-bgp/)
- [3.09 · VXLAN BGP EVPN : routes de type 2, 3 et 5, passerelle anycast](../../tome-3-ccie/3.09-vxlan-bgp-evpn/)
- [3.10 · Fabric VXLAN EVPN multi-locataire : VRF, routes de type 5 et leaf de bordure](../../tome-3-ccie/3.10-fabric-multi-locataire/)
- [3.16 · MPLS L3VPN : TransitNet ouvre ses services](../../tome-3-ccie/3.16-mpls-l3vpn/)
- [3.18 · L2VPN : VPWS par LDP et EVPN VPWS entre IOS XR et IOS-XE](../../tome-3-ccie/3.18-l2vpn-vpws-evpn/)
- [3.20 · BGP opérateur : réflecteurs hiérarchiques, communautés et RPKI](../../tome-3-ccie/3.20-bgp-operateur/)
- [3.27 · Campus fabric LISP/VXLAN sur Catalyst 9000v (SD-Access à la main)](../../tome-3-ccie/3.27-campus-fabric-lisp-vxlan/)
- [4.03 · BGP en profondeur : confédération, local-as, communautés et politiques des opérateurs](../../tome-4-objectif-ccie/4.03-bgp-profondeur/)
- [4.08 · DMVPN double hub et front-door VRF : IKEv2, BGP dynamique et raccourcis de phase 3](../../tome-4-objectif-ccie/4.08-dmvpn-double-hub-fvrf/)
- [4.11 · Atelier de conception : du besoin à l'architecture (Helios)](../../tome-4-objectif-ccie/4.11-atelier-conception/)
- [4.13 · Haute disponibilité et convergence : HSRP rapide, BFD, LFA et BGP PIC](../../tome-4-objectif-ccie/4.13-haute-disponibilite-convergence/)
<!-- labgen:fiche-labs:end -->
