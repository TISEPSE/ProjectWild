# Journal de développement

[Accueil](../README.md) · [Feuille de route](Roadmap.md)

## 25 décembre 2026 — Santé et dégâts dans Amberwood

TSK-40. Envoi sur origin/main des 50 commits jusqu’à 3e2dce8 et des 133 objets LFS confirmé. Baptiste souhaite poursuivre sans attendre son essai. La santé est gérée côté autorité et affichée en bas à gauche dans la forêt. Valeurs de test de 100 PV et 20 dégâts par frappe. À zéro, le joueur reste mobile. Mort et réapparition à décider.

Compilation ProjectWildEditor Win64 Development réussie avec deux actions parallèles. Sous UnrealEditor-Cmd -game, Goblin conserve 100 PV après recul et obstacle puis vérifie 80 PV après un coup unique. Un personnage temporaire vérifie les dégâts négatifs, le plafonnement des dégâts aux PV restants et la limite à zéro. La rencontre utilise des positions pilotées. Traverse réussit ensuite l’aller-retour au stick simulé en 960 × 540.

Goblin et Traverse réussis aussi avec trajet au clavier simulé en 1280 × 720. Goblin seul rejoué avec -windowed -ForceRes en 1920 × 1080. Capture GoblinHealth00002 vérifiée à 80 PV. À vérifier séparément au clavier-souris physique, à la manette physique, en réseau et en version autonome. Aucune mesure des 120 FPS en combat.

## 25 décembre 2026 — Première rencontre dans Amberwood

MS-6, TSK-20. Baptiste souhaite passer au gameplay avant le bilan TSK-19, qui reste ouvert. Un gobelin provisoire à huit directions poursuit à vue et prépare un coup de massue esquivable. Déplacement libre, sans touche supplémentaire. OnStrike signale un coup réussi sans encore modifier la santé.

Compilation ProjectWildEditor Win64 Development réussie avec deux actions parallèles. Le premier réimport a provoqué une erreur dans la reconstruction du matériau. L’outil conserve désormais le matériau existant et le réimport a réussi. Le premier enchaînement des essais laissait le joueur hors du départ. Le test restaure désormais les positions et la vue.

ProjectWild.Forest.Goblin sous éditeur en jeu vérifie l’attente, la poursuite, le recul, un obstacle entre les personnages, un coup unique sur cible immobile et la fin de poursuite. Positions pilotées automatiquement. Clavier-souris physique et manette physique à essayer séparément. Version autonome, réseau et performances en combat à vérifier.

Nouvel enchaînement réussi en 960 × 540 sous UnrealEditor-Cmd -game. Goblin puis Traverse avec aller-retour au moulin au stick simulé. Capture GoblinWindup00002 vérifiée. Aucune mesure de performance sur cet essai.

## 25 décembre 2026 — Contre-jour du Scout dans Amberwood

TSK-39. Matériau masqué appliqué dans Unreal au Scout seul. Le reflet suit le soleil et la caméra sans calculer les ombres des arbres. Planche, ombre au sol et atelier inchangés. Aucun changement C++.

Contrôle après rechargement des 16 animations et analyse des masques des 48 poses. Traversée et cadence des pas réussies au clavier simulé avant et après. Parcours au stick simulé à 173,33 FPS de moyenne avec reflet sous éditeur. Voir PERFORMANCE.md.

ScoutSight a produit 13 paires de vues entre 10 et 30 m. L’arche masque le Scout à 15 et 29 m, le décor SM_Wayside à 26 m. Orbit réussi dans l’atelier avec son matériau initial. Vérifier le reflet en mouvement dans la forêt au clavier-souris physique puis à la manette physique. Version autonome à tester.

## 25 décembre 2026 — Collectes et intégrité des secteurs

Trois séries complètes de cinq allers-retours sous UnrealEditor, chacune avec deux collectes et onze contrôles du décor. Au clavier simulé, témoin réussi, recherche incrémentale en échec au moulin et autre essai interrompu avant la première collecte. Au stick simulé, témoin et regroupement incrémental réussis sans gain reproductible. Voir les [mesures](PERFORMANCE.md). Aucune variante appliquée au jeu. Essais physiques et autonomes à faire.

AnalyzeForest vérifie le retour final et propose `--forest-log` pour contrôler le chargement. Essais sur journaux réels et six cas invalides simulés. Les deux relevés en échec sont rejetés. Aucun changement C++.

## 25 décembre 2026 — Diagnostic du fil de jeu

Deux tests Traverse réussis avec Unreal Insights. Au clavier simulé, une pointe de 9,70 ms. Au stick simulé, une pointe de 9,59 ms. Toutes deux pendant le nettoyage mémoire. Le blocage de 490 ms ne se reproduit pas. Voir les [mesures et limites](PERFORMANCE.md). Essais physiques et autonomes toujours ouverts.

AnalyzeForestTrace détaille les chevauchements sur les cinq intervalles les plus longs. Vérifications sur événements synthétiques et sur les deux exports. Aucun changement de jeu ou de configuration. Feuille de route actualisée selon les réponses Q-1 et Q-3 du Hub.

## 25 décembre 2026 — Coût des reflets en forêt

Quatre séries croisées avec et sans le reflet des rochers. Matériau de babb524 conservé. Désactivation des reflets à l’écran sur le seul niveau Moyen des reflets. Aucun changement de carte, de C++ ou des profils supérieurs. AnalyzeForest recense les séries d’images lentes et les pics voisins. Vérification sur 1 022 suites synthétiques, un cas de décalage et deux relevés réels dont les anciens champs restent identiques.

Stride et Traverse réussis dans UnrealEditor en 1080p. Au stick simulé, gain GPU de 0,246 à 0,262 ms. Au clavier simulé, onze paires de vues puis 177,61 FPS moyens après redémarrage. Voir les [mesures](PERFORMANCE.md). La pointe de 490 ms sans reflet de pierre reste inexpliquée. Contrôler le fil de jeu, les périphériques physiques et la version autonome.

## 25 décembre 2026 — Reflet des rochers

Fresnel discret dans M_Lichen, sans émission ni nouvelle texture. Contrôle du graphe après rechargement réussi. Aucun changement de carte, de sprite ou de C++. Au clavier simulé, sur le rocher de gauche des vues 664 et 681, la luminance moyenne codée passe de 164,73 à 165,99 sur la zone claire et reste à 48,75 sur la face sombre. Ces petites zones ne représentent pas tous les angles de vue.

Stride et Traverse réussis. Au stick simulé, deux séries avec effet dépassent plus souvent le budget des 120 FPS que le témoin. Voir les [mesures](PERFORMANCE.md). Reflet en test, pointes à isoler. Périphériques physiques et version autonome à vérifier.

## 25 décembre 2026 — Lumière dans les chênes

Transmission sur les couronnes uniquement. Matériau opaque, sans texture supplémentaire. Rechargement, affectation aux quatre variantes, niveaux de détail et collisions vérifiés. Aucune modification de carte ni de C++.

Stride et Traverse réussis avant et après sous UnrealEditor. Au clavier simulé, les vues 659 et 664 montrent le dessous des couronnes plus lumineux au départ. Au stick simulé, 169,84 FPS moyens en 1080p après modification. Voir les [mesures](PERFORMANCE.md). La stabilité à 120 FPS, les périphériques physiques et la version autonome restent à vérifier.

## 25 décembre 2026 — Ombres du soleil

Filtre PCF 5 × 5 sur le profil Moyen. PCSS écarté après comparaison sur Amberwood. Aucun changement de carte, de C++ ou des autres profils. Six vues au clavier simulé par variante, trois relevés au stick simulé et un contrôle clavier après redémarrage. Stride et Traverse réussis dans UnrealEditor. Voir les [mesures](PERFORMANCE.md). Minimum de 120 FPS non tenu. Reste à vérifier la pointe à 21 m, le confort avec les périphériques physiques et la version autonome.

## 25 décembre 2026 — Mesure des passages sous l’arche

