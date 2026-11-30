# Solution · Lab 2.38 · NETCONF, RESTCONF et YANG

> Sorties abrégées, données à titre indicatif.

## Partie 1 : activer les API

### Tâche 1

```
aaa new-model
aaa authentication login default local
aaa authorization exec default local
ip http secure-server
ip http authentication local
netconf-yang
netconf-yang feature candidate-datastore
restconf

R1# show netconf-yang status
netconf-yang: enabled
netconf-yang candidate-datastore: enabled
netconf-yang side-effect-sync: enabled
netconf-yang ssh port: 830

R1# show platform software yang-management process
confd            : Running
nesd             : Running
syncfd           : Running
ncsshd           : Running
dmiauthd         : Running
nginx            : Running
ndbmand          : Running
pubd             : Running
```

NETCONF et RESTCONF exigent un utilisateur de **niveau 15**, vérifié par AAA (`aaa authorization exec`) : sans `aaa new-model`, les services ne démarrent pas ou refusent les connexions. `nginx` sert RESTCONF, `ncsshd` le SSH de NETCONF, `confd` la base de données de configuration.

### Tâche 2

```
lnx1$ ssh -p 830 -s admin@10.0.99.1 netconf
<?xml version="1.0" encoding="UTF-8"?>
<hello xmlns="urn:ietf:params:xml:ns:netconf:base:1.0">
<capabilities>
<capability>urn:ietf:params:netconf:base:1.0</capability>
<capability>urn:ietf:params:netconf:base:1.1</capability>
<capability>urn:ietf:params:netconf:capability:candidate:1.0</capability>
<capability>urn:ietf:params:netconf:capability:validate:1.1</capability>
<capability>urn:ietf:params:netconf:capability:rollback-on-error:1.0</capability>
...
<capability>urn:ietf:params:xml:ns:yang:ietf-interfaces?module=ietf-interfaces&amp;revision=2014-05-08&amp;features=...</capability>
...
</capabilities>
<session-id>27</session-id></hello>]]>]]>
```

NETCONF est un sous-système SSH (`-s … netconf`) sur le port 830. Chaque côté commence par un `<hello>` qui liste ses capacités : versions du protocole, fonctions (*candidate*, *validate*) et modèles YANG pris en charge.

## Partie 2 : YANG et NETCONF

### Tâche 3

```
lnx1$ python 01_netconf_capacites.py
Identifiant de session : 28
1124 capacites annoncees
  protocole : urn:ietf:params:netconf:base:1.1
  protocole : urn:ietf:params:netconf:capability:candidate:1.0
  protocole : urn:ietf:params:netconf:capability:validate:1.1
  protocole : urn:ietf:params:netconf:capability:rollback-on-error:1.0
  ...
1087 modeles YANG, par exemple :
   urn:ietf:params:xml:ns:yang:ietf-interfaces | ietf-interfaces
   http://cisco.com/ns/yang/Cisco-IOS-XE-native | Cisco-IOS-XE-native
```

### Tâche 4

```
lnx1$ pyang -f tree ietf-interfaces.yang
module: ietf-interfaces
  +--rw interfaces
  |  +--rw interface* [name]
  |     +--rw name                        string
  |     +--rw description?                string
  |     +--rw type                        identityref
  |     +--rw enabled?                    boolean
  |     +--rw link-up-down-trap-enable?   enumeration {if-mib}?
  +--ro interfaces-state
     +--ro interface* [name]
        +--ro name               string
        +--ro type               identityref
        +--ro admin-status       enumeration {if-mib}?
        +--ro oper-status        enumeration
        +--ro statistics
           +--ro in-octets?           yang:counter64
           ...
```

