# FortiGate-VM en licence d'essai

Les labs FortiGate du workbook utilisent la **licence d'essai permanente** de FortiGate-VM, gratuite avec un compte FortiCloud. Elle ne coûte rien et n'expire pas, mais elle est très limitée : chaque lab est construit pour tenir dans ces limites. Lis cette page avant le lab 3.03.

## Les limites

| Limite | Conséquence dans les labs |
|---|---|
| **Une seule copie d'évaluation par compte FortiCloud** | Un seul FortiGate par lab. Les sujets qui en demandent deux (HA FortiGate, ADVPN entre FortiGate) restent sur papier |
| **Chiffrement faible uniquement** (DES), sauf pour l'interface web d'administration | Les VPN IPsec utilisent DES : il faut l'autoriser explicitement côté Cisco (voir plus bas). Pas d'inspection SSL |
| **3 interfaces au maximum**, interfaces de tunnel comprises | Le FortiGate n'a que 2 cartes réseau dans EVE (`port1`, `port2`) : la troisième interface est le tunnel IPsec |
| **3 politiques de pare-feu au maximum** | Les tâches en tiennent compte, et c'est même l'occasion d'apprendre les politiques à interfaces multiples |
| **3 routes statiques au maximum** | Route par défaut, route du VPN et route *blackhole* |
| 1 vCPU et 2 Go de RAM, pas de FortiGuard ni de support | Les profils de sécurité n'ont que les signatures embarquées |

Source : la page « Permanent trial mode for FortiGate-VM » du guide d'administration de FortiOS. Ces limites peuvent changer d'une version à l'autre.

## Activer la licence

Le FortiGate doit joindre Internet (FortiCloud) **une fois**. Dans les labs, le routeur `INET` est relié à `Cloud0` et traduit les adresses du lab (NAT) : le FortiGate passe par lui.

1. Démarre le lab. Sur `INET`, vérifie que `Ethernet0/2` a obtenu une adresse en DHCP (`show ip interface brief`) et que `ping 1.1.1.1` répond.
2. Ouvre la console du FortiGate. Première connexion : `admin`, mot de passe **vide** ; FortiOS impose d'en choisir un : `NetCorp!2026`.
3. Colle le socle du lab (`configs/initial/<FortiGate>.cfg`) : adresses, route par défaut, accès HTTPS sur le LAN.
4. Vérifie l'accès à Internet : `execute ping 1.1.1.1`, puis `execute ping fortinet.com` (résolution DNS).
5. Depuis le poste d'administration du lab, ouvre l'interface web du FortiGate (`https://<adresse LAN>`), connecte-toi, puis sur la page **FortiGate VM License**, choisis **Evaluation License** et saisis les identifiants de ton compte FortiCloud. Le FortiGate redémarre.
6. Vérifie : `get system status` affiche `License Status: Valid`, et `diagnose debug vm-print-license` affiche `Model: EVAL`.

La même activation existe en CLI (`execute vm-license-options account-id …`, `execute vm-license-options account-password …`, puis `execute vm-license`), mais le mot de passe reste alors dans l'historique de la console : préfère l'interface web.

### Si FortiCloud refuse l'activation

Chaque lab importé crée une **nouvelle** VM, avec un nouvel identifiant. Si ton compte a déjà une VM d'essai, FortiCloud peut refuser la nouvelle : dans FortiCloud, menu **Asset Management**, retrouve l'ancienne VM d'essai, **décommissionne-la**, puis relance l'activation. Tu restes ainsi à une seule copie d'essai à la fois, comme le prévoit la licence.

## Autoriser DES côté Cisco

Depuis IOS-XE 17.11, les algorithmes faibles (DES, 3DES, MD5, groupes DH 1, 2 et 5) sont refusés par défaut dans IPsec, SNMPv3 et OSPFv3. Pour monter un VPN avec un FortiGate d'essai, le routeur Cisco doit les autoriser :

```
crypto engine compliance shield disable
end
write memory
reload
```

La commande ne prend effet qu'après un redémarrage. **Ne fais jamais cela en production** : DES se casse en quelques heures. C'est une concession au lab, pas une pratique.

## Avec une vraie licence

Une licence complète (achetée, ou NFR pour un partenaire Fortinet) lève toutes ces limites. Les labs restent valables : tu peux alors remplacer DES par AES-256 et ajouter des politiques.