AnalyzeForest distingue la première image et les passages près de l’arche. Tests des bornes et du cas à une image réussis. Tous les champs antérieurs sont identiques sur trois CSV. Aucun réglage du jeu modifié.

Sous UnrealEditor en 1080p, premier essai clavier simulé en échec lors de la perte audio WASAPI. Relance réussie à 169,69 FPS moyens. Stick simulé réussi à 169,62 FPS moyens. Voir les [mesures](PERFORMANCE.md). La reprise du son après déconnexion, les périphériques physiques et la version autonome restent à vérifier.

## 25 décembre 2026 — Arche dégagée

Retrait des feuilles à la demande de Baptiste et ajout du relief local de la pierre. Après rechargement dans Unreal, 648 triangles retirés, 780 conservés, collision de section active. Aucun changement de carte. Même état aléatoire après génération sur 101 graines testées hors moteur.

Contrôles de scène, Stride et Traverse réussis. Clavier simulé pour les vues et stick simulé pour les mesures. 173,22 FPS moyens en 1080p sous UnrealEditor, deux images sur 9 238 hors budget. Restent la prise en main au clavier-souris et à la manette physique, la revue visuelle et le test autonome. Aucun changement C++.

## 25 décembre 2026 — Comparaison de la rugosité sur le même trajet

TSK-31 et TSK-18. Comparaison des deux matériaux historiques de dbc329f et des deux matériaux actuels de bb10087. Les deux versions proviennent du dépôt LFS. Le compteur, le son et le binaire restent identiques. Les empreintes des fichiers ont été contrôlées avant le changement et après restauration. Aucun changement de jeu conservé dans cette étape.

Ajout de [CompareForestRuns.py](../Tools/CompareForestRuns.py). Vérifications sur des CSV réels et sur des cas simulés de capture tronquée, trajet incomplet, matériel différent et nombre de boucles différent. L’autocomparaison donne un écart nul. Voir les [mesures GPU](PERFORMANCE.md). Essais au stick simulé uniquement. Aucun essai physique ni version autonome.

## 25 décembre 2026 — Compteur et première passe de rugosité

TSK-31. Ajout du compteur de FPS en haut à gauche sur le mode de jeu commun. Compilation ProjectWildEditor Win64 Development réussie avec deux actions parallèles. Le commandlet de finition a actualisé uniquement M_Lichen et M_OakBark. Aucun changement de carte, de géométrie ou de profil graphique.

Sur Amberwood en mode jeu séparé 1080p avec son, aller-retour au clavier simulé réussi avec cinq captures. La capture locale 619 montre le compteur à 164 FPS sur le fond sombre en haut à gauche. Aucun échec de compilation de matériau relevé dans ce lancement. Pour les essais au stick simulé sans capture, voir les [mesures](PERFORMANCE.md). Les contrôles physiques et la version Windows autonome restent à vérifier.

Les quatorze techniques demandées et les dépôts examinés figurent dans la [feuille de route](Roadmap.md). Aucune bibliothèque ajoutée. Le profil de cet essai applique r.ShadowQuality=3, r.BloomQuality=4 et r.VolumetricFog=0. La brume de hauteur et le brouillard volumétrique sont deux réglages distincts.

## 25 décembre 2026 — Premiers sons d’Amberwood

TSK-30. Après accord de Baptiste, intégration de trois enregistrements CC0 de Joseph Sardin. Les [sources et le traitement](ARCHITECTURE.md) sont documentés. Treize Sound Waves dans la carte de forêt, environ 4,95 Mo de ressources Unreal sur disque. Réouverture par commandlet réussie, une boucle stéréo et deux banques de six pas mono retrouvées.

Compilation ProjectWildEditor Win64 Development réussie avec deux actions parallèles. Stride vérifie la cadence à 45 et 120 Hz simulés, le silence à l’arrêt et en l’air, ainsi que les changements de position brusques. Clavier simulé à 45 Hz fixes, sprint et passage accroupi réussis. Un détour de 5,04 m vers la droite a déclenché Gravel6 puis Grass3 et Grass5 dans le mixeur. Stick simulé en temps réel, deux allers-retours réussis avec l’ambiance active. Voir les [mesures](PERFORMANCE.md).

L’extrait local `Saved/FieldAudio/AmberwoodPreview.wav` est un montage de 15 s des clips préparés, sans traitement du mixeur Unreal. Écoute humaine du raccord, équilibre des niveaux en jeu, périphériques physiques et version autonome encore à vérifier.

## 25 décembre 2026 — Ligne de vue et mesure à la manette

TSK-18. Deux allers-retours en temps réel avec le stick simulé après modification du rendu. 176,51 FPS moyens et deux dépassements du budget sur 9 414 images, au début et près du nettoyage mémoire. Voir les [mesures](PERFORMANCE.md). La version Windows autonome et les périphériques physiques restent à tester.

TSK-15. Ajout du [test de ligne de vue](ARCHITECTURE.md) et partage du profil du chemin avec le test des limites. Compilation ProjectWildEditor Win64 Development réussie avec deux actions parallèles. Boundaries réussi avec captures après le partage du profil. Deux séries ScoutSight réussies à 45 Hz fixes, chacune avec 13 paires en 1080p. Aucun changement de carte, de personnage ou de réglage dans cette étape.

Sur les deux séries, de 20 à 25 m inclus, 768 à 1 120 pixels changent au centre contre 0 à 1 dans le carré témoin. Le rayon central est libre. L’arche masque le centre à 15 m et de 27 à 30 m. À 26 m, le rayon rencontre SM_Wayside. À 30 m, 120 puis 122 pixels changent malgré l’obstacle central. Une occultation partielle reste possible. Ces résultats concernent le sentier dans le sens du retour avec une caméra orientée vers le Scout. Vérifier la lisibilité en déplacement libre et sur les pentes.

## 25 décembre 2026 — Fondu des herbes et lisibilité dans la forêt

Après accord de Baptiste, ajustement du matériau de l’herbe et de la teinte du Scout dans Amberwood via Unreal. Le fondu utilise une plage plus large et réduit le vent au loin. Le contrôle après rechargement retrouve la teinte prévue et les 889 instances. Aucun changement C++ dans cette étape.

TSK-11. En mode jeu séparé 1080p à 45 Hz fixes, 36 rotations réussies et 48 captures. Traversée avec sprint et accroupissement réussie au clavier simulé (35 captures), puis à la manette simulée (6 captures). La pente maximale théorique de la courbe de taille passe de 11,73 à 10,19 points de pourcentage par mètre pour une graine nulle. Cela ne garantit pas la disparition de toutes les apparitions tardives.

TSK-15. À X = 18,5 m vers le départ, dans la zone de 68 × 110 pixels à partir de (920, 610) qui contient le Scout, l’écart type de la luminosité pondérée des pixels passe de 38,30 à 41,21 sur 255. La zone adjacente à droite passe de 17,41 à 17,37. Captures locales 223 et 430. Le contraste interne augmente dans ce cadrage. La lecture en déplacement entre 20 et 30 m reste à apprécier. Voir les [mesures en temps réel](PERFORMANCE.md).

## 25 décembre 2026 — Inspection de la forêt et du Scout

TSK-11. Sur Amberwood en 1080p à 45 Hz fixes le 24, 48 captures sur douze demi-tours aux limites exactes. Dans les deux bandes latérales de 800 × 500 pixels (lignes 500 à 999), la différence de surface verte entre les captures 1 et 15 ne dépasse pas 389 pixels par bande (vert supérieur ou égal aux canaux rouge et bleu augmentés de 12). Près du départ, le Scout animé explique une forte différence au centre. Au retour en sprint, le pilier de l’arche masque progressivement le côté gauche. Aucun grand groupe de végétation apparu brutalement repéré sur les vues examinées. Ces observations ne suffisent pas à exclure une touffe isolée, un scintillement ou un changement de détail pendant une rotation libre.

