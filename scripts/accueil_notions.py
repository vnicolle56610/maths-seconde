#!/usr/bin/env python3
"""Tuiles des notions et questions du jour de la page d'accueil.

Régénère dans docs/index.md les zones AUTO-NOTIONS (une tuile illustrée par
page de docs/notions/, rangée par thème, avec le lien vers le parcours guidé
s'il est publié) et AUTO-QUESTIONS (accueil_questions.yaml).
Appelé par generer_nouveautes.py, donc à chaque publication.

Module identique sur les trois sites. Ce qui est propre à un site est dans
accueil_themes.yaml (thèmes, dessin de chaque notion) et accueil_questions.yaml.
Une notion absente de accueil_themes.yaml n'est jamais perdue : elle s'affiche
dans un bloc « Autres notions ». Dessins disponibles : clés de DESSINS.
"""

from __future__ import annotations

import html
import math
import re
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
NBSP = "\u00a0"

# ---------- petits dessins (64 x 44) ----------
def courbe(f, a, b, X, Y, cls="t", n=16):
    """Courbe lisse : Bézier cubiques, tangentes par dérivation numérique."""
    h = (b - a) / n; d = lambda x: (f(x + 1e-5) - f(x - 1e-5)) / 2e-5
    s = f"M{X(a):.1f} {Y(f(a)):.1f}"
    for i in range(n):
        x, z = a + i*h, a + (i+1)*h
        s += f"C{X(x+h/3):.1f} {Y(f(x)+d(x)*h/3):.1f} {X(z-h/3):.1f} {Y(f(z)-d(z)*h/3):.1f} {X(z):.1f} {Y(f(z)):.1f}"
    return f'<path class="{cls}" d="{s}"/>'
L = lambda x1, y1, x2, y2, c="t": f'<path class="{c}" d="M{x1} {y1}L{x2} {y2}"/>'
P = lambda x, y, r=2.6: f'<circle class="p" cx="{x}" cy="{y}" r="{r}"/>'
C = lambda x, y, r, c="t": f'<circle class="{c}" cx="{x}" cy="{y}" r="{r}"/>'
T = lambda x, y, s, z=11: f'<text x="{x}" y="{y}" font-size="{z}">{s}</text>'
def fl(x1, y1, x2, y2, c="t"):
    a = math.atan2(y2-y1, x2-x1); q = [(x2-6*math.cos(a+e), y2-6*math.sin(a+e)) for e in (.45, -.45)]
    return L(x1, y1, x2, y2, c) + f'<path class="{c}" d="M{q[0][0]:.1f} {q[0][1]:.1f}L{x2} {y2}L{q[1][0]:.1f} {q[1][1]:.1f}"/>'
