# Solution · Lab 1.20 · Gestion du réseau : JSON, API REST et Ansible

> Sorties abrégées, données à titre indicatif.

Fichiers : [projet Ansible](configs/solution/LNX1/ansible/), [requêtes RESTCONF](configs/solution/LNX1/restconf.sh), configurations finales de [R1](configs/solution/R1.cfg), [R2](configs/solution/R2.cfg) et [SW1](configs/solution/SW1.cfg).

## Partie 1 : notions

### Tâche 1

| Élément | Plan |
|---|---|
| Adjacence OSPF, mise à jour de la table de routage, table ARP | **Contrôle** : construire les informations de transfert |
| Transfert d'un paquet utilisateur | **Données** : appliquer ces informations, paquet par paquet |
| Session SSH, requête SNMP | **Gestion** : administrer l'équipement |

### Tâche 2

- **Northbound** : l'API que le contrôleur offre aux applications et aux scripts, en général REST et JSON. Exemple : l'API REST de Catalyst Center, utilisée par un outil de ticketing.
- **Southbound** : la façon dont le contrôleur pilote les équipements. Exemples : NETCONF, RESTCONF, SSH/CLI, SNMP, OpenFlow.

Le contrôleur apporte une vue globale du réseau, une configuration à partir de l'intention (« ce VLAN partout sur ce site ») plutôt que de commandes, la cohérence entre équipements, et des vérifications automatiques (conformité, télémétrie, assurance).

### Tâche 3

`interface` est un **tableau** d'**objets**. `name` est une **chaîne**, `enabled` un **booléen**, `mtu` un **nombre**, `ipv4` un **tableau** de chaînes (vide pour la seconde interface).

```yaml
interface:
  - name: GigabitEthernet1
    enabled: true
    mtu: 1500
    ipv4:
      - 192.168.100.254/24
  - name: GigabitEthernet2
    enabled: false
    mtu: 1500
    ipv4: []
```

### Tâche 4

