# Solution · NetCorp 01 · Le premier bureau de Lyon

Configurations complètes : [`configs/solution/`](configs/solution/) (LYO-RTR1, LYO-SW1, LYO-SW2, LYO-SW3, et les commandes Linux de LYO-SRV1). Ce document explique les choix et les pièges, exigence par exigence.

## Ordre de déploiement recommandé

1. **VLAN** et **ports d'accès** sur les trois switchs (A1 à A4).
2. **EtherChannel**, puis **trunks**, puis **Spanning Tree** (B, A5).
3. Vérification L2 : `show etherchannel summary`, `show interfaces trunk`, `show spanning-tree root`.
4. **Router-on-a-stick**, puis **SVI de management** des switchs (C1, E3).
5. Vérification L3 : ping de chaque passerelle depuis chaque VLAN.
6. **NAT** et route par défaut (C2 à C4), puis **services** (D), puis **sécurité** (E).
7. **Recette** (F).

Procéder couche par couche limite les erreurs à une seule couche à la fois.

## A. Commutation

- **A5, liste des VLAN autorisés** : le trunk vers LYO-RTR1 transporte 10, 20, 30 et 99. Les trunks vers l'accès transportent 10, 20 et 99, et **le trunk de secours SW2 ↔ SW3 aussi**. Si Po1 tombe, le VLAN 10 de LYO-SW2 doit pouvoir passer par LYO-SW3. Oublier un VLAN sur le chemin de secours est une erreur classique : elle ne se voit qu'au jour de la panne.
- **A6** : `lldp run` en global. CDP est actif par défaut, rien à faire.

## B. EtherChannel et Spanning Tree

```
LYO-SW1(config)# interface range Ethernet0/1 - 2
LYO-SW1(config-if-range)#  (paramètres trunk)
LYO-SW1(config-if-range)#  channel-group 1 mode active
LYO-SW1(config)# interface Port-channel1
LYO-SW1(config-if)#  spanning-tree guard root
LYO-SW1(config)# spanning-tree mode rapid-pvst
LYO-SW1(config)# spanning-tree vlan 10,20,30,99 priority 4096
LYO-SW2(config)# spanning-tree vlan 10,20,99 priority 8192
```

- **B4** : sur le segment SW2 ↔ SW3, les deux switchs ont le même coût vers la racine (un Port-channel chacun). C'est donc le **Bridge ID** qui décide : LYO-SW2 (8192) bat LYO-SW3 (32768), son port est désigné, et celui de LYO-SW3 passe en *Alternate*. B3 implique B4 sans aucune configuration supplémentaire. Vérifie avec `show spanning-tree vlan 20` sur LYO-SW3 : `Et0/3 Altn BLK`.
- **B5** : Root Guard sur Po1 et Po2, côté LYO-SW1.

## C. Routage et NAT

```
interface Ethernet0/0.10
 encapsulation dot1Q 10
 ip address 10.1.10.254 255.255.255.0
 ip nat inside
...
interface Ethernet0/1
 ip nat outside
ip access-list standard NAT-LYON
 permit 10.1.10.0 0.0.0.255
 permit 10.1.20.0 0.0.0.255
 permit 10.1.30.0 0.0.0.255
ip nat inside source list NAT-LYON interface Ethernet0/1 overload
ip route 0.0.0.0 0.0.0.0 203.0.113.1
```

- **C4** : le VLAN 99 n'est pas dans l'ACL de NAT, et `e0/0.99` n'est même pas marquée *inside*. Ses paquets sortent avec leur adresse privée et la réponse ne revient jamais. Une ACL qui bloque le trafic du VLAN 99 vers Internet serait encore plus explicite : on le fera au lab 1.09.
- **Piège NTP et DNS de LYO-RTR1** : n'utilise pas `ntp source Loopback0` vers l'opérateur. Le routeur émettrait avec 10.1.255.1, une adresse privée **non traduite** (le trafic émis par le routeur lui-même n'entre par aucune interface inside), et l'opérateur ne pourrait pas répondre. Le routeur doit joindre l'opérateur avec l'adresse de e0/1, et utiliser sa Loopback0 uniquement vers l'intérieur (Syslog).

## D. Services

- **D1** : deux pools, des exclusions globales, aucun pool pour les VLAN 30 et 99 (adressage fixe).
- **D2** : `ip domain lookup` et `ip name-server 198.51.100.53` sur le routeur. Les PC reçoivent le DNS par DHCP : `ping www.example.lab` fonctionne depuis VPCS. Sur les switchs, on garde `no ip domain lookup` : ils n'ont pas besoin de résoudre de noms.
- **D3** : chaîne de strates ISP1 (2) → LYO-RTR1 (3) → switchs (4). Les switchs se synchronisent sur `10.1.99.254`, l'adresse du routeur dans **leur** VLAN, joignable sans routage.
- **D4** : sources Syslog : `Loopback0` pour le routeur, `Vlan99` pour les switchs. Le serveur identifie ainsi chaque équipement par une adresse stable.

## E. Sécurité de base

```
service password-encryption
enable algorithm-type scrypt secret NetCorp!2026
username admin privilege 15 algorithm-type scrypt secret NetCorp!2026
ip domain name netcorp.lab
crypto key generate rsa modulus 2048        <- en mode privilégié, une fois
ip ssh version 2
line vty 0 4
 login local
 transport input ssh
 exec-timeout 10 0
no ip http server
no ip http secure-server
banner motd ^ ... ^
```

- `service password-encryption` ne chiffre que faiblement (type 7) les mots de passe en clair, comme ceux des lignes. Les vrais secrets doivent être en **scrypt (type 9)** : enable et utilisateurs.
- Les clés RSA n'apparaissent pas dans la running-config, mais elles sont conservées par l'équipement. Sur un équipement remis à zéro, il faut les régénérer.
- `transport preferred none` évite qu'une faute de frappe lance une tentative de connexion telnet.

## F. Recette : points de contrôle

| Test | Commande de diagnostic si ça échoue |
|---|---|
| R1 (DHCP) | `show ip dhcp pool`, `show ip dhcp binding`, `debug ip dhcp server events`. Vérifier les VLAN autorisés sur les trunks. |
| R2 et R3 | `show mac address-table vlan 20`, `show interfaces trunk`, `show etherchannel summary` |
| R4 (DNS et Internet) | `show ip nat translations`, `show ip nat statistics`, `show access-lists NAT-LYON` |
| R7 (NTP) | `show ntp associations` (les switchs voient-ils 10.1.99.254 ?), `show ntp status` sur le routeur |
| R10 (bascule) | `show spanning-tree vlan 20` sur LYO-SW3 avant et après la coupure : Et0/3 passe de *Altn* à *Root*. |

## Et ensuite ?

Le procès-verbal fait apparaître deux réserves d'exploitation :
1. **LYO-RTR1 est un point unique de défaillance.** C'est l'objet de **NetCorp 02** (switchs de niveau 3 redondants, HSRP).
2. **Le mot de passe est local et partagé.** C'est l'objet de **NetCorp 06** (AAA, TACACS+, 802.1X).
