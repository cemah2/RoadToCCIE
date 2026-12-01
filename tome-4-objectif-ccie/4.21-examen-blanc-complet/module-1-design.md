# Lab 4.21 · Module 1 : Design (3 h) · Helios rachète Nova

> Épreuve sur papier, dans un seul sens : lis les documents de chaque section, réponds, puis passe à la suivante sans revenir en arrière. Quinze questions, 100 points. Une question à choix multiple ou à classement n'est comptée que si elle est entièrement juste.

## Section 1 · Le rachat

### Document 1 : courriel de la direction

> Helios rachète Nova (électronique embarquée, 250 personnes, sites de Blagnac et de Bordeaux). Dans un mois, les équipes de Nova doivent utiliser l'ERP et la messagerie d'Helios (datacenter de Montpellier, `10.30.10.0/24`). L'intégration complète des réseaux doit être terminée dans six mois. Les données de recherche de Nova sont soumises à un contrôle des exportations : elles ne doivent jamais être accessibles depuis Helios.

### Document 2 : le réseau de Nova

> AS 64600, accès Internet unique chez un troisième opérateur (ISP3), préfixe PI `198.18.64.0/24`. OSPF en interne. Plan d'adressage : `10.10.0.0/16` (utilisateurs, serveurs) et `172.20.0.0/16` (recherche, dans une VRF `RD`). Les deux sites sont reliés par un VPLS de niveau 2 loué. Pas d'IPv6. Les téléphones marquent leur trafic en CS5.

**Q1 (choix unique, 8 points).** Le plan de Nova chevauche celui du siège d'Helios (`10.10.0.0/16`). Pour tenir le délai d'un mois :

- a) Renuméroter Nova en entier avant toute interconnexion.
- b) Traduire les adresses de Nova vers une plage unique, non utilisée chez Helios, à la frontière entre les deux réseaux, en attendant une renumérotation planifiée.
- c) Interconnecter sans traduction, chaque société dans sa propre VRF, avec des fuites de routes.
- d) Annoncer `10.10.0.0/17` d'un côté et `10.10.128.0/17` de l'autre.

**Q2 (choix multiple, 2 réponses, 6 points).** Comment relier Nova à Helios dans le mois ?

- a) Faire de chaque site de Nova une agence DMVPN d'Helios sur son accès Internet existant.
- b) Commander un accès MPLS (délai : 12 semaines) pour plus tard, si le volume le justifie.
- c) Étendre le VPLS de Nova jusqu'au siège d'Helios.
- d) Relier les deux réseaux par un tunnel GRE non chiffré.

**Q3 (choix unique, 8 points).** Pendant la transition, comment échanger les routes entre les deux sociétés ?

- a) Redistribution mutuelle entre l'OSPF de Nova et l'OSPF d'Helios.
- b) eBGP entre l'AS 65010 et l'AS 64600, avec des listes de préfixes explicites dans les deux sens.
- c) Des routes statiques des deux côtés.
- d) Fusionner les deux domaines OSPF dans l'aire 0.

**Q4 (réponse courte, 6 points).** Quels préfixes chaque société doit-elle annoncer à l'autre pendant la transition ?

**Q5 (choix unique, 6 points).** Pour respecter le contrôle des exportations (document 1) :

- a) Une ACL sur le routeur de bordure de Nova.
- b) La VRF `RD` reste isolée : aucune route n'en sort, aucune fuite vers la table utilisée pour l'interconnexion, et un pare-feu entre les deux sociétés en défense supplémentaire.
- c) Chiffrer les données de recherche.
- d) Mettre la recherche dans un VLAN séparé.

## Section 2 · L'intégration

### Document 3 : décisions du comité de pilotage

> Nova sera renumérotée dans `10.50.0.0/16` (Blagnac `10.50.0.0/17`, Bordeaux `10.50.128.0/17`). L'accès Internet de Nova et son AS seront supprimés à terme : Helios sortira pour tout le monde. Le VPLS sera résilié. La sécurité impose que tous les flux entre les deux sociétés passent par un pare-feu à états jusqu'à la fin de l'intégration.

**Q6 (classement, 8 points).** Remets dans l'ordre la renumérotation d'un site de Nova :

