#!/usr/bin/env python3
"""Aiguiller l'élève vers les ressources déjà publiées d'une notion.

Ce module ne copie ni ne publie de document. Il lit les zones publiques des
pages et garde tous leurs contenus. Appelé aussi par les deux générateurs de
publication afin que les raccourcis suivent les ajouts et retraits de liens.
"""
from __future__ import annotations

import html
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

START = '<!-- CHOIX-RESSOURCES:START -->'
END = '<!-- CHOIX-RESSOURCES:END -->'
LINK = re.compile(r'\[([^\]]+)\]\(([^\s)]+)\)')


def zone(texte: str, nom: str) -> str:
    debut, fin = f'<!-- {nom}:START -->', f'<!-- {nom}:END -->'
    if debut not in texte or fin not in texte:
        return ''
    return texte.split(debut, 1)[1].split(fin, 1)[0]


def lien_disponible(page: Path, lien: str) -> bool:
    url = urlsplit(lien)
    if url.scheme or url.netloc or not url.path:
        return False
    cible = (page.parent / unquote(url.path)).resolve()
    return cible.is_relative_to(page.parent.parent.resolve()) and cible.is_file()


def contenu_orientation(texte: str, page: Path) -> str:
    documents = [(titre, lien) for titre, lien in LINK.findall(zone(texte, 'AUTO-DOCS'))
                 if lien_disponible(page, lien)]
    cours = [lien for _, lien in documents if '/cours/' in lien]
    td = [lien for _, lien in documents if '/td/' in lien]
    cartes = []
    if cours:
        cartes.append(('Je découvre', 'Lire le cours et ses exemples.',
                       cours[0] if len(cours) == 1 else '#documents',
                       'Ouvrir le cours' if len(cours) == 1 else 'Choisir une partie du cours'))
    elif re.search(r'^## Notions essentielles\s*$', texte, re.M):
        cartes.append(('Je découvre', 'Relire l’essentiel et un exemple.',
                       '#notions-essentielles', 'Comprendre la notion'))
    exercices = sorted((page.parent.parent / 'automatismes').glob(f'qcm-{page.name[:3]}-*.md'))
    if len(exercices) == 1:
        cartes.append(('Je m’entraîne', 'Essayer une série courte, puis vérifier ma réponse.',
                       f'../automatismes/{exercices[0].stem}/', 'Lancer un entraînement'))
    elif td:
        cartes.append(('Je m’entraîne', 'Chercher les exercices du TD avant de me corriger.',
                       td[0] if len(td) == 1 else '#documents',
                       'Ouvrir le TD' if len(td) == 1 else 'Choisir une partie du TD'))
    fiches = [(titre, lien) for titre, lien in LINK.findall(zone(texte, 'PARCOURS-GUIDE'))
              if '/parcours-guide/' in lien and '_CORRIGE' not in lien.upper()
              and lien_disponible(page, lien)]
    if fiches:
        partie = re.search(r'^### Parcours guidé \(partie (\d+)\)', zone(texte, 'PARCOURS-GUIDE'), re.M)
        ancre_fiches = f'#parcours-guide-partie-{partie[1]}' if partie else '#parcours-guide'
        cartes.append(('Je reprends les bases', 'Choisir une fiche avec un exemple résolu.',
                       ancre_fiches, 'Voir les fiches guidées'))
    evaluations = LINK.findall(zone(texte, 'AUTO-EVAL'))
    futures = LINK.findall('\n'.join(ligne for ligne in zone(texte, 'AUTO-EVAL').splitlines()
                                    if 'Évaluée au ' in ligne))
    if evaluations:
        lien = (futures[0] if futures else evaluations[-1])[1]
        if lien_disponible(page, lien):
            lien = lien.replace('/index.md#', '/#')
            cartes.append(('Je prépare un contrôle', 'Retrouver les savoir-faire et les devoirs blancs.',
                           lien, 'Préparer une évaluation'))
    if not cartes:
        return ''
    lignes = [
        '<nav class="notion-work" aria-labelledby="choisir-mon-travail">',
        '  <h2 id="choisir-mon-travail">Par où commencer ?</h2>',
        '  <div class="notion-work-grid">',
    ]
    for titre, conseil, lien, action in cartes:
        # En HTML brut, MkDocs ne réécrit pas les liens : la sortie de la
        # notion comporte un dossier de plus que son fichier Markdown.
        if lien.startswith('../'):
            lien = '../' + lien
        lignes += [
            f'    <a class="notion-work-card" href="{html.escape(lien, quote=True)}">',
            f'      <strong>{html.escape(titre)}</strong>',
            f'      <span class="notion-work-advice">{html.escape(conseil)}</span>',
            f'      <span class="notion-work-action">{html.escape(action)} <span aria-hidden="true">→</span></span>',
            '    </a>',
        ]
    return '\n'.join(lignes + ['  </div>', '</nav>'])


def actualiser_orientation(texte: str, page: Path) -> str:
    if texte.count(START) != texte.count(END) or texte.count(START) > 1:
        raise ValueError('Zone CHOIX-RESSOURCES mal formée')
    contenu = contenu_orientation(texte, page)
    bloc = f'{START}\n{contenu}\n{END}' if contenu else ''
    if START in texte:
        debut = texte.index(START)
        fin = texte.index(END) + len(END)
        if fin < debut:
            raise ValueError('Zone CHOIX-RESSOURCES inversée')
        return texte[:debut] + bloc + texte[fin:]
    if not bloc:
        return texte
    # Le titre et la navigation entre notions restent les premiers repères.
    ancre = '<!-- NOTION-NAV:END -->'
    if ancre in texte:
        position = texte.index(ancre) + len(ancre)
    else:
        titre = re.search(r'^# .+$', texte, re.M)
        if not titre:
            return texte
        position = titre.end()
    return texte[:position] + '\n\n' + bloc + texte[position:]


def main() -> None:
    docs = Path(__file__).resolve().parents[1] / 'docs'
    count = 0
    for page in sorted((docs / 'notions').glob('N[0-9][0-9]-*.md')):
        texte = page.read_text(encoding='utf-8')
        nouveau = actualiser_orientation(texte, page)
        if nouveau != texte:
            page.write_text(nouveau, encoding='utf-8')
            count += 1
    print(f'Choix des ressources : {count} page(s) mise(s) à jour.')


if __name__ == '__main__':
    main()
