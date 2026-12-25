# Performances

[Accueil](../README.md) · [Décisions](DECISIONS.md)

## Cible validée

**120 FPS minimum en 1080p** (1920 × 1080), soit environ 8,33 ms par image sur Ryzen 5 3600, GTX 1660 SUPER 6 Go et 16 Go de RAM.

## Contour du Scout du 25 décembre 2026

Deux allers-retours par variante sous UnrealEditor-Cmd -game en 1080p natif, FXAA, son et compteur actifs, stick simulé, sans capture.

| Profil CSV | FPS moyens | GPU moyen | P99 image | Maximum | Images au-delà de 8,33 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 211938 avant | 173,30 | 5,478 ms | 7,546 ms | 16,080 ms | 8 / 9 244 |
| 212158 avec reflet | 173,33 | 5,476 ms | 7,522 ms | 13,536 ms | 3 / 9 246 |

Sur 216 sections appariées, écart GPU moyen de +0,0006 ms, dont 117 sections plus lentes. Aucun coût distinct de la variabilité sur ce parcours avec un seul Scout. Les cinq contrôles des secteurs concordent. Les 120 FPS en continu restent à vérifier en version autonome.

## Collectes successives du 25 décembre 2026

Sur le commit 75c9f45, Amberwood en mode jeu dans UnrealEditor à 1080p natif, son et compteur actifs, sans Python ni VSync. Cinq allers-retours prévus par processus avec CSV et trace CPU. Les réglages de collecte restent locaux aux processus. La purge périodique garde son intervalle de 61,1 s. Les fenêtres de mesure incluent deux images de marge avant et après les marqueurs. Les pics globaux peuvent survenir hors de ces fenêtres.

Les séries retenues doivent présenter six secteurs chargés sur neuf à l’entrée et sept au moulin. Le témoin clavier compte 18 lots dans les deux cas, avec respectivement 688 et 709 plantes. Vérifier les onze points par série avec `--forest-log`.

| CSV clavier simulé | Variante | Résultat |
| --- | --- | --- |
| 171002 | Témoin | 178,52 FPS moyens sur 133,38 s, 4 images hors budget sur 23 811. Pics de 10,55 puis 9,10 ms près des collectes. Pic mémoire du processus de 2 149,4 Mo. |
| 171240 | Recherche incrémentale seule, limite 2 ms | Échec de Traverse. À partir du troisième passage au moulin, secteurs 7 et 8 absents, cinq secteurs chargés, 15 lots et 610 plantes. Mesure rejetée. |
| 171519 | Regroupement incrémental seul | Arrêt avant la première collecte. Caméra immobile à X = 12,30 m pendant les 16,13 dernières secondes. Comparaison impossible. |

Le premier essai modifié utilise `gc.AllowIncrementalReachability 1` et `gc.IncrementalReachabilityTimeLimit 0.002`, avec `gc.AllowIncrementalGather 0`. La seconde variante active uniquement `gc.AllowIncrementalGather 1`. Les fichiers restent dans `Saved/Profiling/TSK38` et `Saved/Profiling/CSV`.

Au stick simulé, les deux séries de 133,38 s respectent les onze contrôles de secteurs et de végétation du témoin clavier. Les deux collectes, vers 51 et 112 s, tiennent chacune dans une seule image selon les marqueurs CSV. Les durées Insights correspondent à ConditionalCollectGarbage sur le fil de jeu.

| CSV et variante | FPS moyens | Images hors budget | Pics près des collectes (ms) | Durées Insights (ms) | Maximum du trajet (ms) | Pic mémoire processus (Mo) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 211119 · Regroupement incrémental seul | 178,14 | 18 / 23 761 | 9,78 et 9,25 | 7,53 et 6,84 | 11,68 | 2 145,6 |
| 211357 · Témoin | 175,54 | 18 / 23 413 | 8,99 et 11,20 | 6,67 et 8,45 | 11,20 | 2 140,1 |

Deux dépassements autour des collectes dans chaque série au stick, aucun lors des demi-tours. Le premier pic augmente et le second baisse. Aucun gain reproductible sur le nettoyage. Conserver les réglages initiaux. Les 120 FPS minimum restent à atteindre. Les traces visent les durées CPU, sans diagnostic des allocations individuelles.

## Diagnostic CPU du 25 décembre 2026 après optimisation

Version 95c126e dans UnrealEditor -game sur Amberwood en 1080p natif, son et compteur actifs, SSR à 0. Deux allers-retours par commande simulée, sans CSV, Python, VSync ni cadence imposée. Traces CPU locales dans `Saved/Profiling/TSK37`. Les valeurs décrivent les intervalles moteur pendant le trajet. Elles ne mesurent pas la présentation à l’écran.

| Entrée | Durée | FPS moteur moyens | Hors budget | Maximum | Fin du pic | Collecte sur le fil de jeu | Dont analyse des objets accessibles |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Clavier | 53,35 s | 180,43 | 1 / 9 626 | 9,70 ms | 50,889 s | 7,21 ms | 5,05 ms |
| Stick | 53,34 s | 179,81 | 1 / 9 591 | 9,59 ms | 50,896 s | 7,33 ms | 4,86 ms |

Les deux pics recouvrent ConditionalCollectGarbage sur le fil de jeu. Aucun dépassement à ±16,67 ms des 20 opérations de secteur de chaque série. Les attentes d’occlusion recouvrent respectivement 2,82 et 2,54 ms des pics sur une autre tâche. Les douze attentes d’au moins 4 ms observées se situent dans des intervalles conformes. Les durées parallèles ne s’additionnent pas.

Entre 32 et 35 s, maxima de 6,66 et 6,35 ms. Le gel de 490 ms du CSV 163324 reste inexpliqué. Le suivi des allocations signale des erreurs de balises dans Insights. Aucune conclusion sur les allocations. Les deux tests Traverse ont réussi mais les 120 FPS minimum ne sont pas tenus. Vérifier plusieurs collectes par trajet avant de modifier le nettoyage mémoire. La variante incrémentale précédente avait perturbé les secteurs 7 et 8.

## Comparaison des matériaux le 25 décembre 2026

Quatre séries successives de deux allers-retours réussies avec le stick simulé dans Amberwood, UnrealEditor-Cmd en mode jeu 1920 × 1080, caméra automatique, son et compteur actifs, sans Python, VSync, captures ni pas fixe. Les deux matériaux de dbc329f ont été remplacés par ceux de bb10087 entre les séries 2 et 3. L’option `-NoScreenMessages` masque les messages de diagnostic dans les séries 2 et 3. Les paramètres du jeu restent inchangés.

| CSV | Rugosité | Messages | FPS moyens | GPU moyen en ms | P99 en ms | Maximum en ms | Hors budget |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 142628 | Constante | Autorisés | 172,41 | 5,517 | 6,54 | 13,84 | 2 / 9 195 |
| 142745 | Constante | Masqués | 173,96 | 5,482 | 6,49 | 13,28 | 2 / 9 279 |
| 142904 | Variable | Masqués | 174,19 | 5,476 | 6,48 | 13,05 | 3 / 9 292 |
| 143021 | Variable | Autorisés | 172,60 | 5,514 | 6,47 | 13,42 | 2 / 9 205 |

