# Fiche · VLAN, trunks, VTP et routage inter-VLAN

> Retour à [l'index des fiches](README.md).

## L'essentiel

- Un VLAN = un domaine de diffusion = un sous-réseau IP. Plage normale 1–1005, étendue 1006–4094 (VTPv3 ou mode transparent pour les étendus en VTPv1/2).
- Trunk 802.1Q : étiquette de 4 octets (dont 12 bits de VLAN, 3 bits de CoS) ; le **VLAN natif** circule sans étiquette (défaut 1) ; `vlan dot1q tag native` pour l'étiqueter.
- DTP négocie le trunk : `dynamic auto` (défaut sur beaucoup de plateformes) + `dynamic auto` = **access**. En production : `switchport mode trunk` + `switchport nonegotiate`, et `switchport mode access` sur les ports utilisateurs.
- VTP propage la base de VLAN : serveur / client / transparent / off ; le numéro de révision le plus élevé gagne (danger). VTPv3 : serveur primaire explicite, VLAN étendus, MST, mots de passe cachés.
- Inter-VLAN : *router-on-a-stick* (sous-interfaces `encapsulation dot1Q`) ou **SVI** sur switch L3 (`ip routing` + `interface vlan X`) ; ports routés (`no switchport`) entre switches L3.
- Une SVI est *up* si : le VLAN existe, au moins un port actif (ou trunk l'autorisant) est dans ce VLAN, et la SVI n'est pas `shutdown`.
- CDP (Cisco, 60 s) et LLDP (standard, 30 s, `lldp run`) : première commande de cartographie et de détection d'incohérence de VLAN natif.
- Voice VLAN : `switchport voice vlan 20` sur un port **access** ; le téléphone étiquette, le PC derrière ne l'est pas.

## Ordre de configuration

```
vlan 10
 name UTILISATEURS
vlan 99
 name NATIF
interface range e0/0 - 1
 switchport trunk encapsulation dot1q      ! plateformes qui supportent encore ISL
 switchport mode trunk
 switchport nonegotiate
 switchport trunk native vlan 99
 switchport trunk allowed vlan 10,20,99
interface e0/2
 switchport mode access
 switchport access vlan 10
 switchport voice vlan 20
 spanning-tree portfast
! switch L3
ip routing
interface vlan 10
 ip address 10.10.10.1 255.255.255.0
 no shutdown
! router-on-a-stick
interface e0/0.10
 encapsulation dot1Q 10
 ip address 10.10.10.1 255.255.255.0
interface e0/0.99
 encapsulation dot1Q 99 native
```

## Vérifier

| Commande | Bon signe |
|---|---|
| `show vlan brief` | les VLAN existent, les ports access sont dans le bon ; **les trunks n'y apparaissent pas** |
| `show interfaces trunk` | mode `on`, encapsulation `802.1q`, natif identique, VLAN autorisés **et** actifs **et** non élagués cohérents |
| `show interfaces e0/0 switchport` | mode opérationnel, natif, voice VLAN, DTP |
| `show cdp neighbors detail` / `show lldp neighbors` | voisin attendu sur le bon port ; pas de `NATIVE_VLAN_MISMATCH` dans `show logging` |
| `show vtp status` | mode, domaine, révision, nombre de VLAN cohérents entre switches |
| `show ip interface brief` (L3) | SVI `up/up` ; `show ip route` connectée pour chaque VLAN |

## Dépanner en cinq questions

1. **Deux hôtes du même VLAN ne se voient pas ?** Même VLAN sur les deux ports (`show vlan brief`), VLAN autorisé et actif sur **tous** les trunks du chemin, pas d'élagage VTP, STP non bloquant (`show spanning-tree vlan 10`).
2. **Trunk qui ne monte pas ?** DTP (`auto`/`auto`), encapsulation, un côté en `access`. Force `mode trunk` des deux côtés.
3. **SVI down ?** VLAN absent de la base, aucun port actif, `shutdown`. Et sans `ip routing`, pas de routage entre SVI.
4. **Ping passerelle OK, pas le reste ?** Routage (route par défaut du switch L3, `ip default-gateway` ne sert que si `ip routing` est désactivé).
5. **Base de VLAN disparue ?** Un switch VTP serveur/client avec révision supérieure a écrasé le domaine : regarde `show vtp status` et les journaux ; recrée les VLAN sur le serveur.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [1.01 · VLAN, trunks 802.1Q et CDP/LLDP](../../tome-1-ccna/1.01-vlans-trunks/)
- [1.02 · Routage inter-VLAN : router-on-a-stick puis switch L3](../../tome-1-ccna/1.02-inter-vlan/)
- [1.13 · Redondance de passerelle : HSRP et VRRP](../../tome-1-ccna/1.13-hsrp-vrrp/)
- [1.17 · Ports d'extrémité et téléphonie IP](../../tome-1-ccna/1.17-ports-telephonie/)
- [1.22 · Dépannage des interfaces et de la couche 2](../../tome-1-ccna/1.22-depannage-l2/)
- [1.25 · Réflexes de dépannage : dix mini-pannes en cinq minutes](../../tome-1-ccna/1.25-reflexes-depannage/)
- [NC.01 · NetCorp 01 : le premier bureau de Lyon](../../fil-rouge-netcorp/netcorp-01-premier-bureau/)
- [NC.02 · NetCorp 02 : la croissance](../../fil-rouge-netcorp/netcorp-02-la-croissance/)
- [NC.03 · NetCorp 03 : le siège de Paris](../../fil-rouge-netcorp/netcorp-03-le-siege/)
- [NC.04 · NetCorp 04 : deux opérateurs](../../fil-rouge-netcorp/netcorp-04-deux-operateurs/)
- [NC.05 · NetCorp 05 : les agences](../../fil-rouge-netcorp/netcorp-05-les-agences/)
- [NC.06 · NetCorp 06 : la sécurisation](../../fil-rouge-netcorp/netcorp-06-la-securisation/)
- [NC.07 · NetCorp 07 : le rachat](../../fil-rouge-netcorp/netcorp-07-le-rachat/)
- [NC.08 · NetCorp 08 : le datacenter](../../fil-rouge-netcorp/netcorp-08-le-datacenter/)
- [NC.09 · NetCorp 09 : le WAN opérateur](../../fil-rouge-netcorp/netcorp-09-le-wan-operateur/)
- [2.01 · Trunks et VTP : DTP, VTPv3 et VLAN étendus](../../tome-2-ccnp/2.01-trunks-vtp/)
- [2.12 · VRF-Lite : tables de routage séparées et fuite de routes](../../tome-2-ccnp/2.12-vrf-lite/)
- [2.32 · Contrôle d'accès au réseau : 802.1X, MAB et VLAN dynamiques avec ISE](../../tome-2-ccnp/2.32-dot1x-mab-ise/)
- [2.33 · Segmentation : VRF-Lite, routeur de fusion et pare-feu à zones](../../tome-2-ccnp/2.33-segmentation/)
- [2.34 · Sans-fil avancé : WPA3, itinérance entre contrôleurs, ancre invités et FlexConnect](../../tome-2-ccnp/2.34-sans-fil-9800/)
- [M.04 · Exploitation et conformité : sauvegardes, audits, durcissement](../../parcours-metier/m04-exploitation-conformite/)
- [3.06 · NX-OS : prise en main et vPC](../../tome-3-ccie/3.06-nxos-vpc/)
- [3.07 · NX-OS : fabric spine-leaf, OSPF, BFD et BGP en bordure](../../tome-3-ccie/3.07-nxos-ospf-bgp/)
- [3.08 · VXLAN en flood and learn : multicast et réplication à la source](../../tome-3-ccie/3.08-vxlan-flood-learn/)
- [3.10 · Fabric VXLAN EVPN multi-locataire : VRF, routes de type 5 et leaf de bordure](../../tome-3-ccie/3.10-fabric-multi-locataire/)
- [3.17 · L3VPN avancé : hub and spoke, extranet et Internet en VRF](../../tome-3-ccie/3.17-l3vpn-avance/)
- [3.21 · NetBox, source de vérité du réseau](../../tome-3-ccie/3.21-netbox-source-de-verite/)
- [4.09 · Commutation en profondeur : région MST, frontière avec Rapid PVST+, EtherChannel et protections](../../tome-4-objectif-ccie/4.09-commutation-mst-pvst/)
<!-- labgen:fiche-labs:end -->
