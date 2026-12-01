# Format des labs

## 1. Contenu d'un dossier de lab

```
tome-1-ccna/1.06-ospfv2/
├── README.md              l'énoncé
├── SOLUTION.md            la correction commentée
├── lab.yaml               la description du lab (source de tout le reste)
├── topology.svg           le schéma (généré)
├── configs/
│   ├── initial/*.cfg      configurations chargées au démarrage dans EVE
│   └── solution/*.cfg     configurations finales complètes
└── eve/
    ├── Lab-1-06-OSPFv2.unl   le lab EVE-NG
    └── Lab-1-06-OSPFv2.zip   le même, prêt à importer
```

## 2. Structure d'un énoncé

Chaque `README.md` suit la même trame, inspirée des workbooks de préparation au CCIE :

| Section | Contenu |
|---|---|
| En-tête | Niveau (★ à ★★★★★), durée, points du blueprint, prérequis, technologies |
| Contexte | La situation, souvent une demande « métier » |
| Objectifs | Ce que tu sauras faire à la fin |
| Topologie | Schéma, ressources EVE nécessaires, plan d'adressage |
| Mise en place | Import, état de départ, ce qui est préconfiguré |
| Règles | Contraintes propres au lab, en plus des [règles générales](conventions.md#1-règles-du-jeu) |
| Tâches | Numérotées, regroupées en parties, de plus en plus exigeantes |
| Vérifications et résultats attendus | Commandes et sorties à obtenir |
| Indices | Repliés (`<details>`) : à n'ouvrir qu'après avoir cherché |
| Pour aller plus loin | Variantes et approfondissements facultatifs |
| Questions d'entretien | Ce qu'on te demandera en entretien d'embauche sur ce sujet |
| Solution | Lien vers `SOLUTION.md` |

Deux encadrés générés complètent chaque énoncé : **« En un coup d'œil »**, sous le tableau d'en-tête (technologies travaillées, points du blueprint, prérequis, volume de travail, méthode), et **« Avant de clore ce lab »**, avant les indices : la liste à cocher des tests à faire (tirée du tableau des vérifications, de la recette ou des tickets), les gestes de fin de lab (`write memory`, questions d'entretien à voix haute, comparaison avec la solution, journal, reprise à l'aveugle) et le récapitulatif des technologies. Ils sont entre les marqueurs `labgen:apercu` et `labgen:bilan` et se régénèrent à chaque `build` : pour les modifier, modifie la source (ligne **Technologies**, tableau des vérifications), pas l'encadré.

Les labs du **fil rouge NetCorp** ont un format différent : un cahier des charges noté sur 100 points, une recette (tests de validation) et un livrable à rédiger, comme pour un vrai projet.

Les modules du **[Parcours Métier](../parcours-metier/)** (identifiants `M.01` à `M.05`) gardent la trame d'un énoncé, mais leurs livrables sont surtout des documents (dossier réseau, demande de changement, tickets, rapport d'audit) : la solution en contient des exemples remplis, à côté de `SOLUTION.md`, et le dossier [`parcours-metier/modeles/`](../parcours-metier/modeles/) les gabarits vierges. Les outils du poste d'administration (scripts Python, données NetBox, politique d'audit) sont rangés dans `configs/initial/ADMIN/` (ce qu'on donne au départ) et `configs/solution/ADMIN/` (ce que la solution propose).

Les **études sur papier** (labs 4.11, 4.14, 4.18, module M.05) n'ont pas de fichier EVE : leur `lab.yaml` porte `paper: true` et ne sert qu'à générer le schéma.

## 3. Configurations dans EVE-NG

Les configurations de `configs/initial/` sont **intégrées au fichier `.unl`** : à l'import, chaque nœud démarre avec sa configuration initiale.

| Action dans EVE | Effet |
|---|---|
| `write memory` | Sauvegarde dans la NVRAM du nœud (dossier de travail sur le serveur) |
| **Wipe** | Supprime le dossier de travail : retour à la configuration de démarrage du lab |
| **Export CFG** / **Export all CFGs** | Copie la configuration courante dans le lab, qui devient la configuration de démarrage |
| Export du lab (zip) | Sauvegarde portable, configurations exportées comprises |

Pour repartir de zéro, fais un **Wipe** de tous les nœuds. Pour comparer ta configuration avec la solution, les fichiers de `configs/solution/` sont complets et commentés.

## 4. Générer les labs avec labgen

Tout ce qui est marqué « généré » vient de [`tools/labgen.py`](../tools/labgen.py), à partir de `lab.yaml` et du catalogue d'images [`tools/eve-images.yaml`](../tools/eve-images.yaml).

```bash
pip install -r tools/requirements.txt
python3 tools/labgen.py build tome-1-ccna/1.06-ospfv2   # un lab
python3 tools/labgen.py build --all                     # tous les labs + catalogues
python3 tools/labgen.py catalog                         # catalogues des README seulement
```

`build` produit `topology.svg` (et, pour les labs qui ont au moins trois équipements de niveau 3, `topology-logique.svg` : la vue couche 3, où les switchs d'accès deviennent des segments et où les noms d'interfaces disparaissent ; `logical_view: true|false` dans `lab.yaml` force ou interdit cette vue), `eve/*.unl` et `eve/*.zip`, crée une configuration de base pour chaque équipement qui n'en a pas, et remplit les blocs générés des README (entre les marqueurs `<!-- labgen:… -->`, à ne pas éditer à la main).

`build --all` et `catalog` régénèrent aussi les documents de révision avec [`tools/revision.py`](../tools/revision.py) : la [banque de questions](banque-questions.md) (et son export Anki `banque-questions.tsv`), l'[index par blueprint](index-blueprint.md) et le [suivi de progression](suivi-progression.md). Ils sont tirés des sections « Questions d'entretien » et « Réponses aux questions d'entretien » des labs (listes numérotées, même nombre d'items des deux côtés) et du champ `certifications` de `lab.yaml`.

