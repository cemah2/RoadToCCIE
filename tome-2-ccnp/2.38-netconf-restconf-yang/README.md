# Lab 2.38 · NETCONF, RESTCONF et YANG

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h |
| **Blueprint** | ENCOR v1.2 4.6 (NETCONF et RESTCONF), 6.2 (JSON), 6.3 (modélisation YANG), 6.4 (API de Catalyst Center et de SD-WAN Manager), 6.5 (codes de réponse et contenus REST) |
| **Prérequis** | Lab 2.37 (Python) |
| **Technologies** | YANG (modules, conteneurs, listes, feuilles, modèles IETF et natifs Cisco), `pyang`, NETCONF (SSH 830, `<hello>`, capacités, `<get-config>`, `<edit-config>`, bases *running* et *candidate*, verrou, `<validate>`, `<commit>`), `ncclient`, `xmltodict`, RESTCONF (HTTPS, URI, `GET`, `POST`, `PUT`, `PATCH`, `DELETE`, codes 2xx et 4xx), `curl`, `jq`, données opérationnelles |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : YANG (modules, conteneurs, listes, feuilles, modèles IETF et natifs Cisco) · `pyang` · NETCONF (SSH 830, `<hello>`, capacités, `<get-config>`, `<edit-config>`, bases *running* et *candidate*, verrou, `<validate>`, `<commit>`) · `ncclient` · `xmltodict` · RESTCONF (HTTPS, URI, `GET`, `POST`, `PUT`, `PATCH`, `DELETE`, codes 2xx et 4xx) · `curl` · `jq` · données opérationnelles
> - **Points du blueprint** : ENCOR v1.2 4.6 (NETCONF et RESTCONF), 6.2 (JSON), 6.3 (modélisation YANG), 6.4 (API de Catalyst Center et de SD-WAN Manager), 6.5 (codes de réponse et contenus REST)
> - **Avant de commencer** : Lab 2.37 (Python)
> - **Au programme** : 15 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 30 min · P2 ≈ 1 h 20 · P3 ≈ 1 h 35 · P4 ≈ 30 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Automatisation](../../docs/fiches/automatisation.md) · [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [Accès sécurisé et AAA](../../docs/fiches/aaa.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Les scripts du lab 2.37 « tapent » des commandes et analysent du texte : c'est fragile, car une nouvelle version peut changer l'affichage. Les équipements récents offrent des **API structurées** : les données sont décrites par des modèles **YANG**, et échangées par **NETCONF** (XML sur SSH) ou **RESTCONF** (JSON ou XML sur HTTPS). Tu les découvres sur un Catalyst 8000V.

## Objectifs

- Lire un modèle YANG et en déduire la forme des données.
- Utiliser NETCONF : capacités, lecture filtrée, modification transactionnelle dans la base *candidate*.
- Utiliser RESTCONF : construire les URI, choisir la bonne méthode HTTP, interpréter les codes de réponse.
- Distinguer configuration et données opérationnelles, modèles IETF et modèles natifs.

## Topologie

![Topologie du lab 2.38](topology.svg)

<!-- labgen:resources:start -->
**3 nœuds** : 1 × Linux Lubuntu 20.04 (bureau), 1 × Catalyst 8000V 17.9.4a, 1 × Routeur IOL-XE 17.15  
**RAM estimée** : ~6.1 Go · Fichier EVE : [`eve/Lab-2-38-NETCONF-RESTCONF.zip`](eve/Lab-2-38-NETCONF-RESTCONF.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **LNX1** | e0 | `10.0.99.20/24` | R1 Gi1 |
| **LNX1** | e1 | - | INTERNET (réseau) |
| **R1** | GigabitEthernet1 | `10.0.99.1/24` | LNX1 e0 |
| **R1** | GigabitEthernet2 | `10.0.12.1/30` | R2 e0/0 |
| **R1** | Loopback0 | `10.255.0.1/32` | Router-ID |
| **R2** | Ethernet0/0 | `10.0.12.2/30` | R1 Gi2 |
| **R2** | Loopback0 | `10.255.0.2/32` | Router-ID |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-2-38-NETCONF-RESTCONF.zip` et démarre tous les nœuds (R1 est un Catalyst 8000V).
2. Sur R1, génère la clé SSH : `crypto key generate rsa general-keys modulus 2048`.
3. Prépare LNX1 avec le script [`preparation-lnx1.sh`](configs/solution/LNX1/preparation-lnx1.sh) : réseau, `curl`, `jq`, et l'environnement `~/netcorp-prog` avec `ncclient`, `requests`, `xmltodict` et `pyang`.
4. Comme au lab 2.37 : `export NETCORP_USER=admin` puis `read -rs NETCORP_PASS && export NETCORP_PASS`.

## Tâches

### Partie 1 : activer les API

**Tâche 1.** Sur R1, active AAA (connexion et autorisation *exec* locales), le serveur HTTPS avec authentification locale, NETCONF avec la base *candidate*, et RESTCONF. Vérifie avec `show netconf-yang status` et `show platform software yang-management process`. Pourquoi faut-il AAA ?

**Tâche 2.** Depuis LNX1, ouvre une session NETCONF à la main : `ssh -p 830 -s admin@10.0.99.1 netconf`. Lis le `<hello>` du routeur. Quitte avec `Ctrl+C`.

### Partie 2 : YANG et NETCONF

**Tâche 3.** Écris (ou lance) [`01_netconf_capacites.py`](configs/solution/LNX1/programmabilite/01_netconf_capacites.py) : combien de capacités et de modèles le routeur annonce-t-il ? Repère les capacités du protocole (*candidate*, *validate*, *rollback-on-error*…).

**Tâche 4.** Récupère les modèles `ietf-interfaces` et `ietf-ip` depuis le routeur ([`02_netconf_schema.py`](configs/solution/LNX1/programmabilite/02_netconf_schema.py)), puis affiche leur arbre : `pyang -f tree ietf-interfaces.yang`. Repère un conteneur, une liste et sa clé, une feuille, et ce qui distingue configuration (`rw`) et état (`ro`).

**Tâche 5.** Lis la configuration des interfaces par `<get-config>` avec un filtre ([`03_netconf_lecture.py`](configs/solution/LNX1/programmabilite/03_netconf_lecture.py)). Compare le XML reçu avec l'arbre YANG.

**Tâche 6.** Écris le XML qui crée `Loopback100` (`10.100.0.1/32`, description « Cree par NETCONF »), d'après l'arbre YANG.

**Tâche 7.** Envoie-le dans la base *candidate*, sous verrou, puis valide et confirme ([`04_netconf_loopback.py`](configs/solution/LNX1/programmabilite/04_netconf_loopback.py)). Vérifie sur R1. Qu'apporte la base *candidate* par rapport à une modification directe de *running* ?

### Partie 3 : RESTCONF

Toutes les requêtes sont dans [`05_restconf.sh`](configs/solution/LNX1/programmabilite/05_restconf.sh) ; écris-les d'abord toi-même avec `curl`.

**Tâche 8.** Lis `GigabitEthernet2` dans le modèle `ietf-interfaces` en JSON. Comment l'URI est-elle construite à partir de l'arbre YANG ?

**Tâche 9.** Lis la même interface dans le modèle natif `Cisco-IOS-XE-native`. Quelles différences ? Quand utiliser l'un ou l'autre ?

**Tâche 10.** Change seulement la description de `Loopback100` avec `PATCH`. Code de réponse ?

**Tâche 11.** Remplace toute la ressource `Loopback100` avec `PUT`. Que se passerait-il si tu oubliais l'adresse IP dans le corps de la requête ?

**Tâche 12.** Provoque trois erreurs : lire une interface qui n'existe pas, créer avec `POST` une interface qui existe déjà, utiliser un mauvais mot de passe. Note chaque code de réponse et sa signification.

**Tâche 13.** Lis les compteurs de `GigabitEthernet2` dans le modèle opérationnel `Cisco-IOS-XE-interfaces-oper`. Peut-on les modifier ? Pourquoi ?

### Partie 4 : les API des contrôleurs (papier)

**Tâche 14.** Pour obtenir la liste des équipements de Catalyst Center, un script fait :

```
POST https://catc.netcorp.lab/dna/system/api/v1/auth/token        (authentification HTTP basique)
→ 200 {"Token": "eyJhbGciOi..."}
GET  https://catc.netcorp.lab/dna/intent/api/v1/network-device     (en-tête X-Auth-Token: eyJhbGciOi...)
→ 200 {"response": [{"hostname": "PAR-CORE1", "managementIpAddress": "10.2.255.2", "softwareVersion": "17.12.4", "reachabilityStatus": "Reachable"}, ...], "version": "1.0"}
```

1. Pourquoi deux requêtes ? Combien de temps le jeton est-il utilisable, et que renverrait la seconde requête sans lui ?
2. Écris l'expression Python qui donne la liste des noms d'hôte, à partir de la réponse décodée dans la variable `r`.
3. Quels codes renverrait l'API pour : un jeton expiré, un équipement inexistant (`GET …/network-device/<id inconnu>`), une requête acceptée mais traitée plus tard (tâche asynchrone) ?
4. Et SD-WAN Manager : comment authentifie-t-il les appels (`/j_security_check`, jeton XSRF) ?

**Tâche 15.** *(Papier)* Cet objet JSON doit créer une interface : trouve les trois erreurs.

```
{"ietf-interfaces:interface": {
   "name": "Loopback200",
   "type": "iana-if-type:softwareLoopback",
   "enabled": "true",
   "ietf-ip:ipv4": {"address": [{"ip": "10.200.0.1", "netmask": "255.255.255.255"},]}
}
```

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

| Commande | Résultat attendu |
|---|---|
| `show netconf-yang status` (R1) | `netconf-yang: enabled`, `netconf-yang candidate-datastore: enabled` |
| `python 01_netconf_capacites.py` | Plusieurs centaines de modèles annoncés |
| `pyang -f tree ietf-interfaces.yang` | Conteneur `interfaces`, liste `interface*` avec la clé `name` |
| `show running-config interface Loopback100` (R1) | Créée par NETCONF, adresse `10.100.0.1` |
| `PATCH` puis `PUT` RESTCONF | `204 No Content` |
| Interface inexistante, `POST` en double, mauvais mot de passe | `404`, `409`, `401` |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show netconf-yang status` (R1) → `netconf-yang: enabled`, `netconf-yang candidate-datastore: enabled`
> - [ ] `python 01_netconf_capacites.py` → Plusieurs centaines de modèles annoncés
> - [ ] `pyang -f tree ietf-interfaces.yang` → Conteneur `interfaces`, liste `interface*` avec la clé `name`
> - [ ] `show running-config interface Loopback100` (R1) → Créée par NETCONF, adresse `10.100.0.1`
> - [ ] `PATCH` puis `PUT` RESTCONF → `204 No Content`
> - [ ] Interface inexistante, `POST` en double, mauvais mot de passe → `404`, `409`, `401`
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : YANG (modules, conteneurs, listes, feuilles, modèles IETF et natifs Cisco) · `pyang` · NETCONF (SSH 830, `<hello>`, capacités, `<get-config>`, `<edit-config>`, bases *running* et *candidate*, verrou, `<validate>`, `<commit>`) · `ncclient` · `xmltodict` · RESTCONF (HTTPS, URI, `GET`, `POST`, `PUT`, `PATCH`, `DELETE`, codes 2xx et 4xx) · `curl` · `jq` · données opérationnelles.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 8 : construire une URI RESTCONF</summary>

`https://<routeur>/restconf/data/<module>:<conteneur>/<liste>=<clé>`. Les caractères spéciaux de la clé (`/` dans `GigabitEthernet0/0/1`) s'encodent : `%2F`.
</details>

<details>
<summary>Tâche 12 : les familles de codes</summary>

2xx : succès ; 4xx : erreur du client (la requête) ; 5xx : erreur du serveur.
</details>

## Pour aller plus loin

- Abonne-toi à la télémétrie des compteurs avec `<establish-subscription>` (télémétrie pilotée par le modèle, lab 2.40).
- Explore les modèles avec YANG Suite ou les pages YangModels sur GitHub.
- Réécris la tâche 7 du lab 2.37 en RESTCONF, et compare.

## Questions d'entretien

1. Qu'est-ce que YANG ? Différence entre un modèle IETF et un modèle natif ?
2. Différences entre NETCONF et RESTCONF ?
3. Qu'est-ce que la base *candidate* ?
4. `PUT` ou `PATCH` : quelle différence ?
5. Que signifient les codes 200, 201, 204, 400, 401, 403, 404 et 409 ?
6. Pourquoi les API structurées sont-elles préférables au *screen scraping* ?

## Solution

[SOLUTION.md](SOLUTION.md), la configuration de [R1](configs/solution/R1.cfg) et les scripts dans [`configs/solution/LNX1/programmabilite/`](configs/solution/LNX1/programmabilite/).
