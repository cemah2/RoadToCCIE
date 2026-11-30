#!/usr/bin/env bash
# =============================================================================
# prepare-eve-images.sh - RoadToCCIE
# Prepare les images manquantes sur EVE-NG Pro (a lancer en root sur le serveur EVE).
#
#   ./prepare-eve-images.sh           Etape 1 : telecharge les images libres
#                                     (Ubuntu Server 24.04, VyOS Stream) + dockers EVE
#   ./prepare-eve-images.sh --inbox   Etape 2 : installe les fichiers editeurs que tu as
#                                     deposes dans /root/inbox (Fortinet, Cisco, Microsoft...)
#   ./prepare-eve-images.sh --help
#
# Le script ne supprime ni n'ecrase jamais un disque ou une image existante.
# =============================================================================
set -euo pipefail

QEMU_DIR="${QEMU_DIR:-/opt/unetlab/addons/qemu}"
INBOX="${INBOX:-/root/inbox}"
QEMU_IMG="${QEMU_IMG:-/opt/qemu/bin/qemu-img}"
[[ -x "$QEMU_IMG" ]] || QEMU_IMG="$(command -v qemu-img || true)"
UNL_WRAPPER="/opt/unetlab/wrappers/unl_wrapper"

UBUNTU_BASE="https://releases.ubuntu.com/24.04"
VYOS_VER="2026.03"
VYOS_URL="https://community-downloads.vyos.dev/stream/${VYOS_VER}/vyos-${VYOS_VER}-generic-amd64.iso"
VYOS_PUBKEY="RWTR1ty93Oyontk6caB9WqmiQC4fgeyd/ejgRxCRGd2MQej7nqebHneP"

c_ok=$'\e[32m'; c_warn=$'\e[33m'; c_err=$'\e[31m'; c_off=$'\e[0m'
log()  { printf '%s[+]%s %s\n' "$c_ok" "$c_off" "$*"; }
warn() { printf '%s[!]%s %s\n' "$c_warn" "$c_off" "$*"; }
die()  { printf '%s[x]%s %s\n' "$c_err" "$c_off" "$*" >&2; exit 1; }

CREATED=()

preflight() {
  [[ $EUID -eq 0 ]] || die "Lance ce script en root."
  [[ -d "$QEMU_DIR" ]] || die "$QEMU_DIR introuvable : es-tu bien sur le serveur EVE-NG ?"
  [[ -n "$QEMU_IMG" ]] || die "qemu-img introuvable."
  local free_gb
  free_gb=$(df -BG --output=avail "$QEMU_DIR" | tail -1 | tr -dc '0-9')
  log "Espace libre sur $QEMU_DIR : ${free_gb} Go"
  (( free_gb >= 100 )) || warn "Moins de 100 Go libres : ISE et SD-WAN risquent de manquer de place."
}

# new_disk <chemin dossier> <nom.qcow2> <taille> : cree un disque vide (thin) s'il n'existe pas
new_disk() {
  local dir="$1" name="$2" size="$3"
  if [[ -e "$dir/$name" ]]; then
    warn "$dir/$name existe deja, je n'y touche pas."
  else
    "$QEMU_IMG" create -f qcow2 "$dir/$name" "$size" >/dev/null
    log "Disque vide cree : $dir/$name ($size, alloue a la demande)"
  fi
}

# place <fichier source> <nom du dossier image> <nom cible> : deplace sans jamais ecraser
place() {
  local src="$1" dir="$QEMU_DIR/$2" dst="$3"
  mkdir -p "$dir"
  if [[ -e "$dir/$dst" ]]; then
    warn "$dir/$dst existe deja : $(basename "$src") reste dans l'inbox."
    return 1
  fi
  mv "$src" "$dir/$dst"
  log "$(basename "$src") -> $dir/$dst"
  CREATED+=("$2")
}

# download <url> <destination> : reprend un telechargement interrompu
download() {
  local url="$1" dst="$2"
  if [[ -s "$dst" ]]; then
    warn "$dst deja present, telechargement ignore."
    return 0
  fi
  log "Telechargement : $url"
  curl -fL --retry 3 --continue-at - -o "$dst.part" "$url"
  mv "$dst.part" "$dst"
}

# ---------------------------------------------------------------- etape 1 ---