Le premier parcours clavier simulé a réussi. Le premier parcours au stick simulé a échoué au contrôle de marche accroupie près des racines. Le 25, neutralisation explicite du stick pendant la pause du test et ajout de relevés. Aucun changement des commandes de jeu. Compilation ProjectWildEditor Win64 Development réussie avec deux actions parallèles. À 45 Hz fixes, succès séparés au clavier puis au stick simulés, 35 captures par parcours. Arrêt debout et accroupi à X = 2,814 m et Y = −0,551 m dans les deux cas. Les 30 positions longitudinales en sprint correspondent au millimètre enregistré.

Sur L_Movement à 60 Hz fixes sans rendu, le test de mouvement a réussi. Freinage de 14,61 cm au clavier et au stick simulés. Sur L_Directions, test Orbit réussi. TSK-15. Les 48 poses de la planche du Scout occupent 48 lignes en hauteur. À 95° de champ horizontal, sa hauteur projetée en 1080p passe de 66 à 44 pixels entre 20 et 30 m. Vérifier la lisibilité sur fond de forêt en mouvement et les appuis sur pente. Aucune mesure de FPS, aucun essai physique ni version autonome dans cette série.

À 120 Hz fixes, nouveau passage réussi au stick simulé puis au clavier simulé. Les deux postures ont été observées à X = 2,771 m et Y = −0,542 m avec chaque commande. Cette cadence imposée teste la simulation, sans garantir 120 FPS.

## 24 décembre 2026 — Limites du sous-bois et essais prolongés

TSK-29. Ajout du test isolé `ProjectWild.Forest.Boundaries`. Compilation ProjectWildEditor Win64 Development réussie avec deux actions parallèles. En mode jeu séparé 1080p, la caméra a réussi les 36 rotations à 45 Hz fixes puis les 36 en temps réel. Aucun changement de secteur visible en pivotant. La marge théorique documentée est corrigée à 4 m pour les herbes. Aucun changement de jeu ou de réglage.

TSK-18. Six allers-retours au stick simulé avec Insights (24 images hors budget), puis six au clavier simulé sans Insights (4 images hors budget). Les anciens gels restent inexpliqués. Voir les [mesures](PERFORMANCE.md). L’analyseur accepte une plage en secondes. Vérifications sur export réel et données synthétiques, dont plages invalides et chronologie interrompue.

À vérifier en jeu au clavier-souris et à la manette physiques, le fondu des touffes en sprint et les rotations libres. Le minimum de 120 FPS reste à mesurer sur la version Windows autonome.

## 24 décembre 2026 — Contrôle des secteurs et reconnexion au Hub

Accès au Hub rétabli via Tailscale. Reprise des mises à jour en attente du 24 décembre sur AIW-2, TSK-11, TSK-18, TSK-23 et les documents techniques. Les anciennes mentions d’indisponibilité ci-dessous décrivent les sessions précédentes.

Le test de traversée contrôle désormais les secteurs chargés et visibles à chaque passage. Compilation ProjectWildEditor Win64 Development réussie avec deux actions parallèles. En mode jeu séparé 1080p sans Python à 45 Hz fixes, trois allers-retours réussis au clavier simulé et trois au stick simulé. Ces essais ne mesurent pas les performances.

En réactivant uniquement pour le contrôle négatif les réglages incrémentaux du relevé 222110, le test signale correctement les secteurs 7 et 8 manquants au troisième passage au moulin, avec cinq secteurs chargés au lieu de sept. Le personnage termine le trajet mais le test échoue comme prévu. Écarter le relevé 225539 des comparaisons de performance. Les réglages de jeu restent inchangés.

## 24 décembre 2026 — Réduction des pointes de nettoyage en mode jeu

Trois séries de cinq allers-retours au clavier simulé. Le lancement sans Python réduit la plus longue image proche des collectes de 26,65 à 9,47 ms. La [variante incrémentale](PERFORMANCE.md) est écartée pour des problèmes de chargement. Le guide recommande désormais `-DisablePython` uniquement pour jouer depuis l’éditeur. Forêt rouverte en 1080p avec ce paramètre vérifié. Aucun réglage moteur permanent modifié. Pas de nouvelle mesure à la manette ou dans un paquet Windows.

L’analyse CSV mesure désormais les intervalles et les pics proches des collectes. Vérification sur les trois séries précédentes et sur des marqueurs synthétiques, y compris les paires incomplètes. Hub toujours inaccessible, synchroniser TSK-23, TEC-2, TEC-4, TEC-5 et TEC-6 à la reconnexion.

## 24 décembre 2026 — Douze allers-retours sur le sous-bois allégé

Avec l’accord de Baptiste, fermeture de la partie puis réouverture au départ en 1080p après quatre tests réussis de trois boucles en mode jeu séparé. Clavier et stick simulés, contrôle clavier sans Python pour une seule session, puis trace Unreal Insights au stick. Les [mesures](PERFORMANCE.md) distinguent la collecte récurrente vers 51 s du gel de 453,95 ms observé une fois. Aucun changement de configuration ni paquet Windows. Hub inaccessible, synchroniser TSK-23, TEC-2, TEC-5 et TEC-6 à la reconnexion.

## 24 décembre 2026 — Analyse par sens de déplacement

Analyse hors ligne pendant la partie de Baptiste. Les [14 images hors budget](PERFORMANCE.md) se trouvent à l’aller. Les totaux par mètre et par sens concordent avec les compteurs de chacune des 11 boucles de cinq captures complètes. La capture interrompue au troisième aller reste rejetée avec la position et la durée de l’arrêt. Aucune modification du jeu ni nouvelle mesure en parallèle. Hub indisponible, synchroniser TSK-11, TSK-23, TEC-2, TEC-5 et TEC-6 à la reconnexion.

## 24 décembre 2026 — Demi-tours dans le sous-bois allégé

Reprise sur `50026c1` sans réintroduire les plantes retirées. Traversée de la forêt en mode jeu séparé réussie au clavier simulé puis au stick simulé, six secteurs au départ, sept au moulin et six au retour. Arrêt après 10 cm et 15,4 cm respectivement. Voir les [mesures 1080p](PERFORMANCE.md). Chargement de L_Amberwood confirmé pour l’essai manuel. L’aspect en mouvement et les périphériques physiques restent à vérifier.

Hub indisponible. Synchroniser ces résultats dans TSK-11 et les documents TEC-2, TEC-5 et TEC-6 à la reconnexion.

## 19 décembre 2026 — Suppression des fichiers de fougère et de noisetier

Avec l’accord de Baptiste, `SM_Fern`, `M_Fern`, `SM_Hazel` et `M_Hazel` sont supprimés par l’outil Unreal après contrôle de l’absence de références. `BuildAmberwood.py` ne génère et ne place plus ni fougère ni noisetier, `AmberwoodLight.py` ne crée plus que le matériau de l’herbe et `StreamAmberwood.py` perd `-HazelOnly`, `-RemovePlants` et `-CheckRemoved`. La fonction de feuille réutilisée par `FinishAmberwood.py` devient `broad_leaf`. `Tools/ThinMillHedge.py`, propre aux noisetiers du moulin, est supprimé. Le test de traversée perd `-CheckShrubs`. Une reconstruction depuis une carte vierge donnerait une répartition aléatoire de l’herbe différente de la carte versionnée.

Compilation ProjectWildEditor Win64 Development réussie avec deux actions parallèles. `-CheckVisibility` (889 touffes) et `-CheckAmberwood` réussis, sans référence manquante. Dans UnrealEditor-Cmd, traversée avec inspection à 45 Hz fixes et `ProjectWild.Player.Movement` à 60 Hz fixes réussis. Forêt relancée en mode jeu séparé pour Baptiste. Aucune mesure de FPS.

## 19 décembre 2026 — Forêt sans noisetiers

Après le dégagement du sentier, Baptiste trouve encore les noisetiers gênants et demande leur retrait complet. `-RemovePlants` retire les 185 noisetiers restants et remplace `-RemoveFerns`, `-ClearTrail` et leurs contrôles. Le sous-niveau 8 ne contenait que des noisetiers et reste vide, le contrôle l’accepte. `-CheckRemoved` réussi, `-CheckVisibility` retrouve 889 touffes d’herbe. Traversée avec inspection réussie dans UnrealEditor-Cmd à 45 Hz fixes, 6, 7 puis 6 secteurs. Aucune mesure de FPS. Forêt relancée en mode jeu séparé pour Baptiste. Les deux éléments ProjectWild du Bureau étaient des raccourcis déjà retirés.

