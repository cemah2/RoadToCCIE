# Lab 1.19 · Virtualisation et conteneurs : VM, Docker et réseaux virtuels

| | |
|---|---|
| **Niveau** | ★★☆☆☆ |
| **Durée estimée** | 2 h 30 |
| **Blueprint** | CCNA v2.0 : 1.2 (hyperviseurs, machines virtuelles et conteneurs) |
| **Prérequis** | Labs 0.01, 0.04 et 1.08 |
| **Technologies** | Hyperviseurs de type 1 et 2, virtualisation imbriquée, interfaces et commutateurs virtuels (ponts Linux, *tap*, *veth*), Docker (images, conteneurs, ports publiés, réseaux), NAT de Docker, espaces de noms réseau |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Hyperviseurs de type 1 et 2 · virtualisation imbriquée · interfaces et commutateurs virtuels (ponts Linux, *tap*, *veth*) · Docker (images, conteneurs, ports publiés, réseaux) · NAT de Docker · espaces de noms réseau
> - **Points du blueprint** : CCNA v2.0 : 1.2 (hyperviseurs, machines virtuelles et conteneurs)
> - **Avant de commencer** : Labs 0.01, 0.04 et 1.08
> - **Au programme** : 11 tâches, 7 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 40 min · P2 ≈ 25 min · P3 ≈ 40 min · P4 ≈ 15 min · P5 ≈ 25 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [NAT / PAT](../../docs/fiches/nat.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Les serveurs de NetCorp sont des machines virtuelles, et les développeurs livrent leurs applications en **conteneurs**. L'équipe réseau doit comprendre où passent les paquets entre une VM, un conteneur et le réseau physique, et pourquoi « le réseau du conteneur » ne répond pas. Ton propre lab est un excellent terrain d'étude : EVE-NG est une VM qui fait elle-même tourner des VM, reliées par des commutateurs virtuels.

## Objectifs

- Distinguer hyperviseur de type 1 et de type 2, VM et conteneur.
- Retrouver, sur le serveur EVE, les processus, interfaces et ponts qui réalisent un lab.
- Lancer des conteneurs Docker et publier un service sur le réseau.
- Relier le réseau de Docker aux notions connues : pont = switch, NAT et PAT.
- Créer un réseau Docker et comprendre son isolation.
- Construire à la main, avec les espaces de noms, ce que Docker fait automatiquement.

## Topologie

![Topologie du lab 1.19](topology.svg)

<!-- labgen:resources:start -->
**3 nœuds** : 1 × Linux Lubuntu 20.04 (bureau), 1 × Routeur IOL-XE 17.15, 1 × PC virtuel (VPCS)  
**RAM estimée** : ~2.1 Go · Fichier EVE : [`eve/Lab-1-19-Virtualisation.zip`](eve/Lab-1-19-Virtualisation.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **LNX1** | e0 | `192.168.100.10/24` | R1 e0/0 |
| **LNX1** | e1 | - | INTERNET (réseau) |
| **R1** | Ethernet0/0 | `192.168.100.254/24` | LNX1 e0 |
| **R1** | Ethernet0/1 | `192.168.1.254/24` | PC1 eth0 |
| **PC1** | eth0 | `192.168.1.10/24` | R1 e0/1 |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-1-19-Virtualisation.zip` et démarre tous les nœuds.
2. Prépare LNX1 (réseau et installation de Docker) avec le script [`preparation-lnx1.sh`](configs/solution/LNX1/preparation-lnx1.sh), puis ferme et rouvre la session (ou tape `newgrp docker`).
3. Pour la partie 2, ouvre une session SSH en root sur **ton serveur EVE-NG**.

## Tâches

### Partie 1 : notions (papier)

**Tâche 1.** Classe ces produits en hyperviseur de type 1 ou de type 2, et explique la différence : Proxmox VE, VMware ESXi, VirtualBox, VMware Workstation, Microsoft Hyper-V, KVM.

**Tâche 2.** Complète le tableau :

| | Machine virtuelle | Conteneur |
|---|---|---|
| Ce qui est virtualisé | | |
| Noyau du système | | |
| Temps de démarrage | | |
| Taille typique | | |
| Isolation | | |

**Tâche 3.** Dans ton installation (Proxmox → VM EVE-NG → nœuds du lab), où se trouve l'hyperviseur de type 1 ? Qu'est-ce que la **virtualisation imbriquée**, et pourquoi a-t-il fallu l'activer ?

### Partie 2 : sous le capot d'EVE-NG

**Tâche 4.** Sur le serveur EVE, pendant que ce lab tourne, trouve :
- les processus qui correspondent à R1 (IOL) et à LNX1 (QEMU) : quelle quantité de mémoire utilise chacun ?
- les interfaces virtuelles des nœuds (`ip -br link | grep vunl`) ;
- les ponts Linux qui réalisent les liens du lab (`ip link show type bridge`, puis `bridge link` ou `brctl show`). Quels ports contient le pont du lien LNX1–R1 ?

**Tâche 5.** Le nœud **Cloud0** de ce lab : à quelle interface du serveur EVE est-il relié, et pourquoi LNX1 obtient-il une adresse de ton réseau local ?

### Partie 3 : premiers conteneurs

**Tâche 6.** Sur LNX1, lance le conteneur de test `hello-world`, puis un serveur web **nginx** en arrière-plan, nommé `web`, dont le port 80 est publié sur le port **8080** de LNX1. Affiche la liste des conteneurs et des images.

**Tâche 7.** Observe le réseau de Docker :
- quelle est l'adresse du conteneur `web`, et celle de l'interface `docker0` ?
- à quoi correspond l'interface `vethXXXX` apparue sur LNX1 ? À quoi est-elle reliée ?
- affiche les règles de NAT (`sudo iptables -t nat -L -n -v`) : retrouve la règle de sortie et celle qui publie le port 8080. À quelles notions du lab 1.08 correspondent-elles ?

**Tâche 8.** Depuis PC1, teste le port 8080 de LNX1 (`ping 192.168.100.10 -P 6 -p 8080`). Depuis R1, affiche la page d'accueil de nginx : `telnet 192.168.100.10 8080`, puis `GET / HTTP/1.0` et deux fois Entrée. PC1 peut-il joindre directement l'adresse du conteneur (`172.17.0.2`) ? Pourquoi ?

### Partie 4 : réseaux Docker

**Tâche 9.** Crée un réseau Docker `lab-net` en `10.200.0.0/24`. Lance deux conteneurs `alpine` (`a1` et `a2`) dans ce réseau. Depuis `a1`, pingue `a2` **par son nom**. Qui résout ce nom ? `a1` peut-il joindre le conteneur `web` ?

### Partie 5 : ce que fait Docker, à la main

**Tâche 10.** Un conteneur, c'est d'abord un **espace de noms réseau** : une pile IP à part (interfaces, routes, sockets). Crée-en un nommé `boite`, relie-le à LNX1 par une paire *veth* (`10.99.0.1/24` côté hôte, `.2` côté boîte) et pingue l'hôte depuis la boîte. Compare `ip route` et `ss -tlnp` dans la boîte et sur l'hôte.

**Tâche 11.** Nettoie : supprime les conteneurs, le réseau `lab-net` et l'espace de noms.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Linux, Wireshark et virtualisation** ([fiche](../../docs/fiches/outils.md))
>   - Dans EVE-NG, un nœud redémarré **perd** sa configuration si tu n'as pas fait `write memory` (startup-config) ; et *Export CFG* ne capture que la startup : les deux étapes sont nécessaires.
>   - Un filtre d'affichage Wireshark (`ip.addr==`) n'est pas un filtre de capture (`host`) : le premier masque, le second ne capture pas ; en dépannage de volume, capture tout puis filtre.
>   - `ip addr add` et `ip route add` sous Linux ne survivent pas au redémarrage ; passe par Netplan/NetworkManager/`/etc/network/interfaces` dès que c'est définitif.
>   - Un conteneur Docker en réseau `bridge` est derrière un NAT : il sort mais n'est joignable qu'avec `-p` ; en `host`, il partage la pile réseau de la VM (et ses ports).
>   - bind9 : un enregistrement modifié sans incrémenter le **serial** de la zone n'est jamais transféré aux secondaires ; et `named-checkzone` avant `rndc reload`.
> - **NAT / PAT** ([fiche](../../docs/fiches/nat.md))
>   - Sans `ip nat inside` **et** `ip nat outside` sur les bonnes interfaces, la règle existe mais rien n'est traduit : `show ip nat statistics` montre les interfaces.
>   - L'ACL du NAT décrit le trafic à traduire : avec `permit ip any any`, le trafic entre LAN internes passe aussi par le NAT ; exclure les réseaux internes (`deny`) avant le `permit`.
>   - `ip nat inside source list 1 interface e0/0 overload` : sans `overload`, un seul hôte à la fois sort (NAT dynamique un pour un sur une adresse).
>   - Une traduction en cours bloque la suppression de la règle (`%Dynamic mapping in use`) : `clear ip nat translation *` d'abord.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `docker ps` | `web` (nginx) `Up`, `0.0.0.0:8080->80/tcp` |
| `ip -br addr show docker0` | `172.17.0.1/16` |
| `sudo iptables -t nat -L -n` | `MASQUERADE` pour `172.17.0.0/16` et `DNAT tcp dpt:8080 to:172.17.0.2:80` |
| Depuis PC1 : `ping 192.168.100.10 -P 6 -p 8080` | `Connect 8080@192.168.100.10` |
| Depuis R1 : `telnet 192.168.100.10 8080` + `GET /` | `HTTP/1.1 200 OK`, `Server: nginx` |
| `docker exec a1 ping -c 2 a2` | Réponses de `10.200.0.3` (ou `.2`) |
| `sudo ip netns exec boite ping -c 2 10.99.0.1` | Réponses de l'hôte |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `docker ps` → `web` (nginx) `Up`, `0.0.0.0:8080->80/tcp`
> - [ ] `ip -br addr show docker0` → `172.17.0.1/16`
> - [ ] `sudo iptables -t nat -L -n` → `MASQUERADE` pour `172.17.0.0/16` et `DNAT tcp dpt:8080 to:172.17.0.2:80`
> - [ ] Depuis PC1 : `ping 192.168.100.10 -P 6 -p 8080` → `Connect 8080@192.168.100.10`
> - [ ] Depuis R1 : `telnet 192.168.100.10 8080` + `GET /` → `HTTP/1.1 200 OK`, `Server: nginx`
> - [ ] `docker exec a1 ping -c 2 a2` → Réponses de `10.200.0.3` (ou `.2`)
> - [ ] `sudo ip netns exec boite ping -c 2 10.99.0.1` → Réponses de l'hôte
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Hyperviseurs de type 1 et 2 · virtualisation imbriquée · interfaces et commutateurs virtuels (ponts Linux, *tap*, *veth*) · Docker (images, conteneurs, ports publiés, réseaux) · NAT de Docker · espaces de noms réseau.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 4 : les noms utilisés par EVE-NG</summary>

Chaque interface d'un nœud est une interface *tap* nommée `vunl<tenant>_<n° du nœud>_<n° de l'interface>`. Chaque réseau du lab est un pont Linux `vnet<tenant>_<n° du réseau>`. Les nœuds IOL sont des processus `iol_wrapper`, les nœuds QEMU des processus `qemu-system-x86_64`. Utilise `ps aux --sort=-rss | head`.
</details>

<details>
<summary>Tâche 6 : syntaxe de docker run</summary>

`docker run -d --name <nom> -p <port-hôte>:<port-conteneur> <image>`. `-d` lance le conteneur en arrière-plan, `--rm` le supprime à l'arrêt.
</details>

<details>
<summary>Tâche 8 : qui connaît 172.17.0.0/16 ?</summary>

Seul LNX1 connaît ce réseau : il est interne à l'hôte, comme un LAN privé derrière un routeur qui fait du PAT. Le monde extérieur ne joint le conteneur que par le port publié, grâce à une traduction de destination (DNAT), l'équivalent de la redirection de port du lab 1.08.
</details>

## Pour aller plus loin

- Lance un conteneur avec `--network host` : quelle adresse a-t-il ? Quels sont les risques ?
- Écris un fichier `docker-compose.yml` qui démarre nginx et un second service.
- EVE-NG Pro sait lancer des conteneurs Docker comme nœuds de lab (paquet `eve-ng-dockers`, utilisé pour Wireshark au lab 0.03). Ajoute un nœud Docker à un lab.
- Les conteneurs réseau existent aussi : routeurs (FRRouting), commutateurs virtuels ou cEOS d'Arista.

## Questions d'entretien

1. Quelle est la différence entre un hyperviseur de type 1 et de type 2 ?
2. Quelle est la différence entre une VM et un conteneur ? Quand choisir l'un ou l'autre ?
3. Qu'est-ce qu'un commutateur virtuel ? Citez-en un.
4. Comment un service dans un conteneur est-il rendu joignable depuis le réseau ?
5. Qu'est-ce qu'un espace de noms réseau sous Linux ?
6. Quelles conséquences la virtualisation a-t-elle pour l'équipe réseau (trafic est-ouest, VLAN jusqu'aux serveurs, mobilité des VM) ?

## Solution

[SOLUTION.md](SOLUTION.md) et le [récapitulatif des commandes](configs/solution/LNX1/commandes.sh).
