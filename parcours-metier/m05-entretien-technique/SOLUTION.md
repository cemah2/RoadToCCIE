# Solution du module M.05 · Préparer un entretien technique

Il n'y a pas de réponse unique à un entretien. Cette page donne des éléments de réponse, des exemples et la grille avec laquelle un recruteur technique écoute. Le but n'est pas d'apprendre ces réponses par cœur : c'est de vérifier que les tiennes contiennent l'essentiel, dites avec tes mots et tes exemples.

## Partie 1 : l'annonce et le processus

### Tâche 1

| Exigence | Nature | Ce qu'il faut pouvoir prouver |
|---|---|---|
| OSPF, BGP, VPN IPsec, niveau CCNP | Indispensable | Des configurations faites et dépannées : Tome 2, labs 4.01 à 4.08, M.02 |
| Gestion des changements et des incidents | Indispensable | Une demande de changement et des tickets rédigés : M.02, M.03 |
| Anglais technique | Indispensable | Documentation constructeur lue au quotidien ; savoir présenter en anglais (aller plus loin) |
| Déplacements en région | Indispensable (sans doute le permis) | À confirmer, sans tricher |
| Fortinet | Apprécié | Labs 3.03 et 3.04 (FortiGate, SD-WAN) |
| Python, Ansible | Apprécié | Labs 2.37, 2.39, 3.22 ; les scripts du Parcours Métier |

Ce que l'annonce dit sans l'écrire :

- **un intégrateur et infogérant** : plusieurs clients à la fois, donc changer de contexte souvent, documenter beaucoup, et parler à des clients ;
- **« de la proposition à la recette »** : on attend de l'autonomie en projet (chiffrage, conception, planning), pas seulement de la configuration ;
- **niveau 3 et astreinte** : on sera celui qu'on appelle quand les autres ont échoué, y compris la nuit ;
- **ce qui manque** : la taille de l'équipe réseau, la formation, la rémunération (et celle de l'astreinte), le télétravail. Ce sont des questions à poser (partie 6).

### Tâche 2

| Étape | Ce que l'interlocuteur cherche à savoir | Ce qui fait échouer |
|---|---|---|
| Chargée de recrutement | Motivation réelle pour ce poste, cohérence du parcours, disponibilité, prétentions, aisance relationnelle | Une motivation vague (« évoluer »), critiquer son employeur actuel, ne pas connaître l'entreprise, des prétentions sans fondement |
| Entretien technique | Solidité des bases, méthode, honnêteté, capacité à expliquer au tableau | Bluffer, répondre sans poser de questions, réciter sans comprendre, se bloquer au premier « je ne sais pas » |
| Responsable de l'activité | Autonomie, sens du client, gestion des priorités, acceptation de l'astreinte, projet professionnel | Ne parler que de technique, ignorer le client, refuser tout compromis, ne pas avoir de questions |

## Partie 2 : ton histoire

### Tâche 3 : un exemple STAR

> **Situation.** Dans un cabinet de trente personnes que j'administrais (lab du Parcours Métier, module M.03), cinq tickets se sont accumulés pendant un congé.
>
> **Tâche.** Les traiter rapidement, alors qu'aucun ne semblait lié.
>
> **Actions.** J'ai trié par impact et urgence, et repéré deux paires de tickets qui touchaient le même service. En traitant la consommation anormale du lien de secours, j'ai trouvé une sonde IP SLA mal configurée qui faisait sortir tout le siège par l'opérateur de secours. Une fois corrigée, un autre ticket, « le portail de l'éditeur ne répond pas depuis l'annexe, mais au siège ça marche », s'est étendu au siège : la panne était chez l'opérateur principal, masquée jusque-là par la première. Je l'ai prouvé par un traceroute depuis nos deux accès, et j'ai ouvert un ticket que l'opérateur a traité dans l'heure.
>
> **Résultat.** Cinq incidents clos en une matinée, et un problème ouvert sur leur cause commune : des modifications faites avec un compte partagé, sans trace. Cela a lancé la mise en conformité.
>
> **Ce que j'en retiens.** Refaire les tests de tous les tickets liés avant d'en clore un, et toujours se demander ce qui a changé.

Deux minutes, des faits, le « je » plutôt que le « on », un résultat, une leçon. Annoncer que c'est un lab ne retire rien à l'histoire si l'on sait expliquer le raisonnement.

