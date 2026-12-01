# Module M.03 · Méthodologie de dépannage et gestion des tickets

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 3 h |
| **Blueprint** | Métier ; ENCOR 3.1.a (trunks), 4.1 (outils de diagnostic) ; ENARSI 3.2 (ACL), 4.4 (DHCP) |
| **Prérequis** | Modules M.01 et M.02 (le réseau Durand, OSPF et les deux opérateurs) ; labs 1.22 et 1.23 (dépannage) utiles |
| **Technologies** | Méthodes de dépannage (descendante, ascendante, par moitiés, suivre le chemin, comparer, chercher ce qui a changé), tri et priorité des tickets, rédaction d'un ticket, escalade vers un opérateur, gestion des problèmes, comparaison avec une configuration de référence |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Méthodes de dépannage (descendante, ascendante, par moitiés, suivre le chemin, comparer, chercher ce qui a changé) · tri et priorité des tickets · rédaction d'un ticket · escalade vers un opérateur · gestion des problèmes · comparaison avec une configuration de référence
> - **Points du blueprint** : Métier ; ENCOR 3.1.a (trunks), 4.1 (outils de diagnostic) ; ENARSI 3.2 (ACL), 4.4 (DHCP)
> - **Avant de commencer** : Modules M.01 et M.02 (le réseau Durand, OSPF et les deux opérateurs) ; labs 1.22 et 1.23 (dépannage) utiles
> - **Au programme** : 9 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 40 min · P2 ≈ 1 h 20 · P3 ≈ 1 h 00 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Méthode de dépannage](../../docs/fiches/depannage.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Mardi, 8 h 30, trois semaines après la maintenance du module M.02. Tu rentres d'un congé de quatre jours, et la file des tickets du cabinet Durand s'est remplie. Personne n'a rien regardé : M. Durand attendait ton retour.

Le réseau est celui que tu as laissé à la fin de M.02 : OSPF, deux opérateurs avec bascule automatique, documentation à jour. Tu as aussi, sur ADMIN, les sauvegardes de configuration faites à la clôture de M.02 (dossier [`reference/`](configs/initial/ADMIN/reference/)).

## Objectifs

- Trier une file de tickets : impact, urgence, priorité, ordre de traitement.
- Choisir et appliquer une méthode de dépannage adaptée à chaque symptôme.
- Délimiter le vrai périmètre d'un incident, qui n'est pas toujours celui que décrit l'utilisateur.
- Rédiger un ticket qu'un collègue peut reprendre, et un ticket d'escalade qu'un opérateur ne peut pas ignorer.
- Distinguer incident et problème, et traiter la cause des causes.

## Topologie

![Topologie du module M.03](topology.svg)

<!-- labgen:resources:start -->
**13 nœuds** : 2 × Routeur opérateur (IOL-XE), 2 × Routeur IOL-XE 17.15, 4 × PC virtuel (VPCS), 1 × Switch L3 IOL-L2-XE 17.15, 3 × Switch IOL-L2-XE 17.15, 1 × Ubuntu Server 24.04  
**RAM estimée** : ~5.9 Go · Fichier EVE : [`eve/Lab-M-03-M03-Depannage.zip`](eve/Lab-M-03-M03-Depannage.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Mise en place

1. Importe [`eve/Lab-M-03-M03-Depannage.zip`](eve/Lab-M-03-M03-Depannage.zip) et démarre tous les nœuds.
2. Sur ADMIN, lance le script de préparation des modules M.02 à M.04 ([`preparation-admin.sh`](../m02-gerer-un-changement/configs/initial/ADMIN/preparation-admin.sh)), puis copie le dossier [`configs/initial/ADMIN/reference/`](configs/initial/ADMIN/reference/) dans ton répertoire personnel.
3. Sur PC-COMPTA, PC-ACCUEIL et PC-ANNEXE : `ip dhcp`, puis `show ip`. Note ce que tu vois sans chercher à corriger.

## Règles du module

- **La sauvegarde de référence ne sert qu'à la partie 3.** Traiter les tickets en commençant par comparer les configurations, c'est efficace, mais c'est s'entraîner pour un monde où cette sauvegarde existe toujours. Ici, on s'entraîne pour le jour où elle n'existe pas.
- Les routeurs des opérateurs ne t'appartiennent pas : tu n'y fais rien, sauf quand un ticket d'escalade a reçu sa réponse (tu joues alors l'opérateur qui corrige, et seulement cela).
- Chaque ticket se remplit avec le gabarit [`ticket-incident.md`](../modeles/ticket-incident.md), au fil de l'eau, pas à la fin.
- Chaque correction est un changement : note-la dans le ticket (type « urgent » au sens du module M.02), avec la commande et la vérification.

## La file des tickets

> **INC-2026-0412** · ouvert lundi 9 h 10 par Sophie, responsable de l'annexe
> « Notre stagiaire est arrivé ce matin, son PC n'a pas de réseau. Les autres PC de l'annexe marchent. On a essayé un autre câble. »

> **INC-2026-0413** · ouvert lundi 9 h 45 par Julie, accueil (siège)
> « Plus personne ne peut imprimer sur l'imprimante de l'accueil depuis ce matin. Elle est allumée, l'écran ne signale rien. Vendredi soir ça marchait. »

> **INC-2026-0414** · ouvert lundi 14 h 20 par M. Durand
> « J'ai reçu un SMS d'ISP2 : 80 % du forfait de données du mois consommé. Il ne devait servir qu'en secours ! Internet marche pourtant très bien. C'est quoi ce bazar ? »

> **INC-2026-0415** · ouvert mardi 8 h 05 par Sophie, annexe
> « Depuis hier, le portail de notre éditeur de logiciel comptable (`1.1.1.1`) ne répond plus depuis l'annexe. J'ai demandé à Julie, au siège ça marche. »

> **INC-2026-0416** · ouvert mardi 8 h 20 par Sophie, annexe
> « On n'arrive plus à envoyer nos impressions sur l'imprimante de l'accueil du siège (on y dépose les dossiers que les clients viennent chercher). »

<details>
<summary>Ce que tu apprends si tu poses des questions (à ouvrir seulement quand tu les as posées)</summary>

- **À Sophie (INC-0412)** : les autres PC de l'annexe sont allumés en permanence, personne ne les a redémarrés depuis la semaine dernière. Le PC du stagiaire est neuf.
- **À Julie (INC-0413)** : « Quelque chose a changé ? Non… Ah si, Kevin, le neveu de M. Durand, est passé dimanche. Il fait un BTS informatique, il voulait "sécuriser le réseau" avec un tutoriel. Il a le mot de passe, c'est le même partout. »
- **À M. Durand (INC-0414)** : le forfait d'ISP2 est facturé au volume au-delà de 50 Go ; l'alerte est arrivée lundi matin, la précédente facture était quasi nulle.
- **À Kevin** (si tu penses à l'appeler) : « J'ai juste fait ce que disait le tuto : nettoyer les trunks, protéger les imprimantes, "fermer" le DHCP de l'annexe pour que les intrus n'aient pas d'adresse (les PC déjà là gardent la leur, c'est malin, non ?), et j'ai regardé la sonde de la box… enfin du routeur, il a fallu la recréer, mais je l'ai remise pareil. Ah, et un truc sur le spanning-tree pour que ça aille plus vite. »

</details>

## Tâches

### Partie 1 : trier

**Tâche 1.** Avant de te connecter à quoi que ce soit : pour chaque ticket, évalue l'impact et l'urgence, déduis la priorité avec la matrice du gabarit, et fixe l'ordre de traitement. Lesquels pourraient avoir une cause commune ? Lequel risque de s'aggraver tout seul si on le laisse ?

**Tâche 2.** Pour chaque ticket, quelle méthode de dépannage choisis-tu pour commencer (descendante, ascendante, par moitiés, suivre le chemin, comparer ce qui marche et ce qui ne marche pas, chercher ce qui a changé), et pourquoi ?

### Partie 2 : résoudre

**Tâche 3.** Traite les tickets dans l'ordre que tu as fixé. Pour chacun, remplis le gabarit : symptôme reformulé, **périmètre réel** (qui est touché, qui ne l'est pas), journal horodaté des tests, cause démontrée, correction, vérification, suites.

