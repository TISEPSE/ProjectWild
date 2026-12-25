# Architecture technique

[Accueil](../README.md) · [Performances](PERFORMANCE.md)

## Rencontre dans Amberwood

WildGameMode place un WildGoblin au début de la partie sur L_Amberwood, à 13 m sur l’axe X. La simulation côté autorité vérifie la visibilité toutes les 0,12 s. Acquisition à 9 m, abandon au-delà de 15 m ou après perte de vue. Poursuite directe avec CharacterMovement, sans contournement des obstacles. La capsule laisse passer le joueur pour conserver la traversée.

À 1,20 m, le gobelin fixe sa direction et lève la massue pendant 0,6 s. Une seule vérification de portée (1,55 m), d’angle et de visibilité déclenche éventuellement ApplyDamage puis OnStrike. La frappe dure 0,18 s puis la récupération 0,85 s. La phase et la santé sont répliquées, le réseau reste à tester.

WildCharacter démarre à 100 PV. TakeDamage traite les dégâts positifs finis côté autorité et les limite aux PV restants. La massue retire provisoirement 20 PV. WildHUD affiche la jauge et le nombre de PV dans Amberwood. À zéro, le joueur reste mobile et ne subit plus de dégâts. Aucune commande supplémentaire. La mort et la réapparition restent à définir.

Tools/GoblinArt.py produit une planche originale avec Pillow, utilisé hors jeu pour dessiner les pixels. Tools/ImportGoblin.py importe le PNG dans Unreal et crée le matériau seulement à la première exécution. Le plan masqué utilise SelectView du composant directionnel et huit lignes de poses. L’ombre de contact vient du Scout. Les paramètres et le dessin restent provisoires.

Exécuter ProjectWild.Forest.Goblin seul dans une session de test sur L_Amberwood. Le test déplace le joueur automatiquement et interpose un obstacle temporaire. Ajouter -GoblinCapture pour enregistrer la préparation de la frappe.

## État observé

Les cibles Game et Editor utilisent le module Runtime `ProjectWild`, qui dépend de Core, CoreUObject, Engine, InputCore, EnhancedInput et Paper2D. Le point d’entrée reste dans `Source/ProjectWild/ProjectWild.cpp`.

Sur `L_Directions`, le [composant directionnel](DIRECTIONAL_SPRITES.md) met à jour le Flipbook après le calcul de la caméra. Le corps et sa capsule restent indépendants de la rotation du plan visuel. Le mouvement de démonstration est propre à l’acteur de test. Le mannequin sonde le sol au démarrage puis uniquement quand le marcheur se déplace. Le sprite reste vertical et l’ombre s’incline avec le terrain. En l’absence de surface suffisamment horizontale, l’ombre est masquée.

La carte de démarrage `L_Movement` mesure 60 × 40 m. Le mode `AWildGameMode` utilise le contrôleur standard d’Unreal et fait apparaître `AWildCharacter` au PlayerStart. La capsule gère les collisions. Le composant CharacterMovement gère accélération, freinage, sol et saut. La caméra suit la rotation du contrôleur.

Le journal confirme le chargement de Paper2D, Enhanced Input et PCG. Les classes d’entrée par défaut sont configurées dans `Config/DefaultInput.ini`. Le parcours `L_Movement` reste monolithique. Amberwood utilise des sous-niveaux Unreal. World Partition reste prévu pour l’extension du monde.

## Multijoueur prévu

Le premier essai réseau reste à définir avec Baptiste. Pour le préparer, distinguer les effets propres à chaque caméra des actions et des objets que les joueurs doivent voir dans le même état. Vérifier notamment le cas de deux joueurs éloignés qui chargent des secteurs différents. Prévoir un contrôle de cohérence entre les joueurs pour l’heure du monde et la réaction nocturne des créatures, notamment quand un joueur rejoint la partie. Le choix de l’hébergement reste ouvert. Les résultats actuels de traversée et de performance concernent un seul joueur local.

## Diagnostic des tests internes au démarrage

Avec les variables du README, exécuter la commande ci-dessous une fois avec `fr`, puis avec `en`. Le paramètre de langue vaut pour ce processus. L’éditeur de diagnostic se ferme une fois le démarrage terminé.

```powershell
$langue = 'fr'
& "$engine\Binaries\Win64\UnrealEditor-Cmd.exe" $project /Game/ProjectWild/Maps/L_Amberwood -nullrhi -unattended -nosound -nosplash -NoSaveConfig -NoAutoLoadPackages "-culture=$langue" '-LogCmds=LogAutomationTest VeryVerbose,LogAutomationController VeryVerbose,LogAutomationCommandLine VeryVerbose' -ExecCmds=QUIT_EDITOR '-TestExit=Startup complete.' "-abslog=$PWD\Saved\Logs\Boot-$langue.log"
```

Le 19 décembre 2026, le journal détaillé associe les messages génériques à trois tests internes exécutés avant le chargement de la carte.

| Test Unreal | Échecs de condition en français | En anglais |
| --- | ---: | ---: |
| `FUnifiedErrorTest_CreateErrorMessage` | 7 | 0 |
| `FUnifiedErrorTest_CreateErrorMessageWithContext` | 4 | 0 |
| `FStructuredLogFormatTest` | 9 | 0 |

Les mêmes 20 messages existent sur Entry en français. Sur Amberwood, les trois tests réussissent avec `-culture=en`. Les deux contrôles de carte sont propres, avec code de sortie 0. Le résultat varie donc avec la culture de la session sur ce poste. Ce test n’isole pas la chaîne traduite ni le paramètre de formatage en cause. Ne pas filtrer globalement les erreurs des tests. Aucune modification du moteur ou de la langue par défaut.

