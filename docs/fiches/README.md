# Fiches de révision

Une page par technologie, à relire **la veille** d'un lab ou d'un examen blanc : l'essentiel en dix lignes, l'ordre de configuration, les valeurs par défaut et les temporisateurs, les cinq commandes `show` et ce qu'elles doivent afficher, le dépannage en cinq questions. Chaque fiche se termine par la liste des labs du workbook qui la mettent en pratique (générée par `labgen.py build --all`).

Elles complètent, sans les remplacer :

- l'encadré **Pièges classiques** de chaque lab (les erreurs fréquentes, rattachées à la même technologie) ;
- la [banque de questions](../banque-questions.md) (pour se tester) ;
- les [commandes de vérification](../commandes-de-verification.md) (par protocole) et le [glossaire](../glossaire.md) ;
- le [lexique des messages de log](../messages-de-log.md) (ce que dit la console quand ça casse).

Comment s'en servir : lis la fiche **avant** le lab (10 min), fais le lab sans l'ouvrir, puis relis la section « Dépanner en cinq questions » quand tu bloques, avant d'ouvrir un indice.

<!-- labgen:fiches-index:start -->
| Fiche | Thème | Labs rattachés |
|---|---|---|
| [vlan-trunks.md](vlan-trunks.md) | VLAN et trunks | 28 |
| [spanning-tree.md](spanning-tree.md) | Spanning Tree | 9 |
| [etherchannel.md](etherchannel.md) | EtherChannel | 4 |
| [routage-statique.md](routage-statique.md) | Adressage et routage statique | 10 |
| [ospf.md](ospf.md) | OSPF | 27 |
| [eigrp.md](eigrp.md) | EIGRP | 8 |
| [redistribution.md](redistribution.md) | Redistribution | 10 |
| [bgp.md](bgp.md) | BGP | 21 |
| [ipv6.md](ipv6.md) | IPv6 | 17 |
| [services-ip.md](services-ip.md) | Services IP (DHCP, DNS, NTP) | 28 |
| [nat.md](nat.md) | NAT / PAT | 16 |
| [acl.md](acl.md) | ACL | 9 |
| [aaa.md](aaa.md) | Accès sécurisé et AAA | 17 |
| [securite-l2.md](securite-l2.md) | Sécurité de couche 2 | 3 |
| [fhrp.md](fhrp.md) | Redondance de passerelle (HSRP/VRRP/GLBP) | 11 |
| [ipsec.md](ipsec.md) | IPsec, IKEv2 et VTI | 18 |
| [dmvpn.md](dmvpn.md) | GRE et DMVPN | 12 |
| [qos.md](qos.md) | QoS | 5 |
| [multicast.md](multicast.md) | Multicast | 4 |
| [vrf.md](vrf.md) | VRF-Lite et segmentation | 14 |
| [ipsla-pbr.md](ipsla-pbr.md) | IP SLA, routes suivies et PBR | 7 |
| [sans-fil.md](sans-fil.md) | Sans-fil | 3 |
| [automatisation.md](automatisation.md) | Automatisation | 14 |
| [depannage.md](depannage.md) | Méthode de dépannage | 27 |
| [conception.md](conception.md) | Conception et architecture | 18 |
| [datacenter.md](datacenter.md) | NX-OS et datacenter | 13 |
| [mpls.md](mpls.md) | MPLS et L3VPN | 11 |
| [sdwan.md](sdwan.md) | SD-WAN | 7 |
| [parefeu.md](parefeu.md) | Pare-feu (ASA, FortiGate) | 7 |
| [outils.md](outils.md) | Linux, Wireshark et virtualisation | 26 |
<!-- labgen:fiches-index:end -->

Les fiches sont rédigées à la main ; les pièges et le rattachement aux labs viennent de [`tools/savoirs.yaml`](../../tools/savoirs.yaml). Pour corriger une erreur ou ajouter un piège, modifie ce fichier puis relance `python3 tools/labgen.py build --all`.
