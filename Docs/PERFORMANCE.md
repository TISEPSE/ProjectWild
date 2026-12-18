# Performances

[Accueil](../README.md) · [Décisions](DECISIONS.md)

## Cible validée

**120 FPS minimum en 1080p** (1920 × 1080), soit environ 8,33 ms par image sur Ryzen 5 3600, GTX 1660 SUPER 6 Go et 16 Go de RAM.

## Premier relevé du 17 décembre 2026

Carte `L_Movement`, profil initial, mode jeu d’UnrealEditor-Cmd en Development, fenêtre de 1920 × 1080, échelle de rendu 100 %, VSync désactivée. Le test automatisé a déclenché le profileur CSV pendant ses actions après le chargement, sans pas fixe. Le parcours comprend deux repositionnements du personnage.

| Mesure | Valeur |
| --- | --- |
| Durée et nombre d’images | 6,03 s et 1 409 images |
| Moyenne | 4,28 ms par image, soit 233,7 FPS |
| 99e centile du temps par image | 5,53 ms |
| Temps maximal | 10,37 ms sur la première image |
| Images au-delà de 8,33 ms | 1 sur 1 409 |
| Temps moyens du fil de jeu, du fil de rendu et du GPU | 2,16 ms, 4,26 ms et 4,04 ms |

Le minimum demandé reste à démontrer. L’échantillon est court et la scène utilise des formes simples sans créature. Il faudra répéter le trajet plus longtemps, puis sur une version Windows autonome et avec du contenu représentatif.

Source locale ignorée par Git — `Saved/Profiling/CSV/Profile(20261217_212119).csv`. Pour reproduire le relevé après compilation, utiliser les variables du [README](../README.md).

```powershell
& "$engine\Binaries\Win64\UnrealEditor-Cmd.exe" $project -game -windowed -ResX=1920 -ResY=1080 -NoVSync -ProfileCourse -unattended -nosound '-ExecCmds=r.ScreenPercentage,Automation RunTests ProjectWild.Player.Movement' '-TestExit=Automation Test Queue Empty'
```

## Traversée de L_Amberwood du 18 décembre 2026

Sur le PC cible, UnrealEditor-Cmd en mode jeu Development, fenêtre de 1920 × 1080, échelle de rendu 100 %, VSync désactivée. Le test maintient W et oriente la caméra le long du sentier après le chargement, sans téléportation, capture d’écran ni pas fixe.

| Mesure | Valeur |
| --- | --- |
| Durée et nombre d’images | 13,32 s et 2 525 images |
| Moyenne | 5,27 ms par image, soit 189,6 FPS |
| 99e centile du temps par image | 7,00 ms |
| Temps maximal | 11,39 ms sur la première image |
| Images au-delà du budget de 120 FPS | 1 sur 2 525 |
| Temps moyens du fil de jeu, du fil de rendu et du GPU | 2,18 ms, 5,26 ms et 5,04 ms |

Le minimum de 120 FPS n’est pas tenu sur la première image du relevé. La moyenne couvre un seul passage court. Les deux parcours ont des géométries et des actions différentes. Les essais longs et la version autonome restent à mesurer.

Source locale ignorée par Git — `Saved/Profiling/CSV/Profile(20261218_114234).csv`. Pour reproduire le relevé avec les variables du [README](../README.md), fermer l’éditeur après sauvegarde puis lancer la commande suivante.

```powershell
& "$engine\Binaries\Win64\UnrealEditor-Cmd.exe" $project /Game/ProjectWild/Maps/L_Amberwood -game -windowed -ResX=1920 -ResY=1080 -NoVSync -ProfileForest -NoScreenMessages -unattended -nosound -NoSaveConfig '-ExecCmds=r.ScreenPercentage,Automation RunTests ProjectWild.Forest.Traverse' '-TestExit=Automation Test Queue Empty'
```

## Amberwood après éclairage et effets du 18 décembre 2026

Même PC et même trajet que le relevé précédent, en mode jeu UnrealEditor-Cmd Development. Fenêtre de 1920 × 1080, échelle confirmée à 100 %, VSync désactivée, sans pas fixe ni captures. Reprendre la commande précédente et ajouter `-ForestPad` pour le second passage.

