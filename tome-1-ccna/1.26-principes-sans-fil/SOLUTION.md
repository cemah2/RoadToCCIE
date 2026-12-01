# Solution · Lab 1.26 · Principes du sans-fil

## Partie 1 : les balises

### Tâche 1

| BSSID | SSID | Canal · bande | Reçu | Chiffrement | Authentification | PMF |
|---|---|---|---|---|---|---|
| `00:a2:ee:b1:00:11` | NetCorp-Staff | 6 · 2,4 GHz | −48 dBm | CCMP (AES) | 802.1X (WPA2-Entreprise) | capable |
| `00:a2:ee:b1:00:12` | NetCorp-Invites | 6 · 2,4 GHz | −48 dBm | CCMP | PSK **et** SAE (WPA2/WPA3 transition) | capable |
| `00:a2:ee:b1:00:13` | *(masqué)* | 6 · 2,4 GHz | −48 dBm | CCMP, **TKIP** aussi | PSK | non |
| `00:a2:ee:b1:00:21` | NetCorp-Staff | 36 · 5 GHz | −55 dBm | CCMP | 802.1X | capable |
| `00:a2:ee:b1:00:22` | NetCorp-Invites | 36 · 5 GHz | −55 dBm | CCMP | PSK et SAE | capable |
| `34:2c:c4:17:0b:5e` | Boulangerie-Martin | 3 · 2,4 GHz | −71 dBm | CCMP | PSK | capable |
| `d8:47:32:9c:aa:01` | NetCorp-Staff | 11 · 2,4 GHz | −62 dBm | **aucun** (ouvert) | aucune | — |

