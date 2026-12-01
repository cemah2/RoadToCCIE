# Fiche · Pare-feu : ASA, FortiGate, interopérabilité

> Retour à [l'index des fiches](README.md).

## L'essentiel

- Un pare-feu à états suit les **sessions** : la réponse d'un flux autorisé passe sans règle ; tout le reste est évalué par les politiques, dans l'**ordre**, première correspondance, refus implicite en fin.
- **ASA** : interfaces nommées avec **niveau de sécurité** (0–100) ; haut → bas permis par défaut, bas → haut interdit ; une ACL appliquée (`access-group … in interface`) remplace cette logique sur l'interface. `same-security-traffic permit inter-interface`/`intra-interface`. Objets (`object network`, `object-group`), **NAT 8.3+** : NAT manuel (section 1), NAT d'objet (section 2, auto), NAT manuel après (section 3) ; `nat (inside,outside) dynamic interface`, `static`, *twice NAT*, identité NAT pour le VPN (`no-proxy-arp route-lookup`). Inspection par défaut (`policy-map global_policy`, `inspect icmp` à ajouter). **packet-tracer** est l'outil de dépannage numéro un. HA : *failover* actif/veille (liens failover + stateful, `monitor-interface`), contextes, clustering. VPN : IKEv2 site à site (`crypto map` ou VTI, `tunnel-group`, `group-policy`), accès distant (AnyConnect/Secure Client).
- **FortiGate** : interfaces/zones, **politiques** (source/destination interface + adresses + services + action + NAT + profils de sécurité : antivirus, filtrage web, IPS, contrôle applicatif, SSL inspection), **VIP** pour la publication (DNAT), *IP pools* pour le SNAT, **SD-WAN** (membres, règles par SLA/performance), routage (statique, OSPF, BGP), VPN IPsec (assistant ou personnalisé, phases 1/2, sélecteurs), VDOM, HA (FGCP). CLI : `config firewall policy`, `diagnose sniffer packet any 'host 10.1.1.1' 4`, `diagnose debug flow`, `get router info routing-table all`, `diagnose vpn tunnel list`, `get vpn ipsec tunnel summary`.
- **VyOS** : routeur libre (FRR) : `set protocols bgp …`, `set vpn ipsec …`, `commit`/`save` ; utile pour un pair tiers.
- **Interopérabilité IPsec** : aligner **exactement** IKE version, chiffrement/intégrité/PRF/DH, durées de vie (tolérées mais à harmoniser), PFS, mode (tunnel), et surtout **sélecteurs de trafic** : un sélecteur `0.0.0.0/0` (VTI/route-based côté Fortinet par défaut) face à une ACL précise côté Cisco échoue en phase 2 → passer Cisco en VTI ou définir les sélecteurs côté Fortinet. NAT-T si NAT. Identités (IP vs FQDN).
- **Interopérabilité BGP** : AS, `ebgp-multihop` si loopbacks, `next-hop-self`, politiques de filtrage obligatoires sur certaines plateformes (XR, FRR `bgp ebgp-requires-policy`), capacités (4-byte AS, add-path), timers.
- Bonnes pratiques communes : nommer et commenter les règles, règle de refus explicite journalisée en fin, règles spécifiques en haut, revue périodique (compteurs à zéro = règle morte), journalisation vers un SIEM, gestion hors bande, sauvegarde avant changement, **ne jamais** ouvrir `any any` « pour tester ».

## Modèles

```
! ASA : publication web + sortie Internet
object network SRV-WEB
 host 10.10.30.10
 nat (inside,outside) static 203.0.113.10 service tcp 443 443
object network LAN
 subnet 10.10.0.0 255.255.0.0
 nat (inside,outside) dynamic interface
access-list ACL-OUTSIDE extended permit tcp any object SRV-WEB eq 443
access-group ACL-OUTSIDE in interface outside
policy-map global_policy
 class inspection_default
  inspect icmp
packet-tracer input outside tcp 198.51.100.5 1234 203.0.113.10 443
```

```
# FortiGate : politique LAN → WAN avec NAT
config firewall policy
    edit 10
        set name "LAN-vers-Internet"
        set srcintf "port2"
        set dstintf "port1"
        set srcaddr "LAN"
        set dstaddr "all"
        set service "HTTP" "HTTPS" "DNS"
        set action accept
        set schedule "always"
        set nat enable
        set logtraffic all
    next
end
```

## Vérifier

| Commande | Bon signe |
|---|---|
| ASA `show conn [detail]`, `show xlate`, `show nat detail` | sessions et traductions attendues ; compteurs `translate_hits`/`untranslate_hits` |
| ASA `packet-tracer …` | `Action: allow`, chaque phase (ROUTE-LOOKUP, ACCESS-LIST, NAT) verte |
| ASA `show access-list ACL-OUTSIDE` | `hitcnt` sur la bonne ligne |
| ASA `show failover [state]` | `Active`/`Standby Ready`, interfaces `Normal (Monitored)` |
| ASA `show crypto ikev2 sa`, `show crypto ipsec sa`, `show vpn-sessiondb l2l` | tunnel `READY`, compteurs |
| FortiGate `diagnose debug flow filter addr X` + `diagnose debug flow trace start 10` | `allowed by policy-10` ; sinon `denied by forward policy check` |
| FortiGate `get vpn ipsec tunnel summary`, `diagnose vpn ike gateway list` | `up`, SA établies ; `diagnose debug application ike -1` pour la négociation |
| FortiGate `diagnose sys sdwan member`, `… health-check` | membres `alive`, mesures |
| VyOS `show vpn ipsec sa`, `show bgp summary` | SA `up`, voisins établis |

## Dépanner en cinq questions

1. **Flux bloqué sans raison visible ?** Ordre des politiques (règle plus large au-dessus qui `deny`), interface source/destination, objet d'adresse faux, zone, `packet-tracer`/`debug flow` tranchent.
2. **Sortie OK, publication KO ?** NAT statique/VIP absent ou port déjà utilisé par le pare-feu ; ACL/politique vers l'adresse **réelle** (ASA 8.3+) ou la VIP (Fortinet) selon la plateforme ; route de retour.
3. **Ping bloqué mais TCP OK ?** Inspection ICMP non activée (ASA), service ICMP absent de la politique (Fortinet).
4. **VPN monte puis seule une direction passe ?** Sélecteurs/ACL non miroir, NAT non exempté (identité NAT / `nat` désactivé sur la politique VPN), routes vers les réseaux distants manquantes (route-based).
5. **Failover/HA qui bascule sans cesse ?** Interface surveillée instable, liens failover/heartbeat partagés avec le trafic, versions différentes.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [NC.05 · NetCorp 05 : les agences](../../fil-rouge-netcorp/netcorp-05-les-agences/)
- [2.33 · Segmentation : VRF-Lite, routeur de fusion et pare-feu à zones](../../tome-2-ccnp/2.33-segmentation/)
- [3.01 · ASAv : interfaces, niveaux de sécurité, NAT et politiques](../../tome-3-ccie/3.01-asav-nat-politiques/)
- [3.02 · ASAv : VPN site à site IKEv2 et haute disponibilité (failover)](../../tome-3-ccie/3.02-asav-vpn-ha/)
- [3.03 · FortiGate : politiques, NAT, publication et VPN IPsec vers IOS-XE](../../tome-3-ccie/3.03-fortigate-politiques-vpn/)
- [3.04 · FortiGate : SD-WAN à deux opérateurs et profils de sécurité](../../tome-3-ccie/3.04-fortigate-sdwan-profils/)
- [3.05 · Interopérabilité : IPsec et BGP entre Cisco, FortiGate et VyOS](../../tome-3-ccie/3.05-interop-ipsec-bgp/)
<!-- labgen:fiche-labs:end -->
