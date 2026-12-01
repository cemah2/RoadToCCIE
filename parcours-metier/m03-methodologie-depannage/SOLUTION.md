# Solution du module M.03 · Méthodologie de dépannage et gestion des tickets

Les cinq tickets, le ticket d'escalade et le problème, remplis : [tickets-resolus.md](tickets-resolus.md). Cette page explique les choix de méthode et les pièges.

## Les pannes, en un coup d'œil

À ne lire qu'après avoir fini.

| Ticket | Équipement | Panne | Origine |
|---|---|---|---|
| INC-0412 | RTR-ANNEXE | `ip dhcp excluded-address 10.20.10.1 10.20.10.254` : tout le pool exclu | Modification du dimanche |
| INC-0413 | SW-ETG2 | `switchport trunk allowed vlan 10,20,99` sur le trunk vers SW-ACCUEIL : le VLAN 30 manque | Modification du dimanche |
| INC-0414 | RTR-SIEGE | Sonde IP SLA vers `9.9.9.99` au lieu de `9.9.9.9` : suivi tombé, tout part par ISP2 | Modification du dimanche |
| INC-0415 | ISP1 | Route vers `1.1.1.0/24` (interconnexion avec ISP2) supprimée | Opérateur |
| INC-0416 | SW-COEUR | ACL `ACL-IMPRIMANTES` en sortie de `Vlan30`, qui n'autorise que `10.10.0.0/16` | Modification du dimanche |
| (latent) | SW-ETG1 | `no spanning-tree vlan 10` | Modification du dimanche |

## Partie 1 : trier

### Tâche 1

| Ticket | Impact | Urgence | Priorité | Ordre | Pourquoi |
|---|---|---|---|---|---|
| INC-0414 | 3 · entreprise | 2 | P2 | 1 | Coût qui court à chaque heure ; le secours n'en est plus un (une panne d'ISP2 couperait tout) ; et il fausse le diagnostic d'INC-0415 |
| INC-0412 | 1, en réalité 2 | 3 | P3 → P2 | 2 | Va s'étendre tout seul à toute l'annexe, au fil des renouvellements de baux |
| INC-0413 | 2 | 3 | P2 | 3 | Bloque l'accueil ; probablement lié à INC-0416 (même imprimante) |
| INC-0416 | 2 | 2 | P3 | 4 | À traiter dans la foulée d'INC-0413 |
| INC-0415 | 2 | 2 | P3 | 5 | Probablement lié à INC-0414 (les deux sites ne sortent peut-être pas par le même opérateur) ; à refaire après |

D'autres ordres se défendent : l'important est de l'avoir **justifié**, et d'avoir repéré les liens probables (0413 et 0416 : même imprimante ; 0414 et 0415 : même sortie Internet) et le ticket qui s'aggrave tout seul (0412). Le « vrai » impact d'INC-0412 ne se voit qu'en se demandant pourquoi les autres PC marchent.

La présence de quatre tickets en deux jours, dans un réseau qui n'en avait aucun, est en soi un indice : **qu'est-ce qui a changé ?** C'est la question à poser dès le tri (aux utilisateurs, à M. Durand).

### Tâche 2

