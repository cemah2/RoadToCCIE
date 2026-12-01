# Fiche · IPsec, IKEv1/IKEv2, VTI et FlexVPN

> Retour à [l'index des fiches](README.md).

## L'essentiel

- Deux phases : **IKE** (phase 1 : authentification des pairs, canal de contrôle chiffré ; IKEv1 *main/aggressive*, IKEv2 `IKE_SA_INIT` + `IKE_AUTH`) puis **IPsec** (phase 2 / *child SA* : les SA de données, ESP en mode tunnel ou transport). UDP 500, UDP 4500 (NAT-T), protocole ESP 50 (AH 51, rare).
- Chaque SA IPsec est **unidirectionnelle** : deux par tunnel (`inbound`/`outbound`) ; renouvelées avant expiration (3600 s / 4 608 000 ko par défaut).
- Algorithmes recommandés : AES-GCM-256 (ou AES-CBC-256 + SHA-256), groupe DH 19/20/21 (ECDH) ou 14 minimum, PRF SHA-256/384 ; PFS en phase 2. Bannir DES/3DES, MD5, SHA-1, groupe 1/2/5.
- Trois façons de dire quel trafic chiffrer : **crypto map** (ACL « intéressante », historique, miroir obligatoire), **VTI** (interface tunnel + `tunnel protection`, c'est le **routage** qui décide, IGP possible), **GRE sur IPsec** (comme VTI + multicast/non-IP, 24 octets de plus). **DMVPN** = mGRE + NHRP + IPsec ; **FlexVPN** = IKEv2 + VTI (statiques ou dynamiques, *virtual-template*) + autorisation AAA.
- IKEv2 : `proposal` (chiffrement/intégrité/DH) → `policy` → `keyring` (PSK par pair) → `profile` (identités, méthodes d'authentification, keyring) ; puis `crypto ipsec transform-set` → `crypto ipsec profile` → interface tunnel.
- NAT : exclure le trafic VPN du NAT ; NAT-T détecté automatiquement (encapsulation UDP 4500).
- MTU/MSS : `ip mtu 1400` + `ip tcp adjust-mss 1360` sur le tunnel ; `crypto ipsec df-bit clear` en dernier recours.
- Identités : adresse, FQDN, certificat ; en IKEv2, `match identity remote address` / `fqdn` doit correspondre à ce que le pair **envoie** (`identity local`).
- Haute disponibilité : deux tunnels + routage dynamique, ou IKEv2 avec redondance de pairs, ou *crypto map* avec plusieurs pairs ; DPD (`crypto ikev2 dpd 10 3 on-demand`) pour détecter un pair mort.

## Modèle IKEv2 + VTI

```
crypto ikev2 proposal PROP-AES256
 encryption aes-gcm-256
 prf sha384
 group 19
crypto ikev2 policy POL-DEFAUT
 proposal PROP-AES256
crypto ikev2 keyring KR-SITES
 peer SITE-B
  address 203.0.113.2
  pre-shared-key <secret>
crypto ikev2 profile PROF-SITES
 match identity remote address 203.0.113.2 255.255.255.255
 identity local address 203.0.113.1
 authentication remote pre-share
 authentication local pre-share
 keyring local KR-SITES
 dpd 10 3 on-demand
crypto ipsec transform-set TS-GCM esp-gcm 256
 mode tunnel
crypto ipsec profile IPSEC-SITES
 set transform-set TS-GCM
 set ikev2-profile PROF-SITES
 set pfs group19
interface Tunnel0
 ip address 10.255.1.1 255.255.255.252
 ip mtu 1400
 ip tcp adjust-mss 1360
 tunnel source e0/0
 tunnel destination 203.0.113.2
 tunnel mode ipsec ipv4
 tunnel protection ipsec profile IPSEC-SITES
router ospf 1
 network 10.255.1.0 0.0.0.3 area 0
```

Crypto map (IKEv1) : `crypto isakmp policy` → `crypto isakmp key … address` → `crypto ipsec transform-set` → `crypto map CM 10 ipsec-isakmp` (`set peer`, `set transform-set`, `match address ACL`) → `crypto map CM` sur l'interface WAN → `deny` du trafic VPN dans l'ACL de NAT.

## Vérifier

| Commande | Bon signe |
|---|---|
| `show crypto ikev2 sa [detailed]` | état `READY`, identités, algorithmes négociés ; `show crypto isakmp sa` : `QM_IDLE` (IKEv1) |
| `show crypto ipsec sa` | `#pkts encaps` **et** `#pkts decaps` qui montent des deux côtés ; `local/remote ident` = sélecteurs attendus |
| `show crypto session [detail]` | `Session status: UP-ACTIVE`, nombre de SA, uptime |
| `show interface Tunnel0` | `up/up` (VTI : up seulement quand IPsec est établi) ; MTU 1400 |
| `show ip route` | routes via Tunnel0 ; **la route vers le pair passe par le WAN**, pas par le tunnel |
| `debug crypto ikev2` (lab) / `debug crypto ipsec` | motif d'échec : `AUTH_FAIL`, `NO_PROPOSAL_CHOSEN`, `TS_UNACCEPTABLE` |
| `show crypto ikev2 stats` / `show crypto ipsec sa | include pkts` | compteurs d'erreurs, `#send errors`, `#recv errors` |

## Dépanner en cinq questions

1. **Rien ne se négocie ?** UDP 500/4500 bloqués, pas de route vers le pair, trafic intéressant jamais émis (crypto map), `tunnel source` non routable.
2. **Phase 1 échoue ?** `NO_PROPOSAL_CHOSEN` : algorithmes/DH différents ; `AUTH_FAIL` : PSK ou identité (adresse derrière NAT ≠ identité attendue) ; horloge pour les certificats.
3. **Phase 1 OK, phase 2 non ?** `TS_UNACCEPTABLE` / *proxy identities not supported* : ACL non miroir, transform-set, PFS d'un seul côté, mode tunnel/transport.
4. **Tunnel UP, encaps montent, decaps à zéro ?** Le retour n'arrive pas : NAT côté distant, routage distant, ACL entrante sur le WAN qui bloque ESP/UDP 4500.
5. **Petits paquets passent, gros non / sessions figées ?** MTU : `ip mtu 1400`, `adjust-mss`, PMTUD cassé par un pare-feu qui jette ICMP.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [1.14 · VPN IPsec site à site : crypto map et VTI](../../tome-1-ccna/1.14-vpn-ipsec/)
- [NC.05 · NetCorp 05 : les agences](../../fil-rouge-netcorp/netcorp-05-les-agences/)
- [2.08 · OSPFv3 avec familles d'adresses (IPv4 et IPv6)](../../tome-2-ccnp/2.08-ospfv3-af/)
- [2.21 · DMVPN : phases 1, 2 et 3, protégé par IPsec](../../tome-2-ccnp/2.21-dmvpn/)
- [2.22 · IPsec avancé : VTI, IKEv2 et FlexVPN](../../tome-2-ccnp/2.22-ipsec-flexvpn/)
- [2.23 · Dépannage des VPN : DMVPN, NHRP, IKEv2 et IPsec](../../tome-2-ccnp/2.23-depannage-vpn/)
- [2.35 · Architectures : conception, SD-Access, SD-WAN et raccordement au cloud](../../tome-2-ccnp/2.35-architectures-cloud/)
- [3.02 · ASAv : VPN site à site IKEv2 et haute disponibilité (failover)](../../tome-3-ccie/3.02-asav-vpn-ha/)
- [3.03 · FortiGate : politiques, NAT, publication et VPN IPsec vers IOS-XE](../../tome-3-ccie/3.03-fortigate-politiques-vpn/)
- [3.05 · Interopérabilité : IPsec et BGP entre Cisco, FortiGate et VyOS](../../tome-3-ccie/3.05-interop-ipsec-bgp/)
- [3.11 · SD-WAN Cisco : contrôleurs, autorité de certification et plan de contrôle](../../tome-3-ccie/3.11-sdwan-controleurs/)
- [3.12 · SD-WAN Cisco : raccordement des WAN Edges (Catalyst 8000V)](../../tome-3-ccie/3.12-sdwan-wan-edges/)
- [3.13 · SD-WAN Cisco : politiques centralisées (contrôle, données, routage applicatif)](../../tome-3-ccie/3.13-sdwan-politiques/)
- [3.14 · SD-WAN Cisco : groupes de configuration, accès Internet local et QoS](../../tome-3-ccie/3.14-sdwan-config-groups-dia-qos/)
- [3.16 · MPLS L3VPN : TransitNet ouvre ses services](../../tome-3-ccie/3.16-mpls-l3vpn/)
- [4.08 · DMVPN double hub et front-door VRF : IKEv2, BGP dynamique et raccourcis de phase 3](../../tome-4-objectif-ccie/4.08-dmvpn-double-hub-fvrf/)
- [4.11 · Atelier de conception : du besoin à l'architecture (Helios)](../../tome-4-objectif-ccie/4.11-atelier-conception/)
- [4.14 · Conception SD-WAN : de DMVPN à Catalyst SD-WAN chez Helios](../../tome-4-objectif-ccie/4.14-conception-sdwan/)
<!-- labgen:fiche-labs:end -->