### Vérifier la cohérence

```bash
python3 tools/verifier.py tome-1-ccna/1.06-ospfv2   # un lab
python3 tools/verifier.py --all                     # tout le dépôt
```

[`tools/verifier.py`](../tools/verifier.py) contrôle qu'un lab est cohérent avec lui-même : adresses du schéma présentes dans les configurations, fichiers EVE lisibles, liens Markdown valides, scripts shell corrects. Il ne remplace pas un passage dans EVE-NG (voir [points à vérifier](points-a-verifier.md)), mais il attrape les erreurs de recopie. Une adresse d'étape intermédiaire, absente de la solution finale, se marque `check: false` dans `lab.yaml`.

### S'entraîner avec le réseau : pannes et vérifications

```bash
python3 tools/panne.py tome-2-ccnp/2.05-ospf-multizone --nombre 2   # injecte deux pannes dans configs/panne/, sans les nommer
python3 tools/panne.py --reveler                                      # révèle les pannes après le dépannage
python3 tools/verif_lab.py tome-2-ccnp/2.05-ospf-multizone --extraire                    # tests tirés du tableau Vérifications
python3 tools/verif_lab.py tome-2-ccnp/2.05-ospf-multizone --inventaire inventaire.yaml  # les joue sur les équipements (Netmiko)
```

[`tools/panne.py`](../tools/panne.py) prend les configurations de `configs/solution/` et y applique une ou plusieurs transformations tirées au sort (mauvaise zone OSPF, masque faux, VLAN manquant sur un trunk, ACL qui bloque un voisin, clé modifiée…) : ce qui en sort, dans `configs/panne/` (non versionné), se charge dans EVE comme un lab de dépannage neuf, sans que tu connaisses la panne. `--lister` montre ce qui est possible sur un lab, `--graine` rejoue une même session.

[`tools/verif_lab.py`](../tools/verif_lab.py) lit le tableau « Vérifications et résultats attendus » d'un README, reconnaît les commandes `show`/`ping` et les équipements cités, les exécute avec Netmiko d'après un inventaire YAML (format dans l'en-tête du script, mots de passe par variables d'environnement) et écrit un rapport daté dans le dossier du lab, chaque sortie à côté du résultat attendu. Les fragments entre apostrophes inversées du résultat attendu (`FULL/DR`) sont cherchés dans la sortie pour un PASS automatique ; le reste se lit.

