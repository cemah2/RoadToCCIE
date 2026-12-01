# Solution · Lab 1.22 · Dépannage des interfaces et de la couche 2

> Sorties abrégées, données à titre indicatif.

Configurations corrigées : [R1](configs/solution/R1.cfg), [SW1](configs/solution/SW1.cfg), [SW2](configs/solution/SW2.cfg).

## Partie 1 : les tickets

### Ticket 1 : PC1 sans réseau

| Rubrique | Contenu |
|---|---|
| Symptôme | `ping 192.168.10.254` depuis PC1 : aucune réponse |
| Diagnostic | `show interfaces status` sur SW1 : `Et1/0  PC1 - COMPTA  err-disabled  10`. `show port-security interface Ethernet1/0` : `Port Status: Secure-shutdown`, `Maximum MAC Addresses: 1`, `Configured MAC Addresses: 1`, `Last Source Address:Vlan: 0050.7966.6800:10` |
| Cause | Port-security avec une adresse MAC **statique** `0000.1111.2222` (ancien poste). La MAC de PC1 est différente : violation, port coupé |
| Correction | Retirer l'adresse statique, apprendre la nouvelle, réactiver le port |
| Vérification | Port `connected`, `show port-security address` montre la MAC de PC1, ping OK |

```
SW1(config)# interface Ethernet1/0
SW1(config-if)#  no switchport port-security mac-address 0000.1111.2222
SW1(config-if)#  switchport port-security mac-address sticky
SW1(config-if)#  shutdown
SW1(config-if)#  no shutdown
```

> « Il a redémarré son poste » : un redémarrage du PC ne réactive jamais un port err-disabled. Seuls un `shutdown` / `no shutdown` ou la récupération automatique (`errdisable recovery`) le font.

### Ticket 2 : RH coupé de la passerelle

| Rubrique | Contenu |
|---|---|
| Symptôme | PC2 et PC4 ne joignent pas `192.168.20.254` |
| Hypothèses | Panne commune aux deux étages : donc vers SW1 ou R1, pas sur un port d'accès |
| Diagnostic | `show interfaces trunk` sur SW1 : VLAN 20 autorisé et actif vers R1. `show vlans` sur R1 : `Virtual LAN ID: 21 (IEEE 802.1Q Encapsulation)` sur `Ethernet0/0.20` |
| Cause | Sous-interface de R1 dans le **VLAN 21** au lieu du 20 : R1 attend des trames étiquetées 21, SW1 envoie du 20 |
| Correction | `encapsulation dot1Q 20` sur `e0/0.20` |
| Vérification | PC2 pingue sa passerelle et PC1 |

```
R1(config)# interface Ethernet0/0.20
R1(config-subif)#  encapsulation dot1Q 20
```

Le nom de la sous-interface (`.20`) n'est qu'une étiquette : c'est l'**encapsulation** qui décide du VLAN.

### Ticket 3 : PC3 isolé

| Rubrique | Contenu |
|---|---|
| Symptôme | PC3 ne joint ni sa passerelle, ni PC1 (même VLAN) |
| Diagnostic | `show interfaces Ethernet1/0 switchport` sur SW2 : `Access Mode VLAN: 10 (Inactive)`. `show vlan brief` : pas de VLAN 10 |
| Cause | Le **VLAN 10 n'existe pas** sur SW2. Le port est affecté à un VLAN inexistant : il ne transmet rien |
| Correction | Créer le VLAN 10 sur SW2 |
| Vérification | `show vlan brief` : `10 COMPTA active Et1/0` ; PC3 pingue PC1 |

```
SW2(config)# vlan 10
SW2(config-vlan)#  name COMPTA
```

Cas typique d'un switch ajouté après coup, ou en mode VTP *transparent* (lab 2.01) : la base VLAN est locale à chaque switch.

### Ticket 4 : PC4 toujours coupé

| Rubrique | Contenu |
|---|---|
| Symptôme | Après le ticket 2, PC2 fonctionne mais pas PC4 |
| Diagnostic | `show interfaces trunk` sur SW2 : `Vlans allowed on trunk: 10,999`. Sur SW1 : `10,20,999` |
| Cause | Le VLAN 20 n'est pas **autorisé** sur le trunk côté SW2 |
| Correction | Ajouter le VLAN 20 à la liste |
| Vérification | VLAN 20 dans les colonnes *allowed*, *allowed and active* et *forwarding* des deux côtés ; PC4 pingue PC2 et la passerelle |