- **Conteneur** : `interfaces` (un nœud qui regroupe d'autres nœuds).
- **Liste** : `interface*`, de **clé** `[name]` (chaque élément est identifié par son nom).
- **Feuille** : `description?` (une valeur ; `?` = facultative), de type `string`.
- `rw` : configuration (modifiable) ; `ro` : état (lecture seule, données opérationnelles).

`pyang -f tree ietf-ip.yang` montre que `ietf-ip` **augmente** (`augment`) la liste `interface` avec un conteneur `ipv4` (liste `address*` de clé `ip`, feuille `netmask`) : un modèle peut en compléter un autre.

### Tâche 5

```
lnx1$ python 03_netconf_lecture.py
GigabitEthernet1       true   10.0.99.1       Administration (LNX1)
GigabitEthernet2       true   10.0.12.1       Vers R2
GigabitEthernet3       false  -
Loopback0              true   10.255.0.1
Donnees completes : interfaces.json
```

Le XML suit exactement l'arbre : `<interfaces>` contient des `<interface>`, chacune avec `<name>`, `<enabled>`, et un `<ipv4>` dans l'espace de noms d'`ietf-ip`. Le filtre (*subtree filter*) limite la réponse à cette branche.

### Tâches 6 et 7

Le XML est dans [`04_netconf_loopback.py`](configs/solution/LNX1/programmabilite/04_netconf_loopback.py) : un élément `<interface>` avec la clé `<name>`, le `<type>` (une *identity* du module `iana-if-type`, avec son espace de noms) et le conteneur `<ipv4>` d'`ietf-ip`.

```
lnx1$ python 04_netconf_loopback.py
edit-config : ok
commit : ok

R1# show running-config interface Loopback100
interface Loopback100
 description Cree par NETCONF
 ip address 10.100.0.1 255.255.255.255
```

La base **candidate** est un brouillon : on y accumule des modifications (sur plusieurs équipements, plusieurs requêtes), on les **valide** (`<validate>`), puis on les applique d'un seul coup (`<commit>`) ; en cas de problème, `<discard-changes>` efface le brouillon. Le **verrou** empêche un autre client de modifier la base en même temps. Modifier directement *running* applique chaque requête immédiatement, sans transaction.

## Partie 3 : RESTCONF

### Tâche 8

```
lnx1$ curl -sk -u "$NETCORP_USER:$NETCORP_PASS" -H "Accept: application/yang-data+json" \
      https://10.0.99.1/restconf/data/ietf-interfaces:interfaces/interface=GigabitEthernet2 | jq
{
  "ietf-interfaces:interface": {
    "name": "GigabitEthernet2",
    "description": "Vers R2",
    "type": "iana-if-type:ethernetCsmacd",
    "enabled": true,
    "ietf-ip:ipv4": {
      "address": [ { "ip": "10.0.12.1", "netmask": "255.255.255.252" } ]
    },
    "ietf-ip:ipv6": {}
  }
}
```

L'URI suit l'arbre YANG : `/restconf/data/` + `module:conteneur` + `/liste=clé`.

### Tâche 9

```
lnx1$ curl ... https://10.0.99.1/restconf/data/Cisco-IOS-XE-native:native/interface/GigabitEthernet=2 | jq
{
  "Cisco-IOS-XE-native:GigabitEthernet": {
    "name": "2",
    "description": "Vers R2",
    "ip": { "address": { "primary": { "address": "10.0.12.1", "mask": "255.255.255.252" } } },
    "mop": { "enabled": false, "sysid": false },
    "Cisco-IOS-XE-ethernet:negotiation": { "auto": true }
  }
}
```

Le modèle **natif** suit la CLI de Cisco (type d'interface et numéro séparés, toutes les options d'IOS-XE). Le modèle **IETF** est standard et commun à tous les fabricants, mais ne couvre que l'essentiel. On utilise l'IETF (ou OpenConfig) pour un outil multi-fabricant, le natif pour tout ce que l'IETF ne décrit pas.

### Tâches 10 et 11

```
== Tache 10 : PATCH (modifier un seul champ)
-> HTTP 204
== Tache 11 : PUT (remplacer toute la ressource)
-> HTTP 204
```

`204 No Content` : succès, sans contenu dans la réponse. `PATCH` **fusionne** : seuls les champs envoyés changent. `PUT` **remplace** : la ressource devient exactement le contenu envoyé. Un `PUT` sans l'adresse IP **supprimerait** l'adresse de `Loopback100`.

### Tâche 12

```
-> HTTP 404        (interface Loopback999 : ressource inexistante)
-> HTTP 409        (POST d'une interface qui existe déjà : conflit, « data-exists »)
Mauvais mot de passe -> HTTP 401
```

| Code | Signification |
|---|---|
| 200 OK | Lecture réussie, données dans la réponse |
| 201 Created | Ressource créée (`POST`, ou `PUT` d'une ressource nouvelle) |
| 204 No Content | Modification ou suppression réussie, réponse vide |
| 400 Bad Request | Requête mal formée (JSON invalide, valeur hors du modèle) |
| 401 Unauthorized | Authentification absente ou refusée |
| 403 Forbidden | Authentifié, mais pas le droit |
| 404 Not Found | Ressource inexistante |
| 409 Conflict | La ressource existe déjà (création) ou est verrouillée |

Le corps des réponses d'erreur contient un objet `ietf-restconf:errors` qui précise le problème (`error-tag`, `error-message`, `error-path`).

### Tâche 13

```
{
  "Cisco-IOS-XE-interfaces-oper:statistics": {
    "discontinuity-time": "2026-11-30T14:02:11.000+00:00",
    "in-octets": "1384213",
    "in-unicast-pkts": "11542",
    "out-octets": "1290442",
    "out-unicast-pkts": "11307",
    "in-discards": 0,
    "in-errors": 0,
    ...
  }
}
```

Ce sont des **données opérationnelles** (`config false` dans le modèle, `ro` dans l'arbre) : elles décrivent l'état, elles ne se configurent pas. Un `PATCH` renverrait une erreur.

## Partie 4 : les API des contrôleurs

### Tâche 14

1. La première requête échange l'identifiant et le mot de passe contre un **jeton** (valable environ une heure sur Catalyst Center) ; les suivantes ne transmettent que le jeton (en-tête `X-Auth-Token`). Sans jeton, ou avec un jeton expiré : **401**.
2. `[d["hostname"] for d in r["response"]]`
3. Jeton expiré : **401**. Équipement inexistant : **404**. Tâche asynchrone : **202 Accepted**, avec un identifiant de tâche (`taskId`) à interroger ensuite (`GET …/task/<taskId>`).
4. SD-WAN Manager utilise une session : `POST /j_security_check` (formulaire `j_username`, `j_password`) qui renvoie un cookie `JSESSIONID`, puis `GET /dataservice/client/token` qui renvoie un jeton XSRF à joindre aux requêtes de modification (en-tête `X-XSRF-TOKEN`).

### Tâche 15

1. `"enabled": "true"` : le modèle attend un **booléen** (`true`), pas une chaîne.
2. La virgule finale dans la liste `[{…},]` est **interdite** en JSON.
3. Une accolade fermante manque à la fin (l'objet racine n'est pas refermé).

## Réponses aux questions d'entretien

1. Un langage de modélisation de données (RFC 7950) : il décrit la structure, les types et les contraintes des données de configuration et d'état. IETF (et OpenConfig) : modèles communs à plusieurs fabricants ; natif : propre à un système, complet.
2. NETCONF : XML, SSH (830), opérations RPC, bases multiples (*candidate*), transactions, verrous. RESTCONF : HTTP (HTTPS), JSON ou XML, méthodes HTTP (CRUD), plus simple, sans transaction multiple.
3. Un brouillon de configuration, modifiable sans effet, puis validé et appliqué d'un coup (`<commit>`).
4. `PUT` remplace toute la ressource ; `PATCH` modifie seulement les champs envoyés.
5. 200 lu, 201 créé, 204 réussi sans contenu, 400 requête invalide, 401 non authentifié, 403 interdit, 404 introuvable, 409 conflit.
6. Les données sont typées et structurées selon un modèle publié : pas d'analyse de texte qui casse à chaque version, validation avant application, transactions.
