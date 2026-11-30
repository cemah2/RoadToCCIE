# Solution · Lab 2.24 · QoS : classification, marquage, files d'attente et lissage

> Sorties abrégées, données à titre indicatif : les compteurs dépendent de la vitesse à laquelle IOL génère le *ping*.

## Partie 1 : état des lieux

### Tâche 1

```
VOIP-BR# show ip sla statistics 10
IPSLA operation id: 10
Type of operation: udp-jitter
        Latest RTT: 2 milliseconds
Latest operation return code: OK
RTT Values:
        Number Of RTT: 1000             RTT Min/Avg/Max: 1/2/9 milliseconds
Jitter Time:
        Source to Destination Jitter Min/Avg/Max: 0/1/6 milliseconds
        Destination to Source Jitter Min/Avg/Max: 0/1/7 milliseconds
Packet Loss Values:
        Loss Source to Destination: 0
        Loss Destination to Source: 0
Voice Score Values:
        Calculated Planning Impairment Factor (ICPIF): 1
MOS score: 4.34
```

Avec le codec `g711alaw`, chaque mesure envoie 1 000 paquets de 172 octets toutes les 20 ms (20 s d'« appel »), puis calcule un MOS. 4,34 est le maximum pour G.711.

### Tâche 2

```
VOIP-BR# show ip sla statistics 10 | include Loss|MOS|RTT Min
        RTT Values: Number Of RTT: 594   RTT Min/Avg/Max: 1/38/251 milliseconds
        Loss Source to Destination: 241
        Loss Destination to Source: 165
MOS score: 2.21

PE# show policy-map interface Ethernet0/0
 Ethernet0/0
  Service-policy input: CONTRAT-1M
    Class-map: class-default (match-any)
      30 second offered rate 4823000 bps, drop rate 3841000 bps
      police:
          cir 1000000 bps, bc 31250 bytes
        conformed 9121 packets, 12863112 bytes; actions:
          transmit
        exceeded 39090 packets, 55574610 bytes; actions:
          drop
  Service-policy output: CONTRAT-1M
    Class-map: class-default (match-any)
      30 second offered rate 4415000 bps, drop rate 3419000 bps
```

Près de la moitié des paquets voix sont perdus, et le MOS s'effondre.

### Tâche 3

L'interface de BR fonctionne à 10 Mbit/s : elle n'est jamais congestionnée, donc **aucune file d'attente** ne se forme chez BR, et ses politiques de file d'attente n'auraient rien à faire. Le débit réel est limité plus loin, par le *policer* de l'opérateur, qui **détruit** tout ce qui dépasse 1 Mbit/s, sans distinction de classe. La voix est perdue au même taux que le transfert.

C'est le pire endroit : un *policer* ne met rien en attente, ne connaît pas nos priorités, et les pertes sont subies au lieu d'être choisies. La solution : **lisser** le trafic chez nous, juste sous le débit du contrat, pour que la congestion se produise dans **nos** files d'attente, où l'on décide qui passe.

## Partie 2 : classification et marquage

### Tâche 4

```
ip access-list extended ACL-VOIX-RTP
 permit udp 192.168.10.0 0.0.0.255 any range 16384 32767
ip access-list extended ACL-VOIX-SIGNAL
 permit udp 192.168.10.0 0.0.0.255 any eq 5060
 permit tcp 192.168.10.0 0.0.0.255 any eq 5060
 remark Controle IP SLA (le telephone simule)
 permit udp 192.168.10.0 0.0.0.255 any eq 1967
!
class-map match-all VOIX-RTP
 match dscp ef
 match access-group name ACL-VOIX-RTP
class-map match-all VOIX-SIGNAL
 match access-group name ACL-VOIX-SIGNAL
!
policy-map MARQUAGE-VOIX
 class VOIX-RTP
  set dscp ef
 class VOIX-SIGNAL
  set dscp cs3
 class class-default
  set dscp default
!
interface Ethernet0/0
 service-policy input MARQUAGE-VOIX
```

`match-all` : le paquet doit être marqué EF **et** être un flux RTP. C'est une **confiance conditionnelle** : un PC branché sur le LAN voix qui marquerait tout en EF retomberait dans `class-default`. Le contrôle IP SLA (UDP 1967) est rangé avec la signalisation : s'il était perdu, la mesure échouerait.

### Tâche 5

```
ip access-list extended ACL-APPLI-METIER
 permit tcp 192.168.20.0 0.0.0.255 host 10.0.0.10 eq www
 permit tcp 192.168.20.0 0.0.0.255 host 10.0.0.10 eq 443
ip access-list extended ACL-SAUVEGARDE
 permit ip 192.168.20.0 0.0.0.255 host 10.0.1.20
class-map match-all APPLI-METIER
 match access-group name ACL-APPLI-METIER
class-map match-all SAUVEGARDE
 match access-group name ACL-SAUVEGARDE
policy-map MARQUAGE-DONNEES
 class APPLI-METIER
  set dscp af21
 class SAUVEGARDE
  set dscp cs1
 class class-default
  set dscp default
interface Ethernet0/1
 service-policy input MARQUAGE-DONNEES
```

Test de la frontière de confiance :

```
PC-BR# ping
Target IP address: 10.0.0.10
Repeat count [5]: 100
Extended commands [n]: y
Type of service [0]: 184

BR# show policy-map interface Ethernet0/1 input
    Class-map: class-default (match-any)
      100 packets, 11400 bytes
      Match: any
      QoS Set
        dscp default
          Packets marked 100
```

Le PC a beau marquer EF, son trafic part en DSCP 0 : il ne pourra jamais voler la file prioritaire.

### Tâche 6

```
ip access-list extended ACL-VOIX-RTP
 permit udp host 10.0.0.10 range 16384 32767 192.168.10.0 0.0.0.255
ip access-list extended ACL-VOIX-SIGNAL
 permit udp host 10.0.0.10 eq 1967 192.168.10.0 0.0.0.255
ip access-list extended ACL-APPLI-METIER
 permit tcp host 10.0.0.10 eq www 192.168.0.0 0.0.255.255
 permit tcp host 10.0.0.10 eq 443 192.168.0.0 0.0.255.255
ip access-list extended ACL-SAUVEGARDE
 permit ip host 10.0.1.20 192.168.0.0 0.0.255.255
policy-map MARQUAGE-SERVEURS
 class VOIX-RTP
  set dscp ef
 class VOIX-SIGNAL
  set dscp cs3
 class APPLI-METIER
  set dscp af21
 class SAUVEGARDE
  set dscp cs1
 class class-default
  set dscp default
interface Ethernet0/0
 service-policy input MARQUAGE-SERVEURS
```

Le sens retour se classe sur les ports **source** (le serveur répond depuis 16384, 80, 443). Le répondeur IP SLA renvoie généralement le ToS reçu, mais on ne fait pas confiance au serveur : on marque nous-mêmes.

### Tâche 7

| PHB | Décimal | Binaire (6 bits) | Octet ToS |
|---|---|---|---|
| EF | 46 | 101110 | 184 |
| AF21 | 18 | 010010 | 72 |
| CS3 | 24 | 011000 | 96 |
| CS1 | 8 | 001000 | 32 |

Le DSCP occupe les 6 bits de poids fort de l'ancien octet ToS : ToS = DSCP × 4. D'où 46 × 4 = 184.

Dans un campus, la frontière de confiance se place sur le **port d'accès** du commutateur : confiance conditionnelle envers le téléphone (détecté par CDP ou LLDP), réécriture de tout le reste. Le PC branché derrière le téléphone n'est jamais cru sur parole.

## Partie 3 : files d'attente et lissage

### Tâche 8

```
class-map match-any VOIX
 match dscp ef
class-map match-any SIGNAL-ROUTAGE
 match dscp cs3
 match dscp cs6
class-map match-any APPLI
 match dscp af21
class-map match-any FOND
 match dscp cs1
!
policy-map WAN-ENFANT
 class VOIX
  priority percent 30
 class SIGNAL-ROUTAGE
  bandwidth remaining percent 10
 class APPLI
  bandwidth remaining percent 40
  random-detect dscp-based
 class FOND
  bandwidth remaining percent 5
 class class-default
  bandwidth remaining percent 45
  fair-queue
policy-map WAN-PARENT
 class class-default
  shape average 950000
  service-policy WAN-ENFANT
!
interface Ethernet0/2
 service-policy output WAN-PARENT
```

La politique d'entrée (marquage) et celle de sortie (files) sont séparées : on marque **une fois** à la frontière, puis chaque équipement se contente de lire le DSCP. Les paquets BGP générés par BR sont marqués CS6 par IOS : ils tombent dans `SIGNAL-ROUTAGE`.

### Tâche 9

```
ip access-list extended ACL-AGENCE-BR
 permit ip any 192.168.10.0 0.0.0.255
 permit ip any 192.168.20.0 0.0.0.255
class-map match-all AGENCE-BR
 match access-group name ACL-AGENCE-BR
policy-map WAN-SIEGE
 class AGENCE-BR
  shape average 950000
  service-policy WAN-ENFANT
interface Ethernet0/2
 service-policy output WAN-SIEGE
```

C'est un lissage **par site** : le siège a un accès plus rapide, mais chaque agence ne peut pas recevoir plus que son contrat. Avec plusieurs agences, on ajoute une classe par agence dans `WAN-SIEGE`, chacune avec son lisseur et la même politique fille.

### Tâche 10

```
VOIP-BR# show ip sla statistics 10 | include Loss|MOS|RTT Min
        RTT Values: Number Of RTT: 1000  RTT Min/Avg/Max: 1/9/31 milliseconds
        Loss Source to Destination: 0
        Loss Destination to Source: 0
MOS score: 4.34

BR# show policy-map interface Ethernet0/2 output
 Ethernet0/2
  Service-policy output: WAN-PARENT
    Class-map: class-default (match-any)
      30 second offered rate 4690000 bps, drop rate 3740000 bps
      shape (average) cir 950000, bc 3800, be 3800
      target shape rate 950000

      Service-policy : WAN-ENFANT
        queue stats for all priority classes:
          (queue depth/total drops/no-buffer drops) 0/0/0
        Class-map: VOIX (match-any)
          30 second offered rate 87000 bps, drop rate 0000 bps
          Match:  dscp ef (46)
          Priority: 30% (285 kbps), burst bytes 7100, b/w exceed drops: 0
        Class-map: SIGNAL-ROUTAGE (match-any)
          30 second offered rate 1000 bps, drop rate 0000 bps
        Class-map: class-default (match-any)
          30 second offered rate 4600000 bps, drop rate 3740000 bps
          (queue depth/total drops/no-buffer drops/flowdrops) 64/30915/0/30915
          bandwidth remaining 45%
          Fair-queue: per-flow queue limit 16 packets

PE# show policy-map interface Ethernet0/0 | include exceeded
        exceeded 39090 packets, 55574610 bytes; actions:
```

Les pertes ont **changé de place** : elles se font maintenant dans `class-default` de BR (le transfert), et plus du tout dans la voix. Le compteur `exceeded` de PE ne bouge plus : on n'envoie jamais plus que le contrat. La gigue de la voix reste faible : un paquet de 1 400 octets à 950 kbit/s occupe le lien environ 12 ms, c'est le pire retard qu'un paquet voix puisse subir derrière lui.

### Tâche 11

30 % de 950 kbit/s = 285 kbit/s, soit **3 appels** G.711 (3 × 87 = 261 kbit/s).

La file prioritaire a un ***policer* implicite**, actif **seulement en cas de congestion** : au-delà de 285 kbit/s, l'excédent est détruit. Il frappe la classe entière, pas le quatrième appel : les **quatre** appels sont dégradés. D'où la nécessité d'un contrôle d'admission (CAC) sur l'IPBX, qui refuse le quatrième appel. Sans congestion, la classe peut dépasser sa limite : le *policer* implicite ne s'applique pas.

### Tâche 12

Le transfert vers la sauvegarde obtient presque **950 kbit/s** : seul sur le lien, il prend toute la place. `bandwidth` (et `bandwidth remaining`) est une **garantie minimale en cas de congestion**, pas un plafond. Les ressources inutilisées sont redistribuées aux classes actives (l'ordonnanceur « conserve le travail »). Pour plafonner une classe, il faut un `police` ou un `shape` dans la classe.

## Partie 4 : interpréter une configuration

### Tâche 13

1. **10 Mbit/s** : le lisseur parent.
2. **VOIX** : `priority level 1` est servi strictement avant `priority level 2`.
3. Elle est **détruite** au-delà de 1 Mbit/s : avec un `police` explicite, la limite s'applique toujours, même sans congestion (à la différence du *policer* implicite de la tâche 11).
4. Débit restant : 10 − 0,512 − 1,024 = 8,464 Mbit/s, partagé dans le rapport 4 pour 1 : **6,77 Mbit/s** pour CRITIQUE et **1,69 Mbit/s** pour `class-default`.
5. **AF13** : avec `random-detect dscp-based`, les seuils par défaut sont plus bas pour les précédences de perte élevées (AFx3 < AFx2 < AFx1). AF13 commence à être détruit avant AF11.

## Réponses aux questions d'entretien

1. *Best effort* (aucune QoS), IntServ (réservation par flux avec RSVP, ne passe pas à l'échelle) et DiffServ (classes marquées, traitement par saut). L'entreprise utilise DiffServ.
2. Le *policer* détruit ou remarque l'excédent immédiatement, sans délai ajouté. Le *shaper* met l'excédent en file d'attente et le transmet plus tard, au prix d'un délai ; il ne s'applique qu'en sortie.
3. *Low Latency Queuing* : CBWFQ plus une file à priorité stricte. Elle est limitée (*policer* implicite) pour qu'un excès de trafic prioritaire n'affame pas les autres classes.
4. Le plus près possible de la source : au port d'accès, avec une confiance conditionnelle envers les téléphones et une réécriture de tout le reste.
5. WRED détruit aléatoirement des paquets avant que la file soit pleine, pour ralentir certaines sessions TCP plutôt que toutes à la fois (synchronisation globale). La voix est en UDP : ses pertes ne ralentissent rien, elles dégradent seulement l'appel. Elle est protégée par la file prioritaire.
6. Parce que l'interface émettra à 1 Gbit/s et que l'opérateur détruira l'excédent sans tenir compte des classes. Le lisseur ramène le débit au contrat, pour que la congestion (et le choix de ce qui est perdu) se produise chez nous.
