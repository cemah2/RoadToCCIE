# Points à vérifier en faisant les labs

Les labs sont écrits et générés sans accès à un serveur EVE-NG. Le format des fichiers EVE, le câblage et les plans d'adressage sont contrôlés automatiquement. Les points ci-dessous dépendent du comportement réel des images et n'ont pas encore été confirmés. Si tu observes un écart, note la commande et la sortie obtenue : la correction sera reportée dans le lab.

Légende : ✅ confirmé en lab · ⏳ à confirmer · ❌ écart constaté (corrigé ou à corriger)

## Général

| Point | État |
|---|---|
| Import des fichiers `.zip` dans EVE-NG Pro 7, configurations de démarrage chargées | ✅ |
| Numérotation des interfaces IOL (`e0/x`, `e1/x`), VPCS et Linux | ✅ |
| Formats exacts des sorties VPCS dans les solutions (ping TCP `-P 6`, messages ICMP) | ⏳ |
| `tools/prepare-lubuntu.sh` : clé `layout=` de LXQt et démarrage automatique de `setxkbmap` | ⏳ |

## Tome 0

| Lab | Point | État |
|---|---|---|
| 0.03 | Capture Wireshark depuis EVE (conteneur ou intégration client) | ✅ |
| 0.04 | Interface `ens3` de Lubuntu, ping et `shutdown` sur R1 | ✅ |
| 0.04 | `scp` vers IOS-XE depuis Lubuntu 20.04 sans option `-O` | ⏳ |

## Tome 1

| Lab | Point | État |
|---|---|---|
| 1.04 | Câblage des EtherChannel (`show cdp neighbors`) | ✅ |
| 1.09 | Message *administratively prohibited* affiché par VPCS ; réponse RST au port 443 | ⏳ |
| 1.10 | Script de préparation de LNX1, FreeRADIUS, `radtest` | ✅ |
| 1.10 | `test aaa group … new-code` ou `legacy` sur IOL-XE 17.15 | ⏳ |
| 1.10 | Repli sur la base locale après 6 s quand FreeRADIUS est arrêté | ⏳ |
| 1.11 | DHCP snooping, DAI et port-security sur IOL-L2 (messages et compteurs) | ⏳ |
| 1.11 | Le serveur DHCP « pirate » répond avant R1 | ⏳ |
| 1.12 | Pool DHCPv6 choisi par l'interface de R2 qui reçoit les requêtes relayées | ⏳ |
| 1.12 | `ipv6 nd autoconfig default-route` (Pour aller plus loin) | ⏳ |
| 1.13 | `fhrp version vrrp v3` accepté par IOL-XE | ⏳ |
| 1.14 | Chargement de la configuration de démarrage des Catalyst 8000V par EVE | ⏳ |
| 1.14 | IPsec IKEv2 sur Catalyst 8000V sans licence (débit limité) | ⏳ |
| 1.15 | Installation de bind9 sur Lubuntu par Cloud0 | ⏳ |
| 1.16 | SNMPv3 `authPriv` (AES 128) entre IOL-XE et `snmpwalk` de Lubuntu | ⏳ |
| 1.16 | `archive` avec `path scp://` et mot de passe dans l'URL | ⏳ |
| 1.17 | Comportement du VLAN voix avec un « téléphone » simulé par un routeur IOL | ⏳ |
| 1.18 | Nom du modèle EVE (`c9800cl`), installation depuis l'ISO, accès à l'interface web | ⏳ |
| 1.18 | Ordre des commandes de sécurité des WLAN sur 9800 (clé PSK avant `akm psk`) | ⏳ |
| 1.19 | Noms des interfaces et ponts d'EVE-NG Pro 7 (`vunl…`, `vnet…`) | ⏳ |
| 1.20 | `crypto key generate rsa` dans la configuration de démarrage (génération des clés au premier démarrage) | ⏳ |
| 1.20 | Ansible 2.9 (paquet Ubuntu 20.04) : modules `ios_facts`, `ios_command`, `ios_config`, `ios_banner` | ⏳ |
| 1.20 | RESTCONF sur Catalyst 8000V 17.9 (`restconf`, PATCH sur `ietf-interfaces`) | ⏳ |
| 1.22 | Messages `NATIVE_VLAN_MISMATCH` et blocage PVID sur IOL-L2 | ⏳ |
| 1.23 | Panne OSPF par désaccord de minuteries, relais DHCP vers l'adresse du lien | ⏳ |

## Tome 2

