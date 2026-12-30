#!/usr/bin/env python3
"""Publier les devoirs blancs dans la rubrique « Préparer une évaluation ».

Seuls les devoirs blancs sont publiés sur le site, jamais les sujets ni les
corrigés des évaluations réelles (décision du 20/10/2026). Rien n'est
découvert automatiquement dans les dossiers d'évaluations, où les vrais
sujets sont rangés à côté des devoirs blancs : chaque document publié est
déclaré dans ``devoirs_blancs.yaml``, à la racine du site, et c'est le
professeur qui fait avancer son état (non_publie → annonce → sujet →
sujet_et_corrige). « annonce » affiche l'évaluation dans « À venir » (date,
format, notions) sans aucun document, pour que les élèves se projettent.

Le script :
  - copie les PDF déclarés publiés dans docs/preparer-evaluation/<année>/ et
    retire de ce dossier tout PDF qui ne l'est plus ;
  - régénère la zone AUTO-EVAL de docs/preparer-evaluation/index.md
    (« À venir », puis « Pour réviser ») ;
  - ajoute, dans chaque page notion concernée, une zone AUTO-EVAL qui renvoie
    au devoir blanc, et tient à jour la ligne « Prochaine évaluation » de la
    carte de la page d'accueil (si ses marqueurs AUTO-EVAL y sont placés) ;
  - signale les mises en ligne en retard sur le calendrier déclaré, sans
    jamais les faire à la place du professeur ;
  - publie, sous une évaluation passée, le bloc facultatif « Après
    l'évaluation » (sujets réels, fiches de remédiation, corrigés,
    présentation) seulement si la date est passée, les rattrapages déclarés
    terminés et les fichiers rangés dans un sous-dossier apres_evaluation/ ;
    un fichier « _PROF » (barème, commentaires) n'est jamais accepté ;
  - accepte, pour une évaluation passée qui n'a pas eu de devoir blanc (MT1 de
    Première, octobre 2026, avant la règle du 17/10), l'état
    « sans_devoir_blanc » : l'entrée n'apparaît que si son bloc « Après
    l'évaluation » est publié ;
  - committe uniquement ce qu'il a écrit (comme publier_ressources_site.py),
    pour laisser l'arbre propre avant le déploiement.

Usage : python3 scripts/publier_devoirs_blancs.py [--dry-run] [--sans-commit]
"""

from __future__ import annotations

import argparse
import datetime as dt
import filecmp
import html
import re
import shutil
import subprocess
import sys
from zoneinfo import ZoneInfo
from dataclasses import dataclass, field
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from synchronisation.config import charger_configuration  # noqa: E402

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCS_ROOT = PROJECT_ROOT / "docs"
DECLARATION_PATH = PROJECT_ROOT / "devoirs_blancs.yaml"
RUBRIQUE = "preparer-evaluation"
RUBRIQUE_ROOT = DOCS_ROOT / RUBRIQUE
INDEX_PATH = RUBRIQUE_ROOT / "index.md"
ACCUEIL_PATH = DOCS_ROOT / "index.md"
CLASSES_PATH = DOCS_ROOT / "mes-classes.md"

ZONE_START = "<!-- AUTO-EVAL:START -->"
ZONE_END = "<!-- AUTO-EVAL:END -->"
AUTO_DOCS_END = "<!-- AUTO-DOCS:END -->"

ETATS = ("non_publie", "annonce", "sujet", "sujet_et_corrige", "sans_devoir_blanc")
# Évaluation passée sans devoir blanc : seul le bloc « Après l'évaluation » est affiché.
SANS_DEVOIR_BLANC = "sans_devoir_blanc"
ETATS_APRES = ("non_publie", "publie")
DOSSIER_APRES = "apres_evaluation"
FICHIER_PROF = re.compile(r"(^|[_-])PROF([_.-]|$)", re.IGNORECASE)
PREFIXE_SUJET = "DEVOIR_BLANC_"
PREFIXE_CORRIGE = "CORRIGE_DEVOIR_BLANC_"
ID_PATTERN = re.compile(r"^(?P<type>MT|DS)(?P<numero>\d+)$")
NOTION_PATTERN = re.compile(r"^N\d{2}$")

TYPES = {"MT": "Mini-test", "DS": "Devoir surveillé"}
JOURS = ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")
MOIS = (
    "janvier", "février", "mars", "avril", "mai", "juin", "juillet",
    "août", "septembre", "octobre", "novembre", "décembre",
)

INDEX_INITIAL = """---
title: Préparer une évaluation
description: Devoirs blancs et corrigés auto-correctifs pour se préparer aux mini-tests et aux devoirs surveillés.
---

# Préparer une évaluation

Avant chaque mini-test et chaque devoir surveillé, un **devoir blanc** est mis en ligne environ une semaine avant. Sa première page, « Ce que je dois savoir faire », annonce les savoir-faire évalués, le format et les critères de rédaction. L'évaluation porte sur ces mêmes savoir-faire, avec d'autres exercices.

Après certaines évaluations, le sujet, des **fiches pour retravailler** et leurs corrigés détaillés sont ajoutés sous l'évaluation, dans « Pour réviser ».

**Mode d'emploi**

1. Faire le devoir blanc **seul, sans le cours, en temps limité**.
2. Quand le corrigé est en ligne (quelques jours avant l'évaluation), se corriger au stylo d'une autre couleur.
3. Remplir la grille d'auto-évaluation (non notée) et refaire les exercices de TD indiqués pour chaque savoir-faire « pas encore » acquis.
4. Apporter une question précise au cours suivant.

{start}
{end}
"""


