# Lab 3.04 · FortiGate : SD-WAN à deux opérateurs et profils de sécurité

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h |
| **Blueprint** | Hors CCIE EI (SD-WAN et sécurité Fortinet) ; à rapprocher d'ENCOR v1.2 1.2 (SD-WAN) |
| **Prérequis** | Lab 3.03, [FortiGate-VM en licence d'essai](../../docs/fortigate-essai.md) |
| **Technologies** | FortiGate-VM 7.6 : SD-WAN (zone, membres, route statique vers la zone), *performance SLA* (sondes, seuils de latence, de gigue et de pertes), règles SD-WAN (mode SLA, mode manuel), règle implicite, profils de sécurité en mode flux : antivirus, filtrage d'URL statique, contrôle applicatif, IPS ; inspection des certificats contre inspection approfondie |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : FortiGate-VM 7.6 : SD-WAN (zone, membres, route statique vers la zone) · *performance SLA* (sondes, seuils de latence, de gigue et de pertes) · règles SD-WAN (mode SLA, mode manuel) · règle implicite · profils de sécurité en mode flux : antivirus · filtrage d'URL statique · contrôle applicatif · IPS ; inspection des certificats contre inspection approfondie
> - **Points du blueprint** : Hors CCIE EI (SD-WAN et sécurité Fortinet) ; à rapprocher d'ENCOR v1.2 1.2 (SD-WAN)
> - **Avant de commencer** : Lab 3.03, [FortiGate-VM en licence d'essai](../../docs/fortigate-essai.md)
> - **Au programme** : 10 tâches, 7 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 2 h 25 · P2 ≈ 1 h 35 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [SD-WAN](../../docs/fiches/sdwan.md) · [Pare-feu (ASA, FortiGate)](../../docs/fiches/parefeu.md) · [Adressage et routage statique](../../docs/fiches/routage-statique.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

L'agence de Bordeaux (lab 3.03) reçoit un **second accès Internet**, chez un autre opérateur. NetCorp veut s'en servir intelligemment avec le **SD-WAN** du FortiGate : le web part par le meilleur lien du moment, le reste par un lien choisi, et une panne d'opérateur passe inaperçue. En même temps, l'agence n'ayant pas de pare-feu central sur son chemin vers Internet, NetCorp active les **profils de sécurité** sur la sortie.

Le lab tient dans la licence d'essai : 3 interfaces (`port1` à `port3`), **une seule** politique et **une seule** route.

## Objectifs

- Construire un SD-WAN à deux membres avec une mesure de qualité (SLA) et des règles de pilotage.
- Vérifier le choix du lien, puis provoquer une panne et une dégradation.
- Activer et tester l'antivirus, le filtrage d'URL, le contrôle applicatif et l'IPS en mode flux.
- Savoir ce qu'on ne peut pas inspecter sans inspection approfondie, et ce qui dépend d'un abonnement FortiGuard.

## Topologie

![Topologie du lab 3.04](topology.svg)

<!-- labgen:resources:start -->
**4 nœuds** : 1 × Routeur opérateur (IOL-XE), 1 × Ubuntu Server 24.04, 1 × FortiGate-VM 7.6.8, 1 × Linux Lubuntu 20.04 (bureau)  
**RAM estimée** : ~5.2 Go · Fichier EVE : [`eve/Lab-3-04-FortiGate-SDWAN.zip`](eve/Lab-3-04-FortiGate-SDWAN.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **INET** | Ethernet0/0 | `100.64.1.1/29` | FGT-BX port1 |
| **INET** | Ethernet0/1 | `100.64.2.1/29` | FGT-BX port2 |
| **INET** | Ethernet0/2 | - | CLOUD (réseau) |
| **INET** | Ethernet0/3 | `192.0.2.1/24` | SRV-EXT e0 |
| **INET** | Loopback1 | `198.51.100.1/24` | Site web public (simulé) |
| **SRV-EXT** | e0 | `192.0.2.80/24` | INET e0/3 |
| **FGT-BX** | port1 | `100.64.1.2/29` | INET e0/0 |
| **FGT-BX** | port2 | `100.64.2.2/29` | INET e0/1 |
| **FGT-BX** | port3 | `10.9.0.254/24` | LAN-BX (réseau) |
| **ADM-BX** | e0 | `10.9.0.10/24` | LAN-BX (réseau) |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| WAN1, opérateur A | `port1`, `100.64.1.2/29`, passerelle `.1` |
| WAN2, opérateur B | `port2`, `100.64.2.2/29`, passerelle `.1` |
| LAN | `port3`, `10.9.0.254/24`, administration HTTPS et SSH |
| Cibles de la mesure SLA | `198.51.100.1` (INET) et `192.0.2.80` (SRV-EXT) |

## Mise en place

1. Importe `eve/Lab-3-04-FortiGate-SDWAN.zip` et démarre tous les nœuds. INET donne au lab un accès réel à Internet par `Cloud0` (NAT).
2. FortiGate : comme au lab 3.03, mot de passe `NetCorp!2026`, socle [`configs/initial/FGT-BX.cfg`](configs/initial/FGT-BX.cfg) collé en console, puis activation de la licence d'essai depuis ADM-BX (`https://10.9.0.254`).
3. ADM-BX : `10.9.0.10/24`, passerelle `10.9.0.254`, DNS `1.1.1.1` (voir le lab 3.03 pour `nmcli`).
4. SRV-EXT : connecte-toi, donne-lui une adresse provisoire, puis récupère et lance [`preparation-srv-ext.sh`](configs/solution/SRV-EXT/preparation-srv-ext.sh) (adresse définitive, pages de test, fichier de test antivirus EICAR, serveur HTTP) :

   ```bash
   IF=$(ip -br link | awk '$1 != "lo" {print $1; exit}')
   sudo ip addr add 192.0.2.80/24 dev $IF && sudo ip route add default via 192.0.2.1
   echo "nameserver 1.1.1.1" | sudo tee /etc/resolv.conf
   wget https://raw.githubusercontent.com/cemah2/RoadToCCIE/main/tome-3-ccie/3.04-fortigate-sdwan-profils/configs/solution/SRV-EXT/preparation-srv-ext.sh
   bash preparation-srv-ext.sh
   ```

## Tâches

### Partie 1 : le SD-WAN

**Tâche 1.** Ajoute `port1` comme membre SD-WAN. Pourquoi le FortiGate refuse-t-il ? Fais le nécessaire, puis crée les deux membres dans la zone `virtual-wan-link` (passerelles `.1`, coût 10 pour WAN2) et une route par défaut vers la **zone**.

**Tâche 2.** Crée la politique `LAN-vers-Internet` (de `port3` vers la zone SD-WAN, NAT, journalisation complète, sans profil pour l'instant). Depuis ADM-BX, lance `curl http://198.51.100.1` et `ping 198.51.100.1`. Par quel lien sortent-ils ? Quelle règle a décidé ? Lis `diagnose sys sdwan service` et la session (`diagnose sys session list`).

**Tâche 3.** Crée la mesure de qualité `SLA-INTERNET` : *ping* toutes les 500 ms vers les deux cibles, sur les deux membres, avec un SLA de 100 ms de latence, 30 ms de gigue et 5 % de pertes. Lis `diagnose sys sdwan health-check`.

**Tâche 4.** Crée deux règles SD-WAN :

| Règle | Trafic | Choix du lien |
|---|---|---|
| `Web-selon-SLA` | HTTP (TCP 80) depuis le LAN | Le premier membre qui respecte le SLA, WAN1 d'abord |
| `Ping-par-WAN2` | ICMP depuis le LAN | WAN2, WAN1 en secours |

Refais les tests de la tâche 2.

**Tâche 5.** Lance un `ping` continu et un téléchargement en boucle depuis ADM-BX, puis coupe l'opérateur A (`shutdown` de e0/0 sur INET). Combien de temps avant que le web passe par WAN2 ? D'où vient ce délai ? Rétablis.

**Tâche 6.** *(EVE-NG Pro)* Dans les propriétés du lien WAN1, ajoute 200 ms de délai. Que devient l'état du membre 1 dans la mesure SLA ? Le web change-t-il de lien ? Le *ping* ? Supprime le délai.

### Partie 2 : les profils de sécurité

**Tâche 7.** Crée un profil antivirus `AV-NETCORP` en mode flux qui bloque sur HTTP, et applique-le à la politique, avec le profil d'inspection SSL `certificate-inspection`. Depuis ADM-BX : `curl http://192.0.2.80/eicar.com.txt`. Que reçois-tu ? Où le voit-on dans les journaux ?

**Tâche 8.** Crée un filtre d'URL statique qui bloque `*/interdit/*`, dans un profil `WEB-NETCORP`. Teste `http://192.0.2.80/interdit/page.html` puis `http://192.0.2.80/`. Pourquoi le filtrage **par catégories** ne fonctionnerait-il pas ici ?

**Tâche 9.** Applique le contrôle applicatif `default` et le capteur IPS `default`. Navigue, connecte-toi en SSH à SRV-EXT, puis lis les applications détectées dans **Log & Report**. Ajoute ensuite, dans l'interface web, un blocage de l'application SSH : la connexion SSH vers SRV-EXT échoue-t-elle ?

**Tâche 10.** *(Papier)* Télécharge le fichier EICAR en HTTPS (`https://secure.eicar.org/eicar.com.txt`, accès Internet réel) : est-il bloqué ? Explique la différence entre `certificate-inspection` et `deep-inspection`, et pourquoi la licence d'essai ne permet pas la seconde. Qu'apporterait un abonnement FortiGuard ?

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
> - **Pare-feu (ASA, FortiGate)** ([fiche](../../docs/fiches/parefeu.md))
>   - Sur l'ASA, le trafic d'un niveau de sécurité élevé vers un niveau bas passe sans ACL, l'inverse est bloqué ; dès qu'une ACL est appliquée en entrée d'une interface, elle **remplace** la règle de niveau (et le `deny any` implicite).
>   - `same-security-traffic permit inter-interface` est nécessaire entre deux interfaces de même niveau ; `intra-interface` pour le *hairpin* (VPN vers VPN).
>   - Le NAT ASA 8.3+ se dépanne dans l'ordre des sections (manuel, objet auto, manuel après) : `packet-tracer input inside tcp 10.1.1.10 1234 8.8.8.8 80` répond en une commande ; apprends-le par cœur.
>   - ICMP n'est pas inspecté par défaut sur l'ASA : les pings sortent mais les réponses sont bloquées sans `inspect icmp` dans la politique globale.
> - **Adressage et routage statique** ([fiche](../../docs/fiches/routage-statique.md))
>   - Une route statique vers une interface Ethernet sans prochain saut oblige le routeur à faire un ARP pour chaque destination : préfère `ip route … <next-hop>` ou `… <interface> <next-hop>`.
>   - Une route flottante (`ip route … 10`) ne bascule que si la route principale **disparaît** de la table : un lien qui reste up mais ne transmet plus ne déclenche rien (d'où IP SLA et `track`).
>   - Le routage est bidirectionnel : le ping échoue souvent parce que le **retour** n'a pas de route, pas l'aller. `traceroute` depuis les deux extrémités.
>   - `ip route 0.0.0.0 0.0.0.0` n'est pas annoncé par les IGP sans `default-information originate` (OSPF) ou `redistribute static` / route par défaut en EIGRP.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `diagnose sys sdwan member` | Deux membres, `port1` et `port2`, coûts 0 et 10 |
| `diagnose sys sdwan health-check` | Les deux membres `alive`, latence et pertes affichées |
| `diagnose sys sdwan service` | Règle 1 : `port1` choisi (SLA respecté) ; règle 2 : `port2` |
| `get router info routing-table all` | Deux routes par défaut, par `port1` et `port2` |
| `curl http://192.0.2.80/eicar.com.txt` (ADM-BX) | Page de blocage du FortiGate |
| `curl http://192.0.2.80/interdit/page.html` (ADM-BX) | Page de blocage |
| Panne de l'opérateur A | Le web passe par `port2` en quelques secondes |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `diagnose sys sdwan member` → Deux membres, `port1` et `port2`, coûts 0 et 10
> - [ ] `diagnose sys sdwan health-check` → Les deux membres `alive`, latence et pertes affichées
> - [ ] `diagnose sys sdwan service` → Règle 1 : `port1` choisi (SLA respecté) ; règle 2 : `port2`
> - [ ] `get router info routing-table all` → Deux routes par défaut, par `port1` et `port2`
> - [ ] `curl http://192.0.2.80/eicar.com.txt` (ADM-BX) → Page de blocage du FortiGate
> - [ ] `curl http://192.0.2.80/interdit/page.html` (ADM-BX) → Page de blocage
> - [ ] Panne de l'opérateur A → Le web passe par `port2` en quelques secondes
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : FortiGate-VM 7.6 : SD-WAN (zone, membres, route statique vers la zone) · *performance SLA* (sondes, seuils de latence, de gigue et de pertes) · règles SD-WAN (mode SLA, mode manuel) · règle implicite · profils de sécurité en mode flux : antivirus · filtrage d'URL statique · contrôle applicatif · IPS ; inspection des certificats contre inspection approfondie.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : le refus</summary>

Une interface citée par une route ou une politique ne peut pas devenir membre SD-WAN : le FortiGate refuse de changer son rôle tant qu'elle est référencée.
</details>

<details>
<summary>Tâche 5 : le délai</summary>

Un membre est déclaré mort après `failtime` sondes perdues d'affilée, envoyées toutes les `interval` millisecondes.
</details>

## Pour aller plus loin

- Ajoute une règle qui envoie les visioconférences (par application, base FortiGuard) sur le lien de plus faible gigue.
- Avec une licence complète : un tunnel IPsec par opérateur vers le siège, membres d'une seconde zone SD-WAN, et ADVPN entre agences.
- Compare avec le SD-WAN Cisco (labs 3.11 à 3.14) : où se trouvent les politiques, comment se mesure la qualité ?

## Questions d'entretien

1. Qu'est-ce qu'une zone SD-WAN, un membre, une mesure SLA, une règle ?
2. Que fait la règle implicite quand aucune règle ne correspond ?
3. Différence entre les modes *manual*, *best quality*, *lowest cost (SLA)* et *maximize bandwidth* ?
4. Mode flux ou mode proxy pour l'antivirus : avantages et limites ?
5. Pourquoi le trafic HTTPS échappe-t-il à l'antivirus sans inspection approfondie ?
6. Quels services de sécurité dépendent d'un abonnement FortiGuard ?

## Solution

[SOLUTION.md](SOLUTION.md) et la configuration de [FGT-BX](configs/solution/FGT-BX.cfg).
