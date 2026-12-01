# NetCorp 01 · Le premier bureau de Lyon

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 4 h |
| **Type** | Lab de synthèse, fil rouge (étape 1 sur 10) |
| **Blueprint** | CCNA v2.0 : 1.7, 2.1, 2.2, 2.3, 2.5, 4.1, 4.3, 5.6 |
| **Prérequis** | Labs 1.01 à 1.08 |
| **À faire après** | Lab 1.08. L'état final de ce lab sert de point de départ à NetCorp 02. |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Parties du cahier des charges** : Commutation · EtherChannel et Spanning Tree · Routage et NAT · Services · Sécurité de base · Recette et documentation
> - **Points du blueprint** : CCNA v2.0 : 1.7, 2.1, 2.2, 2.3, 2.5, 4.1, 4.3, 5.6
> - **Avant de commencer** : Labs 1.01 à 1.08
> - **Au programme** : un cahier des charges en 6 parties, noté sur 100, 10 tests de validation
> - **Fiches de révision** : [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [Services IP (DHCP, DNS, NTP)](../../docs/fiches/services-ip.md) · [Spanning Tree](../../docs/fiches/spanning-tree.md) · [EtherChannel](../../docs/fiches/etherchannel.md) · [NAT / PAT](../../docs/fiches/nat.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Le contexte client

**NetCorp** est une PME de 40 personnes qui vient d'emménager dans son premier bureau, à Lyon, sur deux étages. Tu es l'ingénieur réseau de l'intégrateur qui a remporté le marché. Le matériel est câblé et chaque équipement n'a que son nom d'hôte : à toi de livrer un réseau opérationnel, sécurisé et documenté, conforme au cahier des charges ci-dessous.

Ce lab est noté sur **100 points**, comme une recette client. Une exigence non vérifiable par un test n'est pas considérée comme livrée.

## Topologie

![Topologie NetCorp 01](topology.svg)

<!-- labgen:resources:start -->
**9 nœuds** : 1 × Routeur IOL-XE 17.15, 1 × Routeur opérateur (IOL-XE), 3 × Switch IOL-L2-XE 17.15, 1 × Linux Lubuntu 20.04 (bureau), 3 × PC virtuel (VPCS)  
**RAM estimée** : ~4.4 Go · Fichier EVE : [`eve/Lab-NC-01-NetCorp-01.zip`](eve/Lab-NC-01-NetCorp-01.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **LYO-RTR1** | Ethernet0/0 | - | LYO-SW1 e0/0 |
| **LYO-RTR1** | Ethernet0/0.10 | `10.1.10.254/24` | Passerelle VLAN 10 ADMIN |
| **LYO-RTR1** | Ethernet0/0.20 | `10.1.20.254/24` | Passerelle VLAN 20 USERS |
| **LYO-RTR1** | Ethernet0/0.30 | `10.1.30.254/24` | Passerelle VLAN 30 SERVEURS |
| **LYO-RTR1** | Ethernet0/0.99 | `10.1.99.254/24` | Passerelle VLAN 99 MGMT |
| **LYO-RTR1** | Ethernet0/1 | `203.0.113.2/30` | ISP1 e0/1 |
| **LYO-RTR1** | Loopback0 | `10.1.255.1/32` | Loopback (source des services) |
| **ISP1** | Ethernet0/1 | `203.0.113.1/30` | LYO-RTR1 e0/1 |
| **ISP1** | Loopback1 | `198.51.100.1/24` | Internet (www.example.lab) |
| **ISP1** | Loopback2 | `198.51.100.53/32` | DNS de l'opérateur |
| **ISP1** | Loopback3 | `198.51.100.123/32` | NTP de l'opérateur |
| **LYO-SW1** | Ethernet0/0 | - | LYO-RTR1 e0/0 |
| **LYO-SW1** | Ethernet0/1 | - | LYO-SW2 e0/1 |
| **LYO-SW1** | Ethernet0/2 | - | LYO-SW2 e0/2 |
| **LYO-SW1** | Ethernet1/0 | - | LYO-SRV1 e0 |
| **LYO-SW1** | Ethernet1/1 | - | LYO-SW3 e0/1 |
| **LYO-SW1** | Ethernet1/2 | - | LYO-SW3 e0/2 |
| **LYO-SW1** | Vlan99 | `10.1.99.11/24` | Management |
| **LYO-SW2** | Ethernet0/1 | - | LYO-SW1 e0/1 |
| **LYO-SW2** | Ethernet0/2 | - | LYO-SW1 e0/2 |
| **LYO-SW2** | Ethernet0/3 | - | LYO-SW3 e0/3 |
| **LYO-SW2** | Ethernet1/0 | - | PC-ADM1 eth0 |
| **LYO-SW2** | Ethernet1/1 | - | PC-USR1 eth0 |
| **LYO-SW2** | Vlan99 | `10.1.99.12/24` | Management |
| **LYO-SW3** | Ethernet0/1 | - | LYO-SW1 e1/1 |
| **LYO-SW3** | Ethernet0/2 | - | LYO-SW1 e1/2 |
| **LYO-SW3** | Ethernet0/3 | - | LYO-SW2 e0/3 |
| **LYO-SW3** | Ethernet1/0 | - | PC-USR2 eth0 |
| **LYO-SW3** | Vlan99 | `10.1.99.13/24` | Management |
| **LYO-SRV1** | e0 | `10.1.30.10/24` | LYO-SW1 e1/0 |
| **PC-ADM1** | eth0 | - | LYO-SW2 e1/0 |
| **PC-USR1** | eth0 | - | LYO-SW2 e1/1 |
| **PC-USR2** | eth0 | - | LYO-SW3 e1/0 |
<!-- labgen:addressing:end -->

| VLAN | Nom | Réseau | Passerelle | Remarques |
|---|---|---|---|---|
| 10 | ADMIN | 10.1.10.0/24 | .254 | Direction et comptabilité, adresses par DHCP |
| 20 | USERS | 10.1.20.0/24 | .254 | Utilisateurs, adresses par DHCP |
| 30 | SERVEURS | 10.1.30.0/24 | .254 | LYO-SRV1 en 10.1.30.10 (statique) |
| 99 | MGMT | 10.1.99.0/24 | .254 | Management des switchs (.11, .12, .13), **pas d'accès Internet** |
| 666 | PARKING | - | - | Ports inutilisés |
| 999 | NATIF | - | - | VLAN natif des trunks |

**Services fournis par l'opérateur ISP1** : DNS `198.51.100.53`, NTP `198.51.100.123`, site de test `www.example.lab` (198.51.100.1).

**Identifiants** : domaine `netcorp.lab`, utilisateur `admin`, mot de passe et enable secret `NetCorp!2026`.

## Mise en place

1. Importe `eve/Lab-NC-01-NetCorp-01.zip` et démarre tous les nœuds.
2. Les équipements NetCorp n'ont que leur nom d'hôte, et LYO-RTR1 l'adresse de son lien opérateur. ISP1 est configuré : ne le modifie pas.
3. Garde les ports utilisés tels qu'indiqués sur le schéma.

## Cahier des charges

### A. Commutation (20 points)

| N° | Exigence | Pts |
|---|---|---|
| A1 | VTP en mode transparent sur les trois switchs. Les VLAN du plan existent partout, avec leurs noms. | 3 |
| A2 | Ports d'accès en mode accès statique, sans DTP, avec une description et dans le bon VLAN. | 4 |
| A3 | Les ports d'accès des hôtes et du serveur sont en PortFast avec BPDU Guard. | 3 |
| A4 | Les ports inutilisés sont dans le VLAN 666, désactivés, avec la description `INUTILISE`. | 3 |
| A5 | Tous les trunks sont en 802.1Q statique, DTP désactivé, VLAN natif 999. Chaque trunk n'autorise que les VLAN nécessaires (le VLAN 30 ne sort pas de LYO-SW1). | 5 |
| A6 | CDP reste actif entre équipements réseau. LLDP est activé sur les trois switchs. | 2 |

### B. EtherChannel et Spanning Tree (20 points)

| N° | Exigence | Pts |
|---|---|---|
| B1 | Po1 (LYO-SW1 ↔ LYO-SW2) et Po2 (LYO-SW1 ↔ LYO-SW3) en LACP, actif des deux côtés, configurés en trunk sur l'interface Port-channel. | 6 |
| B2 | Rapid PVST+ sur les trois switchs. | 3 |
| B3 | LYO-SW1 est pont racine de tous les VLAN (priorité 4096), LYO-SW2 est racine secondaire (8192). | 5 |
| B4 | Le trunk de secours LYO-SW2 ↔ LYO-SW3 est bloqué **côté LYO-SW3** pour tous les VLAN. | 3 |
| B5 | Aucun switch d'accès ne doit pouvoir devenir racine (protection sur LYO-SW1). | 3 |

### C. Routage et NAT (20 points)

| N° | Exigence | Pts |
|---|---|---|
| C1 | LYO-RTR1 route entre les VLAN 10, 20, 30 et 99 (router-on-a-stick). | 6 |
| C2 | Route par défaut vers l'opérateur. | 2 |
| C3 | Les VLAN 10, 20 et 30 accèdent à Internet par PAT sur l'adresse de e0/1. | 8 |
| C4 | Le VLAN 99 ne doit **pas** pouvoir joindre Internet. | 2 |
| C5 | Loopback0 `10.1.255.1/32` sur LYO-RTR1, utilisée comme source des services internes. | 2 |

### D. Services (20 points)

| N° | Exigence | Pts |
|---|---|---|
| D1 | LYO-RTR1 distribue les adresses des VLAN 10 et 20 par DHCP (bail d'un jour, `.200` à `.254` exclues), avec la passerelle, le DNS de l'opérateur et le domaine `netcorp.lab`. | 6 |
| D2 | LYO-RTR1 résout les noms via le DNS de l'opérateur. Les PC joignent `www.example.lab` par son nom. | 3 |
| D3 | Tous les équipements ont le fuseau CET/CEST et un horodatage des journaux à la milliseconde. LYO-RTR1 se synchronise sur le NTP de l'opérateur et les switchs sur LYO-RTR1. | 5 |
| D4 | LYO-SRV1 a son adresse fixe et reçoit les journaux Syslog (niveau informational et plus graves) de LYO-RTR1 et des trois switchs. | 6 |

### E. Sécurité de base (10 points)

| N° | Exigence | Pts |
|---|---|---|
| E1 | Mots de passe chiffrés dans la configuration. Enable secret et utilisateur `admin` (privilège 15) en scrypt. | 3 |
| E2 | Administration à distance en **SSH v2 uniquement**, avec authentification locale. Déconnexion après 10 min d'inactivité. | 4 |
| E3 | Bannière légale, serveur HTTP désactivé. Les switchs sont administrables sur le VLAN 99, avec une passerelle par défaut. | 3 |

### F. Recette et documentation (10 points)

| N° | Exigence | Pts |
|---|---|---|
| F1 | Exécute tous les tests de la recette ci-dessous et remplis le procès-verbal [`LIVRABLE.md`](LIVRABLE.md). | 6 |
| F2 | Sauvegarde les configurations, exporte-les dans EVE (*Export all CFGs*) et versionne-les dans ton propre dépôt Git. | 4 |

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **VLAN et trunks** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Un port en `switchport mode dynamic auto` des deux côtés ne formera **jamais** de trunk : au moins un côté doit être `desirable` ou `trunk`. Vérifie avec `show interfaces trunk`, pas seulement `show vlan`.
>   - Le VLAN natif doit être identique aux deux extrémités d'un trunk (`%CDP-4-NATIVE_VLAN_MISMATCH`) ; sinon le trafic non étiqueté change de VLAN en silence.
>   - Un VLAN qui n'existe pas dans la base du switch n'est pas transporté même s'il est autorisé sur le trunk : `show vlan brief` avant `show interfaces trunk`.
>   - `switchport trunk allowed vlan 10` **remplace** la liste ; pour ajouter, c'est `allowed vlan add 10`. Erreur classique qui coupe tous les autres VLAN.
>   - En VTP serveur/client, un switch avec un numéro de révision supérieur écrase la base de VLAN de tout le domaine : passe les nouveaux switches en `transparent` ou remets la révision à zéro (changer le nom de domaine) avant de les raccorder.
> - **Services IP (DHCP, DNS, NTP)** ([fiche](../../docs/fiches/services-ip.md))
>   - Sans `ip helper-address` sur l'interface **côté clients**, le broadcast DHCP ne traverse pas le routeur ; et le serveur doit avoir une route de retour vers le sous-réseau des clients (l'adresse source du relais est l'interface du routeur).
>   - `ip helper-address` relaie aussi TFTP, DNS, NetBIOS, TACACS, etc. (8 ports UDP) : `no ip forward-protocol udp …` pour limiter.
>   - Le pool DHCP du routeur est choisi par le **sous-réseau de l'interface réceptrice** (ou du relais) : un pool dont le `network` ne correspond à aucune interface ne sert jamais.
>   - NTP met plusieurs minutes à se synchroniser (`show ntp associations` : `*` devant le pair) ; `ntp master` sans source externe est une horloge locale, utile en lab, à stratum 8 par défaut.
> - **Spanning Tree** ([fiche](../../docs/fiches/spanning-tree.md))
>   - `spanning-tree portfast` sur un port vers un autre switch crée une boucle temporaire ; associe toujours PortFast à BPDU Guard (`spanning-tree portfast bpduguard default`).
>   - Un port mis en `err-disabled` par BPDU Guard ne revient pas seul : `shutdown` / `no shutdown` ou `errdisable recovery cause bpduguard`.
>   - La priorité de pont se règle par multiples de 4096 ; `spanning-tree vlan 10 root primary` recalcule la priorité **à l'instant t** et ne protège pas contre un futur switch de priorité plus basse : préfère Root Guard sur les ports vers l'accès.
>   - En MST, région = nom + révision + **table VLAN→instance** identiques ; une seule différence (même un VLAN non utilisé) crée deux régions. Vérifie `show spanning-tree mst configuration` et son *digest*.
> - **EtherChannel** ([fiche](../../docs/fiches/etherchannel.md))
>   - `active`/`active` ou `active`/`passive` pour LACP, `desirable`/`auto` pour PAgP ; `on` des deux côtés seulement, et jamais `on` face à un protocole : le lien monte d'un côté et boucle.
>   - Tous les ports membres doivent être identiques : vitesse, duplex, mode trunk/access, VLAN natif, liste de VLAN autorisés. Un écart suspend le port (`show etherchannel summary`, drapeau `s`).
>   - Configure le `port-channel` (trunk, VLAN) sur l'interface logique **après** sa création ; une configuration posée sur un seul membre avant le `channel-group` crée l'incohérence.
>   - En L3, `no switchport` sur les membres **avant** `channel-group`, puis l'adresse IP sur le port-channel, jamais sur un membre.
<!-- labgen:pieges:end -->

## Recette (tests de validation)

| N° | Test | Résultat attendu |
|---|---|---|
| R1 | `ip dhcp` sur chaque PC | PC-ADM1 en 10.1.10.x, les PC-USR en 10.1.20.x, avec la passerelle .254 et le DNS 198.51.100.53 |
| R2 | PC-USR1 → PC-USR2 | Ping OK (même VLAN, à travers les EtherChannel) |
| R3 | PC-ADM1 → PC-USR1, PC-ADM1 → LYO-SRV1 | Ping OK (inter-VLAN) |
| R4 | Chaque PC → `www.example.lab` | Résolution DNS et ping OK |
| R5 | LYO-SW1 → `198.51.100.1` (source Vlan99) | **Échec attendu** (C4) |
| R6 | Sur LYO-SRV1, `tail -f /var/log/syslog` pendant un `shutdown`/`no shutdown` d'un port inutilisé | Messages de LYO-RTR1 et des switchs, horodatés en CET/CEST |
| R7 | `show ntp status` sur les switchs | `Clock is synchronized, stratum 4, reference is 10.1.99.254` |
| R8 | Depuis LYO-SRV1 : `ssh admin@10.1.99.12` | Connexion OK. Le même test en telnet échoue. |
| R9 | Ping continu PC-USR1 → PC-USR2, puis coupure d'un membre de Po1 (des deux côtés) | 0 ou 1 perte |
| R10 | Ping continu PC-USR1 → LYO-SRV1, puis coupure complète de Po1 (tous les membres, des deux côtés) | Bascule par le trunk de secours en moins de 3 s |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `ip dhcp` sur chaque PC → PC-ADM1 en 10.1.10.x, les PC-USR en 10.1.20.x, avec la passerelle .254 et le DNS 198.51.100.53
> - [ ] PC-USR1 → PC-USR2 → Ping OK (même VLAN, à travers les EtherChannel)
> - [ ] PC-ADM1 → PC-USR1, PC-ADM1 → LYO-SRV1 → Ping OK (inter-VLAN)
> - [ ] Chaque PC → `www.example.lab` → Résolution DNS et ping OK
> - [ ] LYO-SW1 → `198.51.100.1` (source Vlan99) → Échec attendu (C4)
> - [ ] Sur LYO-SRV1, `tail -f /var/log/syslog` pendant un `shutdown`/`no shutdown` d'un port inutilisé → Messages de LYO-RTR1 et des switchs, horodatés en CET/CEST
> - [ ] `show ntp status` sur les switchs → `Clock is synchronized, stratum 4, reference is 10.1.99.254`
> - [ ] Depuis LYO-SRV1 : `ssh admin@10.1.99.12` → Connexion OK. Le même test en telnet échoue.
> - [ ] Ping continu PC-USR1 → PC-USR2, puis coupure d'un membre de Po1 (des deux côtés) → 0 ou 1 perte
> - [ ] Ping continu PC-USR1 → LYO-SRV1, puis coupure complète de Po1 (tous les membres, des deux côtés) → Bascule par le trunk de secours en moins de 3 s
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
>
> **Récapitulatif** : note-toi sur 100 avec le barème du cahier des charges (Commutation · EtherChannel et Spanning Tree · Routage et NAT · Services · Sécurité de base · Recette et documentation) ; en dessous de 80, refais les parties faibles avant de passer à la suite.
<!-- labgen:bilan:end -->

## Conseils

- Commence par la commutation (A, puis B), vérifie, puis passe au routage. **Valide chaque couche avant de passer à la suivante.**
- Écris tes configurations dans un éditeur de texte, puis colle-les : c'est plus rapide et ça te donne une trace.
- Pour générer les clés SSH, il faut un nom d'hôte et un nom de domaine : `crypto key generate rsa modulus 2048`.

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/). Les configurations finales servent de configuration initiale à NetCorp 02.
