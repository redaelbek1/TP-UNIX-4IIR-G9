# Captures à fournir

## Automatiques (scripts)
`tp2_collect.sh` et `tp3_collect.sh` exécutent toutes les commandes du terminal et
enregistrent leur vraie sortie dans `captures_tp2/` et `captures_tp3/`
(fichiers `tp2_01.txt`, `tp3_14.txt`…). Le générateur les transforme en captures de terminal.
Tu peux aussi remplacer n'importe quel fichier par une vraie capture d'écran
en la nommant `<id>.png` (ex. `tp3_04.png`) : elle est prioritaire.

## Manuelles (captures d'écran de la fenêtre de la VM)
| Nom du fichier | Ce qu'il faut capturer |
|---|---|
| `captures_tp2/tp2_m1.png` | Menu GRUB après redémarrage (compte à rebours 10 s, entrées « Redemarrer » et « Arreter le systeme ») |
| `captures_tp2/tp2_m2.png` | Édition d'une entrée (touche `e`) avec `rd.break` ajouté à la fin de la ligne `linux` |
| `captures_tp2/tp2_m3.png` | Shell `switch_root:/#` : `mount -o remount,rw /sysroot`, `chroot /sysroot`, `passwd`, `touch /.autorelabel` |
| `captures_tp2/tp2_m4.png` | Connexion root réussie avec le nouveau mot de passe |
| `captures_tp2/tp2_m5.png` | Demande d'utilisateur / mot de passe GRUB en appuyant sur `e` |
| `captures_tp3/tp3_m1.png` | Écran après `systemctl isolate multi-user.target` (console texte) |
| `captures_tp3/tp3_m2.png` | Écran après `systemctl --no-wall rescue` (mode secours) |

Ordre conseillé pour le TP2 : script → reboot (m1) → partie 4 (m2, m3, m4) →
relancer le script et répondre « o » au mot de passe GRUB → reboot (m5) →
`rm /boot/grub2/user.cfg`.
