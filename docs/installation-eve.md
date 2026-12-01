# Installer et préparer EVE-NG Pro

Ce guide décrit la plateforme utilisée pour le workbook : **EVE-NG Pro 7.0** dans une VM **Proxmox VE**, sur un serveur Xeon E-2378G (8 cœurs / 16 threads), 128 Go de RAM et stockage NVMe. Les valeurs s'adaptent à d'autres machines : seuls les gros labs du Tome 3 (ISE, SD-WAN) demandent vraiment beaucoup de RAM.

## 1. Préparer l'hôte Proxmox

EVE-NG lance lui-même des machines virtuelles (QEMU/KVM) : il faut la **virtualisation imbriquée**.

Sur l'hôte Proxmox (processeur Intel) :

```bash
cat /sys/module/kvm_intel/parameters/nested     # doit afficher Y (ou 1)

# Si ce n'est pas le cas :
echo "options kvm-intel nested=Y" > /etc/modprobe.d/kvm-intel.conf
modprobe -r kvm_intel && modprobe kvm_intel      # toutes les VM doivent être arrêtées
```

## 2. Créer la VM EVE-NG

| Paramètre | Valeur recommandée | Pourquoi |
|---|---|---|
| Type de CPU | **host** | Indispensable : expose VT-x à EVE-NG |
| vCPU | 1 socket, **16 cœurs** | Tous les threads de l'E-2378G. EVE partage le CPU entre les nœuds |
| RAM | **110 Go**, *ballooning* désactivé | Laisse ~16 Go à Proxmox et au cache ZFS éventuel |
| Disque système | VirtIO SCSI single, **sur le NVMe**, `discard=on`, `iothread=1`, 500 Go à 1 To | Les nœuds démarrent beaucoup plus vite sur NVMe |
| Réseau | VirtIO, sur `vmbr0` | Accès à l'interface web et au réseau Cloud0 |
| Machine / BIOS | q35, SeaBIOS (ou OVMF selon l'ISO EVE) | |

Le disque HDD de 2 To sert de stockage de sauvegarde (exports de labs, images d'origine), pas de stockage des nœuds.

Vérification dans la VM EVE-NG :

```bash
egrep -c '(vmx|svm)' /proc/cpuinfo   # > 0
kvm-ok                               # "KVM acceleration can be used"
```

## 3. Images du workbook

Emplacements sur le serveur EVE-NG :

- IOL : `/opt/unetlab/addons/iol/bin/`
- QEMU : `/opt/unetlab/addons/qemu/<dossier>/` (un dossier par image, disques nommés `virtioa.qcow2`, `hda.qcow2`…)

Après chaque ajout : `/opt/unetlab/wrappers/unl_wrapper -a fixpermissions`.

| Usage | Dossier ou fichier EVE | Utilisé à partir de |
|---|---|---|
| Routeur IOL-XE 17.15 | `x86_64_crb_linux-adventerprisek9-ms.iol.bin` | Tome 0 |
| Switch IOL-L2-XE 17.15 | `x86_64_crb_linux_l2-adventerprisek9-ms.iol.bin` | Tome 0 |
| PC simulé | VPCS (intégré) | Tome 0 |
| Poste Linux graphique | `linux-lubuntu-20.04` | Tome 0 |
| Serveur Linux | `linux-ubuntu-24.04-server` (créé par le script) | Tome 1 |
| Routeur Catalyst 8000V | `c8000v-17-09-04a` | Tome 1 (IPsec), Tome 2, SD-WAN |
| Pare-feu FortiGate | `fortinet-FGT-v7.6.8` | Tome 3 |
| Pare-feu ASAv | `asav-922-11` | Tome 2 |
| Routeur VyOS | `vyos-2026.03` (créé par le script) | Tomes 2 et 3 (multi-constructeur) |
| Contrôleur Wi-Fi Catalyst 9800-CL | `c9800cl-<version>` (à récupérer, ISO) | Tome 1 (lab 1.18) |
| Cisco ISE | `ise-3.4.0.608` (créé par le script à partir de `ise-3.4.0.608a.SPA.x86_64.iso`) | Tome 2 (802.1X), Tome 3 |
| Nexus 9000v | `nxosv9k-10.5.1-f` | Tome 3 (data center) |
| IOS XR 9000v | `xrv9k-fullk9-24.3.1` | Tome 3 (opérateur) |
| Catalyst 9000v (UADP) | `cat9kv-17.15.1` (18 Go de RAM par commutateur) | Tome 3 (lab 3.27) |
| SD-WAN Manager / Controller / Validator | `vtmgmt-20.9.9.1`, `vtsmart-20.9.9.1`, `vtbond-20.9.9.1` | Tome 3 |
| WAN Edge | `c8000v-17-09-04a` (mode contrôleur), `vtedge-20.7.1` | Tome 3 |
| Windows Server / Windows 11 (évaluation) | `winserver-2025-eval`, `win-11-ent-25h2` | Facultatif (AD, NPS) |

> **SD-WAN** : la combinaison 20.9 (contrôleurs) + c8000v 17.9 est celle de l'examen CCIE Enterprise Infrastructure. Les contrôleurs doivent être dans une version **supérieure ou égale** à celle des routeurs. Le Validator 20.9 se construit à partir de l'image `viptela-edge-20.9.9.1` (le script s'en charge).

### Script de préparation

[`tools/prepare-eve-images.sh`](../tools/prepare-eve-images.sh) s'exécute en root sur le serveur EVE-NG. Il ne supprime ni n'écrase jamais une image existante.

```bash
# Étape 1 : images libres (Ubuntu Server 24.04, VyOS Stream) et conteneurs EVE (Wireshark, navigateur…)
./prepare-eve-images.sh

# Étape 2 : dépose les fichiers éditeurs dans /root/inbox, puis
./prepare-eve-images.sh --inbox
```

Fichiers reconnus dans `/root/inbox` : FortiGate (`FGT_VM64_KVM-v*.zip`), ISE (`ise-*.SPA.x86_64.iso`), SD-WAN (`viptela-vmanage/smart/bond/edge-*.qcow2`), Catalyst 8000V, Catalyst 9800-CL, ISO d'évaluation Windows, pfSense.

Pour une image installée depuis un ISO (Ubuntu, VyOS, ISE, Windows), le script affiche à la fin la marche à suivre : installer une fois dans un lab, puis intégrer le disque à l'image de base avec `qemu-img commit`.

### Licences

Le workbook n'utilise que des **licences d'essai ou d'évaluation** : FortiGate en licence d'essai permanente (3 interfaces, 3 politiques, 3 routes, DES seulement : voir [FortiGate-VM en licence d'essai](fortigate-essai.md)), ISE en évaluation de 90 jours, c8000v sans licence (débit limité), Windows en évaluation. Pense à exporter tes configurations avant expiration d'une période d'essai.

### Clavier AZERTY dans les consoles graphiques (VNC)

La console HTML5 d'EVE-NG envoie les **caractères** tapés, et QEMU les retraduit en touches avec une table **américaine** avant de les transmettre à la VM. Il faut donc que la table de QEMU et la disposition de la VM correspondent :

- **solution simple** : laisse la VM (Lubuntu, Ubuntu…) en clavier **English (US)** et tape normalement sur ton clavier AZERTY. Lettres, chiffres et symboles arrivent correctement, seuls les caractères accentués sont perdus ;
- **tout en français** : nœud arrêté, **Edit**, ajoute ` -k fr` à la fin du champ **QEMU custom options**, puis règle la VM en clavier **French**.

Une VM en French sans `-k fr` donne des lettres inversées (`a` devient `q`). Les consoles texte (Telnet, IOL, VPCS) ne sont pas concernées.

### Préparer l'image Lubuntu une fois pour toutes

[`tools/prepare-lubuntu.sh`](../tools/prepare-lubuntu.sh), lancé en root sur le serveur EVE, modifie l'image de base : clavier en disposition US (la solution simple ci-dessus) et mot de passe connu pour l'utilisateur de la session (nécessaire pour `sudo` et le verrouillage d'écran).

```bash
./prepare-lubuntu.sh                                   # image linux-lubuntu-20.04, utilisateur jud, mot de passe lubuntu
./prepare-lubuntu.sh <dossier-image> <utilisateur> <mot-de-passe>
```

Avant de le lancer, arrête et fais un **Wipe** de tous les nœuds qui utilisent cette image : le script refuse de travailler tant qu'un nœud déjà créé s'appuie dessus. Une copie de l'image d'origine est conservée (`.orig`).

## 4. Budgets de ressources

Chaque lab indique sa consommation estimée sous son schéma.

| Gabarit | RAM estimée | Exemples | Simultanément sur 110 Go |
|---|---|---|---|
| **S** | < 4 Go | IOL et VPCS seuls (Tomes 0 et 1) | 10 labs et plus |
| **M** | 4 à 24 Go | Avec Linux, FortiGate, quelques c8000v | 3 à 5 labs |
| **L** | 24 à 100 Go | ISE (16 Go minimum), SD-WAN complet, Nexus, IOS XR | 1 lab |

Conseils :

- Préfère **IOL** à c8000v dès que la fonction existe : 600 Mo contre 4 Go.
- Arrête les labs que tu n'utilises pas : EVE ne libère la RAM qu'à l'arrêt des nœuds.
- Le CPU est rarement le facteur limitant, sauf au démarrage simultané de nombreux nœuds QEMU : démarre-les par vagues.

## 5. Importer un lab du workbook

1. Télécharge le fichier `eve/Lab-*.zip` du lab (ou clone le dépôt).
2. Dans EVE-NG : **File manager › Import**, choisis le zip.
3. Ouvre le lab : nœuds, liens, positions et configurations initiales sont déjà en place.

Si un nœud ne démarre pas, vérifie que le nom de l'image dans `tools/eve-images.yaml` correspond à celui de ton serveur. Corrige-le, puis régénère les labs : `python3 tools/labgen.py build --all` (voir [format des labs](format-des-labs.md)).

## 6. Quand ça ne marche pas : les problèmes classiques

Les points ci-dessous viennent de l'expérience courante d'EVE-NG ; les détails propres à ta version sont dans la documentation d'EVE-NG. Vérifie d'abord les journaux d'EVE (`/opt/unetlab/data/Logs/`) et la commande `/opt/unetlab/wrappers/unl_wrapper -a fixpermissions`, qui règle une bonne partie des problèmes de démarrage de nœuds.

| Symptôme | Causes fréquentes | Que faire |
|---|---|---|
| Un nœud IOL ne démarre pas, ou s'arrête aussitôt | Fichier de licence IOL absent ou invalide ; nom d'image différent de celui du lab ; permissions | Vérifie `iourc`, le nom exact du fichier `.bin` dans `/opt/unetlab/addons/iol/bin/`, lance `fixpermissions`, puis regarde le journal du nœud (`/opt/unetlab/tmp/<pod>/<lab>/<id>/`) |
| Nœud QEMU (Linux, FortiGate, c8000v) qui ne démarre pas | Dossier d'image mal nommé (`linux-ubuntu-24.04/` et non `ubuntu/`), disque mal nommé (`virtioa.qcow2`, `hda.qcow2` selon le type), RAM insuffisante sur l'hôte | Respecte les noms de dossier et de disque attendus par chaque modèle ; vérifie la RAM libre (`free -g`) |
| Tous les nœuds QEMU sont très lents | Virtualisation imbriquée (nested) désactivée sur Proxmox, ou type de CPU de la VM EVE sans VMX | Type de CPU `host` pour la VM EVE, module `kvm_intel` avec `nested=1` sur Proxmox ; dans EVE, `cat /proc/cpuinfo \| grep vmx` doit répondre |
| La console d'un nœud ne s'ouvre pas | Pas de client telnet associé au navigateur (console native), ou pare-feu | Utilise la console HTML5 d'EVE, ou installe le pack client EVE-NG sur ton poste |
| Un PC VPCS n'obtient pas d'adresse DHCP | Le nœud a démarré avant le serveur ; port d'accès dans le mauvais VLAN ; snooping | `ip dhcp` sur le VPCS une fois le réseau prêt ; `show vlan brief` sur le switch |
| Les deux côtés d'un lien ne voient pas le `shutdown` | Normal : dans EVE, un `shutdown` d'un côté ne fait pas tomber l'interface d'en face | Pour simuler une panne de lien, désactive les deux extrémités (ou supprime le lien) |
| La configuration de départ n'est pas chargée | Nœud déjà démarré une fois avant l'import ; configuration de démarrage désactivée sur le nœud | **Wipe** du nœud, vérifie que *Startup-config* est sur *On* dans ses propriétés, redémarre |
| Mes modifications disparaissent au redémarrage | `write memory` oublié ; nœud recréé | `write memory`, puis **Export CFG** pour les conserver dans le lab |
| Le poste Linux n'a pas Internet | Cloud0 non relié à un pont qui sort sur Internet ; pas de DHCP sur ce réseau | Sur Proxmox, Cloud0 d'EVE correspond au premier pont de la VM EVE (`pnet0`) : il doit être sur un réseau avec DHCP et sortie Internet |
| Clavier en QWERTY dans une console graphique | Disposition non prise en compte par VNC | Voir la section « Clavier AZERTY » plus haut |
| « Lab is locked » ou nœuds impossibles à supprimer | Processus résiduels d'un lab arrêté brutalement | Arrête tous les nœuds, puis `unl_wrapper -a stopall` si besoin, et `fixpermissions` |
| Deux labs importés se gênent (adresses en double sur Cloud0) | Plusieurs labs démarrés qui utilisent le même réseau de management | Arrête les labs inutilisés : les postes de management des labs partagent le même Cloud0 |

Si un lab du workbook ne se comporte pas comme sa solution l'annonce alors que la plateforme est saine, regarde d'abord les [points à vérifier](points-a-verifier.md) : ce sont les comportements qui n'ont pas encore été confirmés sur une vraie plateforme.