## 19 décembre 2026 — Sentier dégagé et fin des paquets d’essai

Sur NoFern01, les plantes que Baptiste trouvait gênantes étaient les noisetiers. Il choisit de dégager le sentier. `-ClearTrail` retire les 88 noisetiers dont le pied est à moins de 6 m du milieu du chemin. Il en reste 185, les plus grands à environ 2,5 m du bord. La conversion depuis une carte vierge applique la même bande. Herbes, chênes et rochers inchangés.

`-CheckTrail` ne trouve plus aucun noisetier dans la bande, `-CheckVisibility` retrouve 1 074 plantes. UnrealEditor-Cmd à 45 Hz fixes, traversée avec inspection réussie, aller-retour avec `-CheckShrubs` réussi. Les deux options réunies dans un même essai échouent sur le passage accroupi près des racines. Aucune mesure de FPS.

À la demande de Baptiste, plus de paquet Windows à chaque essai. Les onze paquets de `Saved/Packages` et la copie de `Saved/StagedBuilds/Windows` sont supprimés, environ 11,8 Go. La forêt est lancée en mode jeu séparé depuis l’éditeur pour son essai. La manette Xbox 360 virtuelle de Steam Input est présente.

## 19 décembre 2026 — Forêt sans fougères

Baptiste n’aime pas traverser les fougères et demande leur retrait. `-RemoveFerns` retire le groupe de 138 fougères de `L_Amberwood`. La conversion depuis une carte vierge les écarte désormais. Les ajouts de scripts liés aux fougères depuis `eb9b9de` sont retirés. `SM_Fern` et `M_Fern` restent dans le dépôt sans être utilisés, leur suppression demande l’accord de Baptiste. Baptiste a supprimé les pages de comparaison HTML. Les liens qui y menaient sont retirés des documents.

`-CheckFerns` et `-CheckVisibility` réussis, `PW_NO_FERNS` et `PW_VERIFIED 1162`. Traversée clavier simulé avec inspection réussie dans UnrealEditor-Cmd à 45 Hz fixes, 6, 7 puis 6 secteurs. Paquet Windows Development `Saved/Packages/NoFern01/Windows` créé en 67 s. Aucune mesure de FPS. À juger en jeu au clavier-souris et à la manette via Steam Input.

## 19 décembre 2026 — Fougères lointaines et commandes manette

Avec l’accord de Baptiste, les 138 fougères quittent les huit sous-niveaux qui les portaient et forment un groupe unique dans `L_Amberwood`. Fondu tramé entre 50 et 62 m nominaux, environ 40 à 50 m avec `sg.ViewDistanceQuality=2`, au lieu de 21 à 29 m. Leur affichage ne dépend plus du chargement des secteurs. Herbes et noisetiers inchangés.

Baptiste a essayé la DualSense via Steam Input et trouve l’axe vertical du stick droit inversé. Avec une entrée XInput simulée, le stick vers le haut levait déjà la vue. L’inversion ressentie vient probablement de la traduction Steam. À sa demande, `bInvertStickPitch` inverse l’axe vertical du stick, réglage par défaut actif. Il demande aussi un sprint à bascule. Le clic du stick gauche active ou coupe le sprint, qui s’arrête quand le stick gauche revient au centre. Maj gauche reste à maintenir au clavier.

Compilation ProjectWildEditor Win64 Development réussie avec deux actions parallèles. `-FernPersistent` puis `-CheckVisibility` réussis, `PW_FERNS 138` et `PW_VERIFIED 1162`. UnrealEditor-Cmd en mode jeu, `ProjectWild.Player.Movement` réussi à 60 Hz fixes, stick vers le haut à -35,3° avec l’inversion. Traversée de la forêt au stick simulé avec inspection réussie à 45 Hz fixes, sprint à bascule contrôlé sous l’arche dans les deux sens, 6, 7 puis 6 secteurs.

Paquet Windows Development `Saved/Packages/Fern02/Windows` créé en 137 s. Deux essais de `Movement` dans le paquet ont échoué sur des contrôles différents (lacet souris et stick, puis montée au clavier et bordure), alors qu’une manette Xbox 360 virtuelle de Steam était branchée. Le paquet lit XInput même fenêtre masquée. Refaire ces essais manette débranchée. Aucune mesure de FPS. Juger les fougères en sprint, puis le stick et le sprint à la manette physique.

## 19 décembre 2026 — Retour sur Fern01

Au clavier-souris, Baptiste voit encore les fougères apparaître en sprint. Avec `sg.ViewDistanceQuality=2`, le fondu nominal de 26,5 à 36,5 m se joue vers 21 à 29 m, traversé en environ une seconde à 7,5 m/s. Correction proposée, en attente d’accord. La manette DualSense branchée en USB n’est pas reconnue, le jeu ne lit que les manettes XInput. Essai proposé avec Steam Input, sans changement du jeu. La prise en charge native reste à décider.

## 19 décembre 2026 — Fougères sans croissance en approche

Avec l’accord de Baptiste, les fougères quittent le matériau des herbes. `M_Fern` conserve leur taille et les efface par un fondu tramé entre 26,5 et 36,5 m, avec un décalage stable par instance. `SM_Fern` reçoit trois niveaux de détail générés par Geometry Script, de 888, 576 et 360 triangles, avec les mêmes douze frondes et les mêmes pointes. Seuls les détails internes changent avec la distance. Les herbes et les noisetiers sont inchangés.

Contrôle Unreal `-CheckFerns` réussi, 138 fougères, seuils 1,0, 0,22 et 0,11, matériau à fondu tramé. Paquet Windows Development `Saved/Packages/Fern01/Windows` créé en 103 s. Traversée aller-retour avec captures réussie, 6, 7 puis 6 secteurs chargés. Aucune mesure de FPS sur ce paquet. Juger l’approche à pied et en sprint, puis les demi-tours, au clavier-souris et à la manette physiques. TSK-11 et TSK-18 synchronisés après reconnexion du Hub. Raccourcis `Amberwood`, `Directions` et `Movement` créés dans le paquet, plus un raccourci de la forêt sur le Bureau. Forêt lancée en fenêtre 1080p pour l’essai de Baptiste, fenêtre réactive.

## 19 décembre 2026 — Fougères visibles en approche

Baptiste voit encore apparaître les fougères en avançant dans AmberWood03. Les fougères partagent avec les herbes la réduction autour du pied en fonction de la distance. En approche, les feuilles reprennent leur taille, ce qui peut rendre la transition visible. Le contrôle du code ne suffit pas à exclure une coupure de rendu. Tester après accord une silhouette stable à distance sur les fougères seules, en marche et en sprint. Retour à synchroniser avec TSK-11 et TEC-6 dès reconnexion du Hub.

## 19 décembre 2026 — Essai manuel d’AmberWood03

À la demande de Baptiste, ne plus créer de pages de comparaison. Lancement de la forêt en 1080p confirmé sur le paquet Windows issu de `fffd05e`. Vérifier en jeu la rotation rapide et la montée vers le moulin. Le rapprochement des mesures et du journal D3D12 est consigné dans PERFORMANCE.md. Hub toujours inaccessible, ajouter ce résultat à TSK-11 et aux documents lors de la reconnexion.

## 19 décembre 2026 — Portée et textures d’Amberwood

Baptiste signale encore des apparitions dans AmberFade01 et demande une portée supérieure, des demi-tours plus réactifs et des arbres et rochers pixelisés. Les matériaux de l’écorce, des couronnes et des rochers utilisent la grille du sentier. Les captures comparatives proviennent des versions Windows AmberFade01 et AmberWood02. Les contrôles Unreal ont retrouvé 1 300 plantes et 164 rochers. La portée nominale des herbes passe de 28,5 à 35,5 m, celle des noisetiers de 30 à 36,5 m et celle des rochers de 38 à 62 m. Le chargement anticipe désormais sur 39,5 m de chaque côté des secteurs. La marge de 48 pixels sur quatre images pour les objets nouvellement retestés s’applique à toutes les cartes.

