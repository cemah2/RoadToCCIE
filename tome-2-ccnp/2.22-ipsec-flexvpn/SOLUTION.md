# Solution · Lab 2.22 · IPsec avancé : VTI, IKEv2 et FlexVPN

> Sorties abrégées, données à titre indicatif.

## Partie 1 : VTI statique avec le partenaire

### Tâche 1

```
crypto ikev2 proposal PROP-PARTENAIRE
 encryption aes-cbc-256
 integrity sha256
 group 19
crypto ikev2 policy POL-PARTENAIRE
 match address local 100.64.0.2
 proposal PROP-PARTENAIRE
crypto ikev2 keyring KR-PARTENAIRE
 peer PARTENAIRE
  address 100.64.3.2
  pre-shared-key Partenaire!2026
crypto ikev2 profile PROF-PARTENAIRE
 match identity remote address 100.64.3.2 255.255.255.255
 authentication remote pre-share
 authentication local pre-share
 keyring local KR-PARTENAIRE
 dpd 10 3 on-demand
```

(Symétrique sur le partenaire, avec `match address local 100.64.3.2`.)

Une proposition seule n'est utilisée par personne : c'est la **politique** qui l'associe à une adresse locale. Sans politique, IOS utilise sa politique par défaut, qui propose ses *smart defaults* (AES-CBC 256, SHA-512/384/256, groupes DH 19, 20, 14…). La négociation pourrait réussir… avec d'autres paramètres que ceux exigés.

### Tâche 2

```
crypto ipsec transform-set TS-GCM esp-gcm 256
 mode tunnel
crypto ipsec profile IPSEC-PARTENAIRE
 set transform-set TS-GCM
 set pfs group19
 set ikev2-profile PROF-PARTENAIRE
interface Tunnel1
 ip address 172.31.255.1 255.255.255.252
 tunnel source Ethernet0/1
 tunnel mode ipsec ipv4
 tunnel destination 100.64.3.2
 tunnel protection ipsec profile IPSEC-PARTENAIRE
ip route 172.30.0.0 255.255.255.0 Tunnel1

HUB# show crypto ikev2 sa detailed
 Tunnel-id Local                 Remote                fvrf/ivrf            Status
1          100.64.0.2/500        100.64.3.2/500        none/none            READY
      Encr: AES-CBC, keysize: 256, PRF: SHA256, Hash: SHA256, DH Grp:19, Auth sign: PSK, Auth verify: PSK
      Life/Active Time: 86400/120 sec
HUB# show crypto ipsec sa interface Tunnel1 | include transform|PFS
     PFS (Y/N): Y, DH group: group19
        transform: esp-gcm 256 ,
```

Le VTI (`tunnel mode ipsec ipv4`) est une vraie interface : tout ce qui est routé vers elle est chiffré. Pas d'ACL de trafic intéressant : les sélecteurs IPsec sont `any ↔ any`.

### Tâche 3

```
PARTNER# debug crypto ikev2
IKEv2:(SESSION ID = 1,SA ID = 1):Received Packet [From 100.64.0.2:500/To 100.64.3.2:500/VRF i0:f0]
Initiator SPI : 6B2F… - Responder SPI : 0000… Message id: 0
IKEv2 IKE_SA_INIT Exchange REQUEST
IKEv2:(SESSION ID = 1,SA ID = 1):Failed to find a matching policy
IKEv2:(SESSION ID = 1,SA ID = 1):Sending NO_PROPOSAL_CHOSEN notify
```

Aucune proposition commune pour le groupe DH : le répondeur envoie `NO_PROPOSAL_CHOSEN`. On remet `group 19`, puis `undebug all`.

### Tâche 4

- **PFS** (*Perfect Forward Secrecy*) : chaque *child SA* IPsec négocie un nouvel échange Diffie-Hellman. La compromission d'une clé ne permet pas de déchiffrer le trafic des autres périodes.
- **AES-GCM** : chiffrement **authentifié** (confidentialité et intégrité en une seule opération), plus rapide qu'AES-CBC avec HMAC, et accéléré par le matériel. Pas besoin d'algorithme d'intégrité séparé pour ESP.
- **VTI plutôt que *crypto map*** : une interface routable (routes statiques, protocoles de routage, QoS, ACL par interface, état *up/down*), sans ACL de trafic intéressant à maintenir symétriquement des deux côtés.

## Partie 2 : FlexVPN

### Tâche 5

```
aaa new-model
aaa authorization network FLEX-AUTHOR local
!
ip local pool FLEX-POOL 10.200.0.11 10.200.0.50
ip access-list standard FLEX-ROUTES
 permit 192.168.0.0 0.0.255.255
crypto ikev2 authorization policy FLEX-AUTHZ
 pool FLEX-POOL
 route set interface
 route set access-list FLEX-ROUTES
!
crypto ikev2 keyring FLEX-KR
 peer AGENCES
  address 0.0.0.0 0.0.0.0
  pre-shared-key Flex!Lab2026
crypto ikev2 profile FLEX-HUB
 match identity remote fqdn domain agences.netcorp.lab
 identity local fqdn hub.netcorp.lab
 authentication remote pre-share
 authentication local pre-share
 keyring local FLEX-KR
 aaa authorization group psk list FLEX-AUTHOR FLEX-AUTHZ
 dpd 10 3 on-demand
 virtual-template 1
crypto ipsec profile FLEX-IPSEC
 set ikev2-profile FLEX-HUB
!
interface Loopback100
 ip address 10.200.0.1 255.255.255.255
interface Virtual-Template1 type tunnel
 ip unnumbered Loopback100
 tunnel source Ethernet0/1
 tunnel mode ipsec ipv4
 tunnel protection ipsec profile FLEX-IPSEC
```

