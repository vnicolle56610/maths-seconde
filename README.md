# Maths Seconde

Site de ressources pour les élèves de Seconde mathématiques.

On y trouvera progressivement :

- les cours ;
- les TD ;
- les fiches méthodes ;
- les automatismes ;
- les corrigés publiés ;
- une progression visuelle des notions.


## Calendrier de l’accueil (15/12/2026)

Le bloc « En ce moment », la carte de préparation et les archives des évaluations
suivent la date de Paris dans le navigateur, à l’ouverture, au retour sur la page
et chaque minute si elle reste ouverte. Aucun ordinateur enseignant ni connexion
à PRONOTE n’est nécessaire pour ces changements de date.

`scripts/calendrier_public.py` prépare `docs/assets/calendrier.json` lors de la
publication habituelle des devoirs blancs. Seuls les états déjà publiés et les
annonces autorisées y figurent ; aucune échéance ne publie de PDF supplémentaire.
La version statique du site reste utilisable sans JavaScript.


### Accès aux fiches par classe (15/12/2026)

Les boutons de l’accueil ouvrent directement le PDF d’une seule séance pour chaque
classe. `fiches_seance.yaml` déclare les recueils élèves publiables. Le script
`scripts/publier_fiches_seance.py` extrait leurs pages et construit les liens datés ;
il est appelé par `scripts/lancer_publication.sh`. Les recueils A4, documents
professeurs et fichiers non déclarés ne sont pas publiés par ce circuit.

La mention « fiche prévue » distingue le planning d’une séance réellement relevée.
Pour le groupe A de Première, PRONOTE prime : le PDF est recalé avant l’export,
et la fiche principale reste celle de la dernière séance réellement renseignée.
La date seule ne fait jamais avancer le cours. L’outil PRONOTE enchaîne lecture,
recalage, compilation et préparation du site ; la publication passe ensuite par
le circuit habituel. Le lecteur est encore limité à ce groupe pilote.
