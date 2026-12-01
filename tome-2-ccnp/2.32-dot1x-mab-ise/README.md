# Lab 2.32 · Contrôle d'accès au réseau : 802.1X, MAB et VLAN dynamiques avec ISE

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 4 h |
| **Blueprint** | ENCOR v1.2 5.1.b (AAA) et 5.4 (sécurité des terminaux) ; contrôle d'accès du CCIE EI |
| **Prérequis** | Lab 2.31 (ISE installé et configuré) |
| **Technologies** | 802.1X (EAPOL, PEAP-MSCHAPv2), MAB, `authentication order` et `priority`, VLAN dynamiques (attributs RADIUS de tunnel), profils d'autorisation, groupes d'*endpoints*, *policy sets* d'accès au réseau, *Live Sessions*, changement d'autorisation (CoA), supplicant NetworkManager |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : 802.1X (EAPOL, PEAP-MSCHAPv2) · MAB · `authentication order` et `priority` · VLAN dynamiques (attributs RADIUS de tunnel) · profils d'autorisation · groupes d'*endpoints* · *policy sets* d'accès au réseau · *Live Sessions* · changement d'autorisation (CoA) · supplicant NetworkManager
> - **Points du blueprint** : ENCOR v1.2 5.1.b (AAA) et 5.4 (sécurité des terminaux) ; contrôle d'accès du CCIE EI
> - **Avant de commencer** : Lab 2.31 (ISE installé et configuré)
> - **Au programme** : 11 tâches, 7 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 45 min · P2 ≈ 1 h 05 · P3 ≈ 1 h 05 · P4 ≈ 1 h 05 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Accès sécurisé et AAA](../../docs/fiches/aaa.md) · [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [Pratiques métier](../../docs/fiches/depannage.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Aujourd'hui, n'importe qui peut brancher un ordinateur sur une prise de NetCorp et se retrouver dans le VLAN des utilisateurs. La direction veut que :

- les postes des employés s'authentifient (802.1X) et arrivent dans le **VLAN 10** ;
- les imprimantes, qui ne savent pas faire de 802.1X, soient reconnues par leur adresse MAC (MAB) et placées dans le **VLAN 20** ;
- tout équipement inconnu soit isolé dans le **VLAN 66** (quarantaine).

Ce lab part de l'état final du lab 2.31 (ISE installé, SW1 et R1 administrés par TACACS+, SW1 déclaré avec sa clé RADIUS).

## Objectifs

- Configurer un switch pour 802.1X et MAB, avec CoA.
- Construire dans ISE une politique d'accès au réseau : authentification, autorisation, VLAN dynamiques.
- Configurer un supplicant Linux.
- Suivre et dépanner les sessions des deux côtés.
- Changer l'autorisation d'un équipement connecté avec un CoA.

## Topologie

![Topologie du lab 2.32](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 2 × Linux Lubuntu 20.04 (bureau), 2 × PC virtuel (VPCS), 1 × Cisco ISE 3.4 (évaluation), 1 × Switch IOL-L2-XE 17.15, 1 × Routeur IOL-XE 17.15  
**RAM estimée** : ~20.1 Go · Fichier EVE : [`eve/Lab-2-32-Dot1X-MAB.zip`](eve/Lab-2-32-Dot1X-MAB.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **LNX2** | e0 | - | SW1 e1/0 |
| **PRN1** | eth0 | - | SW1 e1/1 |
| **PC3** | eth0 | - | SW1 e1/2 |
| **LNX1** | e0 | `10.0.99.20/24` | SW1 e0/2 |
| **LNX1** | e1 | - | INTERNET (réseau) |
| **ISE1** | GigabitEthernet0 | `10.0.99.30/24` | SW1 e0/1 |
| **SW1** | Ethernet0/0 | - | R1 e0/0 |
| **SW1** | Ethernet0/1 | - | ISE1 Gi0 |
| **SW1** | Ethernet0/2 | - | LNX1 e0 |
| **SW1** | Ethernet1/0 | - | LNX2 e0 |
| **SW1** | Ethernet1/1 | - | PRN1 eth0 |
| **SW1** | Ethernet1/2 | - | PC3 eth0 |
| **SW1** | Vlan99 | `10.0.99.11/24` | Gestion |
| **R1** | Ethernet0/0 | - | SW1 e0/0 |
| **R1** | Ethernet0/0.10 | `10.1.10.254/24` | VLAN 10 UTILISATEURS |
| **R1** | Ethernet0/0.20 | `10.1.20.254/24` | VLAN 20 IMPRIMANTES |
| **R1** | Ethernet0/0.66 | `10.1.66.254/24` | VLAN 66 QUARANTAINE |
| **R1** | Ethernet0/0.99 | `10.0.99.1/24` | VLAN 99 GESTION |
<!-- labgen:addressing:end -->

| VLAN | Rôle | Réseau (DHCP par R1) |
|---|---|---|
| 10 | Employés | `10.1.10.0/24` |
| 20 | Imprimantes | `10.1.20.0/24` |
| 66 | Quarantaine | `10.1.66.0/24` |
| 99 | Gestion | `10.0.99.0/24` |

## Mise en place

1. Importe `eve/Lab-2-32-Dot1X-MAB.zip`. ISE1 doit être celui du lab 2.31 : réutilise son disque, ou restaure la sauvegarde de la tâche 13 du lab 2.31 sur une nouvelle installation.
2. Prépare LNX1 comme au lab 2.31 ([script](configs/solution/LNX1/preparation-lnx1.sh)).
3. **Trames 802.1X dans EVE-NG.** Les ponts Linux qui relient les nœuds ne transmettent pas, par défaut, les trames EAPOL (adresse `01:80:c2:00:00:03`). Après avoir démarré le lab, sur le serveur EVE (en `root`) :

   ```
   for f in /sys/class/net/*/bridge/group_fwd_mask; do echo 8 > "$f"; done
   ```

   À refaire après chaque démarrage du lab. Pour vérifier : `tcpdump -ni <interface> ether proto 0x888e` sur l'interface du lien LNX2–SW1.
4. Aujourd'hui, les ports `Ethernet1/0` à `1/2` de SW1 sont dans le VLAN 10, sans contrôle.

## Règles

| Élément | Valeur |
|---|---|
| Employés | Groupe d'utilisateurs `EMPLOYES` ; utilisateur `claire` / `Claire!2026` ; 802.1X PEAP-MSCHAPv2 ; VLAN 10 |
| Imprimantes | Groupe d'*endpoints* `IMPRIMANTES` (adresse MAC de PRN1) ; MAB ; VLAN 20 |
| Inconnus | MAB sans correspondance ; VLAN 66 |
| Ports d'accès | 802.1X d'abord, puis MAB ; VLAN par défaut 66 ; réauthentification selon ISE ; un seul équipement par port |
| CoA | ISE peut modifier les sessions (clé `Radius!2026`) |
| Politique ISE | *Policy set* `NetCorp-Acces-Lyon` (équipements de Lyon), au-dessus du *policy set* `Default` |

## Tâches

### Partie 1 : le switch

**Tâche 1.** Sur SW1, ajoute les listes AAA pour 802.1X (authentification, autorisation réseau, *accounting*), le client CoA (ISE), active 802.1X globalement, et ajoute les attributs RADIUS recommandés (adresse IP du client dans les requêtes, attributs de session dans l'*accounting*).

**Tâche 2.** Configure les ports `Ethernet1/0` à `1/2` selon les règles. N'active pas encore le contrôle sur `Ethernet1/0` si tu veux observer LNX2 avant/après. Que montre `show authentication sessions` tant qu'ISE n'est pas configuré ?

### Partie 2 : la politique dans ISE

**Tâche 3.** Crée le groupe `EMPLOYES` et l'utilisateur `claire`. Crée le groupe d'*endpoints* `IMPRIMANTES` et déclares-y PRN1 par son adresse MAC (`show ip` dans la console de PRN1).

**Tâche 4.** Crée trois profils d'autorisation, `AP-VLAN10-EMPLOYES`, `AP-VLAN20-IMPRIMANTES` et `AP-VLAN66-QUARANTAINE` (*Policy > Policy Elements > Results > Authorization > Authorization Profiles*). Quels attributs RADIUS chacun renvoie-t-il ?

**Tâche 5.** Crée le *policy set* `NetCorp-Acces-Lyon` : authentification 802.1X par les utilisateurs internes, MAB par les *endpoints* internes (en continuant si l'*endpoint* est inconnu) ; autorisation : employés, imprimantes, inconnus en MAB, refus par défaut.

### Partie 3 : les tests

**Tâche 6.** Sur LNX2, configure la connexion 802.1X ([script](configs/solution/LNX2/connexion-8021x.sh)). Vérifie sur SW1 (`show authentication sessions interface Ethernet1/0 details`), dans ISE (*Operations > RADIUS > Live Logs*) et sur LNX2 (adresse IP obtenue).

**Tâche 7.** Sur PRN1, puis sur PC3, demande une adresse (`ip dhcp`). Combien de temps faut-il avant que MAB démarre ? Pourquoi ? Dans quel VLAN arrive chacun ?

**Tâche 8.** Sur LNX2, change le mot de passe de la connexion pour un mauvais. Que montrent ISE et SW1 ? Remets le bon.

### Partie 4 : changer d'avis à chaud

**Tâche 9.** PC3 est en fait une nouvelle imprimante. Ajoute-la au groupe `IMPRIMANTES`. Que se passe-t-il sur SW1 ? Déclenche une réauthentification depuis ISE (*Operations > RADIUS > Live Sessions*, action *CoA*). Vérifie le nouveau VLAN, et redemande une adresse sur PC3.

**Tâche 10.** *(Papier)* Pourquoi le CoA est-il indispensable dans une architecture de contrôle d'accès ? Quel port UDP utilise-t-il, dans quel sens ?

**Tâche 11.** *(Papier)* Les déploiements 802.1X se font par étapes : mode surveillance (*monitor*), mode à impact limité (*low impact*), mode fermé (*closed*). Que fait chacun, et pourquoi ne pas passer directement en mode fermé ? Qu'aurait changé `authentication host-mode multi-auth` ou `multi-domain` ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Accès sécurisé et AAA** ([fiche](../../docs/fiches/aaa.md))
>   - SSH exige `hostname` + `ip domain-name` **avant** `crypto key generate rsa modulus 2048`, puis `login local` et `transport input ssh` sur les lignes VTY.
>   - `aaa new-model` change immédiatement l'authentification de **toutes** les lignes : garde une session ouverte et prépare `aaa authentication login default local` avant de le taper.
>   - La liste de méthodes `group tacacs+ local` ne bascule sur `local` que si le serveur est **injoignable**, pas si le mot de passe est refusé : un mauvais secret partagé = plus personne ne rentre.
>   - `enable secret` est hashé, `enable password` ne l'est pas ; et `service password-encryption` (type 7) se décode en une seconde : utilise les types 8 ou 9 (`algorithm-type scrypt`).
>   - 802.1X sur un port : `authentication port-control auto` **et** `dot1x pae authenticator` ; l'un sans l'autre ne fait rien. Et le port doit être en `access`, jamais en trunk.
>   - Avec MAB, l'adresse MAC est envoyée comme nom d'utilisateur **et** mot de passe en minuscules sans séparateur (`aabbccddeeff`) : vérifie le format attendu côté serveur.
>   - Testez `test aaa group radius utilisateur motdepasse new-code` avant de brancher un vrai port : il dit si le secret partagé et la route de retour sont bons.
> - **VLAN et trunks** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Un port en `switchport mode dynamic auto` des deux côtés ne formera **jamais** de trunk : au moins un côté doit être `desirable` ou `trunk`. Vérifie avec `show interfaces trunk`, pas seulement `show vlan`.
>   - Le VLAN natif doit être identique aux deux extrémités d'un trunk (`%CDP-4-NATIVE_VLAN_MISMATCH`) ; sinon le trafic non étiqueté change de VLAN en silence.
>   - Un VLAN qui n'existe pas dans la base du switch n'est pas transporté même s'il est autorisé sur le trunk : `show vlan brief` avant `show interfaces trunk`.
>   - `switchport trunk allowed vlan 10` **remplace** la liste ; pour ajouter, c'est `allowed vlan add 10`. Erreur classique qui coupe tous les autres VLAN.
> - **Pratiques métier** ([fiche](../../docs/fiches/depannage.md))
>   - Un schéma sans date ni version n'est pas une documentation : indique la source de vérité (NetBox, Git) et la date de dernière vérification sur le terrain.
>   - Une MOP sans **critères de succès mesurables** et sans point de non-retour ne permet ni de décider de continuer ni de décider de revenir en arrière.
>   - Documenter après coup : la moitié des informations sont oubliées en 48 h ; le journal se remplit pendant l'intervention, pas le lendemain.
>   - Une sortie d'IA ou de forum se **vérifie** sur un lab avant la production : les commandes inventées (ou d'une autre plateforme) ont une syntaxe plausible et ne fonctionnent pas.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande ou écran | Résultat attendu |
|---|---|
| `show authentication sessions` (SW1) | `Et1/0` en `dot1x`, `Et1/1` et `Et1/2` en `mab`, tous `Auth` |
| `show authentication sessions interface Ethernet1/0 details` (SW1) | `User-Name: claire`, `Vlan: 10`, `dot1x Authc Success` |
| `show authentication sessions interface Ethernet1/1 details` (SW1) | `Vlan: 20`, `mab Authc Success` |
| `ip -br addr show ens3` (LNX2) | Adresse dans `10.1.10.0/24` |
| `show ip` (PRN1 puis PC3) | Adresses dans `10.1.20.0/24` puis `10.1.66.0/24` |
| *Operations > RADIUS > Live Logs* | Règles `Employes`, `Imprimantes`, `Inconnus` |
| Après le CoA (PC3) | `Vlan: 20` |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show authentication sessions` (SW1) → `Et1/0` en `dot1x`, `Et1/1` et `Et1/2` en `mab`, tous `Auth`
> - [ ] `show authentication sessions interface Ethernet1/0 details` (SW1) → `User-Name: claire`, `Vlan: 10`, `dot1x Authc Success`
> - [ ] `show authentication sessions interface Ethernet1/1 details` (SW1) → `Vlan: 20`, `mab Authc Success`
> - [ ] `ip -br addr show ens3` (LNX2) → Adresse dans `10.1.10.0/24`
> - [ ] `show ip` (PRN1 puis PC3) → Adresses dans `10.1.20.0/24` puis `10.1.66.0/24`
> - [ ] *Operations > RADIUS > Live Logs* → Règles `Employes`, `Imprimantes`, `Inconnus`
> - [ ] Après le CoA (PC3) → `Vlan: 20`
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : 802.1X (EAPOL, PEAP-MSCHAPv2) · MAB · `authentication order` et `priority` · VLAN dynamiques (attributs RADIUS de tunnel) · profils d'autorisation · groupes d'*endpoints* · *policy sets* d'accès au réseau · *Live Sessions* · changement d'autorisation (CoA) · supplicant NetworkManager.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 4 : un VLAN en RADIUS</summary>

Trois attributs standard : `Tunnel-Type = VLAN`, `Tunnel-Medium-Type = 802`, `Tunnel-Private-Group-ID = <numéro ou nom du VLAN>`. Dans ISE, la tâche courante *VLAN* les ajoute.
</details>

<details>
<summary>Tâche 7 : le délai de MAB</summary>

Le switch commence toujours par 802.1X : il envoie des requêtes EAPOL toutes les `tx-period` secondes, et ne passe à MAB qu'après plusieurs essais sans réponse.
</details>

## Pour aller plus loin

- Ajoute une ACL téléchargeable (dACL) aux employés, puis passe le port en mode à impact limité.
- Authentifie les postes par certificat (EAP-TLS) avec une autorité interne.
- Active le profilage d'ISE (sondes DHCP et RADIUS) pour reconnaître les imprimantes sans saisir leur adresse MAC.
- Convertis la configuration en IBNS 2.0 (`authentication convert-to new-style`) et lis les `policy-map type control subscriber` générées.

## Questions d'entretien

1. Quels sont les trois rôles de 802.1X ? Quel protocole entre chacun ?
2. Différence entre PEAP et EAP-TLS ?
3. Qu'est-ce que MAB, et pourquoi est-ce une authentification faible ?
4. Comment ISE place-t-il un poste dans un VLAN ?
5. Qu'est-ce qu'un CoA ?
6. Comment dépannes-tu un poste qui n'arrive pas à se connecter ?

## Solution

[SOLUTION.md](SOLUTION.md), la configuration de [SW1](configs/solution/SW1.cfg) et le script de [LNX2](configs/solution/LNX2/connexion-8021x.sh).
