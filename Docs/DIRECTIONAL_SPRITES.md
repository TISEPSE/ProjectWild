# Sprites à huit directions

[Accueil](../README.md) · [Critères visuels](ART_DIRECTION.md)

Le prototype de la carte `L_Directions` utilise le composant `UDirectionalSpriteComponent` et deux acteurs `AWildSpriteTarget`. Le premier est immobile, le second avance à 110 cm/s sur un trajet de 12 m avant de faire demi-tour. Ce mouvement scripté sert uniquement au test.

La planche originale [T_Scout.png](../SourceArt/Scout/T_Scout.png) contient huit colonnes dans l’ordre du tableau et six lignes de 48 pixels. Les deux premières lignes forment le repos à 2 images/s, les quatre suivantes la marche à 7 images/s. Le foulard et la plume aident à reconnaître les côtés. Les 16 Flipbooks sont affectés dans la carte via les tableaux IdleViews et WalkViews.

## Sélection de la vue

1. Conserver l’orientation physique de la créature pour ses déplacements, ses collisions et sa navigation.
2. Projeter sur le plan horizontal son vecteur avant et le vecteur allant de la créature vers la caméra. Utiliser la position de la caméra, même si le joueur regarde ailleurs.
3. Calculer l’angle signé avec les projections sur les axes droit et avant de la créature. La convention proposée utilise `atan2(droite, avant)` en degrés, ramené dans [0, 360[.
4. Choisir le secteur de 45° le plus proche. Conserver le secteur courant légèrement au-delà de sa frontière de 22,5° pour éviter les oscillations. Régler cette marge par essai et calculer les écarts sur le cercle.
5. Orienter uniquement le plan visuel vers la caméra autour de l’axe vertical. Si la projection est presque nulle, tester le maintien de la dernière vue valide.

| Angle central | Vue depuis la position de la caméra |
| --- | --- |
| 0° | Face |
| 45° | Trois-quarts avant droit |
| 90° | Profil droit |
| 135° | Trois-quarts arrière droit |
| 180° | Dos |
| 225° | Trois-quarts arrière gauche |
| 270° | Profil gauche |
| 315° | Trois-quarts avant gauche |

La droite est celle de la créature. Pour une même action, transférer la progression relative du cycle au changement de vue, même si les Flipbooks ont des durées différentes. Prévoir des réglages de cadence, durée, boucle, priorité, ancrage et échelle. Éviter le miroir automatique pour les détails asymétriques.

## Test en mode jeu

Avec les variables du [README](../README.md), après compilation de ProjectWildEditor.

```powershell
& "$engine\Binaries\Win64\UnrealEditor-Cmd.exe" $project /Game/ProjectWild/Maps/L_Directions -game -windowed -unattended -nosound -UseFixedTimeStep -fps=60 -CaptureOrbit '-ExecCmds=Automation RunTests ProjectWild.Sprites.Orbit' '-TestExit=Automation Test Queue Empty'
```

Le test contrôle les huit vues sur les deux acteurs, le franchissement de la limite angulaire avec une marge de 3°, le passage à 0°, la conservation de la phase de lecture et la vue en surplomb. Il place ensuite le joueur aux huit repères autour de la cible. Vérifier `Test Completed. Result={Success}` dans le journal. L’option `-CaptureOrbit` produit huit captures dans `Saved/Screenshots/WindowsEditor`.

Le matériau masqué sans éclairage conserve les couleurs du sprite. L’ombre de contact est une image translucide horizontale prévue pour le sol plat du test. La caméra utilisée est celle du premier joueur local. Le comportement en pente et l’éclairage dynamique restent à étudier.

## Marche de trois quarts — correction différée

Sur L_Directions, Baptiste observe que le mannequin avance mais que le mouvement des pieds donne parfois l’impression d’une marche arrière lorsqu’il est vu de trois quarts. La cause reste à identifier. Le test Orbit vérifie la sélection des vues et la continuité du cycle, sans contrôler visuellement les appuis.

Pour reproduire, observer le marcheur depuis un point fixe dans les deux sens de son trajet, hors demi-tour. Comparer les quatre vues de trois quarts au profil. Suivre un pied image par image pendant l’appui et vérifier qu’il reste proche du même point au sol pendant que le corps avance.

## Essais complémentaires

- Tour complet autour d’une créature immobile, puis rotation de la créature seule. Vérifier les huit vues, la transition 359°/0° et les frontières de secteur.
- Déplacement simultané, recul et pas latéraux. Contrôler que la direction du mouvement ne remplace pas l’orientation réelle et que la marche reste continue.
- Pente, caméra très proche ou en surplomb. Contrôler les pieds, la stabilité de la vue et les collisions.
- Plusieurs créatures visibles. Vérifier l’indépendance des animations et mesurer le coût des mises à jour.

Course, attaque, réaction aux dégâts et mort viendront selon les besoins validés.
