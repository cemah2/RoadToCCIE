# Lab 4.14 · Conception SD-WAN : de DMVPN à Catalyst SD-WAN chez Helios

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 4 h |
| **Format** | Étude sur papier, sans équipement |
| **Blueprint** | CCIE EI v1.1 2.2 (SD-WAN : architecture des contrôleurs, déploiement, OMP, politiques centralisées et localisées) ; 2.1 (SD-Access, pour l'interconnexion) ; ENCOR 1.2 |
| **Prérequis** | Labs 3.11 à 3.14, 4.08, 4.11 |
| **Compétences** | Choix des contrôleurs et de leur hébergement, couleurs et TLOC, topologies par VPN, AAR, accès Internet local, segmentation, haute disponibilité, migration depuis DMVPN |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Points du blueprint** : CCIE EI v1.1 2.2 (SD-WAN : architecture des contrôleurs, déploiement, OMP, politiques centralisées et localisées) ; 2.1 (SD-Access, pour l'interconnexion) ; ENCOR 1.2
> - **Avant de commencer** : Labs 3.11 à 3.14, 4.08, 4.11
> - **Au programme** : 12 questions de type examen · étude sur papier, sans lab EVE
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Deux ans ont passé depuis l'atelier 4.11. Helios compte maintenant douze agences, une usine et le budget des licences SD-WAN est voté. Le DMVPN a tenu, mais l'équipe passe trop de temps à le maintenir, et les utilisateurs se plaignent de Microsoft 365, qui remonte au siège avant de sortir sur Internet. Tu dois concevoir la cible SD-WAN et la migration.

Le schéma présente la cible envisagée par le prestataire : à toi de la valider, de la compléter ou de la corriger.

![Architecture SD-WAN envisagée](topology.svg)

<!-- labgen:resources:start -->
> Étude sur papier : le schéma décrit le réseau du scénario, il n'y a pas de lab EVE à importer.
<!-- labgen:resources:end -->

## Les documents

### Document 1 : sites et transports

| Type de site | Nombre | Transports | Équipement |
|---|---|---|---|
| Siège de Toulouse | 1 | ISP1, ISP2, MPLS | Deux Catalyst 8000 (Edge 1 : ISP1 ; Edge 2 : ISP2 et MPLS) |
| Datacenter de Montpellier | 1 | MPLS, Internet | Un Catalyst 8000 (le second est « au budget de l'an prochain ») |
| Agence de type A | 8 | Fibre grand public, 4G de secours | Un Catalyst 8000 |
| Agence de type B | 4 | Deux accès Internet de deux opérateurs | Un Catalyst 8000 |
| Usine de Blagnac | 1 | MPLS, Internet | Un Catalyst 8000 |

### Document 2 : exigences

1. Administration centralisée, configurations homogènes par type de site.
2. Voix : perte inférieure à 1 %, délai inférieur à 150 ms, gigue inférieure à 30 ms ; appels entre agences en direct.
3. Microsoft 365 et les applications SaaS doivent sortir directement sur Internet dans chaque site, en choisissant le meilleur accès ; le reste d'Internet aussi, mais filtré localement (pare-feu et filtrage d'URL).
4. Le réseau industriel de l'usine (OT) ne doit parler qu'au serveur MES du datacenter, jamais à Internet ni aux autres réseaux.
5. Le Wi-Fi invités de chaque site sort directement sur Internet et ne voit aucun réseau interne.
6. La 4G ne sert qu'en secours et ne doit pas porter le trafic de masse.
7. Les contrôleurs doivent survivre à la perte d'un centre de données et ne pas dépendre du siège.
8. Pendant la migration (six mois), les agences encore en DMVPN et celles déjà en SD-WAN doivent communiquer.

### Document 3 : contraintes

- Les accès MPLS ne permettent pas de joindre Internet ; les accès Internet n'ont pas d'adresse publique fixe dans les agences (NAT de l'opérateur).
- L'équipe compte toujours trois personnes.
- La sécurité impose une inspection à état pour tout trafic qui sort sur Internet.

## Questions

Réponds à chaque question en justifiant ton choix (et, quand il y a lieu, l'alternative écartée).

**Q1 (8 points).** Contrôleurs : où les héberger, combien d'instances de chaque, et pourquoi ?

**Q2 (8 points).** Propose les couleurs des transports de chaque type de site. Lesquelles marquer `restrict`, et pourquoi ? Que se passe-t-il entre une couleur `mpls` et une couleur `biz-internet` sans `restrict` ?

**Q3 (8 points).** Le siège a deux Edge et trois transports. Comment chaque Edge utilise-t-il les transports qu'il n'a pas physiquement ? Quel risque présente le datacenter avec un seul Edge, et que proposes-tu en attendant le second ?

**Q4 (10 points).** Segmentation : définis les VPN de service (numéros, contenu) et, pour chacun, la topologie voulue (maillage complet, hub-and-spoke, local seulement). Comment l'imposer ?

**Q5 (10 points).** Exigence 2 : écris la politique AAR (classes SLA, préférences de couleur, comportement quand aucun transport ne respecte le SLA). Quel rôle joue BFD dans cette décision, et à quelle fréquence mesure-t-il ?

**Q6 (10 points).** Exigences 3 et 5 : comment organiser l'accès Internet local, le choix du meilleur accès pour Microsoft 365 et l'inspection exigée par la sécurité ? Qu'est-ce qui est configuré centralement, qu'est-ce qui est configuré localement ?

**Q7 (8 points).** Exigence 4 : comment garantir l'isolement de l'OT de bout en bout, y compris si quelqu'un se trompe dans une politique de données ?

**Q8 (6 points).** Exigence 6 : comment empêcher la 4G de porter le trafic de masse tout en gardant la voix en secours dessus ?

**Q9 (10 points).** Exigence 8 : décris la coexistence avec DMVPN au siège. Où les deux mondes échangent-ils leurs routes ? Quels mécanismes évitent les boucles entre OMP, OSPF et EIGRP ?

**Q10 (6 points).** Modèles de configuration (*feature templates*) ou groupes de configuration (*configuration groups*) ? Comment organiser les douze agences ?

**Q11 (8 points).** Plan d'adressage SD-WAN : propose une règle pour les `site-id` et les `system-ip`. À quoi servent les `site-id` dans le routage ?

**Q12 (8 points).** Liste, dans l'ordre, les étapes de la migration d'une agence de type A, avec le point de retour arrière de chacune.

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] Réponses rédigées **avant** d'ouvrir la solution, puis comparées
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
<!-- labgen:bilan:end -->

## Solution

[SOLUTION.md](SOLUTION.md) : corrigé argumenté et barème.
