---
title: Vecteurs du plan
description: Cours et exercices de Seconde sur les vecteurs, coordonnées, normes, milieux, déterminant et alignement.
---

# N07 — Vecteurs du plan

<!-- NOTION-NAV:START -->
<nav class="notion-nav" aria-label="Navigation entre notions">
<a class="notion-nav__btn notion-nav__btn--prev" href="../N06-synthese-nombres-calculs/"><span class="notion-nav__icon"><svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path d="M16 6v12L6 12z" fill="currentColor"/></svg></span><span class="notion-nav__text"><small>Notion précédente</small><span class="notion-nav__title">N06 — Synthèse nombres et calculs</span></span></a>
<a class="notion-nav__btn notion-nav__btn--next" href="../N08-droites-equations/"><span class="notion-nav__text"><small>Notion suivante</small><span class="notion-nav__title">N08 — Droites et équations dans le plan</span></span><span class="notion-nav__icon"><svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path d="M8 6v12l10-6z" fill="currentColor"/></svg></span></a>
</nav>
<!-- NOTION-NAV:END -->

<!-- CHOIX-RESSOURCES:START -->
<nav class="notion-work" aria-labelledby="choisir-mon-travail">
  <h2 id="choisir-mon-travail">Par où commencer ?</h2>
  <div class="notion-work-grid">
    <a class="notion-work-card" href="../../cours/COURS_N07_VECTEURS_DU_PLAN.pdf">
      <strong>Je découvre</strong>
      <span class="notion-work-advice">Lire le cours et ses exemples.</span>
      <span class="notion-work-action">Ouvrir le cours <span aria-hidden="true">→</span></span>
    </a>
    <a class="notion-work-card" href="../../automatismes/qcm-N07-vecteurs-du-plan/">
      <strong>Je m’entraîne</strong>
      <span class="notion-work-advice">Essayer une série courte, puis vérifier ma réponse.</span>
      <span class="notion-work-action">Lancer un entraînement <span aria-hidden="true">→</span></span>
    </a>
    <a class="notion-work-card" href="#parcours-guide">
      <strong>Je reprends les bases</strong>
      <span class="notion-work-advice">Choisir une fiche avec un exemple résolu.</span>
      <span class="notion-work-action">Voir les fiches guidées <span aria-hidden="true">→</span></span>
    </a>
    <a class="notion-work-card" href="../../preparer-evaluation/#ds2-2026-2027">
      <strong>Je prépare un contrôle</strong>
      <span class="notion-work-advice">Retrouver les savoir-faire et les devoirs blancs.</span>
      <span class="notion-work-action">Préparer une évaluation <span aria-hidden="true">→</span></span>
    </a>
  </div>
</nav>
<!-- CHOIX-RESSOURCES:END -->

Un vecteur code un déplacement et permet de calculer dans le plan. Les ressources portent sur les coordonnées, les normes, les milieux et le déterminant, avec des applications à l’alignement. Cette approche prépare l’étude des droites et donne une méthode de preuve dans un repère.

## Objectifs

!!! objectifs ""

    - Calculer les coordonnées d’un vecteur.
    - Utiliser normes et milieux.
    - Prouver un alignement avec le déterminant.

## Documents

<!-- AUTO-DOCS:START -->
- [Cours N07 — Vecteurs du plan](../cours/COURS_N07_VECTEURS_DU_PLAN.pdf)
- [TD N07 — Vecteurs du plan](../td/TD_N07_VECTEURS_DU_PLAN.pdf)
- [Corrigé TD N07](../corriges/CORRIGE_TD_N07_VECTEURS_DU_PLAN_AVEC_ENONCES.pdf)
<!-- AUTO-DOCS:END -->