AmberWood02 a réussi la traversée clavier. L’inspection et le profilage manette simulée ont échoué sur la vérification des secteurs au retour, cinq au lieu de six. AmberWood03 maintient le stick simulé à zéro pendant la seconde de contrôle et journalise le déplacement après relâchement. Aucun réglage du personnage modifié. Compilation ProjectWildEditor Win64 Development réussie avec deux actions parallèles et paquet Windows Development créé.

Clavier simulé et stick simulé réussis, avec six secteurs au départ, sept au moulin et six au retour. Arrêt après 9,7 cm au clavier et 11,9 à 13,3 cm au stick. Inspection séparée au stick réussie avec accroupissement et sprint. Les [mesures Windows](PERFORMANCE.md) montrent des saccades au premier passage et sept images au-delà du budget sur 8 511 à chaud. La réapparition des plantes en rotation reste à juger au clavier-souris et à la manette physiques.

Hub indisponible après le premier retour sur AmberFade01. À synchroniser dès reconnexion dans TSK-11 et TEC-2, TEC-4, TEC-5, TEC-6 avec le commit local, le comparatif, les résultats et les contrôles restants.

## 19 décembre 2026 — Transitions de végétation dans Amberwood

Baptiste valide provisoirement le rendu et autorise la correction des apparitions devant le joueur. Les transitions des herbes et fougères passent de 6 à 14 m de largeur nominale, avec décalage par instance. Les noisetiers et les chênes utilisent un fondu entre niveaux de détail. Les volumes passent de 37 à 34 m de marge de chaque côté. Le déchargement suit la position pour préserver les demi-tours. La cause exacte des apparitions de chênes reste à confirmer.

Génération Unreal sans erreur ni avertissement. Paquet Windows Development `Saved/Packages/AmberFade01/Windows` créé. Traversée automatisée réussie avant et après. Les cinq paires de captures montrent une bordure proche du rendu précédent. Au départ, au moulin et au retour, les deux versions chargent respectivement 5, 6 et 5 secteurs sur 9. Ces points de contrôle ne démontrent aucun gain de mémoire.

Le contrôle Unreal `-CheckVisibility` retrouve 1 300 plantes après la retouche de la haie et vérifie les distances des 41 groupes, les volumes et les matériaux à fondu. Clavier simulé 166,10 FPS moyens, stick simulé 170,30 FPS. Deux dépassements du budget sur 17 941 images, au démarrage des mesures. Vérifier les apparitions à pied et en sprint, puis les demi-tours au clavier-souris et à la manette physiques.

## 19 décembre 2026 — Déplacement et marche du Scout

- **TSK-14 et TSK-28 · b8fade3**. Huit Flipbooks de marche corrigés dans Unreal. Comparer les appuis du Scout. Les illustrations et les animations de repos sont conservées. La caméra d’accroupissement, le freinage et les petites rotations au stick ont été ajustés sans modifier les commandes, les vitesses de pointe ou le champ de vision.
- **Éditeur**. Compilation Win64 Development avec deux actions parallèles. UnrealEditor-Cmd en mode jeu a vérifié l’ordre des poses, la cadence, les huit orientations, la continuité de phase et l’ancrage sur une pente de 15°. Le contrôle géométrique des deux pieds, dans les deux sens et sous les huit angles centraux, porte sur les poses clés.
- **Simulation**. Le premier test d’arrêt cumulait le dernier mouvement du stick et son relâchement sur la même image. Après correction du test, le freinage depuis 4,5 m/s mesure 14,61 cm à 60 Hz fixes et 16,73 cm à 120 Hz fixes, pour chaque commande. La rotation à 40 % du stick droit sur environ un quart de seconde atteint respectivement 8,12° et 8,41°. Ces pas fixes servent au test fonctionnel.
- **Windows autonome**. BuildCookRun réussi après reconnexion automatique au stockage local Zen. Les trois cartes passent les tests Movement, Orbit et Traverse. Arrêt depuis la marche en 17,70 cm au clavier simulé et 17,71 cm au stick simulé. Les sauts, le sprint, la caméra intermédiaire dans les deux modes, le plafond bas et la reprise de la posture debout sont contrôlés. Les [mesures de fluidité](PERFORMANCE.md) sont séparées des captures.
- **À vérifier en main**. Confort au clavier-souris et à la manette, marche de trois quarts à l’aller et au retour, pente irrégulière et lisibilité à distance. Le premier ennemi reste à définir après ce bilan.

## 19 décembre 2026 — Visibilité, multijoueur et nuit

- **TSK-27**. [Comparaison Windows](PERFORMANCE.md) de quatre séries de deux allers-retours sur le paquet 217d400. Clavier simulé, 15 puis 10 dépassements du budget avec une puis deux images. Stick simulé, 5 dépassements dans chaque série. Onze paires de vues contrôlées séparément. La rotation libre et les périphériques physiques restent à tester.
- **Résultat**. Valeur initiale confirmée au redémarrage. Aucun réglage persistant, changement de code, lancement éditeur ou compilation.
- **Périmètre**. Baptiste demande le multijoueur et un cycle jour-nuit avec des créatures plus agressives la nuit. Ses réponses Q-4, Q-6 et Q-7 précisent les menaces et l’objectif partagé. [Conception du jeu](GAME_DESIGN.md) actualisée. ADR-6 et ADR-7 sont proposées dans le Hub. Aucun système réseau, cycle ou comportement nocturne développé ou testé.

## 19 décembre 2026 — Ralentissements du deuxième aller

- **TSK-23**. Six lancements de la version Windows Development `217d400`. Douze allers-retours réussis avec vérification des collisions et des secteurs. Aucune modification du jeu, du moteur ni des réglages. Aucune compilation ou session éditeur.
- **Clavier simulé**. Trois séries entre 168,05 et 168,58 FPS. **Stick simulé**. Trois séries entre 168,81 et 169,47 FPS. Le clavier-souris et la manette physiques restent à tester.
- **Résultats**. [74 intervalles au-delà du budget](PERFORMANCE.md) sur 54 040. Une partie des ralentissements coïncide avec l’attente des résultats d’occlusion du GPU. Aucun dépassement à proximité immédiate des ajouts et retraits de niveaux observés. Cause unique non établie.
- **Outillage**. [Analyse des traces et des passages CSV](ARCHITECTURE.md). Vérifications synthétiques, reprise des anciens CSV et contrôle des six traces. Proposer un essai réversible, sans changer le rendu de référence.

## 19 décembre 2026 — Pistes pour la végétation

- **Q-2 et Q-5**. Baptiste envisage une végétation 3D au pixel art fin et demande quels outils pourraient répartir les plantes autour des chemins. Les deux pistes restent à valider séparément.
- **Vérifications documentaires**. Le journal de la traversée confirme le chargement du module PCG. `Tools/BuildAmberwood.py` produit le sol sous forme de maillage. D’après la documentation Epic, Landscape Grass nécessite un terrain Landscape. Une courbe pourrait guider PCG dans Amberwood et réserver une bande libre le long du chemin et des clôtures.
- **Périmètre**. Documentation uniquement. Aucun changement de jeu, lancement, test de périphérique ou nouveau relevé de performances.

## 19 décembre 2026 — Clôture droite du moulin

