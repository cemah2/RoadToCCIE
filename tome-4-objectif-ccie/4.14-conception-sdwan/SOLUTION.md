# Solution · Lab 4.14 · Conception SD-WAN

> Un corrigé possible : d'autres réponses sont recevables si elles satisfont toutes les exigences et sont justifiées.

**Q1. Contrôleurs.** Hébergement dans le cloud par Cisco : aucun matériel à exploiter, répartition sur plusieurs régions, indépendance vis-à-vis du siège (exigence 7), adapté à une équipe de trois. Au moins deux vSmart et deux vBond (chaque Edge se connecte à plusieurs vSmart ; un vBond peut tomber), et vManage en grappe de trois si l'on dépasse quelques centaines d'équipements (ici, une instance hébergée et sauvegardée suffit). *Écarté* : l'hébergement sur site, qui exigerait deux centres de données pour l'exigence 7.

**Q2. Couleurs.** Siège : `biz-internet` (ISP1), `public-internet` (ISP2), `mpls`. Datacenter et usine : `mpls`, `biz-internet`. Agence A : `biz-internet` (fibre), `lte` (4G). Agence B : `biz-internet`, `public-internet`. `mpls` en `restrict` : les tunnels ne se forment qu'entre TLOC de couleur `mpls`, ce qui est indispensable puisque le MPLS ne joint pas Internet. Sans `restrict`, un Edge tenterait des tunnels `mpls` ↔ `biz-internet` qui ne monteraient jamais (BFD en échec, bruit dans les tableaux de bord), ou monteraient par un chemin inattendu si les réseaux se rejoignaient. Les couleurs Internet ne sont pas restreintes entre elles : `biz-internet` ↔ `public-internet` doit fonctionner (agences de type B). Les couleurs « publiques » gèrent la traversée de NAT (adresses privées et publiques échangées par le vBond).

**Q3. Siège et datacenter.** **Extension de TLOC** entre les deux Edge du siège : Edge 1 utilise le MPLS et ISP2 à travers Edge 2, Edge 2 utilise ISP1 à travers Edge 1 ; chaque Edge porte ainsi les trois couleurs, et la perte d'un Edge ne coupe aucun transport de l'autre. VRRP côté LAN. Datacenter à un seul Edge : point unique de panne pour le serveur MES et pour tout le trafic qui transite par le datacenter. En attendant le second Edge : contrat de remplacement rapide, configuration sauvegardée dans vManage (remplacement en quelques minutes), et, pour l'OT, un plan de fonctionnement dégradé documenté avec l'usine.

**Q4. Segmentation.**

| VPN | Contenu | Topologie | Moyen |
|---|---|---|---|
| 0 | Transports | — | — |
| 512 | Administration | Hors bande | — |
| 10 | Utilisateurs | Maillage complet | Politique de contrôle : aucune restriction |
| 20 | Voix | Maillage complet (appels directs) | Idem |
| 30 | OT de l'usine | Usine ↔ datacenter seulement | Politique de contrôle : vSmart n'annonce les routes VPN 30 qu'entre ces deux sites (liste de sites), TLOC filtrés |
| 40 | Invités | Local seulement | Pas d'annonce OMP (aucune route du VPN 40 n'est redistribuée dans OMP), route par défaut vers l'Internet local |

**Q5. AAR.** Classes SLA : `VOIX` (perte 1 %, délai 150 ms, gigue 30 ms), `METIER` (perte 3 %, délai 300 ms), `DEFAUT` (aucune contrainte). Voix : préférence `biz-internet` puis `public-internet` puis `mpls`, `lte` seulement en secours ; si aucun transport ne respecte le SLA, le trafic utilise le meilleur disponible (`backup-sla-preferred-color` ou comportement par défaut, qui répartit entre tous les tunnels) plutôt que d'être jeté. Les mesures viennent de BFD sur chaque tunnel : un paquet par seconde par défaut, résultats agrégés sur une fenêtre (`app-route poll-interval`, 10 min par défaut, découpée en *buckets*) ; on réduit la fenêtre pour réagir plus vite, au prix de plus d'instabilité.

**Q6. Internet local.** Une politique de données centralisée identifie les applications SaaS et Microsoft 365 (reconnaissance applicative) et envoie le reste d'Internet vers la sortie locale (`nat use-vpn 0` sur les interfaces de transport). Cloud OnRamp for SaaS mesure la qualité vers Microsoft 365 sur chaque accès et choisit le meilleur, y compris par un autre site si aucun accès local n'est bon. L'inspection à état (pare-feu à zones) et le filtrage d'URL sont des politiques de sécurité, appliquées sur chaque Edge et gérées centralement dans vManage ; les invités (VPN 40) passent par la même inspection, avec une politique plus stricte. Central : politiques de contrôle, de données, AAR, Cloud OnRamp ; local : interfaces, NAT, politiques de sécurité attachées à l'équipement, ACL localisées.