| Mesure | Clavier simulé | Stick gauche simulé |
| --- | --- | --- |
| Durée du relevé | 13,32 s | 13,32 s |
| Images | 2 281 | 2 292 |
| Moyenne | 171,3 FPS | 172,1 FPS |
| Temps moyen par image | 5,84 ms | 5,81 ms |
| 99e centile | 7,84 ms | 7,73 ms |
| Temps maximal | 11,59 ms | 10,99 ms |
| Images hors budget de 120 FPS | 3 | 4 |
| Temps GPU moyen | 5,58 ms | 5,56 ms |

Le relevé clavier passe de 5,27 à 5,84 ms par image. Cet écart inclut les variations entre passages. Sur les deux essais, 7 images sur 4 573 dépassent le budget, dont la première de chaque relevé. **Le minimum de 120 FPS reste à atteindre.** Les essais longs et la version Windows autonome restent à tester.

Sources locales dans `Saved/Profiling/CSV` — `Profile(20261218_115236).csv` et `Profile(20261218_115315).csv`.

## Sous-bois par secteurs et nouveaux buissons du 18 décembre 2026

Même PC cible, mode jeu d’UnrealEditor-Cmd Development en 1920 × 1080 à 100 %, VSync désactivée. Commande de traversée ci-dessus sans pas fixe, sans capture et sans `-CheckShrubs`. Les deux premières colonnes utilisent les mêmes entrées simulées que les mesures après éclairage. La troisième ajoute `-ForestReturn` au trajet clavier.

| Mesure | Clavier | Stick gauche | Aller-retour clavier |
| --- | --- | --- | --- |
| Durée du trajet | 13,32 s | 13,32 s | 26,67 s |
| Images | 2 360 | 2 329 | 4 597 |
| Moyenne | 177,2 FPS | 174,8 FPS | 172,4 FPS |
| Temps moyen par image | 5,64 ms | 5,72 ms | 5,80 ms |
| 99e centile | 7,05 ms | 6,80 ms | 7,36 ms |
| Maximum | 10,82 ms | 9,79 ms | 12,04 ms |
| Images au-delà du budget de 120 FPS | 1 | 4 | 5 |
| Temps GPU moyen | 5,39 ms | 5,47 ms | 5,54 ms |

Sur l’aller clavier, le compteur moyen `RHI/PrimitivesDrawn` passe d’environ 1 105 117 à 696 852 par image (−37 %). Le nombre moyen d’acteurs passe de 1 604 à 356. Les appels de rendu `RHI/DrawCalls` augmentent de 134 à 147 avec les variantes de détail. Les écarts de FPS entre essais courts sont modestes et dépendent aussi de la charge du PC. Le minimum de 120 FPS n’est pas encore tenu.

Le premier essai de chargement a produit des pointes de 27 à 47 ms lors du retrait des secteurs. Désactiver seulement le nettoyage forcé a laissé des collectes aux mêmes étapes. Les deux variables de projet `s.ForceGCAfterLevelStreamedOut` et `s.ContinuouslyIncrementalGCWhileLevelsPendingPurge` sont donc réglées à zéro. Le moteur conserve son nettoyage périodique. Les objets des secteurs quittés peuvent attendre le prochain cycle avant de libérer leur mémoire. Mesurer la mémoire et les pointes sur plusieurs minutes, puis en version autonome, avant de généraliser ce réglage à une grande carte.

Sources dans `Saved/Profiling/CSV` — `Profile(20261218_164313).csv`, `Profile(20261218_164352).csv` et `Profile(20261218_164447).csv`. Avant la refonte des buissons, un essai au stick a aussi présenté une pointe de 29,39 ms sans événement de collecte associé. Sa cause reste indéterminée.

## Finitions du sentier du 18 décembre 2026

Même trajet de 13,32 s avec caméra guidée en mode jeu d’UnrealEditor-Cmd Development. Résolution de 1 920 × 1 080 à 100 %, VSync désactivée. Les entrées sont simulées.

| Mesure | Clavier | Stick gauche | Second passage clavier |
| --- | --- | --- | --- |
| Images | 2 153 | 2 221 | 2 209 |
| Moyenne | 161,7 FPS | 166,7 FPS | 165,8 FPS |
| Temps moyen par image | 6,19 ms | 6,00 ms | 6,03 ms |
| Temps GPU moyen | 5,87 ms | 5,68 ms | 5,75 ms |
| 99e centile | 7,88 ms | 8,29 ms | 7,95 ms |
| Maximum | 41,18 ms | 21,97 ms | 11,07 ms |
| Images au-delà de 8,33 ms | 15 | 20 | 8 |