- **TSK-26 · 217d400**. Avec l’accord de Baptiste, deux des sept noisetiers en bordure droite ont été retirés et deux autres réduits dans le secteur 5. Comparer à 38 m. Les arbres, le fond boisé, les herbes, les collisions et les réglages graphiques sont inchangés.
- **Unreal**. Relecture du sous-niveau réussie, 34 noisetiers sans collision. Traversée aller-retour réussie avec UnrealEditor-Cmd et cinq captures 1080p à pas fixe. Le comparateur propose cinq choix testés par script. Aucune modification C++.
- **Windows Development**. BuildCookRun réussi. Le SDK d’intégration de Visual Studio est signalé absent. Lancement de la forêt et traversées réussis, avec cinq ou six secteurs chargés sur neuf aux points de contrôle. [Mesures](PERFORMANCE.md) distinctes des captures.
- **Clavier simulé**. Deux séries de trois allers-retours à 162,60 et 160,81 FPS. Ancien paquet rejoué à 160,97 FPS. **Stick simulé**. Trois allers-retours à 166,02 FPS. Les pointes dépassent 8,33 ms dans chaque série.
- **À vérifier**. Rendu de la clôture en mouvement avec Baptiste (TSK-11), clavier-souris physique (TSK-9), manette physique (TSK-10) et origine des ralentissements (TSK-23).

## 19 décembre 2026 — Du sous-bois au moulin

- **TSK-25**. Baptiste retient la direction visuelle de l’arche. Le commit `f684f75` étend le [rendu](ART_DIRECTION.md) au sentier, aux clôtures, aux lanternes et au moulin avec les ressources existantes. Aucun changement de maillage, de collision, de commande ou de configuration globale.
- **Racines**. Sur la pente derrière le moulin, les neuf extrémités de racines du chêne situé près de X = 72 m et Y = 1,82 m ont été comparées à la surface reconstruite avec la graine 8721. Le point le plus haut de chaque extrémité reste sous la surface, avec une profondeur minimale de 6,5 cm. La teinte locale de la mousse renforce le contact sans déplacer l’arbre.
- **Éditeur**. Deux applications du script Unreal et deux allers-retours réussis au clavier simulé à pas fixe. Contrôle du niveau après rechargement. Comparateur Du Scout au moulin vérifié par script avec quatre paires de captures en 1080p.
- **Windows**. Win64 Development sous UE 5.8.4. BuildCookRun réussi en 79,70 s avec deux actions parallèles demandées. Avertissement d’intégration Visual Studio. Cuisson de 620 paquets sans erreur ni avertissement. Lancement par la commande du raccourci avec options de test, aller-retour en 26,65 s. Témoin `f09e8cd` conservé. Aucune modification C++.
- **Essais chronométrés**. Trois allers-retours au clavier simulé et trois au stick simulé. Voir les [mesures Windows](PERFORMANCE.md). Le minimum de 120 FPS reste à atteindre. Tester ensuite la montée et le retour avec clavier-souris et manette physiques.

## 19 décembre 2026 — Variante jouable de l’arche

- **TSK-24**. Essai autorisé par Baptiste, commit `f09e8cd`. [Matériaux et éclairage](ARCHITECTURE.md) locaux appliqués par Unreal, sans changement du contrôleur, des maillages ni des réglages globaux. Réutilisation de la texture du projet. Le deuxième essai atténue le damier de terre et l’éclairage du pilier droit.
- **Éditeur**. Trois allers-retours à pas fixe au clavier simulé, témoin puis deux variantes successives. Rechargement de la carte finale et contrôle des matériaux, de la zone d’ombre et des lumières réussis. Comparaison interactive à cadrage identique avec quatre images sous Git LFS. Commandes du comparateur testées par script.
- **Windows**. BuildCookRun réussi en 37,36 s. Avertissement d’intégration Visual Studio. Cuisson de 619 paquets sans erreur ni avertissement. Lancement vérifié avec la commande du raccourci et des options d’automatisation. Témoin `e00273c` conservé. Aucune modification des sources C++.
- **Clavier simulé**. Aller-retour de contrôle puis deux séries chronométrées de trois boucles sur la variante. Trois boucles de contrôle sur le témoin.
- **Stick simulé**. Trois allers-retours chronométrés sur la variante. [Résultats Windows](PERFORMANCE.md) séparés des captures. Les tests de collision et de changement des secteurs passent. Le minimum de 120 FPS reste à atteindre.
- **À vérifier avec Baptiste**. Clavier-souris et manette physiques, scintillement de la terre, lisibilité du Scout et confort de la transition vers la clairière. Aucun déploiement de ce style hors de la zone d’essai.

## 19 décembre 2026 — Référence Guns ’n Goblins

Baptiste a précisé l’importance de cette inspiration, déjà citée dans le document de conception. Consultation de la fiche Steam et de dix captures. Les [observations et la comparaison proposée](ART_DIRECTION.md) sont consignées dans le Hub sous ART-3. La traversée reste prioritaire. Aucun changement de jeu, aucune ressource externe importée et aucun nouveau test Unreal.

## 19 décembre 2026 — Premier paquet Windows autonome

- **Compilation et cuisson (TSK-17)**. UE 5.8.4, Win64 Development, sources `e00273c`, deux actions parallèles. Avertissements de version MSVC, d’intégration Visual Studio et C4864 dans le moteur. Cuisson de 617 paquets en anglais sans erreur ni avertissement. BuildCookRun réussi en 215,44 s. Archive locale d’environ 920 Mio avec symboles. Aucun réglage du jeu modifié.
- **Lancement**. Six exécutions réussies hors éditeur, dont une par le lanceur avec les arguments du [raccourci local](../README.md) et les options de test. Vérification des journaux, de la carte chargée et du résultat d’automatisation. [Outil de répétition](../Tools/TestWindows.ps1).
- **Fonctionnel**. Sur L_Movement, clavier-souris simulé et manette simulée réussissent notamment le saut, le sprint et l’accroupissement. Huit vues vérifiées sur L_Directions. Le défaut visuel de marche de trois quarts reste à examiner. Sur L_Amberwood, tests des troncs, du feuillage et des secteurs réussis. Cinq secteurs au départ, six au moulin puis cinq au retour. Une [capture Windows](Amberwood/WindowsArche.png) conservée dans la galerie, hors chronométrage.
- **Performance (TSK-18)**. Six allers-retours au clavier simulé puis six au stick simulé, sans perte de contact au sol. Respectivement 10 et 7 images au-delà de 8,33 ms. [Mesures Windows](PERFORMANCE.md) distinctes des essais dans l’éditeur. Minimum de 120 FPS non tenu. Clavier-souris et manette physiques non testés.
- **Suite (TSK-23)**. Examiner les pics du deuxième aller, notamment les attentes du fil de rendu et le coût de la mesure. Aucun changement de gameplay ou de rendu.

## 19 décembre 2026 — Origine des messages de démarrage et temps de collecte

- **TSK-13**. Les 20 messages en français viennent de trois [tests internes Unreal](ARCHITECTURE.md). Même résultat sur Entry et Amberwood. Sur Amberwood les trois réussissent en anglais et les contrôles de carte sont propres dans les deux langues. Les messages persistent en français. Le premier processus de diagnostic sur Entry a nécessité une fermeture forcée après le contrôle. Les deux essais sur Amberwood se sont fermés normalement.
- **TSK-22**. Ajout de `--insights` à `Tools/AnalyzeForest.py`. [Comparaison CPU](PERFORMANCE.md) de deux séries réussies de trois allers-retours en 1080p sous l’éditeur. Collecte de 24,201 ms avec Python dont 9,626 ms dans Python, puis 7,054 ms sans Python. Les traces ne permettent pas d’étudier les allocations.
- **Clavier simulé**. Un autre essai sans Python a expiré après immobilisation au troisième aller. Série exclue. Le pic de 597,61 ms du 18 décembre reste à reproduire.
- **Manette**. Aucun nouvel essai. Clavier-souris et manette physiques restent à tester.
- Aucun changement du jeu, du moteur ou de la configuration. Aucune recompilation C++. Prochain contrôle proposé sur une version Windows autonome, avant de conclure sur les 120 FPS minimum.

## 18 décembre 2026 — Inspection et endurance dans Amberwood

Tâches `TSK-11` et `TSK-12` du jalon `MS-5`. Extension de `ProjectWild.Forest.Traverse` dans les tests de développement. Ajout du [traitement des CSV](../Tools/AnalyzeForest.py) et d’une galerie locale avec dix captures originales suivies par LFS. Aucun changement de gameplay, de décor ni de réglage graphique.

