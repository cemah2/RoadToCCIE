# Journal des changements

Ce fichier liste ce qui change dans le workbook, du plus récent au plus ancien, pour que quelqu'un qui a déjà fait un lab sache s'il doit y revenir. Les corrections de détail (coquilles, liens) ne sont pas listées ; l'historique complet est dans `git log`.

Convention : **Nouveau** (lab ou document ajouté), **Enrichi** (tâches ajoutées à un lab existant : à refaire si tu l'as déjà terminé), **Corrigé** (erreur dans un énoncé ou une solution), **Outillage** (scripts, génération).

## 2026-12 · Fiches, pièges, répétition espacée, mode examen

**Nouveau**
- Dans chaque lab : encadré **« Pièges classiques »** (erreurs fréquentes sur les technologies du lab, rédigées à la main dans `tools/savoirs.yaml`) et ligne **« Fiches de révision »** dans « En un coup d'œil ».
- `docs/fiches/` : trente fiches de révision (OSPF, BGP, EIGRP, redistribution, VLAN/trunks, STP, EtherChannel, routage statique, IPv6, services IP, NAT, ACL/CoPP, AAA/802.1X, sécurité L2, FHRP/BFD, IPsec, DMVPN, QoS, multicast, VRF/ZBF, IP SLA/PBR, sans-fil, automatisation, dépannage, conception, datacenter, MPLS, SD-WAN, pare-feu, outils), chacune reliée aux labs qui la mettent en pratique.
- `docs/messages-de-log.md` : lexique des messages `%…` d'IOS/IOS XE, cause probable et commande à taper.
- `docs/pannes-sur-papier.md` : vingt diagnostics sur sorties `show`, sans lab.
- `docs/carte-des-dependances.md` : qui suppose quoi (Mermaid par tome + table), généré depuis les lignes Prérequis.
- Suivi de progression : colonne **Durée réelle**.

**Outillage**
- `tools/revision.py aujourdhui` (répétition espacée d'après tes dates et notes A/B/C) et `durees` (réel vs prévu).
- `tools/examen.py` : mode examen (chronomètre, pauses, solution sous scellé, rapport de fin prérempli).
- `tools/variante.py` : variante renumérotée d'un lab (adresses, VLAN, AS), schéma et fichier EVE régénérés.
- `tools/testbed.py` : inventaire `verif_lab.py` et testbed pyATS depuis `lab.yaml`.
- `tools/panne.py --type` : choisir les types de pannes (pour rejouer une panne sur papier en vrai).
- `tools/site.py` + `.github/workflows/pages.yml` : site MkDocs Material (recherche, navigation par tome) publié sur GitHub Pages.
- `tools/pdf.py` + `.github/workflows/pdf.yml` : export PDF des études papier, des pannes sur papier et des fiches.

## 2026-12 · Révision après analyse des blueprints

**Nouveau**
- Lab **4.22** : multicast de couche 2 (IGMP snooping, querier, filtres), PIM bidirectionnel, chemins multiples, PIMv6 et anycast RP.
- Lab **1.25** : réflexes de dépannage, dix mini-pannes chronométrées (à faire avant 1.23).
- Lab **1.26** : principes du sans-fil au niveau CCNA v2.0, sur papier et par analyse de captures 802.11.
- `docs/defis.md` : défis sans énoncé, pour la reprise à l'aveugle des labs clés.
- Dans chaque lab : encadrés **« En un coup d'œil »** (technologies, blueprint, prérequis, programme, rythme conseillé) et **« Avant de clore ce lab »** (tests à cocher, gestes de fin de lab, auto-évaluation, récapitulatif).
- Documents d'apprentissage : [méthode](docs/methode.md), [banque de questions](docs/banque-questions.md) avec export Anki, [index par blueprint](docs/index-blueprint.md), [suivi de progression](docs/suivi-progression.md), [journal de lab](docs/modeles/journal-de-lab.md), [commandes de vérification](docs/commandes-de-verification.md), [glossaire](docs/glossaire.md), problèmes classiques d'EVE-NG dans [l'installation](docs/installation-eve.md).
- Lab 4.21 : gabarit de **rapport de score** par section du blueprint.
- Schémas **logiques** (couche 3) en plus du schéma physique pour les labs de routage (`topology-logique.svg`).

**Enrichi** (nouvelles parties en fin de lab)
- 1.11 : storm-control, RA Guard. 1.14 : panorama des VPN et des modes IPsec. 1.16 : copies SCP, SFTP, TFTP et empreintes. 1.17 : ports pour bornes Wi-Fi, hyperviseurs, imprimantes, objets connectés. 1.22 : dépannage côté poste Windows, macOS, Linux.
- 2.18 : paires VASI entre VRF.
- 3.14 : API REST de SD-WAN Manager, avec script.
- 4.01 : GTSM, arrêt gracieux d'OSPF, routeur stub au démarrage, temporisations SPF et LSA. 4.02 : *Stuck In Active* provoqué, arrêt gracieux d'EIGRP. 4.03 : agrégat `as-set`, ORF, `remove-private-as`, AS de 4 octets, expressions régulières. 4.09 : UDLD, MTU système, élagage, table MAC. 4.10 : VACL, PACL, sécurité du premier saut IPv6.

**Corrigé**
- Numérotation **CCIE EI v1.1** alignée sur les sections officielles dans tous les labs (multicast 1.6, QoS 4.4, sécurité 4.1 et 4.2, MPLS 3.2, DMVPN 3.3, SD-WAN 2.2) ; corrections ENARSI (PBR 1.6, VRF-Lite 1.7) et ENCOR (QoS 1.4).
- Lab 1.02 : adresses d'une étape intermédiaire marquées `check: false` (plus de faux positif du vérificateur).
- Tome 1 : syntaxe IOS XE 17.x harmonisée (voir le détail dans les labs concernés).

**Outillage**
- `tools/verifier.py` (cohérence des labs), `tools/revision.py` (documents de révision), `tools/panne.py` (injection de pannes aléatoires), `tools/verif_lab.py` (exécution des vérifications d'un lab avec Netmiko), `tools/poste-admin/` (conteneur du poste d'administration), intégration continue GitHub Actions.

## 2026-11 · Workbook complet

- Tomes 0 à 4 (118 labs), fil rouge NetCorp (10 étapes), Parcours Métier (5 modules), générateur `labgen`, feuille de route, conventions, installation EVE-NG.
