# Lab 1.14 · VPN IPsec site à site : crypto map et VTI

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 3 h |
| **Blueprint** | CCNA v2.0 : 4.5 (VPN IPsec site à site et accès distant), 4.3 (NAT) |
| **Prérequis** | Labs 0.03, 1.06 et 1.08 |
| **Technologies** | IKEv2 (proposition, politique, trousseau de clés, profil), ESP en mode tunnel, *transform-set*, crypto map et trafic « intéressant », exemption de NAT, interface tunnel virtuelle (VTI), OSPF dans le tunnel, dépannage IPsec |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : IKEv2 (proposition, politique, trousseau de clés, profil) · ESP en mode tunnel · *transform-set* · crypto map et trafic « intéressant » · exemption de NAT · interface tunnel virtuelle (VTI) · OSPF dans le tunnel · dépannage IPsec
> - **Points du blueprint** : CCNA v2.0 : 4.5 (VPN IPsec site à site et accès distant), 4.3 (NAT)
> - **Avant de commencer** : Labs 0.03, 1.06 et 1.08
> - **Au programme** : 11 tâches, 7 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 15 min · P2 ≈ 1 h 05 · P3 ≈ 50 min · P4 ≈ 35 min · P5 ≈ 15 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [IPsec, IKEv2 et VTI](../../docs/fiches/ipsec.md) · [Méthode de dépannage](../../docs/fiches/depannage.md) · [OSPF](../../docs/fiches/ospf.md) · [NAT / PAT](../../docs/fiches/nat.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

NetCorp ouvre une agence. Les deux sites ont chacun un accès Internet chez le même opérateur et naviguent déjà par PAT. Les postes de l'agence doivent maintenant joindre ceux du siège, et une liaison louée coûterait trop cher. Tu vas monter un **VPN IPsec** à travers Internet : d'abord avec une crypto map, la méthode historique, puis avec une interface tunnel, la méthode moderne qui permet de faire passer un protocole de routage.

## Objectifs

- Comprendre ce que protège IPsec et comment se déroule la négociation IKEv2.
- Configurer un VPN IPsec par crypto map et identifier le trafic à chiffrer.
- Résoudre le conflit classique entre NAT et VPN.
- Vérifier l'état des associations de sécurité (SA) et les compteurs de paquets chiffrés.
- Migrer vers une interface tunnel virtuelle (VTI) et y faire tourner OSPF.
- Dépanner une négociation qui échoue.

## Topologie

![Topologie du lab 1.14](topology.svg)

<!-- labgen:resources:start -->
**5 nœuds** : 2 × PC virtuel (VPCS), 2 × Catalyst 8000V 17.9.4a, 1 × Routeur opérateur (IOL-XE)  
**RAM estimée** : ~8.6 Go · Fichier EVE : [`eve/Lab-1-14-VPN-IPsec.zip`](eve/Lab-1-14-VPN-IPsec.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **PC1** | eth0 | `192.168.1.10/24` | R1 Gi1 |
| **R1** | GigabitEthernet1 | `192.168.1.254/24` | PC1 eth0 |
| **R1** | GigabitEthernet2 | `203.0.113.2/30` | ISP e0/1 |
| **R1** | Tunnel0 | `172.16.12.1/30` | VTI vers R2 (partie 3) |
| **ISP** | Ethernet0/1 | `203.0.113.1/30` | R1 Gi2 |
| **ISP** | Ethernet0/2 | `203.0.113.5/30` | R2 Gi2 |
| **ISP** | Loopback1 | `198.51.100.1/24` | Simule Internet |
| **R2** | GigabitEthernet1 | `192.168.2.254/24` | PC2 eth0 |
| **R2** | GigabitEthernet2 | `203.0.113.6/30` | ISP e0/2 |
| **R2** | Tunnel0 | `172.16.12.2/30` | VTI vers R1 (partie 3) |
| **PC2** | eth0 | `192.168.2.10/24` | R2 Gi1 |
<!-- labgen:addressing:end -->

## Paramètres du VPN

| Paramètre | Valeur |
|---|---|
| Négociation | IKEv2 : chiffrement AES-CBC 256, intégrité SHA-256, groupe Diffie-Hellman 19 |
| Authentification | Clé prépartagée `Vpn!Lab2026` |
| Protection des données | ESP, AES 256, HMAC SHA-256, mode tunnel |
| Trafic protégé | Entre `192.168.1.0/24` (siège) et `192.168.2.0/24` (agence) |
| Noms imposés | Proposition `PROP-AES256`, politique `POL-VPN`, trousseau `KR-VPN`, profil `PROF-AGENCE` (sur R1) ou `PROF-SIEGE` (sur R2), *transform-set* `TS-AES256`, crypto map `CMAP`, profil IPsec `IPSEC-VTI` |

## Mise en place

1. Importe `eve/Lab-1-14-VPN-IPsec.zip` et démarre tous les nœuds. **R1 et R2 sont des Catalyst 8000V** : compte 3 à 5 minutes de démarrage et 4 Go de RAM chacun. Sans licence, leur débit est limité, ce qui ne gêne pas les tests.
2. Les deux sites ont leur adressage, une route par défaut vers l'ISP et du PAT vers Internet (ACL standard `NAT-LAN`).
3. **ISP** ne connaît que les réseaux publics. Ne le modifie pas.

## Règles

- Aucune route vers les réseaux privés sur l'ISP.
- Pas de route statique vers le LAN distant en partie 2 : c'est la crypto map qui décide du trafic à chiffrer.

## Tâches

### Partie 1 : constat

**Tâche 1.** Depuis PC1, pingue `198.51.100.1`, puis PC2 (`192.168.2.10`). Pourquoi le premier ping fonctionne-t-il et pas le second ? Où le paquet vers PC2 est-il jeté ?

### Partie 2 : VPN par crypto map

**Tâche 2.** Sur R1 et R2, configure les éléments IKEv2 avec les paramètres et les noms imposés : proposition, politique, trousseau, profil.

**Tâche 3.** Configure la phase IPsec : *transform-set*, ACL étendue `VPN-SIEGE-AGENCE` (sur R1) ou `VPN-AGENCE-SIEGE` (sur R2) qui décrit le trafic à protéger, crypto map `CMAP` (séquence 10) appliquée à l'interface WAN.

**Tâche 4.** Depuis PC1, pingue PC2. Le ping échoue toujours, et `show crypto ipsec sa` montre des compteurs à zéro. Trouve la cause, puis corrige **sans retirer le PAT** : les PC doivent toujours naviguer sur Internet.

**Tâche 5.** Une fois le ping fonctionnel, vérifie :
- l'état de la négociation IKEv2 (`show crypto ikev2 sa`) ;
- les compteurs de paquets chiffrés et déchiffrés (`show crypto ipsec sa`) ;
- ce que voit l'opérateur : capture sur le lien ISP–R1 (lab 0.03), puis filtre `esp or isakmp`. Peux-tu lire le contenu des pings ?

### Partie 3 : VPN par interface tunnel (VTI)

**Tâche 6.** Retire la crypto map de l'interface WAN. Crée le profil IPsec `IPSEC-VTI`, qui réutilise le *transform-set* et le profil IKEv2, puis une interface `Tunnel0` en mode IPsec : `172.16.12.1/30` sur R1, `.2` sur R2. Le trafic entre les LAN doit passer par le tunnel.

**Tâche 7.** Remplace tes routes statiques par **OSPF** (processus 1, zone 0) sur l'interface tunnel et les LAN (passifs). Pourquoi aurait-il été difficile de faire tourner OSPF avec la crypto map ?

**Tâche 8.** L'exemption de NAT de la partie 2 est-elle encore nécessaire avec la VTI ? Explique.

### Partie 4 : dépannage

**Tâche 9.** Sur R2, change la clé prépartagée (ajoute un caractère). Réinitialise les sessions (`clear crypto session`) et refais le ping. Que montrent `show crypto ikev2 sa` et `debug crypto ikev2` ? Rétablis la bonne clé.

**Tâche 10.** Sur R2, remplace le groupe Diffie-Hellman par le 14. Que se passe-t-il ? Quelle phase de la négociation échoue ? Rétablis, puis sauvegarde les deux routeurs.

### Partie 5 : les autres VPN (papier)

**Tâche 11.** *(Papier)* Le lab n'a monté que des VPN **site à site** en mode tunnel. Complète le tableau pour les autres formes de VPN que tu rencontreras, et dis pour chacune quand on la choisit :

| VPN | Protocoles | Mode IPsec (tunnel ou transport) | Qui termine le tunnel | Cas d'usage |
|---|---|---|---|---|
| Site à site IPsec (ce lab) | | | | |
| Accès distant IPsec/IKEv2 (client sur le poste) | | | | |
| Accès distant SSL/TLS (client ou navigateur) | | | | |
| GRE protégé par IPsec, DMVPN | | | | |
| WireGuard | | | | |

Dans quel cas le mode **transport** est-il préférable au mode tunnel, et pourquoi le mode tunnel est-il obligatoire pour un VPN site à site entre deux passerelles ?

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
> - **Méthode de dépannage** ([fiche](../../docs/fiches/depannage.md))
>   - Changer deux choses à la fois : si ça remarche, tu ne sais pas pourquoi ; si ça casse davantage, tu ne sais pas quoi défaire. Une action, une vérification, une note.
>   - Partir de l'hypothèse avant des faits : le ticket dit « le VPN est tombé », la panne est un câble ; commence par `show ip interface brief`, `show cdp neighbors`, `show logging` **avant** toute commande spécifique.
>   - Oublier le chemin de retour : un ping qui échoue se dépanne depuis les **deux** bouts (`traceroute` dans chaque sens) ; la moitié des « routes manquantes » manquent côté destination.
>   - Un `debug` sans `debug condition` ni ACL sur un routeur chargé peut le faire tomber : `terminal monitor`, `logging buffered debugging`, et `undebug all` prêt dans le presse-papiers.
> - **OSPF** ([fiche](../../docs/fiches/ospf.md))
>   - Adjacence bloquée en `EXSTART`/`EXCHANGE` : presque toujours un écart de **MTU** (`ip ospf mtu-ignore` masque le problème, aligne les MTU à la place).
>   - Pas de voisin du tout : zone, `hello`/`dead`, type de réseau, authentification, masque sur un réseau non-broadcast ou sous-réseau différent. `debug ip ospf adj` dit lequel.
>   - Les deux côtés d'un lien doivent avoir le **même type de réseau** (broadcast ↔ point-to-point : voisins FULL mais routes absentes à cause des LSA de type 2 incohérents).
>   - `network 10.0.0.0 0.0.0.255 area 0` utilise un masque **inversé** ; et une interface comptée dans deux `network` prend le premier qui correspond (le plus précis).
> - **NAT / PAT** ([fiche](../../docs/fiches/nat.md))
>   - Sans `ip nat inside` **et** `ip nat outside` sur les bonnes interfaces, la règle existe mais rien n'est traduit : `show ip nat statistics` montre les interfaces.
>   - L'ACL du NAT décrit le trafic à traduire : avec `permit ip any any`, le trafic entre LAN internes passe aussi par le NAT ; exclure les réseaux internes (`deny`) avant le `permit`.
>   - `ip nat inside source list 1 interface e0/0 overload` : sans `overload`, un seul hôte à la fois sort (NAT dynamique un pour un sur une adresse).
>   - Une traduction en cours bloque la suppression de la règle (`%Dynamic mapping in use`) : `clear ip nat translation *` d'abord.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show crypto ikev2 sa` | Une SA `READY`, entre `203.0.113.2/500` et `203.0.113.6/500`, AES-CBC 256, SHA-256, DH 19 |
| `show crypto ipsec sa` | `#pkts encaps` et `#pkts decaps` qui augmentent pendant un ping entre les LAN |
| `show crypto session` | `Session status: UP-ACTIVE` |
| Partie 2 : `show ip nat translations` sur R1 pendant un ping vers PC2 | Aucune traduction pour ce flux |
| Partie 3 : `show ip ospf neighbor` | Voisin sur `Tunnel0` en `FULL` |
| Partie 3 : `show ip route ospf` | `192.168.2.0/24` via `172.16.12.2`, `Tunnel0` |
| Capture sur le lien ISP–R1 | Uniquement de l'IKE (UDP 500) et de l'ESP (protocole 50) entre les deux sites |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show crypto ikev2 sa` → Une SA `READY`, entre `203.0.113.2/500` et `203.0.113.6/500`, AES-CBC 256, SHA-256, DH 19
> - [ ] `show crypto ipsec sa` → `#pkts encaps` et `#pkts decaps` qui augmentent pendant un ping entre les LAN
> - [ ] `show crypto session` → `Session status: UP-ACTIVE`
> - [ ] Partie 2 : `show ip nat translations` sur R1 pendant un ping vers PC2 → Aucune traduction pour ce flux
> - [ ] Partie 3 : `show ip ospf neighbor` → Voisin sur `Tunnel0` en `FULL`
> - [ ] Partie 3 : `show ip route ospf` → `192.168.2.0/24` via `172.16.12.2`, `Tunnel0`
> - [ ] Capture sur le lien ISP–R1 → Uniquement de l'IKE (UDP 500) et de l'ESP (protocole 50) entre les deux sites
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : IKEv2 (proposition, politique, trousseau de clés, profil) · ESP en mode tunnel · *transform-set* · crypto map et trafic « intéressant » · exemption de NAT · interface tunnel virtuelle (VTI) · OSPF dans le tunnel · dépannage IPsec.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : qui connaît 192.168.2.0/24 ?</summary>

R1 envoie le paquet à l'ISP par sa route par défaut, après l'avoir traduit en `203.0.113.2`. L'ISP ne connaît pas `192.168.2.0/24` : le paquet est jeté. Même sans NAT, aucun opérateur ne route les adresses privées.
</details>

<details>
<summary>Tâche 4 : l'ordre des opérations</summary>

Sur l'interface de sortie, IOS applique la **NAT avant le chiffrement**. Le paquet de PC1 est d'abord traduit en `203.0.113.2`, puis comparé à l'ACL de la crypto map, qui attend `192.168.1.0/24` en source : il ne correspond plus. Il faut exclure de la NAT le trafic entre les deux LAN. L'ACL de NAT devient une ACL **étendue** : supprime d'abord l'ACL standard du même nom.
</details>

<details>
<summary>Tâche 6 : syntaxe de la VTI</summary>

```
crypto ipsec profile IPSEC-VTI
 set transform-set TS-AES256
 set ikev2-profile PROF-AGENCE
interface Tunnel0
 ip address 172.16.12.1 255.255.255.252
 tunnel source GigabitEthernet2
 tunnel destination 203.0.113.6
 tunnel mode ipsec ipv4
 tunnel protection ipsec profile IPSEC-VTI
```
</details>

<details>
<summary>Tâche 9 : lire les messages IKEv2</summary>

Avec une clé différente, l'échange IKE_SA_INIT (algorithmes, Diffie-Hellman) réussit, mais l'échange IKE_AUTH échoue : chaque côté vérifie l'authentification de l'autre avec sa propre clé.
</details>

## Pour aller plus loin

- Ajoute un troisième site et compare : combien de crypto maps et de VTI faudrait-il en maillage complet ? C'est le problème que résout **DMVPN** (lab 2.21).
- Remplace la clé prépartagée par des certificats (lab 2.22).
- **VPN d'accès distant** : un utilisateur nomade se connecte avec un client (Cisco Secure Client, FortiClient) en IPsec ou en TLS. Le lab 3.03 le propose en option sur le FortiGate.
- Fais passer de l'IPv6 dans la VTI (`tunnel mode ipsec ipv6` ou double pile dans le tunnel).

## Questions d'entretien

1. Quels services de sécurité IPsec apporte-t-il ?
2. Quelle est la différence entre ESP et AH ? Pourquoi AH n'est-il presque plus utilisé ?
3. Que se passe-t-il pendant les échanges IKE_SA_INIT et IKE_AUTH d'IKEv2 ?
4. Pourquoi faut-il exclure le trafic VPN de la NAT ?
5. Quels sont les avantages d'une VTI sur une crypto map ?
6. Quelle est la différence entre un VPN site à site et un VPN d'accès distant ?

## Solution

[SOLUTION.md](SOLUTION.md), [`configs/solution/R1.cfg`](configs/solution/R1.cfg) et [`configs/solution/R2.cfg`](configs/solution/R2.cfg) (état final, partie 3).
