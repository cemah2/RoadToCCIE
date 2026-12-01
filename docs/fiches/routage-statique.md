# Fiche · Adressage, sous-réseaux et routage statique

> Retour à [l'index des fiches](README.md).

## L'essentiel

- Masque → nombre d'hôtes : 2^(32−préfixe) − 2. /30 = 2 hôtes, /29 = 6, /28 = 14, /27 = 30, /26 = 62, /25 = 126, /24 = 254. Liens point à point : /30 (ou /31 entre routeurs, RFC 3021).
- VLSM : découpe du plus grand besoin au plus petit, en gardant des blocs alignés pour pouvoir **résumer** (un résumé /22 couvre quatre /24 alignés sur un multiple de 4).
- Table de routage : correspondance la plus **longue** gagne, puis la distance administrative, puis la métrique. `S` statique (AD 1), `S*` par défaut, `C` connectée, `L` locale (/32).
- Trois formes : `ip route P M <next-hop>` (recommandée sur Ethernet), `ip route P M <interface>` (seulement point à point), `ip route P M <interface> <next-hop>` (la plus robuste : pas de récursion, et la route disparaît si l'interface tombe).
- Route **flottante** : même préfixe avec AD plus grande (`ip route … 10`) : secours quand la principale sort de la table. Ne détecte pas une panne « lien up mais mort » → associer un `track`.
- Route par défaut `0.0.0.0/0` ; `ip default-gateway` ne sert qu'à un switch **sans** `ip routing`.
- IPv6 : `ipv6 route 2001:db8:2::/64 2001:db8:12::2` ; vers un lien-local : `ipv6 route ::/0 e0/0 fe80::1` (interface obligatoire). `ipv6 unicast-routing` d'abord.
- Routage asymétrique : aller par un chemin, retour par un autre ; légal, mais casse les pare-feu à états et uRPF strict.

## Commandes

```
ip route 10.2.0.0 255.255.0.0 e0/0 10.1.1.2
ip route 0.0.0.0 0.0.0.0 100.64.1.1
ip route 0.0.0.0 0.0.0.0 100.64.2.1 10            ! flottante
ip route 192.0.2.0 255.255.255.0 Null0            ! trou noir / préfixe résumé pour BGP
ipv6 unicast-routing
ipv6 route ::/0 e0/0 fe80::1
ipv6 route 2001:db8:ffff::/48 Null0
```

## Vérifier

| Commande | Bon signe |
|---|---|
| `show ip route` / `show ipv6 route` | la route attendue, avec la bonne AD/métrique `[1/0]`, par le bon prochain saut |
| `show ip route 10.2.5.7` | quelle entrée sert **réellement** cette destination (plus longue correspondance) |
| `show ip cef 10.2.5.7` | le saut suivant résolu et l'interface de sortie (après récursion) |
| `ping` puis `traceroute` **dans les deux sens** | la panne est souvent sur le retour |
| `show ip interface brief` | interfaces `up/up` : une route statique vers une interface down disparaît |
| `show ip arp` | le prochain saut est résolu en MAC (sinon : mauvais sous-réseau ou voisin down) |

## Dépanner en cinq questions

1. **Destination injoignable, route présente ?** Chemin de **retour** : la destination a-t-elle une route vers la source ? `traceroute` depuis l'autre bout.
2. **Route absente de la table ?** Prochain saut non résolu (pas de route vers lui), interface de sortie down, faute de masque.
3. **Route flottante qui ne bascule pas ?** La principale est encore dans la table (lien up). → IP SLA + track.
4. **Ping passerelle OK, au-delà non ?** Route par défaut manquante sur l'hôte ou le routeur ; NAT si vers Internet.
5. **Routage vers une interface Ethernet lent / ARP en masse ?** Route vers interface sans prochain saut : proxy ARP nécessaire sur le voisin ; précise le prochain saut.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [1.02 · Routage inter-VLAN : router-on-a-stick puis switch L3](../../tome-1-ccna/1.02-inter-vlan/)
- [1.05 · Adressage IPv4/IPv6 et routage statique](../../tome-1-ccna/1.05-adressage-statique/)
- [1.25 · Réflexes de dépannage : dix mini-pannes en cinq minutes](../../tome-1-ccna/1.25-reflexes-depannage/)
- [2.11 · Deux opérateurs : IP SLA, routes suivies, NAT par route map et PBR](../../tome-2-ccnp/2.11-pbr-ipsla/)
- [2.12 · VRF-Lite : tables de routage séparées et fuite de routes](../../tome-2-ccnp/2.12-vrf-lite/)
- [2.18 · NAT avancée : NAT dans les VRF et NAT64](../../tome-2-ccnp/2.18-nat-avancee/)
- [M.01 · Documenter un réseau : schémas, plans d'adressage, NetBox](../../parcours-metier/m01-documenter-un-reseau/)
- [3.01 · ASAv : interfaces, niveaux de sécurité, NAT et politiques](../../tome-3-ccie/3.01-asav-nat-politiques/)
- [3.03 · FortiGate : politiques, NAT, publication et VPN IPsec vers IOS-XE](../../tome-3-ccie/3.03-fortigate-politiques-vpn/)
- [3.04 · FortiGate : SD-WAN à deux opérateurs et profils de sécurité](../../tome-3-ccie/3.04-fortigate-sdwan-profils/)
<!-- labgen:fiche-labs:end -->
