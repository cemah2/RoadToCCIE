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

## Partie 5 : la boîte à outils BGP de l'épreuve

### Tâche 12

```
R2(config)#router bgp 65001
R2(config-router)# address-family ipv4
R2(config-router-af)#  aggregate-address 100.0.0.0 255.0.0.0 as-set
R2(config-router-af)#  neighbor 100.64.3.2 route-map RM-VERS-ACQ out
R2(config)#ip prefix-list PL-AGREGAT-OPERATEURS seq 5 permit 100.0.0.0/8
R2(config)#ip prefix-list PL-PUBLIC seq 5 permit 203.0.113.0/24 le 25
R2(config)#route-map RM-VERS-ACQ permit 10
R2(config-route-map)# match ip address prefix-list PL-AGREGAT-OPERATEURS
R2(config-route-map)#route-map RM-VERS-ACQ permit 20
R2(config-route-map)# match ip address prefix-list PL-PUBLIC
```

```
ACQ#show ip bgp 100.0.0.0/8
BGP routing table entry for 100.0.0.0/8
  65010 {100,200,300}, (aggregated by 65000 10.0.0.2)
    100.64.3.1 from 100.64.3.1 (10.0.0.2)
      Origin incomplete, ...
```

Sans `as-set`, l'AS_PATH de l'agrégat ne contient que l'AS de l'agrégateur, et l'attribut `ATOMIC_AGGREGATE` signale qu'une information a été perdue : si ACQ réannonçait un jour cet agrégat à l'AS 100, l'AS 100 ne verrait pas son propre numéro et l'accepterait, d'où une boucle possible. Avec `as-set`, les AS d'origine apparaissent dans un **ensemble** `{100,200,300}` (non ordonné, compté comme un seul saut dans la longueur du chemin) : la détection de boucle fonctionne de nouveau, et `ATOMIC_AGGREGATE` n'est plus posé. Attention aux effets de bord : les communautés des routes agrégées sont **fusionnées** dans l'agrégat (si l'une porte `no-export`, l'agrégat ne sort plus), et tout changement d'un préfixe composant fait réannoncer l'agrégat. Pas de `summary-only` : il supprimerait les préfixes spécifiques vers **tous** les voisins de R2, y compris R1 et R3 à l'intérieur de la confédération ; ici, c'est la route-map de sortie vers ACQ qui fait le tri.

### Tâche 13

```
R1(config-router-af)# neighbor 10.0.0.4 capability orf prefix-list receive
R4(config)#ip prefix-list PL-ORF-DEPUIS-R1 seq 5 deny 8.8.8.0/24
R4(config)#ip prefix-list PL-ORF-DEPUIS-R1 seq 10 permit 0.0.0.0/0 le 32
R4(config-router-af)# neighbor 10.0.0.1 capability orf prefix-list send
R4(config-router-af)# neighbor 10.0.0.1 prefix-list PL-ORF-DEPUIS-R1 in
R4#clear ip bgp 10.0.0.1 in prefix-filter
```

```
R1#show ip bgp neighbors 10.0.0.4 received prefix-filter
Address family: IPv4 Unicast
ip prefix-list 10.0.0.4: 2 entries
   seq 5 deny 8.8.8.0/24
   seq 10 permit 0.0.0.0/0 le 32
```

La capacité ORF (RFC 5291) se négocie à l'ouverture de la session : il faut donc `clear ip bgp ... soft` (ou la session tombe à la configuration de la capacité, c'est le cas sur IOS). Ensuite, R4 pousse sa liste à R1, qui l'applique **en sortie** : R1 ne consomme plus de CPU ni de bande passante pour des préfixes que R4 jettera. Le gain est réel avec une table Internet complète et des dizaines de voisins ; ici, c'est le principe qui compte. `clear ip bgp 10.0.0.1 in prefix-filter` renvoie la liste après modification, sans réinitialiser la session.

### Tâche 14

```
R1(config-router-af)# neighbor 100.64.1.1 remove-private-as
R4(config-router-af)# neighbor 100.64.2.1 remove-private-as
```