<!-- AUTO-EVAL:START -->
- 🎯 Pour réviser : [devoir blanc du mini-test 3 du mercredi 16 décembre 2026](../preparer-evaluation/index.md#mt3-2026-2027)
- 🔁 Après le mini-test 3 : [sujets et corrigés](../preparer-evaluation/index.md#mt3-2026-2027)
- 🎯 Évaluée au DS2 du jeudi 14 janvier : [devoir blanc en ligne le mardi 5 janvier](../preparer-evaluation/index.md#ds2-2026-2027)
<!-- AUTO-EVAL:END -->

<!-- AUTOMATISMES-WEB:START -->
- ⚡ [Automatismes N07 en ligne : énoncés, corrigés et entraînement interactif](../automatismes/automatismes-N07-vecteurs-du-plan.md)
<!-- AUTOMATISMES-WEB:END -->

<!-- PARCOURS-GUIDE:START -->
### Parcours guidé

Des fiches pour reprendre la notion en autonomie : à la maison, après une absence ou avant une évaluation. Chaque bloc commence par un **exemple résolu**. Les réponses sont imprimées **à l'envers** dans les cadres « Je vérifie » : répondre d'abord, retourner la feuille ensuite. En cas d'erreur, relire le cadre « Dans mon cours ».

**Pour réviser** : pour chaque bloc, tenter d'abord la dernière question sans aide. Si elle est réussie, passer au bloc suivant ; sinon, lire l'exemple résolu et faire tout le bloc. Terminer par les exercices du TD indiqués à côté des questions.

- 📝 [Fiche 1 — Un vecteur, c'est un déplacement](../parcours-guide/PARCOURS_GUIDE_N07_FICHE_1.pdf) · ✔️ [corrigé](../parcours-guide/PARCOURS_GUIDE_N07_FICHE_1_CORRIGE.pdf) : décrire un déplacement sur un quadrillage, reconnaître deux vecteurs égaux, construire un représentant, opposé et milieu.
- 📝 [Fiche 2 — Additionner des vecteurs](../parcours-guide/PARCOURS_GUIDE_N07_FICHE_2.pdf) · ✔️ [corrigé](../parcours-guide/PARCOURS_GUIDE_N07_FICHE_2_CORRIGE.pdf) : construire une somme bout à bout, simplifier avec la relation de Chasles, parallélogramme et égalité de vecteurs.
- 📝 [Fiche 3 — Coordonnées d'un vecteur](../parcours-guide/PARCOURS_GUIDE_N07_FICHE_3.pdf) · ✔️ [corrigé](../parcours-guide/PARCOURS_GUIDE_N07_FICHE_3_CORRIGE.pdf) : lire les coordonnées d'un vecteur, calculer arrivée moins départ avec des nombres négatifs, retrouver un point, coordonnées d'une somme.
- 📝 [Fiche 4 — Norme, distance et milieu](../parcours-guide/PARCOURS_GUIDE_N07_FICHE_4.pdf) · ✔️ [corrigé](../parcours-guide/PARCOURS_GUIDE_N07_FICHE_4_CORRIGE.pdf) : norme d'un vecteur avec Pythagore, distance entre deux points, coordonnées du milieu, parallélogramme par les diagonales.
- 📝 [Fiche 5 — Colinéarité, alignement, parallélisme](../parcours-guide/PARCOURS_GUIDE_N07_FICHE_5.pdf) · ✔️ [corrigé](../parcours-guide/PARCOURS_GUIDE_N07_FICHE_5_CORRIGE.pdf) : multiplier un vecteur par un réel, coordonnées de ku, déterminant et colinéarité, prouver un alignement ou un parallélisme.

À la maison, ignorer les cases « STOP ». Faire le ticket de sortie seul, à la fin, puis l'apporter au cours suivant pour le faire vérifier. Ne lire le corrigé qu'après avoir cherché.
<!-- PARCOURS-GUIDE:END -->

## Notions essentielles

!!! essentiel ""

    Un vecteur représente un déplacement : il possède une direction, un sens et une longueur appelée norme.

    Deux vecteurs sont égaux lorsqu'ils décrivent le même déplacement. Le point de départ choisi pour les représenter n'est pas ce qui compte.

    Dans un repère, les coordonnées de `AB` se calculent en faisant arrivée moins départ : abscisse de `B` moins abscisse de `A`, puis ordonnée de `B` moins ordonnée de `A`.

    La norme d'un vecteur donne une distance. Les coordonnées du milieu d'un segment se calculent en faisant la moyenne des coordonnées des extrémités.

    Deux vecteurs colinéaires ont la même direction. On peut tester la colinéarité avec la proportionnalité des coordonnées ou avec un déterminant nul. Cela sert à prouver des alignements ou des parallélismes.

## Exemple

!!! exemple ""

    Si `A(1 ; 2)` et `B(4 ; -1)`, alors le vecteur `AB` a pour coordonnées `(4 - 1 ; -1 - 2)`, donc `(3 ; -3)`.

    Ce vecteur indique que l'on avance de 3 unités horizontalement et que l'on descend de 3 unités verticalement.

## Repère historique — Wessel : composer des déplacements pour dresser des cartes

!!! historique ""

    Caspar Wessel, Danemark, 1797–1799
    {: .frise data-annee="1797" data-etiquette="1797" }

    Caspar Wessel travaille au XVIIIe siècle comme arpenteur et cartographe. Ses relevés de terrain le conduisent à réfléchir au calcul géométrique des directions et des longueurs. Dans un mémoire présenté en 1797 et publié en 1799, il développe une représentation géométrique de nombres que l’on appellera complexes. Sans étudier ces nombres en Seconde, on peut comprendre une idée de son travail : composer des segments orientés pour calculer un déplacement résultant.

    Voici une lecture moderne en coordonnées : un premier déplacement fait avancer de 3 unités vers l’est et de 2 vers le nord ; un second, de 1 vers l’ouest et de 4 vers le nord. Le déplacement total a pour coordonnées `(3 ; 2) + (−1 ; 4) = (2 ; 6)`. Le point de départ sert à situer le trajet, mais il ne change pas ce bilan. C’est l’intérêt du vecteur : conserver direction, sens et longueur d’un déplacement tout en permettant de le représenter ailleurs dans le plan. Les coordonnées rendent cette composition calculable.

    Source : [MacTutor, université de St Andrews, biographie de Caspar Wessel](https://mathshistory.st-andrews.ac.uk/Biographies/Wessel/).

## Voir aussi

- PROLONGEMENT : [N08](N08-droites-equations.md) (Les droites utilisent directions et déterminants.)
