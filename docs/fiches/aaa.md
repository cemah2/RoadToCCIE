# Fiche · Accès sécurisé, AAA, 802.1X

> Retour à [l'index des fiches](README.md).

## L'essentiel

- Durcir l'accès : `enable algorithm-type scrypt secret`, `username … algorithm-type scrypt secret`, `service password-encryption` (type 7, faible : juste contre le regard), `login block-for 120 attempts 3 within 60`, `exec-timeout`, bannière légale, `no ip http server`, `ip http secure-server` si besoin.
- SSH : `hostname` + `ip domain-name` → `crypto key generate rsa modulus 2048` (ou 4096) → `ip ssh version 2` → `line vty 0 4` : `transport input ssh`, `login local` ou AAA ; algorithmes modernes : `ip ssh server algorithm …`.
- **AAA** : `aaa new-model` (bascule immédiate), listes de méthodes **authentication** (login, enable, dot1x), **authorization** (exec, commands, network), **accounting** (exec, commands, network). `default` s'applique partout ; une liste nommée s'applique à une ligne/interface.
- **RADIUS** (UDP 1812/1813, chiffre le mot de passe seulement, combine authentification + autorisation, standard : 802.1X, VPN, Wi-Fi) vs **TACACS+** (TCP 49, chiffre tout, sépare autorisation par commande : administration des équipements).
- Ordre de secours : `group tacacs+ local` → local seulement si le serveur est **injoignable** ; prévoir `aaa authentication login CONSOLE none`/`local` sur la console pour ne jamais se verrouiller.
- Privilèges : niveau 1 (utilisateur) et 15 (admin) ; niveaux intermédiaires ou mieux : vues (*parser view*) et autorisation par commande TACACS+.
- **802.1X** : supplicant (poste) ↔ authenticator (switch, `dot1x pae authenticator` + `authentication port-control auto`) ↔ serveur RADIUS (EAP). **MAB** pour les équipements sans supplicant (adresse MAC comme identifiant). Résultat : VLAN dynamique (attributs Tunnel-*), dACL, SGT.
- Modes de secours 802.1X : `authentication event fail action authorize vlan`, `… server dead action authorize vlan`, `authentication open` (monitor mode) pour déployer sans casser.
- ISE/serveur : secret partagé identique, adresse du NAS = source du switch (`ip radius source-interface`), CoA (UDP 1700/3799) pour réévaluer une session.

## Modèles

```
hostname R1
ip domain-name netcorp.lab
crypto key generate rsa modulus 2048
ip ssh version 2
ip ssh server algorithm encryption aes256-gcm aes256-ctr
username admin privilege 15 algorithm-type scrypt secret <secret>
enable algorithm-type scrypt secret <secret>
aaa new-model
tacacs server ISE
 address ipv4 10.10.99.20
 key <secret>
aaa group server tacacs+ G-TACACS
 server name ISE
aaa authentication login default group G-TACACS local
aaa authentication login CONSOLE local
aaa authorization exec default group G-TACACS local if-authenticated
aaa authorization commands 15 default group G-TACACS local
aaa accounting exec default start-stop group G-TACACS
aaa accounting commands 15 default start-stop group G-TACACS
line console 0
 login authentication CONSOLE
line vty 0 4
 transport input ssh
 access-class ACL-ADMIN in
 exec-timeout 10 0
! 802.1X
radius server ISE
 address ipv4 10.10.99.20 auth-port 1812 acct-port 1813
 key <secret>
aaa authentication dot1x default group radius
aaa authorization network default group radius
aaa accounting dot1x default start-stop group radius
dot1x system-auth-control
ip radius source-interface Vlan99
interface e0/2
 switchport mode access
 authentication order dot1x mab
 authentication priority dot1x mab
 authentication port-control auto
 authentication host-mode multi-domain
 authentication event fail action authorize vlan 999
 authentication event server dead action authorize vlan 10
 mab
 dot1x pae authenticator
 dot1x timeout tx-period 5
 spanning-tree portfast
```

## Vérifier

| Commande | Bon signe |
|---|---|
| `show ip ssh` / `show ssh` | version 2, sessions ouvertes |
| `show aaa servers` | serveur `UP`, compteurs de réponses, pas de `timeouts` qui montent |
| `test aaa group G-TACACS admin <mdp> legacy` / `… new-code` | `User successfully authenticated` |
| `show tacacs` / `show radius statistics` | requêtes/réponses |
| `show authentication sessions [interface e0/2 details]` | méthode (dot1x/mab), état `Authorized`, VLAN attribué, dACL |
| `show dot1x all [details]` | PAE authenticator, états des ports |
| `debug aaa authentication` / `debug radius` (lab) | échanges Access-Request / Access-Accept, attributs reçus |
| `show privilege`, `show parser view` | niveau obtenu après connexion |

## Dépanner en cinq questions

1. **Plus personne ne se connecte après `aaa new-model` ?** Liste `default` vers un serveur injoignable sans `local` ; depuis la session encore ouverte, ajoute `local`. Toujours garder la console en `local`/`none`.
2. **Serveur refuse (reject) ?** Secret partagé, utilisateur/groupe côté serveur, adresse NAS non déclarée (source-interface), horloge pour les certificats.
3. **Authentifié mais privilège 1 ?** Pas d'autorisation exec (`aaa authorization exec`), ou profil côté serveur sans `priv-lvl=15` / `shell:priv-lvl`.
4. **802.1X : port en échec/boucle ?** Supplicant absent (passe en MAB), `authentication order`, port en trunk, `dot1x pae authenticator` manquant, VLAN attribué inexistant sur le switch.
5. **MAB refusé ?** Format de la MAC côté serveur, politique de groupe, `authentication open` pour observer sans bloquer.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [0.02 · La CLI Cisco IOS-XE](../../tome-0-fondations/0.02-cli-ios-xe/)
- [0.04 · Linux pour l'ingénieur réseau](../../tome-0-fondations/0.04-linux-reseau/)
- [1.10 · Accès sécurisé : SSH, AAA local et RADIUS](../../tome-1-ccna/1.10-aaa-radius/)
- [1.18 · Réseaux sans fil : notions RF et contrôleur 9800-CL](../../tome-1-ccna/1.18-sans-fil/)
- [NC.03 · NetCorp 03 : le siège de Paris](../../fil-rouge-netcorp/netcorp-03-le-siege/)
- [NC.06 · NetCorp 06 : la sécurisation](../../fil-rouge-netcorp/netcorp-06-la-securisation/)
- [2.22 · IPsec avancé : VTI, IKEv2 et FlexVPN](../../tome-2-ccnp/2.22-ipsec-flexvpn/)
- [2.27 · Gestion sécurisée : VRF de gestion, SSH, NTP authentifié, Syslog et SNMPv3 avancés](../../tome-2-ccnp/2.27-gestion-securisee/)
- [2.28 · AAA avancé : TACACS+ et RADIUS avec des serveurs Linux](../../tome-2-ccnp/2.28-aaa-tacacs-radius/)
- [2.31 · Cisco ISE : déploiement et administration des équipements (TACACS+)](../../tome-2-ccnp/2.31-ise-premiers-pas/)
- [2.32 · Contrôle d'accès au réseau : 802.1X, MAB et VLAN dynamiques avec ISE](../../tome-2-ccnp/2.32-dot1x-mab-ise/)
- [2.34 · Sans-fil avancé : WPA3, itinérance entre contrôleurs, ancre invités et FlexConnect](../../tome-2-ccnp/2.34-sans-fil-9800/)
- [2.37 · Python et Netmiko : inventaire, sauvegarde, déploiement et conformité](../../tome-2-ccnp/2.37-python-netmiko/)
- [2.38 · NETCONF, RESTCONF et YANG](../../tome-2-ccnp/2.38-netconf-restconf-yang/)
- [M.04 · Exploitation et conformité : sauvegardes, audits, durcissement](../../parcours-metier/m04-exploitation-conformite/)
- [3.01 · ASAv : interfaces, niveaux de sécurité, NAT et politiques](../../tome-3-ccie/3.01-asav-nat-politiques/)
- [4.10 · Sécurité de l'infrastructure en profondeur : couche 2, plan de gestion, CoPP, iACL et uRPF](../../tome-4-objectif-ccie/4.10-securite-infrastructure/)
<!-- labgen:fiche-labs:end -->