[`tools/poste-admin/`](../tools/poste-admin/README.md) contient un Dockerfile du poste d'administration (Netmiko, NAPALM, pyATS, Ansible et ses collections Cisco, pynetbox, ncclient, scapy, outils réseau) pour lancer tout cela, et les scripts des labs d'automatisation, depuis une machine qui voit le réseau du lab.

### Mode examen, variantes, testbeds

```bash
python3 tools/examen.py demarrer tome-4-objectif-ccie/4.21-examen-blanc-complet --duree 8h   # chronomètre + solution sous scellé
python3 tools/examen.py statut | pause | reprendre | terminer | abandonner
python3 tools/variante.py tome-2-ccnp/2.05-ospf-multizone [--variante C] [--sans-solution]   # <lab>/variante-B/ renuméroté
python3 tools/testbed.py tome-2-ccnp/2.05-ospf-multizone --eve 192.168.56.10 [--pod 1]        # inventaire.yaml + testbed.yaml
python3 tools/revision.py aujourdhui mon-suivi.md   |   python3 tools/revision.py durees mon-suivi.md
```

[`tools/examen.py`](../tools/examen.py) déplace `SOLUTION.md` et `configs/solution/` hors du lab (dans `.examen/`, ignoré par Git) le temps de l'épreuve, tient le chronomètre (pauses comptées à part) et, à la fin, remet tout en place et écrit `rapport-examen-<date>.md` : tâches et livrables à cocher, vérifications de l'énoncé, gestion du temps par partie, ce qu'il faut refaire. Ne commite pas pendant un examen.

[`tools/variante.py`](../tools/variante.py) réécrit un lab avec des nombres décalés (10.A.B → 10.A.B+100, VLAN +100, AS 65xxx+100, 2001:db8:X → X+100) de façon cohérente dans l'énoncé, la solution, les configurations, puis régénère schéma et fichier EVE sous un identifiant distinct. Les adresses publiques, les zones OSPF, l'AS EIGRP et les noms ne changent pas. Résultat dans `<lab>/variante-B/`, non versionné.