| CRUD | HTTP |
|---|---|
| Create | POST (PUT si on choisit l'emplacement) |
| Read | GET |
| Update | PUT (remplace) ou PATCH (modifie une partie) |
| Delete | DELETE |

**200** OK (avec contenu), **201** Created, **204** No Content (réussi, rien à renvoyer), **400** requête mal formée, **401** authentification requise ou refusée, **404** ressource introuvable, **500** erreur interne du serveur. Les codes 2xx sont des succès, les 4xx des erreurs du client, les 5xx des erreurs du serveur.

## Partie 2 : RESTCONF

### Tâche 5

```
R1(config)# ip http secure-server
R1(config)# ip http authentication local
R1(config)# restconf
```

### Tâche 6

```
$ curl -sk -u 'admin:Cisco!Lab' -H "Accept: application/yang-data+json" \
    https://192.168.100.254/restconf/data/Cisco-IOS-XE-native:native/hostname
{
  "Cisco-IOS-XE-native:hostname": "R1"
}

$ curl -sk -u 'admin:Cisco!Lab' -H "Accept: application/yang-data+json" \
    https://192.168.100.254/restconf/data/ietf-interfaces:interfaces \
  | jq -r '."ietf-interfaces:interfaces".interface[] | "\(.name) : \(.description // "-")"'
GigabitEthernet1 : Poste d'automatisation (LNX1)
GigabitEthernet2 : Vers R2 e0/1
GigabitEthernet3 : -
GigabitEthernet4 : -
Loopback0 : -

$ curl -sk -u 'admin:Cisco!Lab' -X PATCH \
    -H "Content-Type: application/yang-data+json" -H "Accept: application/yang-data+json" \
    -w "HTTP %{http_code}\n" \
    https://192.168.100.254/restconf/data/ietf-interfaces:interfaces/interface=GigabitEthernet2 \
    -d '{"ietf-interfaces:interface": {"name": "GigabitEthernet2", "description": "Lien vers R2 (modifie par RESTCONF)"}}'
HTTP 204

R1# show interfaces description | include Gi2
Gi2                            up             up       Lien vers R2 (modifie par RESTCONF)

$ curl -sk -u 'admin:Cisco!Lab' -H "Accept: application/yang-data+json" -w "HTTP %{http_code}\n" \
    https://192.168.100.254/restconf/data/ietf-interfaces:interfaces/interface=GigabitEthernet9
{ "errors": { "error": [ { "error-tag": "invalid-value", ... } ] } }
HTTP 404
```

- Le **modèle natif** (`Cisco-IOS-XE-native`) reflète la configuration IOS-XE, commande par commande. Le **modèle standard** (`ietf-interfaces`) est le même sur tous les constructeurs qui le prennent en charge.
- **PATCH** fusionne : seule la description change. Un **PUT** remplacerait l'objet entier, et pourrait effacer des paramètres non mentionnés.
- La réponse est une **structure de données**, pas un texte à découper avec des expressions régulières : c'est tout l'intérêt d'une API.

## Partie 3 : Ansible

### Tâche 7

[`ansible.cfg`](configs/solution/LNX1/ansible/ansible.cfg) et [`inventaire.ini`](configs/solution/LNX1/ansible/inventaire.ini).

```
$ cd ~/ansible
$ ansible reseau -m ios_command -a "commands='show clock'"
R1 | SUCCESS => { "stdout": ["*21:40:12.345 UTC Mon Nov 30 2026"], ... }
R2 | SUCCESS => { ... }
SW1 | SUCCESS => { ... }
```

**Ansible n'installe aucun agent** sur les équipements : il s'y connecte en SSH (`network_cli`), envoie des commandes et analyse les réponses, depuis le poste de contrôle.

### Tâche 8

[`01-inventaire.yml`](configs/solution/LNX1/ansible/01-inventaire.yml).

```
TASK [Afficher modele et version]
ok: [R1] => { "msg": "R1 : C8000V, IOS 17.09.04a" }
ok: [R2] => { "msg": "R2 : ?, IOS 17.15.x" }
ok: [SW1] => { "msg": "SW1 : ?, IOS 17.15.x" }
```

Le modèle n'est pas toujours connu pour les images IOL : d'où le filtre `default('?')`, qui évite une erreur si l'information manque.

### Tâche 9

[`02-verifications.yml`](configs/solution/LNX1/ansible/02-verifications.yml). La tâche de vérification de la Loopback0 apparaît `skipping` pour SW1. Si une Loopback0 était désactivée, la tâche échouerait pour ce routeur au bout du délai d'attente, et le récapitulatif signalerait `failed=1`.

### Tâche 10

[`03-socle.yml`](configs/solution/LNX1/ansible/03-socle.yml).

```
$ ansible-playbook 03-socle.yml --check --diff
TASK [Journalisation et NTP]
changed: [R1]
...
PLAY RECAP
R1   : ok=3  changed=2  ...         <- rien n'est appliqué en mode vérification

$ ansible-playbook 03-socle.yml
PLAY RECAP
R1   : ok=3  changed=3  unreachable=0  failed=0
R2   : ok=3  changed=3  ...
SW1  : ok=3  changed=3  ...

$ ansible-playbook 03-socle.yml
PLAY RECAP
R1   : ok=3  changed=0  ...
```

Au second passage, **rien ne change** : Ansible compare les lignes demandées avec la configuration en cours et n'envoie que ce qui manque. C'est l'**idempotence**. On peut relancer un playbook autant de fois que nécessaire, et il sert aussi de contrôle de conformité : `changed` signale un écart.

### Tâche 11

[`04-descriptions.yml`](configs/solution/LNX1/ansible/04-descriptions.yml) et les fichiers [`host_vars/`](configs/solution/LNX1/ansible/host_vars/).

Après une modification manuelle sur R2, le playbook remet la description définie dans `host_vars/R2.yml` (`changed=1` sur R2 seulement). Les variables deviennent la **source de vérité** : on modifie les fichiers, pas les équipements. Le lab 3.21 remplace ces fichiers par NetBox.

> La description de `GigabitEthernet2` modifiée par RESTCONF à la tâche 6 est elle aussi remise à la valeur des variables : deux outils qui gèrent la même donnée se contredisent. En production, chaque donnée a un seul outil responsable.

## Réponses aux questions d'entretien

1. Le **plan de contrôle** construit les décisions (protocoles de routage, STP, ARP). Le **plan de données** les applique à chaque paquet, souvent en matériel.
2. Une interface de programmation qui expose des ressources par des URL et des verbes HTTP, sans état entre deux requêtes. Les données sont en **JSON** (le plus souvent) ou en XML.
3. Appliquer plusieurs fois le même playbook donne le même résultat qu'une seule fois : seules les différences sont appliquées. On peut le relancer sans risque, et il détecte les écarts de configuration.
4. **Non**. Il se connecte en SSH (ou par API : NETCONF, RESTCONF) depuis un poste de contrôle. C'est un modèle **push**, sans agent, contrairement à Puppet ou Chef.
5. Les deux utilisent des modèles **YANG**. **NETCONF** fonctionne sur SSH (port 830), en XML, avec des transactions et plusieurs banques de configuration (*candidate*, *running*). **RESTCONF** fonctionne sur HTTPS, en JSON ou XML, avec les verbes REST : plus simple à utiliser depuis un script.
6. Une erreur se propage instantanément à **tout le parc**. Pour limiter le risque : tests en lab, mode vérification et diff, déploiement progressif (un équipement, puis un groupe), revue des modifications sous Git, et sauvegardes avant chaque exécution.