| Ticket | Méthode de départ | Pourquoi |
|---|---|---|
| INC-0412 | Ascendante (bottom-up), puis comparer | Un seul poste, neuf : on part du poste (adresse ? DHCP ?) puis du serveur ; on compare avec les postes qui marchent |
| INC-0413 | Suivre le chemin | La cible est connue et unique (l'imprimante) ; tous les postes échouent : le problème est sur le chemin commun, que le dossier réseau décrit |
| INC-0414 | Descendante (top-down) : « par où passe le trafic ? » | Rien n'est en panne du point de vue des utilisateurs ; c'est le chemin qui est anormal : `trace`, puis ce qui décide de la route |
| INC-0415 | Par moitiés et comparaison | « Ça marche ici et pas là » : comparer les deux chemins, puis couper le chemin en deux (chez nous ou chez l'opérateur ?) |
| INC-0416 | Comparer ce qui marche et ce qui ne marche pas | Après INC-0413, le siège imprime et l'annexe non : la différence (source, chemin) désigne la cause |

Et, en toile de fond pour tous : **chercher ce qui a changé**. C'est la méthode la plus rapide quand on la peut, d'où la règle du module, qui la réserve à la partie 3 pour qu'on s'exerce aussi aux autres.

## Partie 2 : résoudre

### Tâche 3

Voir [tickets-resolus.md](tickets-resolus.md). Trois habitudes qui font la différence :

- **Reformuler le symptôme et mesurer le périmètre avant de chercher la cause.** INC-0412 n'est pas « un PC », c'est « tout le site, bientôt » ; INC-0415 n'est pas « l'annexe », c'est « ISP1 ».
- **Un journal horodaté**, avec les commandes et leurs résultats exacts : c'est ce qui permet de reprendre un ticket, de prouver à un opérateur, et d'apprendre après coup.
- **Revenir à l'état approuvé** plutôt que « corriger » à sa façon : les configurations de référence (ou le dossier réseau) disent ce qui est voulu. Une amélioration repérée en route (restreindre les VLAN d'un trunk, filtrer les imprimantes) devient une demande de changement, pas une modification glissée dans un ticket.

### Tâche 4

INC-0415 se règle chez ISP1. La preuve tient en trois points :

1. Le premier routeur de l'opérateur répond lui-même « destination injoignable » (`!H` dans le `traceroute`, `U` dans un `ping` IOS) : le paquet a quitté notre réseau et c'est l'opérateur qui le refuse.
2. Même résultat depuis les deux sites, donc par **deux accès différents** : ce n'est pas notre lien.
3. Les autres destinations fonctionnent par ces mêmes accès : ce n'est ni notre NAT ni notre routage.

Le ticket d'escalade est dans [tickets-resolus.md](tickets-resolus.md#le-ticket-descalade-envoyé-à-isp1). Ce qu'il **ne doit pas** contenir : des configurations internes, des mots de passe, des adresses internes sans utilité pour l'opérateur, des accusations (« votre réseau est nul ») ou une urgence non justifiée. Ce qui le fait traiter vite : un symptôme précis, une preuve qu'il peut rejouer, et la démonstration que le problème n'est pas chez le client, ce que le support de niveau 1 cherche d'abord à vérifier.

### Tâche 5

**INC-0414 et INC-0415.** Au moment où Sophie ouvre son ticket, le siège sort par ISP2 (sonde en panne), l'annexe par ISP1. « Au siège ça marche » compare en fait deux opérateurs. Dès qu'INC-0414 est corrigé, le siège sort par ISP1… et ne joint plus `1.1.1.1` : la correction d'un ticket a **agrandi** le périmètre d'un autre. Sans le savoir, la panne de la sonde masquait celle de l'opérateur pour le siège.

**INC-0413 et INC-0416**, dans l'autre sens : la correction d'INC-0413 ne suffit pas pour INC-0416 ; deux causes empilées sur la même imprimante.

Ce que cela impose avant de clore : refaire les tests de **tous** les tickets ouverts qui touchent au même service ou au même chemin, et faire confirmer par l'utilisateur. Un ticket ne se clôt pas sur « j'ai corrigé quelque chose », mais sur « le symptôme a disparu pour ceux qui l'avaient ».

### Tâche 6

> Bonjour Sophie,
>
> Vos deux problèmes sont réglés : le portail de l'éditeur répond de nouveau (la panne venait de notre opérateur Internet, qui l'a corrigée ce matin), et l'annexe peut à nouveau imprimer à l'accueil du siège (un réglage modifié par erreur ce week-end a été remis en état).
>
> N'hésitez pas à me signaler si quelque chose ne fonctionne pas encore comme avant.

Pas de jargon (« route de peering », « ACL »), pas de nom (« Kevin »), et une invitation à signaler ce qui resterait.

## Partie 3 : traiter la cause des causes

### Tâche 7

