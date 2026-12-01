# Solution · Lab 4.07 · QoS de bout en bout

> Sorties abrégées, données à titre indicatif : les valeurs de gigue et de MOS dépendent de la charge du serveur EVE. Configurations complètes : [`configs/solution/`](configs/solution/).

## Partie 1 : pourquoi la politique actuelle ne sert à rien

### Tâche 1

```
PHBR# show ip sla statistics 10
        Latest RTT: 48 milliseconds
        Packet Loss Values:
                Loss Source to Destination: 112   Loss Destination to Source: 0
        Jitter Time:
                Source to Destination Jitter Min/Avg/Max: 1/23/61 milliseconds
        Voice Score Values:
                MOS score: 2.10
```

Première raison : **le goulot n'est pas chez BR**. `Ethernet0/0` sort à 10 Mb/s ; avec 3 ou 4 Mb/s de trafic, l'interface n'est jamais saturée, la file d'attente reste vide, la priorité ne joue jamais. C'est le *policer* de PE qui jette tout ce qui dépasse 2 Mb/s, sans distinction de classe :

```
PE# show policy-map interface Ethernet0/0 input
    Class-map: class-default (match-any)
      police:
          cir 2000000 bps, bc 62500 bytes
        conformed 14873 packets, 6201532 bytes; actions: transmit
        exceeded 9241 packets, 12812210 bytes; actions: drop
```

Seconde raison : **la classe voix ne voit rien**. `PM-WAN` est sur l'interface physique, donc après l'encapsulation GRE : le classifieur voit des paquets IP de protocole 47, sans port UDP. `ACL-VOIX-RTP` ne correspond jamais.

```
BR# show policy-map interface Ethernet0/0 output
    Class-map: CM-VOIX-ACL (match-all)
      0 packets, 0 bytes
```

### Tâche 2

Le poste peut marquer son trafic en EF lui-même (ping étendu, `Type of service [0]: 184`). GRE recopie le ToS dans l'en-tête externe : une politique qui ferait confiance au DSCP enverrait ce trafic dans la file prioritaire et étoufferait la vraie voix.

## Partie 2 : marquer à l'entrée

### Tâche 3

```
policy-map PM-MARQUAGE-DONNEES          ! entrée de Ethernet0/1 (postes)
 class CM-ACL-METIER
  set dscp af21
 class CM-ACL-SAUVEGARDE
  set dscp cs1
 class class-default
  set dscp default
policy-map PM-CONFIANCE-VOIX            ! entrée de Ethernet0/2 (téléphones)
 class CM-VOIX
  police cir 192000
   conform-action transmit
   exceed-action set-dscp-transmit default
 class CM-SIGNALISATION
 class class-default
  set dscp default
```

Côté postes, rien n'est cru : tout est remarqué, et seules les applications reconnues reçoivent un DSCP. Côté téléphones, EF et CS3 sont conservés, mais EF est limité à 192 kb/s (deux appels G.711) : un poste branché dans le VLAN voix ne peut pas s'approprier la file prioritaire. Le ping EF de PCBR arrive désormais en `class-default`.

### Tâche 4

Sur HQ, `PM-MARQUAGE-SERVEURS` en entrée de `Ethernet0/1` marque AF21 les réponses venant des ports 443 et 1433 ; les serveurs étant administrés, le reste de leur marquage est conservé (le répondeur IP SLA renvoie la voix en EF).

## Partie 3 : la file d'attente au bon endroit

### Tâche 5

```
policy-map PM-WAN-ENFANT
 class CM-VOIX
  priority 400
 class CM-SIGNALISATION
  bandwidth remaining percent 5
 class CM-METIER
  bandwidth remaining percent 50
  random-detect dscp-based
 class CM-SAUVEGARDE
  bandwidth remaining percent 1
  police cir 256000
   conform-action transmit
   exceed-action drop
 class class-default
  bandwidth remaining percent 44
  fair-queue
policy-map PM-WAN-PARENT
 class class-default
  shape average 1900000
   service-policy PM-WAN-ENFANT
interface Tunnel0
 service-policy output PM-WAN-PARENT
```

