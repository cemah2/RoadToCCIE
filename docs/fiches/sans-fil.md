# Fiche · Sans-fil (RF, 802.11, sécurité, 9800)

> Retour à [l'index des fiches](README.md).

## L'essentiel

- **RF** : 2,4 GHz (3 canaux sans recouvrement : 1, 6, 11 ; portée, interférences) ; 5 GHz (canaux de 20 MHz nombreux, DFS sur certains, agrégation 40/80/160 MHz) ; 6 GHz (Wi-Fi 6E/7). dBm (puissance absolue : 0 dBm = 1 mW, +3 dB = ×2, +10 dB = ×10), dBi (gain d'antenne), RSSI (−67 dBm cible pour la voix), SNR (> 25 dB), bruit (~ −95 dBm).
- Normes : 802.11a/b/g/n (Wi-Fi 4)/ac (Wi-Fi 5, 5 GHz seul)/ax (Wi-Fi 6/6E : OFDMA, BSS coloring)/be (Wi-Fi 7). Débit réel ≈ moitié du débit nominal, partagé entre les clients de la cellule (*airtime*).
- Trames : gestion (**beacon**, probe, authentication, association, deauthentication), contrôle (RTS/CTS, ACK), données ; SSID, **BSSID** (MAC de la radio), ESS (plusieurs AP, même SSID) ; canal et puissance par AP (RRM sur contrôleur).
- Sécurité : WEP/WPA (morts), **WPA2** (AES-CCMP ; Personal PSK avec 4-way handshake, Enterprise 802.1X/EAP), **WPA3** (SAE à la place de la PSK, PMF obligatoire, 192 bits en Enterprise, OWE pour l'ouvert chiffré) ; mode de transition WPA2/WPA3. EAP : PEAP-MSCHAPv2 (mot de passe), EAP-TLS (certificats, le mieux).
- Architectures : **autonome** (chaque AP est seul), **contrôleur** (AP légers en CAPWAP, UDP 5246 contrôle / 5247 données ; trafic central ou local en FlexConnect), **cloud** (Meraki), **embarqué** (EWC sur Catalyst 9100). Découverte du WLC : DHCP option 43, DNS `CISCO-CAPWAP-CONTROLLER`, broadcast, *priming*.
- Catalyst **9800** : modèle à **tags** : *policy tag* (WLAN profile ↔ policy profile : VLAN, QoS, AAA, central/local switching), *site tag* (local/FlexConnect, AP join profile), *RF tag* (profils RF 2,4/5/6 GHz) ; un AP reçoit les trois tags. Interface de gestion sans fil (WMI), HA SSO, **itinérance** intra/inter-contrôleur (mobility group), **ancre invités** (anchor/foreign, trafic tunnelé vers la DMZ).
- Itinérance : décidée par le **client** ; 802.11r (FT, pré-authentification rapide), 802.11k (liste de voisins), 802.11v (suggestion de transition) ; seuil RSSI et puissance des AP pour éviter les clients « collants ».
- Conception : couverture (−67 dBm partout pour la voix, recouvrement 15–20 % des cellules), capacité (nombre de clients par AP, pas seulement la surface), plan de canaux alterné, puissance modérée, site survey avant/après.

## Modèle (9800, CLI minimale)

```
wlan WLAN-ENTREPRISE 1 Entreprise
 security wpa wpa2
 security wpa wpa2 ciphers aes
 security wpa akm dot1x
 security dot1x authentication-list AAA-ISE
 no shutdown
wireless profile policy POL-ENTREPRISE
 vlan 110
 no shutdown
wireless tag policy TAG-POL-SIEGE
 wlan WLAN-ENTREPRISE policy POL-ENTREPRISE
wireless tag site TAG-SITE-SIEGE
 local-site                    ! ou no local-site + flex profile pour FlexConnect
ap aabb.ccdd.eeff
 policy-tag TAG-POL-SIEGE
 site-tag TAG-SITE-SIEGE
```

Côté switch : port de l'AP en **trunk** (FlexConnect, VLAN natif = management) ou en **access** (mode central, le VLAN client est côté WLC) ; `power inline` ; DHCP option 43 (`option 43 hex f104<IP WLC en hex>`) ou DNS.

## Vérifier

| Commande (9800) | Bon signe |
|---|---|
| `show ap summary` / `show ap tag summary` | AP `Registered`, les trois tags attendus (pas `default-*` par erreur) |
| `show wlan summary` / `show wireless tag policy detailed TAG` | WLAN `UP`, mappé dans le policy tag |
| `show wireless client summary` / `show wireless client mac-address X detail` | état `Run`, VLAN, méthode d'authentification, RSSI/SNR, AP |
| `show ap name AP1 config general` | mode, tags, adresse IP, canal/puissance |
| `show ap dot11 5ghz summary` | canaux non superposés entre voisins, puissance raisonnable |
| `show wireless mobility summary` | pairs de mobilité `UP` |
| `show logging` / `show ap name AP1 wlan dot11 24ghz` | erreurs de join (certificat, horloge), clients |
| Client (Linux) | `iw dev wlan0 link` (RSSI, débit), `wpa_cli status`, capture 802.11 en mode moniteur |

## Dépanner en cinq questions

1. **AP ne joint pas le WLC ?** Découverte (option 43/DNS), horloge/certificat (`show clock`, journaux CAPWAP), VLAN/trunk du port, MTU CAPWAP, pays non configuré sur le WLC.
2. **SSID invisible ?** WLAN `shutdown`, pas dans le policy tag de l'AP, radio désactivée, bande non activée, `broadcast-ssid` off.
3. **Associé mais pas d'adresse IP ?** VLAN du policy profile inexistant sur le WLC/switch, trunk de l'AP en FlexConnect, DHCP/relais, client bloqué en `IP Learn`.
4. **Authentification 802.1X échoue ?** Secret RADIUS, méthode EAP côté client, certificat du serveur non approuvé, AAA list non liée au WLAN.
5. **Débit faible / coupures en se déplaçant ?** Interférences (canaux co-canaux), puissance trop forte (clients collants), 2,4 GHz saturé, itinérance lente sans 802.11r/k/v, trop de clients par AP.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [1.18 · Réseaux sans fil : notions RF et contrôleur 9800-CL](../../tome-1-ccna/1.18-sans-fil/)
- [1.26 · Principes du sans-fil : RF, trames 802.11, sécurité WPA2/WPA3 et plan de canaux](../../tome-1-ccna/1.26-principes-sans-fil/)
- [2.34 · Sans-fil avancé : WPA3, itinérance entre contrôleurs, ancre invités et FlexConnect](../../tome-2-ccnp/2.34-sans-fil-9800/)
<!-- labgen:fiche-labs:end -->
