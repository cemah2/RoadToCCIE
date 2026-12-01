# Solution · Lab 1.17 · Ports d'extrémité et téléphonie IP

> Sorties abrégées, données à titre indicatif.

Configurations finales : [R1](configs/solution/R1.cfg) et [SW1](configs/solution/SW1.cfg).

## Partie 1 : constat

### Tâche 1

```
TEL1# show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
Ethernet0/0            192.168.10.1    YES DHCP   up                    up
Ethernet0/0.40         unassigned      YES DHCP   up                    up

SW1# show interfaces Ethernet1/0 switchport
Administrative Mode: static access
Access Mode VLAN: 10 (DATA)
Voice VLAN: none

SW1# show mac address-table interface Ethernet1/0
Vlan    Mac Address       Type        Ports
  10    aabb.cc00.0300    DYNAMIC     Et1/0
```

Le « PC » (trames non étiquetées) est rangé dans le VLAN 10 et obtient une adresse. Les trames du « téléphone » arrivent étiquetées **VLAN 40** sur un port d'accès qui n'en attend aucune : elles sont jetées, et la demande DHCP de la voix n'atteint jamais R1.

## Partie 2 : le VLAN voix

### Tâche 2

```
SW1(config)# interface range Ethernet1/0 - 1
SW1(config-if-range)#  switchport voice vlan 40
SW1(config-if-range)#  spanning-tree portfast
SW1(config-if-range)#  spanning-tree bpduguard enable

TEL1(config)# interface Ethernet0/0.40
TEL1(config-subif)#  shutdown
TEL1(config-subif)#  no shutdown
TEL1# show ip interface brief | include 0/0.40
Ethernet0/0.40         192.168.40.1    YES DHCP   up                    up
```

### Tâche 3

```
SW1# show interfaces Ethernet1/0 switchport
Administrative Mode: static access
Operational Mode: static access
Access Mode VLAN: 10 (DATA)
Voice VLAN: 40 (VOIX)

SW1# show mac address-table interface Ethernet1/0
Vlan    Mac Address       Type        Ports
  10    aabb.cc00.0300    DYNAMIC     Et1/0
  40    aabb.cc00.0300    DYNAMIC     Et1/0
```

Le port reste un **port d'accès** et n'apparaît pas dans `show interfaces trunk`. Il accepte deux types de trames : sans étiquette (VLAN 10) et étiquetées 40 (VLAN voix). La même adresse MAC apparaît dans les deux VLAN, puisqu'un seul routeur simule les deux appareils. Avec un vrai téléphone et un vrai PC, on verrait deux adresses MAC.

Avant l'apparition du VLAN voix, on configurait ces ports en trunk : tous les VLAN y passaient, y compris vers le PC. Le VLAN voix limite le port au strict nécessaire.

### Tâche 4

```
R1(config)# ip dhcp pool VOIX
R1(dhcp-config)#  option 150 ip 192.168.40.10
R1(dhcp-config)#  lease 0 8
```

Dans la capture, l'offre DHCP (`DHCP Offer`) envoyée au téléphone contient :

```
Option: (150) TFTP Server Address
    Length: 4
    TFTP Server Address: 192.168.40.10
```

Elle est encapsulée dans une trame **802.1Q, VLAN 40** sur le lien SW1–TEL2 : le switch transmet le trafic voix étiqueté sur le port du bureau. Les téléphones Cisco utilisent l'option 150, qui peut contenir plusieurs adresses. L'option 66 standard ne contient qu'un nom ou une adresse.

## Partie 3 : industrialiser

### Tâche 5

```
SW1(config)# interface range Ethernet1/0 - 1, Ethernet1/3
SW1(config-if-range)#  description Bureau - telephone + PC
SW1(config-if-range)#  switchport mode access
SW1(config-if-range)#  switchport access vlan 10
SW1(config-if-range)#  switchport voice vlan 40
SW1(config-if-range)#  switchport nonegotiate
SW1(config-if-range)#  spanning-tree portfast
SW1(config-if-range)#  spanning-tree bpduguard enable
```

`interface range` garantit des ports identiques. La configuration finale garde des descriptions par bureau, plus utiles pour l'exploitation. Une modification de masse qui écrase les descriptions individuelles est une erreur fréquente : vérifie toujours ce que la commande remplace.

## Partie 4 : découverte et alimentation

### Tâche 6

```
SW1(config)# lldp run
SW1# show lldp neighbors
Device ID           Local Intf     Hold-time  Capability      Port ID
TEL1                Et1/0          120        R               Et0/0
TEL2                Et1/1          120        R               Et0/0

SW1# show lldp neighbors detail
Local Intf: Et1/0
Chassis id: aabb.cc00.0300
Port id: Et0/0
System Name: TEL1
System Description:
Cisco IOS Software [...], Linux Software (X86_64BI_LINUX-ADVENTERPRISEK9-M) [...]
System Capabilities: B,R
Enabled Capabilities: R
Management Addresses:
    IP: 192.168.10.1
```

LLDP est la norme (IEEE 802.1AB) : il fonctionne entre constructeurs. Le téléphone a besoin d'informations que LLDP « de base » ne transporte pas : le numéro du **VLAN voix**, le marquage de priorité attendu, sa consommation électrique. **CDP** (propriétaire Cisco) et **LLDP-MED** (*Media Endpoint Discovery*, extension pour la voix et la vidéo) les transmettent. Les téléphones Cisco utilisent CDP avec un switch Cisco, et LLDP-MED dans un environnement multiconstructeur.

