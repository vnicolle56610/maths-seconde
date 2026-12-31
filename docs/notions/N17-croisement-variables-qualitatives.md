---
title: Tableaux croisés et variables qualitatives
description: Cours et exercices de Seconde pour lire un tableau croisé, interpréter des effectifs et contrôler la population de référence.
---

# N17 — Tableaux croisés et variables qualitatives

Un tableau croisé organise deux variables qualitatives dans une même lecture. Les documents font compléter des tableaux, interpréter des effectifs croisés et garder la population de référence sous contrôle. Cette rigueur prépare les raisonnements de probabilités conditionnelles simples, où le choix de la ligne ou de la colonne devient décisif.

<!-- NOTION-NAV:START -->
<nav class="notion-nav" aria-label="Navigation entre notions">
<a class="notion-nav__btn notion-nav__btn--prev" href="../N16-information-chiffree-statistiques/"><span class="notion-nav__icon"><svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path d="M16 6v12L6 12z" fill="currentColor"/></svg></span><span class="notion-nav__text"><small>Notion précédente</small><span class="notion-nav__title">N16 — Information chiffrée et statistiques</span></span></a>
<a class="notion-nav__btn notion-nav__btn--next" href="../N18-probabilites-echantillonnage/"><span class="notion-nav__text"><small>Notion suivante</small><span class="notion-nav__title">N18 — Probabilités et échantillonnage</span></span><span class="notion-nav__icon"><svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path d="M8 6v12l10-6z" fill="currentColor"/></svg></span></a>
</nav>
<!-- NOTION-NAV:END -->

<!-- CHOIX-RESSOURCES:START -->
<nav class="notion-work" aria-labelledby="choisir-mon-travail">
  <h2 id="choisir-mon-travail">Par où commencer ?</h2>
  <div class="notion-work-grid">
    <a class="notion-work-card" href="../../cours/COURS_N17_CROISEMENT_VARIABLES_QUALITATIVES.pdf">
      <strong>Je découvre</strong>
      <span class="notion-work-advice">Lire le cours et ses exemples.</span>
      <span class="notion-work-action">Ouvrir le cours <span aria-hidden="true">→</span></span>
    </a>
    <a class="notion-work-card" href="../../automatismes/qcm-N17-croisement-variables-qualitatives/">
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

    - Lire et compléter un tableau croisé.
    - Interpréter des effectifs croisés.
    - Garder la population de référence sous contrôle.

## Documents

<!-- AUTO-DOCS:START -->
- [Cours N17 — Tableaux croisés et variables qualitatives](../cours/COURS_N17_CROISEMENT_VARIABLES_QUALITATIVES.pdf)
- [TD N17 — Tableaux croisés et variables qualitatives](../td/TD_N17_CROISEMENT_VARIABLES_QUALITATIVES.pdf)
<!-- AUTO-DOCS:END -->