Le minimum de 120 FPS reste à atteindre. Les premiers passages clavier et stick sont plus lents que les essais précédents à 177,2 et 174,8 FPS. Le nombre moyen d’appels de rendu passe de 147 à 148. Ces trajets courts ne permettent pas d’attribuer les pointes aux matériaux. Refaire une série longue sur une version autonome.

Sources locales dans `Saved/Profiling/CSV` — `Profile(20261218_170620).csv`, `Profile(20261218_170701).csv` et `Profile(20261218_170751).csv`.

Les deux images de plus de 40 ms du premier passage clavier ne coïncident pas avec un chargement de secteur signalé dans le CSV. Le deuxième passage clavier ne reproduit pas ces pointes. La cause reste à identifier.

## État initial de l’éditeur avant configuration

Le journal de l’éditeur indique une qualité de niveau 3 pour les ombres, les reflets, l’éclairage global et l’anticrénelage. La résolution maximale des ombres est réglée sur 2048. Le brouillard volumétrique est autorisé et la qualité du flou de mouvement vaut 4. Les variables de qualité autorisent Lumen pour l’éclairage indirect et les reflets. Ces valeurs ne prouvent pas que chaque effet est rendu dans une scène.

## Profil initial du jeu

Sur une configuration utilisateur vierge, `DefaultGameUserSettings.ini` demande une échelle de rendu de 100 %. Ombres, éclairage indirect, reflets et post-traitement démarrent en Moyen. Distance de vue, textures, végétation, anticrénelage, effets, ombrage et paysage démarrent en Élevé. L’éditeur et les préférences utilisateur existantes peuvent différer.

Le niveau Moyen désactive les reflets et l’éclairage indirect Lumen, le flou de mouvement et le brouillard volumétrique. Un brouillard classique léger reste à régler dans la future scène. Le projet utilise FXAA par défaut, désactive le flou de mouvement par défaut et désactive le ray tracing matériel pour tous les paliers. Vérifier la netteté des sprites en mouvement.

Les niveaux Élevé et Épique conservent leurs réglages Unreal de qualité supérieure. Les ombres Épiques autorisent le brouillard volumétrique et une résolution maximale de 2048 contre 1024 en Moyen. La qualité des ombres ne change pas la méthode d’éclairage du projet. Aucun menu de sélection ni détection automatique du matériel à ce stade.

## Comparaisons à prévoir

Le document de référence préconise de démarrer sans ray tracing ni Lumen et de réserver Nanite aux cas où une comparaison démontre son intérêt. Tester des matériaux simples, des niveaux de détail adaptés, la végétation instanciée et une distance d’affichage réglable. Comparer les ombres et le brouillard en surveillant la lisibilité des sprites.

Pour les créatures, mesurer le coût de l’IA, de l’animation et des calculs directionnels avant de réduire leur fréquence à distance. Éviter les mises à jour inutiles, les chargements répétés et les allocations par image. Étudier les HLOD lors de l’extension du monde.

## Protocole proposé

1. Consigner le commit, le matériel, la carte, le mode de lancement, la résolution de sortie, l’échelle de rendu, la synchronisation verticale, la limite d’images et les réglages graphiques.
2. Après préchauffage, répéter le [parcours court](GAME_DESIGN.md) au clavier-souris et à la manette. Noter le périphérique, les saccades en rotation et les chargements. Conserver cette première mesure pour comparer ensuite le coût de la végétation et des créatures.
3. Utiliser `stat fps`, `stat unit` et `stat gpu`. Examiner les pointes avec Unreal Insights. Relever les temps CPU et GPU, la RAM et la mémoire vidéo.
4. Consigner la durée, le temps maximal par image et le nombre d’images au-delà du budget. Une moyenne de 120 FPS ne suffit pas à démontrer le minimum demandé.
5. Séparer les résultats dans l’éditeur et en version Windows autonome. Modifier un seul réglage à la fois et comparer aussi la qualité visuelle. Reporter les résultats dans le [journal](DEVELOPMENT_LOG.md).
