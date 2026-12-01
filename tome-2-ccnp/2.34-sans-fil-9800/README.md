# Lab 2.34 · Sans-fil avancé : WPA3, itinérance entre contrôleurs, ancre invités et FlexConnect

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h |
| **Blueprint** | Hors ENCOR v1.2 (le sans-fil est passé dans la filière CCNP Wireless), mais indispensable en entreprise |
| **Prérequis** | Lab 1.18 (notions RF, premier WLAN sur 9800-CL), lab 2.32 (802.1X) |
| **Technologies** | Catalyst 9800-CL, WPA2-Entreprise et 802.11r (FT), PMF (802.11w), WPA3-Personnel (SAE) en transition, WPA3 Enhanced Open (OWE), surcharge AAA (*aaa-override*) et VLAN par RADIUS, groupes de mobilité, itinérance L2 et L3, ancre invités, FlexConnect (profil *flex*, commutation locale), étiquettes et association des bornes |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Catalyst 9800-CL · WPA2-Entreprise et 802.11r (FT) · PMF (802.11w) · WPA3-Personnel (SAE) en transition · WPA3 Enhanced Open (OWE) · surcharge AAA (*aaa-override*) et VLAN par RADIUS · groupes de mobilité · itinérance L2 et L3 · ancre invités · FlexConnect (profil *flex*, commutation locale) · étiquettes et association des bornes
> - **Points du blueprint** : Hors ENCOR v1.2 (le sans-fil est passé dans la filière CCNP Wireless), mais indispensable en entreprise
> - **Avant de commencer** : Lab 1.18 (notions RF, premier WLAN sur 9800-CL), lab 2.32 (802.1X)
> - **Au programme** : 14 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 35 min · P2 ≈ 1 h 10 · P3 ≈ 15 min · P4 ≈ 35 min · P5 ≈ 35 min · P6 ≈ 35 min · P7 ≈ 15 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Sans-fil](../../docs/fiches/sans-fil.md) · [Accès sécurisé et AAA](../../docs/fiches/aaa.md) · [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [Tunnels et transition IPv6](../../docs/fiches/ipv6.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

NetCorp déploie le Wi-Fi sur ses deux sièges, avec un contrôleur par site, et dans sa future agence de Bordeaux. L'architecte a fixé les règles :

- le personnel se connecte avec son compte (802.1X), et la direction est placée dans son propre VLAN par le serveur RADIUS ;
- les objets connectés (Lyon) utilisent une clé partagée, en WPA3 quand ils le savent ;
- les invités ont un réseau chiffré sans mot de passe, et **tout** leur trafic, quel que soit le site, sort à Lyon (contrôleur d'ancrage) ;
- les deux contrôleurs forment un groupe de mobilité ;
- à Bordeaux, il n'y aura pas de contrôleur : les bornes seront pilotées depuis Lyon, mais le trafic restera local (FlexConnect).

> **Limite du lab** : comme au lab 1.18, EVE-NG n'émule ni bornes ni clients Wi-Fi. Tu prépares et vérifies les contrôleurs, le tunnel de mobilité et le serveur RADIUS ; le comportement des clients se raisonne sur papier.

## Objectifs

- Choisir et configurer le bon niveau de sécurité pour chaque population (WPA2, WPA3, OWE, PMF, FT).
- Faire attribuer un VLAN par le serveur RADIUS.
- Monter un groupe de mobilité entre deux contrôleurs et comprendre l'itinérance L2 et L3.
- Ancrer les invités sur un contrôleur.
- Préparer une agence en FlexConnect.

## Topologie

![Topologie du lab 2.34](topology.svg)

<!-- labgen:resources:start -->
**4 nœuds** : 1 × Linux Lubuntu 20.04 (bureau), 1 × Routeur IOL-XE 17.15, 2 × Catalyst 9800-CL (contrôleur Wi-Fi)  
**RAM estimée** : ~18.1 Go · Fichier EVE : [`eve/Lab-2-34-Sans-fil-9800.zip`](eve/Lab-2-34-Sans-fil-9800.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **LNX1** | e0 | `10.1.30.20/24` | R1 e0/2 |
| **LNX1** | e1 | - | INTERNET (réseau) |
| **R1** | Ethernet0/0 | - | WLC1 Gi2 |
| **R1** | Ethernet0/0.20 | `10.1.20.254/24` | Lyon VLAN 20 USERS |
| **R1** | Ethernet0/0.21 | `10.1.21.254/24` | Lyon VLAN 21 DIRECTION |
| **R1** | Ethernet0/0.50 | `10.1.50.254/24` | Lyon VLAN 50 INVITES (ancre) |
| **R1** | Ethernet0/0.60 | `10.1.60.254/24` | Lyon VLAN 60 IOT |
| **R1** | Ethernet0/0.99 | `10.1.99.254/24` | Lyon VLAN 99 MGMT |
| **R1** | Ethernet0/1 | - | WLC2 Gi2 |
| **R1** | Ethernet0/1.20 | `10.2.20.254/24` | Paris VLAN 20 USERS |
| **R1** | Ethernet0/1.21 | `10.2.21.254/24` | Paris VLAN 21 DIRECTION |
| **R1** | Ethernet0/1.99 | `10.2.99.254/24` | Paris VLAN 99 MGMT |
| **R1** | Ethernet0/2 | `10.1.30.254/24` | LNX1 e0 |
| **WLC1** | GigabitEthernet2 | - | R1 e0/0 |
| **WLC1** | Vlan99 | `10.1.99.10/24` | Gestion sans fil (Lyon) |
| **WLC2** | GigabitEthernet2 | - | R1 e0/1 |
| **WLC2** | Vlan99 | `10.2.99.10/24` | Gestion sans fil (Paris) |
<!-- labgen:addressing:end -->

## Mise en place

1. Il faut l'image du 9800-CL (voir le lab 1.18) et environ **20 Go de RAM** libres (deux contrôleurs de 8 Go).
2. Importe `eve/Lab-2-34-Sans-fil-9800.zip` et démarre tous les nœuds. Les contrôleurs s'installent au premier démarrage (10 à 15 minutes).
3. Sur chaque contrôleur, refuse l'assistant initial (`no`), puis colle son socle : [`WLC1.cfg`](configs/initial/WLC1.cfg) et [`WLC2.cfg`](configs/initial/WLC2.cfg). Tape ensuite la commande de certificat indiquée dans le socle.
4. Prépare LNX1 avec le script [`preparation-lnx1.sh`](configs/solution/LNX1/preparation-lnx1.sh) (réseau, FreeRADIUS, comptes `alice` / `Alice!Wifi` et `diane` / `Diane!Wifi`).

## Règles

| WLAN | ID | SSID | Sécurité | Profil de politique | Contrôleurs |
|---|---|---|---|---|---|
| Personnel | 1 | `NETCORP-STAFF` | WPA2-Entreprise, 802.11r, PMF facultatif | VLAN 20, VLAN RADIUS accepté | WLC1 et WLC2 |
| Objets | 2 | `NETCORP-IOT` | WPA2/WPA3-Personnel (PSK + SAE), clé `Objets!Connectes2026`, PMF facultatif | VLAN 60 | WLC1 |
| Invités | 3 | `NETCORP-INVITES` | WPA3 Enhanced Open (OWE), PMF obligatoire | Ancré sur WLC1, VLAN 50 | WLC1 (ancre) et WLC2 |

| Élément | Valeur |
|---|---|
| RADIUS | LNX1 `10.1.30.20`, clé `Radius!2026`, groupe `RAD-WIFI`, liste 802.1X `AUTH-WIFI`, source `Vlan99` |
| Groupe de mobilité | `NETCORP` ; adresses MAC de mobilité : WLC1 `001e.bd01.0001`, WLC2 `001e.bd02.0002` |
| Étiquettes | Lyon : `PT-LYON`, `ST-LYON` ; Paris : `PT-PARIS`, `ST-PARIS` ; Bordeaux : `PT-BORDEAUX`, `ST-BORDEAUX` |
| Bornes attendues | `00a2.eeb1.0001` (Lyon), `00a2.eeb1.0201` (Paris), `00a2.eeb1.0101` (Bordeaux) |
| Bordeaux | FlexConnect, VLAN natif 99, personnel dans le VLAN local `USERS` (20), DHCP local |

## Tâches

### Partie 1 : socle et RADIUS

**Tâche 1.** Vérifie sur chaque contrôleur l'interface de gestion sans fil (`show wireless interface summary`) et le certificat (`show wireless management trustpoint`). Pourquoi un 9800-CL a-t-il besoin d'un certificat auto-signé, alors qu'un 9800 matériel en a un d'usine ?

**Tâche 2.** Sur les deux contrôleurs, déclare le serveur RADIUS, le groupe et la liste 802.1X. Teste `alice` puis `diane` avec `test aaa`. Quels attributs reçois-tu pour `diane` ?

### Partie 2 : la sécurité des WLAN

**Tâche 3.** Crée le WLAN du personnel sur les deux contrôleurs, avec 802.11r. Pourquoi son nom, son SSID, son numéro et sa sécurité doivent-ils être identiques sur les deux contrôleurs ?

**Tâche 4.** Crée le WLAN des objets sur WLC1, en mode de transition WPA2/WPA3. Pourquoi la transition ? Quel risque garde-t-on ?

**Tâche 5.** Crée le WLAN des invités sur les deux contrôleurs, en OWE. Qu'apporte OWE par rapport à un réseau ouvert ? Et par rapport à une clé affichée à l'accueil ?

**Tâche 6.** *(Papier)* Complète : SAE, OWE, PMF, 802.11r, 802.11k, 802.11v, WPA3-Entreprise 192 bits. Pour chacun, que protège-t-il ou qu'améliore-t-il ?

### Partie 3 : politiques et VLAN dynamiques

**Tâche 7.** Crée les profils de politique et les étiquettes de Lyon et de Paris (sans les invités pour l'instant). Associe les bornes attendues. Pour `diane`, dans quel VLAN arrivera-t-elle ? Que faut-il pour que cela fonctionne aussi à Paris ?

### Partie 4 : la mobilité

**Tâche 8.** Configure le groupe de mobilité sur les deux contrôleurs. Vérifie avec `show wireless mobility summary`. Quels ports et protocoles le tunnel de mobilité utilise-t-il ?

**Tâche 9.** *(Papier)* Un employé connecté à une borne de WLC1 passe sur une borne de WLC2. Ses deux VLAN 20 sont des sous-réseaux différents (`10.1.20.0/24` et `10.2.20.0/24`). Que se passe-t-il ? Quels rôles jouent WLC1 et WLC2 ? Qu'apporte 802.11r ?

### Partie 5 : l'ancre invités

**Tâche 10.** Sur WLC1, crée le profil `PP-INVITES-ANCRE` (WLC1 est sa propre ancre, VLAN 50) et ajoute-le à `PT-LYON`. Sur WLC2, crée `PP-INVITES` ancré sur WLC1, et ajoute-le à `PT-PARIS`. Vérifie la configuration d'ancrage des deux côtés.

**Tâche 11.** *(Papier)* Pourquoi ancrer les invités ? Comment circule le trafic d'un invité de Paris ? Que doit-on filtrer sur le VLAN 50 ?

### Partie 6 : l'agence en FlexConnect

**Tâche 12.** Sur WLC1, crée le profil *flex* `FP-BORDEAUX`, le profil de politique `PP-STAFF-FLEX` (commutation et DHCP locaux), l'étiquette de site `ST-BORDEAUX` (pas un site local) et l'étiquette de politique `PT-BORDEAUX`. Associe la borne de Bordeaux.

**Tâche 13.** *(Papier)* La liaison WAN entre Bordeaux et Lyon tombe. Que deviennent les clients déjà connectés ? Les nouveaux ? Que faudrait-il pour que les nouveaux puissent encore s'authentifier ?

### Partie 7 : pour aller plus loin sur papier

**Tâche 14.** *(Papier)* Explique comment une borne trouve son contrôleur (option DHCP 43, DNS `CISCO-CAPWAP-CONTROLLER`, diffusion). Que font DCA, TPC et CHD (RRM) ? Différence entre la redondance N+1 et la haute disponibilité SSO ?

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
> - **VLAN et trunks** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Un port en `switchport mode dynamic auto` des deux côtés ne formera **jamais** de trunk : au moins un côté doit être `desirable` ou `trunk`. Vérifie avec `show interfaces trunk`, pas seulement `show vlan`.
>   - Le VLAN natif doit être identique aux deux extrémités d'un trunk (`%CDP-4-NATIVE_VLAN_MISMATCH`) ; sinon le trafic non étiqueté change de VLAN en silence.
>   - Un VLAN qui n'existe pas dans la base du switch n'est pas transporté même s'il est autorisé sur le trunk : `show vlan brief` avant `show interfaces trunk`.
>   - `switchport trunk allowed vlan 10` **remplace** la liste ; pour ajouter, c'est `allowed vlan add 10`. Erreur classique qui coupe tous les autres VLAN.
> - **Tunnels et transition IPv6** ([fiche](../../docs/fiches/ipv6.md))
>   - Tunnel 6in4 : `tunnel mode ipv6ip`, adresse IPv6 sur le tunnel, et une route IPv6 vers le tunnel ; la MTU est 1480, vérifie avec un ping de taille 1500 `df-bit`.
>   - NAT64 avec état : le préfixe `64:ff9b::/96` doit être **routé** vers le routeur NAT64 depuis le côté IPv6, et un DNS64 doit synthétiser les AAAA ; sans DNS64, seuls les accès par adresse IPv4 littérale fonctionnent.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `test aaa group RAD-WIFI diane Diane!Wifi new-code` (WLC1) | Authentifiée, avec `tunnel-private-group-id` 21 |
| `show wlan summary` (WLC1) | Trois WLAN `UP` : STAFF (`[WPA2][802.1x + FT]`), IOT (`[WPA2][WPA3][PSK][SAE]`), INVITES (`[WPA3][OWE]`) |
| `show wireless mobility summary` (WLC1) | WLC2 `10.2.99.10`, groupe `NETCORP`, état `Up` |
| `show wireless profile policy detailed PP-INVITES` (WLC2) | Ancre `10.1.99.10`, priorité 1 |
| `show wireless tag site detailed ST-BORDEAUX` (WLC1) | Profil *flex* `FP-BORDEAUX`, site non local |
| `show ap tag summary` (WLC1) | Aucune borne connectée (normal dans EVE) ; les associations statiques sont dans la configuration |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `test aaa group RAD-WIFI diane Diane!Wifi new-code` (WLC1) → Authentifiée, avec `tunnel-private-group-id` 21
> - [ ] `show wlan summary` (WLC1) → Trois WLAN `UP` : STAFF (`[WPA2][802.1x + FT]`), IOT (`[WPA2][WPA3][PSK][SAE]`), INVITES (`[WPA3][OWE]`)
> - [ ] `show wireless mobility summary` (WLC1) → WLC2 `10.2.99.10`, groupe `NETCORP`, état `Up`
> - [ ] `show wireless profile policy detailed PP-INVITES` (WLC2) → Ancre `10.1.99.10`, priorité 1
> - [ ] `show wireless tag site detailed ST-BORDEAUX` (WLC1) → Profil *flex* `FP-BORDEAUX`, site non local
> - [ ] `show ap tag summary` (WLC1) → Aucune borne connectée (normal dans EVE) ; les associations statiques sont dans la configuration
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Catalyst 9800-CL · WPA2-Entreprise et 802.11r (FT) · PMF (802.11w) · WPA3-Personnel (SAE) en transition · WPA3 Enhanced Open (OWE) · surcharge AAA (*aaa-override*) et VLAN par RADIUS · groupes de mobilité · itinérance L2 et L3 · ancre invités · FlexConnect (profil *flex*, commutation locale) · étiquettes et association des bornes.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 3 : la syntaxe de 802.11r</summary>

`security ft` active 802.11r ; l'AKM correspondante pour 802.1X est `security wpa akm ft dot1x`. On peut garder `security wpa akm dot1x` en plus pour les clients qui ne connaissent pas 802.11r (mode adaptatif selon les versions).
</details>

<details>
<summary>Tâche 10 : l'ancre</summary>

Dans le profil de politique : `mobility anchor <adresse> priority <n>` sur le contrôleur étranger, `mobility anchor` seul sur l'ancre. Le WLAN doit être configuré à l'identique sur les deux.
</details>

## Pour aller plus loin

- Avec une vraie borne Cisco (série 9100) reliée à EVE par un pont, rejoins WLC1 et observe un client.
- Remplace FreeRADIUS par ISE (lab 2.32) et attribue aussi une SGT aux employés.
- Ajoute un portail captif (authentification web centrale avec ISE) sur le WLAN invités.

## Questions d'entretien

1. Qu'est-ce que CAPWAP ? Quels ports ?
2. Différence entre itinérance L2 et L3 ?
3. Qu'apporte WPA3 par rapport à WPA2 ?
4. À quoi sert un contrôleur d'ancrage ?
5. Quand choisir FlexConnect plutôt que le mode local ?
6. Pourquoi le profil de politique est-il séparé du WLAN sur le 9800 ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [WLC1](configs/solution/WLC1.cfg) et [WLC2](configs/solution/WLC2.cfg).