## Commandes Enhanced Input

`AWildCharacter` crée son contexte et ses six actions en mémoire. Le déplacement, le sprint, le saut et l’accroupissement sont communs aux deux périphériques. La souris fournit un déplacement relatif et le stick droit une vitesse angulaire intégrée sur le temps de l’image. Les sticks utilisent une zone morte radiale. Le déplacement est limité à une norme de 1 et projeté selon le lacet. Le contexte est retiré quand le joueur quitte le personnage.

En marche, la friction au sol vaut 9. Au relâchement, le freinage utilise une friction séparée de 4, un facteur de 1 et une décélération de 4 200 cm/s². Le stick droit applique à son vecteur normalisé si nécessaire un gain de 0,55 à 1 selon son amplitude après zone morte. Le paramètre `StickPrecision` règle cette courbe. La souris reste linéaire.

L’action `IA_Crouch` utilise le mécanisme natif de CharacterMovement. La capsule passe de 184 à 120 cm de hauteur. Le moteur vérifie l’espace libre avant de la rétablir. La vue change de hauteur avec une interpolation douce sur 0,20 s réglable par `CrouchTransitionSeconds`. Le test ajoute un plafond temporaire pendant la simulation, sans modifier la carte.

## Test automatisé

Depuis la racine du dépôt avec les variables du [README](../README.md), après compilation de ProjectWildEditor.

```powershell
& "$engine\Binaries\Win64\UnrealEditor-Cmd.exe" $project -game -nullrhi -unattended -nosound -UseFixedTimeStep -fps=60 '-ExecCmds=Automation RunTests ProjectWild.Player.Movement' '-TestExit=Automation Test Queue Empty'
```

Vérifier la ligne `Test Completed. Result={Success}` pour `ProjectWild.Player.Movement`. Le test injecte des événements dans le contrôleur, déplace le joueur et le repositionne pour isoler la montée et la collision. Le pas fixe sert à reproduire le test et ne mesure pas les performances.

## Forêt de test

`L_Amberwood` utilise le même personnage que `L_Movement`. Le [générateur](../Tools/BuildAmberwood.py) crée le relief, les éléments du décor et le matériau avec Python et Geometry Script fournis par Unreal. Le jeu charge les ressources enregistrées dans `Art/Environment/Amberwood`. Il ne lance aucun script Python. Le personnage de démonstration réutilise les ressources Scout du projet. Les limites invisibles utilisent le cube du moteur.

Le générateur est destiné à une copie de travail où la carte et son dossier de ressources sont absents. Utiliser le commandlet Unreal `-run=pythonscript` avec `-script=<chemin absolu vers BuildAmberwood.py>`. Il refuse de remplacer la scène existante. Les coordonnées du script sont en mètres avant conversion en centimètres.

Les quatre chênes séparent le bois et le feuillage en deux sections. Seul le bois participe aux collisions. Les petites plantes utilisent le profil `NoCollision`. Le test `ProjectWild.Forest.Traverse` balaie le bois et la couronne avec la capsule du personnage pour chaque variante et pour le chêne de gauche. Il vérifie le profil des petites plantes puis suit le chemin jusqu’à la clairière.

Le matériau opaque double face `M_OakCrown` utilise le modèle Two Sided Foliage. La couleur transmise reprend le motif des feuilles avec des coefficients RVB de 0,42, 0,32 et 0,15. Le calcul conserve le fondu entre niveaux de détail et réutilise la couleur de base sans ajouter de texture. Le bois et les plantes basses gardent leurs matériaux.

Dans le commandlet Python Unreal, `Tools/FinishAmberwood.py -CanopyOnly` régénère uniquement ce matériau à partir de la texture existante. Utiliser `-CheckCanopy` pour contrôler après rechargement le modèle, l’opacité, le rendu double face, le fondu et l’affectation aux quatre chênes. Ce contrôle inclut celui des niveaux de détail et des collisions.

La [commande de mesure](PERFORMANCE.md) utilise W simulé. Pour le test visuel à la manette, remplacer `-ProfileForest` par `-ForestPad -CaptureForest -UseFixedTimeStep -fps=45`. Le stick gauche est simulé. La caméra suit le chemin automatiquement dans les deux cas. Les captures sont dans `Saved/Screenshots/WindowsEditor`.

## Lumière et effets d’Amberwood

Après la création du niveau, [AmberwoodLight.py](../Tools/AmberwoodLight.py) applique les réglages locaux, crée les ressources sous `Art/Environment/Amberwood/Atmosphere` et réutilise les acteurs identifiés par leurs libellés. Les matériaux sont générés avec les outils Unreal et des expressions HLSL écrites pour le projet. Aucun plugin supplémentaire ni traitement Python en jeu.

Pour contrôler la carte enregistrée sans la modifier, utiliser les variables du [README](../README.md) et lancer la commande suivante.

```powershell
$script = (Resolve-Path .\Tools\AmberwoodLight.py).Path
& "$engine\Binaries\Win64\UnrealEditor-Cmd.exe" $project -run=pythonscript "-script=$script" -nullrhi -unattended -NoSaveConfig -CheckAmberwood
```

Le marqueur `PW_CHECK` confirme le nombre d’acteurs, les limites de distance des éclairages locaux, la présence du filtre de lumière et l’absence de collisions et d’ombres du pollen. Sans `-CheckAmberwood`, la commande reconstruit les graphes des quatre matériaux générés et sauvegarde la carte. Vérifier les modifications locales et fermer la carte avant de régénérer.

