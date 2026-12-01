# Lab 1.18 · Réseaux sans fil : notions RF et contrôleur 9800-CL

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 3 h (1 h de notions, 2 h de contrôleur) |
| **Blueprint** | CCNA v2.0 1.5 (principes du sans-fil : bandes et canaux, RF, protocoles de sécurité, interférences), 2.2.b (ports des bornes) ; architectures et configuration d'un WLAN : hors CCNA v2.0, dans la filière CCNP Wireless |
| **Prérequis** | Labs 1.02 et 1.10 |
| **Technologies** | Bandes et canaux, décibels, normes 802.11, SSID et BSSID, architectures autonome, centralisée (CAPWAP) et cloud, modes des bornes, WPA2, WPA3, 802.1X, Catalyst 9800-CL : interface de gestion sans fil, WLAN, profils de politique, étiquettes, RADIUS, interface web |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Bandes et canaux · décibels · normes 802.11 · SSID et BSSID · architectures autonome · centralisée (CAPWAP) et cloud · modes des bornes · WPA2 · WPA3 · 802.1X · Catalyst 9800-CL : interface de gestion sans fil · WLAN · profils de politique · étiquettes · RADIUS · interface web
> - **Points du blueprint** : CCNA v2.0 1.5 (principes du sans-fil : bandes et canaux, RF, protocoles de sécurité, interférences), 2.2.b (ports des bornes) ; architectures et configuration d'un WLAN : hors CCNA v2.0, dans la filière CCNP Wireless
> - **Avant de commencer** : Labs 1.02 et 1.10
> - **Au programme** : 11 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 20 · P2 ≈ 35 min · P3 ≈ 1 h 05 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Sans-fil](../../docs/fiches/sans-fil.md) · [Accès sécurisé et AAA](../../docs/fiches/aaa.md) · [Conception et architecture](../../docs/fiches/conception.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

NetCorp veut un Wi-Fi d'entreprise : un réseau pour le personnel, authentifié par compte individuel, et un réseau invités isolé. Les bornes seront pilotées par un **contrôleur Cisco Catalyst 9800**. Avant l'arrivée des bornes, tu prépares le contrôleur et tu révises les notions radio qui te serviront pour le placement des bornes.

> **Limite du lab** : EVE-NG ne peut pas émuler de bornes ni de clients Wi-Fi. Tu configures et vérifies le contrôleur, mais aucun réseau ne sera réellement diffusé. La partie 1 se fait sur papier.

## Objectifs

- Raisonner en décibels et choisir des canaux sans recouvrement.
- Situer les normes 802.11 et les générations Wi-Fi.
- Comparer les architectures autonome, centralisée et cloud, et les modes des bornes.
- Choisir le bon niveau de sécurité : WPA2 ou WPA3, personnel ou entreprise.
- Configurer un Catalyst 9800 : WLAN, profils de politique, étiquettes, authentification 802.1X par RADIUS.
- Naviguer dans l'interface web du contrôleur.

## Topologie

![Topologie du lab 1.18](topology.svg)

<!-- labgen:resources:start -->
**4 nœuds** : 1 × Linux Lubuntu 20.04 (bureau), 1 × Routeur IOL-XE 17.15, 1 × Switch IOL-L2-XE 17.15, 1 × Catalyst 9800-CL (contrôleur Wi-Fi)  
**RAM estimée** : ~10.6 Go · Fichier EVE : [`eve/Lab-1-18-Sans-fil.zip`](eve/Lab-1-18-Sans-fil.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **LNX1** | e0 | `192.168.100.10/24` | R1 e0/1 |
| **LNX1** | e1 | - | INTERNET (réseau) |
| **R1** | Ethernet0/0 | - | SW1 e0/0 |
| **R1** | Ethernet0/0.10 | `192.168.10.254/24` | VLAN 10 STAFF (clients Wi-Fi internes) |
| **R1** | Ethernet0/0.30 | `192.168.30.254/24` | VLAN 30 INVITES (clients Wi-Fi invités) |
| **R1** | Ethernet0/0.99 | `192.168.99.254/24` | VLAN 99 MGMT-WIFI (contrôleur et bornes) |
| **R1** | Ethernet0/1 | `192.168.100.254/24` | LNX1 e0 |
| **SW1** | Ethernet0/0 | - | R1 e0/0 |
| **SW1** | Ethernet0/1 | - | WLC1 Gi2 |
| **WLC1** | GigabitEthernet2 | - | SW1 e0/1 |
| **WLC1** | Vlan99 | `192.168.99.10/24` | Interface de gestion sans fil |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| WLAN 1 | SSID `NETCORP-STAFF`, WPA2-Entreprise (802.1X), clients dans le VLAN 10 |
| WLAN 2 | SSID `NETCORP-INVITES`, WPA2-Personnel, clé `Bienvenue!2026`, clients dans le VLAN 30, isolés entre eux |
| Comptes Wi-Fi (RADIUS) | `alice` / `Alice!Wifi`, `bob` / `Bob!Wifi` |
| Contrôleur | `admin` / `Wifi!Lab2026` ; clé RADIUS `Radius!Lab` |

## Mise en place

1. **Image nécessaire** : le Catalyst 9800-CL n'est pas dans la liste des images de base. Télécharge l'ISO `C9800-CL-universalk9.<version>.iso` sur le site de Cisco (un compte Cisco suffit), dépose-la dans `/root/inbox` et lance `tools/prepare-eve-images.sh --inbox`. Si le nom du dossier créé diffère de `c9800cl-17.09.04a`, corrige-le dans `tools/eve-images.yaml` et régénère le lab (voir [installation](../../docs/installation-eve.md)).
2. Importe `eve/Lab-1-18-Sans-fil.zip`. Le contrôleur demande **4 vCPU et 8 Go de RAM**. Au premier démarrage, il s'installe depuis l'ISO puis redémarre : compte 10 à 15 minutes.
3. R1 est la passerelle des trois VLAN Wi-Fi et distribue les adresses des clients. SW1 transporte les VLAN jusqu'au contrôleur.
4. Prépare LNX1 (réseau, FreeRADIUS et comptes Wi-Fi) avec le script [`preparation-lnx1.sh`](configs/solution/LNX1/preparation-lnx1.sh), comme au lab 1.10. LNX1 te servira aussi de navigateur pour l'interface web du contrôleur.

## Tâches

### Partie 1 : notions radio (papier)

**Tâche 1. Les décibels.** Une borne émet à 20 dBm. Quelle est sa puissance en mW ? Que devient la puissance si on retire 3 dB ? 10 dB ? Un client reçoit le signal à −67 dBm avec un bruit de fond à −92 dBm : quel est le rapport signal sur bruit (SNR) ? Est-ce suffisant pour de la voix sur Wi-Fi ?

**Tâche 2. Les canaux.** Quels canaux utiliser en 2,4 GHz pour trois bornes voisines, et pourquoi ceux-là ? Quels sont les avantages de la bande de 5 GHz ? Qu'est-ce que le DFS ?

**Tâche 3. Les normes.** Complète le tableau :

| Norme | Nom commercial | Bandes | Débit théorique max |
|---|---|---|---|
| 802.11n | | | |
| 802.11ac | | | |
| 802.11ax | | | |
| 802.11be | | | |

**Tâche 4. Architectures.** Explique la différence entre une borne **autonome**, une borne **légère** pilotée par un contrôleur (CAPWAP) et une borne **cloud** (Meraki). Quels ports utilise CAPWAP ? Que signifient les modes *local* et *FlexConnect* ?

**Tâche 5. Sécurité.** Pour chacun de ces besoins, choisis le mode de sécurité et justifie : (a) le personnel, avec un compte par personne ; (b) les invités, avec une clé affichée à l'accueil ; (c) un café qui veut un Wi-Fi ouvert mais chiffré. Pourquoi WEP et WPA (TKIP) sont-ils à proscrire ?

### Partie 2 : mise en service du contrôleur

**Tâche 6.** Sur la console de WLC1, refuse l'assistant de configuration initiale. Configure : nom `WLC1`, domaine `netcorp.lab`, compte `admin` de niveau 15 et *enable secret*, VLAN 10, 30, 99 et 999, port `Gi2` en trunk (natif 999, VLAN 10, 30 et 99 autorisés), interface `Vlan99` en `192.168.99.10/24`, route par défaut vers R1. Vérifie que WLC1 pingue R1 et LNX1.

**Tâche 7.** Déclare `Vlan99` comme **interface de gestion sans fil** (celle avec laquelle les bornes établissent leur tunnel CAPWAP). Active l'interface web en HTTPS avec authentification locale. Depuis Firefox sur LNX1, connecte-toi à `https://192.168.99.10` et repère les menus *Configuration › Tags & Profiles*.

### Partie 3 : les WLAN

**Tâche 8.** Déclare le serveur RADIUS de LNX1 dans un groupe `RAD-WIFI`, puis une liste d'authentification 802.1X `AUTH-WIFI` qui l'utilise. Teste le compte `alice` depuis le contrôleur avec `test aaa`.

**Tâche 9.** Crée les deux WLAN du tableau (identifiants 1 et 2). Les invités ne doivent pas pouvoir communiquer entre eux.

**Tâche 10.** Un WLAN ne dit pas dans quel VLAN arrivent les clients : c'est le rôle du **profil de politique**. Crée `PP-STAFF` (VLAN 10) et `PP-INVITES` (VLAN 30). Associe chaque WLAN à son profil dans l'**étiquette de politique** `PT-NETCORP`, puis crée l'**étiquette de site** `ST-LYON`.

**Tâche 11.** La première borne arrivera avec l'adresse MAC `00a2.eeb1.0001`. Associe-lui à l'avance ses étiquettes : politique `PT-NETCORP`, site `ST-LYON`, RF par défaut. Vérifie l'ensemble dans l'interface web, puis sauvegarde.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Sans-fil** ([fiche](../../docs/fiches/sans-fil.md))
>   - Canaux 2,4 GHz : seuls 1, 6 et 11 ne se recouvrent pas ; deux AP voisins sur 1 et 3 se brouillent plus que deux AP sur le même canal (qui au moins se partagent le temps de parole).
>   - Un WLAN sur le 9800 n'émet qu'une fois associé à un *policy profile* dans un *policy tag* **et** si ce tag est appliqué à l'AP : le WLAN activé seul ne suffit pas.
>   - Les AP joignent le contrôleur en CAPWAP (UDP 5246/5247) : découverte par DHCP option 43, DNS `CISCO-CAPWAP-CONTROLLER`, ou broadcast local ; une horloge fausse sur le WLC invalide les certificats et les AP ne joignent pas.
>   - En mode central, le trafic client sort par le WLC (VLAN côté contrôleur) ; en FlexConnect local switching, par le trunk de l'AP : le VLAN doit exister sur le switch de l'AP.
>   - WPA3-SAE n'est pas compatible avec un client WPA2 seul : prévois le mode de transition (WPA2+WPA3) tant que des clients anciens existent, et PMF en `optional`.
>   - Une puissance d'émission maximale sur chaque AP **dégrade** l'itinérance : les clients restent collés à l'AP lointain ; ajuste puissance et seuil RSSI, pas seulement le nombre d'AP.
> - **Accès sécurisé et AAA** ([fiche](../../docs/fiches/aaa.md))
>   - SSH exige `hostname` + `ip domain-name` **avant** `crypto key generate rsa modulus 2048`, puis `login local` et `transport input ssh` sur les lignes VTY.
>   - `aaa new-model` change immédiatement l'authentification de **toutes** les lignes : garde une session ouverte et prépare `aaa authentication login default local` avant de le taper.
>   - La liste de méthodes `group tacacs+ local` ne bascule sur `local` que si le serveur est **injoignable**, pas si le mot de passe est refusé : un mauvais secret partagé = plus personne ne rentre.
>   - `enable secret` est hashé, `enable password` ne l'est pas ; et `service password-encryption` (type 7) se décode en une seconde : utilise les types 8 ou 9 (`algorithm-type scrypt`).
> - **Conception et architecture** ([fiche](../../docs/fiches/conception.md))
>   - Répondre avec une technologie avant d'avoir listé les **contraintes** (budget, compétences, continuité de service, croissance) : en module Design, la justification vaut plus que le choix.
>   - Oublier le plan de retour arrière et la fenêtre de maintenance dans une migration : une procédure sans critère de succès mesurable ni point de non-retour n'est pas une procédure.
>   - Une redondance qui partage un point unique (deux liens dans la même gaine, deux opérateurs sur le même dernier kilomètre, deux cœurs sur la même alimentation) n'est pas une redondance.
>   - Résumer les routes aux frontières **avant** de dessiner l'adressage : un plan d'adressage non hiérarchique rend tout résumé impossible après coup.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show wireless interface summary` | `Vlan99`, `192.168.99.10` comme interface de gestion sans fil |
| `test aaa group RAD-WIFI alice Alice!Wifi new-code` | `User successfully authenticated` |
| `show wlan summary` | Deux WLAN `UP` : `NETCORP-STAFF` (`[WPA2][802.1x][AES]`) et `NETCORP-INVITES` (`[WPA2][PSK][AES]`) |
| `show wireless tag policy detailed PT-NETCORP` | Les deux WLAN, chacun avec son profil de politique |
| `show wireless profile policy summary` | `PP-STAFF` et `PP-INVITES` en `ENABLED` |
| `show ap tag summary` | Aucune borne connectée (normal dans EVE), mais l'association statique de `00a2.eeb1.0001` dans la configuration |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show wireless interface summary` → `Vlan99`, `192.168.99.10` comme interface de gestion sans fil
> - [ ] `test aaa group RAD-WIFI alice Alice!Wifi new-code` → `User successfully authenticated`
> - [ ] `show wlan summary` → Deux WLAN `UP` : `NETCORP-STAFF` (`[WPA2][802.1x][AES]`) et `NETCORP-INVITES` (`[WPA2][PSK][AES]`)
> - [ ] `show wireless tag policy detailed PT-NETCORP` → Les deux WLAN, chacun avec son profil de politique
> - [ ] `show wireless profile policy summary` → `PP-STAFF` et `PP-INVITES` en `ENABLED`
> - [ ] `show ap tag summary` → Aucune borne connectée (normal dans EVE), mais l'association statique de `00a2.eeb1.0001` dans la configuration
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Bandes et canaux · décibels · normes 802.11 · SSID et BSSID · architectures autonome · centralisée (CAPWAP) et cloud · modes des bornes · WPA2 · WPA3 · 802.1X · Catalyst 9800-CL : interface de gestion sans fil · WLAN · profils de politique · étiquettes · RADIUS · interface web.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : les deux règles des décibels</summary>

+3 dB = puissance × 2 ; +10 dB = puissance × 10 (et l'inverse pour −3 et −10). 0 dBm = 1 mW. Le SNR est la différence entre le signal et le bruit, en dB. On vise au moins 25 dB pour la voix, avec un signal d'au moins −67 dBm.
</details>

<details>
<summary>Tâche 6 : refuser l'assistant</summary>

Au message `Would you like to enter the initial configuration dialog? [yes/no]`, réponds `no`. Les ports du 9800-CL sont des ports de switch : la configuration ressemble à celle d'un Catalyst, avec des SVI.
</details>

<details>
<summary>Tâches 9 et 10 : le modèle de configuration du 9800</summary>

**WLAN** (le SSID et sa sécurité) + **profil de politique** (VLAN, ACL, QoS) = liés dans une **étiquette de politique**. L'**étiquette de site** (mode local ou FlexConnect, profil de la borne) et l'**étiquette RF** (puissance, canaux) complètent la description. Chaque borne reçoit ses trois étiquettes.

Sécurité d'un WLAN : par défaut WPA2 + 802.1X. Pour une clé partagée, retire `security wpa akm dot1x`, puis définis la clé avec `security wpa psk set-key ascii 0 …` et active `security wpa akm psk`. Isolation des clients : `peer-blocking drop`.
</details>

## Pour aller plus loin

- Ajoute au WLAN du personnel le mode de transition **WPA3** (`security wpa wpa3`, `security wpa akm sae`) : quels clients pourront encore se connecter ?
- Remplace le WLAN invités par un **portail captif** (authentification web).
- Avec une vraie borne Cisco branchée sur ton réseau via Cloud0, observe la connexion CAPWAP au contrôleur (`show ap summary`).
- Le Wi-Fi d'entreprise avec ISE (attribution dynamique de VLAN, profilage) est traité au Tome 2.

## Questions d'entretien

1. Quelles différences entre les bandes de 2,4, 5 et 6 GHz ?
2. Qu'est-ce qu'un SSID, un BSSID et un ESSID ?
3. Quel est le rôle d'un contrôleur Wi-Fi ? Que transporte CAPWAP ?
4. WPA2-Personnel ou WPA2-Entreprise : lequel choisir en entreprise, et pourquoi ?
5. Qu'apporte WPA3 par rapport à WPA2 ?
6. Comment éviter les interférences entre bornes voisines en 2,4 GHz ?

## Solution

[SOLUTION.md](SOLUTION.md), [`configs/solution/WLC1.cfg`](configs/solution/WLC1.cfg) et le script de [LNX1](configs/solution/LNX1/preparation-lnx1.sh).
