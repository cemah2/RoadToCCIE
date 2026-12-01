# Fiche · Catalyst SD-WAN

> Retour à [l'index des fiches](README.md).

## L'essentiel

- Quatre plans : **gestion** (SD-WAN Manager, ex-vManage : interface, modèles, politiques, supervision), **orchestration** (**Validator**, ex-vBond : premier contact, NAT traversal, authentification, distribue les adresses des contrôleurs ; doit avoir une IP publique ou un NAT 1:1), **contrôle** (**Controller**, ex-vSmart : **OMP**, politiques centralisées, calcule et distribue routes/TLOC/clés IPsec), **données** (WAN Edge : Catalyst 8000V/8300, ISR ; tunnels IPsec entre eux).
- Identité : **system-ip** (identifiant, pas routé), **site-id** (même site = pas de tunnel entre eux), **organization-name**, certificats (**tout** repose dessus : autorité d'entreprise ou Cisco PKI ; horloge juste).
- **TLOC** = (system-ip, couleur, encapsulation) : une interface de transport. Couleurs **publiques** (biz-internet, public-internet, lte…) ou **privées** (mpls, private1…) ; `restrict` (tunnels seulement vers la même couleur), `carrier`, `max-control-connections`.
- **OMP** : routes (préfixes des VPN de service avec TLOC comme prochain saut), TLOC routes, service routes (pare-feu, etc.) ; attributs : préférence, origine, site-id ; `send-path-limit`, redistribution OSPF/BGP/EIGRP ↔ OMP par VPN.
- **VPN** (= VRF) : **VPN 0** transport (interfaces WAN, tunnels, contrôle), **VPN 512** gestion OOB, **VPN 1…** service (LAN). DIA = NAT en VPN 0 + route par défaut du VPN de service vers VPN 0.
- **BFD** entre WAN Edges mesure perte/latence/gigue par tunnel → **AAR** (routage applicatif : SLA classes) ; couleurs et préférences de TLOC ; `app-route policy`.
- Politiques **centralisées** (sur le Controller : contrôle = topologie/filtrage des routes OMP et TLOC ; données = chemin, NAT, QoS, service chaining ; app-route) et **localisées** (sur l'Edge : QoS, ACL, route policy). Une politique centralisée doit être **activée** et liste des sites.
- Configuration : modèles d'équipement (**device templates** + feature templates) ou **groupes de configuration** (nouvelle approche par fonctionnalités, variables par équipement), mode CLI possible ; onboarding par PnP/ZTP ou *bootstrap* (`cloud-init`).
- Sécurité embarquée : pare-feu à zones, IPS, filtrage URL, AMP, SIG (Umbrella/Zscaler) ; segmentation par VPN et SGT.
- Observabilité : `show sdwan control connections`, `show sdwan bfd sessions`, `show sdwan omp routes`, `show sdwan omp tlocs`, `show sdwan app-route stats`, `show sdwan policy from-vsmart` ; côté Manager : Monitor → Devices/Tunnels, Troubleshooting → Simulate Flows.

## Séquence de mise en service d'un WAN Edge

1. Horloge/NTP, certificats (racine d'entreprise installée, `request platform software sdwan root-cert-chain install`), `system` : `system-ip`, `site-id`, `organization-name`, `vbond`.
2. VPN 0 : interface transport avec `tunnel-interface`, `color`, `encapsulation ipsec`, `allow-service` (ssh, netconf, ntp…), route par défaut vers l'opérateur.
3. Vérifier `show sdwan control connections` : Validator puis Manager puis Controller(s) en `up`. Erreurs : `CRTVERFL` (certificat), `DCONFAIL` (DTLS : NAT/UDP 12346+ bloqué), `BIDNTVRFD`/`SERNTPRES` (équipement non autorisé/non valide dans Manager), `NOZTPEN`.
4. VPN de service : interfaces LAN, routage (OSPF/BGP) et `advertise` dans OMP.
5. `show sdwan bfd sessions` vers les autres sites : `up` par couleur ; `show sdwan omp routes` : préfixes distants `C,I,R` (chosen, installed, resolved).
6. Politiques : centralisée (app-route, données) puis localisée (QoS) ; tester avec *Simulate Flows*.

## Vérifier

| Commande | Bon signe |
|---|---|
| `show sdwan control connections` | une ligne `up` par contrôleur et par couleur ; `show sdwan control connection-history` pour les échecs |
| `show sdwan certificate installed` / `show sdwan certificate root-ca-cert` / `show clock` | certificats valides, dates cohérentes |
| `show sdwan bfd sessions [summary]` | sessions `up` vers chaque site/couleur ; perte/latence raisonnables |
| `show sdwan omp peers` | Controller(s) `up`, routes reçues/envoyées |
| `show sdwan omp routes [vpn 1]` / `show sdwan omp tlocs` | statut `C,I,R` ; TLOC des autres sites `C,I,R` |
| `show ip route vrf 1` | routes `m` (OMP) vers les sites distants |
| `show sdwan policy from-vsmart` / `show sdwan policy data-policy-filter` | politique reçue, compteurs par séquence |
| `show sdwan app-route stats` / `show sdwan app-route sla-class` | mesures par tunnel vs SLA |
| `show sdwan ip nat filter` / `show ip nat translations` | DIA actif |

## Dépanner en cinq questions

1. **Aucune connexion de contrôle ?** Horloge, certificat/racine, `organization-name` exact, UDP 12346–12446 (DTLS) bloqués, Validator injoignable, équipement absent de la liste autorisée du Manager.
2. **Contrôle OK, BFD `down` ?** Couleurs incompatibles (privée derrière NAT), `restrict`, pare-feu entre sites (UDP 12346+/4500), MTU, politique de contrôle qui filtre les TLOC.
3. **Routes OMP reçues mais `I` absent ?** TLOC non résolu (pas de BFD), préférence, VPN non configurée localement, route locale meilleure.
4. **Pas d'Internet local (DIA) ?** NAT non activé sur le transport, route par défaut `vpn 0` manquante en VPN de service, politique de données qui force le trafic vers le hub.
5. **Application pas sur le bon transport ?** Classe SLA non respectée par aucun tunnel (repli), politique app-route non activée/non appliquée au site, DPI qui ne reconnaît pas l'application.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [2.35 · Architectures : conception, SD-Access, SD-WAN et raccordement au cloud](../../tome-2-ccnp/2.35-architectures-cloud/)
- [3.04 · FortiGate : SD-WAN à deux opérateurs et profils de sécurité](../../tome-3-ccie/3.04-fortigate-sdwan-profils/)
- [3.11 · SD-WAN Cisco : contrôleurs, autorité de certification et plan de contrôle](../../tome-3-ccie/3.11-sdwan-controleurs/)
- [3.12 · SD-WAN Cisco : raccordement des WAN Edges (Catalyst 8000V)](../../tome-3-ccie/3.12-sdwan-wan-edges/)
- [3.13 · SD-WAN Cisco : politiques centralisées (contrôle, données, routage applicatif)](../../tome-3-ccie/3.13-sdwan-politiques/)
- [3.14 · SD-WAN Cisco : groupes de configuration, accès Internet local et QoS](../../tome-3-ccie/3.14-sdwan-config-groups-dia-qos/)
- [4.14 · Conception SD-WAN : de DMVPN à Catalyst SD-WAN chez Helios](../../tome-4-objectif-ccie/4.14-conception-sdwan/)
<!-- labgen:fiche-labs:end -->
