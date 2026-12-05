#!/usr/bin/env python3
"""
Importe les nouveaux mots (new_words.sql) dans la base SQLite de HANGMAN.

Utilisation (dans le dossier du projet, là où se trouve db.sqlite3) :
    python3 import_words.py                    # utilise ./db.sqlite3 et ./new_words.sql
    python3 import_words.py chemin/db.sqlite3  # autre base

- Une copie de sauvegarde de la base est faite avant toute modification.
- INSERT OR IGNORE : les mots déjà présents (même langue + même mot) sont ignorés ;
  les mots existants et leur compteur nbTimesChosen ne sont jamais modifiés.
- Le script peut être relancé sans risque (il n'ajoutera rien la 2e fois).
"""
import os
import shutil
import sqlite3
import sys
from datetime import datetime

here = os.path.dirname(os.path.abspath(__file__))
db_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.getcwd(), "db.sqlite3")
sql_path = os.path.join(here, "new_words.sql")

if not os.path.exists(db_path):
    sys.exit("Base introuvable : %s" % db_path)
if not os.path.exists(sql_path):
    sys.exit("Fichier introuvable : %s" % sql_path)


def compter(con):
    lignes = con.execute(
        "SELECT lang, difficulty, COUNT(*) FROM app_wordslist GROUP BY lang, difficulty"
    ).fetchall()
    total = {}
    for lang, diff, n in lignes:
        total.setdefault(lang, {})[diff] = n
    return total


def afficher(titre, total):
    noms = {"A": "Arabe", "E": "Anglais", "F": "Français"}
    print(titre)
    for lang in sorted(total):
        d = total[lang]
        print("  %-9s facile=%-4d moyen=%-4d difficile=%-4d total=%d" % (
            noms.get(lang, lang), d.get("E", 0), d.get("N", 0), d.get("H", 0), sum(d.values())))


sauvegarde = "%s.bak_%s" % (db_path, datetime.now().strftime("%Y%m%d_%H%M%S"))
shutil.copy2(db_path, sauvegarde)
print("Sauvegarde : %s" % sauvegarde)

con = sqlite3.connect(db_path)
try:
    avant = compter(con)
except sqlite3.OperationalError:
    sys.exit("Table app_wordslist introuvable : est-ce bien la base de HANGMAN ?")
afficher("\nAvant :", avant)

with open(sql_path, encoding="utf-8") as f:
    con.executescript(f.read())
con.commit()

apres = compter(con)
afficher("\nAprès :", apres)
nb = sum(sum(d.values()) for d in apres.values()) - sum(sum(d.values()) for d in avant.values())
print("\n%d mot(s) ajouté(s)." % nb)
con.close()
