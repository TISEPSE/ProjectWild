# ProjectWild

ProjectWild est un FPS fantastique en monde ouvert pour PC. Le joueur doit survivre à une traversée de plusieurs heures pour rejoindre une destination très éloignée. Le jeu est prévu au clavier-souris et à la manette. En multijoueur, tous les joueurs auront le même objectif de survie et de traversée des biomes. Le monde alternera entre le jour et la nuit, avec des créatures plus agressives la nuit. Le prototype actuel se teste en local, avec un seul joueur.

Le premier prototype se limite à une petite zone pour évaluer la physique, le plaisir de se déplacer, le rendu et la fluidité avec les deux modes de contrôle.

Le prototype vise **120 FPS minimum en 1080p** sur le PC cible. Le premier relevé court ne suffit pas à valider ce minimum.

## Documentation

- Le tableau de bord **ProjectWild Hub** regroupe les jalons, les tâches, les questions et les documents. Commencer par la fiche `AIW-2` via le connecteur MCP `projectwild`. Vérifier le jalon actif et les décisions validées avant de choisir la prochaine étape.
- Développer et tester localement. Les chemins des fiches partent de la racine du dépôt. Les documents versionnés restent disponibles hors connexion. Après chaque étape, rapprocher le journal et les résultats des fiches du Hub.
- Pour reprendre le projet, lire les [consignes](AGENTS.md), les [décisions](Docs/DECISIONS.md), le [suivi du prototype](Docs/Roadmap.md) et le [journal de développement](Docs/DEVELOPMENT_LOG.md).
- Pour comprendre le jeu, consulter la [synthèse](Docs/Vision.md), la [conception du jeu](Docs/GAME_DESIGN.md) et la [direction artistique](Docs/ART_DIRECTION.md).
- Pour préparer une fonctionnalité, consulter l’[architecture](Docs/ARCHITECTURE.md), les [sprites directionnels](Docs/DIRECTIONAL_SPRITES.md) et les [performances](Docs/PERFORMANCE.md).

## Préparer le poste Windows

Installer Unreal Engine 5.8.4, les outils de compilation C++ pour Unreal sous Windows, un SDK Windows compatible, Git et Git LFS.

## Compiler et ouvrir le projet

Dans PowerShell, depuis le dossier contenant `ProjectWild.uproject`, exécuter les commandes suivantes. Adapter le chemin du moteur si nécessaire.

```powershell
$engine = "$env:USERPROFILE\Epic Games\UE_5.8\Engine"
$project = (Resolve-Path .\ProjectWild.uproject).Path
& "$engine\Build\BatchFiles\Build.bat" ProjectWildEditor Win64 Development "-Project=$project" -WaitMutex -MaxParallelActions=2
```

Après une compilation réussie, lancer l’éditeur.

```powershell
& "$engine\Binaries\Win64\UnrealEditor.exe" $project
```

## Essayer le parcours

La carte de démarrage est `/Game/ProjectWild/Maps/L_Movement`. Cliquer sur **Jouer** dans l’éditeur, puis dans la vue pour capturer la souris. Échap arrête la session dans l’éditeur. Le journal se trouve dans `Saved/Logs/ProjectWild.log`.

| Action | Clavier et souris | Manette |
| --- | --- | --- |
| Se déplacer | ZQSD ou WASD | Stick gauche |
| Regarder | Souris | Stick droit, axe vertical inversé |
| Sprinter | Maintenir Maj gauche | Cliquer le stick gauche pour activer ou couper, arrêt automatique quand le stick revient au centre |
| Sauter | Espace | Bouton inférieur de la face avant (A sur Xbox, croix sur PlayStation) |
| S’accroupir | Maintenir Ctrl gauche | Maintenir B sur Xbox ou Cercle sur PlayStation |

Relâcher la commande pour se relever. Sous un plafond bas, le personnage reste accroupi jusqu’à ce qu’il ait assez de place. La vitesse accroupie est limitée à 2,25 m/s, même si le sprint est maintenu.

Slalomer entre les plots orange, franchir le portique, puis monter la rampe et redescendre par les marches. À droite du départ, quatre obstacles de hauteur croissante permettent de comparer les franchissements. Les formes et les couleurs servent de repères de test.

Pour tester hors de l’interface de l’éditeur, lancer depuis la même console PowerShell après compilation.

```powershell
& "$engine\Binaries\Win64\UnrealEditor.exe" $project -game -windowed -ResX=1920 -ResY=1080
```

Le [test automatisé](Docs/ARCHITECTURE.md) utilise des entrées simulées. Les sensations sont à vérifier au clavier-souris et avec une manette physique reconnue par Unreal.