Sur 216 portions appariées par comparaison, le passage à la rugosité variable modifie la moyenne des médianes GPU de +0,0050 ms avec messages autorisés et de −0,0043 ms avec messages masqués. Les écarts changent de signe et ne démontrent pas de surcoût reproductible. Les séries sans messages gagnent environ 1,5 FPS mais leur ordre et les variations de charge empêchent d’isoler une cause certaine. Le recul antérieur de 176 à 167 FPS reste inexpliqué. Garder les matériaux actuels. Le minimum de 120 FPS reste non atteint.

## Compteur et surfaces le 25 décembre 2026

Trois séries de deux allers-retours réussies avec le stick simulé, caméra automatique et son actif dans UnrealEditor-Cmd en mode jeu 1920 × 1080. Sans Python, VSync, capture d’écran ni pas fixe. Même rugosité dans les trois séries. La commande `showhud` est demandée uniquement au deuxième lancement.

| CSV et HUD | FPS moyens | GPU moyen en ms | P99 en ms | Maximum en ms | Images au-delà de 8,33 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 141802 visible | 167,03 | 5,686 | 7,08 | 13,12 | 8 / 8 910 |
| 141932 masqué | 167,66 | 5,665 | 7,10 | 15,70 | 10 / 8 943 |
| 142050 visible | 167,06 | 5,687 | 7,05 | 15,09 | 5 / 8 909 |

Le compteur visible coïncide avec environ deux appels de dessin supplémentaires et un écart de 0,02 ms GPU. Les trois maxima surviennent sur la première image. Aucun dépassement dans les fenêtres de rotation ou de chargement à deux images près. Le minimum de 120 FPS reste non atteint. L’écart avec les 176,35 FPS de la série 131429 persiste compteur masqué. Pour isoler le coût des matériaux, reprendre l’ancienne rugosité à conditions identiques avant d’ajouter un autre effet.

## Avec son le 25 décembre 2026

CSV 131429. Deux allers-retours avec stick simulé, caméra automatique, mixeur actif et journal audio détaillé. Mode jeu séparé UnrealEditor-Cmd en 1920 × 1080 sans Python, sans VSync ni pas fixe. 9 404 images en 53,33 s, moyenne de 176,35 FPS, P99 de 6,38 ms, GPU moyen de 5,41 ms, pic de RAM de 2 135,6 Mo. Deux dépassements de 8,33 ms, la première image à 13,10 ms et une autre près de la collecte à 9,50 ms. Aucun dépassement autour des rotations ou des chargements. Le minimum de 120 FPS reste non atteint. Une série par configuration ne permet pas d’isoler le coût du son.

## Après modification de la forêt le 25 décembre 2026

CSV 104647. Deux allers-retours réussis au clavier simulé, caméra automatique, mode jeu séparé UnrealEditor-Cmd en 1920 × 1080 sans Python, sans VSync, sans pas fixe et sans capture d’écran. Sur 53,33 s et 9 393 images, moyenne de 176,12 FPS, P99 de 6,41 ms, GPU moyen de 5,42 ms, pic de RAM de 2 124,5 Mo.

Deux images dépassent 8,33 ms. La première dure 10,11 ms et une autre atteint 8,79 ms près du nettoyage mémoire. Aucun dépassement dans les fenêtres de rotation ou de chargement à deux images près.

CSV 125340. Deux allers-retours réussis avec le stick simulé dans les mêmes conditions. Sur 53,33 s et 9 414 images, moyenne de 176,51 FPS, P99 de 6,42 ms, GPU moyen de 5,41 ms, pic de RAM de 2 120,2 Mo. La première image atteint 11,65 ms et une autre 10,27 ms près du nettoyage mémoire. Aucun autre dépassement.

Le minimum de 120 FPS reste non atteint. Ces séries courtes ne mesurent pas un gain par rapport à la version précédente. Version Windows autonome à contrôler séparément.

## Six allers-retours par commande le 24 décembre 2026

Mode jeu séparé via UnrealEditor-Cmd sur Amberwood, 1080p à 100 %, sans VSync ni pas fixe, avec `-DisablePython -ProfileForest -ForestReturn -ForestLoops=6`. Les deux parcours ont réussi en 160,08 s chacun. Seul l’essai au stick simulé ajoute la trace CPU Insights. Les écarts ne peuvent donc pas être attribués au périphérique.

| Entrée simulée et CSV | FPS moyens | P99 en ms | Maximum en ms | Hors budget | Pic RAM en Mo |
| --- | ---: | ---: | ---: | ---: | ---: |
| Stick · 225833 | 173,07 | 7,26 | 12,16 | 24 / 27 705 | 2 120,4 |
| Clavier · 230306 | 174,97 | 6,41 | 9,63 | 4 / 28 009 | 2 112,4 |

Aucune image au-delà de 16,67 ms. Sur les deux parcours réunis, aucun dépassement de 8,33 ms dans les 110 images autour des rotations ni les 60 autour des marqueurs de chargement (±2 images). Quatre dépassements coïncident avec les quatre collectes. Les 24 autres sont hors de ces fenêtres. Le minimum de 120 FPS reste non atteint sur ces mesures et reste à vérifier en version Windows autonome.

Aux anciens points de gel, en revenant à ±1 m, les douze passages restent sous 7,59 ms à X = 42,47 m et sous 8,10 ms à X = 22 m. Les gels de 453,95 et 597,61 ms et l’immobilisation au troisième aller ne sont pas reproduits. Leur cause reste inconnue.

Avec l’export CPU `LongTrace-Gamepad-20261224-225811`, Insights retrouve 24 dépassements, dont aucun à moins de 16,67 ms des 60 événements d’ajout ou de retrait. Le maximum atteint 6,73 ms entre 68 et 72 s et 9,79 ms entre 146,8 et 160 s. Le pic global survient à 146,498 s.

`py -3 -B Tools/AnalyzeForestTrace.py <export.csv> <session.log> --window 68 72` analyse les images terminées dans cette plage en secondes, début inclus et fin exclue. Sans option, la plage reste de 32 à 35 s. Les cinq images les plus longues concernent le parcours entier. Les intervalles vides ou hors parcours sont refusés.

## Nettoyage mémoire le 24 décembre 2026

Cinq allers-retours par processus en mode jeu séparé avec UnrealEditor-Cmd, clavier simulé, caméra automatique, 1080p à 100 %, sans VSync ni pas fixe. Même forêt et même trajet de 133 s. Les intervalles entre deux débuts de collecte sont proches de 61,1 s. La première collecte arrive vers 51 s de trajet, après le temps de démarrage.

| Session et CSV | FPS moyens | Durées entre marqueurs | Images les plus longues autour des deux collectes | Images au-delà de 8,33 ms |
| --- | ---: | --- | --- | ---: |
| Standard · 221555 | 174,54 | 22,55 et 24,05 ms | 24,97 et 26,65 ms | 3 / 23 283 |
| Sans Python · 221833 | 174,83 | 6,36 et 6,16 ms | 9,47 et 8,46 ms | 3 / 23 323 |

Sur ces deux séries, seule la désactivation de Python au lancement change. Le nombre d’images au-delà du budget reste identique, mais les deux pointes liées à la collecte diminuent. Le guide retient `-DisablePython` pour jouer dans l’éditeur. Cette option ne modifie ni les outils de création ni la version Windows autonome.

Essai écarté, CSV 222110. Avec Python désactivé, `gc.AllowIncrementalReachability 1`, `gc.AllowIncrementalGather 1` et `gc.IncrementalReachabilityTimeLimit 0.001` pour ce processus uniquement, les deux collectes s’étalent sur trois images chacune. L’intervalle passe à 75,60 s. Le test de traversée annonce un succès mais le journal signale des échecs répétés de chargement des secteurs 7 et 8. Au troisième passage au moulin, cinq secteurs sont chargés au lieu de sept. La charge n’est plus comparable. Ces réglages ne sont pas conservés.

