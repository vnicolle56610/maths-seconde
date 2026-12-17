"""Publier les pages élèves explicitement déclarées dans fiches_seance.yaml."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import yaml
from synchronisation.config import charger_configuration


LATEX_TITRE = [(r"\mapsto", "↦"), (r"\leqslant", "⩽"), (r"\geqslant", "⩾"), (r"\times", "×"), (r"\,", " "),
               ("^2", "²"), ("^3", "³"), ("~", " "), ("'", "’")]


def arguments_latex(texte):
    """Arguments {…} successifs en tête de texte (accolades imbriquées comprises)."""
    args, i = [], 0
    while i < len(texte) and texte[i] == "{":
        niveau, j = 0, i
        while j < len(texte):
            niveau += {"{": 1, "}": -1}.get(texte[j], 0)
            if niveau == 0:
                break
            j += 1
        args.append(texte[i + 1:j])
        i = j + 1
    return args


def titre_texte(latex):
    """Titre LaTeX simple → texte ; None s'il reste une commande inconnue."""
    t = re.sub(r"\\\(\s*(.*?)\s*\\\)", lambda m: m[1].replace("-", "−"), latex)
    for avant, apres in LATEX_TITRE:
        t = t.replace(avant, apres)
    t = re.sub(r"\s+", " ", t).strip()
    return None if re.search(r"[\\{}$^_]", t) else t


def titres_source(pdf):
    """Titres imprimés des fiches, pris dans les commandes « entete » du source .tex voisin : le texte du PDF perd
    les exposants et les flèches (« x ↦ ax² » donne une ligne « 2 ») et coupe les titres longs."""
    tex = pdf.with_suffix(".tex")
    if not tex.exists():
        return {}
    titres = {}
    for ligne in tex.read_text(encoding="utf-8").splitlines():
        if not ligne.startswith("\\entete{"):
            continue
        args = arguments_latex(ligne[len("\\entete"):])
        k = next((i for i, a in enumerate(args) if re.search(r"\b\d{1,2}/\d{1,2}\b", a)), None)
        numero = re.match(r"\D*(\d+)", args[0]) if args else None
        if k is None or k + 1 >= len(args) or not numero:
            continue
        jour, mois = re.search(r"\b(\d{1,2})/(\d{1,2})\b", args[k]).groups()
        titre = titre_texte(args[k + 1])
        if titre:
            titres[int(numero[1])] = ((int(jour), int(mois)), titre)
    return titres


def lire_pages(pdf, classe, annee):
    source = titres_source(pdf)
    texte = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], check=True,
                           capture_output=True, text=True).stdout
    pages = texte.split("\f")
    if not pages[-1].strip():
        pages.pop()
    resultat = []
    code = re.search(r"FICHES_SEANCE_(N\d{2})_", pdf.name)[1]
    for i, page in enumerate(pages, 1):
        lignes = page.strip().splitlines()
        m = re.fullmatch(r"Fiche de séance\s+(\d+)\s*/\s*(\d+)\s+[–-]\s+\w+\s+"
                         r"(\d{1,2})/(\d{1,2})(?:,\s+\d+\s+min)?\s+(.+)", lignes[0].strip())
        if (not m or int(m[1]) > int(m[2]) or classe not in page or code not in page
                or (resultat and int(m[1]) != resultat[-1]["numero"] + 1)):
            raise ValueError(f"{pdf.name} : page {i} non identifiée comme fiche datée de {classe}")
        mois = int(m[4])
        date = dt.date(annee if mois >= 8 else annee + 1, mois, int(m[3]))
        titre = lignes[1].strip() if m[5] == code else m[5].strip()
        jour_mois, titre_source = source.get(int(m[1]), (None, ""))
        if jour_mois == (int(m[3]), mois) and titre_source:
            titre = titre_source  # même fiche, même date : le titre du source fait foi
        resultat.append({"date": date.isoformat(), "notion": code, "numero": int(m[1]),
                         "page_pdf": i, "titre": titre})
    return resultat