- `M_Sunbreak` filtre sept projecteurs orientés comme le soleil. Les projecteurs et les quatre lumières de lanternes s’atténuent à distance et ne calculent pas d’ombres supplémentaires.
- `M_AmberGlass` utilise la couleur des sommets et la hauteur pour isoler les vitres des lanternes et du moulin.
- `M_MeadowBreeze` déplace les sommets en fonction de leur hauteur au-dessus du pied de la plante. Le mouvement reste visuel.
- `M_SunlitPollen` anime sept exemplaires du même maillage de 25 particules. Chaque grain fait face à la caméra et s’efface entre 2,85 et 1,20 m à l’approche et entre 10 et 17,50 m à distance.

## Chargement progressif du sous-bois

Le niveau persistant `L_Amberwood` conserve le sol, les collisions, les chênes, les pierres, les bâtiments et les repères visuels. Les 889 touffes d’herbe sont réparties en 24 groupes de maillages instanciés dans les sous-niveaux `Maps/Amberwood/L_Undergrowth_0` à `7`. Le sous-niveau `8` est vide. Les fougères et les noisetiers ont été retirés à la demande de Baptiste, avec leurs maillages, leurs matériaux et leur génération. Chaque `AWildFoliageBatch` porte un `UInstancedStaticMeshComponent` sans collision ni mise à jour individuelle.

Le chemin suit principalement l’axe X. Chaque secteur de 10 m possède un volume de chargement couvrant la largeur jouable et dépassant de 39,5 m de chaque côté. Les six secteurs proches du départ sont demandés dès le chargement initial. La position de la caméra commande le chargement. La marge symétrique conserve les alentours lors des demi-tours et libère les secteurs éloignés à mesure que le joueur avance. Les ressources partagées peuvent rester en mémoire.

Avant application du profil de distance, la transition des herbes couvre 20 à 35,5 m. Le matériau réduit chaque herbe autour de son pied avec un décalage stable par instance. La marge de chargement laisse 4 m avant la portée maximale nominale des herbes (39,5 − 35,5 m). Les chênes restent dans le niveau principal. Leurs deux matériaux utilisent le fondu tramé d’Unreal entre trois niveaux de détail. Seul le bois des chênes bloque le joueur.

Les 164 rochers ont une portée nominale de 62 m. Dans `DefaultEngine.ini`, les tests d’occlusion des objets réexaminés après une absence utilisent une marge de 48 pixels pendant quatre images. Le seuil moteur de cinq images sans test reste inchangé. Le réglage est commun aux cartes. Il favorise la visibilité en rotation et peut augmenter la charge graphique. Les volumes de chargement restent indépendants de l’orientation.

Sur la forêt convertie et finalisée, lancer le commandlet Python décrit plus haut avec `Tools/StreamAmberwood.py` et `-VisibilityOnly` pour actualiser les volumes, les neuf sous-niveaux et les trois matériaux. Vérifier les neuf lignes `PW_VISIBILITY` et `PW_DETAILS Ready`. Les placements existants, dont la bordure du moulin, sont conservés. Relancer avec `-CheckVisibility` à la place de `-VisibilityOnly` pour contrôler les données enregistrées. Résultat attendu depuis le retrait des noisetiers, `PW_VERIFIED 889`. Le sous-niveau 8 vide est accepté.

Pour reconstruire depuis une carte vierge, exécuter dans l’ordre `BuildAmberwood.py`, `AmberwoodLight.py` puis [StreamAmberwood.py](../Tools/StreamAmberwood.py) avec le même commandlet Python. La dernière étape remplace les acteurs de végétation après vérification du nombre d’instances. Elle refuse une carte déjà convertie. Sur la carte convertie, `-DetailsOnly` régénère uniquement le matériau de l’herbe et les niveaux de détail des chênes.

Les chênes utilisent la réduction native d’Unreal. Le ciel de cette scène est fixe et la Sky Light ne le recapture plus en continu.

Le test `ProjectWild.Forest.Traverse` vérifie les neuf sous-niveaux déclarés. À chaque passage, il exige que les secteurs 0 à 5 au départ et 2 à 8 au moulin soient chargés et visibles. Ces plages découlent du tracé et de la marge de 39,5 m. Le secteur 8 reste contrôlé même sans végétation. Un échec indique le nom du secteur et le point de contrôle. Recalculer les plages si le découpage ou le parcours change.

Lancer séparément `Automation RunTests ProjectWild.Forest.Boundaries` sur `L_Amberwood` en mode jeu. Une caméra temporaire parcourt les six limites longitudinales à 8,5, 18,5, 28,5, 37,5, 47,5 et 57,5 m dans les deux sens. À 10 cm de chaque côté, le test attend au maximum cinq secondes que les secteurs chargés et visibles correspondent à la position. Sur la limite exacte, les deux états du secteur tangent sont acceptés. Après 0,35 s de stabilité, la caméra pivote de 180° et le masque des secteurs doit rester identique pendant 0,35 s. Les 36 rotations contrôlent les sous-niveaux. Examiner séparément le fondu individuel et la latence en sprint.

Ajouter `-ForestReturn` pour vérifier que les mêmes secteurs reviennent au départ. Utiliser le mode jeu séparé pour le test de chargement. L’éditeur peut conserver les sous-niveaux pour l’édition.

### Parcours répétés et inspection visuelle

Pendant la seconde qui suit la fin du trajet, le test maintient le stick simulé au neutre. Il mesure le déplacement horizontal entre le relâchement et le contrôle final des secteurs. Le seuil d’un mètre sert à détecter une entrée qui reste active. Il ne définit aucune règle de freinage dans le jeu.

Le test `ProjectWild.Forest.Traverse` accepte `-ForestLoops=N` pour parcourir le trajet plusieurs fois dans la même session. À partir de deux boucles, le retour est automatique. Pour un seul aller-retour, conserver `-ForestReturn`. Le test compare les sous-niveaux au départ, à chaque arrivée au moulin et à chaque retour. La caméra suit le chemin pendant toute la mesure.

