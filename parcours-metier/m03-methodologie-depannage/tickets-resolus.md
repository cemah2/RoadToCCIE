# Tickets du mardi : exemples remplis

> Solution des tâches 3 à 8 du module M.03, à partir du gabarit [`ticket-incident.md`](../modeles/ticket-incident.md). Les heures sont celles d'un traitement dans l'ordre proposé par la solution ; les sorties de commandes sont abrégées.

## INC-2026-0414 : tout le trafic Internet du siège passe par l'opérateur de secours

| | |
|---|---|
| **Ouvert le** | Lundi 14 h 20 par M. Durand |
| **Impact** | 3 · entreprise : coût, et plus de secours réel (voir Suites) |
| **Urgence** | 2 · gêne (Internet fonctionne) |
| **Priorité** | P2 |
| **Statut** | Clos mardi 8 h 50 |

**Symptôme.** Alerte de consommation d'ISP2 (80 % du forfait). Reformulé : depuis un moment à déterminer, le trafic Internet du siège sort par ISP2 au lieu d'ISP1.

**Périmètre.** Tout le siège. L'annexe n'est pas concernée (elle sort par son propre lien ISP1).

| Heure | Action | Résultat |
|---|---|---|
| 8 h 35 | PC-COMPTA : `trace 8.8.8.8` | `10.10.10.1`, `10.10.255.1`, puis `192.0.2.1` : sortie par ISP2 |
| 8 h 37 | RTR-SIEGE : `show track 1` | `Reachability is Down`, dernier changement il y a environ 2 jours (dimanche) |
| 8 h 38 | RTR-SIEGE : `show ip sla statistics 1` | Code de retour `Timeout`, aucun succès |
| 8 h 39 | RTR-SIEGE : `show running-config \| section ip sla` | `icmp-echo 9.9.9.99` ; la procédure CHG-2026-015 prévoit `9.9.9.9` |
| 8 h 40 | RTR-SIEGE : `ping 9.9.9.9 source Ethernet0/0` | Réponses : ISP1 fonctionne |

