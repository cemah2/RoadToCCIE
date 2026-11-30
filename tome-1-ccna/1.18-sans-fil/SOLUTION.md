# Solution · Lab 1.18 · Réseaux sans fil : notions RF et contrôleur 9800-CL

> Sorties abrégées, données à titre indicatif.

Configuration du contrôleur : [`configs/solution/WLC1.cfg`](configs/solution/WLC1.cfg). R1 et SW1 ne changent pas.

## Partie 1 : notions radio

### Tâche 1

- 20 dBm = **100 mW** (0 dBm = 1 mW, +10 dB = ×10 deux fois).
- −3 dB : 17 dBm = **50 mW** (la moitié). −10 dB : 10 dBm = **10 mW** (le dixième).
- SNR = −67 − (−92) = **25 dB**. C'est le minimum recommandé pour la voix, avec un signal d'au moins −67 dBm. C'est donc juste suffisant : à la moindre dégradation (mur, foule, interférence), la qualité baisse.

### Tâche 2

En 2,4 GHz, un canal occupe 22 MHz alors que les canaux sont espacés de 5 MHz : seuls **1, 6 et 11** ne se recouvrent pas. Trois bornes voisines utilisent donc ces trois canaux, et on alterne d'une borne à l'autre. En Europe, les canaux 12 et 13 existent aussi, mais on garde 1, 6 et 11 pour la compatibilité avec tous les clients.

La bande de **5 GHz** offre beaucoup plus de canaux sans recouvrement (19 à 25 selon les pays), donc des canaux plus larges (40, 80, 160 MHz) et moins d'interférences (pas de micro-ondes ni de Bluetooth). En contrepartie, elle traverse moins bien les obstacles.

Le **DFS** (*Dynamic Frequency Selection*) : sur une partie des canaux 5 GHz, partagés avec des radars météo et militaires, la borne doit détecter un radar et changer de canal immédiatement, ce qui provoque une coupure pour ses clients.

### Tâche 3

| Norme | Nom commercial | Bandes | Débit théorique max |
|---|---|---|---|
| 802.11n | Wi-Fi 4 | 2,4 et 5 GHz | 600 Mbit/s |
| 802.11ac | Wi-Fi 5 | 5 GHz | 6,9 Gbit/s |
| 802.11ax | Wi-Fi 6 / 6E | 2,4, 5 (et 6 GHz pour le 6E) | 9,6 Gbit/s |
| 802.11be | Wi-Fi 7 | 2,4, 5 et 6 GHz | 46 Gbit/s |

Ces débits sont théoriques, toutes antennes et largeurs de canal au maximum. Un client réel en obtient une petite fraction, partagée avec tous les clients de la borne.

### Tâche 4

- **Autonome** : chaque borne a sa propre configuration. Simple pour une ou deux bornes, ingérable au-delà.
- **Légère + contrôleur** : la borne ne fait que la radio. Le contrôleur centralise la configuration, la sécurité, la gestion radio (canaux, puissance) et l'itinérance. Ils communiquent par **CAPWAP** : UDP **5246** pour le contrôle (chiffré en DTLS), UDP **5247** pour les données.
- **Cloud** : les bornes sont pilotées depuis un portail hébergé par le constructeur (Meraki, Mist). Pas de contrôleur sur site, mais une dépendance à Internet et à un abonnement.

Modes : **local**, tout le trafic des clients remonte au contrôleur dans le tunnel CAPWAP (le cas de ce lab). **FlexConnect**, la borne d'une agence distante sort le trafic localement sur son VLAN, sans le renvoyer au contrôleur du siège, et continue à fonctionner si le lien WAN tombe.

### Tâche 5

- (a) **WPA2- ou WPA3-Entreprise** (802.1X) : chaque utilisateur s'authentifie avec son compte auprès d'un serveur RADIUS. Un départ = un compte désactivé, sans changer de clé pour tout le monde.
- (b) **WPA2-Personnel** (PSK), idéalement **WPA3-Personnel** (SAE), qui résiste aux attaques par dictionnaire hors ligne. La clé est changée régulièrement.
- (c) **OWE** (*Enhanced Open*, Wi-Fi Certified) : réseau sans mot de passe, mais le trafic de chaque client est chiffré.

**WEP** se casse en quelques minutes. **WPA/TKIP** est déprécié et refusé par les normes récentes (802.11n et suivantes limitent les débits avec TKIP).

## Partie 2 : mise en service

### Tâche 6

Voir les premières lignes de [`WLC1.cfg`](configs/solution/WLC1.cfg).

```
WLC1# ping 192.168.99.254
!!!!!
WLC1# ping 192.168.100.10
!!!!!
```

### Tâche 7

