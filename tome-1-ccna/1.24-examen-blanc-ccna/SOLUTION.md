# Solution · Lab 1.24 · Examen blanc pratique CCNA

Configurations complètes : [BDX-RTR1](configs/solution/BDX-RTR1.cfg), [BDX-CORE](configs/solution/BDX-CORE.cfg), [BDX-SW1](configs/solution/BDX-SW1.cfg).

## Ordre de travail conseillé

1. **Commutation** (A) : VLAN, ports, Po1, STP. Vérifie : `show vlan brief`, `show etherchannel summary`, `show interfaces trunk`, `show spanning-tree root`.
2. **Routage** (B) : SVI, lien routé, OSPF, route par défaut, route flottante.
3. **Services** (C), dans l'ordre DHCP, NAT, DNS, NTP.
4. **Sécurité** (D) : garde une console ouverte pendant l'ACL des lignes VTY. Active le DHCP snooping **avant** que les PC renouvellent leur bail.
5. **IPv6** (E).
6. **Recette**, puis les questions écrites.

## Barème

Une exigence n'est validée que si **tous** ses éléments sont présents et vérifiés.

| Exigence | Points | Vérification |
|---|---|---|
| A1 | 3 | `show vtp status` (Transparent), `show vlan brief` sur les deux switchs |
| A2 | 6 | `show etherchannel summary` : `Po1(SU) LACP Et0/1(P) Et0/2(P)` ; `show interfaces trunk` : natif 999, VLAN 10,20,99 |
| A3 | 4 | `show interfaces status`, `show spanning-tree interface Ethernet1/0 detail` (PortFast, BPDU Guard) |
| A4 | 3 | `show interfaces status` : ports `disabled` dans le VLAN 666 |
| A5 | 4 | `show spanning-tree root` sur BDX-SW1 : la racine est la MAC de BDX-CORE, priorité 4096 + n° de VLAN |
| B1 | 6 | `show ip interface brief` sur BDX-CORE ; ping des passerelles depuis les PC |
| B2 | 7 | `show ip ospf neighbor` (BDX-RTR1 `FULL`) ; `show ip ospf interface brief` (SVI passives) ; `show ip protocols` |
| B3 | 4 | `show ip route` sur BDX-CORE : `O*E2 0.0.0.0/0 [110/1] via 10.3.0.1` |
| B4 | 3 | Ping de `10.3.99.11` depuis PC1 |
| B5 | 5 | `show running-config \| include ip route` sur BDX-CORE (AD 250) ; `show ip route 0.0.0.0` montre OSPF |
| C1 | 7 | `show ip dhcp binding` sur BDX-RTR1 ; `show ip interface Vlan10 \| include Helper` |
| C2 | 6 | `show ip nat translations` pendant un ping ; test R5 |
| C3 | 4 | `show ntp status` sur les trois équipements ; horodatage des journaux |
| C4 | 3 | Test R3 |
| D1 | 3 | `show running-config \| include secret\|password\|http\|banner` |
| D2 | 5 | `show ip ssh` ; `show line vty 0 4` (access-class) ; essai de connexion depuis le VLAN 20 refusé |
| D3 | 3 | `show port-security` |
| D4 | 4 | `show ip dhcp snooping` ; test R9 |
| E1 | 4 | `show ipv6 interface brief` |
| E2 | 2 | `show ipv6` sur PC1 |
| E3 | 4 | `show ipv6 route static` ; test R4 |
| F | 10 | 1 point par réponse juste (corrigé ci-dessous) |
| **Total** | **100** | |

## Points délicats

- **A2** : configure les paramètres de trunk sur les **membres** avant `channel-group`, ou directement sur l'interface Port-channel une fois créée. Des membres qui diffèrent restent suspendus (`s`).
- **B2** : `passive-interface default`, puis `no passive-interface Ethernet0/0` : les nouvelles SVI seront passives sans y penser.
- **B5** : `ip route 0.0.0.0 0.0.0.0 10.3.0.1 250`. Une route OSPF externe a une distance de 110 : la statique à 250 n'est installée que si la route OSPF disparaît.
- **C1** : le relais vise `10.3.0.1` (adresse directement connectée). La réponse du serveur revient vers la passerelle du VLAN (`giaddr`) : BDX-RTR1 doit connaître `10.3.10.0/24` et `10.3.20.0/24`, ce que fait OSPF (B2). Sans OSPF, pas de DHCP.
- **C2** : `ip nat inside` sur `e0/0` (le lien vers BDX-CORE) : c'est par là qu'arrive le trafic des VLAN.
- **C3** : BDX-SW1 se synchronise sur `10.3.99.254`. Strates : opérateur 2, BDX-RTR1 3, BDX-CORE 4, BDX-SW1 5.
- **D4** : `no ip dhcp snooping information option`. Sinon BDX-CORE, en tant que relais, jette les requêtes qui arrivent avec l'option 82 et un *giaddr* nul (lab 1.11, NC.02).
- **E3** : une route vers une link-local précise l'interface : `ipv6 route ::/0 Ethernet0/0 FE80::1`. Sans la route `2001:db8:3::/48` sur BDX-RTR1, les réponses d'Internet ne reviennent pas jusqu'au VLAN 10.

## Corrigé des questions écrites

1. La **globale** est routable et unique. La **link-local** (`FE80::/10`) n'est valable que sur un lien, et chaque interface en a une. Comme la même link-local peut exister sur plusieurs liens, le routeur ne peut pas savoir par quelle interface la joindre : il faut la préciser.
2. **250** (toute valeur entre 111 et 254 convient) : supérieure à celle d'OSPF (110), pour que la statique ne serve que si la route OSPF disparaît. 255 rendrait la route inutilisable.
3. Ses offres DHCP arrivent sur un port **non fiable** : le DHCP snooping les jette. Les postes continuent de recevoir les offres de BDX-RTR1 (relayées par BDX-CORE, reçues par Po1, port de confiance).
4. **LACP** négocie l'agrégation avec l'équipement d'en face : il vérifie la cohérence des paramètres et retire un membre défaillant ou mal câblé. En mode `on`, rien n'est négocié : une erreur de câblage ou de configuration peut créer une boucle.
5. Les équipements n'ont pas besoin d'Internet. Le VLAN de management doit être le moins exposé possible, et le laisser sortir ouvrirait une voie d'exfiltration ou de contrôle à distance si un équipement est compromis.
6. **Inside local** `10.3.10.x` (PC1), **inside global** `203.0.113.10` (adresse de `e0/1`, avec un identifiant PAT), **outside local** et **outside global** `198.51.100.1`.
7. La **standard** ne regarde que la source, l'**étendue** filtre aussi la destination, le protocole et les ports. En D2, une **standard** suffit : `access-class` sur les lignes VTY filtre la source des connexions d'administration, la destination étant l'équipement lui-même.
8. Un **événement normal mais significatif** (*notifications*), par exemple une interface qui change d'état. 0 *emergencies*, 1 *alerts*, 2 *critical*, 3 *errors*, 4 *warnings*, 5 *notifications*, 6 *informational*, 7 *debugging*.
9. `show spanning-tree vlan 20` sur BDX-CORE : `This bridge is the root`, priorité 4116 (4096 + 20), tous ses ports désignés. Ou `show spanning-tree root` sur BDX-SW1 : la MAC de BDX-CORE comme racine.
10. Le contrôleur centralise la configuration et la vision du réseau : on exprime une intention, il la traduit en configuration pour tous les équipements (API *southbound*), et il expose des API (*northbound*) pour l'automatisation. En gestion traditionnelle, chaque équipement est configuré individuellement, en CLI.