## Sous-bois allégé le 24 décembre 2026

UnrealEditor-Cmd en mode jeu séparé sur `50026c1`, en 1 920 × 1 080 à 100 %, sans VSync ni pas fixe. Un aller-retour par entrée simulée, caméra automatique, environ 26,65 s par série. Aucun paquet Windows créé.

| Entrée et CSV | FPS moyens | GPU moyen | 99e centile | Maximum | Images au-delà de 8,33 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Clavier · 204347 | 160,42 | 5,95 ms | 7,72 ms | 14,08 ms | 12 / 4 275 |
| Stick · 204440 | 170,05 | 5,62 ms | 7,05 ms | 10,50 ms | 2 / 4 533 |

Le maximum de chaque série correspond à la première image enregistrée. Sur les 31 images centrées sur le changement de signe de `View/ForwardX` au moulin, le maximum atteint 6,84 ms au clavier et 6,29 ms au stick. Ces mesures ne détectent pas les apparitions visuelles. Les 14 dépassements sur 8 808 images empêchent de confirmer le minimum de 120 FPS.

### Où les images dépassent le budget

Sur les deux relevés du 24 décembre, les 14 dépassements se situent à l’aller. Aucun sur les 4 371 images du retour. Les premières images de chaque relevé restent incluses. Entre X = 5 et 8 m, quatre dépassements au clavier et un au stick. Entre 18 et 19 m, quatre au clavier et aucun au stick. Une seule des 14 images se trouve à deux images ou moins d’un changement actif de chargement ou de visibilité des secteurs. Ces deux trajets ne suffisent pas à attribuer les pics à la végétation.

Dans le résultat de `Tools/AnalyzeForest.py`, `route_sections_by_lap` regroupe les images par mètre sur l’axe X, par sens de caméra et par boucle. Chaque tranche inclut sa borne basse et exclut sa borne haute. `near_stream` compte les images hors budget proches d’un changement de secteur. Un maximum nul au format JSON (`null`) indique une tranche non parcourue.

La capture historique `Profile(20261219_001043).csv` reste exclue. La vitesse horizontale de la caméra tombe de 450 cm/s à zéro au troisième aller et reste nulle de 56,18 s à la fin de la capture. L’outil signale désormais une position X stable à 1 cm près autour de 11,53 m pendant 63,84 s. Le rendu continue. Les données ne permettent pas de distinguer une perte d’entrée d’un obstacle.

### Trois allers-retours par série le 24 décembre

Même forêt sous UnrealEditor-Cmd, en mode jeu séparé à 1 920 × 1 080, échelle 100 %, sans VSync ni pas fixe. Chaque session dure environ 80 s. Les commandes et la caméra sont simulées. Les trois traversées complètes de chaque session retrouvent six secteurs au départ et sept au moulin. Aucune modification du projet entre les séries.

| Entrée et CSV | FPS moyens | 99e centile | Maximum | Images au-delà de 8,33 ms | Durée entre marqueurs de collecte |
| --- | ---: | ---: | ---: | ---: | ---: |
| Clavier · 205124 | 172,02 | 6,70 ms | 26,62 ms | 2 / 13 764 | 23,86 ms |
| Stick · 205309 | 170,78 | 6,75 ms | 453,95 ms | 9 / 13 673 | 26,37 ms |
| Clavier avec `-DisablePython` · 205453 | 174,88 | 6,41 ms | 9,45 ms | 2 / 13 992 | 6,21 ms |

Les dépassements entre 5 et 8 m et entre 18 et 19 m ne se reproduisent sur aucun des neuf allers. Aucun dépassement sur les 465 images centrées sur les 15 changements de sens. Cela ne mesure pas la visibilité du feuillage. La collecte survient au deuxième retour vers 51 s dans les trois sessions. Son coût diminue sur le contrôle sans Python, option limitée à cette exécution de l’éditeur. Les trois mesures incluent la première image. Elles ne valident pas 120 FPS minimum.

Au troisième retour avec le stick, le pic de 453,95 ms à X = 42,47 m suit une ligne CSV avec 479,0 ms sur le fil de jeu et 450,7 ms d’attente sur le fil de rendu. Ces temps se chevauchent. Aucun marqueur de collecte, de rotation ou de changement de secteur à deux images près. Le GPU reste sous 7,70 ms sur la série. La capture seule ne permet pas d’attribuer ce gel au périphérique ou au décor.

Contrôle indépendant au stick avec Unreal Insights, sans profilage CSV en jeu, trace `Insight-Gamepad-20261224-205614` dans `Saved/Logs`. Sur les 80 premières secondes du test, une seule des 13 986 images dépasse le budget. Elle dure 27,14 ms vers 50,91 s, avec 13,23 ms d’analyse des objets encore accessibles. De 68 à 72 s, le maximum est de 6,70 ms. Le gel ne se reproduit pas. Sa cause reste ouverte.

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

## Endurance sur le sentier du 18 décembre 2026

Référence du dépôt avant instrumentation `f055dab`, dernier changement du décor `f0edad0`. Seul le test de développement a changé pour les mesures. Même PC cible et profil initial, UnrealEditor-Cmd Development en mode jeu, caméra guidée, résolution native 1 920 × 1 080 à 100 %, VSync désactivée. Les séries se déroulent dans des processus distincts. Aucune capture d’écran ni modification graphique pendant le profilage.

Reprendre la commande de traversée de L_Amberwood ci-dessus avec `-ProfileForest -ForestLoops=6` au clavier simulé. Pour le stick simulé ajouter `-ForestPad` avec `-ForestLoops=3`. Refaire ensuite trois boucles au clavier. Chaque boucle correspond à un aller-retour entre le départ et le moulin. La première boucle de chaque série fait office de préchauffage et reste visible dans les totaux.

| Mesure | Clavier, 6 boucles | Stick, 3 boucles | Clavier, contrôle |
| --- | ---: | ---: | ---: |
| Durée CSV en secondes | 160,40 | 80,08 | 80,08 |
| Images | 27 637 | 14 253 | 14 112 |
| FPS moyens | 172,3 | 178,0 | 176,2 |
| Temps GPU moyen en ms | 5,51 | 5,37 | 5,42 |
| 99e centile en ms | 7,39 | 6,30 | 6,41 |
| Maximum en ms | 597,61 | 27,98 | 28,55 |
| Images au-delà du budget | 92 | 2 | 2 |
| Images au-delà de 16,67 ms | 10 | 1 | 1 |
| Mémoire GPU locale maximale en Mo | 485,1 | 485,1 | 485,1 |
| FPS moyens après préchauffage | 172,1 | 177,9 | 176,4 |
| Images hors budget après préchauffage | 59 | 1 | 1 |

Les résultats par boucle montrent la variabilité des passages. Sur les six boucles clavier, la mémoire physique relevée en fin de boucle reste entre 2 292 et 2 296 Mo. La fenêtre observée reste trop courte pour conclure sur une éventuelle fuite.

### Lecture des ralentissements