get_ubuntu() {
  local name="linux-ubuntu-24.04-server" dir sums iso sum
  dir="$QEMU_DIR/$name"
  mkdir -p "$dir"
  sums=$(curl -fsSL "$UBUNTU_BASE/SHA256SUMS") || die "Impossible de lire $UBUNTU_BASE/SHA256SUMS"
  iso=$(awk '{f=$2; sub(/^\*/,"",f)} f ~ /live-server-amd64\.iso$/ {print f}' <<<"$sums" | sort -V | tail -1)
  [[ -n "$iso" ]] || die "ISO Ubuntu Server introuvable dans SHA256SUMS."
  sum=$(awk -v want="$iso" '{f=$2; sub(/^\*/,"",f)} f==want {print $1}' <<<"$sums")
  download "$UBUNTU_BASE/$iso" "$dir/cdrom.iso"
  echo "$sum  $dir/cdrom.iso" | sha256sum -c --quiet - \
    || die "Checksum Ubuntu invalide : supprime $dir/cdrom.iso et relance."
  log "Ubuntu $iso : checksum SHA256 OK."
  new_disk "$dir" virtioa.qcow2 20G
  CREATED+=("$name")
}

get_vyos() {
  local name="vyos-$VYOS_VER" dir sig
  dir="$QEMU_DIR/$name"
  mkdir -p "$dir"
  download "$VYOS_URL" "$dir/cdrom.iso"
  if command -v minisign >/dev/null 2>&1; then
    sig=$(mktemp)
    curl -fsSL -o "$sig" "$VYOS_URL.minisig"
    minisign -Vm "$dir/cdrom.iso" -x "$sig" -P "$VYOS_PUBKEY" >/dev/null \
      || die "Signature VyOS invalide : supprime $dir/cdrom.iso et relance."
    rm -f "$sig"
    log "VyOS $VYOS_VER : signature minisign OK."
  else
    warn "minisign absent : signature VyOS non verifiee (apt install minisign pour l'activer)."
  fi
  new_disk "$dir" virtioa.qcow2 10G
  CREATED+=("$name")
}

get_dockers() {
  log "Installation des conteneurs EVE (eve-gui-server, wireshark, firefox, desktop) : plusieurs Go."
  if apt-get update -qq && apt-get install -y eve-ng-dockers; then
    log "Conteneurs EVE installes."
  else
    warn "Echec de l'installation d'eve-ng-dockers : verifie l'acces aux depots EVE."
  fi
}

# ---------------------------------------------------------------- etape 2 ---

