# TP UNIX — 4IIR G9

Administration Unix — 4IIR — Groupe 9

Comptes rendus des travaux pratiques réalisés sous **Red Hat Enterprise Linux 9**
(encadrante : Mme Berraho Sanae, 2026/2027).

| TP | Sujet | Rapport |
|---|---|---|
| TP2 | Configuration des paramètres du boot loader GRUB2 | [`TP2/`](TP2/) (.docx et .pdf) |
| TP3 | Cibles systemd, gestion des services et journalctl | [`TP3/`](TP3/) (.docx et .pdf) |
| TP4 | Gestion des paquetages sous Linux | [`TP4/`](TP4/) (.pdf) |
| TP5 | Intégration dans les réseaux sous Linux | [`TP5/`](TP5/) (.pdf) |

## Contenu du dépôt
```
TP2/        rapport TP2 (Word + PDF)
TP3/        rapport TP3 (Word + PDF)
TP4/        rapport TP4 (PDF)
TP5/        rapport TP5 (PDF)
scripts/    tp2_collect.sh, tp3_collect.sh : exécution des commandes et collecte des sorties
            build_reports.py : génération des rapports avec les captures
```

## Reproduire
```bash
sudo bash scripts/tp2_collect.sh      # sur la VM RHEL 9
sudo bash scripts/tp3_collect.sh
python3 scripts/build_reports.py captures_all/ sortie/ "Nom Prénom"
```