### Tâche 4

En trente secondes : « J'ai construit un parcours de labs du CCNA au CCIE sur EVE-NG, avec pour chaque lab l'énoncé, la solution, les configurations, les schémas générés par un script, et un parcours métier sur la documentation, les changements, les tickets et la conformité. Tout est versionné sur GitHub. »

En cinq minutes, montrer **un** lab de bout en bout (énoncé, schéma, solution), un outil que tu as écrit ou adapté et que tu sais expliquer ligne par ligne (`decouverte.py` ou `audit.py`), et l'historique des commits (la régularité dit quelque chose). Avant de montrer : aucun secret, même de lab, qui ressemble à un vrai ; rien qui vienne d'un employeur ou d'un client ; un README à jour en tête de dépôt. Et sois prêt à dire ce que tu as fait toi-même et ce qui vient d'ailleurs.

## Partie 3 : les questions techniques

### Tâche 5 : éléments de réponse

**Fondamentaux**

1. Le poste a déjà une adresse (DHCP). Résolution du nom (DNS, souvent UDP 53), ARP pour la MAC de la passerelle si elle n'est pas en cache, paquet envoyé à la passerelle, routage saut par saut, traduction d'adresse (PAT) en sortie, établissement TCP en trois temps vers le port 443, négociation TLS (certificat, échange de clés), puis requêtes HTTP (ou HTTP/3 sur QUIC, en UDP). La bonne réponse montre aussi **où chaque étape peut échouer** : c'est la carte du dépannage.
2. Le switch commute des trames dans un domaine de diffusion d'après sa table MAC ; le routeur relie des réseaux différents d'après sa table de routage et sépare les domaines de diffusion ; le switch de niveau 3 route en matériel entre ses VLAN (interfaces SVI), avec en général moins de fonctions WAN (NAT, VPN, tables Internet) qu'un routeur.
3. Adresse APIPA : le poste n'a pas obtenu de réponse DHCP et s'est attribué une adresse lui-même. Vérifier le lien et le VLAN du port, la joignabilité du serveur DHCP ou du relais (`ip helper-address`), l'état du pool (épuisé, ou entièrement exclu : module M.03), et un éventuel blocage (802.1X, port-security, DHCP snooping).
4. Requête ARP en diffusion (« qui a cette adresse IP ? »), réponse en unicast avec la MAC, mise en cache. L'ARP gratuit annonce sa propre correspondance IP-MAC : détection de doublon, mise à jour des caches après une bascule (HSRP). Il permet aussi l'empoisonnement ARP, d'où l'inspection ARP dynamique.
5. Les trames du VLAN natif passent sans étiquette : une incohérence de VLAN natif entre deux switchs fait fuir le trafic d'un VLAN dans un autre, et un attaquant placé dans le VLAN natif peut tenter le saut de VLAN par double étiquette. Remèdes : un VLAN natif inutilisé, aucun port d'accès dedans, DTP désactivé.
6. Le plus petit identifiant de pont (priorité, puis adresse MAC). À priorité égale par défaut, c'est la plus petite MAC qui gagne, souvent le plus vieux switch du réseau, parfois un switch d'accès : le trafic fait alors des détours. On fixe la racine sur le cœur (`spanning-tree vlan … root primary` ou une priorité basse), une racine secondaire, et `root guard` vers l'accès.
7. TCP : fiable, ordonné, avec contrôle de congestion : HTTPS, SSH, BGP, partage de fichiers. UDP : sans connexion, l'application gère les pertes : voix (RTP), DNS (le plus souvent), DHCP, Syslog, NTP, SNMP, QUIC.
8. Un `/27` contient 32 adresses, dont 30 utilisables. Pour 500 postes : un `/23` (510 adresses utilisables), et la question en retour : un seul réseau de 500 postes, est-ce vraiment souhaitable ?

**Routage et services**