Avec `-ProfileForest`, le CSV signale chaque arrivée au moulin (`ForestMillN`), les retours intermédiaires (`ForestReturnN`) et les bornes du nettoyage mémoire (`ForestGCStart`, `ForestGCEnd`). Le dernier retour termine la capture. Les abonnements aux notifications de nettoyage sont limités à la durée du test. Voir le [protocole de mesure](PERFORMANCE.md).

Pour vérifier la charge du décor en plus du chronométrage, lancer `py -3 -B Tools/AnalyzeForest.py <csv> --forest-log <journal>` sur un aller-retour ou une série de boucles. Le contrôle exige un seul CSV correspondant au journal, un test réussi, aucun échec de chargement des sous-niveaux et une alternance de six secteurs à l’entrée et sept au moulin sur neuf. Les nombres de lots et de plantes doivent rester identiques entre passages au même endroit. Le bloc `forest` donne pour chaque lieu les secteurs chargés, le total des secteurs, les lots visibles et les plantes. Comparer aussi ces valeurs entre variantes. Réviser ces attentes si la répartition des secteurs change.

Pour observer deux collectes, utiliser `-ForestLoops=5` à vitesse réelle. Dans la sortie de `Tools/AnalyzeForest.py`, `collections.intervals` donne le début de chaque collecte, l’écart entre deux débuts et le temps écoulé entre les marqueurs. Pour une collecte répartie sur plusieurs images, ce temps inclut aussi le travail effectué entre les étapes. Les maxima par image et sur le fil de jeu sont mesurés entre les marqueurs avec deux images de marge de chaque côté. Les marqueurs incomplets sont comptés dans `unmatched_markers`.

Pour examiner les racines et l’arche dans les deux sens, utiliser la commande suivante avec les variables du [guide](../README.md). Ajouter `-ForestPad` pour simuler la manette. Ce test se déroule à pas fixe, sans mesure de performances. Les options de capture et d’inspection sont incompatibles avec `-ProfileForest`.

```powershell
& "$engine\Binaries\Win64\UnrealEditor-Cmd.exe" $project /Game/ProjectWild/Maps/L_Amberwood -game -windowed -ResX=1280 -ResY=720 -UseFixedTimeStep -fps=45 -InspectTrail -NoScreenMessages -unattended -nosound -NoSaveConfig '-ExecCmds=Automation RunTests ProjectWild.Forest.Traverse' '-TestExit=Automation Test Queue Empty'
```

Le trajet d’inspection quitte légèrement le centre du chemin pour s’approcher du chêne de gauche. Il compare deux postures au même endroit, longe les racines accroupi et franchit l’arche au sprint dans les deux sens. Les six captures dans `Saved/Screenshots/WindowsEditor` complètent la vérification des postures et de la vitesse.

### Lisibilité dans Amberwood

Depuis le 25 décembre, la réduction des touffes dans `M_MeadowBreeze` reste comprise entre 20 et 35,5 m. Selon la graine de chaque instance, le fondu actif occupe 14,73 à 14,80 m au lieu de 12,79 à 13,41 m. L’amplitude du vent varie avec le carré de la taille restante. La brise proche reste identique. Aucune modification du nombre d’instances, des distances ou des volumes.

Le Scout d’Amberwood utilise la teinte linéaire (0,37, 0,325, 0,265) définie dans `BuildAmberwood.py`. Ses dessins et les acteurs de l’atelier sont inchangés. Pour réappliquer ces deux ajustements sur la carte convertie, utiliser le commandlet Python avec `Tools/StreamAmberwood.py -TrailReadability` (option séparée de la valeur de `-script`). Il vérifie la présence d’un seul Scout et sa teinte initiale ou actuelle avant d’écrire. Relancer avec `-CheckTrailReadability` seul pour contrôler la teinte et les paramètres de visibilité enregistrés. Vérifier le matériau en jeu avec les captures ci-dessous.

### Captures pendant les rotations et le sprint

Dans deux processus séparés sur Amberwood en 1920 × 1080 avec `-UseFixedTimeStep -fps=45 -DisablePython`, sans profilage, les captures sont enregistrées dans `Saved/Screenshots/WindowsEditor`.

- `ProjectWild.Forest.Boundaries` avec `-CaptureTurns` place la caméra de test à 1,65 m au-dessus du profil théorique du chemin. Aux six limites exactes dans les deux sens, les mises à jour 1, 4, 10 et 15 après la rotation déclenchent une capture. La première capture peut manquer la première image rendue.
- `ProjectWild.Forest.Traverse` avec `-InspectTrail -CaptureSprint` échantillonne chaque mise à jour entre 17,5 et 19,5 m dans les deux sens et contrôle une vitesse supérieure à 6 m/s. La vue de l’arche à 19 m est partagée avec cette série. Ajouter `-ForestPad` pour la manette simulée. Le stick est explicitement remis au neutre pendant les deux poses près du chêne. Les lignes `Oak stop`, `Oak pass` et `Sprint sample` permettent de vérifier les positions.

### Visibilité du Scout sur le sentier

Lancer `ProjectWild.Forest.ScoutSight` sur Amberwood en mode jeu séparé à 1920 × 1080, `-UseFixedTimeStep -fps=45`, sans profilage ni autre capture. La caméra temporaire reprend le profil du sentier à 1,65 m et vise le centre du sprite avec un champ horizontal de 95°. Elle se place à 10 et 15 m puis tous les mètres de 20 à 30 m. Le journal indique l’abscisse et le premier obstacle rencontré par le rayon central sur le canal Visibility. À chaque distance, deux captures montrent le Scout puis le décor seul après masquage temporaire du sprite. Le test rétablit ensuite le sprite et la caméra.