Voir [PRB-2026-001](tickets-resolus.md#prb-2026-001--modifications-non-annoncées-du-dimanche). L'incident se résout vite (on corrige) ; le **problème** se traite au fond (pourquoi est-ce arrivé, comment éviter que cela recommence). Dire « la cause, c'est Kevin » ne résout rien : demain, ce sera un prestataire, un collègue pressé ou un attaquant, avec le même mot de passe partagé. La cause racine, c'est ce qui a rendu ses modifications possibles (accès partagé), invisibles (aucune trace) et indétectables (aucune comparaison).

### Tâche 8

```
(venv) admin@admin:~/outils$ python3 ecarts.py
### RTR-SIEGE : 0 ajout(s), 0 retrait(s)
### RTR-ANNEXE : 0 ajout(s), 0 retrait(s)
### SW-COEUR : 0 ajout(s), 0 retrait(s)
### SW-ETG1 : 1 ajout(s), 0 retrait(s)
  + no spanning-tree vlan 10
### SW-ETG2 : 0 ajout(s), 0 retrait(s)
### SW-ACCUEIL : 0 ajout(s), 0 retrait(s)

1 ecart(s) au total.
```

(Lancé **avant** la résolution des tickets, le même script aurait montré les cinq modifications d'un coup : c'est la méthode « qu'est-ce qui a changé ? » dans sa forme la plus efficace.)

Le spanning-tree désactivé dans le VLAN 10 de SW-ETG1 n'a encore rien cassé : il attend une boucle. Le risque et la décision (rétablir, mais à l'heure du déjeuner et en prévenant, à cause de la reconvergence) sont dans le problème PRB-2026-001.

Le script compare le **sens** des configurations, pas leur texte brut : IOS réécrit certaines lignes (numéros de séquence des ACL, `password 0`, abréviations), ajoute des valeurs par défaut et des interfaces inutilisées. Une comparaison ligne à ligne avec `diff` noierait les vrais écarts dans ces différences de forme. Même normalisée, une différence restante se lit avant de conclure.

### Tâche 9

Le module M.04 apporte : des comptes nominatifs et des mots de passe robustes (Kevin n'aurait pas pu se connecter), la journalisation de chaque commande de configuration envoyée au serveur Syslog avec une heure fiable (on aurait su qui, quoi et quand, dès dimanche), et une sauvegarde quotidienne comparée automatiquement à la précédente (l'écart aurait été signalé lundi matin, avant le premier ticket).

## Questions d'entretien : éléments de réponse

1. Je fais préciser : qui, depuis quand, quoi exactement (un site, une application, tout ?), qu'est-ce qui marche encore. Puis je teste moi-même depuis le poste ou un poste voisin : adresse et passerelle, résolution de noms, joignabilité d'une adresse IP externe, chemin (`traceroute`). La plupart des « Internet ne marche pas » sont un DNS, une adresse ou un site précis.
2. Descendante (de l'application vers le câble), ascendante (du câble vers l'application), par moitiés (couper le chemin ou le modèle OSI en deux), suivre le chemin (saut par saut), comparer (ce qui marche contre ce qui ne marche pas, ou la configuration contre une référence), chercher ce qui a changé. Le choix dépend du symptôme : un seul poste, plutôt ascendante ; une application, plutôt descendante ; « ici mais pas là », la comparaison.
3. Un incident est une interruption ou une dégradation de service, qu'on rétablit au plus vite. Un problème est la cause, connue ou non, d'un ou plusieurs incidents, qu'on analyse pour l'éliminer. Ici : quatre incidents, un problème (accès partagé et absence de traçabilité).
4. Impact (combien de personnes, quel service) et urgence (est-ce bloquant, est-ce que ça s'aggrave), une matrice de priorité, puis les liens entre tickets (une cause commune se traite une fois), et les tickets qui s'aggravent tout seuls en premier. Et je le dis : les demandeurs acceptent mieux d'attendre quand ils savent pourquoi.
5. En montrant que le paquet sort de mon réseau et que c'est l'opérateur qui le refuse ou le perd (`traceroute`, message d'erreur ICMP de son routeur), que cela se produit par plusieurs accès, et que le reste fonctionne. Ticket : contrat et accès, heure, symptôme précis, preuve rejouable, impact, contact.
6. Je ne l'annule pas en douce et je ne la garde pas en silence. Je cherche qui l'a faite et pourquoi (elle répond peut-être à un vrai besoin), j'évalue son risque, je reviens à l'état approuvé si elle pose problème, et je fais passer le besoin éventuel par une demande de changement. Puis je traite le problème : pourquoi a-t-elle été possible sans que personne le sache ?
