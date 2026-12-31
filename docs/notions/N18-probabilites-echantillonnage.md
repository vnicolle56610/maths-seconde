---
title: Probabilités et échantillonnage
description: Cours et exercices de Seconde pour modéliser une situation probabiliste, interpréter un conditionnement et lire une simulation.
---

# N18 — Probabilités et échantillonnage

Les probabilités transforment une situation aléatoire en modèle calculable. Les ressources font passer d’un contexte à un modèle, interpréter une probabilité conditionnelle et lire une simulation. Le vocabulaire des données reste important pour éviter de confondre effectifs, fréquences et probabilités.

<!-- NOTION-NAV:START -->
<nav class="notion-nav" aria-label="Navigation entre notions">
<a class="notion-nav__btn notion-nav__btn--prev" href="../N17-croisement-variables-qualitatives/"><span class="notion-nav__icon"><svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path d="M16 6v12L6 12z" fill="currentColor"/></svg></span><span class="notion-nav__text"><small>Notion précédente</small><span class="notion-nav__title">N17 — Tableaux croisés et variables qualitatives</span></span></a>
<a class="notion-nav__btn notion-nav__btn--next" href="../N19-synthese-statistiques-probabilites/"><span class="notion-nav__text"><small>Notion suivante</small><span class="notion-nav__title">N19 — Synthèse statistiques et probabilités</span></span><span class="notion-nav__icon"><svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path d="M8 6v12l10-6z" fill="currentColor"/></svg></span></a>
</nav>
<!-- NOTION-NAV:END -->

<!-- CHOIX-RESSOURCES:START -->
<nav class="notion-work" aria-labelledby="choisir-mon-travail">
  <h2 id="choisir-mon-travail">Par où commencer ?</h2>
  <div class="notion-work-grid">
    <a class="notion-work-card" href="../../cours/COURS_N18_PROBABILITES_ECHANTILLONNAGE.pdf">
      <strong>Je découvre</strong>
      <span class="notion-work-advice">Lire le cours et ses exemples.</span>
      <span class="notion-work-action">Ouvrir le cours <span aria-hidden="true">→</span></span>
    </a>
    <a class="notion-work-card" href="../../automatismes/qcm-N18-probabilites-echantillonnage/">
      <strong>Je m’entraîne</strong>
      <span class="notion-work-advice">Essayer une série courte, puis vérifier ma réponse.</span>
      <span class="notion-work-action">Lancer un entraînement <span aria-hidden="true">→</span></span>
    </a>
    <a class="notion-work-card" href="#parcours-guide">
      <strong>Je reprends les bases</strong>
      <span class="notion-work-advice">Choisir une fiche avec un exemple résolu.</span>
      <span class="notion-work-action">Voir les fiches guidées <span aria-hidden="true">→</span></span>
    </a>
    <a class="notion-work-card" href="../../preparer-evaluation/#mt6-2026-2027">
      <strong>Je prépare un contrôle</strong>
      <span class="notion-work-advice">Retrouver les savoir-faire et les devoirs blancs.</span>
      <span class="notion-work-action">Préparer une évaluation <span aria-hidden="true">→</span></span>
    </a>
  </div>
</nav>
<!-- CHOIX-RESSOURCES:END -->

## Objectifs

!!! objectifs ""

    - Passer d'une situation à un modèle probabiliste.
    - Interpréter une probabilité conditionnelle.
    - Lire une simulation.

## Documents

<!-- AUTO-DOCS:START -->
- [Cours N18 — Probabilités et échantillonnage](../cours/COURS_N18_PROBABILITES_ECHANTILLONNAGE.pdf)
- [TD N18 — Probabilités et échantillonnage](../td/TD_N18_PROBABILITES_ECHANTILLONNAGE.pdf)
<!-- AUTO-DOCS:END -->