## Essayer les sprites

Ouvrir `Content/ProjectWild/Maps/L_Directions` dans le navigateur de contenu puis cliquer sur **Jouer**. Tourner autour du personnage central en suivant les huit repères. Le repère orange indique sa face. Observer aussi le second personnage qui traverse la scène derrière deux piliers. Son déplacement est une boucle de test. [Comparer la marche du Scout](Docs/Marche.html) au ralenti, notamment de trois quarts.

Le [test des sprites](Docs/DIRECTIONAL_SPRITES.md) reste séparé du parcours de déplacement, qui conserve son rôle de carte de démarrage.

## Essayer la forêt

Ouvrir la [galerie du sentier](Docs/Amberwood.html) depuis le dépôt local pour comparer les onze vues du parcours, dont une [capture Windows en 1080p](Docs/Amberwood/WindowsArche.png), et les mesures de fluidité. Les flèches du clavier changent de vue. Les images de la galerie sont suivies par Git LFS.

Ouvrir `Content/ProjectWild/Maps/L_Amberwood` puis cliquer sur **Jouer**. Au départ, longer les racines du grand chêne de gauche et vérifier le contact avec le bois. Revenir sur le sentier, passer sous l’arche et suivre la montée vers le moulin. Refaire le trajet à la manette. Les [mesures de fluidité](Docs/PERFORMANCE.md) et les [tests automatisés](Docs/ARCHITECTURE.md) sont documentés séparément.

Pour évaluer [la lumière et les effets](Docs/ART_DIRECTION.md), observer les herbes et le pollen au départ, puis marcher vers l’arche. Au retour, vérifier la transition de la clairière vers l’ombre des chênes.

Pour tester le [chargement progressif](Docs/ARCHITECTURE.md), ouvrir la carte principale `L_Amberwood`. Les neuf sous-niveaux du dossier `Maps/Amberwood` contiennent uniquement la végétation. Lancer le mode jeu séparé depuis la console préparée plus haut. La commande `stat levels` dans la console du jeu permet de suivre le changement de secteurs.

```powershell
& "$engine\Binaries\Win64\UnrealEditor.exe" $project /Game/ProjectWild/Maps/L_Amberwood -game -windowed -ResX=1920 -ResY=1080
```

## Jouer hors éditeur sous Windows

Les raccourcis locaux de `Saved\Packages\AmberWood03\Windows` ouvrent les cartes en 1080p. Choisir `Movement.lnk` pour le freinage et les passages bas, `Directions.lnk` pour les animations ou `Amberwood.lnk` pour le sentier. Pour ouvrir la forêt dans PowerShell depuis `C:\Dev\ProjectWild`, utiliser la commande suivante.

```powershell
& ".\Saved\Packages\AmberWood03\Windows\ProjectWild.exe" /Game/ProjectWild/Maps/L_Amberwood -windowed -ResX=1920 -ResY=1080
```

Sans argument, `ProjectWild.exe` ouvre le parcours de déplacement. Remplacer `L_Amberwood` par `L_Directions` pour voir les sprites. Conserver le dossier Windows complet. Cette version locale ne se met pas à jour avec Git. Voir [la création du paquet et les tests](Docs/ARCHITECTURE.md) pour reconstruire une version depuis les sources.

Le paquet `Fern02` garde les fougères visibles jusqu’à environ 50 m, inverse l’axe vertical du stick droit et rend le sprint à la manette activable d’un clic. Remplacer `AmberWood03` par `Fern02` dans la commande ci-dessus pour l’ouvrir. La DualSense n’est reconnue qu’à travers Steam Input. Le paquet `Fern01` empêche les fougères de grandir en approche. Le paquet `AmberWood03` étend la portée de la végétation et des rochers. [Comparer les textures pixelisées des chênes et des rochers](Docs/Bois.html) avec le témoin `AmberFade01`. Le témoin `b8fade3` affine le déplacement et corrige les appuis du Scout. Le témoin `217d400` reste disponible. [Comparer les noisetiers en 1080p](Docs/Arche.html) pour revoir la retouche précédente.

## Versionnement

Le dépôt local utilise la branche `main`. Sur une nouvelle copie, exécuter `git lfs install --local` puis `git lfs pull` si des ressources LFS sont disponibles sur le dépôt distant.

Git LFS gère les fichiers `.uasset`, `.umap`, `.ubulk` et `.uexp`. Avant chaque commit, vérifier les changements dans `Config`, notamment si Unreal a régénéré un jeton Android dans `DefaultEngine.ini`.