| Lab | Point | État |
|---|---|---|
| 2.01 | Négociation ISL (`n-isl`) et refus de `switchport mode trunk` sans encapsulation sur IOL-L2-XE | ⏳ |
| 2.01 | VTPv3 sur IOL-L2 : `vtp primary vlan`, transport du VLAN étendu 2000, élagage du VLAN natif | ⏳ |
| 2.02 | Libellés `Bound(PVST)` et `Bound(RSTP)` entre régions, message `PVSTSIM_FAIL` | ⏳ |
| 2.02 | Coût MST par défaut des interfaces IOL (2 000 000, soit 10 Mb/s) | ⏳ |
| 2.03 | Messages `BLOCK_BPDUGUARD`, `ROOTGUARD_BLOCK` et `LOOPGUARD_BLOCK` sur IOL-L2 ; Loop Guard déclenché par `bpdufilter` en face | ⏳ |
| 2.04 | GLBP accepté par IOL-L2-XE en mode routage (sinon, faire la partie 5 sur deux routeurs IOL) | ⏳ |
| 2.04 | IP SLA `icmp-echo` avec `source-interface` sur un port routé d'IOL-L2 | ⏳ |
| 2.05 | Coût OSPF d'une loopback IOL avec une référence de 100 Gb/s (12) | ⏳ |
| 2.06 | Message `mismatched Stub/Transit area option bit` ; `summary-address` sur l'ABR traducteur NSSA | ⏳ |
| 2.07 | `ip ospf authentication key-chain` en HMAC-SHA-256 sur IOL-XE ; comportement RFC 3509 de R3 sans zone 0 | ⏳ |
| 2.08 | Authentification IPsec d'OSPFv3 sur IOL ; `distance` dans la famille IPv4 ; métrique 0 des loopbacks OSPFv3 | ⏳ |
| 2.09 | Métriques larges EIGRP calculées (465 305 600 et 524 288 000) ; `eigrp upgrade-cli` sans réinitialisation des voisinages | ⏳ |
| 2.10 | `distribute-list route-map … in` avec `match tag` sous OSPF ; boucle du résumé externe sans étiquette | ⏳ |
| 2.11 | NAT par *route map* avec `match interface` ; `set ip next-hop verify-availability … track` | ⏳ |
| 2.12 | Routes statiques entre VRF avec une interface de sortie d'une autre VRF | ⏳ |
| 2.13 à 2.15 | Choix du meilleur chemin sur R3 et chez les opérateurs (départage par identifiant ou ancienneté) ; fuite de transit visible chez ISPB | ⏳ |
| 2.16 | BFD pour les voisins BGP IPv6 sur IOL ; statut de l'`advertise-map` ; passerelle IPv6 de VPCS apprise par les annonces de routeur | ⏳ |
| 2.17 | Prochain saut `::FFFF:a.b.c.d` affiché pour IPv6 sur session IPv4 ; OSPFv3 sur liens en *link-local* seulement | ⏳ |
| 2.18 | NAT dans les VRF et NAT64 avec état sur Catalyst 8000V 17.9 ; ping IPv6 de VPCS vers `64:ff9b::/96` | ⏳ |
| 2.19 | Délégation de préfixe DHCPv6 sur IOL (route installée par le serveur, `import dns-server`) | ⏳ |
| 2.20 | Message `RECURDOWN`, MTU IP 1476 par défaut et option `-D` de VPCS | ⏳ |
| 2.21 | DMVPN phase 3 et IPsec IKEv2 sur IOL-XE (`ip nhrp nhs … nbma … multicast`, routes `H`) | ⏳ |
| 2.22 | FlexVPN sur IOL-XE (autorisation IKEv2 locale, routes poussées, `Virtual-Access`) ; ESP AES-GCM avec PFS groupe 19 | ⏳ |
| 2.23 | `nat force-encap` (IKEv2) suffit-il d'un seul côté pour forcer UDP 4500 entre agences ? Messages exacts de `debug nhrp` (« Authentication string mismatch ») et de `debug crypto ikev2` (`AUTHENTICATION_FAILED`) ; ACL ESP sur l'IOL ISP | ⏳ |
| 2.24 | QoS sur IOL-XE : HQoS (`shape average` + politique fille LLQ), `fair-queue` avec `bandwidth remaining`, `random-detect dscp-based`, *policer* en sortie sur PE ; débit réel d'un `ping … timeout 0` (doit dépasser 1 Mbit/s) ; format exact de `show ip sla statistics` (codec) | ⏳ |
| 2.25 | `ip multicast-routing` ou `… distributed` sur IOL-XE ; état (S,G) de R3 quand l'interface RPF n'a pas PIM (interface entrante `Null` ou `Ethernet0/1`) ; `ip igmp version 3` et `join-group … source` sur un IOL sans routage multicast (RCV2) ; réponses des IOL à un *ping* multicast | ⏳ |
| 2.26 | SPAN local et RSPAN (`remote-span`) sur IOL-L2 ; ERSPAN et *packet trace* sur c8000v 17.9 sans licence ; noms `ens3`/`ens4`/`ens5` de la Lubuntu avec trois interfaces ; syntaxe `nfcapd` 1.6 ; `show flow monitor … cache sort highest counter bytes long top 5` ; libellé exact du motif de perte (`Ipv4Acl`) ; résolution DNS de VPCS (`ip dns`) | ⏳ |
| 2.27 | `access-class … vrf-also` (refus sans le mot-clé) ; agent SNMP et traps dans la VRF `MGMT` sur IOL ; *engine ID* IOL (`8000000903` + MAC) ; Syslog TCP 601 vers rsyslog (découpage des messages) ; interopérabilité NTP MD5 IOS ↔ chrony 3.5 ; perte de synchronisation avec `serve-only` seul ; `logging buffered discriminator` ; syntaxe PTP du Catalyst 9300 (papier) | ⏳ |
| 2.28 | Paquet `tacacs+` (service `tacacs_plus`) sur Lubuntu 20.04 et syntaxe des règles `cmd` ; format de `/var/log/tac_plus.acct` ; message `Invalid AUTHEN packet (check keys)` et bascule en local sur IOL ; sortie de `test aaa … new-code` ; chemin du fichier *detail* de FreeRADIUS | ⏳ |
| 2.29 | `permit object-group <service> any object-group <réseau>` sur IOL ; coupure d'une session SSH établie quand le `time-range` expire ; CoPP logiciel sur IOL (`police cir … exceed-action transmit`) ; compteurs uRPF (`show ip traffic`) ; libellés des journaux `%SEC-6-IPACCESSLOGDP` | ⏳ |
| 2.30 | **Prise en charge de SISF sur IOL-L2** (`device-tracking`, `ipv6 nd raguard`, `ipv6 dhcp guard`, `ipv6 source-guard`) : sinon prévoir un Catalyst virtuel ou garder ces tâches sur papier ; choix de la passerelle par un hôte IOS selon la préférence RA ; `ipv6 nd autoconfig default-route` ; message `%SISF-4-IP_THEFT` ; numéro de la section ENARSI v1.2 | ⏳ |
| 2.31 | Nœud `ise` ajouté à `tools/eve-images.yaml` (modèle EVE `ise`, 4 vCPU, 16 Go, console VNC, nom de dossier `ise-3.4.0.608`) : à valider à l'import ; dnsmasq à côté de systemd-resolved sur Lubuntu ; chemin du dépôt SFTP d'ISE (absolu ou relatif au compte) ; libellé exact du motif de refus d'une commande dans les *Live Logs* | ⏳ |
| 2.32 | **Passage des trames EAPOL dans EVE-NG Pro 7** (`group_fwd_mask` des ponts, ou autre mécanisme) ; 802.1X et MAB (commandes `authentication …` historiques) sur IOL-L2 ; NetworkManager PEAP sans certificat d'autorité sur Lubuntu 20.04 ; comportement après échec 802.1X (MAB ou non) ; port CoA (1700) ; chemin *Context Visibility > Endpoints* pour l'ajout statique | ⏳ |
| 2.33 | ZBFW sur c8000v 17.9 sans licence (niveau `network-advantage` nécessaire ?) ; `match protocol icmp` et `dns` dans une `class-map type inspect` ; NAT et zones sur le même routeur ; réponse de VPCS à `ping -P 6` (SYN-ACK ou RST) ; VRF sur les SVI d'un IOL-L2 en mode L3 | ⏳ |
| 2.34 | Syntaxe 9800 17.9 : `security ft` + `akm ft dot1x`, transition PSK + SAE, OWE, `mobility anchor`, `wireless mobility mac-address`, profil *flex* (`vlan-name` / `vlan-id`), `no central-dhcp` ; certificat `vwlc-ssc` nécessaire au tunnel de mobilité ; tunnel de mobilité entre deux 9800-CL dans EVE ; attributs VLAN de FreeRADIUS renvoyés en PEAP sans `use_tunneled_reply` | ⏳ |
| 2.35 | `tunnel route-via … mandatory` sur IOL ; deux tunnels VTI de même source vers deux pairs avec un seul profil IKEv2 ; temps de bascule réel (DPD ou *hold time*) ; `ping -t` de VPCS | ⏳ |
| 2.36 | Syntaxe LISP d'IOS-XE 17.9 (`locator-set`, `instance-id 0`, `service ipv4`, `eid-record`) ; VXLAN statique sur c8000v (`bridge-domain`, `service instance`, `nve1`, `ingress-replication`) et licence nécessaire ; `mtu 1600` sur IOL et c8000v ; option `-l` du *ping* VPCS | ⏳ |
| 2.37 | Netmiko récent sur Python 3.8 (Lubuntu 20.04) ; modèles TextFSM face aux sorties d'IOL (`show version`, `show ip ospf neighbor`) et noms des champs (`status`, `state`) ; `send_config_set(..., cmd_verify=False)` avec une bannière sur une ligne | ⏳ |
| 2.38 | `netconf-yang feature candidate-datastore` sur c8000v 17.9 ; codes RESTCONF réels (`409` pour un `POST` en double, `204` pour `PUT`) ; chemin du modèle opérationnel `Cisco-IOS-XE-interfaces-oper` ; `get_schema` de ncclient | ⏳ |
| 2.39 | Paquet `ansible` d'Ubuntu 24.04 (collections `cisco.ios` incluses ?) ; noms d'interfaces de l'image Ubuntu Server dans EVE ; `ios_l2_interfaces` (clés `trunk.native_vlan`, `allowed_vlans`, `encapsulation`) sur IOL-L2 ; ordre des commandes envoyées pour le trunk (coupure de la session ?) ; `ios_banner` face à la bannière multiligne du lab 2.37 | ⏳ |
| 2.40 | IOx et Guest Shell sur c8000v 17.9 dans EVE (mémoire suffisante, version de CentOS et de Python) ; télémétrie gRPC *dial-out* sans licence ; XPath avec prédicat `[name="GigabitEthernet2"]` ; clé du dépôt InfluxData (`influxdata-archive.key`) ; EEM `event cli … sync yes` sur IOS-XE | ⏳ |
| 2.41 | IOL ajoute-t-il `subnets` automatiquement à `redistribute eigrp` (le ticket 2 disparaîtrait) ? Messages exacts (`K-value mismatch`, `mismatched Stub/Transit area option bit`, `has larger interface MTU`) | ⏳ |
| 2.42 | Authentification OSPF par chaîne de clés HMAC-SHA-256 sur IOL ; HSRPv2 IPv6 (`standby 16 ipv6 autoconfig`) sur IOL-L2 en mode L3 ; `spanning-tree mst 0-1 priority` ; mots-clés `non500-isakmp` et `esp` dans une ACL de CoPP ; temps total réaliste de l'examen (6 h) | ⏳ |