```
SW2(config)# interface Ethernet0/1
SW2(config-if)#  switchport trunk allowed vlan add 20
```

> **Toujours `add`** : `switchport trunk allowed vlan 20` sans `add` **remplace** la liste. On aurait retiré le VLAN 10, et créé un nouveau ticket.

### Ticket 5 : messages d'erreur

```
%CDP-4-NATIVE_VLAN_MISMATCH: Native VLAN mismatch discovered on Ethernet0/1 (999), with SW2 Ethernet0/1 (1).
%SPANTREE-2-RECV_PVID_ERR: Received BPDU with inconsistent peer vlan id 999 on Ethernet0/1 VLAN1.
%SPANTREE-2-BLOCK_PVID_PEER: Blocking Ethernet0/1 on VLAN0001. Inconsistent peer vlan.
```

| Rubrique | Contenu |
|---|---|
| Cause | VLAN natif **999** côté SW1, **1** (défaut) côté SW2 |
| Impact | Les trames non étiquetées changent de VLAN en traversant le trunk. Spanning Tree bloque le trunk pour les VLAN natifs en cause (1 et 999). Les VLAN 10 et 20, étiquetés, ne sont pas touchés : d'où l'absence de plainte des utilisateurs |
| Correction | `switchport trunk native vlan 999` sur SW2 |
| Vérification | Plus de messages ; `show spanning-tree inconsistentports` vide |

Un VLAN natif différent aux deux bouts est aussi un **risque de sécurité** : il ouvre la porte au saut de VLAN (*VLAN hopping* par double étiquetage).

## Partie 2 : compteurs et câblage

### Tâche 6

| Extrait | Cause probable | Première action |
|---|---|---|
| (A) CRC nombreux, en full-duplex, sans collision | **Couche physique** : câble ou connecteur abîmé, cordon trop long, interférences | Changer le cordon, tester le câble (TDR), vérifier le module optique ou la prise |
| (B) Half-duplex et *late collisions* | **Désaccord de duplex** : l'autre côté est en full-duplex (souvent un côté forcé et l'autre en automatique) | Mettre les deux côtés en négociation automatique, ou forcer les deux à l'identique |
| (C) `txload 251/255` et *output drops* | **Congestion** en sortie : le lien est saturé | Identifier les gros flux, augmenter le débit (EtherChannel, 10G), QoS |
| (D) *Giants* | **MTU différente** : l'équipement d'en face envoie des trames *jumbo* | Aligner la MTU des deux côtés (`system mtu`, `mtu`) |

### Tâche 7