1. Basculer les passerelles et les étendues DHCP sur les nouvelles adresses, en gardant les anciennes en secondaire.
2. Réduire la durée de vie des enregistrements DNS concernés.
3. Ajouter les nouveaux préfixes au routage et aux filtres (BGP, pare-feu, NAT), sans retirer les anciens.
4. Retirer les anciennes adresses, les anciens préfixes et les règles de traduction, une fois plus aucun trafic dessus.

**Q7 (choix unique, 6 points).** Les partenaires de Nova ont configuré l'AS 64600 dans leurs sessions BGP. Pour supprimer cet AS sans leur demander de changement le jour J :

- a) Garder l'AS 64600 pour toujours.
- b) Sur le routeur d'Helios qui reprend ces sessions, `local-as 64600 no-prepend replace-as dual-as` vers ces partenaires.
- c) Une confédération entre 65010 et 64600.
- d) `allowas-in`.

**Q8 (choix unique, 6 points).** Après la résiliation du VPLS :

- a) Étendre les VLAN de Nova par VXLAN jusqu'au siège d'Helios.
- b) Router à chaque site de Nova, chacun devenant une agence DMVPN d'Helios.
- c) Garder un trunk 802.1Q entre Blagnac et Bordeaux par Internet.
- d) Un seul grand VLAN pour Nova.

**Q9 (choix multiple, 3 réponses, 8 points).** Le pare-feu entre les deux sociétés (document 3) doit :

- a) Appliquer des politiques par zones (Helios, Nova, avec une zone par usage si besoin) et inspecter les sessions.
- b) Journaliser les flux autorisés et refusés vers le serveur Syslog d'Helios.
- c) N'autoriser que les flux nécessaires (ERP, messagerie, DNS, voix), le reste étant refusé.
- d) Laisser tout passer pendant le premier mois pour éviter les plaintes.
- e) Traduire toutes les adresses d'Helios.

**Q10 (réponse courte, 6 points).** Les téléphones de Nova marquent leur trafic en CS5. Que faire à la frontière, et pourquoi ?

## Section 3 · L'exploitation

### Document 4 : contraintes

> Une seule personne exploite le réseau de Nova ; elle rejoint l'équipe d'Helios. Helios dispose de NetBox et d'une chaîne d'intégration continue. Le préfixe IPv6 d'Helios est `2001:db8:10::/48` ; Nova n'a jamais utilisé IPv6.

**Q11 (choix unique, 6 points).** Pour intégrer l'inventaire de Nova :

- a) Un fichier tableur partagé, en attendant.
- b) Importer Nova dans NetBox (sites, équipements, préfixes, y compris les anciens et les nouveaux), avec des étiquettes qui distinguent ce qui est en transition, et appliquer les mêmes contrôles d'écart qu'à Helios.
- c) Un NetBox séparé pour Nova.
- d) Rien avant la fin de l'intégration.

**Q12 (choix unique, 6 points).** Quel bloc IPv6 donner à Nova dans le `/48` d'Helios ?

- a) Un `/64` pour toute la société.
- b) Un bloc résumable dédié, par exemple un `/52` (`2001:db8:10:5000::/52`), découpé en `/56` par site.
- c) Un `/48` supplémentaire demandé au registre.
- d) Des adresses locales uniques (ULA) seulement.

**Q13 (choix unique, 8 points).** Pour raccorder un site de Nova au DMVPN pendant qu'il garde encore ses anciennes adresses :

- a) Traduire les adresses du site sur son propre routeur, avant le tunnel, vers sa plage unique : le DMVPN, les hubs et le reste d'Helios ne voient que des adresses uniques.
- b) Mettre le tunnel du site dans une VRF sur les hubs.
- c) Annoncer `10.10.0.0/16` de Nova dans EIGRP.
- d) Attendre la renumérotation.

**Q14 (choix multiple, 2 réponses, 6 points).** Les deux risques principaux de ce projet :

- a) Une fuite du `10.10.0.0/16` de Nova dans le routage d'Helios, qui détournerait le trafic du siège.
- b) Une fuite de routes de la VRF `RD`.
- c) Une MTU trop grande sur les liens Ethernet du siège.
- d) L'usure des fibres du datacenter.

**Q15 (choix unique, 6 points).** Par quoi commencer, le jour de l'interconnexion ?

- a) Ouvrir la session BGP, puis écrire les filtres.
- b) Mettre en place le pare-feu et ses règles, la traduction et les filtres de préfixes, puis ouvrir la session BGP et vérifier ce qui est reçu et annoncé.
- c) Renuméroter.
- d) Supprimer l'accès Internet de Nova.
