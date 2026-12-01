# Module M.05 · Préparer un entretien technique d'ingénieur réseau

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 3 h de préparation, puis des répétitions |
| **Blueprint** | Métier |
| **Prérequis** | Les modules M.01 à M.04 ; tout lab du workbook peut servir d'exemple |
| **Technologies** | Déroulé d'un recrutement, lecture d'une annonce, méthode STAR, portfolio, banque de questions techniques, présentation d'un réseau au tableau, exercice de conception, dépannage à voix haute, questions au recruteur |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Déroulé d'un recrutement · lecture d'une annonce · méthode STAR · portfolio · banque de questions techniques · présentation d'un réseau au tableau · exercice de conception · dépannage à voix haute · questions au recruteur
> - **Points du blueprint** : Métier
> - **Avant de commencer** : Les modules M.01 à M.04 ; tout lab du workbook peut servir d'exemple
> - **Au programme** : 11 tâches · étude sur papier, sans lab EVE
> - **Rythme conseillé** : P1 ≈ 35 min · P2 ≈ 35 min · P3 ≈ 35 min · P4 ≈ 35 min · P5 ≈ 15 min · P6 ≈ 35 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Méthode de dépannage](../../docs/fiches/depannage.md) · [Conception et architecture](../../docs/fiches/conception.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Deux ans ont passé. Le réseau du cabinet Durand tourne sans toi : documenté, supervisé, sauvegardé, audité. Tu as envie d'autre chose, et cette annonce t'a fait signe :

> **Néolink**, intégrateur et infogérant lyonnais (120 personnes), recherche un **ingénieur réseau et sécurité (H/F)**.
>
> **Missions.** Conception et déploiement des réseaux de nos clients, PME et ETI multi-sites (SD-WAN, Wi-Fi, pare-feu, campus). Projets de migration, de la proposition à la recette. Support de niveau 3 pour le centre de services. Astreinte une semaine sur six.
>
> **Profil.** Certification CCNP Enterprise ou expérience équivalente. Maîtrise d'OSPF, de BGP et des VPN IPsec. Pare-feu Fortinet apprécié. Python ou Ansible appréciés. Rigueur dans la gestion des changements et des incidents. Anglais technique. Déplacements en région.
>
> **Processus.** Échange avec notre chargée de recrutement, entretien technique avec deux ingénieurs (dont un exercice au tableau), puis rencontre avec le responsable de l'activité réseau.

Le premier échange est dans dix jours.

## Objectifs

- Comprendre ce que chaque étape d'un recrutement évalue, et s'y préparer en conséquence.
- Transformer ce que tu as fait (au travail, dans ce workbook) en histoires courtes et convaincantes.
- Répondre aux questions techniques classiques avec méthode, et dire « je ne sais pas » correctement.
- Présenter un réseau au tableau en cinq minutes, puis concevoir à voix haute.
- Dépanner devant quelqu'un sans perdre ses moyens.
- Poser les bonnes questions, et repérer les signaux d'alerte.

## Le réseau que tu présentes

![Le réseau du cabinet Durand](topology.svg)

<!-- labgen:resources:start -->
> Étude sur papier : le schéma décrit le réseau du scénario, il n'y a pas de lab EVE à importer.
<!-- labgen:resources:end -->

C'est le réseau des modules M.01 à M.04, dans son état final. Si tu as géré un vrai réseau, présente plutôt celui-là, sans rien de confidentiel (ni noms de clients, ni adresses publiques, ni détails de sécurité exploitables).

## Tâches

### Partie 1 : l'annonce et le processus

**Tâche 1.** Découpe l'annonce : les exigences indispensables, celles qui sont appréciées, et ce qu'elle dit sans l'écrire (la taille des clients, le rythme, ce qui manque peut-être dans l'équipe). Remplis le tableau d'adéquation du gabarit [`preparation-entretien.md`](../modeles/preparation-entretien.md) : pour chaque exigence, une **preuve** (un projet, un lab, un incident), et pour chaque manque, ce que tu fais pour le combler.

**Tâche 2.** Pour chacune des trois étapes annoncées, écris en deux lignes ce que l'interlocuteur cherche à savoir, et ce qui pourrait te faire échouer.

### Partie 2 : ton histoire

