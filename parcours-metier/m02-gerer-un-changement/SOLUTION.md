# Solution du module M.02 · Gérer un changement

Les deux livrables principaux sont les demandes de changement remplies, procédure comprise :

- [CHG-2026-014 : remplacer le routage statique interne par OSPF](chg-2026-014-ospf.md)
- [CHG-2026-015 : raccorder le second opérateur avec bascule automatique](chg-2026-015-isp2.md)

Configurations finales : [`configs/solution/`](configs/solution/).

## Partie 1 : préparer

### Tâche 1

**Deux demandes de changement, une seule soirée, OSPF d'abord.**

- **Deux demandes**, parce que ce sont deux changements indépendants : chacun a ses risques, ses critères de réussite et surtout son propre retour arrière. Une demande unique obligerait à tout défaire si la seconde moitié échoue, y compris ce qui marchait.
- **La même soirée**, parce que c'est la seule fenêtre accordée et que le technicien d'ISP2 a livré le lien. Dans l'idéal, un changement par fenêtre : quand deux changements se suivent et qu'un problème apparaît le lundi, on ne sait pas lequel l'a causé. On compense par une vérification complète (et une photo) entre les deux.
- **OSPF d'abord** : c'est un changement interne, qui ne dépend de personne et qu'on peut défaire en cinq minutes. Le test de bascule de la seconde demande valide alors les deux ensemble (la route par défaut doit être annoncée par OSPF au cœur). Dans l'ordre inverse, il faudrait refaire le test de bascule après le passage à OSPF.
- **Si OSPF échoue** : retour arrière, puis décision à 21 h. Le réseau est revenu dans un état connu, la seconde demande ne dépend pas techniquement d'OSPF : on peut la faire si le temps restant couvre la procédure **et** son retour arrière. Sinon, on la reporte.

### Tâches 2 à 4

Voir les deux demandes remplies. Ce qui fait leur qualité :

- **Pourquoi et Quoi** sans jargon : une panne vécue (mars), un risque que M. Durand comprend (« un oubli coupe un service sans prévenir »).
- **Le point d'arrêt** du passage à OSPF (après l'étape 2.3) : jusque-là, OSPF tourne mais ne change rien au trafic, puisque les routes statiques (distance 1) l'emportent sur les routes OSPF (distance 110). Le retour arrière est alors trivial. Après, chaque route statique retirée change le chemin réel.
- **La session d'administration** : retirer la route de RTR-ANNEXE vers le siège (étape 2.7) depuis une session Telnet ouverte depuis le siège, c'est scier la branche sur laquelle on est assis si la route OSPF n'est pas là. On le fait depuis la console.
- **La sonde qui ne peut pas mentir** : la route hôte `9.9.9.9/32` vers ISP1. Sans elle, quand ISP1 tombe, la route par défaut passe par ISP2, la sonde aussi, la cible répond par ce chemin, le suivi remonte, la route ISP1 revient… et ainsi de suite. `source-interface Ethernet0/0` ne suffit pas : elle fixe l'adresse source, pas l'interface de sortie.
- **Le NAT par interface de sortie** : avec l'ancienne règle, tout est traduit vers `198.51.100.2`, y compris ce qui sort par ISP2, qui le jette (adresse qui n'est pas à son client) ou dont la réponse revient par ISP1, en panne.
- **La limite de l'annexe** dite **avant** : le tunnel part de l'adresse ISP1 du siège ; pendant une panne d'ISP1, l'annexe garde Internet mais perd le siège. Ce n'est pas à l'ingénieur de décider seul que c'est acceptable : c'est un risque métier, que M. Durand accepte (ou pas) en connaissance de cause. Découvert le jour d'une panne, le même fait devient « le réseau ne marche pas ».

### Tâche 5

> **Objet : maintenance du réseau jeudi soir, de 20 h à 22 h**
>
> Bonjour à tous,
>
> Jeudi soir, entre 20 h et 22 h, nous raccordons un second accès Internet de secours. Internet et l'accès à l'annexe pourront être coupés quelques minutes pendant ce créneau.
>
> Merci d'enregistrer vos documents et de fermer vos applications avant de partir. Rien à faire le lendemain : tout fonctionnera comme d'habitude.

Autres personnes à prévenir : M. Durand (début, fin, et tout retour arrière, par SMS) ; ISP1 et ISP2, par ticket, deux jours avant (test de bascule : sans cela, ISP1 peut ouvrir un incident en voyant le lien tomber, ou ISP2 s'étonner du trafic) ; les utilisateurs qui travaillent tard en période fiscale, de vive voix.

## Partie 2 : s'outiller et répéter

### Tâche 6

```
(venv) admin@admin:~/outils$ python3 photo.py prendre essai-1
(venv) admin@admin:~/outils$ python3 photo.py prendre essai-2
(venv) admin@admin:~/outils$ python3 photo.py comparer essai-1 essai-2

0 sortie(s) differente(s) entre essai-1 et essai-2.
```

Sans changement, la comparaison doit être **vide**. Si elle ne l'est pas, c'est qu'une valeur varie toute seule (durée depuis laquelle une route existe, minuteur d'un voisin, compteur) : il faut l'ajouter aux masques de `MASQUES`, sinon les vraies différences se perdront dans le bruit le soir du changement. C'est le même principe que les tests automatiques en développement : un test qui échoue « parfois » n'est plus regardé.