**Q7. Isolement de l'OT.** Défense en profondeur : (1) le VPN 30 n'existe que sur l'usine et le datacenter (pas de modèle VPN 30 ailleurs) ; (2) la politique de contrôle ne diffuse ses routes qu'entre ces deux sites ; (3) aucune route par défaut ni sortie Internet dans le VPN 30 ; (4) une ACL localisée et un pare-feu à zones sur l'Edge de l'usine n'autorisent que le serveur MES et ses ports. Une erreur dans une politique de données ne suffit pas à ouvrir un chemin, puisque les routes n'existent pas.

**Q8. La 4G.** Couleur `lte` marquée comme dernier recours dans l'AAR, et liste de préférence qui l'exclut pour les classes de masse ; `last-resort-circuit` sur l'interface 4G (aucun tunnel tant qu'un autre transport fonctionne) ; éventuellement `low-bandwidth-link` et un lissage. La voix reste autorisée dessus en secours par l'AAR.

**Q9. Coexistence avec DMVPN.** Au siège, les Edge SD-WAN et les hubs DMVPN (R1, R2) se rejoignent dans le cœur OSPF : les Edge redistribuent OMP ↔ OSPF (VPN 10, 20), les hubs redistribuent OSPF ↔ EIGRP. Prévention des boucles : étiquettes de route sur chaque redistribution (comme dans le lab 4.04) ; côté SD-WAN, le *down bit* OSPF et l'`overlay-as` OMP marquent les routes déjà passées par l'overlay, et les `site-id` empêchent un site de réinstaller ses propres routes. Un seul point d'échange (le siège) au départ, avec une préférence claire (agences migrées par OMP, les autres par DMVPN). Quand la dernière agence est migrée, on retire la redistribution puis les hubs.

**Q10. Modèles.** Groupes de configuration (versions récentes) : un groupe par type de site (agence A, agence B, siège, datacenter, usine) avec des variables (adresses, noms, `site-id`) ; moins d'objets que les modèles de fonctions, cohérence garantie. Les douze agences = deux groupes et une feuille de variables.

**Q11. Adressage SD-WAN.** `site-id` codé : 1xx siège et datacenter (100 Toulouse, 110 Montpellier), 2xx agences (201 à 212), 300 usine. `system-ip` : `10.255.<type>.<numéro>` (par exemple `10.255.2.1` pour l'agence 201), une adresse de boucle locale jamais annoncée. Le `site-id` identifie les équipements d'un même site : OMP n'installe pas une route venue de son propre site (prévention des boucles), et les politiques ciblent des listes de sites.

**Q12. Migration d'une agence de type A.**

| Étape | Retour arrière |
|---|---|
| 1. Pré-provisionner l'Edge (numéro de série, groupe de configuration, variables) | Rien n'est encore en service |
| 2. Installer l'Edge à côté du routeur DMVPN, sur le même LAN, sans être passerelle | Débrancher l'Edge |
| 3. Vérifier les connexions de contrôle et les tunnels (siège, datacenter, autres agences) | Débrancher l'Edge |
| 4. Basculer la passerelle des postes vers l'Edge (ou VRRP avec priorité plus haute) | Rendre la priorité au routeur DMVPN |
| 5. Vérifier la voix (AAR), Microsoft 365 (sortie locale), l'accès au datacenter | Étape 4 inversée |
| 6. Retirer le routeur DMVPN de l'agence, puis sa configuration NHRP des hubs (rien à faire avec des voisins dynamiques) | Rebrancher le routeur |

## Barème

| Question | Points | Attendu |
|---|---|---|
| Q1 | 8 | Hébergement justifié par l'exigence 7, redondance chiffrée |
| Q2 | 8 | `restrict` sur `mpls`, interopérabilité des couleurs Internet |
| Q3 | 8 | Extension de TLOC, risque du datacenter identifié |
| Q4 | 10 | Un VPN par exigence, topologie imposée par la politique de contrôle |
| Q5 | 10 | Classes SLA chiffrées, rôle de BFD |
| Q6 | 10 | Sortie locale, Cloud OnRamp, inspection |
| Q7 | 8 | Plusieurs couches indépendantes |
| Q8 | 6 | `last-resort-circuit` et AAR |
| Q9 | 10 | Point d'échange unique, mécanismes anti-boucle des deux côtés |
| Q10 | 6 | Regroupement par type de site |
| Q11 | 8 | Règle cohérente, rôle du `site-id` |
| Q12 | 8 | Étapes réversibles |