- Le maximum de 597,61 ms se produit au sixième retour, vers X = 22 m. Sur les cinq retours précédents, à un mètre près, le maximum reste inférieur à 8 ms. La ligne CSV précédente indique 615,2 ms sur le fil de jeu et 594,5 ms d’attente sur le fil de rendu. Aucun marqueur de collecte, de demi-tour ou de chargement actif dans la fenêtre considérée. Les six retours supplémentaires dans les deux autres séries restent sous 6,4 ms au même endroit. La cause exacte reste inconnue.
- Les marqueurs de nettoyage mémoire coïncident avec des pointes distinctes. Sur la première série clavier, pics de 34,00 et 26,46 ms. Sur la série au stick, pic de 27,98 ms. Sur le contrôle clavier, pic de 28,55 ms. Ces quatre pics apparaissent une image après le marqueur. L’ordre des échantillons entre fils peut différer.
- Sur les 56 002 images des trois séries, 96 dépassent le budget. Aucune des 105 images autour des demi-tours marqués ne dépasse le budget. Une des 105 images autour du chargement actif le dépasse. L’absence de marqueur ne permet pas d’exclure un travail asynchrone.
- La comparaison porte sur les deux images précédant et suivant chaque événement, et sur l’image de l’événement. Les fenêtres peuvent se recouper. Le chargement actif comprend les niveaux en chargement, en cours d’affichage ou de masquage. Les niveaux en attente de nettoyage sont comptés séparément. Ces associations temporelles ne démontrent pas à elles seules une causalité.
- Le relevé suivant examine le coût des collectes avec Unreal Insights. Le seuil de 120 FPS minimum reste à atteindre.

### Recalcul des mesures

Depuis la racine du dépôt, utiliser Python 3 et les CSV locaux. L’[analyseur](../Tools/AnalyzeForest.py) vérifie la fin de la capture, sépare les boucles et calcule les moyennes à partir de la somme des temps par image. Le seuil est exactement 1 000 / 120 ms.

```powershell
py -3 Tools/AnalyzeForest.py 'Saved/Profiling/CSV/Profile(20261218_172916).csv' 'Saved/Profiling/CSV/Profile(20261218_173232).csv' 'Saved/Profiling/CSV/Profile(20261218_173552).csv'
```

## Collecte mémoire dans Amberwood le 19 décembre 2026

Deux sessions réussies de trois allers-retours au clavier simulé, environ 80 s chacune. Éditeur en mode jeu, 1920 × 1080 à 100 %, trace CPU active, première boucle incluse. Séparer ces résultats des essais sans trace du 18 décembre.

| Session | Images | FPS moyens | 99e centile | Pire image | Images au-delà de 8,33 ms | Collecte sur le fil de jeu |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AmberCPU19, réglages habituels | 13 843 | 172,87 | 7,64 ms | 26,33 ms | 24 | 24,201 ms |
| AmberNoPyCheck, `-DisablePython` | 13 904 | 173,63 | 7,45 ms | 9,52 ms | 2 | 7,054 ms |

La pire image de chaque session coïncide avec l’unique collecte repérée sur le trajet. Dans la première, Unreal Insights mesure 9,626 ms pour Python, 12,666 ms pour identifier les objets encore accessibles et 1,464 ms pour rassembler les objets inaccessibles. Dans la seconde, la phase Python est absente, les deux autres durent 5,205 et 1,461 ms. La variation de la durée totale dépasse donc le temps passé directement dans Python. Une seule paire de mesures ne permet pas de prévoir un gain reproductible.

La plus longue attente nommée dans chaque collecte est `FTaskBase::WaitImpl_StateChangeEvent_WaitFor`, respectivement 1,043 et 1,256 ms. Ces durées sont déjà comprises dans le total. Pour les retrouver, exporter les mêmes colonnes en filtrant par `-timers=*Wait*,*Sleep*,*Stall*,*Sync*,*Idle*` puis examiner les intervalles contenus dans chaque collecte.

Le premier essai sans Python, AmberNoPy19, est exclu. Le personnage s’est immobilisé vers X = 11,53 m au troisième aller et le test a expiré après 120 s malgré un code de sortie 0. La cause reste inconnue. La reprise avec les mêmes arguments a réussi. Le pic antérieur de 597,61 ms reste inexpliqué.

Les exports CPU sont lisibles. Insights signale des erreurs `[MemAlloc] TagTracker` sans événements d’allocation enregistrés. Aucune conclusion sur les allocations. Le module Python est déclaré `UncookedOnly`. Le drapeau de diagnostic reste limité à ces processus. Mesurer ensuite la version Windows autonome et vérifier les commandes réelles. **Le minimum de 120 FPS reste à valider.**

### Reproduire la comparaison

Utiliser la commande de traversée en 1080p avec `-ProfileForest -ForestLoops=3 -trace=cpu,frame,bookmark` et un fichier de trace absolu `-tracefile=<chemin.utrace>`. Pour la seconde passe, ajouter uniquement `-DisablePython` et choisir un autre nom de fichier. Vérifier `Test Completed. Result={Success}` dans chaque journal avant de comparer les mesures. Les fichiers de trace restent locaux dans `Saved/Profiling`.

Exemple PowerShell depuis la racine du dépôt, après avoir défini `$engine` comme dans le guide. Adapter le nom de la trace et du CSV de jeu. Utiliser un chemin de sortie sans espace pour cette commande.

```powershell
$trace = "$PWD\Saved\Profiling\AmberCPU19.utrace"
$export = "$PWD\Saved\Profiling\AmberCPU19GC.csv"
$commande = "TimingInsights.ExportTimingEvents $export -columns=ThreadName,TimerName,StartTime,EndTime,Duration,Depth -threads=GameThread -timers=*Garbage*,*Reachab*,*Purge*,*MarkAs*,*GC*,*Collect*"
& "$engine\Binaries\Win64\UnrealInsights.exe" "-OpenTraceFile=$trace" -NoUI -AutoQuit -unattended "-ExecOnAnalysisCompleteCmd=$commande" | Out-Null
py -3 Tools/AnalyzeForest.py 'Saved/Profiling/CSV/Profile(20261219_000644).csv' --insights $export
```

Le champ `trace_collections` regroupe les phases du fil de jeu contenues dans `ConditionalCollectGarbage` et comportant une analyse des objets accessibles. Les temps sont inclusifs. Ne pas additionner le temps total et ses sous-phases. Le CSV de jeu et la trace ont des origines temporelles différentes. Utiliser des fichiers de la même session et vérifier la concordance des événements.

## Amberwood en version Windows autonome le 19 décembre 2026

Paquet Win64 Development `e00273c`, UE 5.8.4, PC cible, Direct3D 12. Fenêtre de 1 920 × 1 080 à 100 %, profil initial du projet, sans VSync ni son. [Protocole et commandes](ARCHITECTURE.md). Deux processus successifs, six allers-retours chacun, caméra automatisée. Mesure CSV pendant la marche, hors chargement initial et sans captures ni trace CPU. Les premiers passages sont compris dans le tableau. La galerie détaille les boucles.

| Entrée simulée | Durée | Images | FPS moyens | 99ᵉ centile | Pic | Au-delà de 8,33 ms | Au-delà de 16,67 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Clavier | 160,191 s | 28 428 | 177,46 | 6,42 ms | 21,35 ms | 10 | 1 |
| Stick | 160,204 s | 28 304 | 176,67 | 6,40 ms | 14,97 ms | 7 | 0 |

**Le minimum de 120 FPS n’est pas tenu.** Sur 56 732 images, 17 dépassent 1 000 / 120 ms. Après retrait du premier aller-retour, il reste quatre dépassements au clavier et cinq au stick. Le pic de chaque série se situe au deuxième aller. Le maximum clavier survient après 34,52 s vers X = 32,22 m, le maximum stick après 32,30 s vers X = 22,81 m. À un mètre près dans le même sens, les cinq autres passages de chaque série restent sous 6,41 ms à ces emplacements respectifs.