class DeclarationError(ValueError):
    """devoirs_blancs.yaml est mal formé ou désigne un fichier interdit."""


@dataclass(frozen=True)
class Rubrique:
    """Une ligne du bloc « Après l'évaluation » : un titre et ses documents."""

    titre: str
    documents: tuple[tuple[str, str], ...]  # (fichier, libellé du lien)


@dataclass(frozen=True)
class ApresEvaluation:
    """Documents publiés après l'évaluation (sujets réels, remédiation)."""

    etat: str
    rattrapages_termines: bool
    dossier: Path
    rubriques: tuple[Rubrique, ...]
    conseil: str | None = None

    @property
    def fichiers(self) -> tuple[str, ...]:
        return tuple(fichier for rubrique in self.rubriques for fichier, _ in rubrique.documents)


@dataclass(frozen=True)
class DevoirBlanc:
    id: str
    date: dt.date
    duree: str
    calculatrice: str
    notions: tuple[str, ...]
    dossier: Path
    sujet: str
    corrige: str
    sujet_prevu: dt.date | None
    corrige_prevu: dt.date | None
    etat: str
    # Texte libre quand l'évaluation a lieu à deux dates selon le groupe
    # (« mercredi 4 ou jeudi 5 novembre ») ; ``date`` est alors la dernière.
    date_affichee: str | None = None
    apres: ApresEvaluation | None = None

    def libelle_date(self, avec_annee: bool = False) -> str:
        if self.date_affichee:
            return f"{self.date_affichee} {self.date.year}" if avec_annee else self.date_affichee
        return date_longue(self.date, avec_annee)

    @property
    def type_label(self) -> str:
        return TYPES[ID_PATTERN.match(self.id)["type"]]

    @property
    def titre(self) -> str:
        # Les élèves disent « le DS1 », mais « le mini-test 2 » (messages Pronote).
        match = ID_PATTERN.match(self.id)
        return f"Mini-test {match['numero']}" if match["type"] == "MT" else self.id

    @property
    def annee_scolaire(self) -> str:
        debut = self.date.year if self.date.month >= 8 else self.date.year - 1
        return f"{debut}-{debut + 1}"

    @property
    def ancre(self) -> str:
        return f"{self.id.lower()}-{self.annee_scolaire}"

    @property
    def fichiers_publies(self) -> tuple[str, ...]:
        if self.etat == "sujet":
            return (self.sujet,)
        if self.etat == "sujet_et_corrige":
            return (self.sujet, self.corrige)
        return ()

    @property
    def apres_publie(self) -> bool:
        return self.apres is not None and self.apres.etat == "publie"

    @property
    def sans_devoir_blanc(self) -> bool:
        return self.etat == SANS_DEVOIR_BLANC

    def affiche(self, aujourd_hui: dt.date) -> bool:
        """L'entrée apparaît-elle sur le site ?"""
        if self.etat == "non_publie":
            return False
        if self.sans_devoir_blanc:
            return self.apres_publie and self.date < aujourd_hui
        return True

    @property
    def resume_apres(self) -> str:
        """Libellé du lien des pages notions : n'annonce des fiches que s'il y en a."""
        if self.apres and any("FICHE" in fichier.upper() for fichier in self.apres.fichiers):
            return "sujet, fiches pour retravailler et corrigés"
        return "sujets et corrigés"

    @property
    def dossier_apres(self) -> str:
        """Sous-dossier du site (relatif à l'année) des documents d'après l'évaluation."""
        return f"apres-{self.id.lower()}"


@dataclass
class Rapport:
    copies: list[Path] = field(default_factory=list)
    retires: list[Path] = field(default_factory=list)
    pages: list[Path] = field(default_factory=list)
    alertes: list[str] = field(default_factory=list)


def date_longue(jour: dt.date, avec_annee: bool = False) -> str:
    texte = f"{JOURS[jour.weekday()]} {jour.day} {MOIS[jour.month - 1]}"
    return f"{texte} {jour.year}" if avec_annee else texte


def lire_date(valeur, champ: str, ident: str) -> dt.date | None:
    if valeur is None:
        return None
    if isinstance(valeur, dt.date):
        return valeur
    try:
        return dt.date.fromisoformat(str(valeur))
    except ValueError as error:
        raise DeclarationError(f"{ident} : {champ} doit être une date AAAA-MM-JJ") from error


