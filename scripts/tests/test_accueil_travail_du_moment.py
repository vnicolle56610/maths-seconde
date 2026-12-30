"""Le nouvel accueil doit suivre le calendrier sans exposer de PDF non publié."""
import datetime as dt
from dataclasses import replace
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import publier_devoirs_blancs as publication


class AccueilTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.docs = Path(self.temp.name)
        for folder in ('notions', 'automatismes', 'preparer-evaluation/2026-2027'):
            (self.docs / folder).mkdir(parents=True, exist_ok=True)
        (self.docs / 'notions/N07-vecteurs.md').write_text(
            '# N07 — Vecteurs & coordonnées\n\n## Documents\n'
            '[Fiche](../parcours-guide/fiche.pdf)\n')
        (self.docs / 'automatismes/qcm-N07-vecteurs.md').write_text('# Entraînement')
        self.index = self.docs / 'mes-classes.md'
        self.index.write_text('Avant\n<!-- AUTO-NOW:START -->\n<!-- AUTO-NOW:END -->\nAprès\n')
        for name, value in [('DOCS_ROOT', self.docs), ('ACCUEIL_PATH', self.docs / 'index.md'), ('CLASSES_PATH', self.index),
                            ('RUBRIQUE_ROOT', self.docs / 'preparer-evaluation')]:
            mock = patch.object(publication, name, value)
            mock.start()
            self.addCleanup(mock.stop)
        self.jour = dt.date(2026, 12, 10)
        self.devoir = publication.DevoirBlanc(
            id='MT3', date=dt.date(2026, 12, 16), duree='30 min', calculatrice='interdite',
            notions=('N07',), dossier=self.docs, sujet='DEVOIR_BLANC_MT3.pdf',
            corrige='CORRIGE_DEVOIR_BLANC_MT3.pdf', sujet_prevu=dt.date(2026, 12, 9),
            corrige_prevu=dt.date(2026, 12, 14), etat='sujet')
        # Même physiquement présents, ces fichiers ne sont pas forcément publiés.
        for filename in (self.devoir.sujet, self.devoir.corrige):
            publication.destination(self.devoir, filename).write_bytes(b'%PDF')

    def render(self, devoirs=None):
        return publication.contenu_travail_du_moment(devoirs or [self.devoir], self.jour)

    def test_annonce_ne_lie_aucun_pdf_meme_present(self):
        texte = self.render([replace(self.devoir, etat='annonce')])
        self.assertNotIn('.pdf', texte)
        self.assertIn('Voir la préparation', texte)

    def test_sujet_sans_corrige_et_acces_directs(self):
        texte = self.render()
        self.assertIn('DEVOIR_BLANC_MT3.pdf', texte)
        self.assertNotIn('CORRIGE_DEVOIR_BLANC_MT3.pdf', texte)
        self.assertIn('qcm-N07-vecteurs/', texte)
        self.assertIn('#parcours-guide', texte)
        self.assertIn('Vecteurs &amp; coordonnées', texte)

    def test_corrige_seulement_si_publie_et_present(self):
        devoir = replace(self.devoir, etat='sujet_et_corrige')
        self.assertIn('CORRIGE_DEVOIR_BLANC_MT3.pdf', self.render([devoir]))
        publication.destination(devoir, devoir.corrige).unlink()
        self.assertNotIn('CORRIGE_DEVOIR_BLANC_MT3.pdf', self.render([devoir]))

    def test_choix_ignore_passes_et_non_publies(self):
        passe = replace(self.devoir, id='MT1', date=dt.date(2026, 10, 7))
        cache = replace(self.devoir, id='MT2', date=dt.date(2026, 12, 11), etat='non_publie')
        suivant = replace(self.devoir, id='DS2', date=dt.date(2027, 1, 20))
        texte = self.render([suivant, cache, passe, self.devoir])
        self.assertIn('Mini-test 3', texte)
        self.assertNotIn('Mini-test 1', texte)
        self.assertNotIn('Mini-test 2', texte)
        self.assertNotIn('DS2', texte)
        fallback = self.render([passe])
        self.assertIn('Retrouver les cours et TD', fallback)
        self.assertNotIn('Prochaine évaluation', fallback)

    def test_regeneration_idempotente_preserve_le_reste(self):
        rapport = publication.Rapport()
        publication.mettre_a_jour_accueil([self.devoir], self.jour, rapport, False)
        premier = self.index.read_text()
        self.assertTrue(premier.startswith('Avant\n'))
        self.assertTrue(premier.endswith('Après\n'))
        publication.mettre_a_jour_accueil([self.devoir], self.jour, rapport, False)
        self.assertEqual(self.index.read_text(), premier)
        self.assertEqual(len(rapport.pages), 1)


if __name__ == '__main__':
    unittest.main()
