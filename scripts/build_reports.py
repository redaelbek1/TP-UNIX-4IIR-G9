#!/usr/bin/env python3
"""Génère TP2 et TP3 (.docx + .pdf) à partir des sorties collectées sur la VM.
Usage : python3 build_reports.py <dossier_captures> <dossier_sortie> [Nom Prénom]
 - <id>.png  : capture d'écran manuelle (prioritaire)
 - <id>.txt  : sortie texte des scripts -> rendue en capture de terminal
 - sinon     : cadre « Capture à insérer »
"""
import os, sys, subprocess, textwrap
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from PIL import Image, ImageDraw, ImageFont

CAP, OUT = sys.argv[1], sys.argv[2]
STUDENT = sys.argv[3] if len(sys.argv) > 3 else "Nom Prénom"
os.makedirs(OUT, exist_ok=True)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
BLUE = RGBColor(0x1F, 0x3A, 0x5F)

# ---------------------------------------------------------------- rendu terminal
def render_terminal(txt_path, png_path, max_lines=45, width=110):
    raw = open(txt_path, encoding="utf-8", errors="replace").read().rstrip("\n").splitlines()
    lines = []
    for l in raw:
        l = l.replace("\t", "    ")
        lines += textwrap.wrap(l, width, drop_whitespace=False) or [""]
    if len(lines) > max_lines:
        lines = lines[:max_lines - 1] + ["[... sortie tronquée pour le rapport ...]"]
    font = ImageFont.truetype(MONO, 15)
    lh, pad, bar = 20, 14, 28
    W = int(font.getlength("M" * width)) + 2 * pad
    H = bar + pad * 2 + lh * len(lines)
    img = Image.new("RGB", (W, H), (30, 30, 30))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, bar], fill=(55, 55, 55))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([12 + i * 20, 8, 24 + i * 20, 20], fill=c)
    d.text((W // 2 - 60, 6), "root@rhel9: ~", font=font, fill=(200, 200, 200))
    y = bar + pad
    for l in lines:
        col = (110, 220, 110) if l.startswith("[root@") else (225, 225, 225)
        d.text((pad, y), l, font=font, fill=col); y += lh
    img.save(png_path)

# ---------------------------------------------------------------- helpers docx
def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:fill"), hexcolor)
    tcPr.append(s)

class Report:
    def __init__(self, tp, titre, objectifs):
        self.doc = Document(); self.n = 0; self.missing = []
        st = self.doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
        for s in self.doc.sections:
            s.left_margin = s.right_margin = Cm(2); s.top_margin = s.bottom_margin = Cm(2)
        for lvl, size in ((1, 15), (2, 12.5)):
            h = self.doc.styles[f"Heading {lvl}"]; h.font.color.rgb = BLUE; h.font.size = Pt(size)
        self.cover(tp, titre, objectifs)

    def cover(self, tp, titre, objectifs):
        d = self.doc
        for _ in range(4): d.add_paragraph()
        for txt, size, bold in (("Administration Unix — 4IIR", 14, False),
                                (f"Compte rendu du TP n° {tp}", 22, True),
                                (titre, 16, True)):
            p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(txt); r.font.size = Pt(size); r.bold = bold; r.font.color.rgb = BLUE
        d.add_paragraph()
        p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run(f"Réalisé par : {STUDENT}\n").font.size = Pt(13)
        p.add_run("Encadré par : Mme Berraho Sanae\n").font.size = Pt(13)
        p.add_run("Environnement : Red Hat Enterprise Linux 9\nAnnée universitaire 2026/2027").font.size = Pt(12)
        d.add_page_break()
        d.add_heading("Objectifs du TP", 1)
        for o in objectifs: d.add_paragraph(o, style="List Bullet")

    def h1(self, t): self.doc.add_heading(t, 1)
    def h2(self, t): self.doc.add_heading(t, 2)
    def p(self, t):  self.doc.add_paragraph(t)

    def cmd(self, lines):
        t = self.doc.add_table(rows=1, cols=1); c = t.cell(0, 0); shade(c, "F2F2F2")
        para = c.paragraphs[0]
        for i, l in enumerate(lines):
            r = para.add_run(("" if i == 0 else "\n") + l)
            r.font.name = "Consolas"; r.font.size = Pt(9.5)
        self.doc.add_paragraph()

    def capture(self, cid, legend):
        self.n += 1
        png, txt = os.path.join(CAP, cid + ".png"), os.path.join(CAP, cid + ".txt")
        if not os.path.exists(png) and os.path.exists(txt):
            png = os.path.join(OUT, "_img", cid + ".png"); os.makedirs(os.path.dirname(png), exist_ok=True)
            render_terminal(txt, png)
        if os.path.exists(png):
            w, h = Image.open(png).size
            width = Cm(17) if w / h > 0.9 else Cm(11)
            self.doc.add_picture(png, width=width)
            self.doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        else:
            self.missing.append(cid)
            t = self.doc.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER
            c = t.cell(0, 0); shade(c, "FFF4E5")
            pp = c.paragraphs[0]; pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = pp.add_run(f"\n[ Insérer ici la capture {cid} ]\n"); r.bold = True
            r.font.color.rgb = RGBColor(0xB2, 0x6A, 0x00)
        cap = self.doc.add_paragraph(); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cap.add_run(f"Figure {self.n} : {legend}"); r.italic = True; r.font.size = Pt(9.5)

    def save(self, name):
        path = os.path.join(OUT, name + ".docx"); self.doc.save(path)
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", OUT, path],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        print(name, "-> captures manquantes :", ", ".join(self.missing) or "aucune")

# ================================================================ TP2
def tp2():
    R = Report(2, "Configuration des paramètres du Boot Loader GRUB2",
               ["Comprendre le rôle de GRUB2 dans la séquence de démarrage.",
                "Comprendre la génération du fichier grub.cfg à partir de /etc/default/grub et /etc/grub.d/.",
                "Modifier le délai, l'entrée par défaut et ajouter des entrées personnalisées.",
                "Réinitialiser le mot de passe root avec rd.break et protéger GRUB par mot de passe."])
    R.h1("Partie 1 : Découverte de GRUB2 et du processus de démarrage")
    R.h2("1. Rôle de GRUB2")
    R.p("GRUB2 est le chargeur de démarrage par défaut de RHEL 9. Lancé par le firmware (BIOS ou UEFI), "
        "il affiche le menu, charge en mémoire le noyau (vmlinuz) et l'image initramfs, puis transmet "
        "le contrôle au noyau avec sa ligne de commande.")
    R.h2("2. Identifier le mode de démarrage (BIOS ou UEFI)")
    R.cmd(['[ -d /sys/firmware/efi ] && echo "Mode UEFI" || echo "Mode BIOS (Legacy)"'])
    R.p("Le répertoire /sys/firmware/efi n'existe que si la machine a démarré en UEFI. Le mode obtenu "
        "détermine l'emplacement de grub.cfg : /boot/grub2/grub.cfg en BIOS, /boot/efi/EFI/redhat/grub.cfg "
        "en UEFI (sur RHEL 9 ce dernier n'est qu'un relais vers /boot/grub2/grub.cfg).")
    R.capture("tp2_01", "Mode de démarrage du système")
    R.h2("3. Contenu de /boot")
    R.cmd(["ls -l /boot", "ls -l /boot/grub2", "ls -l /boot/loader/entries/"])
    R.p("On y identifie : vmlinuz-<version> (noyau compressé), initramfs-<version>.img (système de fichiers "
        "racine temporaire), loader/entries/ (un fichier .conf par noyau au format BLS) et grub2/ "
        "(grubenv, polices, modules et grub.cfg).")
    R.capture("tp2_02", "Contenu de /boot, /boot/grub2 et /boot/loader/entries")
    R.h2("4. Noyau en cours d'exécution et noyaux installés")
    R.cmd(["uname -r", "rpm -q kernel-core"])
    R.p("uname -r donne la version du noyau actuellement chargé ; rpm -q kernel-core liste tous les noyaux "
        "installés. Chaque noyau installé possède une entrée BLS dans /boot/loader/entries/.")
    R.capture("tp2_03", "Noyau courant et noyaux installés")

    R.h1("Partie 2 : Analyse de la configuration de GRUB2")
    R.p("grub.cfg ne se modifie pas directement : il est généré par grub2-mkconfig à partir de "
        "/etc/default/grub (paramètres globaux) et des scripts de /etc/grub.d/.")
    R.h2("1. Le fichier /etc/default/grub")
    R.cmd(["cat /etc/default/grub"])
    R.capture("tp2_04", "Contenu initial de /etc/default/grub")
    R.p("GRUB_TIMEOUT fixe le délai du menu, GRUB_DEFAULT=saved indique que l'entrée par défaut est lue "
        "dans grubenv, GRUB_CMDLINE_LINUX contient les paramètres passés au noyau (ex. rhgb quiet), et "
        "GRUB_ENABLE_BLSCFG=true active la Boot Loader Specification.")
    R.h2("2. Les scripts de /etc/grub.d/")
    R.cmd(["ls -l /etc/grub.d/"])
    R.capture("tp2_05", "Scripts de /etc/grub.d/")
    R.p("grub2-mkconfig exécute ces scripts par ordre alphabétique : 00_header (variables de base), "
        "01_users (mot de passe), 10_linux (entrées des noyaux via blscfg), 30_uefi-firmware, "
        "40_custom (entrées personnalisées). Seuls les scripts exécutables (droit x) sont pris en compte.")

    R.h1("Partie 3 : Génération et modification de la configuration")
    R.h2("1. Sauvegarde des fichiers de configuration")
    R.cmd(["cp -p /etc/default/grub /root/grub.default.bak",
           "cp -p /etc/grub.d/40_custom /root/40_custom.bak",
           "cp -p /boot/grub2/grub.cfg /root/grub.cfg.bak"])
    R.p("Une erreur dans GRUB2 peut empêcher le démarrage : on garde donc une copie (l'option -p conserve "
        "droits et dates).")
    R.capture("tp2_06", "Sauvegarde des fichiers")
    R.h2("2 et 3. Délai du menu et entrée par défaut")
    R.cmd(["nano /etc/default/grub", "GRUB_TIMEOUT=10", "GRUB_TIMEOUT_STYLE=menu", "GRUB_DEFAULT=1"])
    R.p("Le menu s'affiche désormais 10 secondes (GRUB_TIMEOUT_STYLE=menu force son affichage), et "
        "GRUB_DEFAULT=1 sélectionne la deuxième entrée (la numérotation commence à 0).")
    R.capture("tp2_07", "/etc/default/grub après modification")
    R.h2("4. Entrées « Redemarrer » et « Arreter le systeme »")
    R.cmd(['menuentry "Redemarrer" {', '    echo "Redemarrer le systeme..."', '    reboot', '}',
           'menuentry "Arreter le systeme" {', '    echo "Arret du systeme..."', '    halt', '}'])
    R.p("Ces entrées sont ajoutées à /etc/grub.d/40_custom ; elles utilisent les commandes internes de "
        "GRUB2 reboot et halt.")
    R.capture("tp2_08", "Contenu de /etc/grub.d/40_custom")
    R.h2("5. Régénération de grub.cfg")
    R.cmd(["grub2-mkconfig -o /boot/grub2/grub.cfg"])
    R.p("Les modifications ne sont prises en compte qu'après régénération. On vérifie dans grub.cfg le "
        "nouveau timeout, l'entrée par défaut et les deux menuentry.")
    R.capture("tp2_09", "Régénération et vérification de grub.cfg")
    R.p("Après redémarrage, le menu reste affiché 10 secondes, la deuxième entrée est présélectionnée et "
        "les deux nouvelles entrées apparaissent :")
    R.capture("tp2_m1", "Menu GRUB après redémarrage")

    R.h1("Partie 4 : Réinitialisation du mot de passe root")
    R.p("Au menu GRUB, on sélectionne le système puis on appuie sur « e ». Sur la ligne commençant par "
        "linux, on ajoute rd.break : le démarrage s'arrête dans l'initramfs, avant que systemd ne prenne "
        "le relais. Ctrl+x démarre avec cette ligne modifiée.")
    R.capture("tp2_m2", "Ajout de rd.break sur la ligne linux")
    R.cmd(["mount -o remount,rw /sysroot", "chroot /sysroot", "passwd", "touch /.autorelabel", "exit", "exit"])
    R.p("La vraie racine est montée en lecture seule sur /sysroot : on la remonte en lecture/écriture, "
        "puis chroot en fait la racine courante. passwd change le mot de passe root ; comme il recrée "
        "/etc/shadow sans contexte SELinux, /.autorelabel force une re-labellisation au démarrage suivant.")
    R.capture("tp2_m3", "Shell switch_root : remount, chroot, passwd, autorelabel")
    R.capture("tp2_m4", "Connexion root avec le nouveau mot de passe")

    R.h1("Partie 5 : Protection de GRUB par mot de passe")
    R.p("Sans protection, n'importe qui ayant accès à la console peut éditer les entrées (comme en partie 4) "
        "et devenir root, utiliser la console GRUB ou démarrer un autre système non sécurisé.")
    R.cmd(["grub2-setpassword", "cd /boot/grub2/ ; ls", "cat user.cfg"])
    R.p("grub2-setpassword stocke dans /boot/grub2/user.cfg un hachage PBKDF2-SHA512 du mot de passe "
        "(jamais le mot de passe en clair).")
    R.capture("tp2_15", "Fichier user.cfg et mot de passe haché")
    R.cmd(["grub2-mkconfig -o /boot/grub2/grub.cfg", "reboot"])
    R.capture("tp2_16", "Régénération de grub.cfg")
    R.p("Au redémarrage, la touche « e » demande désormais l'utilisateur (root) et le mot de passe GRUB :")
    R.capture("tp2_m5", "Authentification demandée par GRUB")
    R.cmd(["rm /boot/grub2/user.cfg"])
    R.p("Supprimer user.cfg retire la protection.")
    R.h1("Conclusion")
    R.p("Ce TP montre que GRUB2 se configure de façon indirecte : on modifie /etc/default/grub et "
        "/etc/grub.d/, puis grub2-mkconfig génère grub.cfg. La partie 4 montre qu'un accès physique à la "
        "console suffit à prendre le contrôle de root, d'où la nécessité de protéger GRUB par mot de passe.")
    R.save("TP2_Configuration_GRUB2")

# ================================================================ TP3
def tp3():
    R = Report(3, "Configuration des cibles et gestion des services par systemd",
               ["Comprendre le fonctionnement des cibles (targets) systemd.",
                "Manipuler les commandes utiles des cibles.",
                "Gérer les services avec systemctl.",
                "Maîtriser la journalisation et le dépannage avec journalctl."])
    S = lambda cid, cmds, txt, leg: (R.cmd(cmds), R.p(txt), R.capture(cid, leg))
    R.h1("Atelier 1 : Bases de systemd et systemctl")
    R.h2("1. Vérifier que le système utilise systemd"); S("tp3_01", ["systemctl --version"],
        "La commande affiche la version de systemd installée ainsi que les options de compilation.", "Version de systemd")
    R.h2("2. Vérifier le gestionnaire de démarrage"); S("tp3_02", ["ps aux | head -2"],
        "Le processus de PID 1 est /usr/lib/systemd/systemd : le système est bien géré par systemd.", "Processus de PID 1")
    R.h2("3. Emplacement de systemd et systemctl"); S("tp3_03", ["whereis systemd", "whereis systemctl"],
        "whereis donne les emplacements des binaires, fichiers de configuration et pages de manuel.", "Emplacements de systemd et systemctl")
    R.h2("4. Temps de démarrage"); S("tp3_04", ["systemd-analyze"],
        "Le temps total est décomposé en noyau, initrd et espace utilisateur ; la cible graphique ou multi-user est atteinte à la fin.", "Temps de démarrage")
    R.h2("5. Temps par unité"); S("tp3_05", ["systemd-analyze blame"],
        "Les unités sont triées par durée d'initialisation décroissante, ce qui désigne les services qui ralentissent le démarrage.", "systemd-analyze blame")
    R.h2("6. Chaîne critique"); S("tp3_06", ["systemd-analyze critical-chain"],
        "Le temps après @ indique quand l'unité est devenue active, celui après + sa durée de démarrage. Cette chaîne montre les dépendances qui conditionnent la durée totale.", "Chaîne critique du démarrage")

    R.h1("Atelier 2 : Configurer les cibles systemd")
    R.p("Les cibles remplacent les anciens niveaux d'exécution : runlevel devient systemctl list-units --type target, et telinit devient systemctl isolate.")
    R.h2("1. Cible par défaut"); S("tp3_07", ["systemctl get-default"],
        "La commande résout le lien symbolique /etc/systemd/system/default.target.", "Cible par défaut")
    R.h2("2. Cibles chargées"); S("tp3_08", ["systemctl list-units --type target"],
        "Pour chaque cible : UNIT (nom), LOAD (chargée), ACTIVE et SUB (états d'activation) et DESCRIPTION.", "Cibles chargées")
    R.h2("3. Modifier la cible par défaut"); S("tp3_09", ["systemctl set-default multi-user.target"],
        "systemctl recrée le lien default.target vers multi-user.target ; la cible d'origine a ensuite été rétablie pour garder l'interface graphique.", "Changement de la cible par défaut")
    R.h2("4. Modifier la cible actuelle")
    R.cmd(["systemctl isolate multi-user.target", "systemctl --no-wall rescue"])
    R.p("isolate active la cible demandée et ses dépendances et arrête immédiatement toutes les autres unités : l'interface graphique disparaît. rescue bascule en mode secours (mono-utilisateur) ; --no-wall évite d'envoyer le message d'avertissement aux utilisateurs.")
    R.capture("tp3_m1", "Après systemctl isolate multi-user.target")
    R.capture("tp3_m2", "Mode rescue")
    R.h2("5. Unités défaillantes"); S("tp3_10", ["systemctl --failed"],
        "Liste les unités en état failed, utile pour le dépannage.", "Unités défaillantes")
    R.h2("6. Service activé au démarrage ?"); S("tp3_11", ["systemctl is-enabled sshd.service"],
        "« enabled » signifie que sshd sera démarré automatiquement au boot.", "is-enabled sshd")
    R.h2("7. Service en cours d'exécution ?"); S("tp3_12", ["systemctl status crond.service"],
        "status affiche l'état (Loaded, Active), le PID principal, le cgroup et les dernières lignes du journal.", "Statut de crond")

    R.h1("Atelier 3 : Gestion de services par systemctl")
    R.h2("1. Liste des services"); S("tp3_13", ["systemctl list-unit-files --type=service"],
        "La colonne STATE indique enabled, disabled, static (activable seulement comme dépendance) ou masked.", "Fichiers d'unité de type service")
    R.h2("2. Démarrer, redémarrer, arrêter, recharger sshd"); S("tp3_14",
        ["systemctl start sshd.service", "systemctl restart sshd.service", "systemctl stop sshd.service", "systemctl reload sshd.service"],
        "reload relit la configuration sans arrêter le service. Exécuté juste après stop, il échoue car on ne peut pas recharger un service inactif ; après un nouveau start, il réussit.", "start / restart / stop / reload de sshd")
    R.h2("3. Statut de sshd"); S("tp3_15", ["systemctl status sshd.service"],
        "Le service est active (running) avec son PID principal.", "Statut de sshd")
    R.h2("4. crond est-il actif ?"); S("tp3_16", ["systemctl is-active crond.service"],
        "Renvoie active ou inactive (code de retour 0 si actif).", "is-active crond")
    R.h2("5. Activer crond au démarrage"); S("tp3_17", ["systemctl enable crond.service"],
        "enable crée un lien dans multi-user.target.wants/ : le service démarrera au boot.", "enable crond")
    R.h2("6. Désactiver crond au démarrage"); S("tp3_18", ["systemctl disable crond.service"],
        "disable supprime ce lien ; le service tourne toujours mais ne démarrera plus au boot. Il a été réactivé ensuite.", "disable crond")
    R.h2("7. Masquer / démasquer un service"); S("tp3_19", ["systemctl mask httpd.service", "systemctl unmask httpd.service"],
        "mask lie l'unité à /dev/null : toute tentative de démarrage est refusée (« Unit httpd.service is masked »). unmask supprime ce lien.", "mask / unmask httpd")
    R.h2("8. Envoyer un signal d'arrêt"); S("tp3_20", ["systemctl kill sshd", "systemctl status sshd"],
        "kill envoie SIGTERM (par défaut) à tous les processus du service ; le statut montre ensuite le service arrêté. sshd a été relancé après.", "kill sshd")

    R.h1("Atelier 4 : Journalisation avec journalctl")
    R.h2("1. Journaux depuis le dernier démarrage"); S("tp3_21", ["journalctl -b"], "-b limite l'affichage au démarrage courant.", "journalctl -b")
    R.h2("2. Logs en temps réel"); S("tp3_22", ["journalctl -f"], "-f suit le journal en continu ; le message envoyé avec logger apparaît en direct (arrêt avec Ctrl+C).", "journalctl -f")
    R.h2("3. Logs du service SSH"); S("tp3_23", ["journalctl -u sshd.service"], "-u filtre sur une unité.", "journalctl -u sshd")
    R.h2("4. Logs SSH en temps réel"); S("tp3_24", ["journalctl -u sshd.service -f"], "Le redémarrage de sshd lancé pendant le suivi apparaît en direct.", "journalctl -u sshd -f")
    R.h2("5. Filtrer par priorité"); S("tp3_25", ["journalctl -p err", "journalctl -p warning", "journalctl -p info"],
        "-p affiche le niveau demandé et tous les niveaux plus graves (emerg, alert, crit, err, warning, notice, info, debug).", "Filtrage par priorité")
    R.h2("6. Depuis une date ou une heure"); S("tp3_26", ['journalctl --since "today"', 'journalctl --since "HH:MM"', 'journalctl --since "AAAA-MM-JJ hh:mm:ss"'],
        "--since (et --until) délimitent une fenêtre de temps.", "Filtrage par date")
    R.h2("7. Les 20 dernières entrées"); S("tp3_27", ["journalctl -n 20"], "-n N affiche les N dernières lignes.", "journalctl -n 20")
    R.h2("8. Formats de sortie"); S("tp3_28", ["journalctl -u sshd.service -o json", "-o json-pretty", "-o cat", "-o verbose"],
        "json sert au traitement automatique, json-pretty est sa version lisible, cat n'affiche que les messages et verbose affiche tous les champs de métadonnées (_PID, _UID, _SYSTEMD_UNIT…).", "Formats de sortie")

    R.h1("Atelier supplémentaire : service personnalisé")
    R.h2("1. Script"); S("tp3_29", ["cat /usr/local/bin/custom_service.sh"], "Le script écrit un message dans /tmp/custom_service_output.txt.", "Script custom_service.sh")
    R.h2("2. Fichier d'unité"); S("tp3_30", ["cat /etc/systemd/system/custom_service.service"],
        "[Unit] décrit le service, [Service] indique la commande lancée, [Install] le rattache à multi-user.target pour enable.", "Fichier custom_service.service")
    R.h2("3. Gestion du service"); S("tp3_31", ["systemctl daemon-reload", "systemctl enable custom_service.service", "systemctl start custom_service.service"],
        "daemon-reload fait relire les fichiers d'unité à systemd ; enable crée le lien dans multi-user.target.wants/.", "Activation et démarrage")
    R.h2("4. Vérification"); S("tp3_32", ["systemctl status custom_service.service", "cat /tmp/custom_service_output.txt"],
        "Le script se termine aussitôt, donc le service passe à inactive (dead) avec un code de sortie 0/SUCCESS ; le fichier contient bien le message.", "Vérification du service")
    R.h1("Conclusion")
    R.p("systemd centralise le démarrage (cibles), la gestion des services (systemctl) et la journalisation (journalctl). Ces outils permettent d'analyser le démarrage, de contrôler finement les services et de diagnostiquer les problèmes à partir du journal.")
    R.save("TP3_Cibles_Services_Journalctl")

tp2(); tp3()