def lire_apres(brut, ident: str, source_root: Path) -> ApresEvaluation | None:
    """Lire le bloc facultatif ``apres_evaluation`` d'une entrée."""
    if brut is None:
        return None
    if not isinstance(brut, dict):
        raise DeclarationError(f"{ident} : apres_evaluation doit être un bloc")
    etat = str(brut.get("etat", "non_publie"))
    if etat not in ETATS_APRES:
        raise DeclarationError(f"{ident} : apres_evaluation.etat « {etat} » inconnu ({', '.join(ETATS_APRES)})")
    dossier = (source_root / str(brut.get("dossier", ""))).resolve()
    if not dossier.is_relative_to(source_root.resolve()) or dossier.name != DOSSIER_APRES:
        raise DeclarationError(
            f"{ident} : apres_evaluation.dossier doit être un sous-dossier « {DOSSIER_APRES} » de la source"
        )
    rubriques = []
    for rubrique in brut.get("rubriques") or []:
        titre = str(rubrique.get("titre", "")).strip()
        documents = []
        for document in rubrique.get("documents") or []:
            fichier = str(document.get("fichier", "")).strip()
            libelle = str(document.get("libelle", "")).strip() or fichier
            if "/" in fichier or not fichier.endswith(".pdf"):
                raise DeclarationError(f"{ident} : document « {fichier} » refusé (un PDF du dossier, sans chemin)")
            if FICHIER_PROF.search(Path(fichier).stem):
                raise DeclarationError(f"{ident} : « {fichier} » refusé (document professeur)")
            documents.append((fichier, libelle))
        if not titre or not documents:
            raise DeclarationError(f"{ident} : chaque rubrique d'apres_evaluation a un titre et des documents")
        rubriques.append(Rubrique(titre, tuple(documents)))
    apres = ApresEvaluation(
        etat=etat,
        rattrapages_termines=brut.get("rattrapages_termines") is True,
        dossier=dossier,
        rubriques=tuple(rubriques),
        conseil=str(brut["conseil"]).strip() if brut.get("conseil") else None,
    )
    if len(set(apres.fichiers)) != len(apres.fichiers):
        raise DeclarationError(f"{ident} : un document est déclaré deux fois dans apres_evaluation")
    if etat == "publie":
        if not rubriques:
            raise DeclarationError(f"{ident} : apres_evaluation publié sans aucun document")
        for fichier in apres.fichiers:
            if not (dossier / fichier).is_file():
                raise DeclarationError(f"{ident} : fichier introuvable {dossier / fichier}")
    return apres


def controler_apres(devoirs: list[DevoirBlanc], aujourd_hui: dt.date) -> None:
    """Refuser de publier les documents réels d'une évaluation trop tôt."""
    for devoir in devoirs:
        if not devoir.apres_publie:
            continue
        if devoir.date >= aujourd_hui:
            raise DeclarationError(f"{devoir.id} : « après l'évaluation » publié avant la date de l'évaluation")
        if not devoir.apres.rattrapages_termines:
            raise DeclarationError(
                f"{devoir.id} : « après l'évaluation » publié sans « rattrapages_termines: true »"
            )
        if devoir.etat in ("non_publie", "annonce"):
            raise DeclarationError(f"{devoir.id} : « après l'évaluation » publié pour un devoir blanc non publié")
    for devoir in devoirs:
        if devoir.sans_devoir_blanc and devoir.apres is None:
            raise DeclarationError(f"{devoir.id} : « sans_devoir_blanc » exige un bloc apres_evaluation")


