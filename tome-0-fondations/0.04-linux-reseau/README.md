# Lab 0.04 · Linux pour l'ingénieur réseau

| | |
|---|---|
| **Niveau** | ★☆☆☆☆ |
| **Durée estimée** | 2 h |
| **Blueprint** | CCNA v2.0 : 4.2 (transferts sécurisés SCP/SFTP), 2.4 (dépannage) |
| **Prérequis** | Labs 0.01 à 0.03 |
| **Technologies** | iproute2 (`ip`, `ss`), NetworkManager (`nmcli`), ping, tracepath, ARP, `/etc/hosts`, SSH, SCP, serveur HTTP Python, tcpdump, petits scripts Bash et Python |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : iproute2 (`ip`, `ss`) · NetworkManager (`nmcli`) · ping · tracepath · ARP · `/etc/hosts` · SSH · SCP · serveur HTTP Python · tcpdump · petits scripts Bash et Python
> - **Points du blueprint** : CCNA v2.0 : 4.2 (transferts sécurisés SCP/SFTP), 2.4 (dépannage)
> - **Avant de commencer** : Labs 0.01 à 0.03
> - **Au programme** : 12 tâches, 8 tests de validation, 5 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 20 min · P2 ≈ 30 min · P3 ≈ 40 min · P4 ≈ 30 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Automatisation](../../docs/fiches/automatisation.md) · [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [Accès sécurisé et AAA](../../docs/fiches/aaa.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Serveurs Syslog, RADIUS, TACACS+, outils d'automatisation, supervision : derrière presque tous les services réseau, il y a un Linux. Un ingénieur réseau doit savoir configurer une interface, diagnostiquer la connectivité, transférer une configuration et capturer du trafic depuis un shell. Ce lab te donne la boîte à outils Linux que tu utiliseras tout au long du workbook.

## Objectifs

- Lire et configurer l'adressage d'un Linux, de façon persistante.
- Diagnostiquer la connectivité : ping, tracepath, table ARP, sockets ouverts.
- Administrer un routeur en SSH et récupérer sa configuration par SCP.
- Servir un fichier en HTTP depuis Linux et le copier sur un routeur.
- Capturer du trafic avec tcpdump.
- Écrire tes premiers scripts de vérification en Bash et en Python.

## Topologie

![Topologie du lab 0.04](topology.svg)

<!-- labgen:resources:start -->
**3 nœuds** : 1 × Linux Lubuntu 20.04 (bureau), 2 × Routeur IOL-XE 17.15  
**RAM estimée** : ~2.6 Go · Fichier EVE : [`eve/Lab-0-04-Linux-reseau.zip`](eve/Lab-0-04-Linux-reseau.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **LNX1** | e0 | `192.168.10.10/24` | R1 e0/0 |
| **R1** | Ethernet0/0 | `192.168.10.254/24` | LNX1 e0 |
| **R1** | Ethernet0/1 | `10.1.2.1/24` | R2 e0/1 |
| **R2** | Ethernet0/1 | `10.1.2.2/24` | R1 e0/1 |
| **R2** | Loopback0 | `10.255.0.2/32` | Destination des tests |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-0-04-Linux-reseau.zip` et démarre tous les nœuds.
2. **R1** est prêt pour SSH et SCP (utilisateur `admin`, mot de passe `Cisco!Lab`), mais il lui manque ses clés : sur sa console, exécute une fois `crypto key generate rsa modulus 2048`, puis `write memory`. La console de R1 ne demande pas d'identifiants.
3. **LNX1** démarre sans adresse. Ouvre sa console VNC et un terminal.

## Tâches

### Partie 1 : état des lieux et adressage

**Tâche 1.** Sur LNX1, affiche les interfaces en format court, leurs adresses, la table de routage et la version du système. Quel est le nom de l'interface reliée à R1 ?

**Tâche 2.** Configure l'interface reliée à R1 (`ens3` sur l'image Lubuntu d'EVE, jamais `lo`) de façon **persistante** : `192.168.10.10/24`, passerelle `192.168.10.254`. Vérifie avec `ip -br addr` et `ip route`. Redémarre LNX1 pour t'assurer que la configuration survit.

### Partie 2 : diagnostiquer

**Tâche 3.** Pingue R1, puis `10.255.0.2`. Envoie exactement 3 paquets, puis des paquets de 1 400 octets. Que montre `ip neigh` après le premier ping, et pourquoi n'y vois-tu qu'une seule adresse MAC alors que tu as joint deux équipements ?

**Tâche 4.** Lance `tracepath -n 10.255.0.2`. Combien de sauts ? Que signifie `pmtu` ?

**Tâche 5.** Avec `ss`, liste les sockets TCP et UDP **en écoute** sur LNX1, avec le processus associé. Ouvre ensuite une session SSH vers R1 et retrouve-la avec `ss -tn`.

### Partie 3 : administrer et transférer

**Tâche 6.** Connecte-toi en SSH à R1 (`admin`). Note le message sur l'empreinte de la clé à la première connexion : à quoi sert-il ? Où est-elle enregistrée ensuite ?

**Tâche 7.** Récupère la running-config de R1 dans un fichier local **par SCP**, sans ouvrir de session interactive. Affiche les lignes qui contiennent `ip address`.

**Tâche 8.** Ajoute `r1` et `r2` dans `/etc/hosts`, puis connecte-toi avec `ssh admin@r1`.

**Tâche 9.** Dans un dossier de LNX1, crée un fichier `notes.txt` et sers ce dossier en HTTP sur le port 8000 avec Python. Depuis R1, copie ce fichier sur son système de fichiers local (`copy http://…`), puis affiche-le avec `more`.

### Partie 4 : capturer et automatiser

**Tâche 10.** Lance `tcpdump` sur l'interface de LNX1 pour ne voir que l'ICMP, sans résolution de noms. Depuis R2, pingue `192.168.10.10`. Enregistre ensuite 20 paquets dans un fichier `.pcap`.

**Tâche 11.** Écris une boucle Bash qui teste la joignabilité de 192.168.10.254, 10.1.2.1, 10.1.2.2 et 10.255.0.2, et affiche `OK` ou `KO` pour chacune.

**Tâche 12.** Écris quelques lignes de Python qui vérifient si le port TCP 22 est ouvert sur R1 et sur R2. Explique le résultat obtenu pour R2.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Automatisation** ([fiche](../../docs/fiches/automatisation.md))
>   - RESTCONF/NETCONF exigent `ip http secure-server`, `restconf` / `netconf-yang`, un utilisateur **privilège 15** et `aaa authorization exec default local` : l'authentification seule donne un 401 ou un 403 sans détail.
>   - Un *playbook* qui réapplique une configuration n'est idempotent que s'il compare l'état : `ios_config` avec `lines` est idempotent, `ios_command` ne l'est jamais ; `changed` à chaque passage = quelque chose cloche (souvent l'ordre ou les abréviations IOS).
>   - Netmiko : `send_config_set` ne fait pas de `write memory` ; et une commande qui pose une question (`crypto key generate`, `reload`) bloque la lecture sans `expect_string`.
>   - Ne mets **jamais** un secret dans le dépôt : `ansible-vault`, variables d'environnement, `.env` ignoré par Git. Un mot de passe de lab commité sera copié un jour dans une prod.
>   - JSON n'accepte ni commentaires ni virgule finale ; YAML est sensible à l'indentation et `yes`/`no`/`on` sont des booléens (`description: yes` devient `True`) : guillemets dès qu'il y a un doute.
>   - Sur IOS XE, le modèle YANG natif (`Cisco-IOS-XE-native`) change entre versions : un script écrit pour 17.3 peut casser en 17.9 ; valide avec `yang-explorer`/`pyang` et préfère OpenConfig quand il couvre le besoin.
>   - EEM : un applet déclenché par Syslog qui génère lui-même un message Syslog correspondant boucle ; et `action … cli command` a besoin de `enable` puis `configure terminal` explicites.
> - **Linux, Wireshark et virtualisation** ([fiche](../../docs/fiches/outils.md))
>   - Dans EVE-NG, un nœud redémarré **perd** sa configuration si tu n'as pas fait `write memory` (startup-config) ; et *Export CFG* ne capture que la startup : les deux étapes sont nécessaires.
>   - Un filtre d'affichage Wireshark (`ip.addr==`) n'est pas un filtre de capture (`host`) : le premier masque, le second ne capture pas ; en dépannage de volume, capture tout puis filtre.
>   - `ip addr add` et `ip route add` sous Linux ne survivent pas au redémarrage ; passe par Netplan/NetworkManager/`/etc/network/interfaces` dès que c'est définitif.
>   - Un conteneur Docker en réseau `bridge` est derrière un NAT : il sort mais n'est joignable qu'avec `-p` ; en `host`, il partage la pile réseau de la VM (et ses ports).
> - **Accès sécurisé et AAA** ([fiche](../../docs/fiches/aaa.md))
>   - SSH exige `hostname` + `ip domain-name` **avant** `crypto key generate rsa modulus 2048`, puis `login local` et `transport input ssh` sur les lignes VTY.
>   - `aaa new-model` change immédiatement l'authentification de **toutes** les lignes : garde une session ouverte et prépare `aaa authentication login default local` avant de le taper.
>   - La liste de méthodes `group tacacs+ local` ne bascule sur `local` que si le serveur est **injoignable**, pas si le mot de passe est refusé : un mauvais secret partagé = plus personne ne rentre.
>   - `enable secret` est hashé, `enable password` ne l'est pas ; et `service password-encryption` (type 7) se décode en une seconde : utilise les types 8 ou 9 (`algorithm-type scrypt`).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Vérification | Résultat attendu |
|---|---|
| `ip -br addr` | `ens3` en `UP` avec `192.168.10.10/24` (et rien d'autre que `127.0.0.1/8` sur `lo`), y compris après redémarrage |
| `ip route` | `default via 192.168.10.254` |
| `ping -c 3 10.255.0.2` | 3 réponses, TTL 254 |
| `ip neigh` | Une seule entrée : 192.168.10.254 (R1) |
| `scp admin@192.168.10.254:running-config ./R1.cfg` | Un fichier local contenant la configuration de R1 |
| Tâche 9 | `more unix:notes.txt` (ou `flash:`) affiche le fichier sur R1 |
| Tâche 11 | 4 lignes `OK` |
| Tâche 12 | R1 : port 22 ouvert. R2 : fermé (connexion refusée). |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `ip -br addr` → `ens3` en `UP` avec `192.168.10.10/24` (et rien d'autre que `127.0.0.1/8` sur `lo`), y compris après redémarrage
> - [ ] `ip route` → `default via 192.168.10.254`
> - [ ] `ping -c 3 10.255.0.2` → 3 réponses, TTL 254
> - [ ] `ip neigh` → Une seule entrée : 192.168.10.254 (R1)
> - [ ] `scp admin@192.168.10.254:running-config ./R1.cfg` → Un fichier local contenant la configuration de R1
> - [ ] Tâche 9 → `more unix:notes.txt` (ou `flash:`) affiche le fichier sur R1
> - [ ] Tâche 11 → 4 lignes `OK`
> - [ ] Tâche 12 → R1 : port 22 ouvert. R2 : fermé (connexion refusée).
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 5 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : iproute2 (`ip`, `ss`) · NetworkManager (`nmcli`) · ping · tracepath · ARP · `/etc/hosts` · SSH · SCP · serveur HTTP Python · tcpdump · petits scripts Bash et Python.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 2 : NetworkManager</summary>

```
nmcli con show
sudo nmcli con mod "<connexion>" ipv4.method manual ipv4.addresses 192.168.10.10/24 ipv4.gateway 192.168.10.254
sudo nmcli con up "<connexion>"
```
Une commande `sudo ip addr add …` fonctionne aussi, mais elle disparaît au redémarrage.
</details>

<details>
<summary>Tâche 3 : un ping qui répond « trop bien »</summary>

Un ping avec `ttl=64` et un temps de l'ordre de 0,02 ms ne traverse aucun réseau : c'est ta propre machine qui répond. Vérifie avec `ip -br addr` que l'adresse est bien sur `ens3` et pas sur `lo`. Une vraie réponse de R1 arrive avec `ttl=255` et un temps proche de 1 ms.
</details>

<details>
<summary>Tâche 7 : SCP vers un équipement Cisco</summary>

`scp admin@192.168.10.254:running-config ./R1.cfg`. Côté IOS, le serveur SCP exige `ip scp server enable` et une autorisation AAA (`aaa authorization exec default local`). Elles sont déjà dans la configuration initiale de R1. Avec un client OpenSSH 9.0 ou plus récent, ajoute l'option `-O`.
</details>

<details>
<summary>Tâche 9 : serveur HTTP en une ligne</summary>

`python3 -m http.server 8000` dans le dossier à partager. Sur R1, `dir ?` montre les systèmes de fichiers disponibles (`unix:` sur IOL).
</details>

<details>
<summary>Tâche 10 : options de tcpdump</summary>

`sudo tcpdump -ni <interface> icmp` ; `-c 20 -w capture.pcap` pour enregistrer 20 paquets. Si tcpdump n'est pas installé, voir « Pour aller plus loin ».
</details>

## Pour aller plus loin

- **Donner Internet à LNX1** : dans EVE, ajoute une interface à LNX1 et relie-la à un réseau de type **Cloud0** (*Management*). Sur ce lien, configure LNX1 en DHCP, puis installe des outils : `sudo apt update && sudo apt install -y traceroute nmap tcpdump tftpd-hpa`.
- Avec `nmap -sT 192.168.10.254`, liste les ports ouverts de R1 (uniquement sur ton propre lab).
- Configure un serveur TFTP (`tftpd-hpa`) et sauvegarde la configuration de R1 avec `copy running-config tftp:`. Pourquoi TFTP est-il déconseillé en production ?

## Questions d'entretien

1. Quelle commande Linux remplace `ifconfig`, `route` et `arp` ?
2. Différence entre `ss -tlnp` et `ss -tn` ?
3. Pourquoi préférer SCP ou SFTP à TFTP ou FTP ?
4. À quoi sert le fichier `known_hosts` de SSH ?
5. Comment vérifier en une commande qu'un service écoute bien sur un port ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/LNX1-commandes.sh`](configs/solution/LNX1-commandes.sh).
