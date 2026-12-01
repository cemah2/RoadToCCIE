# Lab 1.26 · Principes du sans-fil : RF, trames 802.11, sécurité WPA2/WPA3 et plan de canaux

| | |
|---|---|
| **Niveau** | ★★☆☆☆ |
| **Durée estimée** | 2 h 30 |
| **Blueprint** | CCNA v2.0 : 1.5 (principes du sans-fil, canaux, SSID, RF, chiffrement), 1.1 (composants : bornes et contrôleur) |
| **Prérequis** | Lab 0.03 (Wireshark) ; le lab 1.18 peut se faire avant ou après |
| **Technologies** | Bandes 2,4 / 5 / 6 GHz et canaux, RSSI, SNR et débits, trames de gestion 802.11, association et poignée de main WPA2, WPA3-SAE et PMF, attaque par désauthentification, itinérance, plan de canaux et placement des bornes |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Bandes 2 · 4 / 5 / 6 GHz et canaux · RSSI · SNR et débits · trames de gestion 802.11 · association et poignée de main WPA2 · WPA3-SAE et PMF · attaque par désauthentification · itinérance · plan de canaux et placement des bornes
> - **Points du blueprint** : CCNA v2.0 : 1.5 (principes du sans-fil, canaux, SSID, RF, chiffrement), 1.1 (composants : bornes et contrôleur)
> - **Avant de commencer** : Lab 0.03 (Wireshark) ; le lab 1.18 peut se faire avant ou après
> - **Au programme** : 16 tâches, 7 tests de validation, 6 questions d'entretien · étude sur papier, sans lab EVE
> - **Rythme conseillé** : P1 ≈ 40 min · P2 ≈ 30 min · P3 ≈ 20 min · P4 ≈ 20 min · P5 ≈ 20 min · P6 ≈ 30 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Sans-fil](../../docs/fiches/sans-fil.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le CCNA demande de **comprendre** le sans-fil plus que de le configurer : pourquoi trois bornes voisines ne peuvent pas partager le canal 6, ce que veut dire −67 dBm, ce qui se passe entre le moment où un portable voit un SSID et celui où il a une adresse IP, ce qui distingue WPA2 de WPA3. Ce lab se fait **sans EVE-NG** : avec Wireshark sur cinq captures 802.11 fournies, et sur papier avec le plan d'un étage.

Les captures ont été produites pour le lab (elles sont synthétiques : clés nulles, codes MIC constants, horodatages compactés) mais leurs en-têtes sont ceux de vraies trames : Wireshark les lit comme une capture faite avec une carte en mode moniteur.

## Objectifs

- Lire une **balise** : SSID, BSSID, canal, bande, débits, sécurité (RSN : chiffrement, méthode d'authentification, PMF), normes (HT, VHT, HE).
- Reconnaître l'**enchaînement** sondage → authentification → association → poignée de main en 4 messages, et savoir où chaque panne de connexion s'arrête.
- Distinguer **WPA2-PSK, WPA2-Entreprise, WPA3-SAE** et le rôle des **trames de gestion protégées** (PMF).
- Reconnaître une **attaque par désauthentification** et expliquer pourquoi WPA3 y résiste.
- Lire une **itinérance** : seuils de RSSI, réassociation, canal.
- Concevoir un **plan de canaux** à trois bornes sur un étage en 2,4 et 5 GHz, et justifier la largeur de canal.

## Topologie

![Topologie](topology.svg)

<!-- labgen:resources:start -->
> Étude sur papier : le schéma décrit le réseau du scénario, il n'y a pas de lab EVE à importer.
<!-- labgen:resources:end -->

Le schéma montre l'infrastructure dont viennent les captures : trois bornes légères pilotées par un contrôleur 9800 en CAPWAP, raccordées en **ports d'accès** du VLAN 99 (le trafic des clients est tunnelé jusqu'au contrôleur, qui le dépose dans le bon VLAN par son trunk), un portable qui se déplace de la borne 1 à la borne 3, et une borne pirate.

## Mise en place

1. Ouvre les fichiers de [`captures/`](captures/) dans Wireshark (ou `tshark -r`, installé avec Wireshark). Pas de serveur EVE : ce lab se fait sur ton poste.
2. Colonnes utiles à ajouter (clic droit sur le champ → *Appliquer comme colonne*) : `wlan.bssid`, `wlan_radio.channel`, `wlan_radio.signal_dbm`, `wlan.fc.type_subtype`.
3. Filtres de départ : `wlan.fc.type_subtype == 8` (balises), `wlan.fc.type_subtype == 11` (authentification), `eapol` (poignée de main), `wlan.fc.type_subtype == 12` (désauthentification).
4. Une feuille (ou le [journal de lab](../../docs/modeles/journal-de-lab.md)) pour les parties sur papier.

## Tâches

### Partie 1 : ce que disent les balises (`01-balises.pcap`)

**Tâche 1.** Dresse l'inventaire : pour chaque BSSID, le SSID, le canal, la bande, la puissance reçue et la sécurité annoncée (chiffrement, méthode d'authentification, PMF). Un SSID n'apparaît pas en clair : lequel, et comment sais-tu qu'il existe quand même ? Combien de **bornes physiques** NetCorp vois-tu, et combien de BSSID ? Explique la relation entre les deux.

**Tâche 2.** Deux réseaux ne devraient pas être là. Lequel est un **voisin** et pourquoi son canal pose problème à la borne NetCorp du 2,4 GHz ? Lequel est une **borne pirate** (*rogue*) et à quoi la reconnais-tu, alors qu'elle annonce exactement le SSID de l'entreprise ? Que risquent les utilisateurs ? Comment un contrôleur la détecte-t-il et que peut-il faire ?

**Tâche 3.** Compare les balises de `NetCorp-Staff` sur les deux bandes : débits de base, éléments HT/VHT/HE, largeur de canal. Sur quelle bande le 802.11ax (Wi-Fi 6) est-il annoncé ? Quel est le canal central et la largeur du canal 5 GHz, et combien de canaux de 20 MHz occupe-t-il ? Pourquoi `NetCorp-IoT` accepte-t-il encore **TKIP** et quel est le prix de ce choix ?

**Tâche 4. (Papier)** Avec les puissances reçues de la capture et un bruit de fond de −92 dBm, calcule le SNR pour chaque borne NetCorp. En te servant des seuils usuels (données : RSSI ≥ −70 dBm et SNR ≥ 20 dB ; voix : ≥ −67 dBm et ≥ 25 dB), dis où se trouve le portable qui a fait la capture par rapport aux bornes.

### Partie 2 : se connecter (`02-association-wpa2.pcap`)

**Tâche 5.** Numérote les étapes de la connexion du portable à `NetCorp-Invites` : sondage, authentification, association, poignée de main. Pour chaque trame, qui parle à qui ? Pourquoi l'authentification 802.11 « ouverte » (deux trames) ne prouve-t-elle rien, alors que la vraie preuve vient après ?

**Tâche 6.** Dans la requête d'association, le client annonce la sécurité qu'il va utiliser. Compare-la avec ce que la borne proposait dans sa réponse de sondage : la borne accepte deux méthodes, le client n'en choisit qu'une. Laquelle, et qu'est-ce que cela dit du portable ?

**Tâche 7.** Les quatre messages EAPOL : qui envoie lequel, qu'est-ce qui circule (ANonce, SNonce, MIC, clé de groupe) et à partir de quel message les deux côtés possèdent la clé de session ? Pourquoi la clé partagée (PSK) elle-même ne circule-t-elle jamais ? Un attaquant qui capture ces quatre messages peut-il retrouver le mot de passe du Wi-Fi invités ?

### Partie 3 : WPA3 (`03-wpa3-sae.pcap`)

**Tâche 8.** Cette fois le portable se connecte à `NetCorp-Staff` en WPA3. Combien de trames d'authentification, avec quel **algorithme** (champ *Authentication Algorithm*) et quel **groupe** cryptographique ? Que remplace cet échange par rapport à la poignée de main WPA2, et pourquoi rend-il l'attaque par dictionnaire hors ligne impossible ? La poignée de main en quatre messages existe-t-elle encore ?

**Tâche 9.** Dans la requête d'association, lis les deux bits PMF (*Management Frame Protection Capable / Required*) et compare-les avec ceux du réseau `NetCorp-Invites` en Partie 2. Pourquoi WPA3 rend-il PMF obligatoire et à quoi cela sert-il concrètement ? Que signifie « WPA3 transition mode » pour un réseau qui doit encore accueillir de vieux clients ?

### Partie 4 : une attaque (`04-deauthentification.pcap`)

**Tâche 10.** Décris ce qui se passe : combien de trames de désauthentification, de qui vers qui, avec quel **code de raison**, en combien de temps ? Donne trois indices dans la capture qui montrent qu'elles ne viennent **pas** de la vraie borne, bien qu'elles portent son adresse. Que fait le client ensuite et pourquoi cela intéresse-t-il l'attaquant ?

**Tâche 11. (Papier)** Quelle fonctionnalité aurait fait ignorer ces trames par le client ? Sur quel réseau de la Partie 1 est-elle activable, et sur lequel est-elle obligatoire ? Quelles contre-mesures côté contrôleur (détection, confinement, alerte) ?

### Partie 5 : se déplacer (`05-itinerance.pcap`)

**Tâche 12.** Suis la puissance reçue des balises de la borne 1 au fil de la capture. À quel niveau le portable décide-t-il de chercher ailleurs ? Quelles trames envoie-t-il, sur quel canal, et en quoi la **réassociation** diffère-t-elle d'une association (un champ de plus : lequel, et à quoi sert-il) ? Pourquoi la borne 1 envoie-t-elle une dissociation à la fin ?

**Tâche 13. (Papier)** Le portable a dû refaire une poignée de main complète. Avec 802.1X, cela peut prendre plusieurs centaines de millisecondes et couper un appel. Quels mécanismes (802.11r, 802.11k, 802.11v, mise en cache des clés) réduisent ce temps, et lequel suppose que les deux bornes soient pilotées par le même contrôleur ?

### Partie 6 : concevoir (papier)

L'étage fait **60 m × 25 m**, cloisons en plaques de plâtre, une cage d'ascenseur en béton au centre. Trois bornes bi-bande (2,4 et 5 GHz), 60 utilisateurs, voix sur Wi-Fi exigée. Deux voisins : une boulangerie au rez-de-chaussée sur le canal 3 et un cabinet à l'étage au-dessus sur le canal 6.

**Tâche 14.** Place les trois bornes sur un croquis de l'étage et attribue les canaux 2,4 GHz. Justifie le choix des canaux par rapport aux voisins et explique pourquoi « canal automatique » sur chaque borne, sans contrôleur, donne souvent un mauvais résultat.

**Tâche 15.** Attribue les canaux 5 GHz et choisis la largeur (20, 40 ou 80 MHz) pour un étage de bureaux dense. Quels canaux 5 GHz exigent le **DFS**, et quel inconvénient cela apporte-t-il ? Si l'entreprise achète des bornes Wi-Fi 6E, qu'apporte la bande de 6 GHz à ce plan ?

**Tâche 16.** Donne la liste des réglages que tu vérifies sur le contrôleur après l'installation (puissance d'émission, débits de base minimum, nombre de clients par borne, bande préférée) et explique l'effet de **désactiver les débits 1, 2 et 5,5 Mb/s** sur un réseau de bureaux.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Sans-fil** ([fiche](../../docs/fiches/sans-fil.md))
>   - Canaux 2,4 GHz : seuls 1, 6 et 11 ne se recouvrent pas ; deux AP voisins sur 1 et 3 se brouillent plus que deux AP sur le même canal (qui au moins se partagent le temps de parole).
>   - Un WLAN sur le 9800 n'émet qu'une fois associé à un *policy profile* dans un *policy tag* **et** si ce tag est appliqué à l'AP : le WLAN activé seul ne suffit pas.
>   - Les AP joignent le contrôleur en CAPWAP (UDP 5246/5247) : découverte par DHCP option 43, DNS `CISCO-CAPWAP-CONTROLLER`, ou broadcast local ; une horloge fausse sur le WLC invalide les certificats et les AP ne joignent pas.
>   - En mode central, le trafic client sort par le WLC (VLAN côté contrôleur) ; en FlexConnect local switching, par le trunk de l'AP : le VLAN doit exister sur le switch de l'AP.
>   - WPA3-SAE n'est pas compatible avec un client WPA2 seul : prévois le mode de transition (WPA2+WPA3) tant que des clients anciens existent, et PMF en `optional`.
>   - Une puissance d'émission maximale sur chaque AP **dégrade** l'itinérance : les clients restent collés à l'AP lointain ; ajuste puissance et seuil RSSI, pas seulement le nombre d'AP.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Vérification | Résultat attendu |
|---|---|
| `tshark -r captures/01-balises.pcap -T fields -e wlan.ssid -e wlan_radio.channel \| sort -u` | Sept BSSID ; canaux `3`, `6` et `11` en 2,4 GHz, `36` en 5 GHz ; un SSID vide |
| Filtre `wlan.rsn.akms.type == 8` sur `01-balises.pcap` | Seules les balises `NetCorp-Invites` (SAE annoncé à côté de PSK) |
| Filtre `eapol` sur `02-association-wpa2.pcap` | Quatre trames `Key (Message 1 of 4)` à `(4 of 4)` |
| Filtre `wlan.fixed.auth.alg == 3` sur `03-wpa3-sae.pcap` | Quatre trames : *Commit* et *Confirm* dans chaque sens |
| Filtre `wlan.fc.type_subtype == 12` sur `04-deauthentification.pcap` | 40 trames en 0,2 s, raison `7`, puissance `-39` dBm |
| Filtre `wlan.fc.type_subtype == 2` sur `05-itinerance.pcap` | Une réassociation dont le champ *Current AP* vaut `00:a2:ee:b1:00:11` |
| Plan de canaux de la Partie 6 relu avec la solution | Canaux 2,4 GHz sans chevauchement entre bornes ni avec les voisins ; 5 GHz en 20 ou 40 MHz, DFS justifié |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] sort -u` → Sept BSSID ; canaux `3`, `6` et `11` en 2,4 GHz, `36` en 5 GHz ; un SSID vide
> - [ ] Filtre `wlan.rsn.akms.type == 8` sur `01-balises.pcap` → Seules les balises `NetCorp-Invites` (SAE annoncé à côté de PSK)
> - [ ] Filtre `eapol` sur `02-association-wpa2.pcap` → Quatre trames `Key (Message 1 of 4)` à `(4 of 4)`
> - [ ] Filtre `wlan.fixed.auth.alg == 3` sur `03-wpa3-sae.pcap` → Quatre trames : *Commit* et *Confirm* dans chaque sens
> - [ ] Filtre `wlan.fc.type_subtype == 12` sur `04-deauthentification.pcap` → 40 trames en 0,2 s, raison `7`, puissance `-39` dBm
> - [ ] Filtre `wlan.fc.type_subtype == 2` sur `05-itinerance.pcap` → Une réassociation dont le champ *Current AP* vaut `00:a2:ee:b1:00:11`
> - [ ] Plan de canaux de la Partie 6 relu avec la solution → Canaux 2,4 GHz sans chevauchement entre bornes ni avec les voisins ; 5 GHz en 20 ou 40 MHz, DFS justifié
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Réponses rédigées **avant** d'ouvrir la solution, puis comparées
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Bandes 2 · 4 / 5 / 6 GHz et canaux · RSSI · SNR et débits · trames de gestion 802.11 · association et poignée de main WPA2 · WPA3-SAE et PMF · attaque par désauthentification · itinérance · plan de canaux et placement des bornes.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1</summary>

Le BSSID est l'adresse MAC de la radio pour ce SSID : plusieurs SSID sur une même borne donnent des BSSID consécutifs (`…:11`, `…:12`, `…:13`). Un SSID masqué donne une balise avec un élément SSID de longueur 0 : Wireshark affiche `<MISSING>` ou `Wildcard`.
</details>

<details>
<summary>Tâche 2</summary>

Compare le constructeur de l'adresse MAC (Wireshark le résout), la bande, la présence d'un élément RSN et le bit *Privacy* des capacités.
</details>

<details>
<summary>Tâche 7</summary>

`eapol.keydes.key_info` : les bits *Install*, *Ack*, *MIC*, *Secure* changent d'un message à l'autre. Le message 2 contient aussi l'élément RSN du client ; le message 3 porte la clé de groupe chiffrée.
</details>

<details>
<summary>Tâche 10</summary>

Regarde `wlan_radio.signal_dbm` des balises de la vraie borne, puis celui des désauthentifications. Puis les numéros de séquence (`wlan.seq`). Puis le rythme.
</details>

<details>
<summary>Tâche 12</summary>

Colonne `wlan_radio.signal_dbm` sur le filtre `wlan.bssid == 00:a2:ee:b1:00:11`. Le champ cherché dans la réassociation est `wlan.fixed.current_ap`.
</details>

<details>
<summary>Tâche 14</summary>

En 2,4 GHz, seuls trois canaux ne se chevauchent pas. Le voisin du dessous occupe le 3, qui déborde sur le 1 **et** le 6 ; celui du dessus occupe le 6. Il n'y a pas de solution parfaite : il y a un moindre mal, à justifier.
</details>

## Pour aller plus loin

- Fais une vraie capture : sous Linux, `sudo ip link set wlan0 down ; sudo iw wlan0 set type monitor ; sudo ip link set wlan0 up ; sudo iw wlan0 set channel 6`, puis Wireshark sur `wlan0`. Compare tes balises à celles du lab.
- `tools/panne.py` ne sait pas casser une radio, mais le lab 2.34 reprend ces notions avec un vrai contrôleur : WPA3, itinérance entre contrôleurs, FlexConnect.
- Le lab 1.18 configure le contrôleur 9800 : WLAN, profils, étiquettes. Fais-le dans la foulée si ce n'est pas déjà fait.

## Questions d'entretien

1. Pourquoi n'utilise-t-on que les canaux 1, 6 et 11 en 2,4 GHz, et pourquoi le 5 GHz n'a-t-il pas ce problème ?
2. Un utilisateur a « cinq barres » et un débit catastrophique. Quelles causes envisagez-vous ?
3. Décrivez ce qui se passe entre le moment où un portable voit un SSID et celui où il a une adresse IP.
4. Quelle est la différence entre WPA2-PSK et WPA3-SAE pour l'utilisateur, et pour l'attaquant ?
5. À quoi servent les trames de gestion protégées (802.11w), et quelle attaque empêchent-elles ?
6. Comment une borne pirate qui annonce votre SSID est-elle détectée, et que faites-vous ?

## Solution

[SOLUTION.md](SOLUTION.md) : lecture détaillée des cinq captures, calculs, plan de canaux commenté.
