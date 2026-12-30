# Maths Seconde

Site de ressources pour les élèves de Seconde mathématiques.

On y trouvera progressivement :

- les cours ;
- les TD ;
- les fiches méthodes ;
- les automatismes ;
- les corrigés publiés ;
- une progression visuelle des notions.


## Accueil public et page « Mes classes » (31/12/2026)

L’accueil s’adresse à tous les visiteurs. Le bloc « En ce moment » (classe, travail
PRONOTE, fiches de séance, prochaine évaluation) est sur `docs/mes-classes.md`,
accessible par la barre du haut et par un lien de l’accueil. Ne pas le remettre dans
`docs/index.md`. Ses liens sont écrits en `../` par `publier_devoirs_blancs.py`.

## Calendrier de « Mes classes » (15/12/2026)

Le bloc « En ce moment » et les archives des évaluations
suivent la date de Paris dans le navigateur, à l’ouverture, au retour sur la page
et chaque minute si elle reste ouverte. Aucun ordinateur enseignant ni connexion
à PRONOTE n’est nécessaire pour ces changements de date.

`scripts/calendrier_public.py` prépare `docs/assets/calendrier.json` lors de la
publication habituelle des devoirs blancs. Seuls les états déjà publiés et les
annonces autorisées y figurent ; aucune échéance ne publie de PDF supplémentaire.
La version statique du site reste utilisable sans JavaScript.


### Accès aux fiches par classe (15/12/2026)

Les boutons de « Mes classes » ouvrent directement le PDF d’une seule séance pour chaque
classe. `fiches_seance.yaml` déclare les recueils élèves publiables. Le script
`scripts/publier_fiches_seance.py` extrait leurs pages et construit les liens datés ;
il est appelé par `scripts/lancer_publication.sh`. Les recueils A4, documents
professeurs et fichiers non déclarés ne sont pas publiés par ce circuit.

La mention « fiche prévue » distingue le planning d’une séance réellement relevée.
Pour les cinq classes (S06, S19, P14, 1S_A, 1S_B), PRONOTE prime : le PDF est recalé avant l’export,
et la fiche principale reste celle de la dernière séance réellement renseignée.
La date seule ne fait jamais avancer le cours. L’outil PRONOTE enchaîne lecture,
recalage, compilation et préparation du site ; la publication passe ensuite par
le circuit habituel. Dans « Cahier de textes à copier », le bouton « Adapter les fiches depuis PRONOTE » retrouve la classe et la date sélectionnées, ouvre la connexion au besoin, puis recale les fiches (anciens livrets compris). Enregistrez d’abord les retouches dans PRONOTE ; les retouches locales seules ne remplacent pas cette source.

Le travail collectif relevé dans PRONOTE est aussi affiché par classe via
`docs/assets/travail-classe.json`, préparé par `../../pronote_notes/pilote_cahier_site.py`.
La synchronisation est déclenchée depuis l’outil ; le site n’est pas connecté directement à PRONOTE.