9. Pour limiter l'inondation des LSA et le calcul SPF à une aire, résumer aux frontières et isoler les instabilités. Un ABR a des interfaces dans l'aire 0 et dans une autre aire ; il annonce les réseaux d'une aire dans l'autre (LSA de type 3), et c'est là qu'on résume et qu'on filtre. Toutes les aires se raccrochent à l'aire 0.
10. Une MTU différente des deux côtés : les paquets de description de base trop grands sont rejetés. Vérifier avec `show ip ospf interface` ; corriger la MTU, et n'utiliser `ip ospf mtu-ignore` qu'en dernier recours. Autre cause possible : un identifiant de routeur en double.
11. D'abord, le prochain saut doit être joignable. Puis, chez Cisco : poids le plus fort (local au routeur), préférence locale la plus forte, route originée localement, chemin d'AS le plus court, origine (IGP avant EGP avant incomplete), MED le plus faible (entre routes du même AS voisin), eBGP avant iBGP, métrique IGP la plus faible vers le prochain saut, puis des critères de départage (route eBGP la plus ancienne, plus petit identifiant de routeur).
12. Une route apprise d'un voisin iBGP n'est pas réannoncée à un autre voisin iBGP (le chemin d'AS ne change pas à l'intérieur de l'AS, il ne peut donc pas détecter de boucle). D'où le maillage complet, ou ses alternatives : réflecteurs de routes (avec `originator-id` et `cluster-list` contre les boucles) ou confédérations.
13. La distance administrative départage des sources différentes pour un même préfixe (connecté 0, statique 1, eBGP 20, EIGRP 90, OSPF 110, IS-IS 115, RIP 120, iBGP 200) ; la métrique départage des chemins à l'intérieur d'un même protocole. Et avant les deux : le préfixe le plus long gagne toujours.
14. HSRP : propre à Cisco, routeur actif et routeur de secours, préemption désactivée par défaut. VRRP : standard, routeur maître et routeurs de secours, peut utiliser l'adresse réelle d'un routeur comme adresse virtuelle, préemption activée par défaut. GLBP : propre à Cisco, répartit la charge entre plusieurs passerelles grâce à plusieurs MAC virtuelles. Les trois savent suivre un objet (une interface, une sonde) pour céder la place.
15. ESP n'a pas de ports, et AH protège l'en-tête IP que le NAT modifie : le NAT casse IPsec. NAT-T le détecte pendant la négociation IKE et encapsule ESP dans UDP 4500, avec des messages de maintien. AH reste incompatible avec le NAT.
16. Phase 1 (IKE SA) : authentification des pairs (clé partagée ou certificats), chiffrement, intégrité, groupe Diffie-Hellman, durée de vie ; elle crée le canal protégé. Phase 2 (IPsec SA, ou *child SA* en IKEv2) : transformations ESP (chiffrement, intégrité), trafic protégé (sélecteurs, ou ACL de chiffrement en miroir), PFS, durée de vie. Doivent correspondre : la version d'IKE, au moins une proposition commune dans chaque phase, l'authentification (clé ou identités), et des sélecteurs de trafic en miroir.
17. Un problème de MTU : l'en-tête du tunnel réduit la taille utile, les gros paquets marqués « ne pas fragmenter » sont jetés, et le message ICMP qui devrait le signaler est filtré quelque part (trou noir de la découverte de MTU). Remèdes : ajuster le MSS TCP (`ip tcp adjust-mss 1360`), fixer la MTU du tunnel (`ip mtu 1400`), laisser passer l'ICMP « fragmentation nécessaire ». Test : ping avec le bit DF et une taille croissante.
18. Marquer tôt pour que chaque équipement suivant applique la même politique sans reclasser (classer coûte, et seul le bord connaît le contexte : port, application). Frontière de confiance : on fait confiance aux téléphones IP reconnus, pas aux PC, dont on réécrit le marquage. Puis des files d'attente là où il y a congestion, surtout en sortie vers le WAN, avec un lissage au débit du contrat.

**Architecture**

19. Séparer des tables de routage sur un même équipement : réseau invités isolé, VRF d'administration (accès hors bande), cloisonnement de systèmes sensibles (paiement, industriel), adresses qui se chevauchent après une fusion, ou VRF côté Internet pour les tunnels (front-door VRF, lab 4.08).
20. Chaque client a une VRF sur les routeurs de bordure de l'opérateur (PE), qui échangent ses routes par MP-BGP (famille VPNv4), rendues uniques par un *route distinguisher* et importées ou exportées selon des *route targets*. Le trafic porte deux étiquettes : une de transport (LDP ou segment routing) pour atteindre le PE de sortie, une de service pour choisir la VRF. Les routeurs de cœur (P) ne connaissent rien des clients. Les adresses des clients peuvent se chevaucher.
21. Le SD-WAN apporte une orchestration centrale (modèles, déploiement sans intervention sur site), un routage selon l'application et la qualité mesurée de chaque lien (pertes, latence, gigue), l'usage actif de tous les liens, la sortie Internet locale sécurisée et une visibilité par application. Il coûte des licences ou abonnements, une dépendance aux contrôleurs (souvent dans le cloud), de nouvelles compétences, un risque de dépendance au constructeur et une migration. DMVPN est « gratuit » dans IOS, éprouvé, mais tout se fait à la main, et le choix des chemins reste celui du routage.
22. Une architecture hiérarchique : un étage d'accès par bâtiment (switchs empilés, PoE, 802.1X), une distribution par bâtiment en paire redondante (frontière de niveau 3), un cœur à deux switchs reliés aux distributions par des liens routés (OSPF, partage de charge), aucun VLAN étendu entre bâtiments, un plan d'adressage résumable par bâtiment, du Wi-Fi piloté par contrôleur, deux accès Internet derrière des pare-feu, la QoS pour la voix et un réseau d'administration. Et la question : un cœur réduit (distribution et cœur confondus) suffit-il pour trois bâtiments ?
23. Pour étendre des segments de niveau 2 au-dessus d'une fabrique routée (spine et leaf, partage de charge, plus de spanning-tree), avec seize millions de segments, un plan de contrôle BGP qui apprend les MAC et les IP (moins d'inondation, réponse ARP locale), une passerelle anycast sur chaque leaf, le multi-locataire par VRF, et la mobilité des machines virtuelles.