Le SSID masqué est `…:13` : sa balise existe (une borne émet toujours des balises, c'est ainsi que les clients synchronisent leur horloge et apprennent le canal), mais l'élément SSID est de longueur 0. Le réseau est `NetCorp-IoT` ; on l'apprendrait d'une réponse de sondage adressée à un client qui le demande par son nom. Masquer un SSID n'est pas une mesure de sécurité.

Deux **bornes physiques** NetCorp (la radio 2,4 GHz de la borne 1, `…:1x`, et la radio 5 GHz de la borne 2, `…:2x`), cinq BSSID : chaque SSID diffusé par une radio reçoit son propre BSSID (adresse MAC dérivée de celle de la radio). Un BSSID = un SSID sur une radio ; une borne = autant de BSSID que de SSID × radios.

### Tâche 2

**Voisin** : `Boulangerie-Martin`, constructeur différent (Wireshark résout l'OUI `34:2c:c4` en un fabricant grand public), signal faible (−71 dBm : à travers un plancher), canal **3**. En 2,4 GHz un canal occupe 22 MHz : le canal 3 recouvre les canaux 1 à 5 et déborde sur le 6. La borne NetCorp sur le canal 6 subit donc des **interférences de canal adjacent** : les deux réseaux ne s'entendent pas assez pour se partager le temps de parole (CSMA/CA) mais assez pour se brouiller. C'est pire qu'un voisin sur le même canal.

**Pirate** : `d8:47:32:9c:aa:01`, SSID `NetCorp-Staff` mais **réseau ouvert** (pas d'élément RSN, bit *Privacy* à 0), constructeur inconnu de l'entreprise, canal 11, pas d'élément HT (vieux matériel ou borne logicielle), puissance intermédiaire. Un portable configuré pour `NetCorp-Staff` en 802.1X ne s'y connectera pas automatiquement (le profil exige l'entreprise), mais un utilisateur qui choisit « NetCorp-Staff » à la main dans la liste tombe sur un réseau ouvert où tout son trafic est lisible (jumeau maléfique, *evil twin*) et où on peut lui présenter un faux portail. Le contrôleur la détecte par les radios de ses bornes (scan hors canal, ou borne en mode *monitor*) : un BSSID inconnu qui annonce un SSID de l'entreprise est classé **rogue malveillant** ; il peut la localiser, alerter, et la **confiner** (envoyer des désauthentifications vers ses clients, ce qui est légalement encadré : on confine son propre SSID usurpé, pas le Wi-Fi du voisin).

### Tâche 3

- **2,4 GHz** : débits de base 1, 2, 5,5, 11 Mb/s (802.11b, obligatoires, les `(B)`), puis 18 à 54 (OFDM) ; élément ERP ; HT (802.11n) présent, pas de VHT ni de HE : la radio 2,4 GHz tourne en 802.11n, 20 MHz.
- **5 GHz** : débits de base 6, 12, 24 ; HT **et** VHT (802.11ac) **et** HE (802.11ax, élément étendu 35) : c'est là que **Wi-Fi 6** est annoncé. L'élément *VHT Operation* donne une largeur de **80 MHz** avec canal central **42** : le canal primaire 36 plus les canaux 40, 44 et 48, soit **quatre** canaux de 20 MHz. Pratique pour le débit d'un seul client, coûteux en nombre de canaux disponibles dans un étage dense (voir Partie 6).
- `NetCorp-IoT` accepte TKIP à côté de CCMP pour de vieux objets (imprimantes, capteurs, lecteurs) qui ne savent faire que WPA1. Le prix : TKIP est cassé (attaques sur le MIC, pas de protection des trames de gestion), le 802.11n refuse les hauts débits quand TKIP est négocié (le réseau tombe à 54 Mb/s), et le contrôleur signale le WLAN comme non conforme. On isole ces objets dans leur VLAN, on filtre, et on remplace le matériel.

### Tâche 4

SNR = RSSI − bruit : borne 1 (2,4 GHz) : −48 − (−92) = **44 dB** ; borne 2 (5 GHz) : −55 − (−92) = **37 dB** ; voisin : 21 dB ; pirate : 30 dB. Le portable est **tout près de la borne 1** (−48 dBm, c'est quelques mètres sans obstacle), un peu plus loin de la borne 2, les deux largement au-dessus des seuils voix. Le portable restera pourtant de préférence en 5 GHz si la *band steering* est active : le SNR y est suffisant et la bande est moins encombrée. À retenir : −48 dBm n'est pas « deux fois mieux » que −55, c'est **cinq fois** plus de puissance (7 dB).

## Partie 2 : la connexion WPA2

### Tâche 5

1. **Sondage** (trames 1 à 3) : le client diffuse une *Probe Request* sans SSID (« qui est là ? ») puis une dirigée vers `NetCorp-Invites` ; la borne 5 GHz répond par une *Probe Response*, copie de sa balise adressée au client. C'est le scan **actif** ; le scan passif consiste à écouter les balises.
2. **Authentification 802.11** (4, 5) : algorithme 0 (*Open System*), séquence 1 du client, séquence 2 de la borne, statut 0. Héritage de 1997 : elle sert à **enregistrer** la station auprès de la borne, elle ne vérifie rien. La vraie authentification vient avec 802.1X ou la poignée de main.
3. **Association** (6, 7) : le client demande à rejoindre le BSS en déclarant ses capacités, débits et sécurité (élément RSN) ; la borne accepte (statut 0) et attribue un **AID** (ici 1), l'identifiant du client dans les cartes TIM des balises (trafic en attente quand il dort).
4. **Poignée de main en quatre messages** (8 à 11), seule étape qui prouve que chacun connaît la clé partagée, et qui produit les clés de session. Après, le client est « connecté » au sens Wi-Fi ; le DHCP vient ensuite, dans des trames de données chiffrées.

Pour dépanner une connexion qui échoue, on cherche **où la séquence s'arrête** : pas de réponse de sondage (canal, SSID, bande), association refusée (statut ≠ 0 : trop de clients, débits incompatibles), poignée de main qui boucle sur le message 1 (**mauvaise clé** : le message 2 du client porte un MIC faux, la borne réémet le 1 jusqu'à l'échéance), ou rien après le message 4 (problème DHCP ou VLAN, plus Wi-Fi du tout).

### Tâche 6

La réponse de sondage annonce deux AKM : **PSK (2)** et **SAE (8)** : c'est le mode de transition WPA2/WPA3. La requête d'association du client ne porte que **PSK** : ce portable ne sait pas (ou n'a pas été autorisé à) faire WPA3. Le réseau tombe donc en WPA2 pour lui, avec PMF seulement *capable*. Un client WPA3 sur le même SSID aurait choisi SAE et PMF requis. Le mode de transition protège donc les clients modernes sans exclure les anciens, mais un attaquant peut tenter de **forcer la rétrogradation** d'un client qui accepte les deux : WPA3 impose à ces clients de refuser de se connecter en WPA2 à un réseau dont ils ont déjà vu une balise SAE.

### Tâche 7

| Message | Sens | Contient | Clé en main ? |
|---|---|---|---|
| 1 | borne → client | **ANonce** (aléa de la borne), compteur de rejeu 1 | Le client calcule la **PTK** à partir de PMK (dérivée de la PSK et du SSID), ANonce, SNonce, et des deux adresses MAC |
| 2 | client → borne | **SNonce**, **MIC** calculé avec la PTK, élément RSN du client | La borne calcule à son tour la PTK et vérifie le MIC : si le client avait une autre PSK, le MIC est faux |
| 3 | borne → client | ANonce de nouveau, MIC, **GTK** (clé de groupe pour le broadcast) chiffrée, bits *Install* et *Secure* | Les deux ont la PTK ; la borne prouve qu'elle aussi connaît la PSK |
| 4 | client → borne | MIC, acquittement | Les deux installent les clés ; les trames suivantes sont chiffrées |

La PSK ne circule jamais : seules des valeurs **dérivées** (MIC) et des aléas sont échangés, la clé de session est calculée de chaque côté. Mais le MIC du message 2 est une fonction de la PSK, des aléas et des adresses MAC, tous capturés : un attaquant qui a les quatre messages (ou même seulement 1 et 2) peut **essayer des mots de passe hors ligne** à des millions par seconde jusqu'à retrouver celui qui donne le bon MIC. C'est pourquoi un Wi-Fi invités en WPA2-PSK doit avoir une clé longue, et pourquoi WPA3 a été conçu.

## Partie 3 : WPA3

### Tâche 8

**Quatre** trames d'authentification, algorithme **3 (SAE)**, groupe **19** (courbe elliptique P-256) : un *Commit* dans chaque sens (séquence 1 : chacun envoie un scalaire et un élément de courbe), puis un *Confirm* dans chaque sens (séquence 2 : chacun prouve qu'il a obtenu la même clé). C'est un échange de type Diffie-Hellman « augmenté » par le mot de passe (*Dragonfly*) : le mot de passe sert à choisir un point de la courbe, jamais à calculer quelque chose qu'un observateur pourrait vérifier hors ligne. Chaque tentative de mot de passe exige un **nouvel échange en direct** avec la borne, qui peut ralentir ou bloquer : l'attaque par dictionnaire hors ligne de la Tâche 7 disparaît. SAE produit une PMK **par session** (secret persistant : la capture d'aujourd'hui ne sera pas déchiffrable même si la clé fuit demain, *forward secrecy*). La poignée de main en quatre messages **existe toujours** après l'association (trames 7 à 10) : elle dérive la PTK et distribue la GTK à partir de cette PMK, comme en WPA2.

### Tâche 9

Requête d'association WPA3 : AKM SAE, **MFPC = 1 et MFPR = 1** (PMF requis). Sur `NetCorp-Invites` en Partie 2 : MFPC = 1, MFPR = 0 (capable, pas exigé) et le client WPA2 n'a pas demandé la protection. Les trames de gestion (désauthentification, dissociation, requêtes d'action) voyagent en clair et non signées en WPA2 : n'importe qui peut en forger (Partie 4). PMF (802.11w) les **chiffre ou les signe** avec la clé de session ; une désauthentification forgée est alors ignorée. WPA3 l'impose parce qu'un protocole qui résiste au vol du mot de passe mais pas à un déni de service à trois trames n'aurait pas de sens. **Mode de transition** : le même SSID annonce PSK + SAE et PMF *capable* : les clients WPA3 montent en SAE + PMF, les anciens restent en WPA2 ; c'est le compromis de `NetCorp-Invites`. Dès que l'inventaire des clients le permet, on passe en WPA3 seul (SAE, PMF requis).

## Partie 4 : la désauthentification

### Tâche 10

Lecture de la capture : une rafale de 40 trames de désauthentification en 0,2 s, à destination de toutes les stations, code de raison 7, alors que la borne légitime continue d'émettre ses balises normalement. Les trois signes qui trahissent une source étrangère sont la **puissance reçue** différente de celle des balises du même BSSID, des **numéros de séquence** sans rapport avec ceux de la borne, et le **rythme** (une borne saine n'émet jamais ainsi). Le client se reconnecte aussitôt : c'est précisément ce que le trafic montre ensuite, et c'est ce qui rend ces épisodes repérables dans les journaux du contrôleur (reconnexions en boucle d'un même client).

### Tâche 11

Les **trames de gestion protégées** (PMF, 802.11w) : le client ne tient compte que des trames de gestion authentifiées par la clé de session. En Partie 1, PMF est *capable* sur `NetCorp-Staff` et `NetCorp-Invites` (actif si le client le demande), absent sur `NetCorp-IoT`, et il est **obligatoire** dès qu'un client monte en WPA3. Côté contrôleur : détection d'intrusion sans fil (signatures de rafales de trames de gestion, alertes), identification et localisation de la source par les bornes, et journalisation ; la plupart des contrôleurs savent aussi **confiner** une borne pirate (en lui envoyant à leur tour des désauthentifications, ce qui est légalement encadré : on confine ses propres SSID usurpés, pas le Wi-Fi du voisin). La vraie parade reste PMF : tant que des clients WPA2 sans PMF existent, la désauthentification forgée fonctionne.

## Partie 5 : se déplacer

### Tâche 12

Les balises de la borne 1 (`00:a2:ee:b1:00:11`, canal 6) passent de −55 à −80 dBm en six intervalles. Le portable envoie du trafic jusqu'à −80 dBm, puis se met à **sonder** : une requête de sondage pour `NetCorp-Staff` émise sur le **canal 44** (le portable change de canal pour chercher ; c'est pour cela que l'itinérance coûte du temps : il faut balayer les canaux). La borne 3 répond à −52 dBm ; le portable fait une authentification ouverte (deux trames) puis une **réassociation**. Le seuil de décision est propre à chaque pilote (souvent entre −70 et −75 dBm, ou un écart de 10 dB avec une meilleure borne) : ici, la décision est prise autour de −77 / −80 dBm, ce qui est tard, et explique le trafic dégradé juste avant.

La requête de réassociation contient un champ de plus que l'association : **Current AP** (`00:a2:ee:b1:00:11`), l'adresse de l'ancienne borne. Il permet à la nouvelle borne (ou au contrôleur) de récupérer le contexte du client auprès de l'ancienne (trames en attente, et avec les bonnes options, les clés), et de notifier l'ancienne. C'est pourquoi la borne 1 envoie ensuite une **dissociation** avec le code de raison 8 (*station leaving BSS*) : elle libère les ressources du client. La poignée de main EAPOL complète est refaite (quatre trames) avec la borne 3.

### Tâche 13

| Mécanisme | Ce qu'il réduit | Condition |
|---|---|---|
| Mise en cache des clés (PMKID, *opportunistic key caching*) | Évite de refaire 802.1X ; la poignée de main à quatre messages reste | Les bornes partagent la PMK : **même contrôleur** (ou même domaine de mobilité) |
| **802.11r** (*fast transition*) | La poignée de main complète : les clés sont dérivées à l'avance, la réassociation transporte ce qu'il faut (2 trames au lieu de 4 + 802.1X) | Les bornes du même domaine de mobilité ; les clients doivent le supporter (certains objets anciens s'y perdent, d'où les modes « adaptatifs ») |
| **802.11k** (*neighbor report*) | Le temps de **balayage** : la borne donne au client la liste des bornes voisines et leurs canaux, il ne sonde que celles-là | Côté client et borne |
| **802.11v** (*BSS transition management*) | La décision : la borne suggère au client de partir vers une borne précise avant que le signal ne soit mauvais | Côté client et borne |

Pour la voix, la cible est une itinérance sous 50 ms : 802.11r + k + v ensemble, avec un contrôleur qui tient les clés. Sans contrôleur commun (bornes autonomes de deux marques), il reste le choix du seuil côté client et un recouvrement correct des cellules.

## Partie 6 : concevoir

### Tâche 14

Croquis : l'étage est un rectangle de 60 × 25 m avec la cage d'ascenseur en béton au centre, qui coupe la propagation. Trois bornes en **triangle décalé**, pas en ligne : A à 12 m du bord ouest, B au centre mais décalée vers la façade nord pour contourner la cage, C à 12 m du bord est ; chaque poste est ainsi à moins de 15 m d'une borne, et aucune cellule ne doit traverser la cage pour couvrir sa zone.

Canaux 2,4 GHz : seuls **1, 6 et 11** ne se chevauchent pas. La boulangerie occupe le canal 3 (qui empiète sur 1 **et** 6 : le pire choix de voisin possible) et le cabinet du dessus le 6. On place donc **11** sur la borne la plus proche du cabinet et de la boulangerie (si elles sont du même côté), **1** à l'opposé, et **6** sur la borne la plus éloignée du cabinet, en acceptant que le 2,4 GHz soit de toute façon dégradé : la bonne conception pousse les clients capables vers le 5 GHz (tâche 16). Le mode « canal automatique » borne par borne échoue parce que chaque borne optimise pour elle-même au démarrage, sans vue d'ensemble ni coordination : deux bornes voisines peuvent choisir le même canal à quelques secondes d'intervalle, et chacune réévalue à des moments différents. Un contrôleur (ou une fonction de gestion radio centralisée) voit toutes les bornes et tous les voisins, et attribue les canaux globalement, puis les ajuste lentement.

### Tâche 15

En 5 GHz, les canaux de 20 MHz ne se chevauchent pas : on a le choix. Pour un étage dense avec voix, **20 MHz** (ou 40 MHz au plus) par borne : des canaux larges augmentent le débit d'un client isolé mais réduisent le nombre de canaux distincts disponibles et augmentent les interférences entre cellules ; en bureaux, la **capacité** (beaucoup de clients) prime sur le débit d'un seul. Trois bornes, par exemple 36, 44 et 149 en 20 MHz (ou 36/44/149 en 40 MHz : 36+40, 44+48, 149+153).

Les canaux **52 à 64 et 100 à 144** (bandes UNII-2 et UNII-2 étendue) exigent le **DFS** (*dynamic frequency selection*) : la borne doit écouter les radars avant d'émettre (jusqu'à une minute, dix pour certains canaux météo) et **changer de canal immédiatement** si elle en détecte un, ce qui coupe les clients ; près d'un aéroport ou d'un port, c'est fréquent. Avantage : plus de canaux, moins encombrés ; inconvénient : des coupures imprévisibles et des clients qui ne scrutent pas ces canaux. On les utilise en bureaux loin des radars, en gardant la voix sur des canaux non DFS si possible.

Le **6 GHz** (Wi-Fi 6E, puis Wi-Fi 7) apporte 480 MHz de spectre supplémentaire en Europe (canaux 1 à 93, soit 24 canaux de 20 MHz, sans DFS et sans voisins hérités), réservé aux clients Wi-Fi 6E qui doivent y utiliser WPA3. Pour cet étage : trois canaux de 40 voire 80 MHz sans aucun chevauchement, et le 2,4 GHz relégué aux objets connectés. La portée est un peu plus courte qu'en 5 GHz : le placement en triangle reste valable.

### Tâche 16

À vérifier après installation :

- **Puissance d'émission** : pas au maximum ; une borne trop puissante a une cellule que les clients (moins puissants) ne peuvent pas « remonter », et retient les clients trop longtemps avant l'itinérance. Objectif : cellules équilibrées, recouvrement de 15 à 20 % entre voisines, en laissant la gestion radio ajuster.
- **Débits de base minimum** (*mandatory rates*) : désactiver 1, 2 et 5,5 Mb/s en 2,4 GHz, fixer le minimum à 12 ou 24 Mb/s ; en 5 GHz, 12 ou 24 Mb/s.
- **Nombre de clients par borne** et répartition de charge (*load balancing*) : 60 utilisateurs sur trois bornes, 20 à 25 par borne.
- **Bande préférée** (*band steering*) : pousser les clients bi-bande vers le 5 GHz (et le 6 GHz).
- Et aussi : l'heure (NTP) du contrôleur, le VLAN de chaque SSID, PMF, la détection des pirates, les seuils d'alerte radio.

Désactiver les débits lents a trois effets : les **balises et les trames de gestion** sont émises au débit de base le plus bas, donc elles occupent moins de temps d'antenne (une balise à 1 Mb/s consomme autant de temps que 54 fois la même à 54 Mb/s) ; les clients **trop loin** pour tenir 12 Mb/s ne peuvent plus s'associer et basculent plus tôt vers une borne plus proche (la cellule « rétrécit » sans toucher à la puissance) ; et les équipements très anciens (802.11b) sont exclus. C'est l'un des réglages les plus efficaces et les moins coûteux pour un réseau de bureaux dense.

## Réponses aux questions d'entretien

1. En 2,4 GHz, les canaux sont espacés de 5 MHz mais une transmission occupe 20 MHz : deux canaux ne sont indépendants que s'ils sont séparés d'au moins cinq numéros, d'où 1, 6 et 11 (13 canaux en Europe, 1, 5, 9, 13 est aussi possible mais incompatible avec les voisins en 1/6/11). En 5 GHz, les canaux numérotés sont déjà espacés de 20 MHz : aucun chevauchement entre canaux adjacents.
2. Les « barres » ne mesurent que la puissance reçue. Causes possibles : interférences (SNR faible malgré un bon RSSI : micro-ondes, Bluetooth, voisin sur le même canal), cellule saturée (trop de clients, temps d'antenne partagé), débits lents d'un client éloigné qui ralentissent toute la cellule, canal large sur une bande encombrée, trames de gestion à bas débit, ou tout simplement un problème en amont de la borne (uplink, DHCP, DNS, WAN).
3. Balayage (balises reçues ou requêtes de sondage), choix d'une borne, authentification 802.11 ouverte (deux trames), association (requête et réponse, avec l'AID), authentification de sécurité (poignée de main EAPOL à quatre messages pour WPA2-PSK ; SAE puis EAPOL pour WPA3 ; 802.1X/EAP puis EAPOL en entreprise), puis le trafic de couche 3 habituel : DHCP (découverte, offre, requête, accusé), ARP de la passerelle, DNS.
4. Pour l'utilisateur, rien ne change (un mot de passe). Pour l'attaquant, tout : en WPA2-PSK, une capture de la poignée de main permet une attaque par dictionnaire hors ligne ; en WPA3-SAE, chaque essai de mot de passe exige un échange en direct avec la borne, le secret de session est éphémère (*forward secrecy*) et les trames de gestion sont protégées.
5. Elles authentifient et chiffrent les trames de gestion unicast (désauthentification, dissociation, action) et protègent les diffusions par un code d'intégrité : un attaquant ne peut plus déconnecter un client en forgeant une désauthentification, attaque qui sert au déni de service et à forcer une nouvelle poignée de main à capturer.
6. Les bornes écoutent les autres canaux en arrière-plan et le contrôleur compare les BSSID entendus à ceux qu'il gère : un BSSID inconnu qui annonce un SSID de l'entreprise est classé pirate (*rogue*), localisé par triangulation des puissances reçues, et peut être confiné (désauthentification de ses clients, uniquement si l'on est sûr qu'il usurpe le réseau de l'entreprise). On vérifie ensuite s'il est branché sur le réseau filaire (détection par la MAC côté switch, ou par un test de connectivité) : c'est le cas grave, à débrancher sur-le-champ.