**Tâche 3.** Prépare six histoires avec la méthode STAR (situation, tâche, actions, résultat, et ce que tu en as appris), racontables en deux minutes chacune. Les thèmes sont dans le gabarit. Si tu manques d'expérience professionnelle, puise dans ce workbook : la découverte du réseau Durand (M.01), la soirée de maintenance (M.02), les tickets du mardi et Kevin (M.03), l'audit (M.04), une session de pannes croisées (4.17). Dis clairement que c'est un lab : c'est une force, pas une faiblesse, si tu sais expliquer ce que tu en as tiré.

**Tâche 4.** Ton portfolio. Si tu as fait ce workbook dans ton propre dépôt Git, comment le présentes-tu en trente secondes, et que montres-tu si on te laisse cinq minutes ? Que retires-tu avant de le montrer ?

### Partie 3 : les questions techniques

**Tâche 5.** Réponds à voix haute, en deux minutes au plus chacune, en t'enregistrant, aux questions ci-dessous. Puis compare aux éléments de réponse de la solution. Pour chaque réponse, demande-toi : ai-je donné la réponse **et** montré que je sais m'en servir (un exemple, un piège, une commande) ?

**Fondamentaux**

1. Que se passe-t-il sur le réseau entre le moment où l'on tape une adresse web et l'affichage de la page ?
2. Différence entre un switch, un routeur et un switch de niveau 3 ?
3. Un PC a une adresse en `169.254.x.x`. Qu'est-ce que cela veut dire, et que vérifies-tu ?
4. Comment fonctionne ARP ? À quoi sert un ARP gratuit ?
5. Pourquoi le VLAN natif d'un trunk est-il un sujet de sécurité ?
6. Comment STP choisit-il le pont racine, et pourquoi faut-il le choisir soi-même ?
7. TCP ou UDP : donne deux applications pour chacun, et dis pourquoi.
8. Combien d'adresses utilisables dans un `/27` ? Quel masque pour un réseau de 500 postes ?

**Routage et services**

9. Pourquoi OSPF découpe-t-il un réseau en aires ? Que fait un ABR ?
10. Un voisinage OSPF reste bloqué en `EXSTART`. Ta première hypothèse ?
11. Comment BGP choisit-il le meilleur chemin ? Cite les premiers critères, dans l'ordre.
12. Pourquoi iBGP demande-t-il un maillage complet, et comment s'en passer ?
13. Distance administrative et métrique : quelle différence ?
14. HSRP, VRRP et GLBP : qu'est-ce qui les distingue ?
15. Que se passe-t-il quand un tunnel IPsec traverse un NAT ?
16. IPsec : que négocie-t-on en phase 1, en phase 2, et qu'est-ce qui doit correspondre des deux côtés ?
17. Les petits pings passent dans un tunnel, mais certains sites web restent bloqués au chargement. Ton hypothèse, et le remède ?
18. QoS : pourquoi marquer au plus près de la source, et à qui faire confiance ?

**Architecture**

19. À quoi sert une VRF dans une entreprise qui n'est pas un opérateur ?
20. Explique un VPN MPLS de niveau 3 en deux minutes.
21. Qu'apporte le SD-WAN par rapport à un DMVPN, et qu'est-ce que cela coûte ?
22. Un campus de 500 personnes sur trois bâtiments : les grandes lignes de ta conception.
23. Pourquoi VXLAN avec EVPN dans un centre de données ?

**Sécurité**

24. Qu'est-ce que 802.1X, et que fait-on des équipements qui ne savent pas s'authentifier ?
25. Comment sécurises-tu l'administration d'un équipement réseau ?
26. Pare-feu à états ou ACL : quelle différence ?
27. « Zero Trust » : une définition honnête ?

**Automatisation**

28. Ansible ou Python : quand l'un, quand l'autre ?
29. NETCONF ou RESTCONF plutôt que la CLI : pourquoi ?
30. Qu'est-ce qu'une source de vérité, et pourquoi en avoir une ?

**Métier**

31. Raconte la panne la plus difficile que tu as résolue.
32. Tu as provoqué une panne en production. Que fais-tu, dans l'ordre ?
33. Un directeur exige un changement immédiat, hors de toute procédure. Que réponds-tu ?
34. Comment expliques-tu un incident à quelqu'un qui n'est pas technicien ?
35. Comment te tiens-tu à jour ?
36. Quelle est ta principale lacune technique aujourd'hui ?

**Tâche 6.** Choisis trois questions auxquelles tu ne sais pas répondre (dans cette liste ou ailleurs). Entraîne-toi à le dire **bien** : ce que tu sais d'approchant, comment tu trouverais la réponse, et ce que tu ferais en attendant.

