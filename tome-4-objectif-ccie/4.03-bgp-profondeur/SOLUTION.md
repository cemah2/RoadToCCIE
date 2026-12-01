# Solution · Lab 4.03 · BGP en profondeur

> Sorties abrégées, données à titre indicatif. Configurations complètes : [`configs/solution/`](configs/solution/).

## Partie 1 : les sessions

### Tâche 1 : GTSM

```
ISPA# show ip bgp neighbors 100.64.1.2 | include TTL|state
  BGP state = Active
  External BGP neighbor may be up to 1 hop away.
  Mininum incoming TTL 254, Outgoing TTL 255
```

ISPA applique le GTSM (`ttl-security hops 1`) : il envoie ses paquets avec un TTL de 255 et **rejette** ceux dont le TTL est inférieur à 254. R1, sans GTSM, envoie ses paquets eBGP avec un TTL de 1 : ISPA les jette, la session ne dépasse pas `Active`. Correction sur R1 :

```
router bgp 65001
 neighbor 100.64.1.1 ttl-security hops 1
```

Le GTSM protège le plan de contrôle : un attaquant à plusieurs sauts ne peut pas forger un paquet qui arrive avec un TTL de 254 ou plus. `ttl-security` et `ebgp-multihop` s'excluent mutuellement.

### Tâche 2 : confédération et loopbacks

Les pairs de confédération entre sous-AS sont traités comme des pairs eBGP : TTL de 1 et contrôle « directement connecté ». Entre loopbacks, il faut `ebgp-multihop 2` (ou `disable-connected-check`). R2 et R3 l'ont, R1 et R4 non (`show ip bgp neighbors 10.0.0.4` : *External BGP neighbor not directly connected*). Correction des deux côtés :

```
router bgp 65001               ! R1 (et l'équivalent sur R4)
 neighbor 10.0.0.4 ebgp-multihop 2
```

### Tâche 3 : `local-as`

```
ACQ#
%BGP-3-NOTIFICATION: sent to neighbor 100.64.3.1 passive 2/2 (peer in wrong AS) 2 bytes FDE8
```

