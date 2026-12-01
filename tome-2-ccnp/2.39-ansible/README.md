# Lab 2.39 · Ansible pour le réseau : inventaire, coffre-fort, modules de ressources et idempotence

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 4 h |
| **Blueprint** | ENCOR v1.2 6.7 (outils d'orchestration avec et sans agent) ; base des labs 3.21 et 3.22 |
| **Prérequis** | Lab 1.20 (premiers pas avec Ansible), lab 2.37 (Python et Netmiko) |
| **Technologies** | Ansible (contrôleur sur Ubuntu 24.04), collections `cisco.ios` et `ansible.netcommon`, connexion `network_cli`, inventaire YAML, `group_vars` et `host_vars`, Ansible Vault, `ios_facts` et ressources réseau, modules de ressources (`ios_vlans`, `ios_l2_interfaces`), `ios_config` (`parents`, `lines`, `backup`, `save_when`), `ios_banner`, rôles, boucles, `--check` et `--diff`, idempotence, `assert`, `ios_ping` |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Ansible (contrôleur sur Ubuntu 24.04) · collections `cisco.ios` et `ansible.netcommon` · connexion `network_cli` · inventaire YAML · `group_vars` et `host_vars` · Ansible Vault · `ios_facts` et ressources réseau · modules de ressources (`ios_vlans`, `ios_l2_interfaces`) · `ios_config` (`parents`, `lines`, `backup`, `save_when`) · `ios_banner` · rôles · boucles · `--check` et `--diff` · idempotence · `assert` · `ios_ping`
> - **Points du blueprint** : ENCOR v1.2 6.7 (outils d'orchestration avec et sans agent) ; base des labs 3.21 et 3.22
> - **Avant de commencer** : Lab 1.20 (premiers pas avec Ansible), lab 2.37 (Python et Netmiko)
> - **Au programme** : 11 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 05 · P2 ≈ 45 min · P3 ≈ 1 h 05 · P4 ≈ 1 h 05 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Automatisation](../../docs/fiches/automatisation.md) · [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le lab 2.37 a montré qu'on peut tout scripter en Python, mais chaque script réinvente la connexion, les boucles, la gestion des erreurs et le mode simulation. **Ansible** fournit tout cela, et décrit l'**état voulu** plutôt que les commandes à taper. L'équipe l'adopte pour deux chantiers :

1. ouvrir les VLAN utilisateurs et imprimantes de l'agence 3 (SW1 et R3) ;
2. appliquer et maintenir le standard NetCorp (celui du lab 2.37) sur tout le parc.

Le parc démarre dans l'état final du lab 2.37.

## Objectifs

- Organiser un projet Ansible : inventaire, variables par groupe et par équipement, rôles.
- Protéger les secrets avec Ansible Vault.
- Utiliser les modules de ressources et `ios_config`, et vérifier l'idempotence.
- Prévisualiser une modification (`--check --diff`) avant de l'appliquer.
- Vérifier automatiquement le résultat.

## Topologie

![Topologie du lab 2.39](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 1 × Ubuntu Server 24.04, 3 × Routeur IOL-XE 17.15, 1 × Switch IOL-L2-XE 17.15, 2 × PC virtuel (VPCS)  
**RAM estimée** : ~3.5 Go · Fichier EVE : [`eve/Lab-2-39-Ansible.zip`](eve/Lab-2-39-Ansible.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **ANSIBLE** | e0 | `10.0.99.20/24` | R1 e0/0 |
| **ANSIBLE** | e1 | - | INTERNET (réseau) |
| **R1** | Ethernet0/0 | `10.0.99.254/24` | ANSIBLE e0 |
| **R1** | Ethernet0/1 | `10.0.12.1/30` | R2 e0/0 |
| **R1** | Ethernet0/2 | `10.0.13.1/30` | R3 e0/0 |
| **R1** | Loopback0 | `10.255.0.1/32` | Administration |
| **R2** | Ethernet0/0 | `10.0.12.2/30` | R1 e0/1 |
| **R2** | Loopback0 | `10.255.0.2/32` | Administration |
| **R3** | Ethernet0/0 | `10.0.13.2/30` | R1 e0/2 |
| **R3** | Ethernet0/1 | `10.3.99.254/24` | SW1 e0/0 |
| **R3** | Ethernet0/1.10 | `10.3.10.254/24` | VLAN 10 (déployé par Ansible) |
| **R3** | Ethernet0/1.20 | `10.3.20.254/24` | VLAN 20 (déployé par Ansible) |
| **R3** | Loopback0 | `10.255.0.3/32` | Administration |
| **SW1** | Ethernet0/0 | - | R3 e0/1 |
| **SW1** | Ethernet0/1 | - | PC31 eth0 |
| **SW1** | Ethernet0/2 | - | PC32 eth0 |
| **SW1** | Vlan99 | `10.3.99.11/24` | Administration |
| **PC31** | eth0 | - | SW1 e0/1 |
| **PC32** | eth0 | - | SW1 e0/2 |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-2-39-Ansible.zip` et démarre tous les nœuds. ANSIBLE est un Ubuntu Server 24.04 (console texte).
2. Sur R1, R2, R3 et SW1, génère la clé SSH si ce n'est pas déjà fait : `crypto key generate rsa general-keys modulus 2048`.
3. Sur ANSIBLE, lance le script [`preparation-ansible.sh`](configs/solution/ANSIBLE/preparation-ansible.sh) (réseau par netplan, Ansible et la collection `cisco.ios`). Si les interfaces ne s'appellent pas `ens3` et `ens4` (`ip -br link`), adapte-le.

## Règles

- Le projet vit dans un dossier `netcorp-ansible` (modèle complet : [`configs/solution/ANSIBLE/netcorp-ansible/`](configs/solution/ANSIBLE/netcorp-ansible/)).
- Aucun mot de passe en clair : il est dans `group_vars/all/vault.yml`, chiffré par Ansible Vault.
- Toute modification se prévisualise d'abord avec `--check --diff`, et se fait après une sauvegarde.
- Agence 3 : VLAN 10 `UTILISATEURS` (`10.3.10.0/24`) sur `Ethernet0/1` de SW1, VLAN 20 `IMPRIMANTES` (`10.3.20.0/24`) sur `Ethernet0/2` ; passerelles `.254` sur des sous-interfaces de R3, qui sert aussi le DHCP ; le VLAN 99 reste natif sur la liaison R3–SW1.

## Tâches

### Partie 1 : le projet

**Tâche 1.** Crée `ansible.cfg` (inventaire, pas de vérification de clé d'hôte, sortie lisible) et `inventaire.yml` avec les groupes `routeurs` et `switchs`. Vérifie avec `ansible-inventory --graph`.

**Tâche 2.** Crée `group_vars/all/main.yml` (connexion `network_cli`, système `cisco.ios.ios`, utilisateur, variables du standard) et le coffre-fort `group_vars/all/vault.yml`, chiffré avec `ansible-vault encrypt`. Que contient le fichier une fois chiffré ? Comment le modifier ensuite ?

**Tâche 3.** Teste la connexion : `ansible all -m cisco.ios.ios_command -a "commands='show clock'" --ask-vault-pass`. Pourquoi n'a-t-on rien installé sur les équipements ?

### Partie 2 : lire avant d'écrire

**Tâche 4.** Écris `01_faits.yml` : faits de chaque équipement (nom, version) et ressources des interfaces L3, exportés en JSON dans `faits/`. Compare avec l'inventaire Python du lab 2.37.

**Tâche 5.** Écris `02_sauvegarde.yml` avec l'option `backup` d'`ios_config`. Lance-le.

### Partie 3 : l'agence 3

**Tâche 6.** Écris la première partie de `03_agence3.yml` pour SW1 : les VLAN avec `ios_vlans`, les ports d'accès et la liaison montante avec `ios_l2_interfaces`. Les VLAN viennent de `host_vars/SW1.yml`. Lance-le d'abord avec `--check --diff`. Pourquoi la liaison montante est-elle la modification la plus risquée ?

**Tâche 7.** Écris la seconde partie pour R3 : sous-interfaces, adresses exclues et étendues DHCP, par une **boucle** sur `vlans_routes` (`host_vars/R3.yml`). Applique. Sur PC31 et PC32, `ip dhcp` : quelles adresses ?

**Tâche 8.** Relance `03_agence3.yml`. Que vaut `changed` ? Qu'est-ce que l'idempotence, et pourquoi est-ce si important ?

### Partie 4 : le standard et la vérification

**Tâche 9.** Écris le rôle `standard` (bannière, chiffrement des mots de passe, Syslog, NTP selon `ntp_maitre`, SSH et ACL sur les VTY) et `04_standard.yml`. Supprime la bannière de R2 à la main, puis lance `ansible-playbook 04_standard.yml --check --diff`. Que montre-t-il ? Applique, puis relance : combien de modifications ?

**Tâche 10.** Écris `05_verification.yml` : nombre de voisins OSPF `FULL` comparé à `voisins_ospf` (avec `assert`), et *ping* du cœur depuis chaque nouvelle passerelle de R3.

**Tâche 11.** *(Papier)* Compare Ansible avec Puppet, Chef et SaltStack : agent ou non, modèle *push* ou *pull*, langage. Pourquoi Ansible domine-t-il dans le réseau ? Que t'apporterait AWX (ou Ansible Automation Platform) ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Automatisation** ([fiche](../../docs/fiches/automatisation.md))
>   - RESTCONF/NETCONF exigent `ip http secure-server`, `restconf` / `netconf-yang`, un utilisateur **privilège 15** et `aaa authorization exec default local` : l'authentification seule donne un 401 ou un 403 sans détail.
>   - Un *playbook* qui réapplique une configuration n'est idempotent que s'il compare l'état : `ios_config` avec `lines` est idempotent, `ios_command` ne l'est jamais ; `changed` à chaque passage = quelque chose cloche (souvent l'ordre ou les abréviations IOS).
>   - Netmiko : `send_config_set` ne fait pas de `write memory` ; et une commande qui pose une question (`crypto key generate`, `reload`) bloque la lecture sans `expect_string`.
>   - Ne mets **jamais** un secret dans le dépôt : `ansible-vault`, variables d'environnement, `.env` ignoré par Git. Un mot de passe de lab commité sera copié un jour dans une prod.
>   - JSON n'accepte ni commentaires ni virgule finale ; YAML est sensible à l'indentation et `yes`/`no`/`on` sont des booléens (`description: yes` devient `True`) : guillemets dès qu'il y a un doute.
>   - Sur IOS XE, le modèle YANG natif (`Cisco-IOS-XE-native`) change entre versions : un script écrit pour 17.3 peut casser en 17.9 ; valide avec `yang-explorer`/`pyang` et préfère OpenConfig quand il couvre le besoin.
>   - EEM : un applet déclenché par Syslog qui génère lui-même un message Syslog correspondant boucle ; et `action … cli command` a besoin de `enable` puis `configure terminal` explicites.
> - **Linux, Wireshark et virtualisation** ([fiche](../../docs/fiches/outils.md))
>   - Dans EVE-NG, un nœud redémarré **perd** sa configuration si tu n'as pas fait `write memory` (startup-config) ; et *Export CFG* ne capture que la startup : les deux étapes sont nécessaires.
>   - Un filtre d'affichage Wireshark (`ip.addr==`) n'est pas un filtre de capture (`host`) : le premier masque, le second ne capture pas ; en dépannage de volume, capture tout puis filtre.
>   - `ip addr add` et `ip route add` sous Linux ne survivent pas au redémarrage ; passe par Netplan/NetworkManager/`/etc/network/interfaces` dès que c'est définitif.
>   - Un conteneur Docker en réseau `bridge` est derrière un NAT : il sort mais n'est joignable qu'avec `-p` ; en `host`, il partage la pile réseau de la VM (et ses ports).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande (sur ANSIBLE, dans `netcorp-ansible`) | Résultat attendu |
|---|---|
| `ansible-inventory --graph` | `routeurs` (R1, R2, R3) et `switchs` (SW1) |
| `head -1 group_vars/all/vault.yml` | `$ANSIBLE_VAULT;1.1;AES256` |
| `ansible-playbook 03_agence3.yml --ask-vault-pass` (deuxième passage) | `changed=0` partout |
| `ip dhcp` (PC31, PC32) | `10.3.10.x` et `10.3.20.x` |
| `ansible-playbook 04_standard.yml --check --diff` | Seule la bannière de R2 serait ajoutée |
| `ansible-playbook 05_verification.yml` | Toutes les assertions passent, *pings* réussis |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `ansible-inventory --graph` → `routeurs` (R1, R2, R3) et `switchs` (SW1)
> - [ ] `head -1 group_vars/all/vault.yml` → `$ANSIBLE_VAULT;1.1;AES256`
> - [ ] `ansible-playbook 03_agence3.yml --ask-vault-pass` (deuxième passage) → `changed=0` partout
> - [ ] `ip dhcp` (PC31, PC32) → `10.3.10.x` et `10.3.20.x`
> - [ ] `ansible-playbook 04_standard.yml --check --diff` → Seule la bannière de R2 serait ajoutée
> - [ ] `ansible-playbook 05_verification.yml` → Toutes les assertions passent, *pings* réussis
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Ansible (contrôleur sur Ubuntu 24.04) · collections `cisco.ios` et `ansible.netcommon` · connexion `network_cli` · inventaire YAML · `group_vars` et `host_vars` · Ansible Vault · `ios_facts` et ressources réseau · modules de ressources (`ios_vlans`, `ios_l2_interfaces`) · `ios_config` (`parents`, `lines`, `backup`, `save_when`) · `ios_banner` · rôles · boucles · `--check` et `--diff` · idempotence · `assert` · `ios_ping`.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 2 : le coffre-fort</summary>

`ansible-vault encrypt`, `view`, `edit`, `rekey`. Au lancement : `--ask-vault-pass`, ou un fichier de mot de passe protégé (`--vault-password-file`).
</details>

<details>
<summary>Tâche 8 : modules de ressources et `ios_config`</summary>

Un module de ressources lit l'état actuel et ne pousse que la différence. `ios_config` compare les lignes demandées à la configuration en cours, **sous le bon parent** : d'où l'importance d'écrire les lignes exactement comme IOS les affiche.
</details>

## Pour aller plus loin

- Génère `host_vars/` à partir de NetBox (lab 3.22).
- Remplace les lignes d'`ios_config` de R3 par les modules `ios_interfaces` et `ios_l3_interfaces`, et compare.
- Ajoute un état `overridden` pour supprimer les VLAN non déclarés : quel risque ?

## Questions d'entretien

1. Qu'est-ce qu'un inventaire, un *playbook*, une tâche, un module, un rôle ?
2. Pourquoi Ansible est-il dit « sans agent » ?
3. Qu'est-ce que l'idempotence ?
4. Différence entre `merged`, `replaced`, `overridden` et `deleted` dans un module de ressources ?
5. Comment protéger les mots de passe dans un projet Ansible ?
6. Comment tester un *playbook* sans risque ?

## Solution

[SOLUTION.md](SOLUTION.md), le projet complet [`netcorp-ansible`](configs/solution/ANSIBLE/netcorp-ansible/) et les configurations finales de [R3](configs/solution/R3.cfg) et [SW1](configs/solution/SW1.cfg).
