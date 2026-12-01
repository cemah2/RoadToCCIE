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