def publier(projet, dry_run=False, references=None):
    projet = Path(projet).resolve()
    declaration = projet / "fiches_seance.yaml"
    if not declaration.exists():
        return []
    d = yaml.safe_load(declaration.read_text(encoding="utf-8"))
    if not re.fullmatch(r"\d{4}-\d{4}", str(d.get("annee", ""))):
        raise ValueError("année des fiches de séance invalide")
    debut = int(d["annee"][:4])
    limite = dt.date.fromisoformat(str(d["jusqu_au"]))
    source = charger_configuration(projet / "config_site.yaml").source
    docs = projet / "docs"
    references_reelles = {}
    cahier_public = docs / "assets/travail-classe.json"
    if cahier_public.exists():
        cahier = json.loads(cahier_public.read_text(encoding="utf-8"))
        if cahier.get("source") == "PRONOTE":
            references_reelles = {c: l["date"] for c, l in cahier.get("lectures", {}).items()}
    references_reelles.update(references or {})
    manifeste = docs / "assets/fiches-seance.json"
    ancien = json.loads(manifeste.read_text(encoding="utf-8")) if manifeste.exists() else {}
    precedents = {f["lien"].split("?", 1)[0]: f for c in ancien.get("classes", []) for f in c.get("fiches", [])}
    classes, fichiers = [], {}
    with tempfile.TemporaryDirectory(prefix="publication-fiches-") as temporaire:
        for info in d["classes"]:
            classe = info["id"]
            if not re.fullmatch(r"[A-Z0-9_]{2,8}", classe):
                raise ValueError("classe invalide")
            fiches = []
            for relatif in info["documents"]:
                pdf = (source / relatif).resolve()
                if not pdf.is_relative_to(source) or pdf.parent.name != "FICHES_SEANCE" or not re.fullmatch(
                        rf"FICHES_SEANCE_N\d{{2}}_{re.escape(classe)}\.pdf", pdf.name):
                    raise ValueError("seules les fiches élèves déclarées de la classe sont publiables")
                empreinte = hashlib.sha256(pdf.read_bytes()).hexdigest()
                for fiche in lire_pages(pdf, classe, debut):
                    if dt.date.fromisoformat(fiche["date"]) > limite:
                        continue
                    lien = f"seances/{d['annee']}/{classe}/{fiche['date']}.pdf"
                    if lien in fichiers:
                        raise ValueError(f"deux fiches déclarées pour {classe} le {fiche['date']}")
                    cible = Path(temporaire) / f"{classe}-{fiche['date']}-%d.pdf"
                    if not dry_run:
                        n = str(fiche["page_pdf"])
                        precedent = precedents.get(lien, {})
                        if (precedent.get("empreinte_document") == empreinte
                                and precedent.get("page_document") == fiche["page_pdf"] and (docs / lien).exists()):
                            contenu = (docs / lien).read_bytes()
                        else:
                            subprocess.run(["pdfseparate", "-f", n, "-l", n, str(pdf), str(cible)],
                                           check=True, capture_output=True)
                            contenu = Path(str(cible).replace("%d", n)).read_bytes()
                        fichiers[lien] = contenu
                        fiche["lien"] = lien + "?v=" + hashlib.sha256(contenu).hexdigest()[:12]
                    else:
                        fichiers[lien] = b""
                        fiche["lien"] = lien
                    fiche["empreinte_document"] = empreinte
                    fiche["page_document"] = fiche.pop("page_pdf")
                    fiches.append(fiche)
            reference = references_reelles.get(classe)
            if reference and reference not in {f["date"] for f in fiches}:
                raise ValueError(f"{classe} : la fiche de la séance PRONOTE manque dans la publication déclarée")
            classes.append({"id": classe, "libelle": info["libelle"], "date_pronote": reference,
                            "fiches": sorted(fiches, key=lambda f: f["date"])})
        if dry_run:
            return list(fichiers)
        modifies = []
        for lien, contenu in fichiers.items():
            cible = docs / lien
            if not cible.exists() or cible.read_bytes() != contenu:
                cible.parent.mkdir(parents=True, exist_ok=True)
                cible.write_bytes(contenu)
                modifies.append(cible)
        if manifeste.exists():
            for classe in ancien.get("classes", []):
                for fiche in classe.get("fiches", []):
                    lien = fiche["lien"].split("?", 1)[0]
                    cible = (docs / lien).resolve()
                    if lien not in fichiers and cible.is_relative_to((docs / "seances").resolve()) and cible.suffix == ".pdf" and cible.exists():
                        cible.unlink()
                        modifies.append(cible)
        contenu = json.dumps({"version": 1, "annee": d["annee"], "classes": classes}, ensure_ascii=False, indent=2) + "\n"
        if not manifeste.exists() or manifeste.read_text(encoding="utf-8") != contenu:
            manifeste.parent.mkdir(parents=True, exist_ok=True)
            manifeste.write_text(contenu, encoding="utf-8")
            modifies.append(manifeste)
        return modifies


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    print(len(publier(Path(__file__).resolve().parents[1], args.dry_run)), "fichier(s) préparé(s)")