## Tome 3

| Lab | Point | État |
|---|---|---|
| 3.01 | Import d'une configuration de démarrage dans un ASAv par EVE ; noms `GigabitEthernet0/x` de l'ASAv 9.22 ; limite de débit sans licence ; `copy /pcap capture:` ; format exact des sorties de `packet-tracer` | ⏳ |
| 3.02 | Failover entre deux ASAv dans EVE (lien `Gi0/3` sur un pont EVE, licence) ; réplication des SA IKEv2 sans renégociation ; comportement du Ticket B (rétrécissement des sélecteurs par l'ASA répondeur) ; délai réel de bascule à l'arrêt d'ASA1 | ⏳ |
| 3.03 | Activation de la licence d'essai à travers la NAT d'INET vers `Cloud0` ; refus d'une seconde VM par FortiCloud et décommission ; l'interface de tunnel compte-t-elle dans les 3 interfaces (VM à 2 cartes) ; groupe DH 14 accepté en mode DES ; message exact au-delà de 3 politiques ; politique à interfaces multiples acceptée en CLI ; `encryption des` en IKEv2 sur IOL 17.15 après `crypto engine compliance shield disable` et `reload` d'un IOL dans EVE ; syntaxe `diagnose vpn ike log filter rem-addr4` en 7.6 ; licence toujours valide sans accès à FortiCloud | ⏳ |
| 3.04 | Base antivirus et IPS livrée avec FortiOS 7.6.8 sans FortiGuard (détection d'EICAR, signature SSH du contrôle applicatif) ; message de refus d'un membre SD-WAN référencé ; « qualité de lien » (délai) d'EVE-NG Pro sur un lien ; sorties de `diagnose sys sdwan` ; Ubuntu Server de l'image EVE : interface `ens3` et `systemd-run` du serveur HTTP | ⏳ |
| 3.05 | Syntaxe VyOS Stream 2026.03 (`vpn ipsec interface`, `connection-type initiate`, `authentication psk … id`, `vti … ip adjust-mss`, `show vpn ike sa`) ; BGP eBGP sans politique sur VyOS (`ebgp-requires-policy`) ; DES accepté ou non par strongSwan de VyOS ; routes BGP non comptées dans la limite de 3 routes du FortiGate d'essai ; VyOS sans configuration de démarrage importée par EVE | ⏳ |
| 3.06 | Nexus 9000v 10.5 dans EVE : import de la configuration de démarrage, POAP, mode L2 ou L3 par défaut des ports, `mgmt0` = 1re carte ; vPC sur Nexus 9000v (LACP, `peer-switch`, cohérence de type 1/2, suspension du secondaire) ; HSRP actif/actif ; sorties de `show vpc` | ⏳ |
| 3.07 | 4 Nexus 9000v simultanés (32 Go) ; `/31` et MTU 9216 sur Nexus 9000v ; `bfd` sous `router ospf` ; message exact d'une redistribution sans *route-map* ; `show routing hash` sur Nexus 9000v ; agrégat BGP construit depuis les routes OSPF redistribuées | ⏳ |
| 3.08 | Underlay multicast PIM-SM et RP *anycast* pour VXLAN sur Nexus 9000v (plan de données VXLAN du 9000v) ; mélange multicast et `ingress-replication protocol static` sur une même `nve1` ; capture EVE sur un lien de Nexus ; sorties de `show nve vni` et `show nve peers` | ⏳ |
| 3.09 | `suppress-arp` sur Nexus 9000v (TCAM) ; `advertise l2vpn evpn` encore accepté en 10.5 ; `ingress-replication protocol bgp` ; formats de `show l2route evpn mac all` et des routes de type 2 ; routage symétrique dans le plan de données du 9000v | ⏳ |
| 3.10 | Sous-interfaces 802.1Q (`Ethernet1/8.100`) en VRF sur Nexus 9000v ; route par défaut eBGP réannoncée en type 5 ; rejet par boucle d'AS de la route de l'autre locataire ; `redistribute direct` en type 5 ; chemin réel du `trace` entre locataires | ⏳ |
| 3.11 | Modèles EVE `vtmgmt`, `vtsmart`, `vtbond` (noms d'interfaces, `eth0` puis `ge0/0` pour le Validator) ; premier démarrage de SD-WAN Manager 20.9 (disque, *persona*, 16 Go suffisants ?) ; chemin exact des menus de la PKI d'entreprise en 20.9 ; `request execute vpn 512 scp` ; codes d'erreur de `show control connections-history` | ⏳ |
| 3.12 | Fichier de provisionnement du portail Plug and Play avec un *Smart Account* gratuit (sinon : liste en CSV acceptée ?) ; `controller-mode enable` sur c8000v 17.9.4a dans EVE (RAM) ; signature automatique des certificats des routeurs avec une PKI d'entreprise pour les contrôleurs ; `copy scp:` vers SD-WAN Manager sur le VPN 0 (`allow-service sshd`) ; routes par défaut sur deux transports pour les connexions de contrôle | ⏳ |
| 3.13 | Activation d'une politique centralisée sur un Controller géré par un modèle CLI ; forme exacte de la politique hub-and-spoke générée par l'assistant ; sorties de `show sdwan policy service-path` et `app-route stats` ; délai de bascule de l'AAR avec les intervalles par défaut ; pertes simulées par EVE-NG Pro | ⏳ |
| 3.14 | Écrans et profils des groupes de configuration en 20.9 (C8000V) ; noms des objets générés (ACL NAT, class-maps) ; sortie `show ip route vrf 10` avec la route NAT ; `show sdwan policy qos-map-info` ; conflit modèle CLI / groupe de configuration au moment de l'association | ⏳ |
| 3.15 | Image `xrv9k-fullk9-24.3.1` : ordre des cartes dans EVE (Mgmt, deux réservées, puis Gi0/0/0/0), RAM minimale, application de la configuration de démarrage ; syntaxe XR : `key-string clear`, `accept-lifetime`, `lsp-password keychain … level 2`, `mpls ldp` / `neighbor` / `password clear`, `log session-protection` ; `mpls ldp password fallback` et `/31` sur IOL ; interopérabilité HMAC-MD5 IS-IS XR/XE ; plages d'étiquettes ; sorties `traceroute mpls` | ⏳ |
| 3.16 | Comportement exact d'IOS XR sans `route-policy` en eBGP de VRF (message affiché) ; `as-override` sous l'`address-family` du voisin de VRF sur XR ; `redistribute bgp` sans `subnets` dans OSPF de VRF sur IOL 17.15 ; sorties `show cef vrf` et `show bgp vrf` d'IOS XR ; étiquettes affichées par `traceroute` à travers un P IOS XR | ⏳ |
| 3.17 | Acceptation par un PE spoke IOS-XE (iBGP) d'une route dont le chemin contient 64500 ; `allowas-in 1` sous l'`address-family` du voisin de VRF sur IOS XR ; sous-interfaces `encapsulation dot1q` sur XRv 9000 ; import local entre VRF du même PE avec `export map` additive ; ordre `import map` / RT ; sorties de `traceroute` à travers le hub | ⏳ |
| 3.18 | `xconnect … encapsulation mpls` sur une interface IOL (EoMPLS en mode port) et sa réécriture éventuelle en `l2vpn xconnect context` ; syntaxe EVPN VPWS d'IOS XR 24.3 (`neighbor evpn evi … target … source …`) et nécessité d'un bloc `evpn` ; MTU annoncée par XR avec `mtu 1600` ; sortie `show bgp l2vpn evpn` ; *control word* par défaut entre XR et XE | ⏳ |
| 3.19 | SR-MPLS et TI-LFA sur IOL-XE 17.15 (`connected-prefix-sid-map`, `prefix-sid-map advertise-local`, `set-attributes` / `sr-label-preferred`, `fast-reroute ti-lfa level-2`) ; commutation MPLS après retrait de LDP sur IOL ; sorties `show isis fast-reroute … detail` (XR) et `show isis database verbose` ; secours calculé (P1, puis `16002`, `16003`) | ⏳ |
| 3.20 | Installation de StayRTR par `go install` et options (`-cache` fichier local, `-checktime`, `-verify`, `-refresh`) ; format JSON des VRP ; `bgp rpki server tcp … refresh` et `match rpki invalid` sur IOL ; exclusion par défaut des routes invalides du meilleur chemin ; RPL d'IOS XR (`community matches-any`, `send-community-ebgp`) ; état RPKI de la route par défaut | ⏳ |
| 3.21 | netbox-docker (branche `release`, port 8080 du conteneur, temps du premier démarrage) ; format des jetons d'API de NetBox 4.x (`Token` ou `Bearer`) ; `scope_type`/`scope_id` des préfixes (4.2+) ; filtres `device_id`, `interface_id`, `site_id` de pynetbox ; création de câbles par `a_terminations` ; comparaison des champs `data` des contextes ; paquets `docker-compose-v2` d'Ubuntu 24.04 | ⏳ |
| 3.22 | Noms des variables et des groupes créés par `nb_inventory` (version de la collection), `flatten_config_context` ; `nb_lookup` avec `api_filter` multiple (`device=… type=…`) ; `netbox_prefix` avec `scope_type`/`scope` ; `parent_interface` de `netbox_device_interface` ; filtres `ansible.utils.keep_keys`/`replace_keys` dans `map` ; `ios_l2_interfaces` sur IOL-L2 | ⏳ |
| 3.23 | Gitea Actions : contexte `gitea.*`, jeton `gitea.token` pour `git fetch`, `runs-on` avec une image locale (`force_pull: false`, `network: host`) ; images `gitea/gitea`, `gitea/act_runner`, `batfish/batfish` (ports 9996/9997) ; noms de nœuds en minuscules et emplacements `@enter(r3[Ethernet0/1.30])` dans Batfish ; état `AREA_MISMATCH` ; analyseurs Genie `show ip ospf neighbor` et `show vlan brief` sur IOL ; taille et durée de construction de l'image avec `pyats[library]` | ⏳ |
| 3.24 | Commandes `gnxi` (ou `gnmi-yang`) sur C8000V 17.9.4a, port 50052 sans TLS ; chemins `openconfig-interfaces` acceptés par IOS-XE ; syntaxe `telemetry ietf subscription … receiver ip address … protocol grpc-tcp` en 17.9 ; options Telegraf `enable_tls`, `origin`, noms des mesures et champs produits (`inputs.gnmi`, `inputs.cisco_telemetry_mdt`) ; tableau Grafana provisionné (schéma, panneau `state-timeline`) ; script d'installation de `gnmic` | ⏳ |
| 3.25 | `netconf-yang feature candidate-datastore` sur C8000V 17.9 : capacités annoncées, `running` en lecture seule, redémarrage du service ; *commit* confirmé avec `persist` et `cancel-commit` via ncclient (`device_params iosxe`) ; message d'erreur pour une adresse invalide ; comportement de RESTCONF quand la base candidate est active ; chemins RESTCONF `…/GigabitEthernet=2/description` | ⏳ |
| 3.26 | Exemple `examples/compose` de librenms/docker (fichier `.env`, port 8000, conteneurs Syslog et snmptrapd, port 514 libre) ; commandes `lnms device:add --v3 …`, `lnms user:add` ; noms des champs dans le constructeur de règles (`ospf_nbrs.ospfNbrState`, `ports.ifAlias`) ; `lldp run` sur IOL-L2 ; interruptions SNMPv3 vers snmptrapd (engineID) | ⏳ |
| 3.27 | Image Catalyst 9000v 17.15 dans EVE (gabarit `cat9kv`, 18 Go, ordre des cartes, plan de données VXLAN) ; syntaxe LISP 17.x (`locator-set`, `service ipv4`, `dynamic-eid`, `lisp mobility`, `route-export site-registrations`, `use-petr`) ; `ip local-proxy-arp` et trafic dans le même sous-réseau entre *edges* sans instance de niveau 2 ; `redistribute lisp` dans BGP de VRF ; sorties `show lisp site detail` et `map-cache` | ⏳ |

## Tome 4

| Lab | Point | État |
|---|---|---|
| 4.01 | Incohérence point à point / broadcast sur IOL (adjacence FULL sans routes) ; états affichés avec une MTU différente (`EXSTART`/`EXCHANGE`) ; syntaxe `area 1 nssa translate type7 always suppress-fa` ; adresse de transfert d'une type 7 avec prochain saut sur une interface OSPF sans voisin ; `ip ospf prefix-suppression` sur un segment multi-accès (masque /32 dans la LSA de réseau) ; HMAC-SHA-256 sur `Tunnel0` ; élection du traducteur quand R4 devient ABR par GRE | ⏳ |
| 4.02 | Message `K-value mismatch` sur IOL ; rejet des externes portant son propre Router-ID ; `eigrp upgrade-cli` sans réinitialisation d'adjacence (invite de confirmation) ; valeurs de métriques larges sur IOL (délai en picosecondes des interfaces Ethernet, `rib-scale` 128) et `variance 2` suffisante ; `summary-address … leak-map` en mode nommé ; option `distance` de `summary-metric` ; `eigrp stub … redistributed leak-map` | ⏳ |
| 4.03 | `local-as … no-prepend replace-as dual-as` sur un routeur de confédération face à un vrai voisin eBGP ; message de notification (mauvais AS) et TTL affichés par `show ip bgp neighbors` avec GTSM ; `send-community` non envoyé par défaut sur IOL ; effet de `summary-only` vers les pairs de confédération ; `description` dans une entrée de route-map ; `set as-path prepend` dans une route-map sortante pour simuler l'AS 300 | ⏳ |
| 4.04 | Scénario de course de l'état initial (lequel de R2/R3 bascule, boucle observable) ; distance 254 de la route de rejet d'un `summary-address` OSPF et syntaxe `discard-route external 100` ; `summary-address … tag 100` ; `distance 171 0.0.0.0 255.255.255.255 ACL` par préfixe dans OSPF ; `ip summary-address eigrp 200 0.0.0.0 0.0.0.0` et redistribution de la route de rejet par `redistribute eigrp 200` | ⏳ |
| 4.05 | `ip multicast-routing` sans `distributed` sur IOL ; plusieurs `ip pim rp-candidate` (interfaces différentes, priorités différentes) sur un même routeur ; préférence RPF de MBGP sur l'unicast à distance égale ; rejet RPF des messages BSR et Auto-RP par le lien sans PIM avant MBGP ; choix du RP quand BSR et Auto-RP coexistent ; `ip multicast boundary … filter-autorp` avec refus de 224.0.1.39/40 ; `ip igmp join-group … source` sur un routeur IOL hôte ; acceptation des SA avec un seul pair MSDP | ⏳ |
| 4.06 | Pool `ipv6 local pool` + `prefix-delegation pool` sur IOL (premier /48 délégué, route installée vers le client) ; ACL IPv6 appliquée aux messages ND et RA entrants ; `default-information originate` OSPFv3 à partir d'une route par défaut apprise par RA ; RA Guard et DHCPv6 Guard (`ipv6 nd raguard policy`, `ipv6 dhcp guard policy`) sur IOL-L2 ; VPCS `ip auto` dans le fichier de démarrage ; MTU IPv6 du tunnel 6in4 (1480) ; `ipv6 nd ra suppress all` et client DHCPv6 IOS sans RA | ⏳ |
| 4.07 | QoS hiérarchique (lissage parent, `priority` en kb/s dans l'enfant) sur une interface `Tunnel0` d'IOL ; octets comptés par le lisseur du tunnel et par le policer de PE (marge de 1,9 Mb/s) ; `fair-queue` dans `class-default` avec `bandwidth remaining percent` ; ToS recopié par GRE ; débit atteint par un ping IOL `timeout 0` pour saturer 2 Mb/s ; ToS des réponses du répondeur IP SLA ; MOS affiché par `show ip sla statistics` sur IOL | ⏳ |
| 4.08 | Messages de `debug crypto ikev2` quand aucun profil ne correspond (FVRF) ; profil IKEv2 sans `match fvrf` = table globale seulement ; place de `bgp redistribute-internal` (global ou famille d'adresses) et redistribution de l'agrégat local sans elle ; `set local-preference` en sortie vers des clients iBGP ; syntaxe `ip nhrp nhs … nbma … multicast` sur IOL ; routes `H` de NHRP avec un agrégat sur les hubs ; tenue du raccourci entre agences quand H1 tombe | ⏳ |
| 4.09 | Message `PVSTSIM_FAIL` et état `*PVST_Inc` sur IOL-L2 ; type de port affiché entre deux régions MST (révision différente) ; `spanning-tree etherchannel guard misconfig` actif par défaut et ports LACP suspendus face à un `mode on` ; coûts MST (long) et PVST+ (court) affichés ; `spanning-tree portfast` et `loopguard default` sur IOL-L2 XE 17.15 | ⏳ |
| 4.10 | Message `inconsistent relay information` et `ip dhcp relay information trusted` sur une sous-interface IOL serveur DHCP ; DHCP snooping, DAI (`ip arp inspection filter`, `validate`), IP Source Guard et `ip source binding` sur IOL-L2 ; `mac-address` sur une interface IOL ; vues CLI (`parser view`, `username … view`) ; `enable algorithm-type scrypt secret` ; `show policy-map control-plane` et police dans la CoPP sur IOL ; compteurs uRPF sur une sous-interface ; VPCS `ip dhcp` dans le fichier de démarrage | ⏳ |
| 4.11 | Étude sur papier : rien à vérifier sur la plateforme ; relire le corrigé une fois les labs Helios (4.15 à 4.21) testés, pour que les choix décrits correspondent exactement aux configurations | ⏳ |
| 4.12 | `distance 200` dans OSPF et `distance eigrp 120 180` sur IOL ; `show ip ospf rib` (routes calculées mais non installées) ; absence de perte de la sonde IP SLA à 1 s pendant chaque bascule ; `max-metric router-lsa` et choix de l'anneau ; compteurs `Number of failures` de `show ip sla statistics` | ⏳ |
| 4.13 | BFD sur IOL (`bfd interval`, `bfd all-interfaces`, `fall-over bfd`) ; interface IOL qui reste up quand l'autre côté est arrêté ; syntaxe `fast-reroute per-prefix enable prefix-priority low` et `show ip route repair-paths` ; `bgp additional-paths install` et `bgp advertise-best-external` (affichage `backup/repair`) ; HSRP `timers msec` et `preempt delay` ; IP SLA `udp-jitter … num-packets 1000 interval 20` et compteur de pertes | ⏳ |
| 4.14 | Étude sur papier : vérifier dans la documentation Catalyst SD-WAN récente les valeurs par défaut citées (BFD 1 s, `app-route poll-interval` 10 min), le comportement d'AAR sans transport conforme, la disponibilité des groupes de configuration et de Cloud OnRamp for SaaS dans la version visée | ⏳ |
| 4.15 | Topologie Helios (14 IOL, 3 VPCS, Ubuntu) : démarrage complet et convergence de toutes les couches ; création automatique du VLAN 11 par `switchport access vlan` ; message `%NHRP-3-PAKERROR` pour une authentification NHRP différente ; affichage des ports de frontière MST entre deux régions ; `Port-channel2` créé automatiquement ; journaux `NOVALIDKEY` d'OSPF | ⏳ |
| 4.16 | Rejet d'une route VPN par l'AS-path sans `as-override` (message de `debug ip bgp updates`) ; NAT non appliquée au trafic émis par le routeur (sonde IP SLA depuis une loopback) ; comportement EIGRP sur DMVPN sans `ip nhrp map multicast dynamic` sur un hub (`retry limit exceeded`) ; `ip pim rp-candidate … group-list` et mappage BSR ; route par défaut IPv6 apprise de BGP et `default-information originate` OSPFv3 ; rsyslog sur AUTO | ⏳ |
| 4.17 | Trou noir MPLS sans `mpls ip` sur un lien PE–PE directement connecté (étiquette implicite, paquets étiquetés refusés) ; `show policy-map multipoint Tunnel100` et groupe NHRP transmis à l'enregistrement ; message `HSRP-4-DUPADDR` entre deux groupes HSRPv2 ; métrique du résumé EIGRP selon la métrique d'amorçage (délai du tunnel GRE par défaut) ; ticket 9 masqué ou non selon l'état du ticket 4 | ⏳ |
| 4.18 | Étude sur papier : vérifier dans la documentation des fournisseurs de cloud l'ordre de sélection des chemins cité (préfixe le plus long, puis interconnexion privée, puis AS-path) et les limites de préfixes ; correspondance DSCP/WMM selon la version du contrôleur Wi-Fi | ⏳ |
| 4.19 | Construction complète des couches de la partie 1 depuis le socle (temps réel nécessaire, ordre conseillé) ; profil IKEv2 des hubs sans `match fvrf` et des agences avec ; route `100.64.0.0/16` du socle suffisante pour l'underlay des hubs avant BGP ; résumé EIGRP `10.0.0.0/8` redistribué dans OSPF sans la ligne `deny 6` ; HSRPv2 sur SVI IOL-L2 en mode L3 | ⏳ |
| 4.20 | Ordre `vrf forwarding` / `ip address` dans une configuration de démarrage IOL ; `redistribute bgp` dans EIGRP nommé (route par défaut eBGP seulement) ; `ip nhrp map group … service-policy` et `show policy-map multipoint` ; flux `ping 239.10.10.10 source Vlan20` sur IOL-L2 en mode L3 ; voisin BGP IPv6 activé par défaut en IPv4 ; Flexible NetFlow et applet EEM sur IOL ; `login authentication CONSOLE` avec `aaa authentication login CONSOLE none` | ⏳ |
| 4.21 | Message CDP d'incohérence de VLAN natif sur IOL-L2 ; HSRPv1 et HSRPv2 dans le même VLAN (deux actifs) ; refus d'une proposition IPsec AES-128 contre AES-256 avec IKEv2 établi ; chaîne de clés OSPF HMAC-SHA-1 face à HMAC-SHA-256 ; test de résilience (coupure d'`Ethernet0/0` de R1) : bascule de la route par défaut OSPF de R1 vers R2 et retour du trafic traduit par ISP2 | ⏳ |

## Fil rouge

| Étape | Point | État |
|---|---|---|
| NC.02 | Temps de bascule à l'arrêt complet d'un cœur (moins de 10 s) | ⏳ |
| NC.02 | Relais DHCP des cœurs avec l'option 82 désactivée sur l'accès | ⏳ |
| NC.03 | 19 nœuds simultanés sur le serveur (RAM, CPU) | ⏳ |
| NC.03 | Port LACP passif des deux côtés affiché `(I)` ; blocage PVID sur le défaut de VLAN natif | ⏳ |
| NC.03 | Perte de la route par défaut de Lyon si la zone 1 passe en *stub* avant la liaison louée | ⏳ |
| NC.04 | 22 nœuds simultanés ; MED comparé par ISP1 ; `default-information originate` non déclenché par un défaut appris d'OSPF | ⏳ |
| NC.05 | 29 nœuds simultanés ; câblage EVE de l'ASAv (index 0 = `Management0/0`, donc `Gi0/0` = 2e carte : vaut aussi pour 3.01 et 3.02) ; adjacence OSPF ASA–IOL en *broadcast* ; résumé EIGRP `10.0.0.0/8` créé à partir du seul réseau du tunnel ; `offset-list` appliquée au résumé ; ACL `WAN-ENTRANT` sans `permit gre` avec la protection IPsec sur IOS-XE ; raccourcis NHRP entre ISP1 et ISP2 ; délai de bascule de R11 | ⏳ |
| NC.06 | 32 nœuds dont ISE (RAM, CPU) ; résolution de `ise.netcorp.lab` par le serveur DNS d'IOS d'ISP1 (y compris inverse) pendant l'installation d'ISE ; NAD ISE déclarés par sous-réseau ; 802.1X et MAB sur IOL-L2 (EAPOL dans les ponts EVE, VLAN dynamique, *critical VLAN*, `authentication open`) ; autorisation des commandes de l'ASA par ISE ; compteurs CoPP sur IOL ; NAT `vrf` et route `ip route vrf … Ethernet0/0 <saut>` sur IOL | ⏳ |
| NC.07 | 38 nœuds ; `ip nat inside source static network` et `ip nat outside source static network` simultanés sur IOL ; traduction du trafic émis par GRE-RTR1 lui-même (TACACS+ vers `10.31.30.20`, journaux) ; connexions SSH vers GRE-RTR1 depuis Lyon (source traduite ou non pour le trafic destiné au routeur) ; résumé EIGRP `10.2.0.0/16` construit à partir de routes externes ; rejet des routes externes en cas d'identifiant EIGRP identique (message éventuel) ; `match tag 100 200` | ⏳ |
| NC.08 | 46 nœuds (~70 Go avec ISE) ; `summary-address … tag` et `redistribute direct` dans OSPF en VRF sur NX-OS ; route par défaut OSPF vers BGP avec `default-information originate` ; `logging source-interface` et `ntp source-interface` sur une loopback de VRF ; affichage de l'étiquette des routes BGP sur NX-OS ; réponse IOS à une requête SNMPv3 `authNoPriv` pour un groupe `priv` ; `logging origin-id hostname` dans le format reçu par rsyslog ; noms des interfaces de l'image Ubuntu Server (ordre e0, e1) | ⏳ |
| NC.09 | 49 nœuds ; `network 10.8.0.0 mask 255.248.0.0` sur la route de rejet de `summary-address` (présente dans la table ?) ; `redistribute ospf 1 match internal external 1 external 2` vers BGP (réseaux connectés inclus) ; nombre réel de préfixes annoncés par Paris ; `bfd` et `fall-over bfd` entre IOL ; réponse ICMP d'un PE directement relié (sauts du `traceroute`) ; `redistribute bgp` vers EIGRP avec `set metric` dans la *route-map* | ⏳ |
| NC.10 | 49 nœuds, PAR-SUP1 à 8 Go ; `inputs.snmp` de Telegraf en SNMPv3 avec OID numériques (étiquettes de table, `inherit_tags`) ; test Jinja `select('in', …)` et fonction `now()` dans le rapport ; format de `show snmp user` (« User name: ») sur IOL ; état OSPF exact affiché par NX-OS avec une MTU différente ; insertion `access-list … line 2` sur ASAv | ⏳ |

## Parcours Métier

| Module | Point | État |
|---|---|---|
| M.01 | Découverte : CDP actif par défaut sur IOL (voisins RTR-SIEGE/ISP1 et entre switchs) ; adresse annoncée par CDP pour un switch L3 à plusieurs SVI ; identifiant client DHCP des VPCS (`01` + MAC) dans `show ip dhcp binding` ; numéro de série (`Processor board ID`) dans `show version` d'IOL ; `decouverte.py` avec Netmiko `cisco_ios_telnet` (connexion, `enable`, invite) ; noms d'interfaces d'ADMIN (ens3/ens4) ; NetBox : `ipam.ip_ranges` filtrés par `start_address`/`end_address` dans `peupler_netbox.py`, onglets *IP Ranges* et *Trace* | ⏳ |
| M.02 | `copy running-config unix:…` et `configure replace unix:… force` / `list` sur IOL (sortie, retour arrière des lignes `ip ospf` et `crypto`) ; remplacement d'une route statique existante par la même avec `track 1` (une seule ligne attendue) ; invite de suppression des traductions à la suppression de `ip nat inside source list …` ; interface IOL d'en face qui reste `up` après `shutdown` côté ISP1 ; délai réel de bascule (30 à 45 s) et de retour (60 s) ; coût OSPF du tunnel (bande passante par défaut des `Tunnel` sur IOL) ; VPCS `ping … -t` ; masques de `photo.py` suffisants pour une comparaison vide sans changement ; `show archive config differences` sans `archive` configuré | ⏳ |
| M.03 | `Can't find dhcp server` de VPCS et compteurs de `show ip dhcp pool` quand tout le pool est exclu ; comportement des baux existants (NAK au renouvellement ?) après exclusion de leurs adresses ; message d'IOS quand on modifie une opération IP SLA programmée (suppression et recréation obligatoires) ; `traceroute` IOS : `!H` renvoyé par ISP1 sans route ; `show interfaces trunk` avec `allowed vlan 10,20,99` ; mode spanning-tree par défaut d'IOL-L2 (PVST+ ou Rapid PVST+) et réélection de la racine à la réactivation du VLAN 10 ; `ecarts.py` : forme réelle de `show running-config` sur IOL (numéros de séquence des ACL, `password 0`, `encr`, lignes par défaut) et absence de faux écarts ; contournement 1.1.1.0/24 par le tunnel et ISP2 | ⏳ |