### Partie 4 : au tableau

**Tâche 7.** Présente le réseau ci-dessus en cinq minutes, debout, en le dessinant de mémoire. Fil conseillé : le besoin métier, les sites et leurs liens, le routage, la sortie Internet et sa bascule, la sécurité, l'exploitation, puis **ce que tu changerais** et pourquoi. Enregistre-toi, puis réécoute.

**Tâche 8.** Exercice de conception (30 minutes, au tableau). « Le cabinet rachète un cabinet de quinze personnes à Bordeaux. Il veut passer sa téléphonie sur IP dans les trois sites, et son éditeur de logiciel comptable propose désormais son application en mode SaaS. Que proposes-tu ? » Commence par les questions que tu poserais avant de dessiner quoi que ce soit. Puis propose une architecture, justifie chaque choix, et termine par le plan de migration.

### Partie 5 : en direct

**Tâche 9.** Dépannage à voix haute. Demande à quelqu'un d'appliquer une panne de son choix dans le lab du module M.03 (ou d'une session de dépannage du Tome 4) sans te dire laquelle, puis résous-la en commentant tout ce que tu fais : hypothèse, test, ce que le résultat t'apprend, prochaine étape. Sans partenaire, un assistant IA peut jouer l'examinateur (voir le lab 1.21) : donne-lui l'annonce, le schéma et la grille d'évaluation de la solution.

### Partie 6 : à toi de poser des questions

**Tâche 10.** Prépare cinq questions à poser aux ingénieurs et au responsable, et la liste des réponses qui seraient pour toi des signaux d'alerte.

**Tâche 11.** Après chaque entretien, remplis la dernière section du gabarit (les questions posées, ta réponse, ce que tu aurais dû répondre). Que fais-tu de ce tableau d'un entretien à l'autre ?

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] Réponses rédigées **avant** d'ouvrir la solution, puis comparées
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Déroulé d'un recrutement · lecture d'une annonce · méthode STAR · portfolio · banque de questions techniques · présentation d'un réseau au tableau · exercice de conception · dépannage à voix haute · questions au recruteur.
<!-- labgen:bilan:end -->

## Pour aller plus loin

- Rejoue la partie 3 avec les questions d'entretien qui terminent chaque lab du workbook : leurs éléments de réponse sont dans les fichiers `SOLUTION.md`.
- Fais passer un entretien blanc à quelqu'un d'autre avec la grille de la solution : on comprend beaucoup en étant de l'autre côté.
- Prépare une version en anglais de ta présentation du réseau (tâche 7) : beaucoup d'entretiens techniques en comportent une partie.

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
> - **Conception et architecture** ([fiche](../../docs/fiches/conception.md))
>   - Répondre avec une technologie avant d'avoir listé les **contraintes** (budget, compétences, continuité de service, croissance) : en module Design, la justification vaut plus que le choix.
>   - Oublier le plan de retour arrière et la fenêtre de maintenance dans une migration : une procédure sans critère de succès mesurable ni point de non-retour n'est pas une procédure.
>   - Une redondance qui partage un point unique (deux liens dans la même gaine, deux opérateurs sur le même dernier kilomètre, deux cœurs sur la même alimentation) n'est pas une redondance.
>   - Résumer les routes aux frontières **avant** de dessiner l'adressage : un plan d'adressage non hiérarchique rend tout résumé impossible après coup.
> - **Pratiques métier** ([fiche](../../docs/fiches/depannage.md))
>   - Un schéma sans date ni version n'est pas une documentation : indique la source de vérité (NetBox, Git) et la date de dernière vérification sur le terrain.
>   - Une MOP sans **critères de succès mesurables** et sans point de non-retour ne permet ni de décider de continuer ni de décider de revenir en arrière.
>   - Documenter après coup : la moitié des informations sont oubliées en 48 h ; le journal se remplit pendant l'intervention, pas le lendemain.
>   - Une sortie d'IA ou de forum se **vérifie** sur un lab avant la production : les commandes inventées (ou d'une autre plateforme) ont une syntaxe plausible et ne fonctionnent pas.
<!-- labgen:pieges:end -->

## Solution

[SOLUTION.md](SOLUTION.md) : éléments de réponse aux 36 questions, une présentation type du réseau, une proposition pour l'exercice de conception, et la grille d'évaluation d'un recruteur technique.