**Sécurité**

24. Le contrôle d'accès par port : le poste (supplicant) s'authentifie auprès du switch (authentificateur) par EAP sur le lien, le switch relaie vers un serveur RADIUS (ISE, par exemple), qui décide (VLAN, ACL téléchargeable, étiquette de groupe). Méthodes : EAP-TLS (certificats), PEAP. Pour les imprimantes et les caméras : MAB, l'adresse MAC comme identité, faible car usurpable, à compléter par du profilage et une politique restrictive. Déploiement en mode surveillance d'abord.
25. SSH v2 seul, secrets hachés robustes, AAA (TACACS+ avec autorisation et journalisation des commandes) et compte local de secours, ACL sur les lignes VTY et SNMP, réseau ou VRF d'administration, SNMPv3, NTP et Syslog, services inutiles coupés, protection contre les essais répétés, protection du plan de contrôle (CoPP), sauvegardes et audit (module M.04).
26. Une ACL examine chaque paquet isolément : il faut autoriser explicitement le trafic retour. Un pare-feu à états suit les connexions et autorise automatiquement les réponses, inspecte les protocoles applicatifs, travaille par zones, fait souvent du NAT, de la prévention d'intrusion et du filtrage d'URL, et journalise par session.
27. Aucune confiance implicite accordée selon l'emplacement sur le réseau : chaque accès est authentifié (l'utilisateur **et** l'état de son poste), autorisé au strict nécessaire, réévalué, journalisé. C'est une démarche, pas un produit ; côté réseau, elle passe par la segmentation, le contrôle d'accès au réseau et l'accès applicatif (ZTNA) plutôt qu'un VPN qui ouvre tout.

**Automatisation**

28. Ansible pour appliquer des configurations et des opérations standard à grande échelle, avec des modules idempotents, un inventaire et des playbooks lisibles par toute l'équipe. Python pour la logique sur mesure, l'analyse de sorties, les appels d'API, les outils (comme ceux du Parcours Métier). Les deux se combinent : des scripts Python appelés par Ansible, ou des modules Ansible écrits en Python.
29. Des données structurées décrites par des modèles YANG plutôt que du texte à analyser ; des transactions (configuration candidate, validation, retour arrière avec NETCONF) ; l'idempotence. RESTCONF : HTTP et JSON, simple. NETCONF : SSH et XML, transactions complètes. Un script qui lit la CLI casse au premier changement de format d'affichage.
30. Une description unique et faisant autorité de l'état **voulu** du réseau (inventaire, adresses, câblage, données de configuration), dont on déduit les configurations et contre laquelle on contrôle le réseau réel. Sans elle, chaque tableur et chaque script a sa propre copie, et elles divergent (module M.01, labs 3.21 et 3.22).

