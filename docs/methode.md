# Comment apprendre avec ce workbook

Faire 133 labs ne suffit pas : on peut les terminer tous, solution ouverte à côté, et ne rien retenir. Cette page décrit une façon de travailler qui fait vraiment progresser, et ce qu'il faut éviter. Elle s'applique aussi bien au lab 1.01 qu'aux examens blancs du Tome 4.

## 0. Par où commencer

| Ta situation | Point d'entrée | Et pour vérifier que c'est le bon |
|---|---|---|
| Débutant, ou jamais touché EVE-NG | [Lab 0.01](../tome-0-fondations/0.01-prise-en-main-eve/), puis le Tome 0 en entier | Aucun : les quatre labs du Tome 0 servent partout ensuite |
| Tu as déjà des bases (VLAN, routage statique) | Tome 0, puis le Tome 1 **dans l'ordre** | Si le lab 1.03 (spanning tree) et 1.09 (ACL) passent sans la solution, tu peux accélérer |
| CCNA obtenu ou équivalent | L'[examen blanc 1.24](../tome-1-ccna/1.24-examen-blanc-ccna/) comme diagnostic, puis les labs du Tome 1 ratés, puis le Tome 2 | 80 points ou plus en moins de trois heures : direction le Tome 2 |
| CCNP obtenu ou ingénieur en poste | [Tickets ENARSI 2.41](../tome-2-ccnp/2.41-tickets-enarsi/) et [examen blanc 2.42](../tome-2-ccnp/2.42-examen-blanc-ccnp/) comme diagnostic, puis l'[index par blueprint](index-blueprint.md) pour combler, puis les Tomes 3 et 4 | Les tickets dans le temps imparti |
| Objectif CCIE, Tome 2 acquis | Tome 4 dans l'ordre, le Tome 3 en parallèle pour les sujets hors Cisco | Les trois sessions de dépannage (4.15 à 4.17) en moins de deux heures chacune |
| Premier poste réseau dans trois mois | Tome 1 jusqu'au lab 1.13, puis NetCorp 01 et 02, puis [M.01](../parcours-metier/m01-documenter-un-reseau/), [M.03](../parcours-metier/m03-methodologie-depannage/) et [M.05](../parcours-metier/m05-entretien-technique/) | L'entretien blanc de M.05 |

Quel que soit le point d'entrée, le [Parcours Métier](../parcours-metier/) et le [fil rouge NetCorp](../fil-rouge-netcorp/) ne se sautent pas : ce sont eux qui transforment des labs réussis en compétence de poste.

## 1. Le cycle d'un lab

```
  lire ──► prévoir ──► faire sans solution ──► vérifier ──► comparer ──► noter ──► refaire plus tard
```

1. **Lire** l'énoncé en entier, y compris les vérifications attendues et les questions d'entretien. Les vérifications disent ce que « réussi » veut dire ; les questions disent ce qu'il faut avoir compris, pas seulement tapé.
2. **Prévoir** avant de toucher au clavier : sur papier, le schéma de mémoire, le plan d'adressage, et pour chaque tâche les commandes que tu comptes utiliser et ce que tu attends comme résultat. Cinq à dix minutes. C'est l'étape que tout le monde saute, et c'est celle qui fait la différence entre configurer et comprendre.
3. **Faire sans la solution.** Bloqué ? Dans l'ordre : relis l'énoncé, regarde les sorties `show` (pas la configuration), ouvre un indice, cherche dans la documentation Cisco. La solution ne s'ouvre qu'après avoir sérieusement cherché, ou une fois le lab terminé. Fixe-toi une limite par tâche (quinze minutes, trente pour les labs du Tome 4) : au-delà, l'indice.
4. **Vérifier** chaque tâche avec les commandes de la section « Vérifications » avant de passer à la suivante. Une tâche non vérifiée n'est pas faite.
5. **Comparer** ta configuration à `configs/solution/` et ta démarche à `SOLUTION.md`. Les différences sont la matière à apprendre : pourquoi la solution fait-elle autrement ? Est-ce que ta façon marche aussi, ou marche par hasard ?
6. **Noter** dans ton [journal de lab](modeles/journal-de-lab.md) : ce qui t'a bloqué, l'erreur commise, la commande que tu ne connaissais pas, la question d'entretien ratée. Trois lignes suffisent. C'est ce journal que tu relis avant un examen ou un entretien, pas les 133 énoncés.
7. **Refaire plus tard**, à l'aveugle (topologie et énoncé seulement, sans solution ni indice), deux à quatre semaines après. Si tu le refais sans bloquer, le lab est acquis. Sinon, note-le et recommence dans un mois. Le [suivi de progression](suivi-progression.md) sert à cela, et les [défis sans énoncé](defis.md) donnent à cette reprise un livrable précis et un chronomètre.