def charger_declarations(chemin: Path, source_root: Path) -> list[DevoirBlanc]:
    if not chemin.is_file():
        raise DeclarationError(f"Fichier introuvable : {chemin}")
    donnees = yaml.safe_load(chemin.read_text(encoding="utf-8")) or {}
    entrees = donnees.get("devoirs_blancs") or []
    if not isinstance(entrees, list):
        raise DeclarationError("« devoirs_blancs » doit être une liste")

    devoirs: list[DevoirBlanc] = []
    vus: set[str] = set()
    for brut in entrees:
        ident = str(brut.get("id", "")).strip()
        if not ID_PATTERN.match(ident):
            raise DeclarationError(f"id invalide « {ident} » (attendu MT2, DS1…)")
        date = lire_date(brut.get("date"), "date", ident)
        if date is None:
            raise DeclarationError(f"{ident} : date manquante")
        etat = str(brut.get("etat", "non_publie"))
        if etat not in ETATS:
            raise DeclarationError(f"{ident} : etat « {etat} » inconnu ({', '.join(ETATS)})")

        dossier = (source_root / str(brut.get("dossier", ""))).resolve()
        if not dossier.is_relative_to(source_root.resolve()) or dossier == source_root.resolve():
            raise DeclarationError(f"{ident} : dossier hors de la source")
        sujet = str(brut.get("sujet", ""))
        corrige = str(brut.get("corrige", ""))
        # Garde-fou : un vrai sujet (DS1_1S_SUJET_A.pdf…) est rangé dans le
        # même dossier ; seul un nom de devoir blanc peut partir sur le site.
        if etat == SANS_DEVOIR_BLANC:
            if sujet or corrige:
                raise DeclarationError(f"{ident} : « sans_devoir_blanc » ne déclare ni sujet ni corrigé")
        elif not (sujet.startswith(PREFIXE_SUJET) and sujet.endswith(".pdf")):
            raise DeclarationError(f"{ident} : sujet « {sujet} » refusé (doit commencer par {PREFIXE_SUJET})")
        elif not (corrige.startswith(PREFIXE_CORRIGE) and corrige.endswith(".pdf")):
            raise DeclarationError(f"{ident} : corrigé « {corrige} » refusé (doit commencer par {PREFIXE_CORRIGE})")

        notions = tuple(str(n) for n in brut.get("notions") or [])
        if not notions or not all(NOTION_PATTERN.match(n) for n in notions):
            raise DeclarationError(f"{ident} : notions attendues sous la forme [N03, N05]")

        devoir = DevoirBlanc(
            id=ident,
            date=date,
            duree=str(brut.get("duree", "")).strip(),
            calculatrice=str(brut.get("calculatrice", "")).strip(),
            notions=notions,
            dossier=dossier,
            sujet=sujet,
            corrige=corrige,
            sujet_prevu=lire_date(brut.get("sujet_prevu"), "sujet_prevu", ident),
            corrige_prevu=lire_date(brut.get("corrige_prevu"), "corrige_prevu", ident),
            etat=etat,
            date_affichee=str(brut["date_affichee"]).strip() if brut.get("date_affichee") else None,
            apres=lire_apres(brut.get("apres_evaluation"), ident, source_root),
        )
        if devoir.ancre in vus:
            raise DeclarationError(f"{ident} déclaré deux fois pour {devoir.annee_scolaire}")
        vus.add(devoir.ancre)
        for nom in devoir.fichiers_publies:
            if not (dossier / nom).is_file():
                raise DeclarationError(f"{ident} : fichier introuvable {dossier / nom}")
        devoirs.append(devoir)
    return devoirs


def page_notion(notion: str) -> Path | None:
    pages = sorted((DOCS_ROOT / "notions").glob(f"{notion}-*.md"))
    return pages[0] if len(pages) == 1 else None


def titre_notion(page: Path) -> str:
    for ligne in page.read_text(encoding="utf-8").splitlines():
        if ligne.startswith("# "):
            return ligne[2:].strip()
    return page.stem


def nom_court(devoir: DevoirBlanc) -> str:
    return devoir.titre if devoir.titre == devoir.id else devoir.titre.lower()


def destination(devoir: DevoirBlanc, nom: str) -> Path:
    return RUBRIQUE_ROOT / devoir.annee_scolaire / nom


def synchroniser_pdf(devoirs: list[DevoirBlanc], rapport: Rapport, dry_run: bool) -> None:
    voulus: set[Path] = set()
    for devoir in devoirs:
        for nom in devoir.fichiers_publies:
            cible = destination(devoir, nom)
            voulus.add(cible)
            source = devoir.dossier / nom
            if cible.is_file() and filecmp.cmp(source, cible, shallow=False):
                continue
            rapport.copies.append(cible)
            if not dry_run:
                cible.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, cible)
        if devoir.apres_publie:
            for nom in devoir.apres.fichiers:
                cible = destination(devoir, f"{devoir.dossier_apres}/{nom}")
                voulus.add(cible)
                source = devoir.apres.dossier / nom
                if cible.is_file() and filecmp.cmp(source, cible, shallow=False):
                    continue
                rapport.copies.append(cible)
                if not dry_run:
                    cible.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source, cible)
    if RUBRIQUE_ROOT.is_dir():
        for present in sorted(RUBRIQUE_ROOT.rglob("*.pdf")):
            if present not in voulus:
                rapport.retires.append(present)
                if not dry_run:
                    present.unlink()


