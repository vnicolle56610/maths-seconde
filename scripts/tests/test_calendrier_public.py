"""Le passage du temps ne publie ni documents ni états supplémentaires."""
import datetime as dt
import json
from dataclasses import replace
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import publier_devoirs_blancs as p
import calendrier_public as calendrier


class CalendrierTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.docs = Path(self.tmp.name)
        for nom, valeur in [("DOCS_ROOT", self.docs), ("RUBRIQUE_ROOT", self.docs / "preparer-evaluation")]:
            contexte = patch.object(p, nom, valeur)
            contexte.start()
            self.addCleanup(contexte.stop)
        self.jour = dt.date(2026, 12, 14)
        self.devoir = p.DevoirBlanc(
            id="MT3", date=self.jour, duree="30 min", calculatrice="interdite",
            notions=("N07",), dossier=self.docs / "preparations_privees",
            sujet="DEVOIR_BLANC_MT3.pdf", corrige="CORRIGE_DEVOIR_BLANC_MT3.pdf",
            sujet_prevu=self.jour, corrige_prevu=self.jour, etat="sujet")
        destination = p.destination(self.devoir, self.devoir.sujet)
        destination.parent.mkdir(parents=True)
        destination.write_bytes(b"%PDF")

    def exporter(self, devoirs):
        calendrier.exporter(p, devoirs, self.jour, p.Rapport())
        return (self.docs / "assets/calendrier.json").read_text()

    def test_expiration_et_prochaine_evaluation_sans_source_privee(self):
        suivant = replace(self.devoir, id="MT4", date=dt.date(2027, 1, 18), etat="annonce",
                          sujet="DEVOIR_BLANC_MT4.pdf", corrige="CORRIGE_DEVOIR_BLANC_MT4.pdf")
        donnees = json.loads(self.exporter([self.devoir, suivant]))["versions"]
        self.assertIn("Mini-test 3", donnees[0]["accueil"])
        self.assertIn("Mini-test 4", donnees[1]["accueil"])
        self.assertNotIn("Mini-test 3", donnees[1]["accueil"])
        self.assertIn("Retrouver les cours et TD", donnees[-1]["accueil"])
        self.assertIn('class="evaluation-archive"', donnees[1]["preparation"])
        self.assertFalse((self.docs / "preparations_privees").exists())

    def test_pas_de_publication_au_passage_des_dates(self):
        secret = replace(self.devoir, id="DS99", etat="non_publie",
                         sujet="DEVOIR_BLANC_SECRET.pdf", corrige="CORRIGE_DEVOIR_BLANC_SECRET.pdf")
        texte = self.exporter([self.devoir, secret])
        for interdit in ["SECRET", "DS99", "preparations_privees", "CORRIGE_DEVOIR_BLANC_MT3.pdf"]:
            self.assertNotIn(interdit, texte)
        self.assertEqual(list(self.docs.rglob("*.pdf")), [p.destination(self.devoir, self.devoir.sujet)])

    def test_refus_document_manquant(self):
        with self.assertRaises(ValueError):
            self.exporter([replace(self.devoir, etat="sujet_et_corrige")])

    def test_simulation_sans_ecriture(self):
        calendrier.exporter(p, [self.devoir], self.jour, p.Rapport(), True)
        self.assertFalse((self.docs / "assets").exists())


if __name__ == "__main__":
    unittest.main()