## 2. Les questions d'entretien, à voix haute

Chaque lab se termine par des questions. Réponds-y **à voix haute, sans notes**, comme devant un recruteur, puis seulement ouvre la réponse. Parler oblige à structurer ; lire la réponse en se disant « oui, je savais » n'apprend rien.

La [banque de questions](banque-questions.md) rassemble les 645 questions du workbook, réponses repliées, et le fichier [`banque-questions.tsv`](banque-questions.tsv) s'importe dans Anki (menu *Importer*, séparateur tabulation, option « autoriser le HTML dans les champs » cochée, champs : recto, verso, étiquettes) pour une révision espacée : dix minutes par jour valent mieux que trois heures la veille de l'examen.

## 3. Le rythme

| Profil | Rythme réaliste | Durée du workbook |
|---|---|---|
| En poste, le soir et le week-end | 2 labs par semaine | Tome 1 en 3 mois, Tome 2 en 6 mois |
| En reconversion, à temps plein | 1 lab par jour, plus une demi-journée de révision par semaine | Tomes 0 à 2 en 4 mois |
| Préparation ciblée d'un examen | Les labs de l'[index par blueprint](index-blueprint.md) pour les domaines faibles, puis les examens blancs | 4 à 8 semaines |

Mieux vaut un lab par semaine, fait selon le cycle ci-dessus, que cinq labs par semaine solution ouverte. Et mieux vaut une séance de deux heures concentrée que quatre heures en regardant son téléphone : coupe les notifications, le lab est un entraînement, pas une lecture.

## 4. Les jalons

- **Fin du Tome 1** : l'[examen blanc 1.24](../tome-1-ccna/1.24-examen-blanc-ccna/) à 80 points en moins de trois heures, et les étapes NetCorp 01 et 02 réussies. Tu es prêt pour le CCNA et pour un poste de technicien réseau.
- **Fin du Tome 2** : l'[examen blanc 2.42](../tome-2-ccnp/2.42-examen-blanc-ccnp/) réussi, les [tickets ENARSI 2.41](../tome-2-ccnp/2.41-tickets-enarsi/) résolus dans le temps, NetCorp jusqu'à l'étape 07. Prêt pour l'ENCOR, l'ENARSI et un poste d'ingénieur réseau.
- **Parcours Métier** : à faire au moins une fois avant le premier entretien d'ingénieur ; les modules M.01 et M.03 sont accessibles dès la fin du Tome 1.
- **Tomes 3 et 4** : le Tome 3 élargit (constructeurs, data center, opérateur, automatisation) ; le Tome 4 prépare l'épreuve CCIE. Les trois [sessions de dépannage](../tome-4-objectif-ccie/4.15-depannage-1/) en deux heures chacune, puis l'[examen complet 4.21](../tome-4-objectif-ccie/4.21-examen-blanc-complet/), sont le vrai test.

## 5. Quand on est bloqué