def lignes_entree(devoir: DevoirBlanc, aujourd_hui: dt.date) -> list[str]:
    passe = devoir.date < aujourd_hui
    lignes = [
        f"### {devoir.titre} — {devoir.libelle_date(avec_annee=passe)} {{#{devoir.ancre}}}",
        "",
    ]
    format_ = [devoir.type_label]
    if devoir.duree:
        format_.append(devoir.duree)
    if devoir.calculatrice:
        format_.append(f"calculatrice {devoir.calculatrice}")
    lignes.append(f"**{' · '.join(format_)}**  ")

    liens = []
    for notion in devoir.notions:
        page = page_notion(notion)
        if page is None:
            liens.append(notion)
        else:
            liens.append(f"[{titre_notion(page)}](../notions/{page.name})")
    lignes += [f"Notions : {' · '.join(liens)}", ""]

    dossier = devoir.annee_scolaire
    if devoir.sans_devoir_blanc:
        lignes += ["Pas de devoir blanc pour cette évaluation.", ""]
    elif devoir.etat == "annonce":
        quand = f"le {date_longue(devoir.sujet_prevu)}" if devoir.sujet_prevu else "environ une semaine avant"
        lignes += [f"- 📄 Devoir blanc et fiche « Ce que je dois savoir faire » : en ligne {quand}.", ""]
        return lignes
    else:
        lignes.append(
            f"- 📄 [Devoir blanc : fiche « Ce que je dois savoir faire » et sujet]({dossier}/{devoir.sujet})"
        )
        if devoir.etat == "sujet_et_corrige":
            lignes.append(f"- ✅ [Corrigé et grille d'auto-évaluation]({dossier}/{devoir.corrige})")
        elif devoir.corrige_prevu:
            lignes.append(
                f"- ✅ Corrigé et grille d'auto-évaluation : en ligne le {date_longue(devoir.corrige_prevu)}."
            )
        else:
            lignes.append("- ✅ Corrigé et grille d'auto-évaluation : en ligne quelques jours avant l'évaluation.")
        lignes.append("")
    if devoir.apres_publie and devoir.date < aujourd_hui:
        lignes += ["**Après l'évaluation**", ""]
        for rubrique in devoir.apres.rubriques:
            liens = " · ".join(
                f"[{libelle}]({dossier}/{devoir.dossier_apres}/{fichier})"
                for fichier, libelle in rubrique.documents
            )
            lignes.append(f"- {rubrique.titre} : {liens}")
        lignes.append("")
        if devoir.apres.conseil:
            lignes += [f"> {devoir.apres.conseil}", ""]
    return lignes


def contenu_index(devoirs: list[DevoirBlanc], aujourd_hui: dt.date) -> str:
    publies = [d for d in devoirs if d.affiche(aujourd_hui)]
    a_venir = sorted((d for d in publies if d.date >= aujourd_hui), key=lambda d: d.date)
    # Une évaluation seulement annoncée n'a rien à réviser une fois passée.
    # La plus récente en haut : chaque nouvelle évaluation passée s'ajoute au-dessus.
    passes = sorted(
        (d for d in publies if d.date < aujourd_hui and d.etat != "annonce"),
        key=lambda d: d.date,
        reverse=True,
    )

    lignes = ["## À venir", ""]
    if a_venir:
        for devoir in a_venir:
            lignes += lignes_entree(devoir, aujourd_hui)
    else:
        lignes += [
            "Aucune évaluation annoncée pour le moment : le prochain devoir blanc sera publié environ une semaine avant l'évaluation.",
            "",
        ]
    if passes:
        lignes += [
            "## Pour réviser — évaluations passées",
            "",
            "Les devoirs blancs des évaluations passées restent en ligne pour les révisions.",
            "",
        ]
        for devoir in passes:
            notions = []
            for code in devoir.notions:
                page = page_notion(code)
                notions.append(titre_notion(page) if page else code)
            lignes += [
                f'<details class="evaluation-archive" id="{devoir.ancre}" markdown="1">',
                '<summary>',
                f'<span class="evaluation-archive-title">{html.escape(devoir.titre)} — {html.escape(devoir.libelle_date(avec_annee=True))}</span>',
                f'<span class="evaluation-archive-notions">{html.escape(" · ".join(notions))}</span>',
                '<span class="evaluation-archive-hint">Documents, corrigés et conseils</span>',
                '</summary>',
                '',
                *lignes_entree(devoir, aujourd_hui)[2:],
                '</details>',
                '',
            ]
    return "\n".join(lignes).rstrip("\n")


def remplacer_zone(texte: str, contenu: str | None, ancrage: str | None) -> str:
    """Remplacer (ou créer, ou retirer si contenu vaut None) la zone AUTO-EVAL."""
    if texte.count(ZONE_START) > 1 or texte.count(ZONE_END) > 1 or (
        texte.count(ZONE_START) != texte.count(ZONE_END)
    ):
        raise ValueError("zone AUTO-EVAL mal formée")
    if ZONE_START in texte:
        debut = texte.index(ZONE_START)
        fin = texte.index(ZONE_END) + len(ZONE_END)
        if fin < debut:
            raise ValueError("zone AUTO-EVAL mal formée : END précède START")
        if contenu is None:
            avant = texte[:debut].rstrip("\n")
            apres = texte[fin:].lstrip("\n")
            return f"{avant}\n\n{apres}" if apres else f"{avant}\n"
        return f"{texte[:debut]}{ZONE_START}\n{contenu}\n{ZONE_END}{texte[fin:]}"
    if contenu is None:
        return texte
    zone = f"{ZONE_START}\n{contenu}\n{ZONE_END}"
    if ancrage and ancrage in texte:
        position = texte.index(ancrage) + len(ancrage)
        return f"{texte[:position]}\n\n{zone}{texte[position:]}"
    return f"{texte.rstrip()}\n\n{zone}\n"


def ecrire_si_change(page: Path, nouveau: str, rapport: Rapport, dry_run: bool) -> None:
    ancien = page.read_text(encoding="utf-8") if page.is_file() else None
    if nouveau == ancien:
        return
    rapport.pages.append(page)
    if not dry_run:
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(nouveau, encoding="utf-8")