- Dans les fenêtres de deux images de part et d’autre des marqueurs de nettoyage et de demi-tour, aucune image ne dépasse le budget. Quatre nettoyages observés au total. Les compteurs de chargement ne signalent aucune transition pendant les images échantillonnées, alors que le test confirme le changement des secteurs. Ces compteurs ne permettent pas d’écarter un coût de chargement entre deux relevés.
- Sur la pire image au clavier, le compteur `RenderThreadIdle/Total` vaut 10,50 ms et `CsvProfiler/ProcessCSVStats` vaut 7,12 ms. Ces durées peuvent se chevaucher. Comparer les attentes et l’effet du profileur dans une trace indépendante avant d’attribuer les pics à une cause.
- L’arrêt du troisième aller et la pointe de 597,61 ms vus dans l’éditeur ne se sont pas reproduits. Les tests physiques, le son et les longues sessions en conditions de jeu restent à vérifier. Le protocole définitif est ouvert dans Q-3.

| Entrée simulée | Mémoire physique début / pic / fin (Mo) | Pic GPU local (Mo) | Temps GPU moyen |
| --- | ---: | ---: | ---: |
| Clavier | 1 015,6 / 1 021,3 / 975,1 | 487,1 | 5,38 ms |
| Stick | 1 098,7 / 1 104,7 / 1 073,1 | 484,8 | 5,41 ms |

Ces valeurs sont celles des compteurs CSV du processus. Les deux essais ne suffisent pas pour conclure sur la stabilité mémoire à long terme. Fichiers locaux dans `Saved/Packages/e00273c/Windows/ProjectWild/Saved/Profiling/CSV` avec les noms `Profile(20261219_002455).csv` et `Profile(20261219_002746).csv`, respectivement clavier et stick.

## Variante de l’arche en version Windows le 19 décembre 2026

Paquets Development sur le même PC cible, Direct3D 12 en 1 920 × 1 080 à 100 %, mêmes réglages du projet. Script [TestWindows.ps1](../Tools/TestWindows.ps1) avec `-Loops 3`, VSync et son coupés, fenêtre demandée masquée, sans capture ni pas fixe. Chaque ligne inclut les trois allers-retours, environ 80 s. Les deux contrôles clavier ont été relancés à la suite dans l’ordre témoin puis variante.

| Version | Commande simulée | Images | FPS moyens | GPU moyen | 99ᵉ centile | Pic | Plus de 8,33 ms | Plus de 16,67 ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Variante | Clavier | 13 568 | 169,45 | 5,632 ms | 7,46 ms | 32,27 ms | 100 | 33 |
| Variante | Stick | 13 717 | 171,27 | 5,575 ms | 7,08 ms | 16,93 ms | 28 | 1 |
| Témoin | Clavier de contrôle | 13 987 | 174,66 | 5,469 ms | 6,85 ms | 13,86 ms | 22 | 0 |
| Variante | Clavier de contrôle | 13 966 | 174,38 | 5,484 ms | 6,61 ms | 8,21 ms | 0 | 0 |

Le premier essai clavier de la variante concentre 92 des 100 dépassements au troisième aller-retour. Le pic de 32,27 ms se situe vers X = 10,45 m sur le retour. Le GPU indique 23,85 ms sur cette image. Au stick, le maximum de 16,93 ms arrive vers X = 17,78 m au retour. Ces pics ne coïncident pas avec les marqueurs de nettoyage.

Sur les deux derniers contrôles au clavier, le temps GPU moyen passe de 5,469 à 5,484 ms sur le parcours entier. Sur la partie où la caméra traverse le volume sans fondu (X entre 8,6 et 19,4 m), il passe de 5,460 à 5,558 ms. Les deux contrôles restent sous 8,33 ms par image sur cette portion. Le maximum du témoin apparaît au deuxième aller vers X = 31,72 m, près du pic précédent à 32,22 m. Le contrôle final de la variante reste sous le budget sur les 13 966 images. La variation entre les deux séries de la variante empêche d’attribuer les ralentissements à un seul changement visuel.

**Les 120 FPS minimum restent à atteindre.** Les mesures correspondent à des entrées simulées. Vérifier les variations en jeu avec les deux périphériques réels. Les prises du comparateur sont distinctes des relevés.

Les CSV restent dans `ProjectWild/Saved/Profiling/CSV` sous chaque paquet. Noms au format `Profile(20261219_HHMMSS).csv`. Dans l’ordre du tableau, les heures sont `004637`, `004807`, `004942` et `005115`.

## Sentier prolongé jusqu’au moulin le 19 décembre 2026

Paquet Windows Development `f684f75` sur le PC cible. Les [tests automatisés](ARCHITECTURE.md) ont effectué trois allers-retours par commande en 1 920 × 1 080 à 100 %, son et VSync coupés, fenêtre demandée masquée. Première boucle incluse, aucune capture d’écran ni pas fixe pendant la mesure.

| Entrée simulée | Durée | Images | FPS moyens | GPU moyen | 99ᵉ centile | Pic | Plus de 8,33 ms | Plus de 16,67 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Clavier | 80,082 s | 13 623 | 170,11 | 5,615 ms | 7,19 ms | 19,10 ms | 16 | 1 |
| Stick | 80,088 s | 13 695 | 171,00 | 5,586 ms | 7,13 ms | 10,82 ms | 16 | 0 |

**Le minimum de 120 FPS reste à atteindre.** Sur 27 318 images, 32 dépassent le budget. Les deux pics se produisent au retour, à X = 19,18 m au clavier et X = 42,98 m au stick. Les fenêtres des deux collectes restent sous le budget. Pics de mémoire physique de 1 027,5 et 1 136,9 Mo, mémoire GPU locale de 485,2 et 486,2 Mo.

Pour la montée et le moulin, filtrer les images dont `View/PosX` est compris entre 3 800 et 6 000 cm dans les deux sens. Le temps GPU moyen passe de 5,389 et 5,307 ms sur les deux anciens essais clavier à 5,504 ms sur le nouveau. Au stick, il passe de 5,435 à 5,456 ms. Huit images dépassent le budget sur cette portion de la nouvelle version. Ces essais de sessions différentes ne suffisent pas à isoler le coût des matériaux.

Fichiers locaux `Profile(20261219_120311).csv` et `Profile(20261219_120440).csv` dans `Saved/Packages/f684f75/Windows/ProjectWild/Saved/Profiling/CSV`. Les comparaisons utilisent les fichiers `004637`, `005115` et `004807` du paquet `f09e8cd`.

## Clôture droite du moulin le 19 décembre 2026

Windows Development, 1080p à 100 %, trois allers-retours par série avec `Tools/TestWindows.ps1`. Même protocole que pour le sentier prolongé. La colonne « Clôture » isole uniquement la montée de X = 38 à 48 m, caméra tournée vers le moulin (`View/ForwardX > 0`). Les dépassements concernent les images de plus de 1/120 s.

| Paquet et entrée simulée | CSV | FPS parcours | Maximum en ms | Dépassements parcours | Clôture, GPU moyen en ms | Dépassements clôture |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 217d400 clavier | 123408 | 162,60 | 26,84 | 157 / 13 019 | 5,708 | 13 / 1 123 |
| 217d400 stick | 123538 | 166,02 | 36,52 | 145 / 13 296 | 5,555 | 4 / 1 161 |
| 217d400 clavier répété | 123716 | 160,81 | 20,81 | 159 / 12 879 | 5,602 | 0 / 1 157 |
| f684f75 clavier rejoué | 123857 | 160,97 | 39,73 | 227 / 12 889 | 5,919 | 27 / 1 088 |

