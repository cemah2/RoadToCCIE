# Lab 3.03 · FortiGate : politiques, NAT, publication et VPN IPsec vers IOS-XE

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h |
| **Blueprint** | Hors CCIE EI (sécurité périmétrique) ; prépare NC.05 |
| **Prérequis** | Lab 3.01 (ASAv), lab 2.22 (IPsec), [FortiGate-VM en licence d'essai](../../docs/fortigate-essai.md) |
| **Technologies** | FortiGate-VM 7.6 : licence d'essai, interfaces et rôles, politiques de pare-feu, NAT de sortie, VIP, VPN IPsec IKEv2 par routage (`phase1-interface`), routes statiques et *blackhole*, politiques à interfaces multiples, `diagnose debug flow`, table de sessions ; VTI IKEv2 sur IOS-XE, `crypto engine compliance shield` |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : FortiGate-VM 7.6 : licence d'essai · interfaces et rôles · politiques de pare-feu · NAT de sortie · VIP · VPN IPsec IKEv2 par routage (`phase1-interface`) · routes statiques et *blackhole* · politiques à interfaces multiples · `diagnose debug flow` · table de sessions ; VTI IKEv2 sur IOS-XE · `crypto engine compliance shield`
> - **Points du blueprint** : Hors CCIE EI (sécurité périmétrique) ; prépare NC.05
> - **Avant de commencer** : Lab 3.01 (ASAv), lab 2.22 (IPsec), [FortiGate-VM en licence d'essai](../../docs/fortigate-essai.md)
> - **Au programme** : 10 tâches, 7 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 10 · P2 ≈ 1 h 35 · P3 ≈ 1 h 10 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [IPsec, IKEv2 et VTI](../../docs/fiches/ipsec.md) · [Pare-feu (ASA, FortiGate)](../../docs/fiches/parefeu.md) · [NAT / PAT](../../docs/fiches/nat.md) · [Adressage et routage statique](../../docs/fiches/routage-statique.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

L'agence de Bordeaux de NetCorp est équipée d'un **FortiGate**, comme beaucoup de sites distants en France. Il doit donner accès à Internet aux postes, publier le petit serveur web de l'agence et monter un VPN vers le routeur IOS-XE du siège.

Le lab utilise la licence d'essai gratuite de FortiGate-VM : **3 interfaces, 3 politiques, 3 routes, chiffrement DES**. Ces limites font partie de l'exercice.

## Objectifs

- Mettre en service un FortiGate et comprendre sa logique : interfaces, politiques, NAT par politique, VIP.
- Monter un VPN IPsec IKEv2 par routage entre un FortiGate et un routeur Cisco.
- Dépanner avec `diagnose debug flow` et la table de sessions.
- Comparer la logique d'un FortiGate avec celle de l'ASA (lab 3.01).

## Topologie

![Topologie du lab 3.03](topology.svg)

<!-- labgen:resources:start -->
**6 nœuds** : 1 × Routeur opérateur (IOL-XE), 1 × Routeur IOL-XE 17.15, 1 × PC virtuel (VPCS), 1 × FortiGate-VM 7.6.8, 1 × Linux Lubuntu 20.04 (bureau), 1 × Serveur simulé (IOL-XE)  
**RAM estimée** : ~5.2 Go · Fichier EVE : [`eve/Lab-3-03-FortiGate.zip`](eve/Lab-3-03-FortiGate.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **INET** | Ethernet0/0 | `198.51.100.1/29` | FGT-BX port1 |
| **INET** | Ethernet0/1 | `203.0.113.1/30` | SIEGE e0/0 |
| **INET** | Ethernet0/2 | - | CLOUD (réseau) |
| **INET** | Loopback1 | `192.0.2.1/24` | Serveur web « Internet » simulé |
| **SIEGE** | Ethernet0/0 | `203.0.113.2/30` | INET e0/1 |
| **SIEGE** | Ethernet0/1 | `10.1.10.254/24` | PC-SIEGE eth0 |
| **SIEGE** | Tunnel0 | `169.254.100.1/30` | VTI vers Bordeaux |
| **PC-SIEGE** | eth0 | `10.1.10.10/24` | SIEGE e0/1 |
| **FGT-BX** | port1 | `198.51.100.2/29` | INET e0/0 |
| **FGT-BX** | port2 | `10.9.0.254/24` | LAN-BX (réseau) |
| **ADM-BX** | e0 | `10.9.0.10/24` | LAN-BX (réseau) |
| **SRV-BX** | Ethernet0/0 | `10.9.0.20/24` | LAN-BX (réseau) |
<!-- labgen:addressing:end -->

| Élément du FortiGate | Valeur |
|---|---|
| `port1` (WAN) | `198.51.100.2/29` |
| `port2` (LAN) | `10.9.0.254/24`, administration HTTPS et SSH |
| Tunnel `SIEGE` | `169.254.100.2/32`, extrémité distante `169.254.100.1` |
| VIP du serveur web | `198.51.100.3` → `10.9.0.20` |

## Mise en place

1. Lis [FortiGate-VM en licence d'essai](../../docs/fortigate-essai.md) et crée un compte FortiCloud si tu n'en as pas.
2. Importe `eve/Lab-3-03-FortiGate.zip` et démarre tous les nœuds. Le FortiGate n'a que **deux** cartes réseau : la troisième interface autorisée sera le tunnel.
3. `INET` obtient une adresse de `Cloud0` en DHCP et traduit les adresses du lab vers ton réseau : c'est par lui que le FortiGate joindra FortiCloud.
4. Console du FortiGate : `admin`, mot de passe vide, puis nouveau mot de passe `NetCorp!2026`. Colle le socle [`configs/initial/FGT-BX.cfg`](configs/initial/FGT-BX.cfg).
5. Sur ADM-BX (Lubuntu, identifiants de l'image EVE), configure le réseau :

   ```bash
   sudo nmcli con mod "Wired connection 1" ipv4.method manual ipv4.addresses 10.9.0.10/24 \
        ipv4.gateway 10.9.0.254 ipv4.dns 1.1.1.1
   sudo nmcli con up "Wired connection 1"
   ```

   Le nom de la connexion peut différer : `nmcli con show`.

## Tâches

### Partie 1 : mise en service

**Tâche 1.** Active la licence d'essai en suivant la [procédure](../../docs/fortigate-essai.md#activer-la-licence), depuis le navigateur d'ADM-BX (`https://10.9.0.254`). Vérifie avec `get system status`, puis lis `get system interface physical` et `get router info routing-table all`.

**Tâche 2.** Depuis ADM-BX, `ping 192.0.2.1` (le serveur « Internet » simulé). Échec. Prouve pourquoi avec `diagnose debug flow` sur le FortiGate. Quelle règle a bloqué le paquet ?

**Tâche 3.** Crée la politique `LAN-vers-Internet` : de `port2` vers `port1`, source `LAN-BX` (objet adresse à créer), toutes destinations, tous services, NAT activée, journalisation de tout le trafic. Teste : `ping 192.0.2.1`, `curl http://192.0.2.1`, puis un vrai site (`curl -I https://www.fortinet.com`). Lis la session dans `diagnose sys session list` (après un filtre) et le journal dans l'interface web (**Log & Report > Forward Traffic**). Sur quelle adresse la source est-elle traduite ?

### Partie 2 : le VPN vers le siège

| Paramètre | Valeur |
|---|---|
| Pairs | `198.51.100.2` (FGT-BX) ↔ `203.0.113.2` (SIEGE) |
| IKEv2 | DES, SHA-256, groupe 14 |
| IPsec | ESP DES, SHA-256, PFS groupe 14 |
| Clé prépartagée | `Bordeaux!2026` |
| Réseaux | `10.9.0.0/24` ↔ `10.1.0.0/16`, routés dans le tunnel |

**Tâche 4.** Sur SIEGE, crée la proposition IKEv2 avec `encryption des`. Que se passe-t-il ? Lève la restriction, redémarre SIEGE, puis termine la configuration : proposition, politique, trousseau, profil IKEv2, *transform-set*, profil IPsec, VTI `Tunnel0` (`169.254.100.1/30`) et route vers `10.9.0.0/24`.

**Tâche 5.** Sur le FortiGate, crée le tunnel `SIEGE` en CLI (`config vpn ipsec phase1-interface` et `phase2-interface`), puis l'adresse de l'interface de tunnel, et la route vers `10.1.0.0/16` par le tunnel. Vérifie avec `get vpn ipsec tunnel summary`, `diagnose vpn ike gateway list name SIEGE` et, sur SIEGE, `show crypto ikev2 sa`.

**Tâche 6.** Le tunnel est monté mais rien ne passe : crée **deux** politiques, `LAN-BX` vers `SIEGE` et `SIEGE` vers `LAN-BX`, sans NAT. Teste dans les deux sens : `ping 10.9.0.20` depuis PC-SIEGE, `ping 10.1.10.10` depuis ADM-BX.

**Tâche 7.** Ajoute une route *blackhole* vers `10.1.0.0/16` avec une distance de 254. Pour comprendre pourquoi, coupe `Tunnel0` sur SIEGE et lance `ping 10.1.10.10` depuis ADM-BX : par où partirait le trafic sans cette route ? Vérifie avec `get router info routing-table all` et `diagnose sys session list`. Rétablis le tunnel.

### Partie 3 : publication et limites de la licence

**Tâche 8.** Publie SRV-BX : crée la VIP `VIP-SRV-WEB` (`198.51.100.3` → `10.9.0.20`), puis une politique de `port1` vers `port2`, destination la VIP, services `HTTP` et `PING`. Que répond le FortiGate ? Contourne la limite **sans perdre aucun flux** : regroupe les deux politiques du VPN en une seule. Puis crée la politique de publication.

**Tâche 9.** Teste depuis INET : `ping 198.51.100.3` et `telnet 198.51.100.3 80 /source-interface Loopback1`. Qui répond à l'ARP pour `198.51.100.3` ? Suis le flux avec `diagnose debug flow` : à quelle étape la destination est-elle traduite, par rapport au contrôle de la politique ?

**Tâche 10.** *(Papier)* Compare le FortiGate et l'ASA du lab 3.01 : politique contre ACL et niveaux de sécurité, NAT dans la politique contre NAT séparée, VIP contre NAT statique, `diagnose debug flow` contre `packet-tracer`, tunnel par routage contre *crypto map*.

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
> - **Pare-feu (ASA, FortiGate)** ([fiche](../../docs/fiches/parefeu.md))
>   - Sur l'ASA, le trafic d'un niveau de sécurité élevé vers un niveau bas passe sans ACL, l'inverse est bloqué ; dès qu'une ACL est appliquée en entrée d'une interface, elle **remplace** la règle de niveau (et le `deny any` implicite).
>   - `same-security-traffic permit inter-interface` est nécessaire entre deux interfaces de même niveau ; `intra-interface` pour le *hairpin* (VPN vers VPN).
>   - Le NAT ASA 8.3+ se dépanne dans l'ordre des sections (manuel, objet auto, manuel après) : `packet-tracer input inside tcp 10.1.1.10 1234 8.8.8.8 80` répond en une commande ; apprends-le par cœur.
>   - ICMP n'est pas inspecté par défaut sur l'ASA : les pings sortent mais les réponses sont bloquées sans `inspect icmp` dans la politique globale.
> - **NAT / PAT** ([fiche](../../docs/fiches/nat.md))
>   - Sans `ip nat inside` **et** `ip nat outside` sur les bonnes interfaces, la règle existe mais rien n'est traduit : `show ip nat statistics` montre les interfaces.
>   - L'ACL du NAT décrit le trafic à traduire : avec `permit ip any any`, le trafic entre LAN internes passe aussi par le NAT ; exclure les réseaux internes (`deny`) avant le `permit`.
>   - `ip nat inside source list 1 interface e0/0 overload` : sans `overload`, un seul hôte à la fois sort (NAT dynamique un pour un sur une adresse).
>   - Une traduction en cours bloque la suppression de la règle (`%Dynamic mapping in use`) : `clear ip nat translation *` d'abord.
> - **Adressage et routage statique** ([fiche](../../docs/fiches/routage-statique.md))
>   - Une route statique vers une interface Ethernet sans prochain saut oblige le routeur à faire un ARP pour chaque destination : préfère `ip route … <next-hop>` ou `… <interface> <next-hop>`.
>   - Une route flottante (`ip route … 10`) ne bascule que si la route principale **disparaît** de la table : un lien qui reste up mais ne transmet plus ne déclenche rien (d'où IP SLA et `track`).
>   - Le routage est bidirectionnel : le ping échoue souvent parce que le **retour** n'a pas de route, pas l'aller. `traceroute` depuis les deux extrémités.
>   - `ip route 0.0.0.0 0.0.0.0` n'est pas annoncé par les IGP sans `default-information originate` (OSPF) ou `redistribute static` / route par défaut en EIGRP.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `get system status` (FGT-BX) | `License Status: Valid` |
| `get vpn ipsec tunnel summary` | `'SIEGE' 203.0.113.2:0  selectors(total,up): 1/1` |
| `show crypto ikev2 sa` (SIEGE) | Tunnel `READY` vers `198.51.100.2`, `Encr: DES` |
| `ping 10.9.0.20` (PC-SIEGE) | OK |
| `ping 192.0.2.1` (ADM-BX) | OK, traduit en `198.51.100.2` |
| `telnet 198.51.100.3 80 /source-interface Loopback1` (INET) | `Open` |
| `show firewall policy` | Trois politiques exactement |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `get system status` (FGT-BX) → `License Status: Valid`
> - [ ] `get vpn ipsec tunnel summary` → `'SIEGE' 203.0.113.2:0  selectors(total,up): 1/1`
> - [ ] `show crypto ikev2 sa` (SIEGE) → Tunnel `READY` vers `198.51.100.2`, `Encr: DES`
> - [ ] `ping 10.9.0.20` (PC-SIEGE) → OK
> - [ ] `ping 192.0.2.1` (ADM-BX) → OK, traduit en `198.51.100.2`
> - [ ] `telnet 198.51.100.3 80 /source-interface Loopback1` (INET) → `Open`
> - [ ] `show firewall policy` → Trois politiques exactement
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : FortiGate-VM 7.6 : licence d'essai · interfaces et rôles · politiques de pare-feu · NAT de sortie · VIP · VPN IPsec IKEv2 par routage (`phase1-interface`) · routes statiques et *blackhole* · politiques à interfaces multiples · `diagnose debug flow` · table de sessions ; VTI IKEv2 sur IOS-XE · `crypto engine compliance shield`.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 2 : la règle invisible</summary>

Un FortiGate refuse tout ce qu'aucune politique n'autorise. Dans `diagnose debug flow`, cette règle implicite porte le numéro 0.
</details>

<details>
<summary>Tâche 8 : regrouper deux politiques</summary>

Une politique FortiGate accepte plusieurs interfaces d'entrée et de sortie, et plusieurs objets source et destination. Dans l'interface web, il faut d'abord activer **Multiple Interface Policies** dans **System > Feature Visibility**.
</details>

## Pour aller plus loin

- Remplace la politique de publication par un **VPN d'accès distant** IPsec (FortiClient sur une VM Windows d'évaluation, en DES) : le principe vu au lab 1.14.
- Active la NAT centralisée (`config system settings`, `set central-nat enable`) et compare.
- Avec une licence complète : passe le VPN en AES-256, et ajoute un profil antivirus et IPS sur la politique de sortie (lab 3.04).

## Questions d'entretien

1. Que fait un FortiGate d'un flux qu'aucune politique n'autorise ? Comment le prouver ?
2. Où se configure la NAT de sortie sur un FortiGate ? Et sur un ASA ?
3. Qu'est-ce qu'une VIP ? Faut-il utiliser l'adresse publique ou privée dans la politique ?
4. VPN par politique ou par routage : lequel choisir sur un FortiGate, et pourquoi ?
5. À quoi sert une route *blackhole* vers les réseaux du VPN ?
6. Comment dépanner un tunnel qui ne monte pas entre un FortiGate et un routeur Cisco ?

## Solution

[SOLUTION.md](SOLUTION.md), avec les configurations de [FGT-BX](configs/solution/FGT-BX.cfg) et de [SIEGE](configs/solution/SIEGE.cfg).
