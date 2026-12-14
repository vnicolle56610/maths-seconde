"""Préparer les changements de date à partir des seuls états déjà publiés.

Le navigateur reçoit des fragments publics, jamais les dossiers sources ni les
entrées non publiées. Aucune échéance ne fait avancer un état de publication.
"""
from __future__ import annotations

import datetime as dt
import json

import markdown


def exporter(publication, devoirs, aujourd_hui, rapport, dry_run=False):
    jours = {aujourd_hui}
    publics = [d for d in devoirs if d.affiche(aujourd_hui)]
    for devoir in publics:
        fichiers = [publication.destination(devoir, nom) for nom in devoir.fichiers_publies]
        if devoir.apres_publie:
            fichiers += [publication.destination(devoir, f"{devoir.dossier_apres}/{nom}")
                         for nom in devoir.apres.fichiers]
        if not dry_run and any(not fichier.is_file() for fichier in fichiers):
            raise ValueError(f"{devoir.id} : calendrier refusé, document publié absent du site")
    jours.update(d.date + dt.timedelta(days=1) for d in publics if d.date >= aujourd_hui)
    versions = []
    for jour in sorted(jours):
        versions.append({
            "a_partir_du": jour.isoformat(),
            "accueil": publication.contenu_travail_du_moment(publics, jour),
            "carte": publication.contenu_accueil(publics, jour),
            "preparation": markdown.markdown(
                publication.contenu_index(publics, jour),
                extensions=["attr_list", "md_in_html"],
            ),
        })
    contenu = json.dumps({"version": 1, "versions": versions}, ensure_ascii=False, indent=2) + "\n"
    publication.ecrire_si_change(
        publication.DOCS_ROOT / "assets" / "calendrier.json", contenu, rapport, dry_run,
    )
