# Lab 2.22 · IPsec avancé : VTI, IKEv2 et FlexVPN

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 3 h 30 |
| **Blueprint** | ENCOR v1.2 2.2.b (tunnels GRE et IPsec) ; thèmes IPsec du CCIE EI |
| **Prérequis** | Lab 1.14 (IPsec et VTI), labs 2.20 et 2.21 |
| **Technologies** | IKEv2 (propositions, politiques, *keyrings*, profils), *smart defaults*, AES-GCM, PFS, DPD, VTI statique, FlexVPN : *virtual-template* (VTI dynamique), identités FQDN, autorisation IKEv2 (`aaa authorization network`), attribution d'adresse et routage poussés par IKEv2 |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : IKEv2 (propositions, politiques, *keyrings*, profils) · *smart defaults* · AES-GCM · PFS · DPD · VTI statique · FlexVPN : *virtual-template* (VTI dynamique) · identités FQDN · autorisation IKEv2 (`aaa authorization network`) · attribution d'adresse et routage poussés par IKEv2
> - **Points du blueprint** : ENCOR v1.2 2.2.b (tunnels GRE et IPsec) ; thèmes IPsec du CCIE EI
> - **Avant de commencer** : Lab 1.14 (IPsec et VTI), labs 2.20 et 2.21
> - **Au programme** : 10 tâches, 7 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 25 · P2 ≈ 1 h 25 · P3 ≈ 40 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [IPsec, IKEv2 et VTI](../../docs/fiches/ipsec.md) · [Accès sécurisé et AAA](../../docs/fiches/aaa.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

NetCorp doit relier deux nouvelles agences et un partenaire. Pour le partenaire, un tunnel IPsec classique entre deux routeurs, avec des paramètres cryptographiques imposés par son équipe sécurité. Pour les agences, l'équipe veut tester **FlexVPN** : un seul modèle de configuration sur le siège, des agences identifiées par leur nom, et des routes distribuées par IKEv2 lui-même, sans protocole de routage.

## Objectifs

- Négocier précisément IKEv2 et IPsec (propositions, politiques, PFS, AES-GCM).
- Monter un VTI statique et router par-dessus.
- Construire un serveur FlexVPN avec un *virtual-template* et des clients FlexVPN.
- Distribuer adresses et routes par IKEv2.
- Lire et dépanner les SA IKEv2 et IPsec.

## Topologie

![Topologie du lab 2.22](topology.svg)

<!-- labgen:resources:start -->
**5 nœuds** : 4 × Routeur IOL-XE 17.15, 1 × Routeur opérateur (IOL-XE)  
**RAM estimée** : ~2.9 Go · Fichier EVE : [`eve/Lab-2-22-IPsec-FlexVPN.zip`](eve/Lab-2-22-IPsec-FlexVPN.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **HUB** | Ethernet0/1 | `100.64.0.2/30` | INET e0/0 |
| **HUB** | Loopback1 | `192.168.0.1/24` | LAN du siège |
| **HUB** | Loopback100 | `10.200.0.1/32` | Adresse des tunnels FlexVPN |
| **HUB** | Tunnel1 | `172.31.255.1/30` | VTI vers le partenaire |
| **INET** | Ethernet0/0 | `100.64.0.1/30` | HUB e0/1 |
| **INET** | Ethernet0/1 | `100.64.1.1/30` | BR1 e0/1 |
| **INET** | Ethernet0/2 | `100.64.2.1/30` | BR2 e0/1 |
| **INET** | Ethernet0/3 | `100.64.3.1/30` | PARTNER e0/1 |
| **BR1** | Ethernet0/1 | `100.64.1.2/30` | INET e0/1 |
| **BR1** | Loopback1 | `192.168.1.1/24` | LAN de l'agence 1 |
| **BR2** | Ethernet0/1 | `100.64.2.2/30` | INET e0/2 |
| **BR2** | Loopback1 | `192.168.2.1/24` | LAN de l'agence 2 |
| **PARTNER** | Ethernet0/1 | `100.64.3.2/30` | INET e0/3 |
| **PARTNER** | Loopback1 | `172.30.0.1/24` | LAN du partenaire |
| **PARTNER** | Tunnel1 | `172.31.255.2/30` | VTI vers NetCorp |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| VTI siège–partenaire | `172.31.255.0/30` (siège `.1`) |
| Tunnels FlexVPN | Siège : `10.200.0.1` (Loopback100) ; agences : adresse attribuée par le siège dans `10.200.0.11` à `10.200.0.50` |
| Identités IKEv2 | Siège `hub.netcorp.lab`, agences `br1.agences.netcorp.lab` et `br2.agences.netcorp.lab` |

## Mise en place

1. Importe `eve/Lab-2-22-IPsec-FlexVPN.zip` et démarre tous les nœuds.
2. Seul le transport est configuré (adresses publiques, routes par défaut vers INET).

## Règles

### Partenaire (imposé par son équipe sécurité)

| Paramètre | Valeur |
|---|---|
| IKE | IKEv2, AES-CBC 256, SHA-256, groupe DH 19 (ECP 256 bits), clé `Partenaire!2026` |
| IPsec | ESP AES-GCM 256, PFS groupe 19, mode tunnel |
| DPD | Toutes les 10 s à la demande, 3 essais |
| Routage | Statique : seul le LAN du siège (`192.168.0.0/24`) et celui du partenaire (`172.30.0.0/24`) passent |

### FlexVPN

- Clé partagée `Flex!Lab2026` ; le siège accepte toute agence dont l'identité se termine par `agences.netcorp.lab`.
- Le siège attribue les adresses de tunnel et annonce `192.168.0.0/16` aux agences ; chaque agence annonce son LAN.
- Aucun protocole de routage dynamique.

## Tâches

### Partie 1 : VTI statique avec le partenaire

**Tâche 1.** Configure IKEv2 sur le siège et le partenaire avec les paramètres imposés : proposition, politique, *keyring*, profil. Pourquoi faut-il une **politique** IKEv2 en plus de la proposition ?

**Tâche 2.** Configure le profil IPsec et le VTI des deux côtés, puis les routes statiques. Vérifie avec `show crypto ikev2 sa detailed` et `show crypto ipsec sa` : retrouve chaque paramètre négocié.

**Tâche 3.** *(Essai)* Sur le partenaire, remplace temporairement le groupe DH 19 par 14 dans la proposition. Que montre `debug crypto ikev2` ? Remets la bonne valeur.

**Tâche 4.** *(Papier)* Qu'apportent PFS et AES-GCM ? Pourquoi un VTI plutôt qu'une *crypto map* ?

### Partie 2 : FlexVPN

**Tâche 5.** Sur le siège : AAA, *pool* d'adresses, politique d'autorisation IKEv2 (adresses et routes), *keyring*, profil IKEv2 avec *virtual-template*, puis le *virtual-template* lui-même.

**Tâche 6.** Sur les agences : AAA, politique d'autorisation (routes), *keyring*, profil IKEv2 avec l'identité de l'agence, puis le tunnel avec une adresse négociée.

**Tâche 7.** Vérifie : quelle adresse de tunnel chaque agence a-t-elle reçue ? Quelles routes sont apparues sur le siège et sur les agences (`show ip route static`) ? Qu'est-ce qu'une interface `Virtual-Access` ?

**Tâche 8.** Depuis BR1, pingue `192.168.2.1 source Loopback1`. Par où passe le trafic ? *(Papier)* Que faudrait-il pour des tunnels directs entre agences, comme en DMVPN phase 3 ?

### Partie 3 : exploitation

**Tâche 9.** Coupe le lien INET–BR2 côté INET. Que fait DPD ? Combien de temps avant que le siège retire la route de BR2 ? Rétablis.

**Tâche 10.** *(Papier)* Quels sont les avantages de FlexVPN sur DMVPN ? Et ses limites ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **IPsec, IKEv2 et VTI** ([fiche](../../docs/fiches/ipsec.md))
>   - Une crypto map ne monte le tunnel qu'au premier paquet **intéressant** (ACL) : `show crypto isakmp sa` vide avant un ping n'est pas une panne.
>   - Les ACL de crypto map doivent être **miroirs** exacts des deux côtés ; un `any` d'un côté et un sous-réseau de l'autre = phase 2 échoue (`proxy identities not supported`).
>   - Le NAT s'applique avant IPsec : exclure le trafic VPN de l'ACL de NAT (`deny ip LAN-A LAN-B` en tête), sinon les paquets sont traduits et ne correspondent plus à l'ACL de chiffrement.
>   - VTI : le trafic est décidé par le **routage** (route statique ou IGP vers le tunnel), plus par une ACL ; oublier la route = tunnel up, rien ne passe.
>   - MTU : IPsec ajoute 50 à 73 octets ; mets `ip mtu 1400` et `ip tcp adjust-mss 1360` sur l'interface tunnel pour éviter la fragmentation et les sessions TCP figées.
>   - IKEv2 : `crypto ikev2 profile` doit référencer un `keyring` **et** préciser `match identity remote` ; une identité qui ne correspond pas (adresse vs FQDN) se traduit par `AUTH_FAIL` sans autre explication.
>   - Le `crypto ipsec profile` ne s'applique à l'interface tunnel qu'avec `tunnel protection ipsec profile` ; et `tunnel mode ipsec ipv4` pour une VTI (sinon GRE sur IPsec, 24 octets de plus).
> - **Accès sécurisé et AAA** ([fiche](../../docs/fiches/aaa.md))
>   - SSH exige `hostname` + `ip domain-name` **avant** `crypto key generate rsa modulus 2048`, puis `login local` et `transport input ssh` sur les lignes VTY.
>   - `aaa new-model` change immédiatement l'authentification de **toutes** les lignes : garde une session ouverte et prépare `aaa authentication login default local` avant de le taper.
>   - La liste de méthodes `group tacacs+ local` ne bascule sur `local` que si le serveur est **injoignable**, pas si le mot de passe est refusé : un mauvais secret partagé = plus personne ne rentre.
>   - `enable secret` est hashé, `enable password` ne l'est pas ; et `service password-encryption` (type 7) se décode en une seconde : utilise les types 8 ou 9 (`algorithm-type scrypt`).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show crypto ikev2 sa detailed` (HUB) | SA avec `100.64.3.2` : `Encr: AES-CBC, keysize: 256, PRF: SHA256, Hash: SHA256, DH Grp:19` |
| `show crypto ipsec sa interface Tunnel1` (HUB) | `esp-gcm 256`, `PFS (Y/N): Y, DH group: group19` |
| `show crypto session` (HUB) | Trois sessions `UP-ACTIVE` (partenaire, BR1, BR2) |
| `show ip route static` (HUB) | `192.168.1.0/24` et `192.168.2.0/24` via `Virtual-Access…` |
| `show ip route static` (BR1) | `192.168.0.0/16` via Tunnel0 ; `10.200.0.1/32` via Tunnel0 |
| `ping 172.30.0.1 source Loopback1` (HUB) | OK |
| `ping 192.168.2.1 source Loopback1` (BR1) | OK, par le siège |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show crypto ikev2 sa detailed` (HUB) → SA avec `100.64.3.2` : `Encr: AES-CBC, keysize: 256, PRF: SHA256, Hash: SHA256, DH Grp:19`
> - [ ] `show crypto ipsec sa interface Tunnel1` (HUB) → `esp-gcm 256`, `PFS (Y/N): Y, DH group: group19`
> - [ ] `show crypto session` (HUB) → Trois sessions `UP-ACTIVE` (partenaire, BR1, BR2)
> - [ ] `show ip route static` (HUB) → `192.168.1.0/24` et `192.168.2.0/24` via `Virtual-Access…`
> - [ ] `show ip route static` (BR1) → `192.168.0.0/16` via Tunnel0 ; `10.200.0.1/32` via Tunnel0
> - [ ] `ping 172.30.0.1 source Loopback1` (HUB) → OK
> - [ ] `ping 192.168.2.1 source Loopback1` (BR1) → OK, par le siège
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : IKEv2 (propositions, politiques, *keyrings*, profils) · *smart defaults* · AES-GCM · PFS · DPD · VTI statique · FlexVPN : *virtual-template* (VTI dynamique) · identités FQDN · autorisation IKEv2 (`aaa authorization network`) · attribution d'adresse et routage poussés par IKEv2.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : proposition et politique</summary>

La **proposition** décrit des algorithmes. La **politique** dit quelles propositions utiliser, selon l'adresse locale (ou la VRF). Sans politique, IOS utilise sa politique par défaut et ses *smart defaults*.
</details>

<details>
<summary>Tâche 5 : l'autorisation</summary>

`aaa authorization group psk list <liste> <politique>` dans le profil IKEv2 : la liste AAA locale et la politique d'autorisation IKEv2 du même nom fournissent ce que le siège envoie à l'agence (adresse, routes).
</details>

## Pour aller plus loin

- Remplace les clés partagées par des certificats (une autorité de certification sur le siège avec `crypto pki server`).
- Ajoute FlexVPN *spoke-to-spoke* (NHRP dans FlexVPN).
- Fais passer BGP dans les tunnels FlexVPN au lieu du routage par IKEv2.

## Questions d'entretien

1. Quelles sont les phases d'IKEv2 (IKE_SA_INIT, IKE_AUTH) ? Qu'est-ce qu'une *child SA* ?
2. Différence entre IKEv1 et IKEv2 ?
3. Qu'est-ce que PFS ?
4. VTI statique, VTI dynamique, *crypto map* : quand utiliser quoi ?
5. Comment FlexVPN distribue-t-il les routes sans protocole de routage ?
6. À quoi sert DPD ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [HUB](configs/solution/HUB.cfg), [BR1](configs/solution/BR1.cfg), [BR2](configs/solution/BR2.cfg) et [PARTNER](configs/solution/PARTNER.cfg).