def mettre_a_jour_index(devoirs: list[DevoirBlanc], aujourd_hui: dt.date, rapport: Rapport, dry_run: bool) -> None:
    texte = (
        INDEX_PATH.read_text(encoding="utf-8")
        if INDEX_PATH.is_file()
        else INDEX_INITIAL.format(start=ZONE_START, end=ZONE_END)
    )
    ecrire_si_change(INDEX_PATH, remplacer_zone(texte, '<div id="calendrier-evaluations" markdown="1">\n\n' + contenu_index(devoirs, aujourd_hui) + '\n</div>', None), rapport, dry_run)


def mettre_a_jour_notions(devoirs: list[DevoirBlanc], aujourd_hui: dt.date, rapport: Rapport, dry_run: bool) -> None:
    par_notion: dict[str, list[DevoirBlanc]] = {}
    for devoir in devoirs:
        if not devoir.affiche(aujourd_hui):
            continue
        for notion in devoir.notions:
            par_notion.setdefault(notion, []).append(devoir)

    for page in sorted((DOCS_ROOT / "notions").glob("N[0-9][0-9]-*.md")):
        notion = page.name[:3]
        lignes = []
        for devoir in sorted(par_notion.get(notion, []), key=lambda d: d.date):
            lien = f"../{RUBRIQUE}/index.md#{devoir.ancre}"
            if devoir.date >= aujourd_hui and devoir.etat == "annonce":
                quand = f"le {date_longue(devoir.sujet_prevu)}" if devoir.sujet_prevu else "bientôt"
                lignes.append(
                    f"- 🎯 Évaluée au {nom_court(devoir)} du {devoir.libelle_date()} : "
                    f"[devoir blanc en ligne {quand}]({lien})"
                )
            elif devoir.etat == "annonce":
                continue
            elif devoir.date >= aujourd_hui:
                lignes.append(
                    f"- 🎯 Évaluée au {nom_court(devoir)} du {devoir.libelle_date()} : "
                    f"[voir le devoir blanc]({lien})"
                )
            elif devoir.sans_devoir_blanc:
                lignes.append(
                    f"- 🔁 Après le {nom_court(devoir)} du {devoir.libelle_date(avec_annee=True)} : "
                    f"[{devoir.resume_apres}]({lien})"
                )
            else:
                lignes.append(
                    f"- 🎯 Pour réviser : [devoir blanc du {nom_court(devoir)} "
                    f"du {devoir.libelle_date(avec_annee=True)}]({lien})"
                )
                if devoir.apres_publie:
                    lignes.append(
                        f"- 🔁 Après le {nom_court(devoir)} : "
                        f"[{devoir.resume_apres}]({lien})"
                    )
        texte = page.read_text(encoding="utf-8")
        contenu = "\n".join(lignes) if lignes else None
        from guider_ressources import actualiser_orientation
        nouveau = remplacer_zone(texte, contenu, AUTO_DOCS_END)
        ecrire_si_change(page, actualiser_orientation(nouveau, page), rapport, dry_run)


def contenu_accueil(devoirs: list[DevoirBlanc], aujourd_hui: dt.date) -> str:
    """Ligne « Prochaine évaluation » de la carte de la page d'accueil."""
    a_venir = sorted(
        (d for d in devoirs if d.etat not in ("non_publie", SANS_DEVOIR_BLANC) and d.date >= aujourd_hui),
        key=lambda d: d.date,
    )
    if not a_venir:
        return '    <p class="maths-card-next">Le prochain devoir blanc sera publié environ une semaine avant l\'évaluation.</p>'
    prochain = a_venir[0]
    if prochain.etat == "annonce":
        suite = (
            f"devoir blanc en ligne le {date_longue(prochain.sujet_prevu)}"
            if prochain.sujet_prevu else "devoir blanc bientôt en ligne"
        )
    elif prochain.etat == "sujet":
        suite = "devoir blanc en ligne"
    else:
        suite = "devoir blanc et corrigé en ligne"
    return (
        f'    <p class="maths-card-next">Prochaine évaluation : <strong>{prochain.titre}</strong>, '
        f"{prochain.libelle_date()} — {suite}.</p>"
    )


def mettre_a_jour_accueil(devoirs: list[DevoirBlanc], aujourd_hui: dt.date, rapport: Rapport, dry_run: bool) -> None:
    # Pages écrites à la main ; on ne remplit que les zones dont les marqueurs
    # ont été placés, sans jamais en créer. Depuis le 31/12/2026, « En ce moment »
    # est sur la page « Mes classes », plus sur l'accueil public.
    if ACCUEIL_PATH.is_file():
        texte = ACCUEIL_PATH.read_text(encoding="utf-8")
        if ZONE_START in texte:
            texte = remplacer_zone(texte, contenu_accueil(devoirs, aujourd_hui), None)
            ecrire_si_change(ACCUEIL_PATH, texte, rapport, dry_run)
    if not CLASSES_PATH.is_file():
        return
    texte = CLASSES_PATH.read_text(encoding="utf-8")
    debut, fin = "<!-- AUTO-NOW:START -->", "<!-- AUTO-NOW:END -->"
    if debut in texte or fin in texte:
        if texte.count(debut) != 1 or texte.count(fin) != 1 or texte.index(fin) < texte.index(debut):
            raise ValueError("zone AUTO-NOW mal formée")
        avant, reste = texte.split(debut)
        _, apres = reste.split(fin)
        texte = f"{avant}{debut}\n{contenu_travail_du_moment(devoirs, aujourd_hui)}\n{fin}{apres}"
        ecrire_si_change(CLASSES_PATH, texte, rapport, dry_run)