**Métier**

31. Une histoire STAR (voir la tâche 3), avec ta méthode et ce que tu as appris, pas seulement la cause finale.
32. Le dire tout de suite (responsable, collègue d'astreinte, utilisateurs touchés si besoin) ; revenir à l'état connu (le retour arrière prévu) ; vérifier que le service est rétabli ; noter la chronologie ; puis une analyse sans recherche de coupable, et un changement de pratique. Ni cacher, ni continuer à « corriger » à l'aveugle.
33. Comprendre l'urgence réelle et le risque ; proposer la voie du changement urgent (validation rapide par la bonne personne, documentation après) ; dire clairement les risques, par écrit ; proposer l'action minimale et réversible. Si c'est urgent et validé, le faire avec un plan de retour arrière. Jamais contourner le processus en silence.
34. L'impact d'abord (qui, quoi, depuis quand, quand cela revient), ce qui est fait, l'heure du prochain point ; sans jargon. Après : la cause en une phrase et ce qui change pour que cela ne recommence pas (module M.03, tâche 6).
35. Documentation et notes de version des constructeurs, avis de sécurité, RFC, labs personnels, communautés, certifications comme objectifs structurés, conférences enregistrées. Avec un exemple **récent et précis** : c'est lui qui rend la réponse crédible.
36. Une vraie lacune, et ce que tu fais pour la combler. Par exemple : « La conception radio en Wi-Fi : j'ai fait les labs, mais jamais d'étude de site réelle. Je me forme sur ce point, et je demanderais à accompagner un collègue sur la prochaine. » Pas une fausse faiblesse (« je suis trop perfectionniste ») : le recruteur l'a entendue cent fois.

### Tâche 6 : dire « je ne sais pas »

> « Je n'ai jamais configuré de multicast sur un VPN MPLS. Ce que je sais, c'est qu'il faut transporter les arbres multicast des clients à travers le cœur de l'opérateur, et qu'il existe pour cela des solutions à base de tunnels ou d'arbres partagés (mVPN). Je commencerais par le guide de conception du constructeur, puis je le monterais en lab avant de le proposer à un client. »

Ce que cela montre : l'honnêteté, ce qu'on sait d'approchant, une méthode pour apprendre, la prudence avant la production. Un recruteur technique pose souvent volontairement une question hors de portée : c'est la réaction qu'il évalue. Bluffer est la seule mauvaise réponse.

## Partie 4 : au tableau

### Tâche 7 : une présentation type (cinq minutes)

1. **Le besoin** (30 s) : un cabinet comptable de trente personnes, un siège et une annexe ; l'activité dépend d'Internet (logiciel comptable en ligne, échanges avec les clients) et de l'impression au siège.
2. **Sites et liens** (1 min) : au siège, un routeur, un switch de cœur de niveau 3 et trois switchs d'accès ; à l'annexe, un routeur. Deux opérateurs au siège, un à l'annexe ; un tunnel GRE chiffré par IPsec entre les deux sites.
3. **Routage** (1 min) : OSPF dans une seule aire entre le routeur du siège, le cœur et l'annexe ; le cœur porte les passerelles des quatre VLAN ; le routeur du siège annonce la route par défaut.
4. **Internet et bascule** (1 min) : sonde IP SLA vers l'opérateur principal, route par défaut suivie, route de secours vers le second opérateur, NAT selon l'interface de sortie ; bascule en 30 à 45 secondes, testée en vrai.
5. **Sécurité et exploitation** (1 min) : administration en SSH depuis un poste dédié seulement, secrets hachés, journalisation des commandes vers un Syslog central avec l'heure NTP, sauvegarde nuitamment historisée, audit automatique de conformité, dossier réseau et NetBox à jour.
6. **Ce que je changerais** (30 s) : un second tunnel pour l'annexe par le second opérateur (aujourd'hui, une panne de l'opérateur principal la coupe du siège), le switch de l'accueil à mettre dans la baie, des pare-feu à états à la place des routeurs en bordure, et des comptes nominatifs par TACACS+ si l'équipe grandit.

Ce qui fait une bonne présentation : un dessin propre qui se construit au fil du discours, le **pourquoi** de chaque choix, des chiffres (temps de bascule, taux de conformité), et la partie 6, qui montre qu'on a du recul sur son propre travail.

### Tâche 8 : l'exercice de conception

**D'abord, les questions.** Le jury attend qu'on les pose avant de dessiner :

- Quel budget, quel délai ? Qui exploitera le réseau ensuite (l'équipe actuelle, un infogérant) ?
- Bordeaux : quels locaux, quels accès Internet disponibles, quel câblage, quel matériel existant ?
- Téléphonie : combien de postes, quel fournisseur (centrex dans le cloud, ou un serveur interne), les postes sont-ils alimentés par le switch (PoE) ?
- Le SaaS : quelle criticité, quelle tolérance à la coupure, quelles exigences de l'éditeur (adresses autorisées, débit) ?
- Contraintes de sécurité ou de conformité (le questionnaire du client industriel du module M.04, l'assureur) ?

**Une proposition** (avec des hypothèses : budget de PME, téléphonie en centrex chez un opérateur, SaaS critique) :

```mermaid
graph TB
  subgraph INET["Internet"]
    I1(("Opérateur fibre<br/>par site"))
    I2(("Secours 4G/5G<br/>ou second opérateur"))
    SAAS(("SaaS comptable"))
    VOIP(("Centrex"))
  end
  subgraph SI["Siège"]
    FWS["Pare-feu SD-WAN<br/>(paire)"]
    CS["Cœur L3"]
    AS["Accès PoE<br/>VLAN données, voix,<br/>imprimantes, invités, admin"]
  end
  subgraph AN["Annexe"]
    FWA["Pare-feu SD-WAN"]
    AA["Accès PoE"]
  end
  subgraph BX["Bordeaux"]
    FWB["Pare-feu SD-WAN"]
    AB["Accès PoE"]
  end
  I1 --- FWS
  I2 --- FWS
  I1 --- FWA
  I2 --- FWA
  I1 --- FWB
  I2 --- FWB
  FWS --- CS
  CS --- AS
  FWA --- AA
  FWB --- AB
  FWS -.-|"tunnels chiffrés"| FWA
  FWS -.-|"tunnels chiffrés"| FWB
  FWA -.-|"direct si besoin"| FWB
  FWS --> SAAS
  FWA --> SAAS
  FWB --> SAAS
  FWS --> VOIP
```

| Choix | Justification | Alternative écartée, et pourquoi |
|---|---|---|
| Deux accès Internet par site (dont un en 4G/5G pour les petits sites) | Le SaaS et la téléphonie en ligne rendent Internet aussi critique que l'électricité | Un MPLS : coûteux et inutile quand les applications sont sur Internet |
| Pare-feu avec SD-WAN intégré à chaque site | Sécurité à chaque sortie Internet, choix du lien par application et par qualité mesurée, gestion centralisée ; cohérent avec la pile de l'intégrateur | Garder les routeurs et DMVPN : possible et moins cher, mais pas de sécurité à états en bordure et un choix des liens moins fin |
| Sortie Internet locale dans chaque site | Le SaaS et le centrex sont sur Internet : les faire passer par le siège ajouterait de la latence et un point unique de panne | Tout centraliser au siège : plus simple à filtrer, mais pénalise la voix et rend le siège critique |
| VLAN voix, PoE, QoS (voix marquée EF par le téléphone, confiance aux seuls téléphones, priorité en sortie Internet lissée au débit du lien) | La voix ne supporte ni la gigue ni les pertes | Pas de QoS « parce que le lien est gros » : la congestion arrive toujours au pire moment |
| Plan d'adressage `10.30.0.0/16` pour Bordeaux, mêmes numéros de VLAN partout | Résumable, prévisible, documenté dans NetBox | Reprendre l'adressage existant de Bordeaux : à étudier s'il ne chevauche rien |
| Routage : OSPF ou BGP sur les tunnels selon le produit, une route par défaut locale par site | Simple, convergent, déjà connu de l'équipe | Statique : on en est sorti au module M.02 pour de bonnes raisons |
| Exploitation : mêmes outils qu'aujourd'hui, étendus (NetBox, sauvegardes, audit, Syslog), plus une supervision | Le réseau double de taille, pas l'équipe | — |

**Migration**, chaque étape étant une demande de changement : 1) Bordeaux d'abord, comme site pilote du nouveau modèle ; 2) l'annexe ; 3) le siège, dans une fenêtre, avec retour arrière vers les routeurs actuels ; 4) la téléphonie site par site, une fois la QoS validée ; 5) le retrait des anciens équipements, et la mise à jour du dossier réseau.

