# Poste d'administration en conteneur

Tous les labs d'automatisation et de supervision (1.20, 2.37 à 2.40, 3.21 à 3.26, Parcours Métier) utilisent un poste Linux avec Netmiko, Ansible, pyATS, pynetbox, ncclient… Plutôt que de relancer un script de préparation à chaque lab, ce conteneur les contient tous, avec les scripts du workbook montés dans `/workbook`.

```bash
docker build -t roadtoccie/poste-admin tools/poste-admin
docker run -it --rm --network host -v "$PWD:/workbook" roadtoccie/poste-admin
```

Dans le conteneur :

```bash
python3 tools/verif_lab.py tome-2-ccnp/2.05-ospf-multizone --inventaire inventaire.yaml
python3 parcours-metier/m04-exploitation-conformite/configs/solution/ADMIN/outils/audit.py
cd tome-2-ccnp/2.39-ansible/configs/solution/ANSIBLE/netcorp-ansible && ansible-playbook 02_sauvegarde.yml
pyats version check
```

Où le lancer : sur une machine qui **voit le réseau du lab**. Le plus simple est le serveur EVE-NG lui-même (Docker s'y installe sans difficulté) ou une VM sur le même réseau que le Cloud0 d'EVE. Avec `--network host`, le conteneur utilise les interfaces de la machine : il joint les consoles Telnet d'EVE (`<adresse EVE>:<port du nœud>`) et les adresses de management des labs si une route existe.

Ce que le conteneur ne remplace pas : le nœud Linux **à l'intérieur** d'un lab (LNX1, AUTO, ADMIN) quand le lab a besoin qu'il soit sur le réseau du lab (serveur DHCP, Syslog, RADIUS, NetBox joint par les équipements). Pour ces labs, garde le nœud EVE et son script de préparation ; utilise le conteneur pour tout ce qui se fait **depuis l'extérieur** : scripts, Ansible, vérifications, Git.

Mots de passe : passe-les par variables d'environnement (`-e LAB_MDP=…` au lancement, ou `read -s` dans le conteneur), jamais dans les fichiers montés.

La configuration SSH du conteneur tolère les vieux algorithmes des images de lab (RSA, CBC, groupe 14 SHA-1). Ne la copie pas sur un poste de production.
