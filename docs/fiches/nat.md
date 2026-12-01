# Fiche · NAT et PAT

> Retour à [l'index des fiches](README.md).

## L'essentiel

- Vocabulaire Cisco : **inside local** (privée, vue de l'intérieur), **inside global** (publique qui la représente), **outside local/global** (la destination, vue de dedans / de dehors).
- Trois formes : **statique** (1:1, permanent, sert aussi à publier un serveur ; variante de port `static tcp … 80`), **dynamique** (pool, 1:1 temporaire), **PAT** / *overload* (N:1 sur une adresse ou un pool, traduction des ports).
- Ordre des opérations : en entrée côté *inside* → **routage puis NAT** (inside→outside) ; en entrée côté *outside* → **NAT puis routage** (outside→inside). Les ACL d'interface voient : en entrée sur l'outside, l'adresse **globale** ; en sortie vers l'outside, l'adresse **globale** aussi (traduction déjà faite).
- Le NAT **doit** être exclu pour le trafic VPN site à site (ACL de NAT avec `deny` vers les LAN distants) et pour le trafic interne entre sites.
- NAT par route map : choisir l'adresse de sortie selon l'opérateur (`ip nat inside source route-map RM-ISPA interface e0/1 overload`), indispensable en double raccordement, et le `match interface` suit le routage.
- NAT dans une VRF : `ip nat inside source list … vrf CLIENT overload` ; `match-in-vrf` quand l'intérieur et l'extérieur sont dans la même VRF.
- NAT64 avec état (`nat64 prefix stateful 64:ff9b::/96`) + DNS64 ; NAT66/NPTv6 rare.
- CGNAT, *hairpinning* (NAT loopback), ALG (`ip nat service`) : sources classiques de bizarreries.

## Ordre de configuration

```
interface e0/0
 ip nat inside
interface e0/1
 ip nat outside
ip access-list extended ACL-NAT
 deny   ip 10.10.0.0 0.0.255.255 10.20.0.0 0.0.255.255   ! trafic VPN / inter-sites : pas de NAT
 permit ip 10.10.0.0 0.0.255.255 any
ip nat inside source list ACL-NAT interface e0/1 overload
ip nat inside source static tcp 10.10.30.10 443 interface e0/1 443   ! publication
ip nat inside source static 10.10.30.11 203.0.113.11                   ! 1:1
ip nat pool POOL-PUB 203.0.113.20 203.0.113.30 netmask 255.255.255.0
ip nat inside source list ACL-NAT pool POOL-PUB overload
! double opérateur
route-map RM-ISPA permit 10
 match ip address ACL-NAT
 match interface e0/1
ip nat inside source route-map RM-ISPA interface e0/1 overload
ip nat inside source route-map RM-ISPB interface e0/2 overload
```

## Vérifier

| Commande | Bon signe |
|---|---|
| `show ip nat translations [verbose]` | entrées `tcp 203.0.113.1:1024 10.10.10.5:1024 …` après un trafic ; statiques présentes en permanence |
| `show ip nat statistics` | interfaces inside/outside listées ; `Hits` qui montent, `Misses` qui n'explosent pas ; règles dynamiques avec leur ACL/pool |
| `debug ip nat` (lab seulement) | `s=10.10.10.5->203.0.113.1, d=8.8.8.8` à chaque paquet |
| `show access-lists ACL-NAT` | compteurs des lignes `deny`/`permit` cohérents avec le trafic |
| `clear ip nat translation *` | nécessaire avant de modifier une règle en service |

## Dépanner en cinq questions

1. **Rien n'est traduit ?** `ip nat inside`/`outside` manquant ou inversé ; ACL qui ne couvre pas la source ; route de retour absente côté opérateur pour le pool (adresses non connectées → `ip route … Null0` + annonce).
2. **Un seul hôte à la fois ?** `overload` oublié.
3. **VPN cassé après le NAT ?** Pas de `deny` du trafic VPN en tête de l'ACL de NAT.
4. **Publication inaccessible ?** ACL entrante sur l'outside qui ne permet pas vers l'adresse **publique** ; port déjà utilisé par le routeur lui-même (SSH 22, HTTPS 443 de l'interface web) ; `ip nat inside source static … extendable` si plusieurs règles partagent l'adresse.
5. **Bascule d'opérateur sans effet ?** Traductions existantes vers l'ancien opérateur : `clear ip nat translation *` ou EEM sur le changement de `track` ; route map sans `match interface`.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [1.08 · NAT statique, NAT dynamique et PAT](../../tome-1-ccna/1.08-nat-pat/)
- [1.14 · VPN IPsec site à site : crypto map et VTI](../../tome-1-ccna/1.14-vpn-ipsec/)
- [1.19 · Virtualisation et conteneurs : VM, Docker et réseaux virtuels](../../tome-1-ccna/1.19-virtualisation/)
- [1.25 · Réflexes de dépannage : dix mini-pannes en cinq minutes](../../tome-1-ccna/1.25-reflexes-depannage/)
- [NC.01 · NetCorp 01 : le premier bureau de Lyon](../../fil-rouge-netcorp/netcorp-01-premier-bureau/)
- [NC.07 · NetCorp 07 : le rachat](../../fil-rouge-netcorp/netcorp-07-le-rachat/)
- [2.11 · Deux opérateurs : IP SLA, routes suivies, NAT par route map et PBR](../../tome-2-ccnp/2.11-pbr-ipsla/)
- [2.18 · NAT avancée : NAT dans les VRF et NAT64](../../tome-2-ccnp/2.18-nat-avancee/)
- [2.23 · Dépannage des VPN : DMVPN, NHRP, IKEv2 et IPsec](../../tome-2-ccnp/2.23-depannage-vpn/)
- [2.33 · Segmentation : VRF-Lite, routeur de fusion et pare-feu à zones](../../tome-2-ccnp/2.33-segmentation/)
- [M.02 · Gérer un changement : MOP, fenêtre de maintenance, retour arrière](../../parcours-metier/m02-gerer-un-changement/)
- [3.01 · ASAv : interfaces, niveaux de sécurité, NAT et politiques](../../tome-3-ccie/3.01-asav-nat-politiques/)
- [3.02 · ASAv : VPN site à site IKEv2 et haute disponibilité (failover)](../../tome-3-ccie/3.02-asav-vpn-ha/)
- [3.03 · FortiGate : politiques, NAT, publication et VPN IPsec vers IOS-XE](../../tome-3-ccie/3.03-fortigate-politiques-vpn/)
- [3.14 · SD-WAN Cisco : groupes de configuration, accès Internet local et QoS](../../tome-3-ccie/3.14-sdwan-config-groups-dia-qos/)
- [3.17 · L3VPN avancé : hub and spoke, extranet et Internet en VRF](../../tome-3-ccie/3.17-l3vpn-avance/)
<!-- labgen:fiche-labs:end -->
