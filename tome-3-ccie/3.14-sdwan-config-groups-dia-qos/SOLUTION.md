# Solution · Lab 3.14 · SD-WAN Cisco : groupes de configuration, accès Internet local et QoS

> Sorties abrégées, données à titre indicatif. Les écrans de SD-WAN Manager changent d'une version à l'autre ; la logique reste la même.

## Partie 1 : le groupe de configuration

### Tâche 1

| Profil | Contenu | Variables (une valeur par agence) |
|---|---|---|
| Système | Organisation `NETCORP-SDWAN`, Validator `172.16.0.2`, NTP `172.16.0.254`, bannière, AAA | `system_ip`, `site_id`, `host_name` |
| Transport | VPN 0 : Gi1, couleur `biz-internet`, `encapsulation ipsec`, route par défaut, NAT (partie 2) | Adresse et masque de Gi1, passerelle |
| Service | VPN 10 : Gi3, annonce OMP des réseaux connectés, route vers le VPN 0 (partie 2) | Adresse de Gi3 |

Tout ce qui est **commun** est écrit une fois ; ne restent en variables que les identifiants et les adresses. Moins il y a de variables, moins il y a d'erreurs de saisie, et plus le déploiement d'une agence se réduit à un formulaire.

### Tâche 2

Le groupe génère une configuration complète, qui **remplace** celle du routeur : les objets créés à la main au lab 3.12 sont réécrits avec les noms et l'ordre de SD-WAN Manager (voir le [résultat](configs/solution/EDGE-BDX.cfg)). Le routeur passe en mode géré par le groupe ; les sessions de contrôle et BFD ne tombent que si le profil change l'identité ou les transports.

### Tâche 3

La modification locale est détectée : le routeur apparaît **hors synchronisation** (*Out of Sync* ou *Config Diff*), et SD-WAN Manager affiche la différence. Au prochain déploiement, la configuration du groupe l'**écrase**. La seule bonne façon de changer une agence est de changer le groupe ou ses variables.

## Partie 2 : l'accès Internet local

### Tâche 4

Le VPN 10 ne contient que les réseaux appris par OMP (les sites) : aucune route vers Internet. Et même avec une route, les adresses `10.x` ne peuvent pas sortir sur Internet sans traduction.

### Tâche 5

Dans le profil de transport, **NAT** activé sur Gi1 ; dans le profil de service, une route IPv4 `0.0.0.0/0` de type **Service Route / NAT** (VPN 0). Configuration générée :

```
interface GigabitEthernet1
 ip nat outside
ip nat inside source list nat-dia-vpn-hop-access-list interface GigabitEthernet1 overload
ip nat route vrf 10 0.0.0.0 0.0.0.0 global

EDGE-BDX# show ip route vrf 10
Codes: ... m - OMP, n - NAT ...
n*Nd  0.0.0.0/0 [6/0], 00:01:12, Null0
m     10.101.10.0/24 [251/0] via 10.255.1.2, 00:45:02, Sdwan-system-intf
m     10.102.10.0/24 [251/0] via 10.255.1.2, 00:45:02, Sdwan-system-intf
C     10.111.10.0/24 is directly connected, GigabitEthernet3

EDGE-BDX# show ip nat translations
Pro  Inside global         Inside local          Outside local         Outside global
icmp 100.64.11.2:1         10.111.10.10:1        198.51.100.1:1        198.51.100.1:1
```

`ip nat route vrf 10 … global` fait sortir le trafic du VPN 10 vers la table **globale** (VPN 0), où il est traduit sur l'adresse de Gi1. Le trafic vers les autres sites suit toujours les routes OMP, plus précises : il reste dans la fabric, chiffré.

### Tâche 6