Exécuter `./Tools/MeasureScoutSight.ps1 -Log <journal.log>` avec le journal de ce processus et ses 26 PNG locaux. Le carré centré couvre la hauteur théorique du sprite, arrondie au nombre pair supérieur. Chaque pixel modifié d’au moins 40 niveaux sur un canal RVB compte une fois. Le carré témoin est décalé à droite avec un intervalle de quatre pixels. Le vent et les particules peuvent modifier les deux zones. Le résultat signale les endroits à examiner. Il ne valide ni le confort de lecture ni la visibilité complète du personnage.

## Compteur et rugosité

`AWildGameMode` utilise `AWildHUD` sur les cartes du prototype. Le compteur en haut à gauche divise le nombre d’intervalles entre dessins du HUD par le temps réel écoulé, avec mise à jour toutes les 0,25 s environ. Les interruptions de plus de deux secondes réinitialisent la mesure. L’affichage donne une moyenne courte. Les CSV restent nécessaires pour détecter les images isolées au-delà de 8,33 ms.

Le commandlet Unreal avec `Tools/FinishAmberwood.py` et l’option séparée `-RoughnessOnly` régénère uniquement `M_Lichen` et `M_OakBark`. Les motifs procéduraux de `T_Woodland` alimentent la couleur RVB et la rugosité via le quatrième canal du même calcul. La pierre varie de 0,69 à 0,86, l’écorce de 0,78 à 0,94, la mousse tend vers 0,96. Le filtrage existant ramène ces valeurs à 0,93 quand la grille devient trop fine. Aucun nouvel échantillonnage de texture ajouté au code du matériau.

### Comparer deux parcours en temps réel

Lancer `py -3 -B Tools/CompareForestRuns.py <reference.csv> <essai.csv>` sur deux captures complètes de `-ProfileForest -ForestReturn`. Le résultat contient les statistiques de chaque série puis les écarts GPU de l’essai par rapport à la référence. Un signe positif correspond à un temps supplémentaire.

Le script apparie les passages par numéro de boucle, sens et mètre longitudinal, de X = 1 m inclus à 55 m exclu. Il compare le temps GPU médian des images de chaque portion, puis donne le même poids à chaque portion. Les extrémités, changements de sens et démarrages restent dans les statistiques globales. La comparaison refuse les différences de matériel, de pilote, de résolution, de mode d’entrée ou de nombre de boucles détectées dans les CSV. Vérifier séparément les paramètres de rendu, le contenu chargé et la réussite du test dans le journal Unreal. Le CSV ne permet pas de confirmer à lui seul la version des matériaux.

## Son de la traversée

La carte principale d’Amberwood contient un seul `AAmberwoodAudio`. Ses treize Sound Waves sont des références de la carte. La boucle stéréo démarre progressivement sur 1,5 s. Le vent et les oiseaux font partie du même enregistrement. Les douze pas mono sont répartis en deux banques, sans répétition immédiate dans une banque. La hauteur varie de ±4 %. Le volume de base des pas vaut 0,12 accroupi, 0,25 en marche et 0,36 au sprint. L’ambiance vaut 0,26.

Le calcul suit la distance horizontale du personnage local au sol. Un pas correspond à 1,45 m accroupi, 2 m en marche et 2,30 m en sprint à pleine vitesse. Le premier appui arrive après 40 % de cette distance. Pas de son de pas en l’air ou à l’arrêt. Les sauts de position de plus de 1,25 m par image réinitialisent la cadence. Le chemin utilise la même courbe et la même largeur que `BuildAmberwood.py`. Le gravier représente la terre caillouteuse et l’herbe couvre le reste. Les rochers et le bois ne disposent pas de sons propres. Ce prototype local ne reproduit pas les pas des autres joueurs.

### Sources et licence

Joseph Sardin, BigSoundBank, licence CC0 indiquée sur les trois fiches consultées le 25 décembre 2026. Aucune musique. Les fichiers d’origine restent dans `Saved/FieldAudio`. Les ressources importées sont versionnées avec Git LFS.