AX = L(4, 36, 60, 36, "g") + L(12, 41, 12, 3, "g")
X = lambda x: 32 + 9*x
par = lambda k, y0, s=1: courbe(lambda x: s*x*x, -2.3, 2.3, X, lambda y: y0 - k*y)
arbre = L(6,22,28,11)+L(6,22,28,33)+L(28,11,54,5)+L(28,11,54,17)+L(28,33,54,27)+L(28,33,54,39)
cub = lambda x: x**3/3 - x
DESSINS = {
"ensembles": C(25,22,15)+C(39,22,15)+'<path class="f" d="M32 8.7A15 15 0 0 1 32 35.3A15 15 0 0 1 32 8.7Z"/>',
"equation": T(6,28,"3x + 1 = 7",11.5),
"onde": AX+courbe(lambda x: math.sin(x)*10, 0, 6.6, lambda x: 13+7*x, lambda y: 20-y),
"vecteurs": L(8,38,58,38,"g")+L(8,38,8,4,"g")+fl(8,38,50,10)+fl(8,38,34,38),
"parabole_sommet": L(32,3,32,42,"d")+par(6,38)+P(32,38),
"parabole_racines": L(4,26,60,26,"g")+par(6,38)+P(19.3,26)+P(44.7,26),
"secante": AX+courbe(lambda x: x*x, 0, 2.6, lambda x: 12+17*x, lambda y: 35-4.4*y)+L(20,34,55,8.7,"d")+P(24,32.8)+P(50,13),
"tangente": courbe(lambda x: x*x, -1.6, 2.3, lambda x: 25+13*x, lambda y: 37-6*y)+L(27,41,60,10.5,"d")+P(38,31),
"derivee": T(5,29,"f ′(x) = 2x",11.5),
"extremums": courbe(cub, -2.25, 2.25, lambda x: 32+12*x, lambda y: 22-14*y)+L(12,12.7,28,12.7,"d")+L(36,31.3,52,31.3,"d")+P(20,12.7)+P(44,31.3),
"suite": AX+"".join(P(18+8*i, y) for i, y in enumerate((30,18,26,20.5,24,22))),
"suite_geometrique": AX+"".join(P(18+8*i, 33-1.05*1.95**i) for i in range(6)),
"escalier": "".join(f'<rect class="b" x="{9+9*i}" y="{36-6*(i+1)}" width="7" height="{6*(i+1)}"/>' for i in range(5)),
"boucle": T(6,17,"while u &lt; S:",9)+T(14,33,"n = n + 1",9),
"droites": L(4,34,60,34,"g")+L(14,42,14,3,"g")+L(6,38,54,6)+L(12,5,58,40,"d"),
"cercle_trigo": C(32,22,18)+L(11,22,53,22,"g")+L(32,2,32,42,"g")+L(32,22,44.7,9.3)+L(44.7,9.3,44.7,22,"d")+P(44.7,9.3),
"projection": fl(10,36,52,36)+fl(10,36,38,8)+L(38,8,38,36,"d"),
"triangle_angle": '<path class="t" d="M8 38L56 38L36 6Z"/><path class="d" d="M20 38A12 12 0 0 0 16.4 28.4"/>',
"cercle_repere": L(4,34,60,34,"g")+L(12,42,12,3,"g")+C(36,20,14)+P(36,20,2),
"exponentielle": AX+courbe(math.exp, -2.6, 1.5, lambda x: 36+13*x, lambda y: 36-6.8*y),
"decroissance": AX+courbe(lambda x: math.exp(-x), 0, 3.2, lambda x: 12+14*x, lambda y: 36-29*y)+L(12,20,56,20,"d"),
"arbre": arbre,
"arbre_points": arbre+P(28,11,2.4)+P(28,33,2.4)+P(54,5,2)+P(54,17,2)+P(54,27,2)+P(54,39,2),
"barres": "".join(f'<rect class="b" x="{10+9*i}" y="{37-h}" width="6.5" height="{h}"/>' for i, h in enumerate((7,18,30,18,7)))+L(4,37,60,37,"g"),
"bilan": "".join(C(16,y,4)+L(26,y,54,y,"g") for y in (9,22,35))+'<path class="t" d="M13.5 9L15.5 11L19 6.5M13.5 22L15.5 24L19 19.5"/>',
"intervalle": L(4,24,60,24,"g")+L(18,24,46,24)+'<path class="t" d="M22 15H18V33H22M50 15H46V33H50"/>',
"arithmetique": T(4,28,"91 = 7 × 13",11),
"aire": '<path class="t" d="M14 4H50V40H14Z"/><path class="d" d="M37 4V40M14 27H50"/><path class="f" d="M14 4H37V27H14Z"/>',
"affine": L(4,34,60,34,"g")+L(16,42,16,3,"g")+L(6,34,54,6)+P(16,28.2),
"intersection": AX+courbe(lambda x: x*x, -1.7, 2.1, lambda x: 32+12*x, lambda y: 34-7*y)+L(14,32,58,8,"d"),
"triangle": '<path class="t" d="M10 38H54L10 8Z"/><path class="d" d="M17 38V31H10"/>',
"boite": L(6,22,16,22)+L(46,22,58,22)+'<path class="t" d="M16 11H46V33H16ZM6 16V28M58 16V28M28 11V33"/>',
"tableau": '<path class="f" d="M8 6H56V16H8Z"/><path class="t" d="M8 6H56V38H8Z"/>'+L(8,16,56,16)+L(8,27,56,27,"g")+L(24,6,24,38,"g")+L(40,6,40,38,"g"),
"pourcentage": T(9,29,"+ 20 %",15),
"parabole_maximum": AX+courbe(lambda x: x*x, -2.1, 2.1, lambda x: 36+10*x, lambda y: 9+6*y)+P(36,9)+L(36,9,36,36,"d"),
"nuage": AX+"".join(P(x,y,2.3) for x, y in ((18,31),(24,26),(29,28),(35,20),(41,22),(47,13),(53,12))),
"ajustement": AX+"".join(P(x,y,2.1) for x, y in ((18,31),(26,25),(33,24),(41,16),(49,14)))+L(12,34,58,8,"d"),
}