<!-- AUTO-EVAL:START -->
- 🎯 Évaluée au mini-test 6 du mercredi 19 mai : [devoir blanc en ligne le lundi 10 mai](../preparer-evaluation/index.md#mt6-2026-2027)
<!-- AUTO-EVAL:END -->

<!-- AUTOMATISMES-WEB:START -->
- ⚡ [Automatismes N17 en ligne : énoncés, corrigés et entraînement interactif](../automatismes/automatismes-N17-croisement-variables-qualitatives.md)
<!-- AUTOMATISMES-WEB:END -->

<!-- PARCOURS-GUIDE:START -->
### Parcours guidé

Des fiches pour reprendre la notion en autonomie : à la maison, après une absence ou avant une évaluation. Chaque bloc commence par un **exemple résolu**. Les réponses sont imprimées **à l'envers** dans les cadres « Je vérifie » : répondre d'abord, retourner la feuille ensuite. En cas d'erreur, relire le cadre « Dans mon cours ».

**Pour réviser** : pour chaque bloc, tenter d'abord la dernière question sans aide. Si elle est réussie, passer au bloc suivant ; sinon, lire l'exemple résolu et faire tout le bloc. Terminer par les exercices du TD indiqués à côté des questions.

- 📝 [Fiche 1 — Lire et compléter un tableau croisé](../parcours-guide/PARCOURS_GUIDE_N17_FICHE_1.pdf) : Lire une case et une marge, compléter un tableau croisé, puis repérer le groupe de référence d'une question.
- 📝 [Fiche 2 — Fréquences marginales et conditionnelles](../parcours-guide/PARCOURS_GUIDE_N17_FICHE_2.pdf) : Calculer une fréquence dans la population entière ou dans un sous-groupe, puis comparer deux groupes.
- 📝 [Fiche 3 — Filtrer avec ET, OU, NON](../parcours-guide/PARCOURS_GUIDE_N17_FICHE_3.pdf) : Sélectionner des individus avec des critères, compter sans double comptage, puis lire un programme.
- 📝 [Fiche passerelle — Construire, comparer, critiquer](../parcours-guide/PARCOURS_GUIDE_N17_FICHE_4.pdf) : Construire un tableau à partir de pourcentages, vérifier une affirmation, puis mener seul une étude complète.

À la maison, ignorer les cases « STOP ». Faire le ticket de sortie seul, à la fin, puis l'apporter au cours suivant pour le faire vérifier.
<!-- PARCOURS-GUIDE:END -->

## Notions essentielles

!!! essentiel ""

    Un tableau croisé d'effectifs présente les effectifs d'une population selon deux variables qualitatives ; les totaux de lignes et de colonnes sont appelés des marges. Une fréquence marginale utilise le total de la population comme référence. Une fréquence conditionnelle utilise un sous-groupe comme référence : si `A` et `B` sont deux caractères, la fréquence de `A` parmi les individus de `B` est `f_B(A) = effectif(A∩B) / effectif(B)`.

    Avant tout calcul de pourcentage, il faut écrire une phrase du type « on se place parmi les… » : le dénominateur est alors l'effectif de ce groupe. En général, `f_B(A) ≠ f_A(B)` : ces deux fréquences répondent à des questions différentes.

    Les filtres ET, OU, NON permettent de traduire des critères sur une liste d'individus : « A ET B » garde les individus vérifiant les deux conditions, « A OU B » garde ceux qui en vérifient au moins une, « NON A » garde ceux qui ne vérifient pas A.

## Exemple

!!! exemple ""

    Dans une enquête sur 120 élèves, 30 viennent à vélo, dont 20 pratiquent un sport en club. La fréquence des sportifs parmi les cyclistes est `f_vélo(sport) = 20/30 ≈ 66,7 %`.

    Ce n'est pas la même chose que la fréquence des cyclistes parmi les sportifs, qui se calcule avec un dénominateur différent.

## Repère historique — John Snow : croiser les groupes pour comparer

!!! historique ""

    John Snow, Londres, 1854
    {: .frise data-annee="1854" }

    Lors de l’épidémie de choléra de 1854 à Londres, John Snow étudie notamment des habitations desservies par deux compagnies d’eau. Leurs clients vivent dans des quartiers en partie mêlés, mais les compagnies ne prélèvent plus leur eau au même endroit dans la Tamise. Classer les observations selon l’approvisionnement permet de comparer des groupes autrement que par leur seule localisation. Cette enquête historique dépasse ainsi la célèbre carte de la pompe de Broad Street.

    Dans un exemple moderne fictif, on classe 200 foyers selon leur fournisseur et la présence d’un incident : 12 foyers sur 80 chez A, 6 sur 120 chez B. Le tableau croisé associe deux variables qualitatives, fournisseur et incident. La fréquence d’incident parmi les clients de A vaut `12/80 = 15 %`. La fréquence des clients de A parmi les foyers avec incident vaut au contraire `12/18 ≈ 66,7 %`. Le numérateur est identique, mais le groupe de référence change. Organiser les données en tableau aide à rendre cette différence visible ; une association observée ne suffit cependant pas, à elle seule, à établir une cause.

    Source : [UCLA, John Snow Archive, *The Grand Experiment*](https://epi-snow.ph.ucla.edu/Stream3_GrandExperiment_d.html).

## Voir aussi

- PRÉREQUIS : [N16](N16-information-chiffree-statistiques.md) (Les populations de référence sont déjà travaillées.)
- PROLONGEMENT : [N18](N18-probabilites-echantillonnage.md) (Les probabilités réutilisent ces lectures.)
