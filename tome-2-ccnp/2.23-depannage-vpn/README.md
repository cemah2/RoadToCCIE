# Lab 2.23 · Dépannage des VPN : DMVPN, NHRP, IKEv2 et IPsec

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 3 h |
| **Blueprint** | ENARSI v1.2 2.3 (DMVPN) ; ENCOR v1.2 2.2.b ; CCIE EI 3.3 |
| **Prérequis** | Lab 2.21 (même topologie) |
| **Technologies** | Méthode de dépannage par couches (transport, IKE, IPsec, NHRP, routage), `show dmvpn`, `show ip nhrp`, `show crypto ikev2 sa`, `show crypto ipsec sa`, `debug crypto ikev2`, `debug nhrp`, NAT-T forcé |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Méthode de dépannage par couches (transport, IKE, IPsec, NHRP, routage) · `show dmvpn` · `show ip nhrp` · `show crypto ikev2 sa` · `show crypto ipsec sa` · `debug crypto ikev2` · `debug nhrp` · NAT-T forcé
> - **Points du blueprint** : ENARSI v1.2 2.3 (DMVPN) ; ENCOR v1.2 2.2.b ; CCIE EI 3.3
> - **Avant de commencer** : Lab 2.21 (même topologie)
> - **Au programme** : 5 tests de validation, 6 questions d'entretien
> - **Fiches de révision** : [IPsec, IKEv2 et VTI](../../docs/fiches/ipsec.md) · [GRE et DMVPN](../../docs/fiches/dmvpn.md) · [Méthode de dépannage](../../docs/fiches/depannage.md) · [NAT / PAT](../../docs/fiches/nat.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le DMVPN du lab 2.21 a été déployé par un prestataire. Le lundi matin, cinq tickets attendent l'équipe réseau. Tu dois les résoudre l'un après l'autre, en documentant pour chacun : le symptôme, la commande qui a permis d'isoler la panne, la cause et la correction.

## Topologie

![Topologie du lab 2.23](topology.svg)

<!-- labgen:resources:start -->
**5 nœuds** : 4 × Routeur IOL-XE 17.15, 1 × Routeur opérateur (IOL-XE)  
**RAM estimée** : ~2.9 Go · Fichier EVE : [`eve/Lab-2-23-Depannage-VPN.zip`](eve/Lab-2-23-Depannage-VPN.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **HUB** | Ethernet0/1 | `100.64.0.2/30` | INET e0/0 |
| **HUB** | Loopback1 | `192.168.0.1/24` | LAN du siège |
| **HUB** | Tunnel0 | `10.100.0.1/24` | DMVPN (NHS) |
| **INET** | Ethernet0/0 | `100.64.0.1/30` | HUB e0/1 |
| **INET** | Ethernet0/1 | `100.64.1.1/30` | SP1 e0/1 |
| **INET** | Ethernet0/2 | `100.64.2.1/30` | SP2 e0/1 |
| **INET** | Ethernet0/3 | `100.64.3.1/30` | SP3 e0/1 |
| **SP1** | Ethernet0/1 | `100.64.1.2/30` | INET e0/1 |
| **SP1** | Loopback1 | `192.168.1.1/24` | LAN de l'agence 1 |
| **SP1** | Tunnel0 | `10.100.0.11/24` | DMVPN |
| **SP2** | Ethernet0/1 | `100.64.2.2/30` | INET e0/2 |
| **SP2** | Loopback1 | `192.168.2.1/24` | LAN de l'agence 2 |
| **SP2** | Tunnel0 | `10.100.0.12/24` | DMVPN |
| **SP3** | Ethernet0/1 | `100.64.3.2/30` | INET e0/3 |
| **SP3** | Loopback1 | `192.168.3.1/24` | LAN de l'agence 3 |
| **SP3** | Tunnel0 | `10.100.0.13/24` | DMVPN |
<!-- labgen:addressing:end -->

La configuration de référence (sans panne) est celle de la solution du [lab 2.21](../2.21-dmvpn/).

## Mise en place

1. Importe `eve/Lab-2-23-Depannage-VPN.zip` et démarre tous les nœuds.
2. Attends trois minutes que les tentatives de connexion se stabilisent avant de commencer.

## Règles

- Une seule panne par ticket. Corrige-la avant de passer au suivant : certains symptômes masquent les autres.
- INET appartient à l'opérateur : tu ne peux pas le modifier. Tu peux seulement lui envoyer une demande, et contourner le problème de ton côté.
- Pour chaque ticket, remplis le tableau ci-dessous.

| Ticket | Symptôme observé | Commande décisive | Cause | Correction |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |

## Les tickets

**Ticket 1.** « L'agence 1 n'a plus aucun accès au siège depuis l'intervention du prestataire. »

**Ticket 2.** « L'agence 2 non plus. Le prestataire jure que la configuration du tunnel est identique à celle des autres agences. »

**Ticket 3.** « L'agence 3 : le tunnel semble monté d'après le prestataire, mais aucune donnée ne passe. »

**Ticket 4.** « Depuis que les tickets précédents sont réglés, les agences joignent le siège, mais pas toutes les autres agences. »

**Ticket 5.** « La téléphonie entre agences passe par le siège, alors que le cahier des charges prévoyait des communications directes. »

## Méthode conseillée

Toujours dans cet ordre, du bas vers le haut :

1. **Transport** : l'adresse publique du hub est-elle joignable depuis l'agence ? (`ping 100.64.0.2 source Ethernet0/1`)
2. **IKE** : la SA IKEv2 est-elle `READY` ? (`show crypto ikev2 sa`, `debug crypto ikev2`)
3. **IPsec** : les compteurs `encaps` et `decaps` augmentent-ils **des deux côtés** ? (`show crypto ipsec sa`)
4. **NHRP** : l'agence est-elle enregistrée ? (`show dmvpn`, `show ip nhrp`, `debug nhrp`)
5. **Routage** : les voisins EIGRP sont-ils là, les bonnes routes sont-elles apprises ? (`show ip eigrp neighbors`, `show ip route`)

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
> - **GRE et DMVPN** ([fiche](../../docs/fiches/dmvpn.md))
>   - **Routage récursif** : annoncer le réseau de l'adresse de destination du tunnel **à travers** le tunnel le fait battre (`%TUN-5-RECURDOWN`) ; la route vers le pair doit toujours passer par le WAN physique (ou une front-door VRF).
>   - MTU du tunnel GRE : 1476 (24 octets d'en-tête) ; avec IPsec, descends à 1400 et `ip tcp adjust-mss 1360`.
>   - DMVPN phase 2 : les spokes doivent voir le **prochain saut d'origine** (EIGRP `no ip next-hop-self`, `no ip split-horizon`, OSPF en `broadcast` avec le hub DR, priorité 0 sur les spokes) ; en phase 3, c'est `ip nhrp redirect` (hub) + `ip nhrp shortcut` (spokes), et les résumés deviennent possibles.
>   - `ip nhrp map multicast dynamic` sur le hub et `ip nhrp map multicast <hub NBMA>` sur les spokes : sans cela, aucun Hello IGP ne traverse le mGRE.
> - **Méthode de dépannage** ([fiche](../../docs/fiches/depannage.md))
>   - Changer deux choses à la fois : si ça remarche, tu ne sais pas pourquoi ; si ça casse davantage, tu ne sais pas quoi défaire. Une action, une vérification, une note.
>   - Partir de l'hypothèse avant des faits : le ticket dit « le VPN est tombé », la panne est un câble ; commence par `show ip interface brief`, `show cdp neighbors`, `show logging` **avant** toute commande spécifique.
>   - Oublier le chemin de retour : un ping qui échoue se dépanne depuis les **deux** bouts (`traceroute` dans chaque sens) ; la moitié des « routes manquantes » manquent côté destination.
>   - Un `debug` sans `debug condition` ni ACL sur un routeur chargé peut le faire tomber : `terminal monitor`, `logging buffered debugging`, et `undebug all` prêt dans le presse-papiers.
> - **NAT / PAT** ([fiche](../../docs/fiches/nat.md))
>   - Sans `ip nat inside` **et** `ip nat outside` sur les bonnes interfaces, la règle existe mais rien n'est traduit : `show ip nat statistics` montre les interfaces.
>   - L'ACL du NAT décrit le trafic à traduire : avec `permit ip any any`, le trafic entre LAN internes passe aussi par le NAT ; exclure les réseaux internes (`deny`) avant le `permit`.
>   - `ip nat inside source list 1 interface e0/0 overload` : sans `overload`, un seul hôte à la fois sort (NAT dynamique un pour un sur une adresse).
>   - Une traduction en cours bloque la suppression de la règle (`%Dynamic mapping in use`) : `clear ip nat translation *` d'abord.
<!-- labgen:pieges:end -->

## Vérifications finales

| Commande | Résultat attendu |
|---|---|
| `show dmvpn` (HUB) | Trois agences `UP` |
| `show ip eigrp neighbors` (HUB) | Trois voisins |
| `ping 192.168.0.1 source Loopback1` (chaque agence) | OK |
| `traceroute 192.168.3.1 source Loopback1` (SP1, 2e essai) | Un seul saut (`10.100.0.13`) |
| `show crypto ipsec sa \| include encaps\|decaps` (SP3) | Les deux compteurs augmentent |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show dmvpn` (HUB) → Trois agences `UP`
> - [ ] `show ip eigrp neighbors` (HUB) → Trois voisins
> - [ ] `ping 192.168.0.1 source Loopback1` (chaque agence) → OK
> - [ ] `traceroute 192.168.3.1 source Loopback1` (SP1, 2e essai) → Un seul saut (`10.100.0.13`)
> - [ ] decaps` (SP3) → Les deux compteurs augmentent
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Méthode de dépannage par couches (transport, IKE, IPsec, NHRP, routage) · `show dmvpn` · `show ip nhrp` · `show crypto ikev2 sa` · `show crypto ipsec sa` · `debug crypto ikev2` · `debug nhrp` · NAT-T forcé.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Ticket 1</summary>

L'agence envoie ses demandes d'enregistrement, mais le hub ne les accepte pas. `debug nhrp` sur le hub.
</details>

<details>
<summary>Ticket 2</summary>

Avant même NHRP, il faut un tunnel chiffré. `debug crypto ikev2` sur l'agence 2 : à quelle étape l'échange échoue-t-il ?
</details>

<details>
<summary>Ticket 3</summary>

IKE passe (UDP 500), mais les données sont transportées par ESP (protocole IP 50), qu'un filtre peut bloquer. Que montrent les compteurs `encaps` et `decaps` des deux côtés ? Comment encapsuler ESP dans UDP sans NAT ?
</details>

<details>
<summary>Ticket 4</summary>

Regarde ce que les agences reçoivent du hub, et compare avec leurs préfixes.
</details>

## Pour aller plus loin

- Écris un script (lab 2.37) qui exécute la méthode ci-dessus sur toutes les agences et signale la première couche en panne.
- Ajoute la supervision par SNMP ou Syslog des événements IKE et NHRP.

## Questions d'entretien

1. Quelle méthode suis-tu pour dépanner un tunnel IPsec ?
2. Que signifie une SA IKE établie, mais des compteurs `decaps` à zéro ?
3. Comment savoir si un problème vient de NHRP ou de l'IPsec ?
4. Qu'est-ce que NAT-T, et quand le forcer ?
5. Quels messages de `debug crypto ikev2` indiquent une erreur de clé ? Une erreur de proposition ?
6. Comment vérifier qu'un tunnel direct entre agences a bien été créé ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations corrigées de [HUB](configs/solution/HUB.cfg), [SP1](configs/solution/SP1.cfg), [SP2](configs/solution/SP2.cfg) et [SP3](configs/solution/SP3.cfg).