Compilation ProjectWildEditor Win64 Development réussie avec deux actions parallèles pour les boucles puis pour l’inspection. Avertissements de version MSVC et d’intégration Visual Studio. Les cinq lancements dans UnrealEditor-Cmd en mode jeu ont terminé avec succès. Les tests de collision sont passés et le temps hors du sol est nul. Le trajet ramène les cinq secteurs du départ après les six du moulin.

- Clavier simulé en 1080p, six allers-retours à 172,31 FPS puis trois à 176,23 FPS en moyenne. Inspection séparée réussie à pas fixe avec changement de posture et sprint dans les deux sens.
- Stick et boutons simulés, trois allers-retours à 178 FPS en moyenne en 1080p. Même inspection réussie à pas fixe.

La [mesure](PERFORMANCE.md) ne valide pas les 120 FPS minimum. Les pics proches des collectes se reproduisent. La pointe de 597,61 ms au retour ne se reproduit pas au même endroit sur les onze autres passages. À approfondir avec une trace CPU. Les [défauts visuels](ART_DIRECTION.md) restent à examiner en mouvement. Essais physiques et version Windows autonome à faire.

## 18 décembre 2026 — Suivi dans ProjectWild Hub

À la demande de Baptiste, le Hub devient le point de départ des sessions. Les sources, les ressources Unreal, les captures et les mesures brutes restent sur le poste de développement. La reprise s’appuie sur la fiche `AIW-2`, les jalons et les documents versionnés. Le dernier changement du jeu à cette date est `f0edad0`.

Les étapes 1 à 20 sont regroupées dans les tâches `TSK-1` à `TSK-8`. Le jalon actif `MS-5` donne la priorité aux essais physiques au clavier-souris (`TSK-9`) et à la manette (`TSK-10`), à la revue visuelle (`TSK-11`) et à l’analyse des ralentissements (`TSK-12`). Les questions ouvertes sont séparées des travaux réalisés. Les cinq transcriptions du registre local, `ADR-1` à `ADR-5`, restent des propositions dans le Hub jusqu’à validation par Baptiste.

Connexion et lecture du Hub vérifiées depuis Codex. Les deux brouillons préexistants ont été conservés. Travail documentaire uniquement, sans nouvelle compilation, modification du jeu ni mesure de performances.

## 18 décembre 2026 — Finitions low poly du sentier

Création d’une texture de masques originale dans Blender 5.3 et de quatre matériaux Unreal pour le sol, les pierres, l’écorce et les couronnes. Les quatre chênes conservent leurs emplacements. Leurs silhouettes, les attaches des feuilles et les racines ont été retravaillées avec Geometry Script. Le maillage de bord de chemin compte 18 497 triangles avec galets, brindilles, feuilles et petites fleurs. Aucun changement de code C++ ni de commandes.

Le premier essai visuel montrait une mousse étirée sur certaines faces des rochers. La projection utilise désormais la normale des faces. Le premier aller-retour à pas fixe au stick simulé a vérifié la traversée et les collisions des quatre chênes, dont celui de gauche à l’entrée.

Les contrôles ont été séparés après une tentative de compilation de matériaux en cours de construction et une vérification trop stricte des collisions des modèles lointains. Après rechargement, les chênes ont trois niveaux de détail et le niveau utilisé pour les collisions ne bloque que sur le bois. L’aller-retour final au stick simulé réussit. Les secteurs chargés passent de cinq à six puis reviennent à cinq. Les six vues de référence et les six nouvelles captures sont comparables dans `Saved/Amberwood-Finitions.html` hors Git. Une petite intersection d’herbe avec la pierre de gauche reste visible au virage.

Les traversées en 1080p au clavier simulé et au stick simulé sont consignées dans [Performances](PERFORMANCE.md). Restent à essayer le clavier-souris et la manette physiques, la marche accroupie contre les racines et la version autonome.

Réouverture de L_Amberwood dans l’éditeur réussie. Le contrôle de carte indique zéro erreur et zéro avertissement. Les 20 messages de tests déjà connus au démarrage persistent. Aucun échec de compilation des matériaux dans les journaux des sessions finales en jeu et dans l’éditeur.

## 18 décembre 2026 — Chargement par secteurs et refonte du feuillage

Ajout de `AWildFoliageBatch`, de neuf sous-niveaux et de leurs volumes de chargement dans Amberwood. Les 1 302 plantes sont regroupées en 41 ensembles instanciés. Le terrain et les collisions restent disponibles. Les chênes conservent leurs deux sections et disposent de trois niveaux de détail. Désactivation de la capture continue du ciel fixe et report du nettoyage des secteurs au cycle normal du moteur. Le réglage mémoire concerne le projet entier.

Après le retour de Baptiste sur les feuilles noires, remplacement des couronnes rondes des 275 noisetiers par des tiges et des feuilles pliées, avec les outils Unreal. Les trois maillages partagent la même disposition des rameaux. Vues rapprochées avant et après dans `Saved/Screenshots/WindowsEditor/ScreenShot00103.png` et `ScreenShot00104.png`. Comparatif local hors Git dans `Saved/Amberwood-Buissons.html`.

Compilation ProjectWildEditor Win64 Development réussie avec deux actions parallèles. Carte rouverte dans l’éditeur, zéro erreur et zéro avertissement au contrôle de carte. Les 20 messages de tests au démarrage persistent. Lors de la première compilation des matériaux, quelques captures intermédiaires affichaient une végétation grise. Les dernières captures montrent les couleurs attendues.

- Clavier simulé en 1080p, aller réussi puis aller-retour réussi en temps réel. Les secteurs chargés passent de 5 à 6 puis reviennent aux 5 d’origine, avec 824, 839 puis 824 plantes actives.
- Stick gauche simulé, aller-retour au pas fixe avec captures puis aller en temps réel en 1080p réussis. Les tests de collision du bois et de la végétation passent. Le personnage reste au sol.

Les [mesures](PERFORMANCE.md) ne valident pas encore les 120 FPS minimum. Les essais physiques au clavier-souris et à la manette, les sessions longues, la consommation mémoire et la version autonome restent à vérifier.

## 18 décembre 2026 — Lumière et effets de promenade

Travail limité à `L_Amberwood`. Ajout de lumière filtrée, brume, vitres lumineuses, pollen et brise sur 1 027 touffes et fougères. Création de quatre matériaux et d’un maillage avec Unreal. Aucun changement C++, de caméra, de commandes ou de profil graphique global.

Après comparaison des captures, réduction du contraste des taches de soleil, de la taille et de l’éclat du pollen. Le moyeu du moulin est exclu de la lueur des fenêtres. Le [contrôle au rechargement](ARCHITECTURE.md) a réussi. Le comparatif local `Saved/Amberwood-Comparatif.html` contient cinq paires de captures en 1280 × 720, hors Git.

- Clavier simulé en 1080p, traversée réussie jusqu’au moulin, 171,3 FPS en moyenne.
- Stick gauche simulé, traversée et captures réussies au pas fixe de 45 Hz. Second passage sans pas fixe en 1080p, 172,1 FPS en moyenne.

Les trois traversées ont conservé le contact avec le sol. Réouverture de la carte dans l’éditeur, zéro erreur et zéro avertissement au contrôle de carte. Les 20 messages de tests déjà connus au démarrage persistent. La [mesure](PERFORMANCE.md) ne valide pas les 120 FPS minimum. Reste à évaluer le confort visuel sur la durée avec chaque périphérique réel et à tester la version autonome.

## 17 et 18 décembre 2026 — Première traversée en forêt

Ajout de `L_Amberwood` et de 17 ressources Unreal créées pour le projet avec le [générateur](../Tools/BuildAmberwood.py). Le sentier passe sous une arche et monte jusqu’au moulin. Le personnage Scout est réutilisé comme repère visuel. La carte de démarrage reste `L_Movement`. Aucun changement des commandes.

