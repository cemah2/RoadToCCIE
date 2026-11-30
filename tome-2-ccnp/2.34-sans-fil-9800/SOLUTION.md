# Solution · Lab 2.34 · Sans-fil avancé : WPA3, itinérance entre contrôleurs, ancre invités et FlexConnect

> Sorties abrégées, données à titre indicatif. La syntaxe du 9800 évolue d'une version à l'autre : en cas de refus d'une commande, cherche son équivalent avec `?`, ou fais le réglage dans l'interface web.

## Partie 1 : socle et RADIUS

### Tâche 1

```
WLC1(config)# wireless config vwlc-ssc key-size 2048 signature-algo sha256 password 0 Wifi!Lab2026

WLC1# show wireless interface summary
Wireless Interface Summary
Interface Type  Interface Name  IP Address    IP Netmask       MAC Address
---------------------------------------------------------------------------------
Management      Vlan99          10.1.99.10    255.255.255.0    0050.56b1.2c3d

WLC1# show wireless management trustpoint
Trustpoint Name  : WLC1_WLC_TP
Certificate Info : Available
Certificate Type : SSC
Private key Info : Available
```

Les bornes établissent avec le contrôleur un tunnel CAPWAP chiffré en DTLS : il faut un certificat. Un 9800 matériel a un certificat installé en usine (MIC, signé par Cisco) ; un contrôleur virtuel n'en a pas, il doit en générer un auto-signé (SSC). Le même certificat sert aux tunnels de mobilité.

### Tâche 2

```
aaa new-model
radius server FREERADIUS
 address ipv4 10.1.30.20 auth-port 1812 acct-port 1813
 key Radius!2026
aaa group server radius RAD-WIFI
 server name FREERADIUS
 ip radius source-interface Vlan99
aaa authentication login default local
aaa authorization exec default local
aaa authentication dot1x AUTH-WIFI group RAD-WIFI
aaa authorization network default group RAD-WIFI

WLC1# test aaa group RAD-WIFI diane Diane!Wifi new-code
User successfully authenticated

USER ATTRIBUTES
username                  0   "diane"
tunnel-type               1   13 [vlan]
tunnel-medium-type        1   6 [ALL_802]
tunnel-private-group-id   1   "21"
```

Avec `aaa new-model`, mieux vaut définir explicitement la liste `login default` : ici, l'administration du contrôleur reste en comptes locaux, et seul le Wi-Fi utilise RADIUS.

## Partie 2 : la sécurité des WLAN

### Tâche 3

```
wlan NETCORP-STAFF 1 NETCORP-STAFF
 security ft
 security wpa akm ft dot1x
 security pmf optional
 security dot1x authentication-list AUTH-WIFI
 no shutdown
```

Pour une itinérance entre contrôleurs, le client doit retrouver **le même réseau** : même SSID, même sécurité. Les contrôleurs, eux, se reconnaissent le WLAN par son **nom de profil** et son **SSID**, qui doivent être identiques ; le numéro aussi, par cohérence. Une différence, et le client est traité comme un nouveau client (nouvelle authentification complète, nouvelle adresse).

### Tâche 4

```
wlan NETCORP-IOT 2 NETCORP-IOT
 no security wpa akm dot1x
 security wpa wpa3
 security wpa akm psk
 security wpa akm sae
 security wpa psk set-key ascii 0 Objets!Connectes2026
 security pmf optional
 no shutdown
```

Beaucoup d'objets connectés ne connaissent que WPA2-PSK : la transition les accepte, tandis que les clients récents utilisent SAE. Le risque : un attaquant peut toujours viser les clients en WPA2-PSK (capture de la poignée de main et attaque par dictionnaire hors ligne). Il faut donc une clé longue, et sortir de la transition quand le parc le permet.

### Tâche 5

```
wlan NETCORP-INVITES 3 NETCORP-INVITES
 no security wpa akm dot1x
 no security wpa wpa2
 security wpa wpa3
 security wpa akm owe
 security pmf required
 no shutdown
```