1. **Cuivre catégorie 5e ou 6**, 1000BASE-T : jusqu'à 100 m.
2. **Cuivre catégorie 6 ou 6A** en 2.5GBASE-T (NBASE-T) : 100 m. PoE+ sur les paires cuivre. Le 6A est conseillé pour les bornes, en prévision du 5 et du 10 Gbit/s.
3. **Fibre monomode** avec des modules **10GBASE-LR** (jusqu'à 10 km). La fibre multimode est limitée à quelques centaines de mètres en 10 Gbit/s.
4. **Câble DAC** (cuivre twinax, quelques mètres) entre deux ports SFP+ : le moins cher et le plus simple, ou fibre multimode avec des modules SR.
5. **10GBASE-T sur catégorie 6** : jusqu'à **55 m** environ. 40 m passe donc, mais au-delà il faudrait de la catégorie 6A (100 m).

Repères multimode en 10 Gbit/s (10GBASE-SR) : environ 300 m en OM3 et 400 m en OM4.

### Tâche 8

Deux équipements de même type (switch–switch) émettent et reçoivent sur les **mêmes paires** du câble. Avec un câble droit, chacun parle dans l'oreille qui parle de l'autre : rien ne passe. Le **câble croisé** inverse les paires. Aujourd'hui, l'**auto-MDIX** détecte et inverse automatiquement les paires, et le Gigabit Ethernet utilise de toute façon les quatre paires dans les deux sens : un câble droit fonctionne partout.

## Partie 3 : côté poste de travail

### Tâche 9

| Besoin | Windows | macOS | Linux |
|---|---|---|---|
| Adresse, masque, passerelle, DNS, MAC | `ipconfig /all` (ou `Get-NetIPConfiguration -Detailed`) | `ifconfig en0`, `networksetup -getinfo "Wi-Fi"`, `scutil --dns` | `ip -br addr`, `ip route`, `resolvectl status` (ou `/etc/resolv.conf`) |
| Renouveler le bail DHCP | `ipconfig /release` puis `/renew` | `sudo ipconfig set en0 DHCP` | `sudo dhclient -r && sudo dhclient` ou `sudo nmcli con up <nom>` |
| Vider le cache DNS | `ipconfig /flushdns` | `sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder` | `sudo resolvectl flush-caches` |
| Table ARP / voisins | `arp -a` | `arp -a`, `ndp -an` | `ip neigh` |
| Passerelle, adresse publique, nom | `ping`, `nslookup <nom>` | `ping`, `dig <nom>` | `ping`, `dig <nom>` |
| Chemin | `tracert`, `pathping` | `traceroute` | `traceroute`, `mtr` |
| Ports et connexions | `netstat -ano`, `Get-NetTCPConnection` | `netstat -an`, `lsof -i` | `ss -tulpn` |
| Wi-Fi | `netsh wlan show interfaces` | `wdutil info` (ou l'icône Wi-Fi avec la touche Option) | `iw dev wlan0 link`, `nmcli dev wifi` |

Le réflexe commun aux trois systèmes : **adresse → passerelle → au-delà → nom**, dans cet ordre, parce que chaque étape ne peut échouer que si les précédentes marchent, et que l'étape qui échoue désigne la couche fautive.

### Tâche 10

1. **DHCP** : le poste n'a pas eu de réponse et s'est auto-attribué une adresse APIPA. Côté réseau : le port est-il dans le bon VLAN (`show interfaces status`), le relais DHCP est-il en place sur la passerelle (`show running-config interface vlan 10 | include helper`), le pool a-t-il des adresses libres, le DHCP snooping ne bloque-t-il pas ce port ?
2. **Poste ou port de switch**, pas la passerelle (le voisin la joint) : `show mac address-table interface` sur le port du poste, `show interfaces` (erreurs, duplex), VLAN du port, port-security (`show port-security interface`). Si le poste voit la bonne MAC de passerelle dans son ARP mais n'a pas de réponse, suspecter une ACL de port ou une VACL.
3. **DNS** : la résolution échoue alors que le routage fonctionne. Serveurs DNS reçus par DHCP (`ipconfig /all`), joignables (`ping`, `nslookup <nom> <serveur>`), et côté réseau, un filtrage de l'UDP/TCP 53 (ACL) ou le serveur lui-même (lab 1.15).
4. **Wi-Fi** (couche 1 radio) : interférences, signal faible, canal saturé, itinérance ratée. Sur le poste : niveau de signal (RSSI), bande et canal ; sur le contrôleur : clients de la borne, taux de retransmission, puissance. Le filaire fonctionne : ce n'est ni le DHCP, ni le routage.
5. **Usurpation ARP** (ou une bascule HSRP anormale) : deux MAC pour la même passerelle signifient que deux machines répondent aux ARP. Vérifier sur le switch à quels ports appartiennent ces deux MAC (`show mac address-table address`), et activer la Dynamic ARP Inspection (lab 1.11) ; si la seconde MAC est une MAC virtuelle HSRP (`0000.0c07.acXX`), regarder la stabilité du groupe (`show standby`).

## Réponses aux questions d'entretien

1. Je reproduis le symptôme, je délimite le périmètre (un poste, un VLAN, un étage, tout le site), puis je remonte les couches : lien physique et état du port, VLAN et trunks, adressage et passerelle, routage, services (DNS, DHCP). Une seule modification à la fois, chacune vérifiée, et tout est noté.
2. Un port que le switch a désactivé à cause d'une erreur. Causes : violation de **port-security**, **BPDU Guard**, *flapping* du lien, **UDLD**, dépassement de débit **DHCP snooping**, négociation EtherChannel incohérente. On le réactive par `shutdown` / `no shutdown`, ou avec `errdisable recovery`.
3. Les trames non étiquetées passent d'un VLAN à l'autre (fuite entre VLAN). CDP le signale, Spanning Tree bloque le port pour ces VLAN. C'est aussi une faille de sécurité (saut de VLAN).
4. Un **désaccord de duplex** : le côté en half-duplex voit des collisions tardives, le côté en full-duplex des erreurs CRC et des *runts*.
5. **100 m** en cuivre (Ethernet sur paires torsadées). Fibre **multimode** : de quelques centaines de mètres (10 Gbit/s) à 2 km (100 Mbit/s). **Monomode** : de 10 km à plus de 80 km selon les modules.
6. La détection automatique du type de câble (droit ou croisé), qui inverse les paires d'émission et de réception si nécessaire.
