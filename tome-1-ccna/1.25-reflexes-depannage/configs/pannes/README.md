# Les dix pannes

Un fichier par panne : la première ligne dit **sur quel équipement** le coller (en mode configuration, `configure terminal`), la deuxième donne le **signalement** tel qu'un utilisateur le ferait. Ne lis pas le reste : c'est la panne.

Pour ne pas te voir toi-même l'injecter, affiche uniquement les deux premières lignes :

```bash
head -2 configs/pannes/panne-07.txt
```

puis colle le fichier **sans le regarder** (copie dans le presse-papiers depuis un éditeur fermé aussitôt, ou demande à quelqu'un). Le chronomètre part quand le signalement est lu.

Ordre conseillé : au hasard. `ls configs/pannes/panne-*.txt | shuf | head -1` en tire une.