process_inbox() {
  if [[ ! -d "$INBOX" ]]; then
    mkdir -p "$INBOX"
    warn "Dossier $INBOX cree : depose-y les fichiers editeurs puis relance avec --inbox."
    return 0
  fi
  shopt -s nullglob
  local f name ver dir tmp qcow found=0
  for f in "$INBOX"/*; do
    [[ -f "$f" ]] || continue
    name=$(basename "$f")
    [[ "$name" == *.part ]] && continue
    found=1

    # ISO compressees (ex. installeur Netgate) : on decompresse d'abord
    if [[ "$name" == *.iso.gz ]]; then
      log "Decompression de $name"
      gunzip "$f"
      f="${f%.gz}"; name="${name%.gz}"
    fi

    case "$name" in
      FGT_VM64_KVM-v*.zip)                                   # FortiGate-VM
        ver=$(sed -E 's/^FGT_VM64_KVM-v([0-9]+\.[0-9]+\.[0-9]+).*/\1/' <<<"$name")
        dir="fortinet-FGT-v$ver"
        tmp=$(mktemp -d)
        unzip -q "$f" -d "$tmp"
        qcow=$(find "$tmp" -name 'fortios.qcow2' -o -name '*.qcow2' | head -1)
        if [[ -n "$qcow" ]] && place "$qcow" "$dir" virtioa.qcow2; then
          new_disk "$QEMU_DIR/$dir" virtiob.qcow2 30G       # disque de logs
          rm -f "$f"
        else
          warn "Aucun .qcow2 exploitable dans $name"
        fi
        rm -rf "$tmp" ;;

      ise-*.SPA.x86_64.iso)                                  # Cisco ISE
        ver=$(sed -E 's/^ise-([0-9]+\.[0-9]+\.[0-9]+\.[0-9]+).*/\1/' <<<"$name")
        dir="ise-$ver"
        if place "$f" "$dir" cdrom.iso; then new_disk "$QEMU_DIR/$dir" virtioa.qcow2 300G; fi ;;

      viptela-vmanage-*-genericx86-64.qcow2)                 # SD-WAN Manager
        ver=$(sed -E 's/^viptela-vmanage-(.+)-genericx86-64\.qcow2$/\1/' <<<"$name")
        dir="vtmgmt-$ver"
        if place "$f" "$dir" virtioa.qcow2; then new_disk "$QEMU_DIR/$dir" virtiob.qcow2 100G; fi ;;

      viptela-bond-*-genericx86-64.qcow2)                    # SD-WAN Validator, image dediee (versions recentes)
        ver=$(sed -E 's/^viptela-bond-(.+)-genericx86-64\.qcow2$/\1/' <<<"$name")
        place "$f" "vtbond-$ver" virtioa.qcow2 || true ;;

      viptela-edge-*-genericx86-64.qcow2)                    # SD-WAN Validator sur image vEdge Cloud (20.9 et avant)
        ver=$(sed -E 's/^viptela-edge-(.+)-genericx86-64\.qcow2$/\1/' <<<"$name")
        place "$f" "vtbond-$ver" virtioa.qcow2 || true ;;

      *.ova|*_vhd.tar.gz)
        warn "$name : format VMware/Hyper-V, inutile pour EVE. Prends la version .qcow2." ;;

      viptela-smart-*-genericx86-64.qcow2)                   # SD-WAN Controller (vSmart)
        ver=$(sed -E 's/^viptela-smart-(.+)-genericx86-64\.qcow2$/\1/' <<<"$name")
        place "$f" "vtsmart-$ver" virtioa.qcow2 || true ;;

      c8000v-universalk9*.qcow2|c8000v-universalk9*.iso)     # Catalyst 8000V
        ver=$(sed -E 's/^c8000v-universalk9[^.]*\.([0-9]+\.[0-9]+\.[0-9]+[a-z]?)\..*/\1/' <<<"$name")
        dir="c8000v-${ver//./-}"
        if [[ "$name" == *.qcow2 ]]; then
          place "$f" "$dir" virtioa.qcow2 || true
        elif place "$f" "$dir" cdrom.iso; then
          new_disk "$QEMU_DIR/$dir" virtioa.qcow2 16G
        fi ;;

      C9800-CL-universalk9*.iso)                             # Catalyst 9800-CL (facultatif)
        ver="${name#C9800-CL-universalk9.}"; ver="${ver%.iso}"
        dir="c9800cl-$ver"
        if place "$f" "$dir" cdrom.iso; then new_disk "$QEMU_DIR/$dir" virtioa.qcow2 16G; fi ;;

      *SERVER_EVAL*.iso|winserver2025*.iso)                  # Windows Server 2025 eval
        dir="winserver-2025-eval"
        if place "$f" "$dir" cdrom.iso; then new_disk "$QEMU_DIR/$dir" hda.qcow2 80G; fi ;;

      *CLIENTENTERPRISEEVAL*.iso|win11*.iso)                 # Windows 11 Enterprise eval
        dir="win-11-ent-25h2"
        if place "$f" "$dir" cdrom.iso; then new_disk "$QEMU_DIR/$dir" hda.qcow2 80G; fi ;;

      netgate-installer*.iso|pfSense-CE-*.iso)               # pfSense CE
        dir="pfsense-2.9.0"
        if place "$f" "$dir" cdrom.iso; then new_disk "$QEMU_DIR/$dir" virtioa.qcow2 16G; fi ;;

      cEOS*-lab-*.tar*)
        warn "$name : image Docker Arista, on l'importera plus tard avec les labs multi-constructeurs." ;;

      *)
        warn "Fichier non reconnu, ignore : $name" ;;
    esac
  done
  (( found )) || warn "$INBOX est vide."
}

# ------------------------------------------------------------------ fin ---

summary() {
  if [[ -x "$UNL_WRAPPER" ]]; then
    "$UNL_WRAPPER" -a fixpermissions
    log "Permissions EVE corrigees."
  fi
  if (( ${#CREATED[@]} )); then
    printf '\nImages preparees :\n'
    printf '%s\n' "${CREATED[@]}" | sort -u | sed 's/^/  - /'
  fi
  cat <<EOF

Fichiers editeurs : depose-les dans $INBOX (WinSCP / scp) puis lance : $0 --inbox

Pour les images installees depuis un ISO (dossier contenant cdrom.iso) :
  1. Cree un lab, ajoute le noeud, demarre-le et fais l'installation (VNC ou console).
  2. Eteins le noeud proprement, puis integre l'installation dans l'image de base :
       cd /opt/unetlab/tmp/<pod>/<lab-uuid>/<node-id>/
       /opt/qemu/bin/qemu-img commit virtioa.qcow2      (hda.qcow2 pour Windows)
  3. Supprime cdrom.iso du dossier de l'image, puis relance : $UNL_WRAPPER -a fixpermissions
EOF
}

case "${1:-}" in
  "")       preflight; mkdir -p "$INBOX"; get_ubuntu; get_vyos; get_dockers; summary ;;
  --inbox)  preflight; process_inbox; summary ;;
  -h|--help) sed -n '2,13p' "$0" | sed 's/^# \{0,1\}//' ;;
  *)        die "Option inconnue : $1 (voir --help)" ;;
esac
