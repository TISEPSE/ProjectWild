# Sprites à huit directions

[Accueil](../README.md) · [Critères visuels](ART_DIRECTION.md)

Le prototype de la carte `L_Directions` utilise le composant `UDirectionalSpriteComponent` et deux acteurs `AWildSpriteTarget`. Le premier est immobile, le second avance à 110 cm/s sur un trajet de 12 m avant de faire demi-tour. Ce mouvement scripté sert uniquement au test.

La planche originale [T_Scout.png](../SourceArt/Scout/T_Scout.png) contient huit colonnes dans l’ordre du tableau et six lignes de 48 pixels. Les deux premières lignes forment le repos à 2 images/s, les quatre suivantes la marche à 8,8 images/s dans l’ordre 2, 5, 4, 3 (numérotation à partir de zéro). Le foulard et la plume aident à reconnaître les côtés. Les 16 Flipbooks sont affectés dans la carte via les tableaux IdleViews et WalkViews.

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

Le matériau masqué sans éclairage conserve les couleurs du sprite. Le mannequin cherche le sol sur 35 cm au-dessus et au-dessous du pied de sa capsule. Il garde le sprite vertical, place son pivot 1,5 cm au-dessus de la surface et oriente l’ombre selon la normale locale. La caméra utilisée est celle du premier joueur local. Le relief sous chaque botte et l’éclairage dynamique restent à évaluer.

## Marche de trois quarts du 19 décembre 2026

Comparer les appuis à vitesse réelle, au ralenti ou pose par pose. Dans le cycle initial 2, 3, 4, 5, le pied qui reculait par rapport au torse se levait. Le pied resté au sol partait vers l’avant avec le corps, ce qui donnait l’impression de marcher à reculons. La correction échange les deux poses de passage dans chacun des huit Flipbooks. Elle conserve les dessins et les animations de repos.

La botte parcourt 8 pixels entre deux contacts, soit 25 cm à 0,32 pixel par centimètre. À 110 cm/s, le corps doit avancer de 12,5 cm entre deux poses. La nouvelle cadence vaut donc 8,8 images/s. Le contrôle géométrique porte sur les poses clés. Les quatre dessins de la marche restent discrets entre les appuis.

[ScoutWalk.py](../Tools/ScoutWalk.py) applique les poses par identifiant de sprite dans Unreal. L’option `-VerifyWalk` vérifie sans enregistrer. Le test Orbit vérifie les noms et la durée des séquences, puis le pivot et l’ombre sur une pente temporaire de 15°. Le comparateur HTML utilise la planche originale et une projection horizontale simplifiée.

Pour juger le résultat en jeu, observer le marcheur depuis un point fixe dans les deux sens de son trajet, hors demi-tour. Comparer les quatre vues de trois quarts au profil. Suivre un pied image par image pendant l’appui et vérifier qu’il reste proche du même point au sol pendant que le corps avance.

## Contre-jour dans Amberwood

Seul le Scout de la forêt utilise `M_ScoutRim`. Ce matériau Paper2D masqué et sans éclairage direct conserve la teinte du composant. Il lit le pixel courant de T_Scout, le voisin supérieur et le voisin latéral du côté du soleil. Un voisin situé hors de la case de 48 × 48 est considéré comme transparent. L’alpha de sortie reprend celui du dessin et du composant. La couleur chaude est appliquée à l’intérieur de la silhouette sur un pixel source.

La direction du soleil atmosphérique et celle de la caméra règlent l’intensité. L’effet s’atténue quand le sprite devient petit et disparaît lorsque le soleil passe sous l’horizon. Il ne teste pas si un obstacle cache le soleil. Les sprites de l’atelier L_Directions et l’ombre au sol gardent leurs matériaux.

Après reconstruction de la forêt, lancer le commandlet Python Unreal avec [ScoutRim.py](../Tools/ScoutRim.py) et `-ApplyScoutRim`. Sans cette option, le script vérifie la carte sans écrire. Il attend une planche de 384 × 288 pixels, les 16 animations et la teinte de la forêt. Le matériau vise uniquement cette planche. Réexaminer ses coordonnées en cas de regroupement dans un autre atlas.

## Taille apparente du Scout

Lancer `./Tools/MeasureScout.ps1` sous Windows pour lire les 48 poses du PNG local. Sur chacune, la première et la dernière ligne contiennent au moins un pixel d’alpha supérieur ou égal à 128. Aucune marge transparente sous la silhouette ne décale les appuis. Ce contrôle ne mesure pas le contact de chaque botte avec une pente.

Estimation de face au centre de l’image, caméra horizontale, largeur de 1 920 pixels, champ horizontal de 95°, échelle de 0,32 pixel source par cm. La hauteur projetée vaut la hauteur physique multipliée par la focale en pixels et divisée par la distance.

| Distance | Hauteur apparente | Pixels écran par pixel source |
| --- | ---: | ---: |
| 5 m | 264 px | 5,50 |
| 10 m | 132 px | 2,75 |
| 20 m | 66 px | 1,37 |
| 30 m | 44 px | 0,92 |
| 40 m | 33 px | 0,69 |

Vers 27,5 m, un pixel source couvre environ un pixel écran. Examiner en priorité la plume, les pieds et la séparation du décor entre 20 et 30 m. Le calcul ignore occultation, éclairage, filtrage et mouvement. Aucun seuil de visibilité du jeu n’est fixé par ces valeurs.

## Essais complémentaires

- Tour complet autour d’une créature immobile, puis rotation de la créature seule. Vérifier les huit vues, la transition 359°/0° et les frontières de secteur.
- Déplacement simultané, recul et pas latéraux. Contrôler que la direction du mouvement ne remplace pas l’orientation réelle et que la marche reste continue.
- Pente, caméra très proche ou en surplomb. Contrôler les pieds, la stabilité de la vue et les collisions.
- Plusieurs créatures visibles. Vérifier l’indépendance des animations et mesurer le coût des mises à jour.

Course, attaque, réaction aux dégâts et mort viendront selon les besoins validés.