- Le **parent** crée artificiellement le goulot chez BR, juste sous le CIR : les paquets attendent dans les files de BR, où la priorité et les parts s'appliquent, au lieu d'être jetés au hasard par PE.
- 1,9 Mb/s plutôt que 2 Mb/s : le *policer* de PE compte le paquet complet tel qu'il arrive (en-têtes GRE et IP compris), alors que le lisseur ne compte pas forcément les mêmes octets selon l'endroit où il s'applique ; la marge de 5 % absorbe cet écart et les rafales.
- Sur `Tunnel0`, la politique s'applique **avant** l'encapsulation : elle voit les DSCP posés à l'entrée (et même les ports d'origine), et elle ne lisse que le trafic de ce tunnel.
- `priority 400` est une priorité stricte avec un *policer* implicite à 400 kb/s en cas de congestion : la voix ne peut pas affamer les autres classes.
- La police de la classe sauvegarde s'applique **toujours**, congestion ou pas ; `bandwidth remaining` ne joue qu'en congestion.

Si la politique devait rester sur l'interface physique (plusieurs tunnels agrégés, par exemple), on garderait la classification par DSCP (recopié dans l'en-tête externe) ; pour classer par ports, il faudrait `qos pre-classify` sur le tunnel, qui donne au classifieur de l'interface physique l'en-tête d'origine.

### Tâche 6

Le même goulot existe dans l'autre sens : PE limite aussi à 2 Mb/s le trafic **vers** l'agence. HQ peut émettre à 10 Mb/s ; sans lissage, c'est encore PE qui jetterait la voix descendante. HQ lisse donc chaque tunnel au débit garanti de l'agence correspondante (c'est l'intérêt d'appliquer la politique au tunnel : un lisseur par site).

## Partie 4 : mesurer

### Tâche 7

```
BR# show policy-map interface Tunnel0 output
  Service-policy output: PM-WAN-PARENT
    Class-map: class-default (match-any)
      shape (average) cir 1900000, bc 7600, be 7600
      Service-policy : PM-WAN-ENFANT
        Class-map: CM-VOIX (match-any)
          Priority: 400 kbps, burst bytes 10000, b/w exceed drops: 0
        Class-map: class-default (match-any)
          (total drops) 6243
PHBR# show ip sla statistics 10
        Packet Loss Values:
                Loss Source to Destination: 0   Loss Destination to Source: 0
        Source to Destination Jitter Min/Avg/Max: 0/2/7 milliseconds
        MOS score: 4.34
```

Les pertes ont changé d'endroit : elles sont dans `class-default` sur BR (et sur HQ dans l'autre sens), choisies par nous, et non plus au hasard chez l'opérateur. Le ping EF du poste a été remarqué et ne touche plus la voix.

### Tâche 8 (papier)

- **Service à quatre classes** : une politique de sortie qui remarque vers les DSCP de l'opérateur (signalisation CS3 vers AF41 si l'opérateur ne la connaît pas, sauvegarde CS1 vers 0…) ; au retour, une politique d'entrée qui restaure si nécessaire. Le modèle interne (RFC 4594, 8 à 12 classes) reste indépendant du contrat.
- **MPLS** : le PE d'entrée copie la priorité dans le champ TC (EXP, 3 bits) de l'étiquette ; selon le mode (*uniform*, *pipe*, *short-pipe*), le DSCP d'origine est ou non modifié à la sortie.
- **Wi-Fi** : WMM définit quatre catégories d'accès (voix, vidéo, *best effort*, arrière-plan) ; le contrôleur traduit DSCP et priorité 802.11 (EF vers la catégorie voix), dans un sens comme dans l'autre.

## Réponses aux questions d'entretien

1. La limite à partir de laquelle on croit le marquage reçu. On la place au plus près de la source, sur l'équipement d'accès, en ne croyant que les équipements administrés (téléphones, serveurs), et en limitant ce qu'on leur accorde.
2. Le lissage retarde (file et temporisation) pour respecter un débit ; la police jette ou remarque immédiatement au-delà. On lisse vers un débit contractuel en sortie, on police à l'entrée ou pour plafonner une classe.
3. La file ne se remplit jamais sur une interface plus rapide que le goulot : la priorité n'a rien à ordonner, et les pertes ont lieu plus loin.
4. Une politique dans une politique : le parent fixe un débit (lissage), l'enfant partage ce débit entre les classes. Le parent crée la congestion là où l'enfant peut agir.
5. Elle conserve l'en-tête d'origine pour la classification sur l'interface physique de sortie d'un tunnel (GRE, IPsec). Nécessaire quand la politique est sur l'interface physique et classe sur autre chose que le DSCP.
6. Délai aller-retour, gigue dans chaque sens, pertes dans chaque sens, et le MOS (ou ICPIF) calculé à partir d'eux.
