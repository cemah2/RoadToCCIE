# Parcours Métier

Les tomes préparent aux certifications. Ce parcours prépare au **poste** : ce qu'on attend d'un ingénieur réseau le lundi matin, et qu'aucun examen ne mesure vraiment. Documenter un réseau dont personne ne sait plus rien, faire accepter et réussir un changement, traiter une file de tickets sans tourner en rond, tenir un parc propre et conforme, puis savoir raconter tout cela en entretien.

## Le cabinet Durand

Les modules M.01 à M.04 se passent dans la même petite entreprise : le **cabinet Durand**, un cabinet d'expertise comptable d'une trentaine de personnes, avec un siège sur deux étages et une annexe reliée par VPN. Un réseau volontairement simple, mais réaliste : il a été monté par un prestataire puis bricolé pendant des années, et personne ne l'a documenté.

Tu y arrives comme ingénieur réseau (en interne ou chez l'infogérant, peu importe) et chaque module correspond à une étape de ta prise de poste :

| Module | Ta mission chez Durand | Ce que le réseau devient |
|---|---|---|
| M.01 | Comprendre et documenter le réseau dont tu hérites | Noms et descriptions normalisés, dossier réseau, NetBox |
| M.02 | Raccorder un second opérateur et remplacer le routage statique, dans une fenêtre de maintenance | OSPF, bascule Internet automatique |
| M.03 | Traiter la file de tickets d'une semaine chargée | Cinq incidents résolus, un problème ouvert |
| M.04 | Passer l'audit du commissaire aux comptes et du client le plus exigeant | Sauvegardes automatiques, socle de sécurité, rapport de conformité |
| M.05 | Préparer l'entretien pour ton prochain poste | (sur papier) |

Chaque module part de l'état final du précédent : tu peux les enchaîner sur le même lab EVE, ou importer le lab de chaque module, qui contient déjà le bon état de départ.

## Ce qui change par rapport aux tomes

- **Les livrables ne sont pas que des configurations.** Un schéma, un plan d'adressage, une procédure de changement, un ticket bien rédigé, un rapport d'audit : la solution de chaque module contient des exemples complets, et le dossier [`modeles/`](modeles/) des gabarits vierges à réutiliser dans ton propre travail.
- **Tout passe par le poste d'administration.** ADMIN (Ubuntu Server) est ton poste de travail : tu y installes tes outils (NetBox, scripts Python, serveur Syslog) et tu administres le réseau depuis lui, comme dans une vraie entreprise. Il a une seconde interface sur le Cloud0 d'EVE pour télécharger paquets et images Docker.
- **Le temps compte autrement.** Pas de chronomètre façon CCIE, mais des contraintes d'exploitation : une fenêtre de maintenance de deux heures, des utilisateurs qu'il faut prévenir, un opérateur qui ne répond qu'aux tickets bien argumentés.

## Ressources

Les neuf équipements IOL et les quatre VPCS du réseau Durand tiennent dans 5 à 6 Go de RAM. Il faut y ajouter ADMIN : 8 Go en M.01 pour faire tourner NetBox, 4 Go dans les autres modules (c'est déjà réglé dans le fichier EVE de chaque module). Compte donc 14 Go pour M.01 et 10 Go pour les suivants.

Les identifiants de lab sont publics et volontairement faibles avant le module M.04 (`admin` / `durand`) ; le socle de sécurité de M.04 les remplace par `admin` / `Admin!Durand26` et le mot de passe d'enable `Enable!Durand26`.

## Modules disponibles

<!-- labgen:catalog:start -->
| Lab | Titre | Niveau | Durée | Certifications |
|---|---|---|---|---|
| [M.01](m01-documenter-un-reseau/) | [Documenter un réseau : schémas, plans d'adressage, NetBox](m01-documenter-un-reseau/) | ★★★☆☆ | 4 h | Métier : documentation, CCNA 2.3, ENCOR 6.7 |
| [M.02](m02-gerer-un-changement/) | [Gérer un changement : MOP, fenêtre de maintenance, retour arrière](m02-gerer-un-changement/) | ★★★★☆ | 4 h | Métier : gestion du changement, ENCOR 3.2.b, ENCOR 3.3.b, ENCOR 4.4, ENARSI 1.10 |
| [M.03](m03-methodologie-depannage/) | [Méthodologie de dépannage et gestion des tickets](m03-methodologie-depannage/) | ★★★★☆ | 3 h | Métier : support et tickets, ENCOR 3.1.a, ENCOR 4.1, ENARSI 3.2, ENARSI 4.4 |
| [M.04](m04-exploitation-conformite/) | [Exploitation et conformité : sauvegardes, audits, durcissement](m04-exploitation-conformite/) | ★★★★☆ | 4 h | Métier : exploitation, ENCOR 3.3.a, ENCOR 4.1, ENCOR 5.1.a, ENARSI 3.1 |
| [M.05](m05-entretien-technique/) | [Préparer un entretien technique d'ingénieur réseau](m05-entretien-technique/) | ★★★☆☆ | 3 h | Métier : entretien d'embauche |
<!-- labgen:catalog:end -->

Le module M.05 se fait sur papier (et à voix haute) : il n'a pas de lab EVE, son schéma est celui du réseau Durand qu'on présente en entretien.

Ordre conseillé : M.01 à M.04 dans l'ordre (chacun part de l'état final du précédent), M.05 quand tu prépares un vrai entretien. Ils peuvent aussi s'intercaler entre les tomes : M.01 dès la fin du Tome 1, M.02 à M.04 après les labs OSPF, IP SLA (2.11) et gestion sécurisée (2.27) du Tome 2.

## Gabarits

| Gabarit | Usage | Utilisé dans |
|---|---|---|
| [Dossier réseau](modeles/dossier-reseau.md) | La documentation de référence d'un site ou d'un réseau | M.01 |
| [Demande de changement et MOP](modeles/demande-de-changement.md) | Faire valider un changement, puis l'exécuter pas à pas | M.02 |
| [Ticket d'incident](modeles/ticket-incident.md) | Tracer un incident de l'ouverture à la clôture | M.03 |
| [Rapport d'audit](modeles/rapport-audit.md) | Présenter les écarts de conformité et le plan d'action | M.04 |
| [Fiche de préparation d'entretien](modeles/preparation-entretien.md) | Préparer ses histoires et ses questions | M.05 |
