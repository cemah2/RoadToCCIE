# Lab 3.02 · ASAv : VPN site à site IKEv2 et haute disponibilité (failover)

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h |
| **Blueprint** | Hors CCIE EI (sécurité périmétrique) ; prépare NC.05 |
| **Prérequis** | Lab 3.01 (ASAv), lab 2.22 (IPsec et FlexVPN) |
| **Technologies** | Cisco ASAv 9.22 : VPN site à site IKEv2 par *crypto map*, `tunnel-group`, exemption de NAT (*identity NAT*), `sysopt connection permit-vpn`, interopérabilité avec IOS ; failover actif/en attente avec état (*stateful*), adresses de secours, lien de failover, réplication de la configuration et des connexions |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Cisco ASAv 9.22 : VPN site à site IKEv2 par *crypto map* · `tunnel-group` · exemption de NAT (*identity NAT*) · `sysopt connection permit-vpn` · interopérabilité avec IOS ; failover actif/en attente avec état (*stateful*) · adresses de secours · lien de failover · réplication de la configuration et des connexions
> - **Points du blueprint** : Hors CCIE EI (sécurité périmétrique) ; prépare NC.05
> - **Avant de commencer** : Lab 3.01 (ASAv), lab 2.22 (IPsec et FlexVPN)
> - **Au programme** : 8 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 2 h 00 · P2 ≈ 2 h 00 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le pare-feu du siège (lab 3.01) devient critique : l'agence de Bordeaux, équipée d'un simple routeur IOS, doit le joindre par un VPN IPsec, et une panne de l'ASA ne doit plus couper le siège. NetCorp ajoute un second ASAv en secours.

## Objectifs

- Monter un VPN IKEv2 entre un ASA et un routeur IOS, en tenant compte de la NAT.
- Mettre en place un failover actif/en attente avec état et vérifier qu'une bascule ne coupe ni le VPN ni les sessions TCP.
- Dépanner les erreurs classiques d'un VPN ASA.

## Topologie