<!-- AUTO-EVAL:START -->
- 🎯 Évaluée au mini-test 6 du mercredi 19 mai : [devoir blanc en ligne le lundi 10 mai](../preparer-evaluation/index.md#mt6-2026-2027)
<!-- AUTO-EVAL:END -->

<!-- AUTOMATISMES-WEB:START -->
- ⚡ [Automatismes N18 en ligne : énoncés, corrigés et entraînement interactif](../automatismes/automatismes-N18-probabilites-echantillonnage.md)
<!-- AUTOMATISMES-WEB:END -->

<!-- PARCOURS-GUIDE:START -->
### Parcours guidé

Des fiches pour reprendre la notion en autonomie : à la maison, après une absence ou avant une évaluation. Chaque bloc commence par un **exemple résolu**. Les réponses sont imprimées **à l'envers** dans les cadres « Je vérifie » : répondre d'abord, retourner la feuille ensuite. En cas d'erreur, relire le cadre « Dans mon cours ».

**Pour réviser** : pour chaque bloc, tenter d'abord la dernière question sans aide. Si elle est réussie, passer au bloc suivant ; sinon, lire l'exemple résolu et faire tout le bloc. Terminer par les exercices du TD indiqués à côté des questions.

- 📝 [Fiche 1 — Décrire un événement et calculer sa probabilité](../parcours-guide/PARCOURS_GUIDE_N18_FICHE_1.pdf) : Écrire un événement comme un ensemble d'issues, calculer sa probabilité, puis utiliser l'événement contraire et la réunion.
- 📝 [Fiche 2 — Probabilités conditionnelles et arbres](../parcours-guide/PARCOURS_GUIDE_N18_FICHE_2.pdf) : Calculer une probabilité conditionnelle avec un tableau, compléter un arbre pondéré, puis calculer la probabilité d'un chemin.
- 📝 [Fiche 3 — Échantillonnage et simulation](../parcours-guide/PARCOURS_GUIDE_N18_FICHE_3.pdf) : Distinguer fréquence observée et probabilité, utiliser la loi des grands nombres, puis lire un programme de simulation.
- 📝 [Fiche passerelle — Du tableau à l'arbre](../parcours-guide/PARCOURS_GUIDE_N18_FICHE_4.pdf) : Passer d'un énoncé à un tableau, comparer deux probabilités conditionnelles, puis traiter seul un problème de détection.

À la maison, ignorer les cases « STOP ». Faire le ticket de sortie seul, à la fin, puis l'apporter au cours suivant pour le faire vérifier.
<!-- PARCOURS-GUIDE:END -->

## Notions essentielles

!!! essentiel ""

    Dans une expérience aléatoire, l'univers `Ω` est l'ensemble des issues possibles et un événement est une partie de `Ω`. Une loi de probabilité associe à chaque issue un nombre compris entre 0 et 1, de sorte que la somme des probabilités de toutes les issues vaut 1. En cas d'équiprobabilité, `P(A) = Card(A) / Card(Ω)`. Si `Ā` désigne l'événement contraire de `A`, alors `P(Ā) = 1 - P(A)`.

    La probabilité de `B` sachant `A`, notée `P_A(B)`, mesure la probabilité de `B` lorsqu'on se place dans la situation où `A` est réalisé : `P_A(B) = P(A∩B) / P(A)`. En général, `P_A(B) ≠ P_B(A)` : le dénominateur n'est pas le même. Dans un arbre pondéré, les branches portent des probabilités, souvent conditionnelles à partir du deuxième niveau, et la probabilité d'un chemin est le produit des probabilités portées par ses branches.

    Un échantillon est un ensemble d'observations obtenu en répétant une expérience. La fréquence observée peut varier d'un échantillon à l'autre : c'est la fluctuation d'échantillonnage. Lorsque le nombre d'essais est grand, la fréquence observée est en général proche de la probabilité, mais une simulation ne démontre pas une valeur exacte.

## Exemple

!!! exemple ""

    Une population de 200 pièces contient 30 pièces défectueuses. La probabilité de tirer une pièce défectueuse au hasard est `P = 30/200 = 0,15`.

    Sur 50 tirages simulés, on n'obtient pas nécessairement exactement `50 × 0,15 = 7,5` pièces défectueuses : le résultat fluctue d'une simulation à l'autre autour de cette valeur attendue.

## Repère historique — Bernoulli : relier la fréquence au modèle probabiliste

!!! historique ""

    Jacques Bernoulli, *Ars conjectandi*, 1713
    {: .frise data-annee="1713" }

    Dans l’*Ars conjectandi*, publié en 1713 après sa mort, Jacques Bernoulli développe un résultat fondateur de la loi des grands nombres. Il s’intéresse au lien entre une probabilité et la fréquence observée lors d’expériences répétées. Dans le cadre actuel d’essais indépendants ayant la même probabilité de succès, augmenter le nombre d’essais rend très probable une fréquence proche de cette probabilité. Cela ne garantit ni une égalité exacte ni un rapprochement régulier à chaque nouvel essai.

    Prenons un exemple moderne : une simulation répète des lancers indépendants d’un dé équilibré et compte les six. La probabilité théorique est `1/6`, mais dix lancers peuvent donner zéro, un ou plusieurs six. Même sur 600 lancers, obtenir exactement 100 six n’est pas obligatoire. Une série plus longue aide à étudier la stabilisation des fréquences ; elle ne prouve pas à elle seule que le dé est équilibré. Le modèle, ses hypothèses et les résultats observés jouent donc des rôles distincts. Cette distinction permet de lire une simulation sans confondre fluctuation et erreur de calcul.

    Source : [MacTutor, université de St Andrews, biographie de Jacques Bernoulli](https://mathshistory.st-andrews.ac.uk/Biographies/Bernoulli_Jacob/).

## Voir aussi

- PRÉREQUIS : [N17](N17-croisement-variables-qualitatives.md) (Les tableaux croisés aident à organiser les informations.)