Ce que le jury regarde : les questions posées d'abord, des hypothèses énoncées quand on ne sait pas, des choix **justifiés** avec leurs alternatives, la redondance, la sécurité, l'exploitation, le coût et la migration. Un schéma parfait sans une seule question au départ vaut moins qu'un schéma imparfait qui répond au vrai besoin.

## Partie 5 : en direct

### Tâche 9

Pendant un dépannage devant un jury :

- **Reformuler** le symptôme et demander ce qu'on a le droit de toucher (« je peux modifier la configuration, ou seulement observer ? ») ;
- **Annoncer chaque hypothèse** avant de taper une commande, et ce que le résultat permettra de conclure ;
- **Garder une méthode** (module M.03) plutôt que des commandes au hasard, et noter ce qui est déjà éliminé ;
- **Demander avant de corriger** en production, et vérifier après ;
- **Se fixer une limite de temps** sur une piste, et le dire : « je n'avance plus sur cette piste, je reviens au chemin complet ».

Un jury préfère un candidat qui n'a pas trouvé mais dont le raisonnement était clair et juste, à un candidat qui a trouvé par hasard sans pouvoir expliquer pourquoi.

## Partie 6 : à toi de poser des questions

### Tâche 10

Des questions qui t'apprennent quelque chose, et qui montrent comment tu travailles :