ACQ attend l'AS 65010, R2 se présente comme l'AS 65000 (l'identifiant de la confédération, `FDE8` en hexadécimal). Correction sur R2 :

```
router bgp 65001
 neighbor 100.64.3.2 local-as 65010 no-prepend replace-as dual-as
```

- `local-as 65010` : R2 se présente à ACQ comme l'AS 65010 ;
- `no-prepend` : R2 n'ajoute pas 65010 aux chemins **reçus** d'ACQ ; le reste de l'AS voit `64512`, pas `65010 64512` ;
- `replace-as` : dans les chemins **envoyés** à ACQ, 65010 remplace 65000 (`65010 100` au lieu de `65010 65000 100`) ;
- `dual-as` : R2 accepte une session ouverte avec 65010 **ou** 65000 ; ACQ pourra migrer sans intervention sur R2.

## Partie 2 : à l'intérieur de l'AS

### Tâche 4 : prochain saut

```
R3# show ip bgp 100.200.0.0
  200
    100.64.2.1 (inaccessible) from 10.0.0.4 (10.0.0.4)
```

Un routeur iBGP ne modifie pas le prochain saut d'une route eBGP ; et dans une confédération, le prochain saut est **aussi conservé entre sous-AS**. Les liens vers les opérateurs et vers ACQ ne sont pas dans OSPF : leurs adresses sont inaccessibles partout sauf sur le routeur de bordure. Correction : `next-hop-self` sur chaque routeur de bordure, vers **tous** ses pairs internes (iBGP et confédération) : R1 vers R2 et R4, R4 vers R3 et R1, R2 vers R1 et R3 (pour ACQ). Annoncer les liens externes dans OSPF en interfaces passives serait une alternative.

### Tâche 5 : `send-community`

Sur IOS-XE, les communautés ne sont pas transmises par défaut. R2 reçoit bien `10.99.0.0/16` marqué `no-export`, mais le transmet à R1 et R3 sans communauté ; R4 le réannonce alors à ISPB (ISPA le rejette grâce à son filtre de préfixes clients). Correction : `send-community both` sur toutes les sessions internes (R1, R2, R3, R4).

Dans une confédération, `no-export` signifie « ne pas sortir de la confédération » : la route traverse la frontière entre sous-AS, mais pas vers ISPA ou ISPB. `local-AS` (*NO_EXPORT_SUBCONFED*) l'aurait bloquée à la frontière du sous-AS 65001 : R3 et R4 ne la connaîtraient plus.

```
R4# show ip bgp 10.99.0.0
  (65001) 64512
    10.0.0.2 (metric 30) from 10.0.0.3 (10.0.0.3)
      Community: no-export
```

### Tâche 6 : modèles

```
router bgp 65001
 template peer-session INTERNE
  update-source Loopback0
 exit-peer-session
 template peer-policy INTERNE
  next-hop-self
  send-community both
 exit-peer-policy
 neighbor 10.0.0.1 inherit peer-session INTERNE
 neighbor 10.0.0.3 inherit peer-session INTERNE
 neighbor 10.0.0.3 ebgp-multihop 2
 address-family ipv4
  neighbor 10.0.0.1 inherit peer-policy INTERNE
  neighbor 10.0.0.3 inherit peer-policy INTERNE
```

`show ip bgp template peer-session INTERNE` liste les voisins qui en héritent. Les modèles de session portent les paramètres de transport (source, minuteurs, multihop) ; les modèles de politique portent ce qui dépend de la famille d'adresses (prochain saut, communautés, filtres). Les deux s'héritent en cascade (`inherit peer-policy` dans un autre modèle).

## Partie 3 : la politique

### Tâche 7 : préférence locale

```
route-map RM-ISPA-IN permit 10          ! R1
 set local-preference 200
ip as-path access-list 20 permit ^200(_300)?$   ! R4
route-map RM-ISPB-IN permit 10
 match as-path 20
 set local-preference 300
route-map RM-ISPB-IN permit 20
```

La préférence locale est transmise à tous les pairs internes, **y compris entre sous-AS d'une confédération** (comme le MED et le prochain saut) : la confédération se comporte vers l'extérieur comme un seul AS. Le `weight`, local au routeur, ne remplirait pas l'exigence. L'expression `^200(_300)?$` correspond aux chemins `200` et `200 300`, mais pas à `200 100`.

### Tâche 8 : agrégation

```
router bgp 65001               ! R1 (et R4)
 address-family ipv4
  aggregate-address 203.0.113.0 255.255.255.0 summary-only
```

`summary-only` supprime les `/25` vers **tous** les voisins du routeur qui agrège, pairs internes compris : R1 ne transmet plus les `/25` à R4 (qui les reçoit encore de R3). Ici sans conséquence ; si l'agrégat était fait sur un routeur qui est le seul chemin interne, il faudrait plutôt filtrer les `/25` vers les opérateurs (liste de préfixes en sortie) ou utiliser un `suppress-map`.

### Tâche 9 : communauté de l'opérateur

ISPB donne une préférence locale de 150 à ses clients : la route reçue de R4 l'emporte sur celle reçue d'ISPA (préférence 100) **avant** la comparaison des AS-path. Le *prepend* ne joue qu'à longueur d'AS-path, une étape trop tard. La seule façon d'influencer ISPB est sa communauté publiée :

```
route-map RM-ISPB-OUT permit 10         ! R4
 set community 200:80
router bgp 65002
 address-family ipv4
  neighbor 100.64.2.1 send-community
  neighbor 100.64.2.1 route-map RM-ISPB-OUT out
```

```
ISPB# show ip bgp 203.0.113.0
  100 65000
    100.64.0.1 from 100.64.0.1, localpref 100, valid, external, best
  65000
    100.64.2.2 from 100.64.2.2, localpref 80, valid, external
      Community: 200:80
```

### Tâche 10 : `maximum-prefix`

```
router bgp 65002               ! R4
 address-family ipv4
  neighbor 100.64.2.1 maximum-prefix 50 80 restart 5
```

### Tâche 11 : confédération ou réflecteurs (papier)

| | Confédération | Réflecteurs de routes |
|---|---|---|
| AS-path | Segments `AS_CONFED_SEQUENCE` internes, retirés à la sortie | Inchangé ; boucles évitées par `ORIGINATOR_ID` et `CLUSTER_LIST` |
| Prochain saut | Conservé entre sous-AS | Conservé |
| Choix du chemin | Les chemins de confédération sont comparés comme des chemins internes (préférence locale, MED conservés) | Le réflecteur ne transmet que son meilleur chemin : risque de choix sous-optimal (sauf `add-path`) |
| Migration | Lourde (renumérotation en sous-AS) | Progressive, client par client |
| Usage | Grandes organisations, fusions, IGP séparés par sous-AS | Cas le plus courant |

`bgp deterministic-med` regroupe les chemins par AS voisin avant de comparer les MED (le résultat ne dépend plus de l'ordre d'arrivée). `bgp always-compare-med` compare les MED entre AS voisins différents. `bgp bestpath med confed` compare les MED des chemins qui ne traversent que la confédération (sinon ignorés).

## Réponses aux questions d'entretien

1. Les pairs de confédération entre sous-AS suivent les règles eBGP : TTL de 1 et contrôle de connexion directe. Entre loopbacks, le paquet fait deux sauts.
2. Le GTSM fixe le TTL sortant à 255 et refuse les paquets dont le TTL est trop bas : seul un voisin réellement adjacent peut parler. Chacun vérifie les paquets de l'autre, donc les deux côtés doivent émettre à 255.
3. Ils permettent de garder l'ancien AS face aux voisins existants pendant une fusion : se présenter sous l'ancien AS (`local-as`), ne pas l'ajouter aux chemins reçus (`no-prepend`), le substituer au nouveau dans les chemins envoyés (`replace-as`), et accepter les deux numéros (`dual-as`).
4. `no-export` : pas en dehors de la confédération. `no-advertise` : à aucun voisin. `local-AS` : pas en dehors du sous-AS.
5. L'opérateur fixe souvent la préférence locale selon le type de voisin (client, pair, transit) ; cette étape passe avant la longueur d'AS-path. Il faut utiliser ses communautés.
6. Réflecteurs dans la plupart des cas (simples, progressifs) ; confédération quand on veut des domaines IGP et administratifs séparés, ou lors d'une fusion.
