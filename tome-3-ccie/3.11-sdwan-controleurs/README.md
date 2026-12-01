# Lab 3.11 · SD-WAN Cisco : contrôleurs, autorité de certification et plan de contrôle

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 5 h, dont 1 h de premier démarrage de SD-WAN Manager |
| **Blueprint** | CCIE EI v1.1 2.1 (architecture SD-WAN), 2.2 (déploiement des contrôleurs) ; ENCOR v1.2 1.2 |
| **Prérequis** | Lab 2.35 (architectures, dont SD-WAN sur papier), notions de PKI (lab 2.22) |
| **Technologies** | Cisco Catalyst SD-WAN 20.9 : SD-WAN Manager (vManage), Validator (vBond), Controller (vSmart) ; VPN 0 et VPN 512, `system-ip`, `site-id`, `organization-name` ; autorité de certification d'entreprise (OpenSSL), CSR, installation des certificats ; DTLS, connexions de contrôle et d'orchestration ; dépannage avec `show control connections-history` |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Cisco Catalyst SD-WAN 20.9 : SD-WAN Manager (vManage) · Validator (vBond) · Controller (vSmart) ; VPN 0 et VPN 512 · `system-ip` · `site-id` · `organization-name` ; autorité de certification d'entreprise (OpenSSL) · CSR · installation des certificats ; DTLS · connexions de contrôle et d'orchestration ; dépannage avec `show control connections-history`
> - **Points du blueprint** : CCIE EI v1.1 2.1 (architecture SD-WAN), 2.2 (déploiement des contrôleurs) ; ENCOR v1.2 1.2
> - **Avant de commencer** : Lab 2.35 (architectures, dont SD-WAN sur papier), notions de PKI (lab 2.22)
> - **Au programme** : 7 tâches, 4 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 45 min · P2 ≈ 1 h 25 · P3 ≈ 2 h 10 · P4 ≈ 45 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [SD-WAN](../../docs/fiches/sdwan.md) · [IPsec, IKEv2 et VTI](../../docs/fiches/ipsec.md) · [Méthode de dépannage](../../docs/fiches/depannage.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

NetCorp va remplacer son WAN (DMVPN, liaisons louées) par **Cisco Catalyst SD-WAN**. Avant le premier routeur, il faut le **plan de contrôle** : trois contrôleurs installés dans le datacenter, qui doivent se faire confiance. Chaque élément du SD-WAN prouve son identité par un certificat : NetCorp utilise sa propre autorité de certification plutôt que celle de Cisco, ce qui rend le lab indépendant de tout compte Cisco.

Les labs 3.12 à 3.14 raccordent ensuite des routeurs et y appliquent des politiques.

## Objectifs

- Comprendre le rôle de chaque contrôleur et de chaque VPN de service.
- Amorcer les trois contrôleurs en CLI.
- Créer une autorité de certification, signer et installer les certificats des contrôleurs.
- Vérifier le plan de contrôle et dépanner les échecs de connexion.

## Topologie

![Topologie du lab 3.11](topology.svg)

<!-- labgen:resources:start -->
**5 nœuds** : 1 × Routeur IOL-XE 17.15, 1 × SD-WAN Manager 20.9, 1 × SD-WAN Validator 20.9, 1 × SD-WAN Controller 20.9, 1 × Linux Lubuntu 20.04 (bureau)  
**RAM estimée** : ~24.1 Go · Fichier EVE : [`eve/Lab-3-11-SDWAN-Controleurs.zip`](eve/Lab-3-11-SDWAN-Controleurs.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **DC-RTR** | Ethernet0/0 | `172.16.0.254/24` | VPN0 (réseau) |
| **VMANAGE** | eth0 | `172.16.0.1/24` | VPN0 (réseau) |
| **VMANAGE** | eth1 | `192.168.255.1/24` | VPN512 (réseau) |
| **VBOND** | eth0 | `192.168.255.2/24` | VPN512 (réseau) |
| **VBOND** | ge0/0 | `172.16.0.2/24` | VPN0 (réseau) |
| **VSMART** | eth0 | `172.16.0.3/24` | VPN0 (réseau) |
| **VSMART** | eth1 | `192.168.255.3/24` | VPN512 (réseau) |
| **ADM** | e0 | `192.168.255.100/24` | VPN512 (réseau) |
<!-- labgen:addressing:end -->

| Contrôleur | `system-ip` | VPN 0 | VPN 512 |
|---|---|---|---|
| VMANAGE (SD-WAN Manager) | `10.255.0.1` | `eth0` `172.16.0.1/24` | `eth1` `192.168.255.1/24` |
| VBOND (SD-WAN Validator) | `10.255.0.2` | `ge0/0` `172.16.0.2/24` | `eth0` `192.168.255.2/24` |
| VSMART (SD-WAN Controller) | `10.255.0.3` | `eth0` `172.16.0.3/24` | `eth1` `192.168.255.3/24` |

Commun : `site-id` 1000, `organization-name` **`NETCORP-SDWAN`** (à l'identique partout, majuscules comprises), Validator `172.16.0.2`, NTP `172.16.0.254` (DC-RTR), passerelle VPN 0 `172.16.0.254`. Compte `admin` : mot de passe `NetCorp!2026` (à choisir au premier démarrage).

## Mise en place

1. Importe `eve/Lab-3-11-SDWAN-Controleurs.zip`. Ce lab demande environ **24 Go** de RAM, dont 16 Go et 8 vCPU pour SD-WAN Manager.
   **Conseil** : si tu comptes enchaîner les labs 3.12 à 3.14, fais plutôt ce lab dans le lab EVE du [3.12](../3.12-sdwan-wan-edges/), routeurs éteints : mêmes contrôleurs, mêmes adresses, et tu n'auras pas à refaire l'amorçage ni la PKI.
2. Démarre d'abord **VMANAGE** : au premier démarrage, choisis le disque de données proposé, la *persona* `COMPUTE_AND_DATA`, puis attends la fin de l'initialisation (20 à 40 minutes) avant de te connecter. Démarre ensuite les autres nœuds.
3. Premier accès à chaque contrôleur en console : `admin` / `admin`, puis nouveau mot de passe `NetCorp!2026`.
4. ADM : `192.168.255.100/24` (voir le lab 3.03 pour `nmcli`), puis Firefox sur `https://192.168.255.1`.

## Tâches

### Partie 1 : l'architecture

**Tâche 1.** *(Papier)* Pour chacun des trois contrôleurs : rôle, protocole et port utilisés, ce qu'il deviendrait s'il tombait. À quoi servent le VPN 0, le VPN 512 et, plus tard, les VPN de service (1 à 511) ?

### Partie 2 : l'amorçage

**Tâche 2.** Configure en CLI le bloc `system` et les VPN 0 et 512 des trois contrôleurs (mode `config`, puis `commit and-quit`). Sur le Validator, l'interface de transport doit utiliser `encapsulation ipsec`, et la ligne `vbond … local vbond-only` en fait un Validator. Vérifie : `show interface`, `ping vpn 0 172.16.0.254`, `show ntp associations`.

**Tâche 3.** Lis `show control connections` sur VSMART : pourquoi rien ne monte encore ?

### Partie 3 : la PKI

**Tâche 4.** Dans le shell de VMANAGE (`vshell`), crée l'autorité de certification avec [`creer-ca.sh`](configs/solution/PKI/creer-ca.sh). Dans l'interface web : **Administration > Settings**, renseigne l'organisation, l'adresse du Validator et, dans *Controller Certificate Authorization*, choisis **Enterprise Root Certificate** et colle `ROOTCA.pem`.

**Tâche 5.** Installe la racine sur les trois contrôleurs (`request root-cert-chain install`), après l'avoir copiée en SCP par le VPN 512.

**Tâche 6.** **Configuration > Devices > Controllers** : ajoute le Validator et le Controller (adresse VPN 512, compte `admin`, *Generate CSR*). Génère aussi la CSR de VMANAGE (**Configuration > Certificates > Controllers**). Signe les trois CSR avec [`signer.sh`](configs/solution/PKI/signer.sh), puis installe les certificats (**Install Certificate**).

### Partie 4 : vérifications et dépannage

**Tâche 7.** Vérifie : `show control connections` sur les trois contrôleurs, `show orchestrator connections` sur VBOND, `show certificate installed`, et le tableau de bord de SD-WAN Manager. Quels types de pairs et quels protocoles vois-tu ?

**Ticket A.** Sur VSMART, l'organisation devient `NetCorp-SDWAN`. Que montre `show control connections-history` ? Corrige.

**Ticket B.** Avance l'horloge de VBOND de deux ans (`clock set`, après avoir retiré NTP). Que se passe-t-il, et pourquoi ? Rétablis NTP.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **SD-WAN** ([fiche](../../docs/fiches/sdwan.md))
>   - Un WAN Edge ne joint rien sans **heure juste** et certificat valide : la première vérification est `show clock` et `show sdwan control connections` (colonne *state* et *error* : `CRTVERFL`, `DCONFAIL`, `BIDNTVRFD`).
>   - Le `system-ip` est une identité, pas une adresse routée ; le `site-id` doit être le même sur tous les routeurs d'un site (sinon pas de tunnel IPsec entre eux… ce qui est voulu) et différent entre sites.
>   - Une couleur **privée** suppose une connectivité directe entre les TLOC ; derrière un NAT, utilise une couleur publique ou `restrict` ; sinon les BFD restent `down` (`show sdwan bfd sessions`).
>   - Une politique centralisée s'applique à une **liste de sites** et ne fait rien sans activation (`activate`) ; et une politique de contrôle (vSmart) qui filtre les TLOC coupe le plan de données en silence.
>   - DIA : NAT sur l'interface transport **et** une route par défaut dans la VPN de service vers VPN 0 (`ip route vrf 1 0.0.0.0 0.0.0.0 vpn 0`) ; l'un sans l'autre = pas d'Internet local.
> - **IPsec, IKEv2 et VTI** ([fiche](../../docs/fiches/ipsec.md))
>   - Une crypto map ne monte le tunnel qu'au premier paquet **intéressant** (ACL) : `show crypto isakmp sa` vide avant un ping n'est pas une panne.
>   - Les ACL de crypto map doivent être **miroirs** exacts des deux côtés ; un `any` d'un côté et un sous-réseau de l'autre = phase 2 échoue (`proxy identities not supported`).
>   - Le NAT s'applique avant IPsec : exclure le trafic VPN de l'ACL de NAT (`deny ip LAN-A LAN-B` en tête), sinon les paquets sont traduits et ne correspondent plus à l'ACL de chiffrement.
>   - VTI : le trafic est décidé par le **routage** (route statique ou IGP vers le tunnel), plus par une ACL ; oublier la route = tunnel up, rien ne passe.
> - **Méthode de dépannage** ([fiche](../../docs/fiches/depannage.md))
>   - Changer deux choses à la fois : si ça remarche, tu ne sais pas pourquoi ; si ça casse davantage, tu ne sais pas quoi défaire. Une action, une vérification, une note.
>   - Partir de l'hypothèse avant des faits : le ticket dit « le VPN est tombé », la panne est un câble ; commence par `show ip interface brief`, `show cdp neighbors`, `show logging` **avant** toute commande spécifique.
>   - Oublier le chemin de retour : un ping qui échoue se dépanne depuis les **deux** bouts (`traceroute` dans chaque sens) ; la moitié des « routes manquantes » manquent côté destination.
>   - Un `debug` sans `debug condition` ni ACL sur un routeur chargé peut le faire tomber : `terminal monitor`, `logging buffered debugging`, et `undebug all` prêt dans le presse-papiers.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show control connections` (VSMART) | `vbond` et `vmanage` en `up`, protocole `dtls` |
| `show orchestrator connections` (VBOND) | VMANAGE et VSMART `up` |
| `show certificate installed` (VBOND) | Certificat signé par `ca.netcorp.lab`, organisation `NETCORP-SDWAN` |
| Tableau de bord de SD-WAN Manager | 1 Controller, 1 Validator, 1 Manager, tous joignables |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show control connections` (VSMART) → `vbond` et `vmanage` en `up`, protocole `dtls`
> - [ ] `show orchestrator connections` (VBOND) → VMANAGE et VSMART `up`
> - [ ] `show certificate installed` (VBOND) → Certificat signé par `ca.netcorp.lab`, organisation `NETCORP-SDWAN`
> - [ ] Tableau de bord de SD-WAN Manager → 1 Controller, 1 Validator, 1 Manager, tous joignables
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Cisco Catalyst SD-WAN 20.9 : SD-WAN Manager (vManage) · Validator (vBond) · Controller (vSmart) ; VPN 0 et VPN 512 · `system-ip` · `site-id` · `organization-name` ; autorité de certification d'entreprise (OpenSSL) · CSR · installation des certificats ; DTLS · connexions de contrôle et d'orchestration ; dépannage avec `show control connections-history`.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 3 : l'ordre des choses</summary>

Les contrôleurs ne se parlent qu'après s'être authentifiés mutuellement par certificat : sans racine de confiance ni certificat signé, aucune session DTLS ne peut aboutir.
</details>

<details>
<summary>Tâche 5 : copier la racine</summary>

Depuis VBOND : `request execute vpn 512 scp admin@192.168.255.1:/home/admin/ROOTCA.pem /home/admin/`, puis `request root-cert-chain install /home/admin/ROOTCA.pem`.
</details>

## Pour aller plus loin

- Ajoute un second Controller (VSMART2) et vérifie que les deux reçoivent les mêmes informations.
- Lis la configuration de VMANAGE en CLI (`show running-config`) : que contient le bloc `vpn 0` une fois les certificats installés ?
- Compare avec un déploiement en nuage (contrôleurs hébergés par Cisco) : que deviennent ces étapes ?

## Questions d'entretien

1. Rôles du Manager, du Validator et du Controller ?
2. Pourquoi le Validator doit-il être joignable par tous, souvent avec une adresse publique ?
3. Qu'est-ce que le VPN 0 ? Le VPN 512 ?
4. Comment un contrôleur prouve-t-il son identité ? Qu'est-ce qui doit être identique partout ?
5. Comment dépanner une connexion de contrôle qui ne monte pas ?
6. Pourquoi l'heure est-elle critique ?

## Solution

[SOLUTION.md](SOLUTION.md), les configurations de [VMANAGE](configs/solution/VMANAGE.cfg), [VBOND](configs/solution/VBOND.cfg) et [VSMART](configs/solution/VSMART.cfg), et les scripts de [PKI](configs/solution/PKI/).