1. Comment est organisée l'équipe réseau : combien de personnes, qui fait les projets, qui fait le support ?
2. Comment gérez-vous les changements chez vos clients : fenêtres, validation, retour arrière ?
3. Comment fonctionne l'astreinte : fréquence réelle des appels, compensation, et qui appelle-t-on quand on est bloqué la nuit ?
4. Quels outils utilisez-vous (supervision, tickets, documentation, automatisation) ?
5. Sur quel projet travaillerais-je les trois premiers mois ? Qu'est-ce qui fait qu'un ingénieur réussit chez vous ?
6. Quelle part pour la formation et les certifications ?

Signaux d'alerte possibles : « on n'a pas vraiment de documentation, tu verras sur place » ; pas de fenêtre de maintenance ni de retour arrière (« on change en journée, ça passe ») ; une astreinte où le même ingénieur répond toujours ; un départ récent de plusieurs personnes ; un poste flou (« un peu de tout ») ; aucun budget de formation ; une pression pour commencer immédiatement.

Pour la rémunération : se renseigner avant (études de rémunération publiées, annonces comparables, pairs), donner une fourchette argumentée, et négocier l'ensemble (salaire, compensation de l'astreinte, formation, télétravail, matériel), pas seulement le salaire de base.

### Tâche 11

Le tableau « question posée, ma réponse, ce que j'aurais dû répondre » devient, au fil des entretiens, **ta** foire aux questions : les questions reviennent, les mêmes lacunes aussi. Une question ratée deux fois est un sujet à retravailler en lab, puis à transformer en histoire (« on m'a posé cette question, je ne savais pas, voici ce que j'ai monté depuis »).

## La grille d'un recruteur technique

| Critère | Insuffisant | Attendu | Remarquable |
|---|---|---|---|
| Fondamentaux | Erreurs sur les bases (ARP, routage, masques) | Réponses justes et précises | Justes, avec les pièges et les cas limites |
| Méthode | Commandes au hasard, sauts d'hypothèse | Démarche annoncée et suivie | Démarche adaptée au symptôme, hypothèses éliminées avec rigueur |
| Profondeur | Récitation | Comprend le fonctionnement | Relie les sujets entre eux, connaît les limites |
| Communication | Confus, jargon, monologue | Clair, structuré, vérifie qu'on suit | S'adapte à l'interlocuteur, dessine en parlant |
| Honnêteté | Bluffe | Dit ce qu'il ne sait pas | Dit ce qu'il ne sait pas et comment il le trouverait |
| Sens du métier | Ignore les changements, les utilisateurs, le client | Pense au retour arrière, à la documentation | Pense risque, impact, communication et exploitation avant qu'on le demande |
| Curiosité | Aucune question | Questions sur le poste | Questions sur l'équipe, les pratiques, les difficultés réelles |