def lire_notions(docs: Path) -> dict[str, tuple[str, str, bool]]:
    """Nxx -> (adresse, titre complet, parcours guidé publié ?)."""
    notions = {}
    for page in sorted((docs / "notions").glob("N[0-9][0-9]-*.md")):
        texte = page.read_text(encoding="utf-8")
        m = re.search(r"^# (?:N\d\d\s*—\s*)?(.+?)\s*$", texte, re.MULTILINE)
        notions[page.name[:3]] = (
            f"notions/{page.stem}/", m[1] if m else page.stem, "](../parcours-guide/" in texte
        )
    return notions


def tuile(num: str, notion: tuple[str, str, bool], nom_dessin: str | None = None) -> str:
    href, titre, guide = notion
    # « I » et « II » ne passent pas seuls à la ligne.
    titre = re.sub(r" (I{1,3}|:)(?= |$)", NBSP + r"\1", html.escape(titre))
    lien = f'<a class="ma-guide" href="{href}#parcours-guide">parcours guidé</a>' if guide else ""
    dessin = DESSINS[nom_dessin] if nom_dessin else T(14, 28, num, 16)
    return (
        f'<li class="ma-tuile"><svg viewBox="0 0 64 44" aria-hidden="true">{dessin}</svg>'
        f'<div><small>{num}</small><a class="ma-lien" href="{href}">{titre}</a>{lien}</div></li>'
    )


def rendre_notions(docs: Path, fichier: Path) -> str:
    notions = lire_notions(docs)
    themes = yaml.safe_load(fichier.read_text(encoding="utf-8"))
    classees = {n for theme in themes for n in theme["notions"]}
    autres = {n: None for n in notions if n not in classees}
    if autres:
        themes.append({"titre": "Autres notions", "couleur": "outils", "sous_titre": "", "notions": autres})
    blocs = ['<div class="ma-themes">']
    for theme in themes:
        presentes = [n for n in theme["notions"] if n in notions]
        if presentes:
            blocs.append(
                f'<section class="ma-theme ma-{theme["couleur"]}"><header><h3>{html.escape(theme["titre"])}</h3>'
                f'<p>{html.escape(theme["sous_titre"])}</p></header><ul>'
            )
            blocs += [tuile(n, notions[n], theme["notions"][n]) for n in presentes]
            blocs.append("</ul></section>")
    return "\n".join(blocs + ["</div>"])


def formules(texte: str) -> str:
    texte = re.sub(r" ([?:;!»])", NBSP + r"\1", texte.replace("« ", "«" + NBSP))
    texte = re.sub(r"\\\(.*?\\\)", lambda m: f'<span class="arithmatex">{m[0]}</span>', html.escape(texte, quote=False))
    # Une formule reste collée au signe de ponctuation qui la suit.
    return re.sub(r'(<span class="arithmatex">[^<]*</span>(?:\u00a0[?:;!]|[.,]))', r'<span class="ma-colle">\1</span>', texte)


def rendre_questions(docs: Path, fichier: Path) -> str:
    notions = lire_notions(docs)
    blocs = []
    for q in yaml.safe_load(fichier.read_text(encoding="utf-8")):
        lien = ""
        if q["notion"] in notions:
            href, titre, _ = notions[q["notion"]]
            lien = f'<a href="{href}">Revoir : {html.escape(titre)} →</a>'
        # Sans JavaScript, seule la première question est visible.
        blocs.append(
            f'<div class="ma-q"{" hidden" if blocs else ""}><p class="ma-enonce">{formules(q["question"])}</p>'
            f'<details><summary>Voir la réponse</summary><p>{formules(q["reponse"])}</p>{lien}</details></div>'
        )
    return "\n".join(blocs)


def remplacer(texte: str, nom: str, contenu: str) -> str:
    debut, fin = f"<!-- {nom}:START -->", f"<!-- {nom}:END -->"
    if texte.count(debut) != 1 or texte.count(fin) != 1 or texte.index(fin) < texte.index(debut):
        raise ValueError(f"zone {nom} mal formée dans docs/index.md")
    return f"{texte[:texte.index(debut)]}{debut}\n{contenu}\n{texte[texte.index(fin):]}"


def mettre_a_jour(texte: str, docs: Path = RACINE / "docs", racine: Path = RACINE) -> str:
    """Texte de docs/index.md avec ses zones régénérées (inchangé sans marqueurs)."""
    if "<!-- AUTO-NOTIONS:" in texte:
        texte = remplacer(texte, "AUTO-NOTIONS", rendre_notions(docs, racine / "accueil_themes.yaml"))
    if "<!-- AUTO-QUESTIONS:" in texte:
        texte = remplacer(texte, "AUTO-QUESTIONS", rendre_questions(docs, racine / "accueil_questions.yaml"))
    return texte
