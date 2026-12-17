# Direction artistique

[Accueil](../README.md) · [Sprites directionnels](DIRECTIONAL_SPRITES.md)

Les paysages, la végétation, les bâtiments et les objets du décor sont en 3D stylisée. Les créatures, animaux et PNJ, y compris les boss et marchands, sont visibles en pixel art 2D. Les volumes 3D de navigation et de collision restent invisibles.

## Vérifier l’intégration dans le décor

| Situation | Résultat recherché |
| --- | --- |
| Approche et recul | Pixels nets, silhouette lisible, aucun halo blanc ni scintillement gênant. |
| Passage derrière un tronc | Le tronc masque uniquement la partie cachée du sprite. |
| Marche sur une pente | Les pieds restent au contact du sol et l’ombre suit la créature. |
| Passage du soleil à l’ombre | Les couleurs restent cohérentes avec la scène et la silhouette reste lisible. |
| Vue lointaine | Le brouillard et la profondeur affectent le sprite comme son environnement. |

Comparer les matériaux sur une même scène, avec un cadrage identique. Examiner les contours en mouvement avant de retenir un anticrénelage ou un post-traitement.

## Pistes à valider

Explorer des formes low poly lisibles, des textures stylisées, des ombres douces et une végétation légèrement animée. Comparer le gain d’ambiance et le coût du brouillard, du vent, des particules et des variations de lumière. Les sons localisés et les pas selon la surface peuvent renforcer l’immersion.

La palette, le niveau de détail, les mains et les armes en vue subjective restent à définir avec Baptiste. Blender et Aseprite ou un équivalent sont des outils envisagés. Consigner la source et la licence de chaque ressource externe avant intégration.