**Tâche 4.** L'un des tickets ne se règle pas chez toi. Prouve-le, puis rédige le ticket d'escalade à l'opérateur concerné : ce qu'il doit contenir pour être traité vite, et ce qu'il ne doit surtout pas contenir. Quand l'opérateur t'a répondu (fin de la tâche), joue son rôle et applique sa correction.

**Tâche 5.** Deux tickets ont interagi : la résolution de l'un a changé le périmètre de l'autre. Lesquels, et comment l'as-tu vu ? Qu'est-ce que cela impose avant de clore un ticket ?

**Tâche 6.** Rédige le message de clôture à Sophie pour ses deux tickets (INC-0415 et INC-0416) : trois phrases, sans jargon, et sans accuser personne.

### Partie 3 : traiter la cause des causes

**Tâche 7.** Plusieurs incidents ont la même origine. Ouvre un **problème** (au sens ITIL) : quels incidents y rattaches-tu, quelle est la cause racine (pas « Kevin » : ce qui a permis à Kevin de faire ce qu'il a fait sans que personne le sache), quelles actions proposes-tu, à quelle échéance ?

**Tâche 8.** Compare maintenant la configuration de chaque équipement à la sauvegarde de référence : à la main avec `show running-config | section …`, ou avec le script [`ecarts.py`](configs/solution/ADMIN/outils/ecarts.py) (à copier sur ADMIN avec [`equipements.yaml`](configs/solution/ADMIN/outils/equipements.yaml), à côté du dossier `reference/`). Reste-t-il une modification non annoncée, qui n'a encore causé aucun ticket ? Quel risque fait-elle courir, et que décides-tu ?

**Tâche 9.** En deux ou trois phrases : qu'est-ce qui, dans le module M.04, empêchera que cela se reproduise, ou au moins permettra de le voir le jour même ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Méthode de dépannage** ([fiche](../../docs/fiches/depannage.md))
>   - Changer deux choses à la fois : si ça remarche, tu ne sais pas pourquoi ; si ça casse davantage, tu ne sais pas quoi défaire. Une action, une vérification, une note.
>   - Partir de l'hypothèse avant des faits : le ticket dit « le VPN est tombé », la panne est un câble ; commence par `show ip interface brief`, `show cdp neighbors`, `show logging` **avant** toute commande spécifique.
>   - Oublier le chemin de retour : un ping qui échoue se dépanne depuis les **deux** bouts (`traceroute` dans chaque sens) ; la moitié des « routes manquantes » manquent côté destination.
>   - Un `debug` sans `debug condition` ni ACL sur un routeur chargé peut le faire tomber : `terminal monitor`, `logging buffered debugging`, et `undebug all` prêt dans le presse-papiers.
>   - Croire la configuration plutôt que l'état : `show running-config` dit ce qu'on a voulu, `show … neighbor`, `show ip route`, `show interfaces` disent ce qui est. Dépanne l'état.
>   - Ne pas revenir en arrière après une tentative infructueuse : chaque modification de test doit être annulée si elle n'a rien changé, sinon la « solution » finale en contient trois inutiles (et une future panne).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Vérification | Résultat attendu |
|---|---|
| PC-ANNEXE, `ip dhcp` | Une adresse dans `10.20.10.0/24` |
| PC-COMPTA et PC-ANNEXE, `ping 10.10.30.50` | Réponses |
| RTR-SIEGE, `show track 1` et `trace 8.8.8.8` depuis un PC du siège | Suivi `Up`, sortie par `198.51.100.1` |
| PC-ANNEXE et PC-COMPTA, `ping 1.1.1.1` | Réponses (après la correction de l'opérateur) |
| `ecarts.py` | `0 ecart(s) au total.` |
| Tickets | Cinq tickets remplis, un ticket d'escalade, un problème ouvert avec ses actions |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] PC-ANNEXE, `ip dhcp` → Une adresse dans `10.20.10.0/24`
> - [ ] PC-COMPTA et PC-ANNEXE, `ping 10.10.30.50` → Réponses
> - [ ] RTR-SIEGE, `show track 1` et `trace 8.8.8.8` depuis un PC du siège → Suivi `Up`, sortie par `198.51.100.1`
> - [ ] PC-ANNEXE et PC-COMPTA, `ping 1.1.1.1` → Réponses (après la correction de l'opérateur)
> - [ ] `ecarts.py` → `0 ecart(s) au total.`
> - [ ] Tickets → Cinq tickets remplis, un ticket d'escalade, un problème ouvert avec ses actions
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Méthodes de dépannage (descendante, ascendante, par moitiés, suivre le chemin, comparer, chercher ce qui a changé) · tri et priorité des tickets · rédaction d'un ticket · escalade vers un opérateur · gestion des problèmes · comparaison avec une configuration de référence.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>INC-0412 : un seul PC, vraiment ?</summary>

Un PC qui marche depuis une semaine sans redémarrer n'a pas redemandé d'adresse : il garde celle qu'il a. Que se passera-t-il quand il devra la renouveler ? `show ip dhcp pool` et `show ip dhcp binding` sur le serveur de l'annexe.
</details>

<details>
<summary>INC-0414 : Internet marche, mais par où ?</summary>

Un `trace` depuis un PC du siège montre le chemin réel. Puis, sur RTR-SIEGE : qui décide de la route par défaut, et dans quel état est-il ?
</details>

<details>
<summary>INC-0415 : « au siège ça marche »</summary>

Par où sort le siège au moment du ticket ? Et l'annexe ? Si les deux sites ne sortent pas par le même opérateur, la comparaison « ça marche ici et pas là » ne porte pas sur ce que l'on croit.
</details>

<details>
<summary>INC-0416 : réglé par INC-0413 ?</summary>

Après la correction d'INC-0413, refais le test depuis l'annexe, puis depuis le siège. Si l'un marche et pas l'autre, qu'est-ce qui distingue les deux, du point de vue de l'imprimante et de sa passerelle ?
</details>

## Pour aller plus loin

- Rejoue le module en mode « examen » : un collègue applique les pannes de [`configs/initial/`](configs/initial/) dans un ordre de son choix, et tu as 90 minutes.
- Écris un script qui, pour une adresse IP donnée, trouve le port de switch du terminal (méthode de M.01) et l'ajoute automatiquement au ticket.
- Mets en place un outil de tickets libre dans un conteneur sur ADMIN (GLPI, Zammad, Request Tracker) et saisis-y les cinq incidents.

## Questions d'entretien

1. Un utilisateur dit : « Internet ne marche pas. » Que fais-tu, dans l'ordre ?
2. Quelles méthodes de dépannage connais-tu, et quand utilises-tu chacune ?
3. Différence entre un incident et un problème ? Donne un exemple.
4. Comment priorises-tu dix tickets ouverts en même temps ?
5. Comment prouves-tu qu'une panne est chez l'opérateur, et que mets-tu dans ton ticket ?
6. Tu trouves une modification de configuration que personne n'a annoncée. Que fais-tu ?

## Solution

[SOLUTION.md](SOLUTION.md), les [tickets remplis](tickets-resolus.md), la configuration de référence dans [`configs/solution/`](configs/solution/) et l'outil [`ecarts.py`](configs/solution/ADMIN/outils/ecarts.py).
