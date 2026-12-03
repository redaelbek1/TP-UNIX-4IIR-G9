#!/bin/bash
# =====================================================================
#  TP2 - Configuration de GRUB2 (RHEL 9) - collecte automatique
#  Usage (en root sur la VM RHEL 9) :   bash tp2_collect.sh
#  Résultat : dossier captures_tp2/ (une sortie texte par question)
# =====================================================================
[ "$(id -u)" -eq 0 ] || { echo "Lancer en root : sudo bash $0"; exit 1; }

OUT="$(pwd)/captures_tp2"
mkdir -p "$OUT"
P="[root@$(hostname -s) ~]#"

# run <id> <commande> : affiche la commande et sa vraie sortie, et l'enregistre
run() {
  local id="$1"; shift
  { echo "$P $*"; bash -c "$*" 2>&1; echo; } | tee -a "$OUT/$id.txt"
}
rm -f "$OUT"/tp2_*.txt

echo "### Partie 1 : découverte de GRUB2"
run tp2_01 '[ -d /sys/firmware/efi ] && echo "Mode UEFI" || echo "Mode BIOS (Legacy)"'
run tp2_02 'ls -l /boot'
run tp2_02 'ls -l /boot/grub2'
run tp2_02 'ls -l /boot/loader/entries/'
run tp2_03 'uname -r'
run tp2_03 'rpm -q kernel-core'

echo "### Partie 2 : analyse de la configuration"
run tp2_04 'cat /etc/default/grub'
run tp2_05 'ls -l /etc/grub.d/'

echo "### Partie 3 : sauvegarde et modifications"
run tp2_06 'cp -p /etc/default/grub /root/grub.default.bak'
run tp2_06 'cp -p /etc/grub.d/40_custom /root/40_custom.bak'
run tp2_06 'cp -p /boot/grub2/grub.cfg /root/grub.cfg.bak'
run tp2_06 'ls -l /root/*.bak'

# GRUB_TIMEOUT=10, GRUB_TIMEOUT_STYLE=menu, GRUB_DEFAULT=1
sed -i 's/^GRUB_TIMEOUT=.*/GRUB_TIMEOUT=10/' /etc/default/grub
grep -q '^GRUB_TIMEOUT_STYLE=' /etc/default/grub \
  && sed -i 's/^GRUB_TIMEOUT_STYLE=.*/GRUB_TIMEOUT_STYLE=menu/' /etc/default/grub \
  || sed -i '/^GRUB_TIMEOUT=/a GRUB_TIMEOUT_STYLE=menu' /etc/default/grub
sed -i 's/^GRUB_DEFAULT=.*/GRUB_DEFAULT=1/' /etc/default/grub
run tp2_07 'cat /etc/default/grub'

# Entrées personnalisées (ajoutées une seule fois)
if ! grep -q 'menuentry "Redemarrer"' /etc/grub.d/40_custom; then
cat >> /etc/grub.d/40_custom <<'EOF'
menuentry "Redemarrer" {
    echo "Redemarrer le systeme..."
    reboot
}
menuentry "Arreter le systeme" {
    echo "Arret du systeme..."
    halt
}
EOF
fi
run tp2_08 'cat /etc/grub.d/40_custom'

run tp2_09 'grub2-mkconfig -o /boot/grub2/grub.cfg'
run tp2_09 'grep -E "^set timeout|set default|menuentry" /boot/grub2/grub.cfg'

echo
read -r -p "### Partie 5 : définir maintenant le mot de passe GRUB (grub2-setpassword) ? [o/N] " rep
if [[ "$rep" =~ ^[oOyY]$ ]]; then
  echo "$P grub2-setpassword"
  grub2-setpassword            # saisie interactive, non enregistrée
  run tp2_15 'cd /boot/grub2/ && ls'
  run tp2_15 'cat /boot/grub2/user.cfg'
  run tp2_16 'grub2-mkconfig -o /boot/grub2/grub.cfg'
fi

echo
echo "Terminé. Sorties enregistrées dans : $OUT"
echo "Prends maintenant les captures d'écran manuelles (voir LISTE_CAPTURES.md),"
echo "puis envoie le dossier captures_tp2 (zippé) pour générer le rapport."
