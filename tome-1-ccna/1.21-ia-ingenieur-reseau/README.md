# Lab 1.21 · L'IA au service de l'ingénieur réseau : utiliser, vérifier, protéger

| | |
|---|---|
| **Niveau** | ★★☆☆☆ |
| **Durée estimée** | 2 h |
| **Blueprint** | CCNA v2.0 : 5.1 et 5.2 (intelligence artificielle et apprentissage automatique appliqués aux réseaux) |
| **Prérequis** | Labs 1.06 et 1.09 |
| **Technologies** | IA, apprentissage automatique, IA générative et grands modèles de langage, AIOps, hallucinations, revue de configuration, rédaction de requêtes (*prompts*), confidentialité et anonymisation des configurations |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : IA · apprentissage automatique · IA générative et grands modèles de langage · AIOps · hallucinations · revue de configuration · rédaction de requêtes (*prompts*) · confidentialité et anonymisation des configurations
> - **Points du blueprint** : CCNA v2.0 : 5.1 et 5.2 (intelligence artificielle et apprentissage automatique appliqués aux réseaux)
> - **Avant de commencer** : Labs 1.06 et 1.09
> - **Au programme** : 9 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 40 min · P2 ≈ 15 min · P3 ≈ 25 min · P4 ≈ 15 min · P5 ≈ 25 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Un stagiaire a demandé à un assistant IA la configuration de R3, le routeur du LAN serveurs. La réponse est bien rédigée, sûre d'elle… et le stagiaire s'apprête à la coller telle quelle. Les assistants IA font gagner beaucoup de temps aux ingénieurs réseau, à une condition : **l'ingénieur reste responsable** de ce qu'il applique. Tu vas apprendre à relire une proposition, à la tester, à mieux formuler tes demandes, et à ne jamais exposer de données sensibles.

## Objectifs

- Situer l'IA, l'apprentissage automatique et l'IA générative, et leurs usages dans les réseaux.
- Connaître les limites d'un assistant IA : hallucinations, contexte manquant, connaissances datées.
- Relire une configuration proposée avec une méthode systématique.
- Valider une proposition en lab avant toute mise en production.
- Formuler une demande précise et vérifiable.
- Anonymiser une configuration avant de la partager.

## Topologie

![Topologie du lab 1.21](topology.svg)

