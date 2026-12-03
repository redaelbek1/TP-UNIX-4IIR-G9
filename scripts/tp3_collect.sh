#!/bin/bash
# =====================================================================
#  TP3 - Cibles, services systemd et journalctl (RHEL 9) - collecte
#  Usage (en root, depuis la console de la VM, pas via SSH) :
#        bash tp3_collect.sh
#  Résultat : dossier captures_tp3/ (une sortie texte par question)
# =====================================================================
[ "$(id -u)" -eq 0 ] || { echo "Lancer en root : sudo bash $0"; exit 1; }

OUT="$(pwd)/captures_tp3"
mkdir -p "$OUT"
P="[root@$(hostname -s) ~]#"
export SYSTEMD_PAGER=cat SYSTEMD_COLORS=0

run() {
  local id="$1"; shift
  { echo "$P $*"; bash -c "$*" 2>&1; echo; } | tee -a "$OUT/$id.txt"
}
rm -f "$OUT"/tp3_*.txt

echo "### Atelier 1 : bases de systemd"
run tp3_01 'systemctl --version'
run tp3_02 'ps aux | head -2'
run tp3_03 'whereis systemd'
run tp3_03 'whereis systemctl'
run tp3_04 'systemd-analyze'
run tp3_05 'systemd-analyze blame | head -20'
run tp3_06 'systemd-analyze critical-chain'

echo "### Atelier 2 : cibles"
ORIG_TARGET=$(systemctl get-default)
run tp3_07 'systemctl get-default'
run tp3_08 'systemctl list-units --type target --no-pager'
run tp3_09 'systemctl set-default multi-user.target'
run tp3_09 'systemctl get-default'
run tp3_09 "systemctl set-default $ORIG_TARGET"     # on remet la cible d'origine
run tp3_10 'systemctl --failed --no-pager'
run tp3_11 'systemctl is-enabled sshd.service'
run tp3_12 'systemctl status crond.service --no-pager'

echo "### Atelier 3 : gestion des services"
run tp3_13 'systemctl list-unit-files --type=service --no-pager | head -30'
run tp3_14 'systemctl start sshd.service && echo "start : OK"'
run tp3_14 'systemctl restart sshd.service && echo "restart : OK"'
run tp3_14 'systemctl stop sshd.service && echo "stop : OK"'
run tp3_14 'systemctl reload sshd.service && echo "reload : OK"'
run tp3_14 'systemctl start sshd.service && echo "start : OK"'
run tp3_14 'systemctl reload sshd.service && echo "reload : OK"'
run tp3_15 'systemctl status sshd.service --no-pager'
run tp3_16 'systemctl is-active crond.service'
run tp3_17 'systemctl enable crond.service; systemctl is-enabled crond.service'
run tp3_18 'systemctl disable crond.service; systemctl is-enabled crond.service'
systemctl enable crond.service >/dev/null 2>&1          # état d'origine
run tp3_19 'systemctl mask httpd.service'
run tp3_19 'systemctl start httpd.service'
run tp3_19 'systemctl unmask httpd.service'
run tp3_20 'systemctl kill sshd'
run tp3_20 'systemctl status sshd --no-pager'
systemctl start sshd >/dev/null 2>&1                    # on relance SSH

echo "### Atelier 4 : journalctl"
run tp3_21 'journalctl -b --no-pager | head -25'
( sleep 2; logger "TP3 : message de test pour journalctl -f" ) &
run tp3_22 'timeout 6 journalctl -f'
run tp3_23 'journalctl -u sshd.service --no-pager | tail -15'
( sleep 2; systemctl restart sshd ) &
run tp3_24 'timeout 8 journalctl -u sshd.service -f'
run tp3_25 'journalctl -p err -b --no-pager | tail -10'
run tp3_25 'journalctl -p warning -b --no-pager | tail -10'
run tp3_25 'journalctl -p info -b --no-pager | tail -10'
H=$(date -d '-1 hour' +%H:%M); D=$(date +%F)
run tp3_26 'journalctl --since "today" --no-pager | head -10'
run tp3_26 "journalctl --since \"$H\" --no-pager | head -10"
run tp3_26 "journalctl --since \"$D 00:00:00\" --no-pager | head -10"
run tp3_27 'journalctl -n 20 --no-pager'
run tp3_28 'journalctl -u sshd.service -o json -n 1 --no-pager | cut -c1-400'
run tp3_28 'journalctl -u sshd.service -o json-pretty -n 1 --no-pager'
run tp3_28 'journalctl -u sshd.service -o cat -n 10 --no-pager'
run tp3_28 'journalctl -u sshd.service -o verbose -n 1 --no-pager'

echo "### Atelier supplémentaire : service personnalisé"
cat > /usr/local/bin/custom_service.sh <<'EOF'
#!/bin/bash
echo "Bonjour depuis le service personnalisé de systemd" > /tmp/custom_service_output.txt
EOF
chmod +x /usr/local/bin/custom_service.sh
cat > /etc/systemd/system/custom_service.service <<'EOF'
[Unit]
Description=Service personnalisé de test

[Service]
ExecStart=/bin/bash /usr/local/bin/custom_service.sh

[Install]
WantedBy=multi-user.target
EOF
run tp3_29 'cat /usr/local/bin/custom_service.sh'
run tp3_30 'cat /etc/systemd/system/custom_service.service'
run tp3_31 'systemctl daemon-reload'
run tp3_31 'systemctl enable custom_service.service'
run tp3_31 'systemctl start custom_service.service'
run tp3_32 'systemctl status custom_service.service --no-pager'
run tp3_32 'cat /tmp/custom_service_output.txt'

echo
echo "Terminé. Sorties enregistrées dans : $OUT"
echo "Prends aussi les 2 captures manuelles (isolate / rescue), voir LISTE_CAPTURES.md."