**Cause.** La cible de la sonde a été modifiée (`9.9.9.99`, adresse qui n'existe pas). La sonde échoue, le suivi est tombé, la route par défaut vers ISP1 a été retirée, et la route de secours vers ISP2 a pris le relais depuis dimanche. Modification faite dimanche, non annoncée (voir PRB-2026-001).

**Résolution** (changement urgent, retour à l'état de CHG-2026-015). Une opération IP SLA programmée ne se modifie pas : il faut la supprimer et la recréer. Le suivi `track 1`, qui y fait référence, reste en place.

```
RTR-SIEGE(config)#no ip sla 1
RTR-SIEGE(config)#ip sla 1
RTR-SIEGE(config-ip-sla)# icmp-echo 9.9.9.9 source-interface Ethernet0/0
RTR-SIEGE(config-ip-sla-echo)# frequency 10
RTR-SIEGE(config-ip-sla-echo)#exit
RTR-SIEGE(config)#ip sla schedule 1 life forever start-time now
```

**Vérification.** Une minute plus tard (`delay up 60`) : `show track 1` `Up`, route par défaut via `198.51.100.1`, `trace 8.8.8.8` depuis PC-COMPTA par ISP1.

**Suites.**
- Pendant ces deux jours, une panne d'ISP2 aurait coupé Internet au siège alors qu'ISP1 fonctionnait : le secours était devenu le seul chemin.
- Un changement d'état du suivi doit déclencher une alerte (Syslog `%TRACK-6-STATE`, module M.04).
- Contacter ISP2 pour la facturation : expliquer, demander un geste.
- **Effet sur INC-0415** : le siège sort de nouveau par ISP1 ; refaire les tests de ce ticket.

## INC-2026-0412 : plus aucune adresse distribuée à l'annexe

| | |
|---|---|
| **Ouvert le** | Lundi 9 h 10 par Sophie (annexe) |
| **Impact** | 1 · un utilisateur d'après le ticket ; **2 · tout le site** en réalité (voir Périmètre) |
| **Urgence** | 3 · bloque le travail |
| **Priorité** | P3 à l'ouverture, **réévaluée en P2** |
| **Statut** | Clos mardi 9 h 05 |

**Symptôme.** Le PC neuf du stagiaire n'obtient pas d'adresse ; les autres PC de l'annexe fonctionnent.

**Périmètre.** Les autres PC fonctionnent parce qu'ils ont une adresse depuis la semaine dernière et n'ont pas redémarré. Le serveur DHCP ne peut plus attribuer **aucune** adresse : chaque PC de l'annexe perdra la sienne quand il devra la renouveler, au plus tard à l'expiration de son bail (un jour par défaut sur IOS). L'incident va s'étendre à tout le site.

| Heure | Action | Résultat |
|---|---|---|
| 8 h 55 | PC-ANNEXE : `ip dhcp` | `Can't find dhcp server` |
| 8 h 56 | RTR-ANNEXE : `show ip dhcp pool` | Pool `ANNEXE` : 254 adresses, 0 attribuée, toutes exclues |
| 8 h 57 | RTR-ANNEXE : `show running-config \| include excluded` | `ip dhcp excluded-address 10.20.10.1 10.20.10.254` ; le dossier réseau prévoit `.1` à `.9` |

**Cause.** La plage exclue couvre tout le sous-réseau. Modification non annoncée de dimanche (« fermer le DHCP aux intrus ») : voir PRB-2026-001. Exclure des adresses n'empêche aucun intrus de se connecter ; cela empêche seulement les PC légitimes d'obtenir une adresse.

**Résolution.**

```
RTR-ANNEXE(config)#no ip dhcp excluded-address 10.20.10.1 10.20.10.254
RTR-ANNEXE(config)#ip dhcp excluded-address 10.20.10.1 10.20.10.9
```

**Vérification.** PC-ANNEXE : `ip dhcp`, adresse `10.20.10.10/24`, passerelle `10.20.10.1` ; `ping 10.10.10.1` répond. Sophie confirme.

**Suites.** Rattaché à PRB-2026-001.

## INC-2026-0413 : l'imprimante de l'accueil injoignable depuis tout le siège

| | |
|---|---|
| **Ouvert le** | Lundi 9 h 45 par Julie (accueil) |
| **Impact** | 2 · un service (impression) pour tout le siège |
| **Urgence** | 3 · bloque l'accueil |
| **Priorité** | P2 |
| **Statut** | Clos mardi 9 h 25 |

**Symptôme.** Plus personne n'imprime sur l'imprimante de l'accueil depuis lundi matin ; vendredi soir, tout marchait.

**Périmètre.** PC-ACCUEIL et PC-COMPTA (deux étages différents) : échec. L'imprimante est allumée. Le problème est donc entre le réseau et l'imprimante, pas sur un poste.

| Heure | Action | Résultat |
|---|---|---|
| 9 h 08 | PC-COMPTA, puis PC-ACCUEIL : `ping 10.10.30.50` | Échec dans les deux cas |
| 9 h 10 | SW-COEUR : `ping 10.10.30.50` ; `show ip arp 10.10.30.50` | Échec ; entrée `Incomplete` : la passerelle ne joint pas l'imprimante en couche 2 |
| 9 h 12 | Chemin d'après le dossier réseau : SW-COEUR e0/2 → SW-ETG2 e0/0 … e0/3 → SW-ACCUEIL e0/0 … e0/1 | Suivre le VLAN 30 sur ce chemin |
| 9 h 13 | SW-ETG2 : `show interfaces trunk` | `Et0/0` : VLAN autorisés `1-4094` ; `Et0/3` : VLAN autorisés `10,20,99` : **le VLAN 30 manque** |
| 9 h 14 | SW-ETG2 : `show running-config interface Ethernet0/3` | `switchport trunk allowed vlan 10,20,99`, absent de la configuration de référence |

**Cause.** Le VLAN 30 a été retiré du trunk entre SW-ETG2 et SW-ACCUEIL (« nettoyer les trunks », dimanche). L'imprimante est isolée de sa passerelle.

**Résolution** (retour à l'état approuvé).

```
SW-ETG2(config)#interface Ethernet0/3
SW-ETG2(config-if)#switchport trunk allowed vlan all
```

Limiter les VLAN d'un trunk est une bonne pratique, mais c'est un changement à préparer (liste complète, tous les trunks, fenêtre) : on ne le fait pas en urgence dans un ticket.

**Vérification.** SW-COEUR : ARP résolu ; PC-COMPTA et PC-ACCUEIL : `ping 10.10.30.50` répond. Julie confirme une impression. **Test complémentaire depuis l'annexe : toujours en échec** → INC-0416 n'est pas résolu par ce ticket.

**Suites.** Rattaché à PRB-2026-001. Proposer une demande de changement « restreindre les VLAN des trunks ».

## INC-2026-0416 : l'annexe ne peut pas imprimer à l'accueil du siège

| | |
|---|---|
| **Ouvert le** | Mardi 8 h 20 par Sophie (annexe) |
| **Impact** | 2 · un service pour un site |
| **Urgence** | 2 · gêne (contournement : envoyer les documents par courriel à l'accueil) |
| **Priorité** | P3 |
| **Statut** | Clos mardi 9 h 40 |

**Symptôme.** Les impressions envoyées depuis l'annexe vers l'imprimante de l'accueil n'arrivent pas.

**Périmètre.** Après la correction d'INC-0413 : le siège imprime, l'annexe non. Le chemin commun (trunk, imprimante) est donc sain ; la différence est dans ce qui distingue l'annexe du siège : son adresse source (`10.20.x.x`) et son chemin (tunnel).

| Heure | Action | Résultat |
|---|---|---|
| 9 h 27 | PC-ANNEXE : `ping 10.10.10.1`, `ping 10.10.30.1`, `ping 10.10.30.50` | Oui, oui, **non** : la passerelle du VLAN 30 répond, l'imprimante derrière elle non |
| 9 h 29 | IMPRIMANTE : `ping 10.20.10.10` | Échec ; `ping 10.10.10.10` (PC-COMPTA) : réponse |
| 9 h 30 | SW-COEUR : `show ip interface vlan 30 \| include access list` | `Outgoing access list is ACL-IMPRIMANTES` |
| 9 h 31 | SW-COEUR : `show ip access-lists ACL-IMPRIMANTES` | Une seule ligne, `permit 10.10.0.0 0.0.255.255` : tout le reste est refusé par le `deny` implicite |

**Cause.** Une ACL ajoutée dimanche (« protéger les imprimantes ») sur la sortie de l'interface VLAN 30 n'autorise que le siège. La passerelle elle-même répond (une ACL de sortie ne filtre pas le trafic destiné au switch), d'où un symptôme trompeur.

**Résolution** (retour à l'état approuvé).

```
SW-COEUR(config)#interface Vlan30
SW-COEUR(config-if)#no ip access-group ACL-IMPRIMANTES out
SW-COEUR(config-if)#exit
SW-COEUR(config)#no ip access-list standard ACL-IMPRIMANTES
```

Autre choix défendable : ajouter `permit 10.20.0.0 0.0.255.255` à l'ACL, ce qui rétablit le service en gardant l'intention. Mais l'ACL n'a jamais été validée, et personne ne sait ce qu'elle était censée protéger : on revient à l'état approuvé, et le besoin passe par une demande de changement.

**Vérification.** PC-ANNEXE : `ping 10.10.30.50` répond ; Sophie confirme.

**Suites.** Rattaché à PRB-2026-001. Si le cabinet veut filtrer l'accès aux imprimantes, le faire proprement : une ACL étendue qui autorise les postes (siège et annexe) sur les seuls ports d'impression, et l'administration depuis le VLAN 99.

## INC-2026-0415 : le portail de l'éditeur (`1.1.1.1`) injoignable

| | |
|---|---|
| **Ouvert le** | Mardi 8 h 05 par Sophie (annexe) |
| **Impact** | 2 · annexe d'après le ticket ; **3 · tout le cabinet** après la correction d'INC-0414 |
| **Urgence** | 2 · gêne (le logiciel comptable fonctionne, seul le portail en ligne manque) |
| **Priorité** | P3, puis P2 |
| **Statut** | En attente de l'opérateur ISP1 (9 h 55), clos 11 h 10 |

**Symptôme.** Le portail `1.1.1.1` ne répond plus depuis l'annexe ; « au siège ça marche ».

**Périmètre.** Au moment du ticket, le siège sort par ISP2 (INC-0414) et l'annexe par ISP1 : la comparaison « siège contre annexe » est en réalité une comparaison « ISP2 contre ISP1 ». Après la correction d'INC-0414 (8 h 50), le siège ne joint plus `1.1.1.1` non plus. Les autres destinations (`8.8.8.8`) fonctionnent par ISP1 depuis les deux sites.

| Heure | Action | Résultat |
|---|---|---|
| 9 h 45 | PC-COMPTA puis PC-ANNEXE : `ping 1.1.1.1` ; `ping 8.8.8.8` | `1.1.1.1` : échec des deux sites ; `8.8.8.8` : réponse |
| 9 h 47 | RTR-SIEGE : `traceroute 1.1.1.1 source Ethernet0/0` | `1 198.51.100.1 !H !H !H` : le premier routeur de l'opérateur répond « destination injoignable » |
| 9 h 48 | RTR-ANNEXE : `traceroute 1.1.1.1 source Ethernet0/0` | Même réponse de `198.51.100.5` (même opérateur, autre lien) |
| 9 h 50 | Vérifications chez nous : routes par défaut, NAT (`show ip nat translations` : traductions créées), autres destinations | Rien d'anormal |

**Cause.** ISP1 n'a plus de route vers `1.1.1.0/24` (réseau joint par son interconnexion avec ISP2). Hors de notre périmètre.

**Escalade** : ticket ouvert chez ISP1 à 9 h 55 (texte ci-dessous).

**Contournement possible** (non appliqué ici, l'opérateur ayant répondu vite) : faire passer `1.1.1.0/24` par ISP2 au siège, et y envoyer l'annexe par le tunnel. Côté siège, `ip route 1.1.1.0 255.255.255.0 192.0.2.1` ; côté annexe, `ip route 1.1.1.0 255.255.255.0 Tunnel0`. Cela fonctionne parce que l'ACL de NAT du siège autorise encore `10.20.0.0/16` : la ligne « morte » relevée au module M.01 sert ici de secours. À retirer dès la correction de l'opérateur.

**Résolution.** Réponse d'ISP1 à 10 h 55 : « route d'interconnexion supprimée par erreur lors d'une maintenance dans la nuit de dimanche à lundi, rétablie ». (Rôle de l'opérateur : sur ISP1, `ip route 1.1.1.0 255.255.255.0 100.64.0.2 name PEERING`.)

**Vérification.** `ping 1.1.1.1` depuis PC-COMPTA et PC-ANNEXE : réponse. Message à Sophie.

**Suites.** Demander à ISP1 un rapport d'incident (heure de début exacte, cause, mesures) ; noter l'incident dans le suivi des opérateurs.

### Le ticket d'escalade envoyé à ISP1

> **Objet : Contrat FIBRE-PRO 12345 · destination 1.1.1.0/24 injoignable depuis vos deux accès**
>
> Bonjour,
>
> Depuis lundi (première plainte à 9 h 10, heure de début exacte inconnue), le réseau `1.1.1.0/24` est injoignable depuis nos deux accès chez vous : siège (`198.51.100.2`, passerelle `198.51.100.1`) et annexe (`198.51.100.6`, passerelle `198.51.100.5`). Les autres destinations Internet fonctionnent normalement par ces mêmes accès.
>
> Votre routeur répond « hôte injoignable » dès le premier saut :
>
> ```
> RTR-SIEGE#traceroute 1.1.1.1 source Ethernet0/0
>   1 198.51.100.1 !H  !H  !H
> ```
>
> Même résultat depuis l'annexe, par l'autre lien. Le même réseau est joignable par notre second opérateur. Nous pensons à une route manquante chez vous vers ce préfixe.
>
> Impact : le portail de notre éditeur de logiciel comptable est inaccessible pour tout le cabinet.
>
> Contact : ingénieur réseau du cabinet Durand, joignable de 8 h à 19 h. Nous pouvons refaire des tests à votre demande.

Ce qui le rend efficace : la référence du contrat et des deux accès, l'heure, le symptôme **précis** (un préfixe, pas « Internet »), ce qui fonctionne, la preuve (une sortie de commande), le test depuis deux accès (ce n'est pas notre lien), l'impact, un contact. Ce qu'il ne contient pas : nos configurations, nos adresses internes, des mots de passe, des reproches.

## PRB-2026-001 : modifications non annoncées du dimanche

| | |
|---|---|
| **Ouvert le** | Mardi 10 h 00 |
| **Incidents rattachés** | INC-0412, INC-0413, INC-0414, INC-0416 ; un changement latent sans incident (voir ci-dessous) |
| **Statut** | Actions en cours |

**Constat.** Quatre incidents sur cinq viennent de modifications faites dimanche par une personne bien intentionnée, qui suivait un tutoriel, avec le compte d'administration partagé.

**Cause racine.** Pas « Kevin », mais ce qui a rendu ses modifications possibles et invisibles :

1. **Accès** : un seul compte, un mot de passe faible, identique partout et connu de personnes extérieures à l'équipe.
2. **Traçabilité** : aucune journalisation des commandes, pas de Syslog, pas d'heure fiable ; impossible de savoir qui a fait quoi, et quand.
3. **Détection** : aucune comparaison régulière avec la configuration de référence ; les écarts ne se voient qu'à travers les pannes.
4. **Règle** : aucune règle écrite disant que toute modification passe par une demande de changement.

**Changement latent trouvé par la comparaison avec la référence** (tâche 8) : `no spanning-tree vlan 10` sur SW-ETG1. Aucun ticket encore, mais SW-ETG1 ne détecte plus les boucles dans le VLAN 10 : le jour où quelqu'un relie deux prises de l'étage 1 (ou y branche un petit switch de bureau), la tempête de diffusion fait tomber tout le VLAN 10 du siège. Décision : rétablir (`spanning-tree vlan 10`) à 12 h 30, en prévenant l'étage, car la réactivation fait passer les ports du VLAN 10 de SW-ETG1 par les états d'écoute et d'apprentissage (30 secondes en PVST+, beaucoup moins en Rapid PVST+ : vérifier le mode avec `show spanning-tree summary`), et peut provoquer une réélection de la racine du VLAN 10, donc une courte interruption pour tout ce VLAN.

**Actions.**

| Action | Responsable | Échéance |
|---|---|---|
| Changer le mot de passe d'administration sur tous les équipements | Ingénieur réseau | Aujourd'hui |
| Rétablir le spanning-tree du VLAN 10 sur SW-ETG1 | Ingénieur réseau | Aujourd'hui, 12 h 30 |
| Comptes nominatifs, SSH, AAA, journalisation des commandes, Syslog, NTP | Ingénieur réseau | Module M.04 |
| Sauvegarde quotidienne et comparaison automatique avec la référence | Ingénieur réseau | Module M.04 |
| Note de M. Durand : toute modification du réseau passe par l'ingénieur réseau et une demande de changement | M. Durand | Cette semaine |
| Proposer à Kevin de participer à un changement encadré (il a de l'intérêt, autant le canaliser) | Ingénieur réseau | À sa prochaine visite |