### Tâche 7

```
RTR-ANNEXE#copy running-config unix:repetition.cfg
RTR-ANNEXE#configure terminal
RTR-ANNEXE(config)#router ospf 1
...
RTR-ANNEXE(config-if)#end
RTR-ANNEXE#configure replace unix:repetition.cfg list
!Pass 1
!List of Rollback Commands:
no router ospf 1
interface Tunnel0
 no ip ospf network point-to-point
 no ip ospf 1 area 0
interface Ethernet0/1
 no ip ospf 1 area 0
end
Total number of passes: 1
Rollback Done
```

`configure replace` compare la configuration en cours au fichier et n'applique que la différence, dans un ordre correct ; `list` affiche les commandes appliquées : c'est la trace du retour arrière, à coller dans le compte rendu. C'est plus sûr que de taper des `no` à la main :

- on n'oublie aucune ligne et on ne se trompe pas de syntaxe, sous stress, à 21 h 30 ;
- le résultat est exactement l'état d'avant, vérifiable : `show archive config differences unix:repetition.cfg system:running-config` ne doit plus rien montrer.

Deux précautions : le fichier doit être pris **juste avant** le changement (sinon on efface aussi ce que d'autres ont fait entre-temps), et certaines commandes demandent une confirmation (suppression de traductions NAT, par exemple) : `force` évite que le retour arrière s'arrête sur une question.

La répétition dure moins d'une minute, et elle a souvent un effet utile : on s'aperçoit que le bloc de RTR-ANNEXE seul ne change rien au trafic (pas encore de voisin), ce qui confirme qu'on peut l'appliquer sans risque avant le point d'arrêt.

## Partie 3 : la fenêtre de maintenance

### Tâche 8 : OSPF

Après les blocs A, B et C (étapes 2.1 à 2.3), sur RTR-SIEGE :

```
RTR-SIEGE#show ip ospf neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
10.20.10.1        0   FULL/  -        00:00:36    10.10.254.2     Tunnel0
10.10.255.2       0   FULL/  -        00:00:38    10.10.255.2     Ethernet0/1
RTR-SIEGE#show ip route 10.10.10.0
Routing entry for 10.10.0.0/16
  Known via "static", distance 1, metric 0       <- le trafic n'a pas changé : point d'arrêt
```

Puis, route par route (étapes 2.4 à 2.7) :

```
SW-COEUR#show ip route 0.0.0.0
Routing entry for 0.0.0.0/0, supernet
  Known via "ospf 1", distance 110, metric 1, candidate default path
  Tag 1, type extern 2, forward metric 10
  ...
RTR-SIEGE#show ip route ospf
O        10.10.10.0/24 [110/11] via 10.10.255.2, ..., Ethernet0/1
O        10.10.20.0/24 [110/11] via 10.10.255.2, ..., Ethernet0/1
O        10.10.30.0/24 [110/11] via 10.10.255.2, ..., Ethernet0/1
O        10.10.99.0/24 [110/11] via 10.10.255.2, ..., Ethernet0/1
O        10.20.10.0/24 [110/1001] via 10.10.254.2, ..., Tunnel0
```

Les métriques exactes dépendent des bandes passantes par défaut des interfaces IOL. Celle du tunnel est très élevée (une interface `Tunnel` annonce par défaut une bande passante faible) : sans importance avec un seul chemin, mais à régler (`bandwidth` ou `ip ospf cost`) le jour où un second tunnel arrive.

### Tâche 9 : ISP2

Les points à vérifier en cours de route :

```
RTR-SIEGE#show ip sla statistics 1
IPSLAs Latest Operation Statistics
IPSLA operation id: 1
        Latest RTT: 1 milliseconds
Latest operation return code: OK
Number of successes: 6
Number of failures: 0
RTR-SIEGE#show track 1
Track 1
  IP SLA 1 reachability
  Reachability is Up
  Delay up 60 secs, down 30 secs
RTR-SIEGE#show running-config | include ip route 0.0.0.0
ip route 0.0.0.0 0.0.0.0 198.51.100.1 track 1 name INTERNET-ISP1
ip route 0.0.0.0 0.0.0.0 192.0.2.1 250 name INTERNET-ISP2-SECOURS
```

À l'étape 2.5, IOS remplace la route existante (même préfixe, même passerelle) par la version suivie : on le **vérifie** au lieu de le supposer, d'où la vérification « exactement deux lignes ».

À l'étape 2.7, la suppression de l'ancienne règle de NAT coupe les connexions en cours : c'est l'interruption annoncée. Les nouvelles connexions sont traduites par la règle `RM-NAT-ISP1`.

### Tâche 10 : le test de bascule

Sur ISP1, `shutdown` de `Ethernet0/0`. Sur IOL, l'interface d'en face (RTR-SIEGE `e0/0`) reste `up` : c'est exactement le cas qu'on veut tester, une panne chez l'opérateur sans perte du lien physique, que seule la sonde peut détecter.

```
RTR-SIEGE#
%TRACK-6-STATE: 1 ip sla 1 reachability Up -> Down
RTR-SIEGE#show ip route 0.0.0.0
  Known via "static", distance 250, metric 0, candidate default path
  * 192.0.2.1
RTR-SIEGE#show ip nat translations
Pro  Inside global      Inside local       Outside local      Outside global
icmp 192.0.2.2:...      10.10.10.10:...    8.8.8.8:...        8.8.8.8:...
```

Vu de PC-COMPTA, le ping s'interrompt 30 à 45 secondes : jusqu'à 10 secondes pour que la sonde échoue (fréquence), plus les 30 secondes de `delay down`. C'est le prix de la stabilité ; on pourrait descendre à une dizaine de secondes, au risque de basculer sur une micro-coupure.

Pendant ce temps, l'annexe garde Internet (elle sort par son propre lien) mais ne joint plus le siège : la limite annoncée. Au `no shutdown`, le suivi remonte après les 60 secondes de `delay up`, la route ISP1 revient, et le tunnel se rétablit.

## Partie 4 : clore

### Tâche 11

La comparaison `avant-CHG-2026-014` / `apres-CHG-2026-015` ne doit montrer que :

- RTR-SIEGE : `Ethernet0/3` avec son adresse ; routes statiques internes remplacées par des routes OSPF ; nouvelles routes statiques (sonde, défaut suivie, secours) ; règles de NAT ; voisins OSPF ; suivi et sonde dans `show track brief` et `show ip sla summary` ;
- SW-COEUR : route par défaut OSPF au lieu de statique ; voisin OSPF ;
- RTR-ANNEXE : routes du siège apprises par OSPF ; voisin OSPF ;
- SW-ETG1, SW-ETG2, SW-ACCUEIL : rien.

Toute autre différence doit être expliquée avant de déclarer le changement réussi : c'est soit une modification oubliée dans la procédure, soit un effet de bord qu'il faut comprendre, soit quelqu'un d'autre qui a touché au réseau.

### Tâche 12

À mettre à jour : le dossier réseau (sections 1, 2, 6 et 7, schéma logique avec ISP2 et OSPF), NetBox (interface `e0/3`, préfixe et adresse ISP2), la liste des risques (risques 1 et 2 clos, nouveau risque : l'annexe et la panne d'ISP1).

Compte rendu :

> **Maintenance du jeudi : réussie, avec une réserve connue.**
>
> 1. Le routage interne est passé en OSPF sans coupure (CHG-2026-014).
> 2. Le second opérateur est raccordé (CHG-2026-015). Test réel : coupure d'ISP1, Internet revenu par ISP2 en 40 secondes, retour automatique sur ISP1.
> 3. Réserve, comme prévu : pendant une panne d'ISP1, l'annexe garde Internet mais pas l'accès au siège. Je propose un second tunnel par ISP2 (demande à venir).
> 4. Documentation à jour. Fin de la maintenance à 21 h 35.

## Questions d'entretien : éléments de réponse

1. Une procédure pas à pas : prérequis, vérifications préalables (go / no go), étapes avec les commandes exactes **et** la vérification de chacune, vérifications finales, retour arrière avec ses commandes, son déclencheur et son heure limite, clôture (sauvegarde, documentation, compte rendu). Elle doit pouvoir être exécutée par un collègue.
2. Activer OSPF partout (les routes statiques, distance 1, gardent la main), vérifier voisins et base, puis retirer les routes statiques une par une en vérifiant à chaque fois ; garder un accès hors bande pour les équipements dont on peut perdre l'accès.
3. Des critères écrits à l'avance : un test qui échoue sans cause trouvée dans un délai donné, ou l'heure limite qui garantit qu'il reste le temps de revenir en arrière. L'exécutant décide sur ces critères, sans débat ; on analyse après, à froid.
4. Standard : à faible risque, répétitif, pré-approuvé (ajouter un VLAN d'accès, par exemple). Normal : évalué et approuvé avant exécution. Urgent : à faire tout de suite pour rétablir ou protéger le service, approuvé dans l'urgence et documenté après (vocabulaire ITIL 4, pratique « *change enablement* »).
5. Sonde IP SLA vers une cible chez l'opérateur principal, route par défaut suivie, route de secours de distance plus élevée, NAT par route-map selon l'interface de sortie. Pièges : la sonde qui part par le secours (route hôte), le NAT vers une seule adresse, les délais trop courts, les sessions en cours qui gardent leur traduction, et tout ce qui dépend de l'adresse de l'opérateur principal (ici, le VPN).
6. Une histoire vraie, racontée avec la méthode STAR (module M.05), et qui se termine par un changement de pratique concret : répétition systématique, photo avant / après, heure limite respectée.