Les deux dernières séries se suivent, sans autre travail lancé par l’assistant pendant les mesures. L’ancien paquet avait atteint 170,11 FPS au clavier plus tôt dans la journée. Sur ce premier témoin, le GPU prenait 5,533 ms devant la clôture avec zéro dépassement sur 1 172 images. La variation entre essais dépasse l’écart des moyennes des deux derniers parcours. Aucun gain de performance démontré. **Le seuil de 120 FPS minimum reste à atteindre.**

Fichiers locaux dans `Saved/Packages/<paquet>/Windows/ProjectWild/Saved/Profiling/CSV/Profile(20261219_<CSV>).csv`. Les relevés incluent la première boucle et excluent les captures comparatives.

## Deuxième aller sous Unreal Insights le 19 décembre 2026

**TSK-23.** Paquet Windows Development `217d400`, 1080p à 100 %, son et VSync coupés, fenêtre demandée masquée. Six processus successifs de deux allers-retours chacun. Les entrées sont simulées. Les [intervalles moteur](ARCHITECTURE.md) proviennent de la trace CPU pour toutes les lignes. La fenêtre de 32 à 35 s est mesurée depuis le début de la marche.

| Trace locale | FPS moyens | Images au-delà de 8,33 ms | Maximum global en ms | Maximum de 32 à 35 s en ms | Instant en s |
| --- | ---: | ---: | ---: | ---: | ---: |
| KeyPlain · clavier sans CSV | 168,05 | 25 / 8 970 | 13,35 | 8,58 | 32,87 |
| KeyCSV · clavier avec CSV | 168,26 | 20 / 8 980 | 14,90 | 8,65 | 34,10 |
| PadCSV · stick avec CSV | 168,81 | 9 / 9 012 | 10,13 | 8,87 | 32,59 |
| PadPlain · stick sans CSV | 169,47 | 5 / 9 044 | 9,92 | 7,75 | 32,48 |
| KeyGPU · clavier avec canal GPU sans CSV | 168,58 | 9 / 8 999 | 13,04 | 7,66 | 34,22 |
| PadGPU · stick avec canal GPU sans CSV | 169,27 | 6 / 9 035 | 12,87 | 7,58 | 32,17 |

**74 dépassements sur 54 040 intervalles.** Le minimum de 120 FPS reste à atteindre. Seuls quatre dépassements se situent dans la fenêtre étudiée. Les anciens pics de 21,35 et 14,97 ms du paquet `e00273c` ne se reproduisent pas dans cette fenêtre. Sur `217d400`, le CSV antérieur `123716` y atteint 17,98 ms à X = 27,34 m. Les deux autres passages au même endroit à ±1 m restent sous 7,57 ms.

**Chargement.** Les contrôles alternent entre cinq et six secteurs sur neuf. Chaque trace compte 28 ajouts ou retraits de niveaux. Aucun intervalle lent ne se termine dans la marge de 16,67 ms avant ou après ces opérations ni pendant celles-ci. L’ajout vers 34,24 s dure de 0,149 à 0,285 ms. Les compteurs de chargement CSV restent à zéro pendant les deux relevés, alors que les traces montrent les transitions. Les opérations asynchrones en amont restent possibles.

**Attentes.** Sur les quatre premiers essais, le fil du jeu passe entre 5,69 et 6,81 ms à se synchroniser avec le rendu pendant la pire image de la fenêtre. Au clavier sans CSV, le fil de rendu attend les tâches de visibilité pendant 4,92 ms. En parallèle, une tâche attend 5,33 ms les résultats d’occlusion du GPU. Au stick avec CSV, le rendu des transparences atteint 1,54 ms sur le fil de rendu, avec une médiane de 0,046 ms dans la fenêtre.

Sur les six trajets, une attente des résultats d’occlusion d’au moins 4 ms recouvre 21 des 74 images lentes et 330 des 53 966 autres. Seule la plus longue intersection par image est comptée. Le seuil de 4 ms est un repère de diagnostic. Cette association justifie un essai ciblé, sans établir la cause de toutes les pointes. Les deux contrôles GPU indiquent des durées médianes de 5,85 et 5,84 ms sur la piste graphique de 32 à 35 s. Aucun des deux ne reproduit de pic moteur supérieur à 8,33 ms dans cette fenêtre.

**Effet de la mesure.** Les captures CSV `125018` et `125120` situent les pics de la fenêtre à X = 30,46 et 23,86 m. Elles donnent 20 et 10 dépassements sur les parcours entiers. Le CSV et Insights diffèrent d’une image au stick selon les bornes de mesure. Le compteur `UpdateCoreCsvStats_BeginFrame` occupe en médiane 0,061 et 0,056 ms dans la fenêtre. Le coût total du profileur reste inconnu. Une pointe survient aussi sans CSV au clavier.

Les traces, journaux et exports restent dans `Saved/Profiling/TSK23`. Insights signale des erreurs de suivi des allocations, des événements de fin incomplets et des horodatages GPU parfois désordonnés. Les événements sans fin sont exclus. Aucune conclusion sur les allocations ni sur l’ordre exact des événements GPU proches. Un essai comparatif sur la synchronisation des requêtes d’occlusion reste à soumettre à Baptiste.

## Visibilité sur une ou deux images le 19 décembre 2026

**TSK-27.** Même paquet Windows Development `217d400`, 1080p à 100 %, deux allers-retours par série et entrées simulées. L’aide console du paquet indique que `r.NumBufferedOcclusionQueries` règle le nombre d’images utilisées pour les requêtes de visibilité. Une image de plus peut réduire l’attente du processeur mais retarder la réapparition d’un objet. L’essai utilise `-ExecCmds` pour fixer puis relire la valeur avant le test. Traces CPU et GPU sans CSV dans `Saved/Profiling/TSK27`. Aucune modification du paquet.

| Ordre et réglage | FPS moyens | Images au-delà de 8,33 ms | 99e centile en ms | Maximum en ms | GPU moyen en ms | Attente de visibilité par image en ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Key1 · clavier, 1 | 168,60 | 15 / 8 999 | 7,48 | 13,20 | 5,902 | 2,902 |
| Key2 · clavier, 2 | 168,35 | 10 / 8 986 | 7,20 | 19,92 | 5,912 | 2,682 |
| Pad2 · stick, 2 | 169,00 | 5 / 9 021 | 7,15 | 9,71 | 5,889 | 2,817 |
| Pad1 · stick, 1 | 170,44 | 5 / 9 099 | 7,23 | 10,68 | 5,838 | 2,895 |

Les temps moteur utilisent les [intervalles Insights](ARCHITECTURE.md). Le temps GPU correspond à la durée moyenne des événements Frame de GPU0-Graphics0 démarrés pendant le parcours. La dernière colonne divise le cumul de WaitForVisibilityTasks par le nombre d’intervalles. Ces durées se chevauchent.

Avec deux images, 15 intervalles sur 18 007 dépassent le budget, contre 20 sur 18 098 avec une image. L’attente baisse, mais les FPS moyens aussi, et le maximum clavier augmente. Une seule série par commande et par réglage ne permet pas de conclure à un gain reproductible. Les huit traversées passent les contrôles de secteurs et de contact au sol. **Conserver la valeur 1. Le minimum de 120 FPS reste à atteindre.**

