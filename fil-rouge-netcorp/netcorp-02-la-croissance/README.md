# NetCorp 02 · La croissance

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 6 h |
| **Type** | Lab de synthèse, fil rouge (étape 2 sur 10) |
| **Blueprint** | CCNA v2.0 : 1.4, 1.7, 2.1, 2.4, 2.5, 3.3, 3.4, 4.6, 4.7, 5.6 |
| **Prérequis** | [NetCorp 01](../netcorp-01-premier-bureau/) et labs 1.09 à 1.13 |
| **À faire après** | Lab 1.13. L'état final de ce lab sert de point de départ à NetCorp 03. |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Parties du cahier des charges** : Migration de l'architecture · Haute disponibilité · Routage et services · IPv6 en double pile · Sécurité · Migration, recette et documentation
> - **Points du blueprint** : CCNA v2.0 : 1.4, 1.7, 2.1, 2.4, 2.5, 3.3, 3.4, 4.6, 4.7, 5.6
> - **Avant de commencer** : [NetCorp 01](../netcorp-01-premier-bureau/) et labs 1.09 à 1.13
> - **Au programme** : un cahier des charges en 6 parties, noté sur 100, 12 tests de validation
> - **Fiches de révision** : [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [IPv6](../../docs/fiches/ipv6.md) · [Services IP (DHCP, DNS, NTP)](../../docs/fiches/services-ip.md) · [Conception et architecture](../../docs/fiches/conception.md) · [Sécurité de couche 2](../../docs/fiches/securite-l2.md) · [Spanning Tree](../../docs/fiches/spanning-tree.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Le contexte client

Un an plus tard, NetCorp compte 80 personnes et dépend entièrement de son réseau. Le procès-verbal de NetCorp 01 l'avait signalé : **LYO-RTR1 est un point unique de défaillance**. Une panne de ce routeur coupe à la fois Internet et le routage entre les VLAN. La direction a validé :
- l'achat d'un second switch de cœur, **LYO-CORE2** ;
- la transformation de LYO-SW1 en switch de cœur de niveau 3 (**LYO-CORE1**) ;
- la création d'un VLAN pour la future téléphonie IP ;
- le passage en double pile IPv4/IPv6, l'opérateur ayant délégué le préfixe `2001:db8:1::/48` ;
- un premier durcissement du réseau d'accès.

Le réseau est **en production** : tu dois préparer un plan de migration, puis l'exécuter en limitant la coupure à une courte fenêtre de maintenance.

Ce lab est noté sur **100 points**. Une exigence non vérifiable par un test n'est pas considérée comme livrée.

## Topologie cible

![Topologie NetCorp 02](topology.svg)

<!-- labgen:resources:start -->
**10 nœuds** : 1 × Routeur IOL-XE 17.15, 1 × Routeur opérateur (IOL-XE), 2 × Switch L3 IOL-L2-XE 17.15, 1 × Linux Lubuntu 20.04 (bureau), 2 × Switch IOL-L2-XE 17.15, 3 × PC virtuel (VPCS)  
**RAM estimée** : ~5.0 Go · Fichier EVE : [`eve/Lab-NC-02-NetCorp-02.zip`](eve/Lab-NC-02-NetCorp-02.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | IPv6 | Connecté à / rôle |
|---|---|---|---|---|
| **LYO-RTR1** | Ethernet0/0 | `10.1.0.1/30` | `2001:db8:1:f1::1/64` | LYO-CORE1 e0/0 |
| **LYO-RTR1** | Ethernet0/1 | `203.0.113.2/30` | `2001:db8:cafe:1::2/64` | ISP1 e0/1 |
| **LYO-RTR1** | Ethernet0/2 | `10.1.0.5/30` | `2001:db8:1:f2::1/64` | LYO-CORE2 e0/0 |
| **LYO-RTR1** | Loopback0 | `10.1.255.1/32` | `2001:db8:1:ffff::1/128` | Loopback, serveur DHCP et NTP interne |
| **ISP1** | Ethernet0/1 | `203.0.113.1/30` | `2001:db8:cafe:1::1/64` | LYO-RTR1 e0/1 |
| **ISP1** | Loopback1 | `198.51.100.1/24` | `2001:db8:cafe::1/64` | Internet (www.example.lab) |
| **ISP1** | Loopback2 | `198.51.100.53/32` | - | DNS de l'opérateur |
| **ISP1** | Loopback3 | `198.51.100.123/32` | - | NTP de l'opérateur |
| **LYO-CORE1** | Ethernet0/0 | `10.1.0.2/30` | `2001:db8:1:f1::2/64` | LYO-RTR1 e0/0 |
| **LYO-CORE1** | Ethernet0/1 | - | - | LYO-SW2 e0/1 |
| **LYO-CORE1** | Ethernet0/2 | - | - | LYO-SW2 e0/2 |
| **LYO-CORE1** | Ethernet0/3 | - | - | LYO-CORE2 e0/3 |
| **LYO-CORE1** | Ethernet1/0 | - | - | LYO-SRV1 e0 |
| **LYO-CORE1** | Ethernet1/1 | - | - | LYO-SW3 e0/1 |
| **LYO-CORE1** | Ethernet1/2 | - | - | LYO-SW3 e0/2 |
| **LYO-CORE1** | Ethernet1/3 | - | - | LYO-CORE2 e1/3 |
| **LYO-CORE1** | Loopback0 | `10.1.255.2/32` | `2001:db8:1:ffff::2/128` | Loopback, router-ID |
| **LYO-CORE1** | Vlan10 | `10.1.10.252/24` | `2001:db8:1:10::252/64` | VLAN 10 ADMIN (VIP .254) |
| **LYO-CORE1** | Vlan20 | `10.1.20.252/24` | `2001:db8:1:20::252/64` | VLAN 20 USERS (VIP .254) |
| **LYO-CORE1** | Vlan30 | `10.1.30.252/24` | `2001:db8:1:30::252/64` | VLAN 30 SERVEURS (VIP .254) |
| **LYO-CORE1** | Vlan40 | `10.1.40.252/24` | `2001:db8:1:40::252/64` | VLAN 40 VOIX (VIP .254) |
| **LYO-CORE1** | Vlan99 | `10.1.99.252/24` | - | VLAN 99 MGMT (VIP .254) |
| **LYO-CORE2** | Ethernet0/0 | `10.1.0.6/30` | `2001:db8:1:f2::3/64` | LYO-RTR1 e0/2 |
| **LYO-CORE2** | Ethernet0/1 | - | - | LYO-SW2 e1/2 |
| **LYO-CORE2** | Ethernet0/2 | - | - | LYO-SW3 e1/2 |
| **LYO-CORE2** | Ethernet0/3 | - | - | LYO-CORE1 e0/3 |
| **LYO-CORE2** | Ethernet1/3 | - | - | LYO-CORE1 e1/3 |
| **LYO-CORE2** | Loopback0 | `10.1.255.3/32` | `2001:db8:1:ffff::3/128` | Loopback, router-ID |
| **LYO-CORE2** | Vlan10 | `10.1.10.253/24` | `2001:db8:1:10::253/64` | VLAN 10 ADMIN (VIP .254) |
| **LYO-CORE2** | Vlan20 | `10.1.20.253/24` | `2001:db8:1:20::253/64` | VLAN 20 USERS (VIP .254) |
| **LYO-CORE2** | Vlan30 | `10.1.30.253/24` | `2001:db8:1:30::253/64` | VLAN 30 SERVEURS (VIP .254) |
| **LYO-CORE2** | Vlan40 | `10.1.40.253/24` | `2001:db8:1:40::253/64` | VLAN 40 VOIX (VIP .254) |
| **LYO-CORE2** | Vlan99 | `10.1.99.253/24` | - | VLAN 99 MGMT (VIP .254) |
| **LYO-SRV1** | e0 | `10.1.30.10/24` | `2001:db8:1:30::10/64` | LYO-CORE1 e1/0 |
| **LYO-SW2** | Ethernet0/1 | - | - | LYO-CORE1 e0/1 |
| **LYO-SW2** | Ethernet0/2 | - | - | LYO-CORE1 e0/2 |
| **LYO-SW2** | Ethernet0/3 | - | - | LYO-SW3 e0/3 |
| **LYO-SW2** | Ethernet1/0 | - | - | PC-ADM1 eth0 |
| **LYO-SW2** | Ethernet1/1 | - | - | PC-USR1 eth0 |
| **LYO-SW2** | Ethernet1/2 | - | - | LYO-CORE2 e0/1 |
| **LYO-SW2** | Vlan99 | `10.1.99.12/24` | - | Management |
| **LYO-SW3** | Ethernet0/1 | - | - | LYO-CORE1 e1/1 |
| **LYO-SW3** | Ethernet0/2 | - | - | LYO-CORE1 e1/2 |
| **LYO-SW3** | Ethernet0/3 | - | - | LYO-SW2 e0/3 |
| **LYO-SW3** | Ethernet1/0 | - | - | PC-USR2 eth0 |
| **LYO-SW3** | Ethernet1/2 | - | - | LYO-CORE2 e0/2 |
| **LYO-SW3** | Vlan99 | `10.1.99.13/24` | - | Management |
| **PC-ADM1** | eth0 | - | - | LYO-SW2 e1/0 |
| **PC-USR1** | eth0 | - | - | LYO-SW2 e1/1 |
| **PC-USR2** | eth0 | - | - | LYO-SW3 e1/0 |
<!-- labgen:addressing:end -->

| VLAN | Nom | IPv4 | IPv6 | CORE1 / CORE2 / virtuelle | Adressage des hôtes |
|---|---|---|---|---|---|
| 10 | ADMIN | 10.1.10.0/24 | 2001:db8:1:10::/64 | .252 / .253 / **.254** | DHCP (IPv4), SLAAC (IPv6) |
| 20 | USERS | 10.1.20.0/24 | 2001:db8:1:20::/64 | .252 / .253 / **.254** | DHCP, SLAAC |
| 30 | SERVEURS | 10.1.30.0/24 | 2001:db8:1:30::/64 | .252 / .253 / **.254** | Fixe (LYO-SRV1 : `.10` et `::10`) |
| 40 | VOIX | 10.1.40.0/24 | 2001:db8:1:40::/64 | .252 / .253 / **.254** | DHCP, SLAAC |
| 99 | MGMT | 10.1.99.0/24 | *(IPv4 seulement)* | .252 / .253 / **.254** | Fixe (switchs `.12`, `.13`), **pas d'accès Internet** |
| 666 / 999 | PARKING / NATIF | - | - | - | - |

| Élément | Valeur |
|---|---|
| Liens routés | LYO-RTR1 ↔ CORE1 : `10.1.0.0/30` et `2001:db8:1:f1::/64` ; LYO-RTR1 ↔ CORE2 : `10.1.0.4/30` et `2001:db8:1:f2::/64` |
| Lien opérateur IPv6 | `2001:db8:cafe:1::/64` (LYO-RTR1 `::2`, ISP1 `::1`). Internet IPv6 : `2001:db8:cafe::1` |
| Loopbacks | LYO-RTR1 `10.1.255.1`, CORE1 `10.1.255.2`, CORE2 `10.1.255.3` ; en IPv6 `2001:db8:1:ffff::1` à `::3` |
| Link-local | `FE80::1` (LYO-RTR1), `FE80::2` (CORE1), `FE80::3` (CORE2) sur toutes leurs interfaces IPv6 |

**Identifiants** (inchangés) : utilisateur `admin`, mot de passe et enable secret `NetCorp!2026`.

## Mise en place

1. Importe `eve/Lab-NC-02-NetCorp-02.zip` et démarre tous les nœuds.
2. Les équipements démarrent avec la **configuration finale de NetCorp 01**. LYO-SW1 a déjà été renommé **LYO-CORE1**, mais rien d'autre n'a changé. **LYO-CORE2** sort du carton : il n'a que son nom d'hôte.
3. Les nouveaux câbles sont en place : LYO-RTR1 e0/2 ↔ LYO-CORE2 e0/0, Po3 (e0/3 et e1/3) entre les cœurs, LYO-SW2 e1/2 et LYO-SW3 e1/2 ↔ LYO-CORE2. Côté NetCorp 01, les ports concernés sont encore désactivés.
4. **ISP1** a activé IPv6 sur le lien et route `2001:db8:1::/48` vers LYO-RTR1. Ne le modifie pas.
5. Les clés SSH ne font pas partie des configurations : régénère-les sur chaque équipement.
6. LYO-SRV1 (Linux) repart d'une image vierge : refais sa configuration de NetCorp 01 (adresse fixe, rsyslog).

## Cahier des charges

### A. Migration de l'architecture (25 points)

| N° | Exigence | Pts |
|---|---|---|
| A1 | Le VLAN 40 `VOIX` existe sur tous les switchs. Les trunks vers l'accès transportent 10, 20, 40 et 99 ; Po3 entre les cœurs transporte aussi le 30. | 4 |
| A2 | LYO-RTR1 n'a plus de sous-interfaces : deux liens routés en /30 vers les cœurs. | 5 |
| A3 | LYO-CORE1 et LYO-CORE2 routent (`ip routing`), avec une SVI dans chaque VLAN (`.252` et `.253`) et leur Loopback0. | 6 |
| A4 | Po3 (e0/3 et e1/3) en LACP entre les cœurs. Chaque switch d'accès a un uplink vers chaque cœur : son Port-channel vers CORE1, un lien simple vers CORE2. | 5 |
| A5 | Le trunk LYO-SW2 ↔ LYO-SW3 est supprimé, et tous les ports inutilisés sont dans le VLAN 666, désactivés, avec la description `INUTILISE`. | 5 |

### B. Haute disponibilité (20 points)

| N° | Exigence | Pts |
|---|---|---|
| B1 | HSRP version 2 dans les VLAN 10, 20, 30, 40 et 99 : adresse virtuelle `.254`, numéro de groupe = numéro de VLAN, *hello* 1 s, *hold* 3 s, préemption sur les deux cœurs. | 6 |
| B2 | CORE1 est actif pour les VLAN 10, 30 et 99, CORE2 pour les VLAN 20 et 40 (priorité 110 et délai de préemption de 30 s pour le routeur actif). | 4 |
| B3 | Chaque cœur suit l'état de son lien vers LYO-RTR1 et perd 20 points de priorité s'il tombe. | 4 |
| B4 | Spanning Tree aligné sur HSRP : CORE1 racine primaire des VLAN 10, 30, 99 et secondaire des 20, 40 ; CORE2 l'inverse. Les switchs d'accès gardent la priorité par défaut. Root Guard sur tous les liens des cœurs vers l'accès. | 6 |

### C. Routage et services (20 points)

| N° | Exigence | Pts |
|---|---|---|
| C1 | OSPFv2, processus 1, zone 0, entre LYO-RTR1, CORE1 et CORE2. Router-ID = Loopback0, liens routés en `point-to-point`. Aucune adjacence vers les VLAN des utilisateurs ; les deux cœurs sont voisins par le VLAN 99. | 6 |
| C2 | LYO-RTR1 annonce une route par défaut dans OSPF. | 3 |
| C3 | Le DHCP reste sur LYO-RTR1, avec un nouveau pool pour le VLAN 40 (mêmes options que les autres). Les cœurs relaient les requêtes vers la Loopback0 de LYO-RTR1. | 4 |
| C4 | Les VLAN 10, 20, 30 et 40 accèdent à Internet par PAT. Le VLAN 99 et les liens routés, non. | 4 |
| C5 | Les cœurs se synchronisent en NTP sur LYO-RTR1, les switchs d'accès sur les deux cœurs. Tous les équipements envoient toujours leurs journaux à LYO-SRV1. | 3 |

### D. IPv6 en double pile (15 points)

| N° | Exigence | Pts |
|---|---|---|
| D1 | Plan d'adressage IPv6 appliqué (tableaux ci-dessus), link-local manuelles comprises. | 4 |
| D2 | Les postes des VLAN 10, 20 et 40 obtiennent une adresse IPv6 par SLAAC. LYO-SRV1 a l'adresse fixe `2001:db8:1:30::10`. | 3 |
| D3 | OSPFv3, processus 1, zone 0 : mêmes router-ID et mêmes règles d'adjacence qu'en IPv4. | 5 |
| D4 | Route IPv6 par défaut vers ISP1, annoncée dans OSPFv3. | 3 |

### E. Sécurité (10 points)

| N° | Exigence | Pts |
|---|---|---|
| E1 | Sur tous les équipements NetCorp, l'accès SSH n'est autorisé que depuis le VLAN 10, le VLAN 99 et LYO-SRV1 (ACL standard nommée `MGMT-ACCESS`, refus journalisés). | 4 |
| E2 | Sur les switchs d'accès : DHCP snooping et DAI dans les VLAN 10, 20 et 40, uplinks de confiance, 10 messages DHCP par seconde au plus sur les ports d'accès. | 3 |
| E3 | Ports des postes : port-security, 2 adresses MAC au maximum (le poste et son futur téléphone), apprentissage *sticky*, mode `restrict`. | 3 |

### F. Migration, recette et documentation (10 points)

| N° | Exigence | Pts |
|---|---|---|
| F1 | **Avant toute modification**, rédige le plan de migration (section 1 de [`LIVRABLE.md`](LIVRABLE.md)) : étapes dans l'ordre, vérification après chaque étape, retour arrière, durée de coupure estimée. | 3 |
| F2 | Exécute la recette et remplis le procès-verbal (section 2 de `LIVRABLE.md`). | 5 |
| F3 | Sauvegarde, export des configurations dans EVE et nouvelle version dans ton dépôt Git. | 2 |

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **VLAN et trunks** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Un port en `switchport mode dynamic auto` des deux côtés ne formera **jamais** de trunk : au moins un côté doit être `desirable` ou `trunk`. Vérifie avec `show interfaces trunk`, pas seulement `show vlan`.
>   - Le VLAN natif doit être identique aux deux extrémités d'un trunk (`%CDP-4-NATIVE_VLAN_MISMATCH`) ; sinon le trafic non étiqueté change de VLAN en silence.
>   - Un VLAN qui n'existe pas dans la base du switch n'est pas transporté même s'il est autorisé sur le trunk : `show vlan brief` avant `show interfaces trunk`.
>   - `switchport trunk allowed vlan 10` **remplace** la liste ; pour ajouter, c'est `allowed vlan add 10`. Erreur classique qui coupe tous les autres VLAN.
>   - En VTP serveur/client, un switch avec un numéro de révision supérieur écrase la base de VLAN de tout le domaine : passe les nouveaux switches en `transparent` ou remets la révision à zéro (changer le nom de domaine) avant de les raccorder.
> - **IPv6** ([fiche](../../docs/fiches/ipv6.md))
>   - `ipv6 unicast-routing` : sans lui, pas de RA envoyés, pas de routage, pas d'OSPFv3. Première chose à vérifier.
>   - SLAAC n'a lieu que si le drapeau **A** du préfixe est à 1 et le préfixe est un /64 : un /120 sur l'interface ne sera jamais autoconfiguré.
>   - Drapeaux M et O (`ipv6 nd managed-config-flag`, `other-config-flag`) : sans O, les hôtes SLAAC n'interrogent pas le DHCPv6 et n'ont pas de DNS.
>   - Une adresse IPv6 statique sur un hôte ou un routeur a besoin d'une route par défaut vers l'adresse **lien-local** du routeur, avec l'interface : `ipv6 route ::/0 e0/0 fe80::1`.
> - **Services IP (DHCP, DNS, NTP)** ([fiche](../../docs/fiches/services-ip.md))
>   - Sans `ip helper-address` sur l'interface **côté clients**, le broadcast DHCP ne traverse pas le routeur ; et le serveur doit avoir une route de retour vers le sous-réseau des clients (l'adresse source du relais est l'interface du routeur).
>   - `ip helper-address` relaie aussi TFTP, DNS, NetBIOS, TACACS, etc. (8 ports UDP) : `no ip forward-protocol udp …` pour limiter.
>   - Le pool DHCP du routeur est choisi par le **sous-réseau de l'interface réceptrice** (ou du relais) : un pool dont le `network` ne correspond à aucune interface ne sert jamais.
>   - NTP met plusieurs minutes à se synchroniser (`show ntp associations` : `*` devant le pair) ; `ntp master` sans source externe est une horloge locale, utile en lab, à stratum 8 par défaut.
> - **Conception et architecture** ([fiche](../../docs/fiches/conception.md))
>   - Répondre avec une technologie avant d'avoir listé les **contraintes** (budget, compétences, continuité de service, croissance) : en module Design, la justification vaut plus que le choix.
>   - Oublier le plan de retour arrière et la fenêtre de maintenance dans une migration : une procédure sans critère de succès mesurable ni point de non-retour n'est pas une procédure.
>   - Une redondance qui partage un point unique (deux liens dans la même gaine, deux opérateurs sur le même dernier kilomètre, deux cœurs sur la même alimentation) n'est pas une redondance.
>   - Résumer les routes aux frontières **avant** de dessiner l'adressage : un plan d'adressage non hiérarchique rend tout résumé impossible après coup.
<!-- labgen:pieges:end -->

## Recette (tests de validation)

| N° | Test | Résultat attendu |
|---|---|---|
| R1 | `ip dhcp` sur chaque PC | Adresse dans le bon VLAN, passerelle `.254`. Les baux apparaissent sur LYO-RTR1 (`show ip dhcp binding`) |
| R2 | `ip auto` sur chaque PC | Adresse IPv6 dans le préfixe de son VLAN |
| R3 | PC-ADM1 → PC-USR1 et PC-ADM1 → LYO-SRV1, en IPv4 et en IPv6 | Ping OK |
| R4 | Chaque PC → `www.example.lab` et `2001:db8:cafe::1` | Ping OK |
| R5 | LYO-SW2 → `198.51.100.1` | **Échec attendu** (C4) |
| R6 | `show standby brief` sur les cœurs, `show spanning-tree root` sur les switchs d'accès | Conformes à B2 et B4 |
| R7 | `trace 198.51.100.1` depuis PC-ADM1 et PC-USR1 | Premier saut : `10.1.10.252` (CORE1) pour l'un, `10.1.20.253` (CORE2) pour l'autre |
| R8 | Ping continu PC-USR1 → `198.51.100.1`, puis **arrêt complet** de LYO-CORE2 dans EVE (*Stop*) | Moins de 10 s d'interruption. Au redémarrage de CORE2, il redevient actif pour les VLAN 20 et 40 après 30 s |
| R9 | Coupure du lien LYO-RTR1 ↔ CORE1 (les deux extrémités) | CORE2 devient actif pour les VLAN 10, 30 et 99 ; PC-ADM1 joint toujours Internet |
| R10 | `ssh admin@10.1.99.12` depuis LYO-SRV1 ; `ping 10.1.99.12 -P 6 -p 22` depuis PC-ADM1 puis PC-USR1 | OK, OK, **refusé** |
| R11 | `show ip dhcp snooping binding`, `show ip arp inspection statistics`, `show port-security` sur les switchs d'accès | Un bail par PC, aucun ARP légitime refusé, ports sécurisés |
| R12 | `show ntp status` sur les switchs d'accès ; messages Syslog sur LYO-SRV1 | Synchronisés (strate 5) ; journaux reçus des cinq équipements |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `ip dhcp` sur chaque PC → Adresse dans le bon VLAN, passerelle `.254`. Les baux apparaissent sur LYO-RTR1 (`show ip dhcp binding`)
> - [ ] `ip auto` sur chaque PC → Adresse IPv6 dans le préfixe de son VLAN
> - [ ] PC-ADM1 → PC-USR1 et PC-ADM1 → LYO-SRV1, en IPv4 et en IPv6 → Ping OK
> - [ ] Chaque PC → `www.example.lab` et `2001:db8:cafe::1` → Ping OK
> - [ ] LYO-SW2 → `198.51.100.1` → Échec attendu (C4)
> - [ ] `show standby brief` sur les cœurs, `show spanning-tree root` sur les switchs d'accès → Conformes à B2 et B4
> - [ ] `trace 198.51.100.1` depuis PC-ADM1 et PC-USR1 → Premier saut : `10.1.10.252` (CORE1) pour l'un, `10.1.20.253` (CORE2) pour l'autre
> - [ ] Ping continu PC-USR1 → `198.51.100.1`, puis arrêt complet de LYO-CORE2 dans EVE (*Stop*) → Moins de 10 s d'interruption. Au redémarrage de CORE2, il redevient actif pour les VLAN 20 et 40 après 30 s
> - [ ] Coupure du lien LYO-RTR1 ↔ CORE1 (les deux extrémités) → CORE2 devient actif pour les VLAN 10, 30 et 99 ; PC-ADM1 joint toujours Internet
> - [ ] `ssh admin@10.1.99.12` depuis LYO-SRV1 ; `ping 10.1.99.12 -P 6 -p 22` depuis PC-ADM1 puis PC-USR1 → OK, OK, refusé
> - [ ] `show ip dhcp snooping binding`, `show ip arp inspection statistics`, `show port-security` sur les switchs d'accès → Un bail par PC, aucun ARP légitime refusé, ports sécurisés
> - [ ] `show ntp status` sur les switchs d'accès ; messages Syslog sur LYO-SRV1 → Synchronisés (strate 5) ; journaux reçus des cinq équipements
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
>
> **Récapitulatif** : note-toi sur 100 avec le barème du cahier des charges (Migration de l'architecture · Haute disponibilité · Routage et services · IPv6 en double pile · Sécurité · Migration, recette et documentation) ; en dessous de 80, refais les parties faibles avant de passer à la suite.
<!-- labgen:bilan:end -->

## Conseils

- **Le plan de migration d'abord.** Que se passe-t-il si les SVI des cœurs portent l'adresse `.254` alors que les sous-interfaces de LYO-RTR1 existent encore ? À quel moment les utilisateurs sont-ils réellement coupés ?
- Prépare tout ce qui peut l'être **sans impact** (CORE2, Po3, VLAN 40, liens routés) avant la fenêtre de maintenance.
- Pour la sécurité d'accès, pense à l'ordre : DHCP snooping, renouvellement des baux, **puis** DAI (lab 1.11).
- Valide chaque couche avant la suivante : L2 (`show etherchannel summary`, `show interfaces trunk`, `show spanning-tree root`), puis HSRP, puis OSPF, puis services.

## Pour aller plus loin

- Rends aussi la passerelle **IPv6** redondante et déterministe : préférence des annonces de routeur (`ipv6 nd router-preference`) ou groupes HSRP IPv6.
- Que deviennent les VLAN 20 et 40 si **Po3** tombe, avec le Root Guard en place ? Teste et explique.
- LYO-RTR1 reste un point unique de défaillance pour Internet : c'est le sujet de NetCorp 04 (deux opérateurs).

## Solution

[SOLUTION.md](SOLUTION.md) (avec un exemple de plan de migration) et [`configs/solution/`](configs/solution/). Les configurations finales servent de configuration initiale à NetCorp 03.
