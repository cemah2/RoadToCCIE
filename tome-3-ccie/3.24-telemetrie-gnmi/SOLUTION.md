# Solution · Lab 3.24 · Télémétrie : gNMI, MDT, Telegraf, InfluxDB et Grafana

> Sorties abrégées, données à titre indicatif.

## Partie 1 : gNMI à la main

### Tâche 1

```
gnxi
gnxi server
gnxi port 50052

auto$ gnmic -a 10.255.0.1:50052 -u admin -p 'NetCorp!2026' --insecure capabilities
gNMI version: 0.10.0
supported models:
  - Cisco-IOS-XE-interfaces-oper, Cisco Systems, Inc., 2023-03-01
  - openconfig-interfaces, OpenConfig working group, 3.0.0
  ...
supported encodings:
  - JSON
  - JSON_IETF
  - PROTO
```

Sur les versions plus anciennes, les commandes sont `gnmi-yang`, `gnmi-yang server` et `gnmi-yang port`. Sans TLS, les identifiants circulent en clair : c'est réservé au lab.

### Tâche 2

```
auto$ gnmic -a 10.255.0.1:50052 -u admin -p 'NetCorp!2026' --insecure get --encoding json_ietf \
      --path "openconfig-interfaces:interfaces/interface[name=GigabitEthernet2]/state/counters"
[
  {
    "updates": [
      {
        "Path": "openconfig-interfaces:interfaces/interface[name=GigabitEthernet2]/state/counters",
        "values": {
          "interfaces/interface/state/counters": {
            "in-octets": "1984231",
            "in-unicast-pkts": "15012",
            "out-octets": "2011477",
            ...
```

Le modèle OpenConfig est **le même** chez tous les constructeurs qui le prennent en charge : un outil écrit pour lui fonctionne ailleurs. Le modèle natif (`Cisco-IOS-XE-interfaces-oper`) est propre à IOS-XE, souvent plus riche (débits calculés par le routeur, compteurs d'erreurs détaillés), mais il faut l'adapter pour chaque plateforme.

### Tâche 3

En `sample`, un message toutes les 5 secondes, que les compteurs aient changé ou non. En `on-change`, un premier message avec l'état actuel (synchronisation initiale), puis **rien** tant que l'état ne change pas ; l'arrêt de Gi2 envoie aussitôt `DOWN`, son retour `UP`. Le mode `on_change` ne convient qu'aux données qui changent rarement (états, voisins) : pour des compteurs, il enverrait un message à chaque paquet.

## Partie 2 : la collecte en continu

### Tâche 4

[`telegraf.conf`](configs/solution/AUTO/telemetrie/telegraf.conf) : entrée `inputs.gnmi` avec deux abonnements (`sample` 10 s sur les compteurs, `on_change` sur l'état). Les mesures prennent le nom de l'abonnement (`interfaces`, `etat_interfaces`), les étiquettes `source` (le routeur) et `name` (l'interface), les champs le nom des feuilles YANG (`in_octets`, `oper_status`).

```
auto$ sudo docker compose -f ~/telemetrie/docker-compose.yml restart telegraf
auto$ sudo docker compose -f ~/telemetrie/docker-compose.yml exec influxdb influx query \
      'from(bucket:"telemetrie") |> range(start:-1m) |> filter(fn:(r) => r._measurement == "interfaces") |> limit(n:2)'
```

### Tâche 5

```
telemetry ietf subscription 101
 encoding encode-kvgpb
 filter xpath /process-cpu-ios-xe-oper:cpu-usage/cpu-utilization/five-seconds
 source-address 10.0.99.1
 stream yang-push
 update-policy periodic 1000
 receiver ip address 10.0.99.20 57000 protocol grpc-tcp

R1# show telemetry ietf subscription 101 receiver
Telemetry subscription receivers detail:
  Subscription ID: 101
  Address: 10.0.99.20
  Port: 57000
  Protocol: grpc-tcp
  State: Connected
```

`update-policy periodic` s'exprime en **centièmes** de seconde : 1000 donne 10 secondes. Une seconde souscription (102) envoie la mémoire toutes les 30 secondes. Sur R2, `source-address 10.0.12.2` (son adresse vers R1). Les versions récentes d'IOS-XE proposent aussi des récepteurs nommés (`telemetry receiver protocol …`, `receiver name …`) ; la forme ci-dessus reste acceptée.

### Tâche 6

| | *Dial-in* (gNMI) | *Dial-out* (abonnement IETF) |
|---|---|---|
| Qui ouvre la connexion | Le collecteur | Le routeur |
| Où est la liste des données | Dans le collecteur (Telegraf) | Dans la configuration du routeur |
| Collecteur redémarré | Il se réabonne | Le routeur se reconnecte tout seul |
| Routeur redémarré | Le collecteur se reconnecte (`redial`) | L'abonnement repart de la configuration |
| Pare-feu | Ouvrir vers les routeurs (50052) | Ouvrir vers le collecteur (57000) |

Le *dial-in* centralise la décision (un seul fichier pour tout le parc) ; le *dial-out* traverse mieux les pare-feu et ne dépend pas d'un collecteur qui connaît chaque routeur.

## Partie 3 : voir et alerter

### Tâche 7

Les compteurs d'octets sont **cumulés** depuis le démarrage de l'interface : leur valeur brute grimpe sans cesse. Le débit est la pente de la courbe : `derivative(unit: 1s, nonNegative: true)` donne des octets par seconde (`nonNegative` ignore le retour à zéro d'un compteur), multipliés par 8 pour des bits par seconde. Avec un *ping* de 1400 octets sans délai, quelques Mbit/s s'affichent sur Gi2 de R2 et Gi1 de R1.

### Tâche 8

Alerte sur la requête `etat_interfaces`, condition « dernière valeur différente de `UP` », évaluée toutes les 10 secondes, sans délai de grâce. Le message `on_change` arrive en une à deux secondes ; l'alerte se déclenche à la prochaine évaluation, soit en moins de 20 secondes en tout. Avec un sondage SNMP toutes les cinq minutes, il faut jusqu'à cinq minutes, et une coupure de deux minutes peut passer totalement inaperçue (sauf *trap*).

### Tâche 9

Télémétrie : données plus fréquentes et plus précises (horodatées par le routeur), charge plus faible (le routeur prépare les données une fois et les pousse au lieu de répondre à des requêtes successives), modèles YANG riches, transport chiffrable (TLS). En contrepartie : outils et volumes à gérer, moins universelle que SNMP sur les équipements anciens. `kvgpb` (protobuf clé-valeur) est binaire et compact : bien moins de volume et de CPU à l'encodage et au décodage que du JSON.

## Réponses aux questions d'entretien

1. En *dial-in*, le collecteur ouvre la session et s'abonne ; en *dial-out*, le routeur, configuré pour cela, se connecte au collecteur et pousse.
2. `sample` envoie à intervalle fixe ; `on_change` seulement quand la valeur change (après une synchronisation initiale).
3. Un chemin dans un modèle YANG (avec clés de liste) ; l'origine précise quel arbre de modèles (OpenConfig, natif) est visé.
4. Le routeur prépare les données en interne et les pousse d'un seul flux, sans requêtes ni parcours de MIB répétés.
5. Dérivée du compteur d'octets dans le temps, en ignorant les remises à zéro, multipliée par 8.
6. JSON ou JSON_IETF (lisible), protobuf (`gpb`, `kvgpb` : compact) ; protobuf pour les gros volumes.