1. **Lis les messages.** `show logging`, la sortie de la commande refusée, le `%` d'IOS : la plupart des blocages sont écrits à l'écran.
2. **Passe aux `show`, pas à la configuration.** `show ip interface brief`, `show ip route`, `show ip ospf neighbor`, `show interfaces trunk`, `show mac address-table` : l'état réel vaut mieux que ce qu'on croit avoir configuré.
3. **Isole.** Un ping de proche en proche, du plus près au plus loin. Un `debug` ciblé (`debug ip ospf adj`, `debug ip packet` avec une ACL), puis `undebug all`.
4. **Compare** avec un équipement qui marche, ou avec le lab précédent où la même chose fonctionnait.
5. **Cherche la différence entre ce que tu voulais et ce que tu as tapé** : `show running-config | section ospf`, `show archive config differences` (Tome 0, lab 0.02).
6. **Un indice**, puis **la solution** si vraiment rien ne vient. Mais note dans le journal ce qui t'a manqué : c'est exactement ce qu'il faudra revoir.

Le module [M.03](../parcours-metier/m03-methodologie-depannage/) détaille les méthodes de dépannage ; elles servent autant dans un lab qu'en production.

## 5 bis. Les outils de révision, et quand s'en servir

| Moment | Outil | Ce que ça apporte |
|---|---|---|
| La veille d'un lab (10 min) | la [fiche de révision](fiches/README.md) de la technologie, liée depuis l'encadré « En un coup d'œil » | l'ordre des opérations, les valeurs par défaut, ce que `show` doit afficher |
| Avant de commencer, et quand ça bloque | l'encadré **Pièges classiques** du lab | les erreurs que tout le monde fait sur cette technologie, avant de les faire |
| Quand un message `%…` apparaît | le [lexique des messages de log](messages-de-log.md) | cause probable et commande à taper |
| Chaque matin (2 min) | `python3 tools/revision.py aujourdhui mon-suivi.md` | les deux ou trois reprises dues ce jour, calculées sur tes dates et tes notes A/B/C (3 j après un C, 10 j après un B, 30 j après un A, l'intervalle double à chaque reprise réussie) |
| Avant d'attaquer un lab | la [carte des dépendances](carte-des-dependances.md) | ce qu'il suppose ; un prérequis noté C se refait d'abord |
| Sans lab sous la main | les [pannes sur papier](pannes-sur-papier.md) | vingt diagnostics sur sorties `show`, dix minutes chacun |
| Pour refaire un lab déjà réussi | `python3 tools/variante.py <lab>` | le même scénario avec d'autres adresses, VLAN et AS : plus de mémoire musculaire |
| Pour un examen blanc | `python3 tools/examen.py demarrer <lab>` | chronomètre, solution mise sous scellé, rapport de fin prérempli |
| Toutes les trois semaines | `python3 tools/revision.py durees mon-suivi.md` | tes durées réelles contre les durées prévues : recalibrer ton planning, repérer les labs à relire |
| Quand une techno est « acquise » | un [défi sans énoncé](defis.md), ou `tools/panne.py` sur un lab sain | la preuve, chronométrée |

## 6. Ce qu'il faut éviter

- **Copier-coller la solution** « pour voir si ça marche ». Ça marche. Tu n'as rien appris.
- **Sauter les vérifications** parce que « ça doit être bon ». Le CCIE se perd sur des tâches « sûrement bonnes ».
- **Ne faire que les labs qu'on aime.** La sécurité, la QoS, le multicast et l'automatisation sont ceux qu'on repousse, et ceux qui font la différence en entretien.
- **Confondre lire et savoir.** Si tu ne peux pas le refaire ni l'expliquer, tu ne le sais pas encore.
- **Travailler sans schéma.** Dessine-le de mémoire avant chaque lab et avant chaque dépannage. En examen comme en entretien, on commence par là.
- **Ignorer la documentation.** Apprendre à trouver vite une commande dans la documentation Cisco (Command Reference, Configuration Guide) est une compétence à part entière : à l'examen CCIE, c'est la seule aide autorisée.

## 7. Apprendre à plusieurs

Si tu peux, trouve un binôme : l'un applique une panne dans le lab de l'autre (les labs de tickets et de dépannage s'y prêtent), chacun explique son lab de la semaine à l'autre en cinq minutes au tableau (module M.05), et vous vous posez mutuellement les questions d'entretien. Expliquer est la meilleure façon de vérifier qu'on a compris. Sans binôme, un assistant IA peut jouer l'examinateur ou le candidat (lab 1.21), à condition de vérifier ce qu'il affirme.