Pour passer par Paris : retirer la route NAT locale et laisser Paris annoncer une route par défaut dans le VPN 10 (ou une politique de données qui envoie le trafic Internet vers le TLOC du hub). **Local** : latence minimale, moins de charge sur le WAN et le site central ; mais la sécurité doit être assurée sur chaque agence (pare-feu de site, filtrage DNS ou SSE dans le nuage). **Central** : un seul point de sécurité, plus simple à auditer ; mais tout le trafic Internet traverse le WAN et dépend du site central.

## Partie 3 : la QoS

### Tâche 7

Dans **Configuration > Policies > Localized Policy** :

| Élément | Valeur |
|---|---|
| *Class Map* | `VOIX` file 0, `CRITIQUE` file 1, `DEFAUT` file 2 |
| *QoS Map* `QOS-NETCORP` | File 0 : 20 %, priorité (LLQ) ; file 1 : 30 % ; file 2 : 70 %, WRED |
| *ACL* `CLASSIFICATION-LAN` | DSCP 46 → classe `VOIX` ; DSCP 26 → `CRITIQUE` ; le reste → `DEFAUT` |

Dans le groupe de configuration (ou le modèle) : QoS map sur Gi1, *shaping rate* 20 000 kbit/s, ACL en entrée de Gi3. Configuration générée : voir les sections QoS de [EDGE-BDX.cfg](configs/solution/EDGE-BDX.cfg).

Le **lissage** est indispensable : l'interface Gi1 est à 1 Gbit/s, l'accès réel à 20 Mbit/s. Sans lissage, les files ne se remplissent jamais sur le routeur et la congestion a lieu chez l'opérateur, où la priorité de la voix est perdue.

### Tâche 8

Le *ping* de Paris **entre** par Gi1 : la QoS de sortie de Bordeaux ne le voit pas. Ce sont les réponses de PC-BDX qui sortent par Gi1, et PC-BDX (un VPCS) ne marque pas ses paquets : ils arrivent sans DSCP sur Gi3 et sont classés en `DEFAUT`. Pour voir la file 0 de Bordeaux, il faut du trafic marqué EF **émis depuis le LAN de Bordeaux** (un vrai téléphone ou un générateur de trafic), ou une classification par adresse ou protocole dans l'ACL de Gi3.

```
EDGE-BDX# show policy-map interface GigabitEthernet1
 GigabitEthernet1
  Service-policy output: QOS-WAN-BDX
    Class-map: class-default (match-any)
      shape (average) cir 20000000, bc 80000, be 80000
      Service-policy : QOS-WAN-FILES
        Class-map: VOIX (match-any)
          0 packets, 0 bytes
          Priority: Strict, b/w exceed drops: 0
        Class-map: DEFAUT (match-any)
          100 packets, 11400 bytes
```

### Tâche 9

