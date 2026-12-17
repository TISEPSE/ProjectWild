# ProjectWild

ProjectWild est un FPS fantastique en monde ouvert pour PC. Le premier objectif est un petit prototype fluide associant des décors 3D stylisés à des personnages et créatures en pixel art.

Le prototype vise **120 FPS minimum en 1080p** sur le PC cible. Les performances restent à mesurer.

## Documentation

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

La carte de démarrage est `/Engine/Maps/Entry`. Elle sert à vérifier l’ouverture de l’éditeur. Le journal se trouve dans `Saved/Logs/ProjectWild.log`.

## Versionnement

Le dépôt local utilise la branche `main`. Sur une nouvelle copie, exécuter `git lfs install --local` puis `git lfs pull` si des ressources LFS sont disponibles sur le dépôt distant.

Git LFS gère les fichiers `.uasset`, `.umap`, `.ubulk` et `.uexp`. Avant chaque commit, vérifier les changements dans `Config`, notamment si Unreal a régénéré un jeton Android dans `DefaultEngine.ini`.
