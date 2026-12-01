# Fiche · ACL, protection du plan de contrôle (CoPP, iACL, uRPF)

> Retour à [l'index des fiches](README.md).

## L'essentiel

- Évaluation **séquentielle**, première correspondance gagne, `deny any` implicite en fin. Masque **inversé** (`0.0.0.255` = /24 ; `any` = `0.0.0.0 255.255.255.255` ; `host X`).
- Standard (1–99, 1300–1999 ou nommée) : source seule → près de la **destination**. Étendue (100–199, 2000–2699 ou nommée) : source, destination, protocole, ports → près de la **source**.
- Une ACL par interface, par sens, par protocole. `in` : paquets qui entrent ; `out` : paquets qui sortent, **sauf** ceux générés par le routeur lui-même.
- `established` (bits ACK/RST) pour le retour TCP ; pour UDP/ICMP, il faut des ACL réflexives, un pare-feu à zones ou un ASA.
- Laisser passer ce qu'il faut : OSPF (`permit ospf any any`), EIGRP (`permit eigrp`), HSRP/VRRP (224.0.0.2 / 224.0.0.18, 224.0.0.102 pour HSRPv2), BFD (UDP 3784/3785), ICMP utile (`unreachable`, `packet-too-big`, `echo-reply`, `time-exceeded`).
- `log` / `log-input` : traitement en logiciel, limité (`ip access-list logging interval`) ; pour dépanner, pas en permanence.
- Autres usages : `access-class` sur les VTY, ACL de NAT, de crypto map, de route map, de `distribute-list`, de `snmp-server community`.
- **uRPF** : `ip verify unicast source reachable-via rx` (strict : la route vers la source sort par l'interface d'arrivée) ou `any` (loose : la source est routable). Strict sur les accès, loose en bordure asymétrique.
- **iACL** (infrastructure) : en bordure, interdit tout ce qui est destiné aux adresses d'infrastructure sauf depuis les pairs attendus. **CoPP** : `control-plane` + `service-policy input` avec classes (routage, management, ICMP, reste) et `police` ; d'abord en observation (statistiques), puis en limitation.
- IPv6 : `ipv6 access-list`, préfixes CIDR, `ipv6 traffic-filter` ; penser aux exceptions ND (`nd-na`, `nd-ns`) et aux RA.

## Modèles

```
ip access-list extended ACL-LAN-ENTREE
 remark --- management vers le routeur
 permit tcp 10.10.99.0 0.0.0.255 any eq 22
 remark --- services internes
 permit udp 10.10.10.0 0.0.0.255 host 10.10.99.53 eq 53
 permit tcp 10.10.10.0 0.0.0.255 any eq 80 443
 permit icmp 10.10.10.0 0.0.0.255 any echo
 deny   ip any any log
interface e0/0
 ip access-group ACL-LAN-ENTREE in
line vty 0 4
 access-class ACL-ADMIN in
! CoPP
class-map match-all CM-ROUTAGE
 match access-group name ACL-ROUTAGE          ! ospf, eigrp, bgp (tcp 179), pim
class-map match-all CM-GESTION
 match access-group name ACL-GESTION          ! ssh, snmp, ntp depuis l'admin
class-map match-all CM-ICMP
 match access-group name ACL-ICMP
policy-map PM-COPP
 class CM-ROUTAGE
  police 1000000 conform-action transmit exceed-action transmit     ! jamais limiter le routage
 class CM-GESTION
  police 500000 conform-action transmit exceed-action drop
 class CM-ICMP
  police 64000 conform-action transmit exceed-action drop
 class class-default
  police 100000 conform-action transmit exceed-action drop
control-plane
 service-policy input PM-COPP
interface e0/1
 ip verify unicast source reachable-via any
```

## Vérifier

| Commande | Bon signe |
|---|---|
| `show access-lists [nom]` | compteurs `(N matches)` qui montent sur les bonnes lignes ; aucun compteur sur `deny ip any any` pour le trafic légitime |
| `show ip interface e0/0` | `Inbound access list is ACL-LAN-ENTREE` ; uRPF : `IP verify source reachable-via` |
| `show ip access-lists | include deny` + `show logging` | ce qui est bloqué (avec `log`) |
| `show policy-map control-plane` | paquets `conformed`/`exceeded` par classe ; `exceeded` à 0 sur le routage |
| `show ip traffic | include RPF` | compteurs uRPF (`unicast RPF drops`) |
| `test` : telnet vers un port, `ping` avec `source` | depuis la machine ou l'interface concernée |

## Dépanner en cinq questions

1. **Tout est bloqué après application ?** `deny` implicite : protocoles de routage, FHRP, management oubliés. Retire (`no ip access-group`), corrige, remets.
2. **Ligne jamais touchée ?** Ordre (une ligne plus large avant), masque inversé faux, mauvais sens/interface. Regarde les compteurs.
3. **Session sort mais ne revient pas ?** Pas d'`established`/état sur le retour, ou l'ACL `out` bloque le retour.
4. **Perte de SSH après CoPP ?** Classe gestion trop limitée ou ACL de gestion sans ta source ; toujours tester CoPP avec `transmit` partout d'abord.
5. **Trafic légitime jeté par uRPF ?** Routage asymétrique avec mode strict ; passe en `any` sur ce lien.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [1.09 · Listes de contrôle d'accès IPv4](../../tome-1-ccna/1.09-acl/)
- [1.15 · Un vrai serveur DNS : bind9](../../tome-1-ccna/1.15-dns-bind9/)
- [NC.06 · NetCorp 06 : la sécurisation](../../fil-rouge-netcorp/netcorp-06-la-securisation/)
- [2.26 · Observer le trafic : SPAN, RSPAN, ERSPAN, Flexible NetFlow et debug conditionnel](../../tome-2-ccnp/2.26-span-netflow/)
- [2.29 · Protéger l'infrastructure : ACL avancées, uRPF et CoPP](../../tome-2-ccnp/2.29-acl-urpf-copp/)
- [M.04 · Exploitation et conformité : sauvegardes, audits, durcissement](../../parcours-metier/m04-exploitation-conformite/)
- [3.01 · ASAv : interfaces, niveaux de sécurité, NAT et politiques](../../tome-3-ccie/3.01-asav-nat-politiques/)
- [4.06 · IPv6 de bout en bout : délégation de préfixe, SLAAC et DHCPv6, sécurité du premier saut, OSPFv3 et tunnel 6in4](../../tome-4-objectif-ccie/4.06-ipv6-bout-en-bout/)
- [4.10 · Sécurité de l'infrastructure en profondeur : couche 2, plan de gestion, CoPP, iACL et uRPF](../../tome-4-objectif-ccie/4.10-securite-infrastructure/)
<!-- labgen:fiche-labs:end -->