[`tools/testbed.py`](../tools/testbed.py) produit, d'après `lab.yaml`, l'inventaire de `verif_lab.py` et un testbed pyATS (identifiants par variables d'environnement `LAB_USER`, `LAB_MDP`, `LAB_ENABLE`), soit par les consoles Telnet d'EVE (port = 32768 + 128 × pod + id du nœud), soit par les adresses de management du lab en SSH.

### Site web et PDF

```bash
pip install mkdocs-material && python3 tools/site.py --servir      # site local avec recherche (http://127.0.0.1:8000)
pip install markdown weasyprint && python3 tools/pdf.py --papier   # études papier en PDF dans _pdf/
python3 tools/pdf.py docs/fiches/ospf.md tome-2-ccnp/2.14-bgp-attributs --solution
```

[`tools/site.py`](../tools/site.py) construit un site MkDocs Material à partir du dépôt tel quel (copie dans `_site/src`, navigation par tome tirée des `lab.yaml`, encadrés GitHub convertis en admonitions, Mermaid rendu) : recherche plein texte, lecture confortable depuis l'écran EVE ou un téléphone. Il est publié sur GitHub Pages par `.github/workflows/pages.yml` à chaque push (dans les réglages du dépôt, *Pages → Source : GitHub Actions*).

[`tools/pdf.py`](../tools/pdf.py) exporte en PDF A4 (WeasyPrint) un lab, une fiche, un document : schéma SVG intégré, encadrés, `<details>` ouverts, liens vers GitHub. `.github/workflows/pdf.yml` produit à chaque push un artefact `roadtoccie-pdf` avec les études papier, leurs solutions, les pannes sur papier et les fiches.

### Encadré « Pièges classiques »

Le bloc `labgen:pieges` est généré par `labgen.py build` à partir de [`tools/savoirs.yaml`](../tools/savoirs.yaml) : chaque entrée (une technologie) a des motifs cherchés dans le titre et la ligne Technologies du lab, une liste de pièges rédigés à la main, et la fiche de révision associée (`docs/fiches/`). Un lab reçoit au plus quatre entrées (la première en entier, les suivantes limitées à quatre pièges) ; les épreuves (examens blancs, sessions de dépannage, tickets) ne reçoivent que l'entrée « Méthode de dépannage » (« Conception » pour le module Design). Dans `lab.yaml` : `pieges:` (liste) ajoute des pièges propres au lab, `pieges_exclure: [id]` écarte une entrée mal rattachée. Les fiches reçoivent en retour la liste des labs rattachés (bloc `labgen:fiche-labs`) et l'index `docs/fiches/README.md` est mis à jour.

### Adapter les labs à ton serveur

Si une image porte un autre nom chez toi, modifie le champ `image` du type d'équipement dans `tools/eve-images.yaml`, puis lance `build --all`. Tous les labs sont régénérés avec le bon nom.

### Écrire un lab.yaml

```yaml
id: "1.06"
title: "OSPFv2 en zone unique"
short: "OSPFv2"                    # nom court, utilisé dans le nom des fichiers EVE
level: 2                           # 1 à 5 étoiles
duration: "2 h"
certifications: [CCNA 3.3.a, CCNA 3.3.b]

nodes:
  R1:
    kind: iol-l3                   # type défini dans tools/eve-images.yaml
    x: 200                         # position sur le schéma et dans EVE
    y: 150
    role: "Routeur du siège"       # sous-titre sur le schéma
    addresses:                     # adresses hors liens (loopbacks, SVI…)
      - {if: lo0, ipv4: 10.255.0.1/32, ipv6: "2001:db8:ffff::1/128"}

networks:                          # segments multi-accès (bus)
  CORE: {x: 400, y: 300, width: 500, label: "Segment CORE", subnet: 10.0.123.0/24}

links:
  - {a: "R1:e0/1", b: "R2:e0/1", style: routed, subnet: 10.1.2.0/24, a_ip: ".1", b_ip: ".2"}
  - {a: "R1:e0/0", b: "net:CORE", subnet: 10.0.123.0/24, a_ip: ".1", show_subnet: false}
  - {a: "SW1:e0/0", b: "SW2:e0/0", style: trunk, label: "Trunk", bundle: Po1}

groups:                            # zones colorées sur le schéma
  - {name: "Zone 0", nodes: [R1, R2], color: blue}
```

| Champ de lien | Rôle |
|---|---|
| `a`, `b` | Extrémités `NŒUD:interface`, ou `net:NOM` pour un segment déclaré dans `networks` |
| `style` | `access`, `trunk`, `routed`, `wan`, `oob`, `disabled`, `tunnel` (tunnel logique, dessiné mais pas câblé dans EVE ; l'autre extrémité est souvent un réseau `overlay: true`, par exemple un nuage DMVPN) |
| `subnet`, `a_ip`, `b_ip` | Sous-réseau et parties hôtes (entre guillemets : `".1"`) |
| `ipv6`, `a_ip6`, `b_ip6` | Équivalent IPv6 (`"::1"`) |
| `label` | Texte de la bulle à la place du sous-réseau |
| `bundle` | Nom d'EtherChannel : les liens du même bundle sont entourés d'une ellipse |
| `show_subnet`, `show_host`, `show_ipv6` | Afficher ou masquer ces informations sur le schéma |
| `a_side`, `b_side`, `a_dist`, `b_dist`, `label_offset` | Ajustements de placement des étiquettes |

Les interfaces suivent le nommage du type d'équipement : `e0/0` à `e3/3` pour IOL, `eth0` pour VPCS, `Gi1` pour c8000v, `port1` pour FortiGate, `e0` pour Linux, `Eth1/1` pour Nexus, `eth0` pour les contrôleurs SD-WAN (et `eth0` puis `ge0/0` pour le Validator).
