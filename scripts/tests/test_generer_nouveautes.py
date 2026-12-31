#!/usr/bin/env python3
"""Tests de la rubrique « Nouveautés » (scripts/generer_nouveautes.py).

Les tests travaillent sur des dates et des chemins fictifs : aucun vrai site
n'est touché.
"""

from __future__ import annotations

import datetime as dt
import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import generer_nouveautes as g

J = dt.date(2026, 11, 15)
PAGES = {
    "N01": ("notions/N01-a/", "Logique"),
    "N02": ("notions/N02-b/", "Nombres"),
    "N05": ("notions/N05-c/", "Équations"),
}


class ClasserTest(unittest.TestCase):
    def test_types(self):
        self.assertEqual(g.classer("parcours-guide/PARCOURS_GUIDE_N05_FICHE_2.pdf"), ("parcours", "N05"))
        self.assertEqual(
            g.classer("parcours-guide/PARCOURS_GUIDE_N06_PARTIE_1_FICHE_1_CORRIGE.pdf"),
            ("corrige_parcours", "N06"),
        )
        self.assertEqual(g.classer("cours/COURS_N04_CALCUL.pdf"), ("cours", "N04"))
        self.assertEqual(g.classer("corriges/CORRIGE_TD_N04_CALCUL.pdf"), ("corrige_td", "N04"))
        self.assertEqual(g.classer("automatismes/qcm-N12-variations.md"), ("automatismes", "N12"))
        self.assertEqual(
            g.classer("preparer-evaluation/2026-2027/DEVOIR_BLANC_MT2_P14_N03.pdf"), ("devoir_blanc", "MT2")
        )
        self.assertEqual(
            g.classer("preparer-evaluation/2026-2027/CORRIGE_DEVOIR_BLANC_DS1_1S.pdf"),
            ("corrige_devoir_blanc", "DS1"),
        )
        self.assertEqual(
            g.classer("preparer-evaluation/2026-2027/apres-mt2/MT2_N04_SUJET_A.pdf"),
            ("apres_evaluation", "MT2"),
        )

    def test_ignores(self):
        for chemin in (
            "assets/images/hero.png",
            "automatismes/figures/N03-fonctions-e787a0b33f.svg",
            "notions/N05-second-degre-i.md",
            "preparer-evaluation/index.md",
            "stylesheets/extra.css",
        ):
            self.assertIsNone(g.classer(chemin), chemin)


class RegrouperTest(unittest.TestCase):
    def test_fiches_et_corriges_le_meme_jour_font_une_ligne(self):
        dates = {
            "docs/parcours-guide/PARCOURS_GUIDE_N05_FICHE_1.pdf": J,
            "docs/parcours-guide/PARCOURS_GUIDE_N05_FICHE_1_CORRIGE.pdf": J,
        }
        lignes = g.regrouper(dates, J)
        self.assertEqual(len(lignes), 1)
        self.assertIn("avec corrigés", g.rendre_ligne(lignes[0], PAGES))
        self.assertIn("#parcours-guide", g.rendre_ligne(lignes[0], PAGES))

    def test_corriges_ajoutes_plus_tard_sont_annonces(self):
        veille = J - dt.timedelta(days=3)
        dates = {
            "docs/parcours-guide/PARCOURS_GUIDE_N05_FICHE_1.pdf": veille,
            "docs/parcours-guide/PARCOURS_GUIDE_N05_FICHE_1_CORRIGE.pdf": J,
        }
        lignes = g.regrouper(dates, J)
        self.assertEqual([l.type for l in lignes], ["corrige_parcours", "parcours"])

    def test_fenetre_et_plafond(self):
        dates = {"docs/cours/COURS_N01_X.pdf": J - dt.timedelta(days=g.JOURS_FENETRE)}
        self.assertEqual(g.regrouper(dates, J), [])
        dates = {
            f"docs/cours/COURS_N0{i}_X.pdf": J - dt.timedelta(days=i) for i in range(1, 8)
        }
        self.assertEqual(len(g.regrouper(dates, J)), g.MAX_LIGNES)

    def test_plages(self):
        self.assertEqual(
            g.plages(["N01", "N02", "N03", "N05"]), [["N01", "N02", "N03"], ["N05"]]
        )