def contenu_travail_du_moment(devoirs: list[DevoirBlanc], aujourd_hui: dt.date) -> str:
    """Accès directs depuis « Mes classes » (liens en ../), exclusivement vers les ressources déjà publiées.

    Les notions sont celles de la prochaine évaluation annoncée : elles ne sont
    jamais présentées comme le chapitre actuellement enseigné. La régénération
    suit le même calendrier et les mêmes états que la rubrique de préparation.
    """
    prochains = sorted(
        (d for d in devoirs if d.etat not in ("non_publie", SANS_DEVOIR_BLANC) and d.date >= aujourd_hui),
        key=lambda d: d.date,
    )
    lignes = [
        '<section class="maths-now" id="en-ce-moment" aria-labelledby="travail-du-moment">',
        '  <h2 id="travail-du-moment">En ce moment</h2>',
    ]
    if not prochains:
        return "\n".join(lignes + [
            '  <p>Choisissez une notion à reprendre ou un entraînement court.</p>',
            '  <div class="maths-actions">',
            '    <a class="maths-button" href="../#acces-rapide">Retrouver les cours et TD</a>',
            '    <a class="maths-now-link" href="../automatismes/">Faire des automatismes</a>',
            '  </div>',
            '</section>',
        ])
    prochain = prochains[0]
    preparation = f"../{RUBRIQUE}/#{prochain.ancre}"
    lignes += [
        '  <div class="maths-now-grid">',
        '    <div class="maths-now-evaluation">',
        '      <p class="maths-now-label">Prochaine évaluation</p>',
        f'      <h3>{html.escape(prochain.titre)}</h3>',
        f'      <p class="maths-now-date">{html.escape(prochain.libelle_date())}</p>',
        f'      <p class="maths-now-meta">{html.escape(prochain.duree)} · Calculatrice {html.escape(prochain.calculatrice)}</p>',
        '      <div class="maths-now-actions">',
    ]
    # L'état « annonce » ne doit jamais exposer de PDF encore non publié.
    if prochain.sujet in prochain.fichiers_publies and destination(prochain, prochain.sujet).is_file():
        lien = f"../{RUBRIQUE}/{prochain.annee_scolaire}/{prochain.sujet}"
        lignes.append(f'        <a class="maths-button" href="{html.escape(lien, quote=True)}">Ouvrir le devoir blanc</a>')
    else:
        lignes.append(f'        <a class="maths-button" href="{preparation}">Voir la préparation</a>')
    lignes += [
        f'        <a class="maths-now-link" href="{preparation}">Savoir quoi réviser →</a>',
        '      </div>',
    ]
    if prochain.corrige in prochain.fichiers_publies and destination(prochain, prochain.corrige).is_file():
        lien = f"../{RUBRIQUE}/{prochain.annee_scolaire}/{prochain.corrige}"
        lignes.append(f'      <p class="maths-now-note"><a href="{html.escape(lien, quote=True)}">Corrigé et auto-évaluation</a> — après avoir cherché.</p>')
    elif prochain.etat == "sujet" and prochain.corrige_prevu:
        lignes.append(f'      <p class="maths-now-note">Corrigé prévu le {date_longue(prochain.corrige_prevu)}.</p>')
    elif prochain.etat == "annonce" and prochain.sujet_prevu:
        lignes.append(f'      <p class="maths-now-note">Devoir blanc prévu le {date_longue(prochain.sujet_prevu)}.</p>')
    lignes += [
        '    </div>',
        '    <div class="maths-now-revisions">',
        '      <p class="maths-now-label">Notions à réviser</p>',
        '      <ul class="maths-now-topics">',
    ]
    for code in prochain.notions:
        page = page_notion(code)
        if page is None:
            continue
        titre = re.sub(r"^N\d{2}\s*[—–-]\s*", "", titre_notion(page))
        lien = f"../notions/{page.stem}/"
        lignes += [
            '        <li>',
            f'          <a class="maths-now-topic" href="{lien}">{html.escape(titre)}</a>',
            '          <div class="maths-now-resources">',
            f'            <a href="{lien}#documents" aria-label="Cours et TD : {html.escape(titre, quote=True)}">Cours et TD</a>',
        ]
        exercices = sorted((DOCS_ROOT / "automatismes").glob(f"qcm-{code}-*.md"))
        if len(exercices) == 1:
            lignes.append(f'            <a href="../automatismes/{exercices[0].stem}/" aria-label="Entraînement court : {html.escape(titre, quote=True)}">Entraînement court</a>')
        if "](../parcours-guide/" in page.read_text(encoding="utf-8"):
            lignes.append(f'            <a href="{lien}#parcours-guide" aria-label="Parcours guidé : {html.escape(titre, quote=True)}">Parcours guidé</a>')
        lignes += ['          </div>', '        </li>']
    lignes += ['      </ul>', '    </div>', '  </div>', '</section>']
    return "\n".join(lignes)