<!-- labgen:resources:start -->
**5 nœuds** : 1 × PC virtuel (VPCS), 3 × Routeur IOL-XE 17.15, 1 × Serveur simulé (IOL-XE)  
**RAM estimée** : ~2.4 Go · Fichier EVE : [`eve/Lab-1-21-IA.zip`](eve/Lab-1-21-IA.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **PC1** | eth0 | `192.168.1.10/24` | R1 e0/0 |
| **R1** | Ethernet0/0 | `192.168.1.254/24` | PC1 eth0 |
| **R1** | Ethernet0/1 | `10.1.2.1/24` | R2 e0/1 |
| **R1** | Loopback0 | `10.255.0.1/32` | Router-ID |
| **R2** | Ethernet0/1 | `10.1.2.2/24` | R1 e0/1 |
| **R2** | Ethernet0/2 | `10.2.3.2/24` | R3 e0/1 |
| **R2** | Loopback0 | `10.255.0.2/32` | Router-ID |
| **R3** | Ethernet0/0 | `192.168.3.254/24` | SRV1 e0/0 |
| **R3** | Ethernet0/1 | `10.2.3.3/24` | R2 e0/2 |
| **R3** | Loopback0 | `10.255.0.3/32` | Router-ID |
| **SRV1** | Ethernet0/0 | `192.168.3.10/24` | R3 e0/0 |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-1-21-IA.zip` et démarre tous les nœuds.
2. R1 et R2 sont configurés et échangent leurs routes en OSPF. R3 n'a que ses adresses. **SRV1** est un serveur web (HTTP) qui accepte aussi Telnet.
3. La proposition de l'assistant est dans [`proposition-ia.md`](proposition-ia.md).

## Règles

- Conventions du workbook : router-ID = Loopback0, pas de route statique là où OSPF suffit.
- Mot de passe privilégié : `Enable!Lab`, stocké en scrypt.

## Tâches

### Partie 1 : notions (papier)

**Tâche 1.** Explique en une phrase chacun de ces termes, et comment ils s'emboîtent : intelligence artificielle, apprentissage automatique (*machine learning*), apprentissage profond, IA générative, grand modèle de langage (LLM).

**Tâche 2.** Pour chacun de ces usages dans un réseau, indique s'il relève plutôt de l'**apprentissage automatique classique** (prédire, classer, détecter) ou de l'**IA générative** (produire du texte ou du code) :
1. détecter un comportement anormal du trafic sur un lien ;
2. rédiger un premier jet de configuration à partir d'une demande ;
3. prévoir la saturation d'un lien dans trois mois ;
4. résumer mille lignes de journaux en quelques phrases ;
5. regrouper les tickets d'incident similaires ;
6. expliquer une sortie de `show` à un débutant.

**Tâche 3.** Qu'est-ce qu'une **hallucination** ? Cite quatre autres limites ou risques d'un assistant IA pour un ingénieur réseau.

### Partie 2 : relire avant d'appliquer

**Tâche 4.** Sans rien appliquer, relis [`proposition-ia.md`](proposition-ia.md) avec cette grille, et note chaque problème :

| Question | |
|---|---|
| Chaque commande existe-t-elle, avec cette syntaxe, sur cette plateforme ? | |
| La configuration fait-elle **ce qui a été demandé**, ni plus, ni moins ? | |
| Respecte-t-elle nos conventions et nos règles ? | |
| Introduit-elle un risque de sécurité ? | |
| Peut-elle casser autre chose (effets de bord) ? | |
| Le texte qui l'accompagne est-il exact ? | |

### Partie 3 : tester en lab

**Tâche 5.** Applique la proposition **telle quelle** sur R3, comme l'aurait fait le stagiaire. Note les messages d'erreur. Puis vérifie :
- l'adjacence OSPF entre R2 et R3 ;
- depuis PC1 : le ping vers SRV1, le port 80 (`ping 192.168.3.10 -P 6 -p 80`) et le port 23.

**Tâche 6.** Corrige R3 jusqu'à obtenir exactement le comportement demandé : OSPF avec R2, LAN serveurs passif, vers SRV1 seulement HTTP et ping (Telnet refusé), *enable secret* en scrypt, et rien de plus. Retire tout ce qui n'a pas été demandé.

### Partie 4 : mieux demander

**Tâche 7.** Réécris la demande du stagiaire pour obtenir une meilleure réponse. Ta demande doit préciser : la plateforme et sa version, l'état actuel (configuration de R3 et du voisin), les conventions à respecter, les contraintes de sécurité, ce qui est **interdit**, et le format attendu (configuration commentée **et** commandes de vérification avec le résultat attendu).

### Partie 5 : protéger les données

**Tâche 8.** Avant de coller une configuration dans un assistant public, il faut en retirer les secrets. Écris un petit script `sed` qui masque, dans un fichier de configuration : les *secret* et *password*, les communautés SNMP, les clés (RADIUS, TACACS+, VPN), les identifiants dans les URL, et le nom d'hôte. Teste-le sur la configuration de R1 du lab 1.10 ou du lab 1.16. Que ne masque-t-il pas, et qui pourrait encore poser problème ?

**Tâche 9.** Sauvegarde R3.

<!-- labgen:pieges:start -->

<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Vérification | Résultat attendu |
|---|---|
| `show ip ospf neighbor` sur R3 | R2 (`10.255.0.2`) en `FULL` sur `Ethernet0/1` |
| `show ip route ospf` sur R1 | `192.168.3.0/24` via R2 |
| Depuis PC1 : `ping 192.168.3.10` | Réponses |
| Depuis PC1 : `ping 192.168.3.10 -P 6 -p 80` | `Connect 80@192.168.3.10` |
| Depuis PC1 : `ping 192.168.3.10 -P 6 -p 23` | Refusé par R3 (ICMP *administratively prohibited*) |
| `show running-config \| include snmp\|enable\|ip route` sur R3 | `enable secret 9 …` uniquement |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip ospf neighbor` sur R3 → R2 (`10.255.0.2`) en `FULL` sur `Ethernet0/1`
> - [ ] `show ip route ospf` sur R1 → `192.168.3.0/24` via R2
> - [ ] Depuis PC1 : `ping 192.168.3.10` → Réponses
> - [ ] Depuis PC1 : `ping 192.168.3.10 -P 6 -p 80` → `Connect 80@192.168.3.10`
> - [ ] Depuis PC1 : `ping 192.168.3.10 -P 6 -p 23` → Refusé par R3 (ICMP *administratively prohibited*)
> - [ ] ip route` sur R3 → `enable secret 9 …` uniquement
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : IA · apprentissage automatique · IA générative et grands modèles de langage · AIOps · hallucinations · revue de configuration · rédaction de requêtes (*prompts*) · confidentialité et anonymisation des configurations.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 4 : où chercher</summary>

Regarde de près : une commande d'interface qui « a l'air » juste, ce que rend passif `passive-interface default`, la commande `network` (masque ou masque générique ?), le port du service web demandé, l'endroit où l'ACL est appliquée (que passe-t-il d'autre sur cette interface ?), et tout ce qui n'était pas dans la demande.
</details>

<details>
<summary>Tâche 6 : où placer l'ACL ?</summary>

L'ACL doit protéger le LAN serveurs, sans gêner OSPF sur le lien vers R2. Une ACL **sortante** sur l'interface du LAN serveurs ne voit que le trafic qui va vers les serveurs.
</details>

<details>
<summary>Tâche 8 : expressions régulières avec sed</summary>

`sed -E 's/(secret|password)( [0-9])? .*/\1 <MASQUE>/'` remplace tout ce qui suit `secret` ou `password`. Une solution complète : [`anonymiser.sh`](configs/solution/anonymiser.sh).
</details>

## Pour aller plus loin

- Demande à un assistant IA la configuration de la tâche 6 avec ta demande de la tâche 7, puis applique ta grille de relecture à sa réponse.
- Les plateformes de supervision modernes intègrent de l'apprentissage automatique : détection de comportements anormaux, prévisions de capacité, analyse de l'expérience des utilisateurs. Renseigne-toi sur les fonctions d'assurance des contrôleurs de ton constructeur.
- Relis la politique de ton entreprise sur l'usage des IA : quelles données peut-on y envoyer ?

## Questions d'entretien

1. Quelle est la différence entre l'apprentissage automatique et l'IA générative ?
2. Donnez deux exemples concrets d'usage de l'IA dans l'exploitation d'un réseau.
3. Un assistant IA vous propose une configuration : que faites-vous avant de l'appliquer ?
4. Qu'est-ce qu'une hallucination ? Comment s'en protéger ?
5. Quelles données ne doit-on jamais envoyer à un assistant IA public ?
6. L'IA va-t-elle remplacer les ingénieurs réseau ?

## Solution

[SOLUTION.md](SOLUTION.md), la [configuration corrigée de R3](configs/solution/R3.cfg) et le script [`anonymiser.sh`](configs/solution/anonymiser.sh).
