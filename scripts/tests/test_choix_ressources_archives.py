"""Choix des ressources publiées et conservation des documents dans les archives."""
import datetime as dt
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import guider_ressources as guide
import publier_devoirs_blancs as publication


class ChoixTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.docs = Path(self.temp.name)
        self.page = self.docs / 'notions/N07-vecteurs.md'
        self.page.parent.mkdir()
        for path in ['cours/cours.pdf', 'td/td.pdf', 'cours/non_publie.pdf',
                     'parcours-guide/fiche.pdf', 'automatismes/qcm-N07-vecteurs.md',
                     'preparer-evaluation/index.md']:
            p = self.docs / path
            p.parent.mkdir(exist_ok=True)
            p.write_text('test')
        self.texte = '''# N07 — Vecteurs

<!-- AUTO-DOCS:START -->
- [Cours](../cours/cours.pdf)
- [TD](../td/td.pdf)
<!-- AUTO-DOCS:END -->
<!-- PARCOURS-GUIDE:START -->
### Parcours guidé
- [Fiche](../parcours-guide/fiche.pdf)
<!-- PARCOURS-GUIDE:END -->
<!-- AUTO-EVAL:START -->
- Pour réviser : [Ancien devoir](../preparer-evaluation/index.md#ds1-2026-2027)
- Évaluée au mini-test : [Devoir blanc](../preparer-evaluation/index.md#mt3-2026-2027)
<!-- AUTO-EVAL:END -->

## Notions essentielles
Mon explication mathématique, conservée.
'''

    def test_quatre_besoins_et_aucune_ressource_non_publiee(self):
        texte = guide.actualiser_orientation(self.texte, self.page)
        for mot in ('Je découvre', 'Je m’entraîne', 'Je reprends les bases', 'Je prépare un contrôle'):
            self.assertIn(mot, texte)
        self.assertIn('href="../../preparer-evaluation/#mt3-2026-2027"', texte)
        self.assertIn('href="../../cours/cours.pdf"', texte)
        self.assertIn('href="../../automatismes/qcm-N07-vecteurs/"', texte)
        self.assertNotIn('non_publie.pdf', texte)
        self.assertNotIn('corrigé', guide.contenu_orientation(self.texte, self.page))

    def test_retrait_des_liens_et_ressources(self):
        texte = guide.actualiser_orientation(self.texte, self.page)
        texte = texte.replace('- [Fiche](../parcours-guide/fiche.pdf)', '')
        (self.docs / 'cours/cours.pdf').unlink()
        nouveau = guide.actualiser_orientation(texte, self.page)
        contenu = nouveau.split(guide.START)[1].split(guide.END)[0]
        self.assertNotIn('Voir les fiches guidées', contenu)
        self.assertNotIn('../cours/cours.pdf', contenu)
        self.assertIn('#notions-essentielles', contenu)

    def test_idempotence_et_conservation(self):
        texte = guide.actualiser_orientation(self.texte, self.page)
        self.assertEqual(guide.actualiser_orientation(texte, self.page), texte)
        avant, apres = texte.split(guide.START)[0], texte.split(guide.END)[1]
        self.assertEqual((avant + apres).replace('\n\n\n\n', '\n\n'), self.texte)
        self.assertIn('Mon explication mathématique, conservée.', texte)

    def test_aucun_lien_vers_fichier_absent_ou_hors_docs(self):
        self.assertFalse(guide.lien_disponible(self.page, '../../hors_site.pdf'))
        self.assertFalse(guide.lien_disponible(self.page, '../cours/absent.pdf'))
        self.assertFalse(guide.lien_disponible(self.page, 'https://exemple.fr/cours.pdf'))

    def test_plusieurs_cours_ne_privilegie_pas_une_partie(self):
        (self.docs / 'cours/partie2.pdf').write_text('test')
        texte = self.texte.replace('- [Cours]', '- [Partie 2](../cours/partie2.pdf)\n- [Cours]')
        self.assertIn('href="#documents"', guide.contenu_orientation(texte, self.page))
        self.assertIn('Choisir une partie du cours', guide.contenu_orientation(texte, self.page))

    def test_ancre_du_parcours_en_une_partie(self):
        texte = self.texte.replace('### Parcours guidé', '### Parcours guidé (partie 1)')
        self.assertIn('href="#parcours-guide-partie-1"', guide.contenu_orientation(texte, self.page))

    def test_zone_incomplete_refusee(self):
        with self.assertRaises(ValueError):
            guide.actualiser_orientation(self.texte + guide.START, self.page)


class ArchivesTest(unittest.TestCase):
    def setUp(self):
        self.jour = dt.date(2026, 12, 10)
        self.passe = publication.DevoirBlanc(
            id='DS1', date=dt.date(2026, 11, 24), duree='50 min', calculatrice='interdite',
            notions=('N07',), dossier=Path('/tmp'), sujet='DEVOIR_BLANC_DS1.pdf',
            corrige='CORRIGE_DEVOIR_BLANC_DS1.pdf', sujet_prevu=None, corrige_prevu=None,
            etat='sujet_et_corrige')
        self.futur = publication.DevoirBlanc(
            id='MT3', date=dt.date(2026, 12, 16), duree='30 min', calculatrice='interdite',
            notions=('N07',), dossier=Path('/tmp'), sujet='DEVOIR_BLANC_MT3.pdf',
            corrige='CORRIGE_DEVOIR_BLANC_MT3.pdf', sujet_prevu=None, corrige_prevu=None,
            etat='sujet')

    def test_archive_repliee_ancre_conservee_futur_ouvert(self):
        with patch.object(publication, 'page_notion', return_value=None):
            texte = publication.contenu_index([self.passe, self.futur], self.jour)
        self.assertIn('<details class="evaluation-archive" id="ds1-2026-2027"', texte)
        self.assertNotIn('id="mt3-2026-2027" markdown=', texte)
        self.assertIn('### Mini-test 3', texte)
        self.assertNotIn(' open', texte)
        self.assertIn('N07', texte)
        self.assertIn('mardi 24 novembre 2026', texte)

    def test_tous_les_documents_de_l_entree_sont_conserves(self):
        with patch.object(publication, 'page_notion', return_value=None):
            ancien = '\n'.join(publication.lignes_entree(self.passe, self.jour)[2:])
            nouveau = publication.contenu_index([self.passe], self.jour)
        self.assertIn(ancien, nouveau)
        self.assertIn('DEVOIR_BLANC_DS1.pdf', nouveau)
        self.assertIn('CORRIGE_DEVOIR_BLANC_DS1.pdf', nouveau)


if __name__ == '__main__':
    unittest.main()