Par défaut, le routeur SD-WAN **recopie** le DSCP du paquet d'origine dans l'en-tête IP externe du tunnel : l'opérateur peut donc l'utiliser (cas d'un MPLS avec classes de service). Sur Internet, il est ignoré ou effacé. On peut aussi réécrire le DSCP externe (*rewrite rule*) pour l'adapter aux classes de l'opérateur MPLS.

## Partie 4 : l'API de SD-WAN Manager

### Tâche 10

```
admin@ADM:~$ curl -sk -c cookies.txt -X POST https://10.255.0.1/j_security_check \
    -d 'j_username=admin' -d 'j_password=<mot de passe>'
admin@ADM:~$ TOKEN=$(curl -sk -b cookies.txt https://10.255.0.1/dataservice/client/token)
admin@ADM:~$ curl -sk -b cookies.txt -H "X-XSRF-TOKEN: $TOKEN" https://10.255.0.1/dataservice/device | jq '.data[] | {hostname: ."host-name", ip: ."system-ip", site: ."site-id", reach: .reachability}'
```

(`-k` seulement si tu n'as pas donné le certificat de l'autorité du lab avec `--cacert` ; le script le vérifie.) SD-WAN Manager authentifie par **session** : la première requête est un formulaire web classique qui pose un cookie `JSESSIONID` ; sans ce cookie, chaque appel renverrait la page de connexion (code 200 avec du HTML, piège classique : l'erreur n'est pas un 401). Le **jeton XSRF** protège contre les requêtes forgées depuis un autre site : il est exigé sur tout ce qui modifie (`POST`, `PUT`, `DELETE`), et son absence renvoie une erreur 403 ; un `GET` passe sans lui. Avec le script :

```
admin@ADM:~$ python3 sdwan_api.py devices
hostname     system-ip      site   type     version    joignable
EDGE-BDX     10.255.3.1     30     vedge    17.x       reachable
...
admin@ADM:~$ python3 sdwan_api.py bfd EDGE-BDX
couleur locale   couleur distante site distant system-ip distant etat   uptime
biz-internet     biz-internet     10           10.255.1.1       up     ...
mpls             mpls             10           10.255.1.1       up     ...
```

Même information que l'onglet *Monitor* de l'interface graphique : c'est elle qui appelle ces mêmes points d'entrée. Les ouvrir dans les outils de développement du navigateur est la façon la plus rapide de trouver l'URL qui correspond à un écran.

### Tâche 11

Les points d'entrée `/dataservice/device/...` lisent l'**état** (ce que Manager a collecté des équipements) ; `/dataservice/v1/config-group/...` et `/dataservice/v1/feature-profile/...` manipulent l'**intention** (les groupes de configuration et leurs profils). Pour changer la description :

1. `GET /dataservice/v1/config-group` : identifiant du groupe du site de Bordeaux.
2. `GET /dataservice/v1/feature-profile/sdwan/service/<profileId>` : les parcelles du profil *service*, dont `lan/interface/ethernet/<parcelId>` pour `GigabitEthernet3`.
3. `GET` de cette parcelle, modification du champ `description` dans le JSON, `PUT` de la parcelle complète (l'API ne fait pas de modification partielle ici).
4. `POST /dataservice/v1/config-group/<groupId>/device/deploy` avec la liste des équipements : Manager répond immédiatement avec un **identifiant de tâche** (`processId`), pas avec le résultat.
5. `GET /dataservice/device/action/status/<processId>` jusqu'à l'état `done` ; la réponse détaille chaque équipement (succès, échec, journal).

Toute opération longue de Manager (déploiement, mise à jour logicielle, redémarrage) est **asynchrone** : la réponse HTTP dit « j'ai pris la tâche », et c'est au client de suivre son état. Un script qui ne le fait pas croit avoir réussi alors que le déploiement a échoué. `sdwan_api.py description` affiche les groupes et s'arrête : les identifiants de profils et de parcelles dépendent de ce que tu as créé en partie 1, et les écrire soi-même est l'exercice. La même logique (jeton, intention contre état, tâches asynchrones) vaut pour l'API de Catalyst Center (lab 2.38).

## Réponses aux questions d'entretien

1. Modèles de fonctions : un bloc de configuration réutilisable ; modèle d'équipement : l'assemblage de ces blocs pour un type de routeur. Groupes de configuration : le modèle plus récent, organisé par profils (système, transport, service) et par type de site, avec un assistant et des variables, sans lien à un modèle de matériel précis.
2. Une valeur propre à un routeur, saisie au déploiement ; chaque variable est une source d'erreur et un champ à documenter.
3. Une route du VPN de service vers le VPN 0, et la NAT (PAT) sur l'interface de transport ; le trafic vers les sites garde ses routes OMP plus précises.
4. Le DSCP est recopié par défaut dans l'en-tête externe, et peut être réécrit par une règle.
5. Pour que la congestion se produise sur le routeur, où l'on contrôle les files, et non chez l'opérateur.
6. Une différence entre la configuration réelle et celle de SD-WAN Manager ; elle est signalée, et écrasée au prochain déploiement.
