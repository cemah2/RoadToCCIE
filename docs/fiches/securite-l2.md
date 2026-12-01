# Fiche · Sécurité de couche 2

> Retour à [l'index des fiches](README.md).

## L'essentiel

- Menaces : faux serveur DHCP (*rogue*), épuisement DHCP (*starvation*), empoisonnement ARP (MITM), usurpation d'adresse, inondation de MAC (*CAM overflow*), saut de VLAN (double étiquette, DTP), tempêtes, STP (faux root), faux RA en IPv6.
- Chaîne de confiance : **DHCP snooping** construit la table de liaison (MAC, IP, VLAN, port) ; **DAI** et **IP Source Guard** s'appuient sur elle. Sans snooping, pas de DAI ni d'IPSG utilisables.
- DHCP snooping : activer globalement **et** par VLAN ; ports `trust` vers le serveur/relais/uplinks ; `rate limit` sur les ports non fiables ; option 82 insérée par défaut (`no ip dhcp snooping information option` si le relais la rejette).
- **DAI** : `ip arp inspection vlan 10`, `trust` sur les uplinks, `arp access-list` pour les adresses statiques, `validate src-mac dst-mac ip` en option.
- **Port-security** : `switchport mode access` explicite, `maximum N`, `mac-address sticky`, violation `shutdown` (défaut, err-disable) / `restrict` (compte et journalise) / `protect` (silencieux). Avec un téléphone + PC : maximum 2 (ou 3 selon le téléphone) et voice VLAN.
- **Storm control** : `storm-control broadcast level 1.00` (ou `pps`), `action trap`/`shutdown`.
- Durcir STP : PortFast + BPDU Guard sur l'accès, Root Guard vers l'accès, Loop Guard/UDLD sur les liens entre switches (voir la fiche STP).
- Hygiène : `switchport nonegotiate`, VLAN natif dédié et non utilisé, ports inutilisés `shutdown` dans un VLAN parking, désactiver CDP/LLDP vers l'extérieur, VLAN 1 jamais utilisé.
- IPv6 FHS : `ipv6 nd raguard policy` (rôle `router` sur les uplinks, `host` sur l'accès), `ipv6 dhcp guard`, `ipv6 snooping`, `ipv6 source-guard` ; attachés aux VLAN/ports.
- Erreurs et récupération : `errdisable recovery cause <cause>` + `interval`, sinon `shutdown`/`no shutdown`.

## Modèle

```
ip dhcp snooping
ip dhcp snooping vlan 10,20
no ip dhcp snooping information option
ip arp inspection vlan 10,20
ip arp inspection validate src-mac dst-mac ip
interface range e1/0 - 1                 ! uplinks / vers le serveur
 ip dhcp snooping trust
 ip arp inspection trust
interface range e0/0 - 3                 ! accès
 switchport mode access
 switchport access vlan 10
 switchport voice vlan 20
 switchport nonegotiate
 switchport port-security
 switchport port-security maximum 2
 switchport port-security mac-address sticky
 switchport port-security violation restrict
 ip dhcp snooping limit rate 10
 ip verify source                        ! IPSG (port-security : ip verify source port-security)
 storm-control broadcast level 1.00
 storm-control action trap
 spanning-tree portfast
 spanning-tree bpduguard enable
errdisable recovery cause psecure-violation
errdisable recovery cause bpduguard
errdisable recovery interval 300
! IPv6
ipv6 nd raguard policy POL-HOTES
 device-role host
ipv6 nd raguard policy POL-ROUTEUR
 device-role router
vlan configuration 10
 ipv6 nd raguard attach-policy POL-HOTES
interface e1/0
 ipv6 nd raguard attach-policy POL-ROUTEUR
```

## Vérifier

| Commande | Bon signe |
|---|---|
| `show ip dhcp snooping` | VLAN activés, ports `trust` listés, option 82 selon le besoin |
| `show ip dhcp snooping binding` | une ligne par client DHCP (MAC, IP, bail, VLAN, port) |
| `show ip arp inspection [statistics] [interfaces]` | `Forwarded` qui monte, `Dropped` seulement pour les attaques ; uplinks `Trusted` |
| `show port-security [interface e0/0] [address]` | `Secure-up`, compteur de violations, adresses sticky enregistrées |
| `show ip verify source` | filtre actif avec l'IP/MAC attendue par port |
| `show storm-control` | niveau, état `Forwarding` |
| `show interfaces status err-disabled` + `show errdisable recovery` | vide, causes de récupération activées |
| `show ipv6 nd raguard policy` / `show ipv6 snooping policies` | attachements corrects |

## Dépanner en cinq questions

1. **Plus de DHCP après activation du snooping ?** Uplink/serveur non `trust` ; relais qui rejette l'option 82 ; `rate limit` trop bas sur un trunk.
2. **Hôte en IP statique bloqué par DAI/IPSG ?** Pas dans la table de liaison : `arp access-list` + `ip arp inspection filter`, ou `ip source binding` statique.
3. **Port err-disabled ?** Cause dans `show interfaces status err-disabled` ; si `psecure-violation` : une MAC de trop (téléphone, VM, hub) ; adapte `maximum` avant de réactiver.
4. **Sticky perdu au redémarrage ?** `write memory` oublié.
5. **RA Guard bloque la passerelle ?** Politique `host` attachée au port du routeur ; attache `router` sur l'uplink.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [1.11 · Sécurité L2 : DHCP snooping, DAI et port-security](../../tome-1-ccna/1.11-securite-l2/)
- [NC.02 · NetCorp 02 : la croissance](../../fil-rouge-netcorp/netcorp-02-la-croissance/)
- [4.10 · Sécurité de l'infrastructure en profondeur : couche 2, plan de gestion, CoPP, iACL et uRPF](../../tome-4-objectif-ccie/4.10-securite-infrastructure/)
<!-- labgen:fiche-labs:end -->