class ZoneTest(unittest.TestCase):
    def test_remplacer_zone(self):
        texte = f"avant\n{g.ZONE_START}\nvieux\n{g.ZONE_END}\naprès\n"
        nouveau = g.remplacer_zone(texte, f"{g.ZONE_START}\nneuf\n{g.ZONE_END}")
        self.assertEqual(nouveau, f"avant\n{g.ZONE_START}\nneuf\n{g.ZONE_END}\naprès\n")

    def test_zone_mal_formee(self):
        with self.assertRaises(ValueError):
            g.remplacer_zone(f"{g.ZONE_START}\n{g.ZONE_START}\n{g.ZONE_END}", "x")



class AccueilNotionsTest(unittest.TestCase):
    def test_tuiles_parcours_et_notion_inconnue(self):
        import tempfile

        with tempfile.TemporaryDirectory() as d:
            docs = Path(d)
            (docs / "notions").mkdir()
            page = docs / "notions/N01-a.md"
            page.write_text("# N01 — Logique\n[Fiche 1](../parcours-guide/X.pdf)\n", encoding="utf-8")
            (docs / "notions/N99-b.md").write_text("# N99 — Nouvelle\n", encoding="utf-8")
            (docs / "accueil_themes.yaml").write_text(
                "- {titre: Logique, couleur: outils, sous_titre: x, notions: {N01: ensembles}}\n", encoding="utf-8"
            )
            base = "a\n<!-- AUTO-NOTIONS:START -->\n<!-- AUTO-NOTIONS:END -->\nb\n"
            texte = g.accueil_notions.mettre_a_jour(base, docs, docs)
            self.assertIn('href="notions/N01-a/#parcours-guide"', texte)
            self.assertNotIn("N99-b/#parcours-guide", texte)
            self.assertIn("Autres notions", texte)
            self.assertIn("Nouvelle", texte)
            self.assertEqual(g.accueil_notions.mettre_a_jour(texte, docs, docs), texte)
            page.write_text("# N01 — Logique\n", encoding="utf-8")
            self.assertNotIn("#parcours-guide", g.accueil_notions.mettre_a_jour(texte, docs, docs))

    def test_site_sans_marqueurs_inchange(self):
        self.assertEqual(g.accueil_notions.mettre_a_jour("abc"), "abc")

    def test_beaucoup_de_notions_sont_comptees(self):
        ligne = g.Ligne(J, "cours", [f"N0{i}" for i in range(1, 8)])
        self.assertIn("et 4 autres", g.rendre_ligne(ligne, PAGES))


class AnnoncesTest(unittest.TestCase):
    def test_fenetre_et_echappement(self):
        import json
        import tempfile

        with tempfile.TemporaryDirectory() as d:
            fichier = Path(d) / "annonces_nouveautes.json"
            fichier.write_text(json.dumps([
                {"date": "2026-12-07", "titre": "Épreuve <2027>", "texte": "réponses courtes",
                 "lien": "automatismes/", "libelle_lien": "Automatismes", "jusqu_au": "2027-01-10"},
                {"date": "2026-11-01", "titre": "Ancienne annonce"},
            ]), encoding="utf-8")
            ancien, g.ANNONCES = g.ANNONCES, fichier
            try:
                actives = g.annonces_actives(dt.date(2027, 1, 10))
                self.assertEqual(len(actives), 1)
                self.assertIn("Épreuve &lt;2027&gt;", actives[0][1])
                self.assertIn('<a href="automatismes/">Automatismes</a>', actives[0][1])
                self.assertEqual(g.annonces_actives(dt.date(2027, 1, 11)), [])
                self.assertEqual(g.annonces_actives(dt.date(2026, 12, 6)), [])
            finally:
                g.ANNONCES = ancien


if __name__ == "__main__":
    unittest.main()