Après le retrait provisoire de `no-export` côté ACQ, R1 annonce `10.99.0.0/16` à ISPA avec un AS_PATH `65000` seulement : le `64512` d'ACQ a été retiré (et le `65010`, AS local de présentation, n'y figure pas grâce à `no-prepend replace-as`). Sans cette option, ISPA aurait vu `65000 64512` ; beaucoup d'opérateurs rejettent de tels chemins, ou les acceptent et polluent Internet avec des AS privés. `remove-private-as` ne retire les AS privés que s'ils sont **tous** privés dans le chemin, ou situés avant le premier AS public ; un chemin `65000 64512 300` (un AS public derrière le privé) n'est pas nettoyé, sauf avec l'option `all`. `replace-as` remplace les AS privés par l'AS local au lieu de les retirer, ce qui garde la longueur du chemin et donc les préférences qui en dépendent.

### Tâche 15

```
R4#show ip bgp neighbors 100.64.2.1 | include Four-octets
    Four-octets ASN Capability: advertised and received
```

Les deux côtés supportent les AS de 4 octets (RFC 6793) : un AS comme `4200000000` serait transporté tel quel. Face à un voisin qui ne les supporte pas, le routeur annonce l'AS de transition **23456** (`AS_TRANS`) à la place de tout AS de 4 octets dans `AS_PATH`, et transporte le vrai chemin dans un attribut optionnel transitif, `AS4_PATH`, que les routeurs anciens relaient sans le comprendre et que les routeurs modernes recombinent. Conséquences : deux AS de 4 octets différents paraissent identiques (23456) à un vieux routeur, et la détection de boucle s'en trouve affaiblie. `bgp asnotation dot` affiche `4200000000` sous la forme `64086.59904` (haut.bas sur 16 bits) : purement cosmétique, mais il faut écrire les expressions régulières et les listes d'AS dans la même notation que l'affichage, sinon elles ne correspondent plus.

### Tâche 16

| Besoin | Expression | Sens |
|---|---|---|
| Originées par l'AS 300 | `show ip bgp regexp _300$` | 300 est le dernier AS du chemin |
| Traversé l'AS 200 sans en provenir | `show ip bgp regexp _200_[0-9]+$` | 200 suivi d'au moins un autre AS |
| Locales à la confédération | `show ip bgp regexp ^$` | chemin vide (ou `^\(.*\)$` pour celles qui ont traversé un sous-AS) |

```
R4(config)#ip as-path access-list 10 permit ^200_[0-9]+$
R4(config)#ip as-path access-list 10 permit ^200$
R4(config)#route-map RM-ISPB-IN permit 20
R4(config-route-map)# match as-path 10
R4#clear ip bgp 100.64.2.1 soft in
```

`^200_[0-9]+$` : le chemin commence par 200 (notre voisin), suivi d'exactement un AS (le client direct), puis la fin ; la seconde ligne garde aussi les routes propres à l'AS 200 (sinon on perdrait le réseau de l'opérateur lui-même). Tout ce qui vient de plus loin est exclu. L'entrée `permit 10` de la route-map (préférence locale des routes de l'AS 300) reste telle quelle ; c'est l'entrée `permit 20`, qui laissait tout passer, qui devient sélective : une route-map s'évalue entrée par entrée, et la première qui correspond gagne. Dans une même entrée, plusieurs `match` de types différents se combinent en **et** ; plusieurs entrées, en **ou**. `soft in` réapplique la politique à partir de la table *Adj-RIB-In* (ou demande un *route refresh*), sans couper la session : c'est toujours ainsi qu'on applique un filtre en production.

## Réponses aux questions d'entretien

1. Les pairs de confédération entre sous-AS suivent les règles eBGP : TTL de 1 et contrôle de connexion directe. Entre loopbacks, le paquet fait deux sauts.
2. Le GTSM fixe le TTL sortant à 255 et refuse les paquets dont le TTL est trop bas : seul un voisin réellement adjacent peut parler. Chacun vérifie les paquets de l'autre, donc les deux côtés doivent émettre à 255.
3. Ils permettent de garder l'ancien AS face aux voisins existants pendant une fusion : se présenter sous l'ancien AS (`local-as`), ne pas l'ajouter aux chemins reçus (`no-prepend`), le substituer au nouveau dans les chemins envoyés (`replace-as`), et accepter les deux numéros (`dual-as`).
4. `no-export` : pas en dehors de la confédération. `no-advertise` : à aucun voisin. `local-AS` : pas en dehors du sous-AS.
5. L'opérateur fixe souvent la préférence locale selon le type de voisin (client, pair, transit) ; cette étape passe avant la longueur d'AS-path. Il faut utiliser ses communautés.
6. Réflecteurs dans la plupart des cas (simples, progressifs) ; confédération quand on veut des domaines IGP et administratifs séparés, ou lors d'une fusion.
