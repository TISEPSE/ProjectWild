# Conception du jeu

[Accueil](../README.md) · [Décisions](DECISIONS.md)

ProjectWild est le nom provisoire d’un FPS fantastique original avec des éléments de RPG. Le joueur explore librement un monde en relief, exclusivement à la première personne. Guns ’n Goblins sert de référence pour le mélange de 2D et de 3D. Le jeu doit développer son identité propre.

## Première expérience recherchée

Une petite forêt jouable doit permettre de juger les sensations de déplacement, la lisibilité des créatures et la fluidité avant d’étendre le monde. Le premier test technique peut se faire dans une scène simple.

Le parcours suivant reste à valider avant développement.

1. Suivre un chemin entre des arbres et des rochers, puis quitter le sentier pour tester les pentes et les collisions.
2. Contourner un gobelin immobile. Ses huit vues doivent se succéder sans que son corps se tourne artificiellement vers le joueur.
3. Le regarder marcher derrière un arbre, puis réapparaître sans rupture du cycle de marche.
4. Dans une phase ultérieure, tester une rencontre simple avec détection, poursuite, attaque, dégâts, mort et objet récupérable.

## Commandes et progression envisagées

Tester une caméra stable à la souris et les déplacements ZQSD et WASD via Enhanced Input. Saut, sprint, accroupissement, interactions, sensibilité et champ de vision réglables restent à préciser. Les mouvements de caméra additionnels devront rester discrets et configurables.

Les armes, la magie, le rythme et la difficulté restent ouverts. Si le combat est retenu, les impacts suivront les volumes physiques et les animations seront synchronisées avec les dégâts. Inventaire, équipement, artisanat, quêtes, dialogues et progression sont des pistes à long terme.

L’extension du monde pourra associer des zones composées à la main et une génération procédurale contrôlée. Les règles de placement devront préserver les itinéraires et la cohérence du terrain.