### Tâche 7

Besoin : 38 × 7 W + 10 × 30 W = 266 + 300 = **566 W** > 370 W. Le budget ne suffit **pas**.

Au-delà du budget, le switch refuse d'alimenter les nouveaux appareils, par ordre de priorité des ports (puis de numéro de port) : un téléphone ou une borne reste éteint alors que son câble est bon. Solutions : alimentations plus puissantes (ou une seconde alimentation), priorité PoE haute sur les bornes, alimentation de certaines bornes par injecteur, ou répartition des appareils sur plusieurs switchs.

### Tâche 8

`write memory` sur R1 et SW1, puis **Export CFG** dans EVE.

## Partie 5 : les autres équipements d'extrémité

### Tâche 9

| Équipement | Mode | Pourquoi |
|---|---|---|
| Borne Wi-Fi gérée par un contrôleur, SSID dans plusieurs VLAN | **Trunk**, VLAN natif = VLAN de gestion de la borne (50), VLAN autorisés 50, 60, 70 | La borne s'adresse au contrôleur sans étiquette (natif) et étiquette le trafic de chaque SSID avec son VLAN. En mode centralisé (tunnel CAPWAP vers le contrôleur), un simple port d'accès dans le VLAN de gestion suffit, puisque tout le trafic des clients remonte dans le tunnel : il faut donc savoir **où le trafic des clients sort** (au contrôleur, ou localement comme en *FlexConnect* et en mode autonome) avant de choisir |
| Hyperviseur avec commutateur virtuel qui étiquette | **Trunk**, VLAN natif inutilisé (999), VLAN autorisés 10, 30, 40 | Chaque VM a son VLAN, étiqueté par le commutateur virtuel ; on restreint la liste aux VLAN prévus |
| Imprimante | **Accès** VLAN 30, PortFast, BPDU Guard, port-security sticky | Un seul hôte, qui ne parle pas spanning tree, dont la MAC ne change jamais |
| Caméra IP (IoT) | **Accès** VLAN 70 dédié et isolé, PortFast, BPDU Guard, port-security, storm-control, PoE | Les objets connectés sont peu mis à jour et souvent vulnérables : on les isole dans leur VLAN (filtré par la passerelle ou le pare-feu), on limite ce que le port accepte, et on prévoit la puissance PoE (classe de la caméra) |

```
SW1(config)#interface Ethernet2/0
SW1(config-if)# switchport trunk encapsulation dot1q
SW1(config-if)# switchport trunk native vlan 50
SW1(config-if)# switchport trunk allowed vlan 50,60,70
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport nonegotiate
SW1(config-if)# spanning-tree portfast trunk
SW1(config-if)# spanning-tree bpduguard enable
```

Les trois autres ports sont dans [`configs/solution/SW1.cfg`](configs/solution/SW1.cfg). Les VLAN 30, 50, 60 et 70 doivent exister sur le switch (et sur le trunk vers R1 si leur passerelle y est) : dans ce lab, ils ne sont pas créés, puisque rien n'est branché.

### Tâche 10

PortFast ne s'applique par défaut qu'aux ports d'**accès** : sur un trunk, il faut le mot-clé `trunk`, sinon la borne ou l'hyperviseur attend 30 secondes (écoute puis apprentissage) à chaque remontée du lien, et pour **chaque** VLAN du trunk. Pour une borne, c'est 30 secondes sans Wi-Fi à chaque redémarrage ; pour un hyperviseur, des VM injoignables après une migration à chaud.

BPDU Guard coupe le port à la première BPDU reçue. Sur une borne, c'est souhaitable : elle ne doit jamais faire de spanning tree. Sur un hyperviseur, c'est un pari : les commutateurs virtuels standards ne parlent pas STP (pas de BPDU, donc pas de problème), mais une VM qui fait du pontage, ou un commutateur virtuel mal configuré, enverrait des BPDU et couperait **toutes** les VM du serveur d'un coup. Beaucoup d'équipes préfèrent y mettre `bpdufilter` (on ignore les BPDU) ou rien du tout, et surveiller. Il n'y a pas de bonne réponse universelle : il y a un choix documenté.

## Réponses aux questions d'entretien

1. Le téléphone a un **mini-switch** intégré. Ses propres trames sont étiquetées avec le VLAN voix, celles du PC branché derrière lui passent sans étiquette. Le port du switch accepte les deux (`access vlan` + `voice vlan`).
2. Pour la **qualité de service** (prioriser un trafic sensible à la latence et à la gigue), la **sécurité** (isoler les téléphones des postes) et l'**adressage** (un plan et des options DHCP propres aux téléphones).
3. Par **CDP** (ou LLDP-MED) : le switch annonce le VLAN voix dans ses messages, puis le téléphone redemande une adresse par DHCP dans ce VLAN.
4. À indiquer l'adresse du serveur **TFTP** où le téléphone télécharge sa configuration et son micrologiciel. L'option 66 est l'équivalent standard (un seul serveur, souvent par nom).
5. **PoE** (802.3af) : 15,4 W par port. **PoE+** (802.3at) : 30 W. **UPoE** et **802.3bt** : 60 W à 90 W, pour les bornes Wi-Fi récentes, les écrans ou l'éclairage.
6. **PortFast** fait passer le port directement à l'état *forwarding*, sans attendre les 30 s de STP : le PC obtient son adresse DHCP tout de suite. **BPDU Guard** coupe le port si un switch y est branché par erreur, et évite qu'un port d'accès ne crée une boucle.
