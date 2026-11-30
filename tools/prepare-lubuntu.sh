#!/usr/bin/env bash
# =============================================================================
# prepare-lubuntu.sh - RoadToCCIE
# Personnalise une fois pour toutes l'image Lubuntu d'EVE-NG (a lancer en root
# sur le serveur EVE) :
#   - mot de passe connu pour l'utilisateur de la session ;
#   - clavier en disposition US, adaptee a la console HTML5 d'EVE (qui envoie
#     les caracteres tapes : avec un clavier AZERTY, tout arrive correctement
#     sauf les accents).
#
#   ./prepare-lubuntu.sh [dossier-image] [utilisateur] [mot-de-passe] [disposition]
#   Valeurs par defaut : /opt/unetlab/addons/qemu/linux-lubuntu-20.04  jud  lubuntu  us
#
# Le script refuse de modifier l'image si un noeud demarre ou un noeud deja
# cree (disque differentiel dans /opt/unetlab/tmp) s'appuie dessus : arrete
# ces noeuds et fais un "Wipe" dans EVE avant de le lancer.
# Une copie de l'image d'origine est conservee (<disque>.orig).
# =============================================================================
set -euo pipefail

IMG_DIR=${1:-/opt/unetlab/addons/qemu/linux-lubuntu-20.04}
USER_NAME=${2:-jud}
PASS=${3:-lubuntu}
LAYOUT=${4:-us}
QEMU_IMG=/opt/qemu/bin/qemu-img
[[ -x $QEMU_IMG ]] || QEMU_IMG=qemu-img

die()  { echo "ERREUR : $*" >&2; exit 1; }
log()  { echo "==> $*"; }

[[ $EUID -eq 0 ]] || die "a lancer en root sur le serveur EVE-NG."
[[ -d $IMG_DIR ]] || die "dossier introuvable : $IMG_DIR"
DISK=$(find "$IMG_DIR" -maxdepth 1 -name '*.qcow2' | sort | head -1)
[[ -n $DISK ]] || die "aucun disque .qcow2 dans $IMG_DIR"
log "Image : $DISK (utilisateur $USER_NAME, clavier $LAYOUT)"

# 1. L'image ne doit pas etre utilisee (noeud demarre ou deja cree)
USERS=()
while IFS= read -r f; do
  info=$("$QEMU_IMG" info -U "$f" 2>/dev/null || "$QEMU_IMG" info "$f" 2>/dev/null || true)
  if [[ $info == *"backing file: $DISK"* ]]; then USERS+=("$f"); fi
done < <(find /opt/unetlab/tmp -name '*.qcow2' 2>/dev/null)
if (( ${#USERS[@]} )); then
  echo "Ces noeuds deja crees s'appuient sur l'image (modifier l'image les corromprait) :"
  printf '  %s\n' "${USERS[@]}"
  die "fais un Wipe de ces noeuds dans EVE, puis relance."
fi

# 2. Outils
if ! command -v virt-customize >/dev/null; then
  log "Installation de libguestfs-tools"
  apt-get update -qq && apt-get install -y -qq libguestfs-tools
fi
export LIBGUESTFS_BACKEND=direct

# 3. Sauvegarde
if [[ ! -e $DISK.orig ]]; then
  log "Sauvegarde : $DISK.orig"
  cp --sparse=always "$DISK" "$DISK.orig"
fi

# 4. Personnalisation
AUTOSTART=$'[Desktop Entry]\nType=Application\nName=RoadToCCIE - clavier\nComment=Disposition adaptee a la console HTML5 d EVE-NG\nExec=sh -c "sleep 3; setxkbmap '"$LAYOUT"'"\nX-LXQt-Need-Tray=false\n'
log "Personnalisation de l'image (1 a 2 minutes)"
virt-customize -a "$DISK" \
  --password "$USER_NAME:password:$PASS" \
  --run-command "sed -i -E 's/^XKBLAYOUT=.*/XKBLAYOUT=\"$LAYOUT\"/; s/^XKBVARIANT=.*/XKBVARIANT=\"\"/' /etc/default/keyboard" \
  --run-command "for f in /home/$USER_NAME/.config/lxqt/session.conf /etc/xdg/lxqt/session.conf; do if [ -f \"\$f\" ]; then sed -i -E 's/^layout=.*/layout=$LAYOUT/; s/^variant=.*/variant=/' \"\$f\"; fi; done; true" \
  --write "/etc/xdg/autostart/roadtoccie-clavier.desktop:$AUTOSTART"

/opt/unetlab/wrappers/unl_wrapper -a fixpermissions 2>/dev/null || true
log "Termine. Les nouveaux noeuds (ou ceux remis a zero par un Wipe) utilisent l'image modifiee."
log "Mot de passe de $USER_NAME : $PASS - pour revenir en arriere : mv \"$DISK.orig\" \"$DISK\""