Pour chaque agence qui se connecte, IOS clone le *virtual-template* en une interface **Virtual-Access** dédiée (un VTI dynamique). Une seule configuration sert à toutes les agences.

### Tâche 6

```
aaa new-model
aaa authorization network FLEX-AUTHOR local
ip access-list standard FLEX-ROUTES
 permit 192.168.1.0 0.0.0.255
crypto ikev2 authorization policy FLEX-AUTHZ
 route set interface
 route set access-list FLEX-ROUTES
crypto ikev2 keyring FLEX-KR
 peer HUB
  address 100.64.0.2
  pre-shared-key Flex!Lab2026
crypto ikev2 profile FLEX-AGENCE
 match identity remote fqdn hub.netcorp.lab
 identity local fqdn br1.agences.netcorp.lab
 authentication remote pre-share
 authentication local pre-share
 keyring local FLEX-KR
 aaa authorization group psk list FLEX-AUTHOR FLEX-AUTHZ
 dpd 10 3 on-demand
crypto ipsec profile FLEX-IPSEC
 set ikev2-profile FLEX-AGENCE
interface Tunnel0
 ip address negotiated
 tunnel source Ethernet0/1
 tunnel mode ipsec ipv4
 tunnel destination 100.64.0.2
 tunnel protection ipsec profile FLEX-IPSEC
```

### Tâche 7

```
BR1# show ip interface brief Tunnel0
Tunnel0                10.200.0.11     YES NVRAM  up                    up
BR1# show ip route static
S     10.200.0.1/32 is directly connected, Tunnel0
S     192.168.0.0/16 is directly connected, Tunnel0

HUB# show ip route static
S     192.168.1.0/24 is directly connected, Virtual-Access1
S     192.168.2.0/24 is directly connected, Virtual-Access2
S     10.200.0.11/32 is directly connected, Virtual-Access1
S     10.200.0.12/32 is directly connected, Virtual-Access2
```

Pendant l'échange IKE_AUTH, les deux côtés s'envoient des **attributs de configuration** : le siège attribue une adresse du *pool* et annonce `192.168.0.0/16` (et l'adresse de son tunnel, avec `route set interface`) ; l'agence annonce son LAN. Chaque côté installe des routes statiques vers le tunnel. Elles disparaissent avec la session.

### Tâche 8

`192.168.2.0/24` fait partie de `192.168.0.0/16` : BR1 l'envoie au siège, qui le route vers Virtual-Access2. Tout passe par le siège. Pour des tunnels directs, FlexVPN sait utiliser **NHRP** (redirection et raccourcis, comme le DMVPN phase 3) sur les *virtual-templates* des agences.

## Partie 3 : exploitation

### Tâche 9

Avec `dpd 10 3 on-demand`, BR2 n'est sondé que si le siège lui envoie du trafic sans rien recevoir. Après 10 s d'attente puis 3 essais sans réponse, la SA est détruite : la Virtual-Access disparaît et les routes de BR2 sont retirées (de l'ordre de 30 à 40 s s'il y a du trafic vers BR2). En mode `periodic`, les sondes partent même sans trafic. Dès le rétablissement, BR2 relance la négociation (son tunnel a une destination fixe).

### Tâche 10

| Avantages de FlexVPN | Limites |
|---|---|
| Un seul cadre (IKEv2) pour le site à site, le *hub and spoke*, l'accès distant et le *spoke-to-spoke* | Plus verbeux à configurer (AAA, autorisations) |
| Pas de protocole de routage obligatoire (routes poussées par IKEv2) | Routage par IKEv2 limité (pas de métriques ni de bascule fine) : on ajoute souvent BGP |
| Identités riches (FQDN, e-mail, certificats) et politiques par utilisateur via RADIUS | Propre à Cisco |
| IKEv2 seulement (plus robuste, moins de messages) | Moins répandu que DMVPN dans le parc existant |

## Réponses aux questions d'entretien

1. **IKE_SA_INIT** : négociation des algorithmes et échange Diffie-Hellman (SA IKE). **IKE_AUTH** : authentification mutuelle et création de la première *child SA* (la SA IPsec qui chiffre les données). Les *child SA* suivantes (renouvellements) passent par CREATE_CHILD_SA.
2. IKEv2 : 4 messages au lieu de 6 à 9, mécanismes anti-déni de service, NAT-T et DPD intégrés, authentifications différentes de chaque côté, configuration distribuée (attributs).
3. Le renouvellement des clés par un nouvel échange Diffie-Hellman pour chaque *child SA*, pour que la compromission d'une clé ne révèle pas le trafic passé.
4. **VTI statique** : un tunnel vers un pair connu. **VTI dynamique** (*virtual-template*) : un concentrateur qui accepte de nombreux pairs. ***Crypto map*** : interopérabilité avec des équipements qui n'ont pas de VTI, ou politiques par flux complexes.
5. Par des attributs de configuration échangés pendant IKE_AUTH : chaque côté annonce des préfixes, et IOS installe des routes statiques vers le tunnel.
6. À détecter qu'un pair ne répond plus, pour détruire les SA et permettre une reconnexion ou une bascule.