Après le signalement de Baptiste, déplacement des feuilles qui traversaient l’écorce vers la couronne des quatre variantes de chêne. Séparation des collisions du bois et du feuillage. Le premier test a détecté 1 302 plantes dont le profil pouvait encore bloquer le joueur après rechargement. Application explicite de `NoCollision`, dégagement de la végétation autour des racines et des pierres, ajustement de l’assise des arbres sur les pentes.

Compilation ProjectWildEditor Win64 Development réussie avec deux actions parallèles. Le compilateur MSVC 14.52 reste plus récent que la version recommandée par Unreal. Le [test de traversée](ARCHITECTURE.md) vérifie les quatre variantes, le chêne à gauche du départ et les profils des plantes. La caméra est pilotée par le test.

Résultats de `ProjectWild.Forest.Traverse` dans UnrealEditor-Cmd en mode jeu après rechargement de la carte corrigée.

| Entrée | Vérification |
| --- | --- |
| Stick gauche simulé | Réussite en 1280 × 720 au pas fixe de 45 Hz. Clairière atteinte en 13,31 s de simulation. Les captures du départ et de l’arche montrent le tronc gauche et les deux piliers dégagés. |
| Clavier simulé | Réussite en 1920 × 1080 sans pas fixe. Clairière atteinte en 13,32 s. [Mesure](PERFORMANCE.md) de 189,6 FPS en moyenne, une image hors budget. |

Les deux passages restent au sol. L’éditeur a ensuite ouvert `L_Amberwood`. Le contrôle de la carte indique zéro erreur et zéro avertissement. Les 20 messages d’erreur des tests automatiques au démarrage de l’éditeur persistent. Les 18 nouveaux fichiers Unreal sont suivis par Git LFS.

À vérifier en jouant au clavier-souris puis avec une manette physique, notamment en longeant les racines. Aucune mesure en version autonome. Le problème de marche de trois quarts sur `L_Directions` reste différé.

## 17 décembre 2026 — Sprites directionnels

Ajout de Paper2D au module, du composant directionnel et de la carte indépendante L_Directions. Les deux textures de test ont été créées pour le projet et leurs sources PNG sont dans SourceArt/Scout. Le mannequin provisoire ne fixe ni le style du jeu ni le choix du premier ennemi.

Compilation ProjectWildEditor réussie. Le test ProjectWild.Sprites.Orbit a réussi avec rendu à 960 × 540. Les captures montrent les différentes vues, le masquage par les piliers et l’ombre de contact. Après ajout de l’ombre, le test des sprites et celui des déplacements sur L_Movement ont tous deux réussi. Les performances à grande échelle, le rendu des pentes et l’éclairage des sprites restent à évaluer.

## 17 décembre 2026 — Accroupissement

Ajout de l’accroupissement maintenu au clavier et à la manette avec transition de caméra. La compilation de ProjectWildEditor Win64 Development a réussi. Le test `ProjectWild.Player.Movement` est passé en mode jeu avec rendu et entrées simulées. Il vérifie la baisse et le retour de la caméra, la limitation du sprint, la réduction de la capsule, le blocage sous un plafond temporaire et le redressement automatique à la sortie. Le ressenti sur les périphériques physiques reste à évaluer.

## 17 décembre 2026 — Premier parcours jouable

Création de `AWildGameMode`, de `AWildCharacter` et du test `ProjectWild.Player.Movement`. Carte `L_Movement` et neuf instances de matériau créées dans Unreal à partir des formes et du matériau BasicShapes du moteur. Git LFS reconnaît les dix fichiers. Le parcours est un décor d’essai.

La compilation finale de ProjectWildEditor Win64 Development a réussi avec deux actions parallèles. Les avertissements d’outillage MSVC et Visual Studio restent présents. Le premier essai sans rendu a validé le déplacement de base. Le test étendu a détecté une double réduction de la sensibilité de la souris. Après correction dans DefaultInput.ini, une impulsion horizontale de 50 unités produit les 5° attendus.

Le test en mode jeu avec rendu a réussi en 1080p à pas fixe puis en temps réel. Entrées simulées vérifiées pour les déplacements, la diagonale, le freinage, le changement de direction, le stick à amplitude partielle, la rotation horizontale, le sprint et les sauts. La montée de la rampe et la collision avec le mur ont réussi. Capture de départ contrôlée et [premier relevé de performances](PERFORMANCE.md) enregistré.

Les sensations, la précision verticale et le confort au clavier-souris et à la manette physique restent à évaluer. Aucun test de version Windows empaquetée.

À la réouverture de l’éditeur, le contrôle de L_Movement indique zéro erreur et zéro avertissement. Les 20 messages génériques de démarrage déjà présents sur Entry persistent. Unreal a régénéré le jeton Android, retiré avant le commit.

## 17 décembre 2026 — Traversée et commandes

Baptiste a précisé le but du jeu, survivre à un voyage de plusieurs heures entre deux points très éloignés. La première zone restera petite pour évaluer le déplacement entre dynamique et arcade, la physique, le rendu et le plaisir de jeu avec les deux modes de contrôle. Mise à jour documentaire uniquement. Aucun contrôleur ni parcours implémenté ou testé.

## 17 décembre 2026 — Reprise

### Compilation et ouverture

La compilation initiale de ProjectWildEditor Win64 Development a réussi avec deux actions parallèles selon le compte rendu de reprise. Les avertissements signalés concernent la version MSVC, le SDK d’intégration Visual Studio et C4864 dans le moteur. Un conflit Live Coding a déjà été observé lors d’une compilation externe.

Le journal de lancement confirme UE 5.8.4, le chargement de la DLL ProjectWild et la fin du démarrage en environ 61 secondes. Le contrôle de la carte Entry a produit zéro erreur et zéro avertissement. L’affichage reste à confirmer visuellement.

Le même journal contient 20 lignes `LogAutomationTest: Error: Condition failed`. La chaîne correspond à un message générique de test. L’origine exacte et les effets éventuels restent inconnus. Aucun test de gameplay n’a été réalisé.

### Versionnement

Git 2.56.1 et Git LFS 3.8.1 vérifiés. Le dépôt a été recréé sous le compte Windows de Baptiste après un conflit de propriété. La sauvegarde du dépôt vide initial est dans `Saved/GitInitBackup`. Les exclusions et filtres LFS ont été contrôlés sur des chemins de test.

| Commit | Changement |
| --- | --- |
| `476d21f` | Premier commit local de dix fichiers après retrait du jeton Android. |
| `e9de104` | Guide, synthèse et feuille de route. |
| `0639930` | Objectif de 120 FPS minimum en 1080p. |

### Audit et documentation

Le journal confirme le chargement des trois plugins et l’initialisation du registre World Partition décrits dans l’[architecture](ARCHITECTURE.md). Le dossier Content était vide. Les [réglages observés](PERFORMANCE.md) proviennent du démarrage de l’éditeur.

Ajout des consignes permanentes et des documents de conception, d’architecture, de rendu, de performance et de suivi. Aucun réglage Unreal ni code modifié pendant cette étape. Aucune nouvelle compilation ou mesure en jeu.

Les 41 liens internes des 11 documents ont été vérifiés. Baptiste a autorisé le suivi courant et les commits locaux associés sans confirmation supplémentaire. Les modifications du jeu restent soumises à son accord.

### Profil graphique du jeu

Après le commit documentaire `9c3c591`, configuration du profil initial et conservation des niveaux supérieurs. Test séparé de la carte Entry avec UnrealEditor-Cmd en mode jeu sans rendu, préférences isolées, sortie 0. Le journal `Saved/Logs/ProfileCheck.log` confirme FXAA, ray tracing désactivé et valeurs nulles pour le flou, les deux options Lumen et le brouillard volumétrique. Le passage temporaire des ombres de Moyen à Épique fait passer la résolution maximale de 1024 à 2048 et autorise le brouillard volumétrique. Aucun test visuel ni mesure de FPS. L’éditeur ouvert n’a pas été redémarré.