- [Forest: On the Edge](https://bigsoundbank.com/forest-on-the-edge-s0905.html), `0905.wav`. Extrait de 6 à 48 s, raccord de 4 s à puissance constante, boucle de 38 s.
- [Footsteps on gravels #1](https://bigsoundbank.com/steps-on-gravels-s0510.html), `0510.wav`. Six extraits de 380 ms.
- [Steps in the short grass](https://bigsoundbank.com/steps-in-the-short-grass-s0854.html), `0854.wav`. Six extraits de 380 ms.

Pour reconstruire depuis les WAV 48 kHz PCM 16 bits, placer les trois originaux aux noms indiqués puis lancer `py -3 -B Tools/PrepareTrailAudio.py`. Le script vérifie les empreintes des fichiers, applique les fondus et ajuste les niveaux. Le commandlet Python Unreal avec `Tools/ImportTrailAudio.py` importe les clips manquants et place l’acteur sur la carte existante. Il ne remplace pas les clips déjà importés. Ajouter `-CheckAudio` pour vérifier sans écrire. Refaire cette étape après une reconstruction de la carte.

Exécuter séparément sur Amberwood les tests `ProjectWild.Audio.Stride` et `ProjectWild.Audio.GrassDetour`. Le second simule D depuis le départ. Pour entendre le résultat, omettre `-nosound` et `-nullrhi`. Avec `-LogCmds="LogAudioMixer Verbose"`, vérifier les voix ForestEdge, Gravel et Grass. Écouter en jeu la jonction de la boucle, le niveau du vent et les changements de sol.

## Finitions du sentier

Après la conversion du sous-bois, exécuter [FinishAmberwood.py](../Tools/FinishAmberwood.py) avec le même commandlet Python et `-nullrhi` pour éviter la compilation de graphes incomplets pendant leur construction. Contrôler les matériaux sauvegardés dans une session de jeu séparée. Sur la scène déjà finalisée, `-MaterialsOnly` régénère les matériaux sans reconstruire la géométrie des chênes et du sentier.

Le script réutilise la texture `Finish/T_Woodland` du dépôt. Pour la recréer, exécuter depuis la racine du projet la commande suivante avec Blender 5.3 installé, puis passer `-ReimportWoodland` au commandlet.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' --background --factory-startup --python-exit-code 1 --python .\Tools\AmberwoodSurface.py
```

[AmberwoodSurface.py](../Tools/AmberwoodSurface.py) génère `Saved/T_Woodland.tga` avec NumPy inclus dans Blender. Cette étape hors jeu regroupe les variations de pierre, de terre et d’écorce dans les canaux rouge, vert et bleu d’une texture de 1 024 × 1 024 pixels importée en masques linéaires. Les motifs et les maillages sont originaux. Aucune ressource externe à installer pour jouer.

Geometry Script reconstruit les chênes à partir de la même graine que la vallée. Les détails du sentier sont placés par interpolation sur les triangles du terrain et regroupés dans `SM_TrailDetails`, sans collision. Ce maillage reste chargé sur ce parcours court. Le découper par secteurs avant de réutiliser cette méthode sur un trajet étendu.

Lancer `FinishAmberwood.py` avec `-CheckTrees` dans une nouvelle session pour relire les maillages sauvegardés. La collision complexe utilise le niveau 0 à toutes les distances. La section du bois y est active et celle des feuilles inactive. Les niveaux 1 et 2 générés automatiquement ont les deux sections cochées après rechargement. Ils servent uniquement au rendu. Revoir ces options avant tout changement du niveau utilisé pour la collision.

Sur la forêt finalisée, `FinishAmberwood.py -WoodlandOnly` régénère uniquement les matériaux des troncs, des couronnes et des rochers. Ils partagent la grille de `ArchPass.py`, les motifs de `T_Woodland` et un filtrage qui atténue les détails plus petits qu’un pixel à l’écran. La grille de la couronne est plus large que celle de l’écorce.

## Rendu du sentier et du moulin dans Amberwood

[ArchPass.py](../Tools/ArchPass.py) s’exécute après les finitions sur la carte existante. Il réutilise la texture de masques `T_Woodland` et applique quatre matériaux du dossier `Finish/Arch` aux composants du niveau, sans réécrire les maillages. Le script retrouve les acteurs par leur libellé et conserve le matériau de l’arche si celui-ci est déjà appliqué.

- `M_ArchTrail` applique le motif de terre sur le sentier entier. Les cellules mesurent environ 8 × 7 cm. L’effet est complet à moins de 4 m de l’axe et s’estompe jusqu’à 9 m. La terre laisse place à la mousse derrière le moulin. Une teinte plus sombre à X = 71,3 m et Y = 1,82 m renforce le contact du chêne avec la pente. Revoir ce repère si l’arbre est déplacé.
- `M_ArchStone` utilise une projection par face dans le repère local, des cellules de 5 cm, les couleurs des sommets et une émission sur les ornements. Les deux matériaux utilisent les dérivées des coordonnées avant discrétisation pour choisir les niveaux de texture et atténuer la grille en vue rasante ou lointaine.
- `M_MillHouse` projette la texture autour de la tour. Les couleurs des sommets et la hauteur séparent les joints de pierre, l’enduit, la frise et les fenêtres. La lumière près des vitres vient du matériau. `M_TrailTimber` utilise le même grain pour les barrières et garde une légère variation de l’éclat des lanternes.
- `Arch_Shade` est centré à X = 19 m. Il couvre le sentier jusqu’à X = 38,3 m, avec un fondu sur les 14,6 m suivants. `Arch_Ember` garde sa portée de 3,65 m et son extinction à 17,5 m. Les quatre lanternes réutilisent leurs lumières locales sans ombres. Aucun changement de la configuration globale.

Avec les variables du README, la commande suivante vérifie la carte enregistrée. Enlever `-CheckArch` uniquement pour appliquer la variante et sauvegarder le niveau.

```powershell
$script = (Resolve-Path .\Tools\ArchPass.py).Path
& "$engine\Binaries\Win64\UnrealEditor-Cmd.exe" $project -run=pythonscript "-script=$script" -nullrhi -unattended -NoSaveConfig -culture=en -CheckArch
```

Pour reproduire les vues comparées, utiliser la commande de traversée 1080p avec `-ForestReturn -CaptureForest -UseFixedTimeStep -fps=45` sans `-ProfileForest`. Les captures à pas fixe servent uniquement à comparer le cadrage. Mesurer les temps par image séparément dans le paquet Windows.

## Version Windows Development

Depuis la racine du dépôt, définir `$engine` et `$project` comme dans le [guide](../README.md). Utiliser un nouveau dossier de sortie pour chaque version. Conserver le dossier Windows complet avec les données du jeu. L’option `-culture=en` vise le processus de cuisson pour éviter les échecs de tests internes en français. Elle ne modifie pas la langue par défaut du projet.

```powershell
$out = "$PWD\Saved\Packages\$(git rev-parse --short HEAD)"
if (Test-Path -LiteralPath $out) { throw "Archive existante $out" }
$maps = '/Game/ProjectWild/Maps/L_Movement+/Game/ProjectWild/Maps/L_Directions+/Game/ProjectWild/Maps/L_Amberwood'
& "$engine\Build\BatchFiles\RunUAT.bat" BuildCookRun "-project=$project" -noP4 -unattended -utf8output -platform=Win64 -clientconfig=Development -build -cook -stage -pak -iostore -archive "-archivedirectory=$out" "-map=$maps" '-UbtArgs=-MaxParallelActions=2' '-AdditionalCookerOptions=-culture=en'
if ($LASTEXITCODE -ne 0) { throw "Échec de la création du paquet" }
```

Le script [TestWindows.ps1](../Tools/TestWindows.ps1) lance le binaire Development depuis le paquet, sans éditeur. Les entrées sont simulées, la fenêtre est demandée masquée et le son désactivé. Lancer un seul essai à la fois. Ne pas ouvrir une seconde instance du même paquet pendant une mesure.

```powershell
$package = "$out\Windows"
.\Tools\TestWindows.ps1 -Package $package -Test Movement
.\Tools\TestWindows.ps1 -Package $package -Test Directions
.\Tools\TestWindows.ps1 -Package $package -Test Forest
.\Tools\TestWindows.ps1 -Package $package -Test Keyboard -Loops 6
.\Tools\TestWindows.ps1 -Package $package -Test Gamepad -Loops 6
```

`Movement` utilise la carte par défaut. `Directions` contrôle les huit orientations des sprites. `Forest` demande des captures pendant l’aller-retour. Les deux derniers essais mesurent le sentier sans capture d’écran et utilisent Python 3 avec le lanceur Windows `py` pour lire les CSV. Les journaux, captures et mesures restent dans `ProjectWild/Saved` sous le dossier Windows. Vérifier la réussite du test dans le journal même si le programme renvoie 0. Voir les [résultats](PERFORMANCE.md).

### Isoler les ralentissements du deuxième aller

[AnalyzeForest.py](../Tools/AnalyzeForest.py) conserve toutes les images dans `total`, référence pour les 120 FPS. Les champs `first_frame_ms` et `after_first_frame` isolent l’effet éventuel du démarrage du relevé. Le champ `arch_x_14_18m` regroupe les passages dans les deux sens lorsque la caméra est entre 14 m inclus et 18 m exclus sur l’axe X du monde. Cette fenêtre suppose que l’arche reste à X = 16 m. Une fenêtre vide donne `null`.

Le bloc `frame_budget` indique le pourcentage d’images au-delà de 1 000 / 120 ms et le nombre de séries consécutives hors budget. `longest_runs` décrit les cinq plus longues en nombre d’images. `worst_run` décrit la série contenant la pointe maximale, ou vaut `null` si le budget est respecté partout. Les indices commencent à zéro. `same_row_over` compte les dépassements simultanés par colonne du CSV. Pour tenir compte du décalage entre les fils, `nearby_peak_ms` inclut une ligne avant et après chaque série si disponible. Ces coïncidences ne démontrent pas un lien causal.

Le champ `second_outbound_32_35s_by_lap` compare les captures CSV comportant plusieurs boucles. La fenêtre de référence va de 32 s incluses à 35 s exclues sur la traversée. Pour chaque aller, le script recale cette fenêtre par rapport au dernier retour au départ. Il compare aussi le maximum de chaque aller au même endroit à ±1 m en X, dans le sens de la montée.

Pour le contrôle indépendant, relancer le binaire Windows avec les options du test clavier de [TestWindows.ps1](../Tools/TestWindows.ps1), deux boucles, sans `-ProfileForest`, avec `-trace=cpu,frame,bookmark,log`, `-tracefile=<chemin absolu vers la trace .utrace>` et `-abslog=<chemin absolu vers le journal .log>`. Ajouter `-ForestPad` pour le stick simulé. Répéter avec `-ProfileForest` pour comparer les deux mesures, puis avec le canal `gpu` ajouté aux quatre premiers sans CSV. Utiliser des noms distincts et lancer les essais successivement.

Pour analyser une trace existante, depuis la racine du dépôt, choisir un nom parmi `KeyPlain`, `KeyCSV`, `PadCSV`, `PadPlain`, `KeyGPU` et `PadGPU`. Adapter le dossier de traces au poste utilisé.

```powershell
$engine = "$env:USERPROFILE\Epic Games\UE_5.8\Engine"
$base = "$PWD\Saved\Profiling\TSK23\KeyPlain"
$export = "$base-summary-events.csv"
$cmd = "TimingInsights.ExportTimingEvents $export -columns=ThreadName,TimerName,StartTime,EndTime,Duration,Depth -timers=FEngineLoop_UpdateTimeAndHandleMaxTickRate,AutomationTest*Traverse,AddToWorld,RemoveFromWorld,UWorld::RemoveFromWorld,UWorld::AddToWorld,Sync_RenderingThread,SceneRender,WaitForVisibilityTasks,GPUBound_WaitingForGPUForOcclusionQueries_SeeGPUTrack,UpdateCoreCsvStats_BeginFrame,UpdateCoreCsvStats_EndFrame,RHIGetRenderQueryResult_GPU_Wait,RenderTranslucency,OcclusionCullPipe,D3D12_Present,FRealtimeGC_PerformReachabilityAnalysis"
& "$engine\Binaries\Win64\UnrealInsights.exe" "-OpenTraceFile=$base.utrace" -NoUI -AutoQuit -unattended "-ExecOnAnalysisCompleteCmd=$cmd" | Out-Null
py -3 -B .\Tools\AnalyzeForestTrace.py $export "$base.log"
```

[AnalyzeForestTrace.py](../Tools/AnalyzeForestTrace.py) prend pour origine le premier appel de mise à jour du temps après le marqueur du test. Il calcule les intervalles entre deux appels successifs et coupe à la durée du trajet arrondie au centième dans le journal. Ce sont des intervalles du moteur, distincts des présentations à l’écran. La dernière image peut varier selon l’arrondi. Le script compte les fins d’images lentes entre 16,67 ms avant le début et 16,67 ms après la fin des ajouts et retraits de niveaux. Les durées sur des fils différents se chevauchent. Ne pas les additionner.

Le champ `slowest_frames[].overlap_ms` indique, pour chacun des cinq intervalles moteur les plus longs, la plus longue intersection avec chaque minuterie exportée, à partir de 0,1 ms. Les marqueurs du test sont exclus. Les opérations imbriquées ou parallèles se recouvrent. Pour examiner les collectes dans les traces locales de `Saved/Profiling/TSK37` (Key ou Pad), ajouter `,*CollectGarbage*,*Reachability*,*World_Tick*,*WaitForTasks*` à la liste de minuteries de la commande précédente. Lancer le trajet Amberwood dans UnrealEditor avec `-game -DisablePython -ForestReturn -ForestLoops=2 -trace=cpu,frame,bookmark,log`, le son actif, sans capture CSV ni pas fixe.

## Organisation progressive

Garder un seul module tant qu’une séparation n’est pas justifiée. Le C++ porte les calculs, les composants réutilisables et les règles de jeu. Les Blueprints assemblent les acteurs, les ressources et les effets. Exposer les paramètres utiles dans l’éditeur.

Créer les dossiers selon les besoins. Sous `Source/ProjectWild/`, commencer par les domaines utiles au prototype comme Player, Creatures et Components. Sous `Content/ProjectWild/`, prévoir Maps, Input, Blueprints, Art, Audio et Data. Ajouter les dépendances C++ des plugins à leur première utilisation effective.

Pour une créature, séparer mouvement et collisions, sélection de la vue et lecture de l’animation. Un Data Asset pourra regrouper les variantes. Si le combat est validé, préférer une interface de dégâts indépendante de la classe et du sprite. Tester une navigation simple avant d’envisager Behavior Trees et Blackboard.

## Noms anglais

| Ressources | Préfixes respectifs |
| --- | --- |
| Blueprint, composant Blueprint, widget | `BP_`, `BPC_`, `WBP_` |
| Texture, matériau, instance, maillage statique | `T_`, `M_`, `MI_`, `SM_` |
| Sprite, Flipbook, Data Asset | `SPR_`, `FB_`, `DA_` |
| Input Action, Input Mapping Context | `IA_`, `IMC_` |
| Behavior Tree, Blackboard, niveau | `BT_`, `BB_`, `L_` |

Exemples proposés pour le prototype — `IA_Move`, `IMC_Player`, `FB_Goblin_Walk_Back` et `L_PrototypeForest`.

## Pierre de l’arche

`Tools/ArchRelief.py` dérive de `Saved/T_Woodland.tga` une texture linéaire 64 × 64. Les canaux rouge et vert codent les pentes et le bleu les creux. Dans Unreal, `Tools/ArchPass.py` avec `-StoneRelief` reconstruit uniquement `M_ArchStone`. La projection suit les faces géométriques. Le relief fin s’atténue avec la distance et le masque de pierre épargne les ornements. L’occlusion globale reste inchangée. Utiliser `-CheckArch` pour contrôler la scène sans la reconstruire.

La migration Unreal `Tools/ArchStoneOnly.py` avec `-RemoveArchLeaves` est déjà appliquée. Utiliser `-CheckArchLeaves` pour vérifier le maillage. Geometry Script distingue les feuilles des pierres par position et couleur. La migration compare les coordonnées des 780 triangles conservés avant sauvegarde. Dans `BuildAmberwood.py`, `advance_arch_seed` consomme les anciens tirages du feuillage pour préserver les placements suivants.

## Ombres du profil Moyen

Dans `Config/DefaultScalability.ini`, la section `[ShadowQuality@1]` applique `r.ShadowQuality=4` à toutes les cartes du profil Moyen. Avec le filtre standard, Unreal 5.8.4 utilise un noyau PCF 5 × 5 au lieu de 3 × 3. La largeur du filtre est fixe. Les autres profils gardent leurs propres valeurs. Pour reproduire le témoin en session, utiliser `r.ShadowQuality 3`. Pour l’essai PCSS, ajouter `r.Shadow.FilterMethod 1` au témoin. Redémarrer sans surcharge entre mesures.

## Reflets du profil Moyen

La section `[ReflectionQuality@1]` de ce fichier fixe `r.SSR.Quality=0` sur toutes les cartes utilisant ce niveau de reflets. Le Fresnel de M_Lichen, la résolution interne et les niveaux supérieurs restent inchangés. Pour reproduire le témoin en session, utiliser `r.SSR.Quality 2`. Réexaminer ce compromis sur l’eau et sur les matériaux lisses ou mouillés.

## Contours des rochers

Dans `M_Lichen`, un Fresnel stylisé au carré privilégie les surfaces vues de biais. Le calcul associe la direction du regard, la normale et la direction du soleil atmosphérique. Le masque de mousse et le fondu du motif réduisent la réponse. Sur la pierre nue, la teinte se réchauffe et la rugosité baisse de 0,20 au maximum. Le matériau reste opaque sans émission. Les ombres sont gérées par l’éclairage normal du moteur. Le masque géométrique ne mesure pas l’occlusion du soleil par les arbres.

Dans le commandlet Python Unreal, `Tools/FinishAmberwood.py` avec `-RockOnly` régénère le matériau du rocher à partir de la texture existante. Avec `-CheckRock`, le script vérifie son affectation à `SM_MossStone`, le mode opaque, les sorties de couleur et de rugosité et l’absence de connexion émissive.
