# Journal de lab

> Un fichier par tome, ou un seul pour tout le workbook : peu importe, du moment qu'il est relu. Une entrée par séance, trois à dix lignes. La partie qui compte le plus est **« À revoir »** : c'est elle qu'on relit avant un examen ou un entretien.

## Lab <n°> · <titre> · <date>

| | |
|---|---|
| **Mode** | <première fois · refait à l'aveugle · révision ciblée> |
| **Durée** | <réelle, à comparer à l'estimation du lab> |
| **Solution ouverte ?** | <non · après la tâche n · dès le début> |
| **Résultat** | <toutes les vérifications passent · bloqué sur la tâche n · score d'examen blanc> |

**Ce qui m'a bloqué, et la cause réelle**
- <ex. : adjacence OSPF bloquée en EXSTART : MTU différente sur le tunnel ; je cherchais côté authentification>

**Commandes ou notions découvertes**
- <ex. : `show ip ospf interface brief` donne l'état, le coût et le nombre de voisins par interface en une ligne>

**Erreur à ne plus refaire**
- <ex. : `shutdown` d'un seul côté pour simuler une panne : l'interface d'en face reste up dans EVE>

**Questions d'entretien ratées ou hésitantes**
- <n° et sujet ; à ajouter dans Anki si ce n'est pas déjà fait>

**À revoir**
- [ ] <refaire ce lab à l'aveugle vers le <date + 3 semaines>>
- [ ] <relire la section X du guide de configuration>

---

## Exemple rempli

## Lab 2.05 · OSPF multizone · 14 mars

| | |
|---|---|
| **Mode** | Première fois |
| **Durée** | 3 h 40 (estimé 3 h) |
| **Solution ouverte ?** | Après la tâche 6 (totalement stub) |
| **Résultat** | Toutes les vérifications passent |

**Ce qui m'a bloqué, et la cause réelle**
- La route par défaut n'apparaissait pas dans la zone totalement stub : j'avais mis `no-summary` sur un routeur interne au lieu de l'ABR. Seul l'ABR a besoin de `no-summary`.

**Commandes ou notions découvertes**
- `show ip ospf database database-summary` : compte de LSA par type et par zone, parfait pour vérifier qu'une zone stub n'a plus de type 5.

**Erreur à ne plus refaire**
- Régler `auto-cost reference-bandwidth` sur un seul routeur : coûts incohérents, chemins asymétriques.

**Questions d'entretien ratées ou hésitantes**
- Q4 (rôle du LSA de type 4) : je l'ai confondu avec le type 3.

**À revoir**
- [ ] Refaire à l'aveugle vers le 5 avril
- [ ] Relire les types de LSA avant le lab 2.06 (zones spéciales)