Un réseau ouvert circule **en clair** : n'importe qui à portée lit le trafic des autres. OWE (*Opportunistic Wireless Encryption*) négocie une clé différente pour chaque client (échange Diffie-Hellman), sans mot de passe : le trafic est chiffré. Une clé affichée à l'accueil est connue de tous : en WPA2-PSK, quiconque connaît la clé et capture la connexion d'un client peut déchiffrer son trafic. OWE n'authentifie pas le réseau (un faux point d'accès reste possible) : il protège contre l'écoute passive.

### Tâche 6

| Mécanisme | Rôle |
|---|---|
| **SAE** (WPA3-Personnel) | Remplace la poignée de main PSK : résiste aux attaques par dictionnaire hors ligne, et apporte la confidentialité persistante |
| **OWE** (*Enhanced Open*) | Chiffrement individuel sur un réseau sans mot de passe |
| **PMF** (802.11w) | Protège les trames de gestion (déconnexion, dissociation) contre l'usurpation : empêche de déconnecter un client à distance |
| **802.11r** (FT) | Itinérance rapide : les clés sont dérivées à l'avance, le client change de borne sans refaire toute l'authentification 802.1X (important pour la voix) |
| **802.11k** | La borne fournit au client la liste des bornes voisines : il cherche moins longtemps |
| **802.11v** | Le réseau peut suggérer au client de changer de borne (gestion de la charge, bornes plus proches) |
| **WPA3-Entreprise 192 bits** | Suite cryptographique renforcée (CNSA) pour les environnements sensibles, PMF obligatoire |

## Partie 3 : politiques et VLAN dynamiques

### Tâche 7

```
wireless profile policy PP-STAFF
 aaa-override
 vlan 20
 no shutdown
wireless profile policy PP-IOT
 vlan 60
 no shutdown
wireless tag policy PT-LYON
 wlan NETCORP-STAFF policy PP-STAFF
 wlan NETCORP-IOT policy PP-IOT
wireless tag site ST-LYON
!
ap 00a2.eeb1.0001
 policy-tag PT-LYON
 site-tag ST-LYON
 rf-tag default-rf-tag
```

(Sur WLC2 : `PP-STAFF`, `PT-PARIS`, `ST-PARIS` et la borne `00a2.eeb1.0201`.)

Grâce à `aaa-override`, le contrôleur applique le VLAN renvoyé par RADIUS : `diane` arrive dans le VLAN **21**, `alice` dans le VLAN du profil (20). Pour que cela fonctionne à Paris, le VLAN 21 doit exister sur WLC2, être autorisé sur son trunk, et avoir une passerelle (R1 `10.2.21.254`) : un VLAN renvoyé par RADIUS mais inconnu du contrôleur fait échouer la connexion du client.

## Partie 4 : la mobilité

### Tâche 8

```
WLC1(config)# wireless mobility group name NETCORP
WLC1(config)# wireless mobility mac-address 001e.bd01.0001
WLC1(config)# wireless mobility group member mac-address 001e.bd02.0002 ip 10.2.99.10 group NETCORP

WLC2(config)# wireless mobility group name NETCORP
WLC2(config)# wireless mobility mac-address 001e.bd02.0002
WLC2(config)# wireless mobility group member mac-address 001e.bd01.0001 ip 10.1.99.10 group NETCORP

WLC1# show wireless mobility summary
Mobility Group Name:                     NETCORP
Mobility MAC Address:                    001e.bd01.0001
Mobility Keepalive Interval/Count:       10/3

Controllers configured in the Mobility Domain:
 IP            Public Ip     MAC Address     Group Name   Status   PMTU
--------------------------------------------------------------------------
 10.1.99.10    N/A           001e.bd01.0001  NETCORP      N/A      N/A
 10.2.99.10    10.2.99.10    001e.bd02.0002  NETCORP      Up       1385
```

Le tunnel de mobilité utilise **UDP 16666** pour le contrôle (chiffré en DTLS) et **UDP 16667** pour les données (encapsulation de type CAPWAP). Un pare-feu entre deux contrôleurs doit laisser passer ces deux ports.

### Tâche 9

Le client garde **son adresse IP** (`10.1.20.x`) : changer d'adresse couperait toutes ses sessions. Comme le VLAN 20 de Paris est un autre sous-réseau, c'est une itinérance **L3** :

- WLC1 devient l'**ancre** (*anchor*) du client : c'est lui qui le relie toujours à son VLAN d'origine ;
- WLC2 devient le contrôleur **étranger** (*foreign*) : il reçoit le trafic du client par sa borne et le renvoie à WLC1 dans le tunnel de mobilité (et inversement).

Si les deux contrôleurs avaient le même sous-réseau pour le VLAN 20, ce serait une itinérance **L2** : WLC2 reprendrait simplement le client. 802.11r évite de refaire toute l'authentification 802.1X lors du changement de borne (quelques dizaines de millisecondes au lieu de plusieurs centaines).

## Partie 5 : l'ancre invités

### Tâche 10

Sur WLC1 :

```
wireless profile policy PP-INVITES-ANCRE
 mobility anchor
 vlan 50
 no shutdown
wireless tag policy PT-LYON
 wlan NETCORP-INVITES policy PP-INVITES-ANCRE
```

Sur WLC2 :

```
wireless profile policy PP-INVITES
 mobility anchor 10.1.99.10 priority 1
 no shutdown
wireless tag policy PT-PARIS
 wlan NETCORP-INVITES policy PP-INVITES

WLC2# show wireless profile policy detailed PP-INVITES | section Mobility
Mobility Anchor List
  IP Address                                  Priority
  -------------------------------------------------------
  10.1.99.10                                  1
```

### Tâche 11

- **Pourquoi** : les invités ne doivent jamais toucher le réseau interne. Avec une ancre, leur trafic n'apparaît dans **aucun** VLAN de Paris : il arrive à Lyon dans le VLAN 50, qu'on peut placer en DMZ derrière un pare-feu. Un seul point de sortie, de filtrage et de journalisation pour tous les invités.
- **Le trafic** : borne de Paris → (CAPWAP) → WLC2 (étranger) → (tunnel de mobilité, UDP 16667) → WLC1 (ancre) → VLAN 50 → passerelle → Internet. Le retour suit le chemin inverse.
- **Le filtrage** sur le VLAN 50 : interdire tout accès vers les réseaux internes (`10.0.0.0/8`, le PI `192.0.2.0/24`…), n'autoriser que DNS, HTTP et HTTPS vers Internet, isoler les clients entre eux, et limiter le débit.

## Partie 6 : l'agence en FlexConnect

### Tâche 12

```
wireless profile flex FP-BORDEAUX
 native-vlan-id 99
 vlan-name USERS
  vlan-id 20
!
wireless profile policy PP-STAFF-FLEX
 no central-switching
 no central-dhcp
 aaa-override
 vlan USERS
 no shutdown
!
wireless tag site ST-BORDEAUX
 flex-profile FP-BORDEAUX
 no local-site
!
wireless tag policy PT-BORDEAUX
 wlan NETCORP-STAFF policy PP-STAFF-FLEX
!
ap 00a2.eeb1.0101
 policy-tag PT-BORDEAUX
 site-tag ST-BORDEAUX
 rf-tag default-rf-tag
```

- `no local-site` : les bornes de ce site sont en **FlexConnect** (et non en mode local).
- Le profil *flex* décrit le réseau **de l'agence** : VLAN natif du trunk de la borne (99) et VLAN locaux (20).
- `no central-switching` : le trafic des clients sort directement sur le switch de l'agence, au lieu de remonter jusqu'à Lyon dans CAPWAP. `no central-dhcp` : le DHCP est servi localement.

### Tâche 13

Sans liaison WAN, la borne passe en mode **autonome** (*standalone*) : les clients déjà connectés continuent à fonctionner (commutation locale), mais une nouvelle connexion 802.1X échoue, car le serveur RADIUS est à Lyon. Solutions : un serveur RADIUS de secours joignable depuis l'agence (déclaré dans le profil *flex*), ou l'authentification locale par la borne elle-même (*local auth* avec quelques comptes). Les WLAN à clé partagée continuent à fonctionner.

## Partie 7 : pour aller plus loin sur papier

### Tâche 14

- **Découverte du contrôleur** : la borne obtient son adresse en DHCP, puis cherche des contrôleurs : option DHCP **43** (liste d'adresses), nom DNS **`CISCO-CAPWAP-CONTROLLER.<domaine>`**, diffusion sur son sous-réseau, contrôleurs déjà connus. Elle envoie des requêtes de découverte (UDP 5246), choisit un contrôleur (primaire configuré, puis le moins chargé), établit le tunnel DTLS, télécharge si besoin l'image du contrôleur, puis sa configuration (étiquettes).
- **RRM** : **DCA** choisit dynamiquement les canaux pour limiter les interférences ; **TPC** ajuste la puissance de chaque borne pour limiter le recouvrement ; **CHD** détecte les trous de couverture et augmente la puissance des bornes voisines.
- **N+1** : un contrôleur de secours, prêt à accueillir les bornes, qui le rejoignent après la panne (quelques dizaines de secondes, clients déconnectés). **SSO** : deux contrôleurs en paire active/veille, état synchronisé (bornes et clients) : la bascule est presque transparente.

## Réponses aux questions d'entretien

1. *Control And Provisioning of Wireless Access Points* : le protocole entre les bornes légères et le contrôleur. UDP 5246 (contrôle, chiffré en DTLS) et 5247 (données).
2. L2 : le client reste dans le même sous-réseau, le nouveau contrôleur le reprend simplement. L3 : le sous-réseau change, le client garde son adresse grâce à un tunnel entre le contrôleur d'origine (ancre) et le nouveau (étranger).
3. SAE contre les attaques par dictionnaire, PMF obligatoire, OWE pour les réseaux ouverts, une suite 192 bits pour l'entreprise.
4. À faire sortir le trafic d'un WLAN (souvent les invités) toujours au même endroit, isolé du réseau interne.
5. Pour les sites distants sans contrôleur, quand on ne veut pas faire remonter tout le trafic des clients par le WAN, et pour survivre à une coupure du WAN.
6. Pour réutiliser : un même WLAN peut être associé à des profils différents selon les sites (VLAN, commutation locale ou centrale), grâce aux étiquettes.