Deux parcours supplémentaires au clavier simulé utilisent `-InspectTrail -CaptureForest -UseFixedTimeStep -fps=45` hors chronométrage. Sur onze paires de vues, au maximum 79 pixels par paire diffèrent d’au moins 32 niveaux sur un canal RVB. Ces instantanés ne permettent pas d’exclure une disparition brève lors d’une rotation rapide. Le dernier lancement sans surcharge confirme la valeur 1 et une résolution interne à 100 %.

## Déplacement et marche du Scout le 19 décembre 2026

Paquet Windows Development `b8fade3` à 1080p natif. Deux allers-retours sur le sentier par entrée simulée avec [TestWindows.ps1](../Tools/TestWindows.ps1), caméra automatisée, sans capture, son, VSync ni pas fixe. Fichiers dans `Saved/Packages/b8fade3/Windows/ProjectWild/Saved/Profiling/CSV`.

| Entrée et CSV du 19 décembre | FPS moyens | GPU moyen | 99e centile | Maximum | Images au-delà du budget |
| --- | ---: | ---: | ---: | ---: | ---: |
| Clavier · 172025 | 173,47 | 5,502 ms | 6,81 ms | 21,49 ms | 16 / 9 256 |
| Stick · 172128 | 173,86 | 5,496 ms | 6,66 ms | 9,98 ms | 3 / 9 274 |

**19 images sur 18 530 dépassent 8,33 ms.** La pointe clavier apparaît au retour vers X = 24,50 m et la pointe stick à l’aller vers X = 5,61 m. La cible de 120 FPS minimum reste à atteindre. Les mesures portent sur Amberwood, où le Scout est immobile. Elles ne mesurent ni le coût d’un groupe de marcheurs ni la précision de la rotation manuelle.

## Végétation d’Amberwood le 19 décembre 2026

Windows Development à 1 920 × 1 080, échelle 100 %. Deux allers-retours par série avec entrées simulées et caméra automatique. Même trajet et protocole que pour le Scout, sans capture pendant la mesure.

| Paquet, entrée et CSV | FPS moyens | GPU moyen | 99e centile | Maximum | Images au-delà de 8,33 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| b8fade3 · clavier · 173105 | 173,62 | 5,503 ms | 6,64 ms | 8,24 ms | 0 / 9 261 |
| AmberFade01 · clavier · 173438 | 166,10 | 5,757 ms | 7,01 ms | 9,92 ms | 1 / 8 859 |
| AmberFade01 · stick · 173541 | 170,30 | 5,609 ms | 6,76 ms | 8,46 ms | 1 / 9 082 |

Deux images sur 17 941 dépassent le budget sur AmberFade01, toutes deux au tout début des enregistrements. Aucune dans les fenêtres de demi-tour. Le coût GPU moyen au clavier augmente de 0,254 ms sur ces essais courts. Le minimum de 120 FPS reste à confirmer sur la durée.

## Portée et textures d’Amberwood le 19 décembre 2026

Paquet Windows Development `AmberWood03` sur Ryzen 5 3600, GTX 1660 SUPER et 16 Go. Chaque série comprend deux allers-retours en 1 920 × 1 080 à 100 %, entrées simulées et caméra automatique, sans capture ni compilation externe simultanée. Le test visuel avec sprint a été exécuté séparément. Les données d’AmberWood02 sont exclues de ce tableau, car le contrôle final au stick a échoué et la série clavier a recoupé la compilation.

| Entrée et CSV | FPS moyens | GPU moyen | 99e centile | Maximum | Images au-delà de 8,33 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Stick · 220736 | 139,34 | 6,76 ms | 10,10 ms | 136,95 ms | 622 / 7 432 |
| Clavier · 220841 | 146,20 | 6,47 ms | 10,10 ms | 30,32 ms | 463 / 7 797 |
| Stick à chaud · 221029 | 159,58 | 5,99 ms | 7,41 ms | 12,38 ms | 7 / 8 511 |

Les trois séries passent les contrôles de traversée. Aucune des 45 images des fenêtres de demi-tour ne dépasse 8,33 ms. Cela ne mesure pas le délai d’apparition du feuillage. Le premier lancement signale des attentes de création des états graphiques D3D12. Leur contribution aux pics reste à isoler. La série à chaud reste sous l’objectif de 120 FPS minimum sur sept images. Comparer à conditions identiques avant d’attribuer un coût à chaque modification.

Sur la série 220736, les deux arrivées au moulin permettent de rapprocher les numéros d’image du journal et du CSV. Une attente de création d’état graphique de 100 ms apparaît près de l’image 208, juste avant le pic de 136,95 ms à l’image 209. Les autres attentes ne coïncident pas systématiquement avec des pics. La série clavier atteint 30,32 ms sans ce message. Pour isoler le coût de la préparation du rendu, comparer le premier passage et le suivant avec une trace CPU et GPU.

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

## Arche du 25 décembre 2026

UnrealEditor en mode `-game`, 1920 × 1080, compteur et son actifs. Deux allers-retours par variante au stick simulé. Mesures en temps réel séparées des captures.

| Variante et heure CSV | FPS moyens | GPU moyen (ms) | P99 image (ms) | Maximum (ms) | Images au-delà de 8,33 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Initiale 144015 | 172,09 | 5,527 | 7,037 | 13,171 | 6 / 9 179 |
| Relief et occlusion 144219 | 173,89 | 5,475 | 6,487 | 13,284 | 3 / 9 275 |
| Sans feuilles 153900 | 173,22 | 5,492 | 6,459 | 13,355 | 2 / 9 238 |

Sur 216 sections appariées, écarts GPU moyens successifs de −0,0181 puis −0,0045 ms. Ces petits écarts ne démontrent aucun gain reproductible. Minimum de 120 FPS non tenu sur chaque image. Version autonome à mesurer.

### Contrôle du 25 décembre sur a4933c4

UnrealEditor -game, Amberwood en 1080p à 100 %, son et compteur actifs, deux allers-retours par relevé, entrées simulées. Lecture des réglages sans modification. Qualité des ombres 3, ombres virtuelles désactivées, filtre 0, résolution maximale 1024 et une cascade au maximum.

| CSV | Commande | Traverse | FPS moyens | Images hors budget | Maximum (ms) | Hors budget à X entre 14 et 18 m |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 155713 | Clavier | Échec audio | 165,23 | 22 / 8 953 | 1 203,54 | 1 / 635 |
| 155833 | Stick | Réussi | 169,62 | 8 / 9 046 | 13,44 | 0 / 634 |
| 155951 | Clavier | Réussi | 169,69 | 5 / 9 052 | 14,79 | 0 / 639 |

WASAPI a perdu la sortie audio lors du premier essai. La tentative de remplacement a échoué. Les pointes de ce relevé restent à examiner séparément. Stride a réussi à chaque lancement.

Sur les deux essais réussis, le maximum tombe sur la première image du relevé. Deux autres dépassements au total coïncident avec une collecte mémoire à deux images près. Les neuf restants sont hors de ces fenêtres. Aucun dépassement près des marqueurs de chargement ou des demi-tours. Ces observations ne démontrent pas la cause des pointes. Les 120 FPS minimum restent à atteindre.

### Ombres du soleil du 25 décembre 2026

Amberwood sous UnrealEditor -game en 1080p à 100 %, son et compteur actifs. Six vues au clavier simulé par variante à pas fixe pour le rendu. Deux allers-retours par variante au stick simulé en temps réel pour les mesures. Même résolution maximale de 1024 et une cascade au maximum.