def verifier_calendrier(devoirs: list[DevoirBlanc], aujourd_hui: dt.date, rapport: Rapport) -> None:
    for devoir in devoirs:
        if devoir.date < aujourd_hui or devoir.sans_devoir_blanc:
            continue
        if devoir.etat in ("non_publie", "annonce") and devoir.sujet_prevu and devoir.sujet_prevu <= aujourd_hui:
            rapport.alertes.append(
                f"{devoir.id} : devoir blanc prévu le {devoir.sujet_prevu:%d/%m}, pas encore publié "
                "(passer etat à « sujet »)."
            )
        if devoir.etat != "sujet_et_corrige" and devoir.corrige_prevu and devoir.corrige_prevu <= aujourd_hui:
            rapport.alertes.append(
                f"{devoir.id} : corrigé prévu le {devoir.corrige_prevu:%d/%m}, pas encore publié "
                "(passer etat à « sujet_et_corrige »)."
            )


def git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=PROJECT_ROOT, text=True, capture_output=True, check=False)


def committer(rapport: Rapport) -> str | None:
    """Committer uniquement ce que cette exécution a écrit, plus la déclaration."""
    chemins = [*rapport.copies, *rapport.retires, *rapport.pages, DECLARATION_PATH]
    ajout = git("add", "-A", "--", *[str(c) for c in chemins])
    if ajout.returncode != 0:
        raise RuntimeError(f"git add a échoué :\n{ajout.stderr}")
    if git("diff", "--cached", "--quiet").returncode == 0:
        return None
    message = [
        "Préparer une évaluation : "
        f"{len(rapport.copies)} PDF copié(s), {len(rapport.retires)} retiré(s), "
        f"{len(rapport.pages)} page(s) mise(s) à jour",
        "",
        "Généré par scripts/publier_devoirs_blancs.py depuis devoirs_blancs.yaml.",
    ]
    commit = git("commit", "-m", "\n".join(message))
    if commit.returncode != 0:
        raise RuntimeError(f"git commit a échoué :\n{commit.stderr or commit.stdout}")
    return git("rev-parse", "HEAD").stdout.strip()


def afficher(titre: str, chemins: list[Path]) -> None:
    print(f"{titre} : {len(chemins)}")
    for chemin in chemins:
        print(f"  - {chemin.relative_to(PROJECT_ROOT)}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true", help="simuler sans rien écrire")
    parser.add_argument("--sans-commit", action="store_true", help="écrire sans committer")
    parser.add_argument("--date", help="date du jour simulée (AAAA-MM-JJ), pour tester")
    args = parser.parse_args()

    aujourd_hui = dt.date.fromisoformat(args.date) if args.date else dt.datetime.now(ZoneInfo("Europe/Paris")).date()
    config = charger_configuration(PROJECT_ROOT / "config_site.yaml")
    print(f"Devoirs blancs : {DECLARATION_PATH.relative_to(PROJECT_ROOT)} (source {config.source})")

    try:
        devoirs = charger_declarations(DECLARATION_PATH, config.source)
        controler_apres(devoirs, aujourd_hui)
        rapport = Rapport()
        synchroniser_pdf(devoirs, rapport, args.dry_run)
        mettre_a_jour_index(devoirs, aujourd_hui, rapport, args.dry_run)
        mettre_a_jour_notions(devoirs, aujourd_hui, rapport, args.dry_run)
        mettre_a_jour_accueil(devoirs, aujourd_hui, rapport, args.dry_run)
        verifier_calendrier(devoirs, aujourd_hui, rapport)
        from calendrier_public import exporter
        exporter(sys.modules[__name__], devoirs, aujourd_hui, rapport, args.dry_run)
    except (DeclarationError, OSError, ValueError, yaml.YAMLError) as error:
        print(f"\nERREUR : {error}")
        return 1

    for devoir in sorted(devoirs, key=lambda d: d.date):
        apres = f"  après l'évaluation : {devoir.apres.etat}" if devoir.apres else ""
        print(f"  {devoir.id:<4} {devoir.date:%d/%m/%Y}  {devoir.etat}{apres}")
    afficher("PDF copiés", rapport.copies)
    afficher("PDF retirés", rapport.retires)
    afficher("Pages mises à jour", rapport.pages)
    for alerte in rapport.alertes:
        print(f"À FAIRE : {alerte}")

    if args.dry_run or args.sans_commit:
        return 0
    try:
        sha = committer(rapport)
    except RuntimeError as error:
        print(f"\nERREUR : {error}")
        return 1
    print(f"Commit créé : {sha[:12]}" if sha else "Aucun changement à committer.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