![Topologie du lab 3.02](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 1 × Routeur opérateur (IOL-XE), 2 × ASAv 9.22, 2 × Routeur IOL-XE 17.15, 2 × PC virtuel (VPCS)  
**RAM estimée** : ~5.8 Go · Fichier EVE : [`eve/Lab-3-02-ASAv-VPN-HA.zip`](eve/Lab-3-02-ASAv-VPN-HA.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **INET** | Ethernet0/0 | `203.0.113.1/29` | OUTSIDE (réseau) |
| **INET** | Ethernet0/1 | `198.51.100.1/30` | BR e0/0 |
| **INET** | Loopback0 | `8.8.8.8/32` | Internet |
| **ASA1** | GigabitEthernet0/0 | `203.0.113.2/29` | OUTSIDE (réseau) |
| **ASA1** | GigabitEthernet0/1 | `10.1.1.254/24` | INSIDE (réseau) |
| **ASA1** | GigabitEthernet0/3 | - | ASA2 Gi0/3 |
| **ASA2** | GigabitEthernet0/0 | - | OUTSIDE (réseau) |
| **ASA2** | GigabitEthernet0/1 | - | INSIDE (réseau) |
| **ASA2** | GigabitEthernet0/3 | - | ASA1 Gi0/3 |
| **IN-RTR** | Ethernet0/0 | `10.1.1.1/24` | INSIDE (réseau) |
| **IN-RTR** | Ethernet0/1 | `10.1.10.254/24` | PC-IN eth0 |
| **PC-IN** | eth0 | `10.1.10.10/24` | IN-RTR e0/1 |
| **BR** | Ethernet0/0 | `198.51.100.2/30` | INET e0/1 |
| **BR** | Ethernet0/1 | `10.9.0.254/24` | PC-BR eth0 |
| **PC-BR** | eth0 | `10.9.0.10/24` | BR e0/1 |
<!-- labgen:addressing:end -->

| Interface | Adresse active (ASA1) | Adresse de secours (ASA2) |
|---|---|---|
| `outside` (`Gi0/0`) | `203.0.113.2/29` | `203.0.113.3` |
| `inside` (`Gi0/1`) | `10.1.1.254/24` | `10.1.1.253` |
| Lien de failover `FOLINK` (`Gi0/3`) | `10.255.255.1/30` | `10.255.255.2` |

## Mise en place

1. Importe `eve/Lab-3-02-ASAv-VPN-HA.zip` et démarre tous les nœuds. ASA1 contient l'état de fin du lab 3.01, simplifié (pas de DMZ) ; ASA2 est vierge.
2. Identifiants : `admin` / `NetCorp!2026` sur ASA1 (et `enable`), sur BR (`telnet`).
3. Les deux ASAv doivent avoir **la même version et les mêmes ressources** : c'est le cas avec le même modèle EVE.

## Paramètres du VPN

| Paramètre | Valeur |
|---|---|
| Pairs | `203.0.113.2` (siège) ↔ `198.51.100.2` (agence) |
| Réseaux protégés | `10.1.0.0/16` ↔ `10.9.0.0/24` |
| IKEv2 | AES-256, SHA-256, PRF SHA-256, groupe 19 |
| IPsec | ESP AES-256, SHA-256, PFS groupe 19 |
| Authentification | Clé prépartagée `Agence!2026` |

## Tâches

### Partie 1 : le VPN site à site

**Tâche 1.** Sur BR, configure le VPN IKEv2 avec une *crypto map* (proposition, politique, trousseau, profil, *transform-set*, ACL de chiffrement) et exclus le trafic vers le siège de sa NAT.

**Tâche 2.** Sur ASA1, configure la politique IKEv2, la proposition IPsec, l'ACL de chiffrement, la *crypto map* sur `outside` et le `tunnel-group`. Depuis PC-IN, pingue `10.9.0.10`. Le tunnel monte-t-il ? Lis `show crypto ikev2 sa` et `show xlate`, puis `packet-tracer input inside icmp 10.1.10.10 8 0 10.9.0.10 detailed`.

**Tâche 3.** Corrige le problème avec une exemption de NAT. Pourquoi faut-il une NAT **double** (manuelle) et pas une NAT d'objet ? Vérifie avec `show crypto ipsec sa` (compteurs `encaps` et `decaps`) et `show vpn-sessiondb l2l`.

**Tâche 4.** Il n'y a aucune ACL sur `outside` pour le trafic de l'agence : pourquoi le trafic déchiffré passe-t-il quand même ? Quelle commande contrôle ce comportement, et quelle est la conséquence pour la sécurité ?

### Partie 2 : le failover

**Tâche 5.** Sur ASA1, ajoute les adresses de secours sur `outside` et `inside`, puis configure le failover : unité primaire, lien `FOLINK` sur `Gi0/3` servant aussi de lien d'état, adresses du lien, clé `Failover!2026`. Surveille `outside` et `inside`.

**Tâche 6.** Sur ASA2, configure uniquement le failover (unité secondaire). Que se passe-t-il ? Compare `show running-config` sur les deux unités. Que montre `show failover` ?

**Tâche 7.** Depuis IN-RTR, ouvre une session vers l'agence à travers le VPN (`telnet 10.9.0.254 /source-interface Ethernet0/1`) et lance un *ping* continu de PC-IN vers PC-BR (`ping 10.9.0.10 -t`). Bascule : `no failover active` sur ASA1. La session `telnet` survit-elle ? Combien de *pings* perdus ? Le tunnel a-t-il été renégocié ? Rends la main au primaire.

**Tâche 8.** Arrête ASA1 dans EVE (*Stop*). Qui devient actif, en combien de temps ? Redémarre ASA1 : redevient-il actif ? Pourquoi ? Comment le forcer ?

### Partie 3 : dépannage

Remets le lab dans l'état de la tâche 8 (ASA1 actif), puis traite chaque ticket séparément.

**Ticket A.** Sur BR, la clé devient `Agence2026`. Quels messages vois-tu des deux côtés ? Quelle commande de *debug* utiliser sur l'ASA ?

**Ticket B.** Sur BR, l'ACL de chiffrement ne protège plus que `10.1.10.0/24`. Que se passe-t-il selon le côté qui initie le trafic ?

**Ticket C.** Sur ASA1, quelqu'un a déplacé l'exemption de NAT en section 3 (`after-auto`). Que se passe-t-il ?

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show crypto ikev2 sa` (ASA1) | Un tunnel `READY` vers `198.51.100.2` |
| `show crypto ipsec sa` (ASA1) | `#pkts encaps` et `#pkts decaps` qui augmentent |
| `ping 10.9.0.10` (PC-IN) | OK |
| `show failover` (ASA1) | `This host: Primary - Active`, `Other host: Secondary - Standby Ready` |
| `show failover state` | État `Normal` du lien, `Stateful Failover Logical Update Statistics` qui augmentent |
| Bascule pendant `telnet` | La session reste ouverte |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show crypto ikev2 sa` (ASA1) → Un tunnel `READY` vers `198.51.100.2`
> - [ ] `show crypto ipsec sa` (ASA1) → `#pkts encaps` et `#pkts decaps` qui augmentent
> - [ ] `ping 10.9.0.10` (PC-IN) → OK
> - [ ] `show failover` (ASA1) → `This host: Primary - Active`, `Other host: Secondary - Standby Ready`
> - [ ] `show failover state` → État `Normal` du lien, `Stateful Failover Logical Update Statistics` qui augmentent
> - [ ] Bascule pendant `telnet` → La session reste ouverte
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Cisco ASAv 9.22 : VPN site à site IKEv2 par *crypto map* · `tunnel-group` · exemption de NAT (*identity NAT*) · `sysopt connection permit-vpn` · interopérabilité avec IOS ; failover actif/en attente avec état (*stateful*) · adresses de secours · lien de failover · réplication de la configuration et des connexions.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 2 : pourquoi le tunnel ne monte pas</summary>

L'ASA applique la NAT avant de chercher une *crypto map*. Que devient l'adresse source `10.1.10.10` avec la règle `nat (inside,outside) dynamic interface` ?
</details>

<details>
<summary>Tâche 8 : retour du primaire</summary>

Le failover actif/en attente ne prévoit pas de préemption.
</details>

## Pour aller plus loin

- Remplace la *crypto map* par une VTI (`interface Tunnel`, VPN par routage) et fais tourner BGP dans le tunnel.
- Ajoute un second pair sur la *crypto map* de BR, pour une agence qui joindrait un second site.
- Lis la documentation du failover actif/actif (contextes multiples) et du *clustering*.

## Questions d'entretien

1. Pourquoi faut-il une exemption de NAT pour un VPN sur un ASA ?
2. Que fait `sysopt connection permit-vpn` ?
3. *Crypto map* ou VTI sur un ASA : avantages de chacune ?
4. Que réplique le lien d'état d'un failover ? Qu'est-ce qui n'est **pas** répliqué ?
5. Pourquoi le primaire ne reprend-il pas la main après une panne ?
6. Failover actif/en attente, actif/actif ou *clustering* : quelles différences ?

## Solution

[SOLUTION.md](SOLUTION.md), avec les configurations d'[ASA1](configs/solution/ASA1.cfg), d'[ASA2](configs/solution/ASA2.cfg) et de [BR](configs/solution/BR.cfg).