| Variante et heure CSV | FPS moyens | GPU moyen (ms) | P99 image (ms) | Images au-delà de 8,33 ms |
| --- | ---: | ---: | ---: | ---: |
| PCF 3 × 3, 160912 | 166,52 | 5,706 | 7,818 | 15 / 8 881 |
| PCSS, 160754 | 154,03 | 6,193 | 8,353 | 87 / 8 216 |
| PCF 5 × 5, 161101 | 164,46 | 5,778 | 7,779 | 14 / 8 771 |

Sur 216 portions appariées avec CompareForestRuns, le PCSS ajoute 0,496 ms GPU en moyenne et coûte plus sur toutes les portions. Le PCF 5 × 5 ajoute 0,073 ms et coûte plus sur 145 portions. Il adoucit les bords des ombres du chemin sans masquer les motifs de pierre. Une série par variante ne suffit pas pour conclure à une réduction des ralentissements. Les trois variantes dépassent parfois le budget des 120 FPS.

Après redémarrage sans surcharge, le profil Moyen applique bien la valeur 4. Sur Ryzen 5 3600 et GTX 1660 SUPER, clavier simulé, CSV 161231, 165,86 FPS moyens, 13 images hors budget sur 8 847. La pointe de 17,06 ms à X = 21,15 m à l’aller coïncide avec 17,20 ms sur le fil de jeu et 5,71 ms GPU. Cause à isoler. Aucune des 622 images à hauteur de l’arche ne dépasse 8,33 ms.

### Transmission dans les chênes du 25 décembre 2026

Amberwood sous UnrealEditor -game en 1080p à 100 %, son, compteur et PCF 5 × 5 actifs. Deux allers-retours par série au stick simulé. Les cinq vues de chaque variante au clavier simulé à 45 Hz fixes servent uniquement à examiner le rendu.

| Variante et heure CSV | FPS moyens | GPU moyen (ms) | P99 image (ms) | Maximum (ms) | Images au-delà de 8,33 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Avant, 161716 | 159,89 | 5,911 | 8,546 | 71,322 | 123 / 8 529 |
| Two Sided Foliage, 161932 | 169,84 | 5,609 | 6,625 | 13,164 | 3 / 9 058 |

Sur 216 portions appariées, écart GPU moyen de −0,308 ms par rapport au témoin et −0,080 ms par rapport au précédent relevé PCF 5 × 5 de 16 h 11. Le témoin présente une pointe inhabituelle. La variabilité ne permet pas de conclure à un gain. Aucune des 638 images de la nouvelle variante à hauteur de l’arche ne dépasse 8,33 ms. Les 120 FPS minimum restent à atteindre sur le trajet entier.

### Contours des rochers du 25 décembre 2026

Amberwood sous UnrealEditor -game en 1080p, son et compteur actifs, deux allers-retours par série au stick simulé. Captures séparées à pas fixe au clavier simulé.

| Variante et heure CSV | FPS moyens | GPU moyen (ms) | P99 image (ms) | Maximum (ms) | Images au-delà de 8,33 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Témoin 162348 | 161,15 | 5,890 | 8,150 | 13,032 | 53 / 8 596 |
| Reflet 162600 | 162,44 | 5,843 | 8,156 | 16,709 | 65 / 8 663 |
| Répétition 162810 | 161,91 | 5,864 | 8,775 | 18,299 | 172 / 8 636 |

Sur 216 portions appariées, les écarts GPU moyens sont de −0,053 et −0,018 ms. À hauteur de l’arche, 18 puis 15 images hors budget contre une pour le témoin. Les 15 dépassements du deuxième aller lors du premier essai ne reviennent pas sur le même passage. Pendant la répétition, la pointe à 44,06 m coïncide avec 20,81 ms sur le fil de rendu et 6,23 ms GPU. Les deux séries avec reflet dépassent plus souvent le budget. La cause reste à isoler par une comparaison alternée avec et sans effet.

### Contrôle croisé du 25 décembre 2026

Sur Amberwood en 1080p dans UnrealEditor -game, stick simulé, son et compteur actifs, deux allers-retours par série. Seul M_Lichen change entre les versions babb524 et 54b0d3f. Le fichier initial est rétabli et vérifié par empreinte LFS.

| CSV | Reflet de la pierre | FPS moyens | GPU moyen (ms) | P99 image (ms) | Maximum (ms) | Hors budget |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 163205 | Oui | 161,33 | 5,875 | 8,019 | 15,45 | 49 / 8 606 |
| 163324 | Non | 163,60 | 5,742 | 7,690 | 490,05 | 31 / 8 739 |
| 163441 | Non | 170,06 | 5,601 | 6,576 | 13,49 | 5 / 9 071 |
| 163559 | Oui | 169,98 | 5,604 | 6,622 | 13,20 | 3 / 9 067 |

Avec le reflet, écarts GPU de +0,137 puis +0,006 ms sur 216 portions appariées. La fréquence des pointes ne suit pas le changement de matériau. Le plus gros blocage survient sans reflet, à X = 21,42 m au deuxième aller. Le fil de jeu atteint 507,07 ms à l’indice 5 093 juste avant la pointe de 490,05 ms à l’indice 5 094. Aucun de ces compteurs ne donne la cause du blocage. Conserver le matériau.

### Coût des reflets à l’écran le 25 décembre 2026

Même protocole, M_Lichen de babb524 sur les quatre séries. La dernière série précédente sert de premier témoin. Le réglage temporaire `r.SSR.Quality 0` coupe les reflets calculés à partir de l’image, indépendamment du Fresnel des rochers. Le réglage initial vaut 2.

| CSV | SSR | FPS moyens | GPU moyen (ms) | P99 image (ms) | Maximum (ms) | Hors budget |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 163559 | 2 | 169,98 | 5,604 | 6,622 | 13,20 | 3 / 9 067 |
| 163717 | 0 | 177,85 | 5,342 | 6,383 | 15,19 | 3 / 9 486 |
| 163834 | 2 | 170,01 | 5,603 | 6,633 | 13,35 | 4 / 9 070 |
| 163952 | 0 | 177,41 | 5,356 | 6,326 | 13,79 | 2 / 9 463 |

Sur chacune des deux comparaisons, les 216 portions appariées coûtent moins au GPU sans SSR. Économie moyenne de 0,262 puis 0,246 ms. Les cinq images hors budget sans SSR sont isolées. Les durées maximales restent supérieures à 8,33 ms.

Onze paires de vues à 45 Hz fixes au clavier simulé, captures 686 à 707. Écart absolu moyen de luminance codée entre 0,60 et 2,27 sur 255 selon le cadrage, hors des 55 premières lignes. Le vent et les particules varient aussi. La pierre reste lisible sur la vue de départ. Le réglage est limité au niveau Moyen des reflets, à réévaluer sur les surfaces humides.

Après redémarrage sans surcharge, SSR à 0 via le profil et résolution interne à 100 %. Au clavier simulé, CSV 164227, deux allers-retours en 53,33 s, 177,61 FPS moyens, GPU moyen 5,349 ms, P99 de 6,374 ms, maximum de 13,662 ms. Deux images isolées sur 9 472 dépassent le budget, dont une près d’une collecte mémoire. Pic mémoire physique du processus de 2 163,3 Mo et pic GPU local de 442,7 Mo selon le CSV. Le minimum de 120 FPS reste à atteindre.
