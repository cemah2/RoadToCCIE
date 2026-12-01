# Fiche · IPv6 (adressage, NDP, SLAAC/DHCPv6, transition)

> Retour à [l'index des fiches](README.md).

## L'essentiel

- 128 bits, hexadécimal, `::` une seule fois. Types : **global unicast** 2000::/3 (documentation 2001:db8::/32), **lien-local** fe80::/10 (obligatoire sur chaque interface, portée du lien), **ULA** fc00::/7 (fd00::/8 en pratique), **multicast** ff00::/8 (ff02::1 tous les nœuds, ff02::2 tous les routeurs, ff02::5/6 OSPF, ff02::a EIGRP, ff02::1:ffXX:XXXX *solicited-node*), anycast. **Pas de broadcast.**
- Identifiant d'interface : EUI-64 (MAC + `ff:fe`, bit U/L inversé), aléatoire (vie privée), ou manuel.
- NDP (ICMPv6) remplace ARP : **NS/NA** (résolution, DAD), **RS/RA** (découverte des routeurs et préfixes), redirect. Un hôte apprend sa passerelle par le RA (adresse **lien-local** du routeur).
- Autoconfiguration : **SLAAC** (préfixe /64 du RA, drapeau A), **DHCPv6 sans état** (SLAAC + options via DHCPv6, drapeau **O**), **DHCPv6 avec état** (adresse par DHCPv6, drapeau **M**). Le RA porte aussi le DNS (RDNSS, RFC 8106).
- `ipv6 unicast-routing` active le routage **et** l'émission des RA. Sans lui, un routeur est un hôte.
- Délégation de préfixe (DHCPv6-PD) : le FAI délègue un /56 ou /48 au CPE, qui en dérive ses /64 (`ipv6 address PD-FAI ::1:0:0:0:1/64`).
- Transition : double pile (la norme), tunnels 6in4 (`tunnel mode ipv6ip`, protocole 41), NAT64 + DNS64 (clients IPv6 seuls vers Internet IPv4), 464XLAT.
- Routage : OSPFv3, EIGRPv6, MP-BGP ; routes statiques vers lien-local **avec** interface.
- Sécurité du premier saut : RA Guard, DHCPv6 Guard, ND inspection / Source Guard, IPv6 snooping (policies + attachement sur VLAN/port).

## Ordre de configuration

```
ipv6 unicast-routing
interface e0/0
 ipv6 address 2001:db8:10::1/64
 ipv6 address fe80::1 link-local               ! lisible, pratique en lab
 ipv6 nd other-config-flag                     ! DHCPv6 sans état (DNS)
 ! ipv6 nd managed-config-flag                 ! DHCPv6 avec état
 ! ipv6 nd prefix 2001:db8:10::/64 no-autoconfig   ! interdit SLAAC si M
 ipv6 dhcp server POOL-LAN                     ! ou ipv6 dhcp relay destination 2001:db8:99::10
ipv6 dhcp pool POOL-LAN
 dns-server 2001:db8:99::53
 domain-name netcorp.lab
 ! address prefix 2001:db8:10::/64              ! avec état
ipv6 route ::/0 e0/1 fe80::ff
ipv6 access-list ACL-ENTREE
 permit icmp any any nd-ns
 permit icmp any any nd-na
 permit tcp any host 2001:db8:10::10 eq 443
 deny ipv6 any any log
interface e0/1
 ipv6 traffic-filter ACL-ENTREE in
```

## Valeurs par défaut

| Paramètre | Défaut |
|---|---|
| Intervalle RA | 200 s (max), durée de vie routeur 1800 s ; `ipv6 nd ra interval`, `ipv6 nd ra lifetime 0` = ne pas être passerelle |
| Préfixe RA | tous les /64 configurés, drapeaux A=1 L=1 ; M=0, O=0 |
| Durées de vie préfixe | valide 30 j, préférée 7 j |
| DAD | 1 NS avant d'utiliser une adresse (`ipv6 nd dad attempts`) |
| Délai de cache ND | 4 h (STALE), joignabilité 30 s |
| MTU minimale | 1280 ; pas de fragmentation en route (PMTUD obligatoire, donc ICMPv6 *packet too big* à laisser passer) |

## Vérifier

| Commande | Bon signe |
|---|---|
| `show ipv6 interface brief` | adresse globale **et** lien-local, `up/up` ; `[TEN]` = tentative (DAD en cours ou doublon) |
| `show ipv6 interface e0/0` | groupes multicast joints (ff02::2 si routeur, solicited-node), drapeaux M/O, intervalle RA |
| `show ipv6 neighbors` | voisins `REACH`/`STALE` ; `INCMP` = pas de réponse NS |
| `show ipv6 route` | `C` et `L` par interface, `S ::/0` vers le lien-local du routeur amont, `O`/`D`/`B` |
| `show ipv6 routers` | RA reçus (sur un routeur qui a `ipv6 nd ra suppress`… non ; sur un hôte Linux : `rdisc6`) |
| `show ipv6 dhcp binding` / `show ipv6 dhcp pool` | baux, préfixes délégués |
| Côté hôte Linux | `ip -6 addr`, `ip -6 route`, `ping -6 ff02::1%eth0`, `rdisc6 eth0` |

## Dépanner en cinq questions

1. **Hôte sans adresse globale ?** `ipv6 unicast-routing` absent, préfixe pas /64, drapeau A à 0, RA Guard mal placé, RA bloqués par une ACL (ICMPv6 134).
2. **Adresse OK, pas de DNS ?** Drapeau O manquant (sans état) ou pas de RDNSS ; le pool DHCPv6 n'a pas de `dns-server`.
3. **Ping lien-local OK, global non ?** Route par défaut de l'hôte (vient du RA) ; routage non activé sur le routeur ; ACL sans exceptions ND.
4. **Adresse en `[DUP]`/`TEN` ?** Doublon (deux interfaces avec `fe80::1` sur le **même** lien, ou deux hôtes clonés).
5. **Gros paquets perdus, petits OK ?** PMTUD cassé : ICMPv6 type 2 filtré, ou tunnel avec MTU réduite non annoncée.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [1.05 · Adressage IPv4/IPv6 et routage statique](../../tome-1-ccna/1.05-adressage-statique/)
- [1.11 · Sécurité L2 : DHCP snooping, DAI et port-security](../../tome-1-ccna/1.11-securite-l2/)
- [1.12 · IPv6 : EUI-64, SLAAC, DHCPv6 et OSPFv3](../../tome-1-ccna/1.12-ipv6/)
- [NC.02 · NetCorp 02 : la croissance](../../fil-rouge-netcorp/netcorp-02-la-croissance/)
- [NC.03 · NetCorp 03 : le siège de Paris](../../fil-rouge-netcorp/netcorp-03-le-siege/)
- [NC.04 · NetCorp 04 : deux opérateurs](../../fil-rouge-netcorp/netcorp-04-deux-operateurs/)
- [2.08 · OSPFv3 avec familles d'adresses (IPv4 et IPv6)](../../tome-2-ccnp/2.08-ospfv3-af/)
- [2.16 · BGP : double raccordement Internet en double pile](../../tome-2-ccnp/2.16-bgp-double-raccordement/)
- [2.17 · BGP : réflecteurs de routes et MP-BGP IPv6](../../tome-2-ccnp/2.17-bgp-rr-ipv6/)
- [2.18 · NAT avancée : NAT dans les VRF et NAT64](../../tome-2-ccnp/2.18-nat-avancee/)
- [2.19 · IPv6 avancé : délégation de préfixe, options DHCPv6 et tunnel 6in4](../../tome-2-ccnp/2.19-ipv6-avance/)
- [2.29 · Protéger l'infrastructure : ACL avancées, uRPF et CoPP](../../tome-2-ccnp/2.29-acl-urpf-copp/)
- [2.30 · IPv6 First Hop Security : RA Guard, DHCPv6 Guard et Source Guard](../../tome-2-ccnp/2.30-ipv6-fhs/)
- [2.34 · Sans-fil avancé : WPA3, itinérance entre contrôleurs, ancre invités et FlexConnect](../../tome-2-ccnp/2.34-sans-fil-9800/)
- [4.06 · IPv6 de bout en bout : délégation de préfixe, SLAAC et DHCPv6, sécurité du premier saut, OSPFv3 et tunnel 6in4](../../tome-4-objectif-ccie/4.06-ipv6-bout-en-bout/)
- [4.10 · Sécurité de l'infrastructure en profondeur : couche 2, plan de gestion, CoPP, iACL et uRPF](../../tome-4-objectif-ccie/4.10-securite-infrastructure/)
- [4.22 · Multicast : IGMP snooping et querier, filtres, PIM bidirectionnel, chemins multiples et PIMv6](../../tome-4-objectif-ccie/4.22-multicast-l2-bidir-ipv6/)
<!-- labgen:fiche-labs:end -->