```
WLC1(config)# wireless management interface Vlan99
WLC1(config)# ip http server
WLC1(config)# ip http secure-server
WLC1(config)# ip http authentication local
```

Les bornes trouvent le contrôleur par DHCP (option 43), par DNS (`CISCO-CAPWAP-CONTROLLER.<domaine>`) ou par diffusion sur leur sous-réseau, puis établissent leur tunnel CAPWAP avec l'**interface de gestion sans fil**. Sur un 9800-CL, il faut aussi un certificat pour que les bornes acceptent de joindre le contrôleur (`wireless config vwlc-ssc …`) : ce n'est pas nécessaire sans borne.

## Partie 3 : les WLAN

### Tâche 8

```
WLC1(config)# aaa new-model
WLC1(config)# radius server FREERADIUS
WLC1(config-radius-server)#  address ipv4 192.168.100.10 auth-port 1812 acct-port 1813
WLC1(config-radius-server)#  key Radius!Lab
WLC1(config)# aaa group server radius RAD-WIFI
WLC1(config-sg-radius)#  server name FREERADIUS
WLC1(config)# aaa authentication login default local
WLC1(config)# aaa authorization exec default local
WLC1(config)# aaa authentication dot1x AUTH-WIFI group RAD-WIFI

WLC1# test aaa group RAD-WIFI alice Alice!Wifi new-code
User successfully authenticated
```

Les deux lignes `login default local` et `exec default local` évitent de se bloquer l'accès à la console et à l'interface web au moment de `aaa new-model` (lab 1.10).

`test aaa` vérifie le dialogue RADIUS avec un mot de passe simple (PAP). Un vrai client Wi-Fi utiliserait **EAP-PEAP** : le mot de passe circule dans un tunnel TLS ouvert avec le certificat de FreeRADIUS.

### Tâches 9 à 11

Voir la section WLAN de [`WLC1.cfg`](configs/solution/WLC1.cfg).

```
WLC1# show wlan summary
Number of WLANs: 2
ID   Profile Name        SSID              Status  Security
--------------------------------------------------------------------------
1    NETCORP-STAFF       NETCORP-STAFF     UP      [WPA2][802.1x][AES]
2    NETCORP-INVITES     NETCORP-INVITES   UP      [WPA2][PSK][AES]

WLC1# show wireless tag policy detailed PT-NETCORP
Policy Tag Name : PT-NETCORP
WLAN Profile Name                 Policy Name
------------------------------------------------------------
NETCORP-STAFF                     PP-STAFF
NETCORP-INVITES                   PP-INVITES
```

**Le modèle du 9800** sépare **ce qui est diffusé** (le WLAN : SSID et sécurité) et **comment le trafic est traité** (le profil de politique : VLAN, ACL, QoS). Les deux sont reliés dans une étiquette de politique, appliquée aux bornes. On peut ainsi diffuser le même SSID partout, avec un VLAN différent selon le site, en changeant seulement l'étiquette des bornes.

L'association statique `ap 00a2.eeb1.0001` attribue ses étiquettes à la borne dès sa première connexion. Sans cela, elle recevrait les étiquettes par défaut (`default-policy-tag`), qui ne diffusent aucun de nos WLAN.

## Réponses aux questions d'entretien

1. **2,4 GHz** : meilleure portée, mais 3 canaux utilisables et beaucoup d'interférences. **5 GHz** : plus de canaux, plus de débit, moins de portée. **6 GHz** (Wi-Fi 6E et 7) : beaucoup de spectre libre, réservé aux clients récents, avec WPA3 obligatoire.
2. **SSID** : le nom du réseau. **BSSID** : l'adresse MAC de la radio de la borne qui diffuse ce SSID. **ESSID** : un même SSID diffusé par plusieurs bornes, ce qui permet l'itinérance.
3. Il centralise la configuration, l'authentification, la gestion radio et l'itinérance. CAPWAP transporte le **contrôle** des bornes (UDP 5246, chiffré en DTLS) et, en mode local, les **données** des clients (UDP 5247).
4. **WPA2-Entreprise** : un compte par utilisateur, des clés de chiffrement différentes pour chaque session, une révocation individuelle et une traçabilité. Une clé partagée finit toujours par circuler.
5. **SAE**, qui remplace la PSK et résiste aux attaques par dictionnaire hors ligne, la protection obligatoire des trames de gestion (PMF), des algorithmes plus robustes en mode Entreprise (suite 192 bits), et OWE pour les réseaux ouverts.
6. En utilisant uniquement les canaux **1, 6 et 11**, en alternance, et en réglant la puissance pour limiter le recouvrement des cellules. Le contrôleur peut le faire automatiquement (RRM).
