# Suivi du prototype

[Accueil](../README.md) · [Vision du jeu](Vision.md)

## État au 25 décembre 2026

Selon les réponses de Baptiste dans le Hub, prévoir clavier-souris et manette sur PC et console (Q-1). La cible de 120 FPS s’applique pendant tout le jeu sur le PC de référence. Les petites saccades en combat seront à examiner séparément (Q-3). Les essais automatiques actuels couvrent la traversée sur PC.

| Étape | Résultat |
| --- | --- |
| 1. Inspection | Structure, sources C++ et configuration vérifiées. Compilation de ProjectWildEditor Win64 Development réussie avant la reprise avec `-MaxParallelActions=2`. |
| 2. Ouverture | UE 5.8.4 a chargé le module ProjectWild et la carte Entry. Le contrôle de la carte a signalé 0 erreur et 0 avertissement. |
| 3. Diagnostic | Le démarrage s’est terminé malgré 20 messages de tests internes. Voir le diagnostic à l’étape 23. |
| 4. Outils | Git 2.56.1 et Git LFS 3.8.1 détectés dans PowerShell. |
| 5. Dépôt | Branche main créée. Exclusions et attributs LFS vérifiés sur des chemins de test. |
| 6. Premier commit | Commit local `476d21f` de 10 fichiers, après retrait du jeton Android. |
| 7. Documentation | Guide de démarrage, vision et suivi du prototype rédigés. |
| 8. Versionnement des documents | Commit local `e9de104`. |
| 9. Cible et audit | Cible actualisée dans `0639930`. Plugins et réglages examinés dans le journal de lancement. |
| 10. Continuité du projet | Consignes et documents permanents rédigés. Voir le [journal](DEVELOPMENT_LOG.md). |
| 11. Versionnement | Documentation permanente intégrée au suivi Git et règles de validation actualisées. |
| 12. Profil graphique | Profil initial appliqué. Réglages vérifiés sans rendu en mode jeu, dont le passage des ombres de Moyen à Épique. |
| 13. Premier parcours | Joueur FPS et carte L_Movement compilés et chargés. Test en mode jeu avec entrées simulées réussi. |
| 14. Accroupissement | Ajout des commandes clavier et manette. Transition de caméra, vitesse et dégagement sous plafond testés en simulation. |
| 15. Sprites | Carte L_Directions séparée, huit vues au repos et en marche. Test de rotation réussi en mode jeu. |
| 16. Forêt | Carte L_Amberwood séparée, sentier jusqu’au moulin, chênes et personnage de test. Vérification automatisée des collisions et de la traversée. |
| 17. Éclairage | Trouées de soleil, lanternes et fenêtres, brise dans les plantes basses et pollen dans L_Amberwood. Revue visuelle à faire. |
| 18. Chargement du sous-bois | Neuf secteurs et 41 groupes de végétation instanciée. Aller-retour automatisé réussi. Les chênes et buissons changent de niveau de détail à distance. |
| 19. Buissons | 275 noisetiers conservés. Feuilles attachées aux tiges, trois maillages et contrôle visuel au départ. |
| 20. Finitions du sentier | Quatre silhouettes de chêne, racines ramifiées, sol, écorce et pierres texturés. Petites fleurs et débris végétaux au bord du chemin. Rendu à évaluer en mouvement. |
| 21. Suivi du projet | ProjectWild Hub centralise les jalons, les tâches et la documentation. La fiche de reprise est `AIW-2`. Le jeu reste développé et testé localement. |
| 22. Inspection et endurance | Douze allers-retours mesurés et deux inspections à pas fixe, entrées simulées. Dix captures et mesures. Quatre pics proches des nettoyages mémoire et une pointe isolée de 597,61 ms. |
| 23. Démarrage en français et en anglais | [Trois tests internes Unreal](ARCHITECTURE.md) expliquent les 20 messages en français. Contrôles de carte propres dans les deux langues sur Amberwood. |
| 24. Trace CPU du sentier | [Deux séries de trois allers-retours](PERFORMANCE.md) au clavier simulé. Collecte de 24,2 ms en configuration habituelle et de 7,1 ms avec Python désactivé pour ce test. |
| 25. Paquet Windows | Version Development du commit `e00273c` lancée sans éditeur. Les [tests automatisés des trois cartes](ARCHITECTURE.md) réussissent. [Capture de l’arche en 1080p](Amberwood/WindowsArche.png). |
| 26. Mesures Windows | [Douze allers-retours en 1080p](PERFORMANCE.md). Sur 56 732 images, 17 dépassent le budget de 8,33 ms. Les pics de chaque série se produisent au deuxième aller. |
| 27. Inspiration | [Guns ’n Goblins](ART_DIRECTION.md) devient la référence principale. Un essai visuel sous l’arche est proposé à Baptiste. |
| 28. Variante de l’arche | Essai autorisé et disponible dans le paquet Windows `f09e8cd`. Comparer les captures et consulter les [mesures](PERFORMANCE.md). |
| 29. Du Scout au moulin | Direction de l’arche retenue par Baptiste et prolongée sur la carte existante. Comparer la montée et le moulin et consulter les [mesures Windows](PERFORMANCE.md). |
| 30. Clôture droite | Comparer les noisetiers dans la montée. Cinq buissons au lieu de sept en bordure, deux hauteurs réduites. |
| 31. Diagnostic du deuxième aller | [Six traces Windows](PERFORMANCE.md) et douze allers-retours. Les attentes de visibilité méritent un essai ciblé. Aucun réglage modifié. |
| 32. Requêtes de visibilité | [Comparaison temporaire sur huit allers-retours](PERFORMANCE.md). Réglage initial conservé. |
| 33. Déplacement et marche du Scout | Freinage, visée au stick, transition de posture et huit vues de marche. Les réglages restent à juger en main. |
| 34. Végétation en mouvement | Transitions étalées par touffe, fondu entre les niveaux de détail et volumes de chargement resserrés. Vérifier en jeu la vue vers le moulin et les demi-tours avant le premier ennemi. |
| 35. Portée et textures de forêt | Portée accrue et marge temporaire en rotation. Comparer les chênes et rochers pixelisés. Vérifier les apparitions et le scintillement en mouvement. |
| 36. Fougères stables en approche | Taille conservée, fondu tramé et trois niveaux de détail. Paquet `Fern01`. Juger l’approche en marche et en sprint. |
| 37. Fougères lointaines et manette | Fougères dans le niveau principal jusqu’à environ 50 m, stick droit inversé verticalement et sprint à bascule à la manette. Paquet `Fern02`. |
| 38. Forêt sans fougères | Fougères retirées à la demande de Baptiste, gênantes quand on les traverse. Paquet `NoFern01`. |
| 39. Sous-bois allégé | Noisetiers retirés à la demande de Baptiste, après un premier dégagement du sentier. Fichiers et génération des fougères et noisetiers supprimés. Il reste 889 touffes d’herbe. Essai en mode jeu séparé, sans paquet. |
| 40. Demi-tours en 1080p | [Deux trajets simulés](PERFORMANCE.md) réussis le 24 décembre en mode jeu séparé. Aucun dépassement sur les 62 images autour des deux rotations. Contrôle visuel en main à faire. |
| 41. Nettoyage mémoire | Essais depuis l’éditeur sans Python. Intervalle mesuré de 61,1 s. Le gel isolé du troisième retour reste à diagnostiquer. |
| 42. Chargement au moulin | Le [test de traversée](ARCHITECTURE.md) détecte les secteurs 7 et 8 absents au troisième passage avec la variante incrémentale. Six allers-retours réussis avec les réglages habituels. |
| 43. Limites de chargement | 36 demi-tours de caméra réussis dans les deux sens à 45 Hz fixes, puis 36 en temps réel. Douze allers-retours supplémentaires sans reproduction des anciens gels. Le minimum de 120 FPS reste à atteindre. |
| 44. Inspection en mouvement | Captures après rotation aux six limites et en sprint près de l’arche. Au clavier et au stick simulés, les 30 positions de sprint coïncident à 45 Hz fixes. Contrôler en jeu les petits changements de feuillage et la lecture du Scout entre 20 et 30 m. |
| 45. Herbes et Scout | Fondu plus progressif et vent atténué au loin. Scout légèrement éclairci dans Amberwood. Revoir en mouvement les touffes éloignées et la silhouette dans les zones d’ombre. |
| 46. Ligne de vue du Scout | Sur le sentier de retour, centre du sprite dégagé de 20 à 25 m aux positions testées. À 26 m, le mobilier du chemin coupe la vue, puis l’arche de 27 à 30 m. Examiner les transitions en caméra libre avant tout ajustement. |
| 47. Son de la forêt | Boucle de vent et d’oiseaux, six pas de gravier et six d’herbe. Lecture vérifiée dans le mixeur. Écouter en jouant le volume des pas, la transition et la répétition de la boucle. |
| 48. Compteur et surfaces | Compteur en haut à gauche. Rugosité variable sur les rochers et l’écorce. Les prochaines passes sont détaillées ci-dessous. |
| 49. Coût des matériaux | Huit allers-retours avec compteur. Aucun surcoût reproductible de la rugosité variable dans les deux comparaisons. Matériaux actuels conservés. |
| 50. Arche | Feuilles retirées, relief et occlusion limités à la pierre. Traversée automatique réussie. Relecture en main à faire. |
| 51. Mesure localisée | Deux essais réussis dans Unreal, 13 images hors budget sur 18 098, aucune à hauteur de l’arche. Un autre essai a échoué lors d’une perte audio. Vérifier la reprise du son et proposer un essai d’ombres douces. |
| 52. Ombres du soleil | Filtre PCF 5 × 5 retenu sur le profil Moyen. PCSS écarté pour son coût. Vérifier le confort en mouvement et la stabilité des contours à la main. |
| 53. Couronnes des chênes | Lumière transmise par les feuilles, matériau opaque. Contrôles automatiques réussis. Revoir le contraste en mouvement. |
| 54. Arêtes des rochers | Reflet discret sur la pierre nue à contre-jour. Contrôle du matériau et de la traversée réussi. Revoir en mouvement les faces rasantes et les pointes près de l’arche. |
| 55. Stabilité | Reflet de la pierre conservé. SSR coupés en qualité de reflets Moyenne après deux essais croisés. Identifier les pointes du fil de jeu avec une trace CPU. Revoir les surfaces humides lors de leur introduction. |
| 56. Diagnostic CPU | Deux traces Insights, une pointe par trajet pendant le nettoyage mémoire vers 51 s. Blocage de 490 ms non reproduit. Prochaine vérification proposée sur plusieurs collectes successives avec contrôle des secteurs. |
| 57. Collectes successives | Cinq allers-retours par série complète. Recherche incrémentale écartée pour secteurs manquants et regroupement seul sans gain reproductible. Réglages conservés. Comparer les coûts en version autonome lors du prochain essai Windows autorisé. |
| 58. Contour du Scout | Reflet intérieur discret dans Amberwood. Vérifier en mouvement les huit angles et le passage sous les arbres au clavier-souris et à la manette avant toute extension. |

Les [douze allers-retours](PERFORMANCE.md) du 24 décembre ont réussi. Les pics entre 5 et 8 m et entre 18 et 19 m ne se répètent pas sur les neuf allers mesurés en CSV. Examiner séparément le gel isolé du troisième retour et la collecte récurrente vers 51 s. En jeu, observer les touffes d’herbe en avançant et les chênes en demi-tour, au clavier-souris puis à la manette via Steam Input.

## Rendu progressif demandé le 25 décembre

Conserver la lisibilité des sprites et mesurer chaque passe séparément en 1080p sur le PC cible. Reprendre le départ, l’arche à contre-jour et le moulin en mouvement. Comparer les temps GPU, le P99 et les dépassements de 8,33 ms sur des parcours identiques. Garder une option légère quand une technique coûte trop cher. Les étapes suivantes sont proposées pour la revue, sans modification globale automatique des profils.

| Passe | Techniques | Application et vérification |
| --- | --- | --- |
| Surfaces actuelles | Procedural Noise, Roughness Mapping | Bruit déjà précalculé dans T_Woodland. Rugosité pilotée par les motifs de pierre, de mousse et de bois, atténuée à distance. |
| Éclairage actuel | Emissive Materials, Bloom, ACES Filmic Tone Mapping | Lanternes émissives et bloom existants. Conserver le [tonemapping filmique d’Unreal](https://dev.epicgames.com/documentation/en-us/unreal-engine/color-grading-and-the-filmic-tonemapper-in-unreal-engine). Contrôler les hautes lumières sans doubler la courbe. |
| En test | Normal Mapping, Ambient Occlusion | Relief de la pierre et occlusion locale des joints sans nouvelle passe globale. Vérifier en mouvement le scintillement et la lisibilité à contre-jour. |
| Lumière du bois | Soft Directional Shadows, Subsurface Scattering | Ombres adoucies en profil Moyen et transmission sur les feuilles des quatre chênes. Essai en main à faire. |
| Silhouettes | Fresnel Effect, Rim Lighting | Reflet sur les rochers et contre-jour intérieur sur le Scout dans Amberwood. Revoir la lisibilité de la plume et du foulard en tournant autour du personnage. |
| Profil supérieur | Volumetric Fog | Conserver la brume de hauteur sur le profil cible. Comparer la [brume volumétrique](https://dev.epicgames.com/documentation/en-us/unreal-engine/volumetric-fog-in-unreal-engine) dans une clairière, avec mesure du coût et des traînées en rotation. |
| Zone d’eau à définir | Water Caustics, Planar Reflections | Tester des caustiques animées limitées aux fonds peu profonds. Réserver les reflets planaires à une étendue calme si le coût d’une vue supplémentaire est acceptable. |

### Dépôts consultés

Recommandations techniques du 25 décembre. Aucun code tiers importé.

| Dépôt | Intérêt pour ProjectWild |
| --- | --- |
| [Recast Navigation](https://github.com/recastnavigation/recastnavigation) | Priorité pour les futures créatures. Tester le Recast intégré à Unreal sur les racines, l’arche et les pentes. Éviter une seconde bibliothèque de navigation. |
| [Effekseer](https://github.com/effekseer/Effekseer) et [intégration Unreal](https://github.com/effekseer/EffekseerForUE) | Candidat pour les effets magiques. Avant adoption, vérifier la compilation et le conditionnement Windows sous UE 5.8.4 puis comparer un effet avec Niagara. |
| [Terrain3D](https://github.com/TokisanGames/Terrain3D) | Extension Godot 4. Étudier son découpage de terrain. Pour la grande carte, évaluer Landscape et [World Partition](https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-in-unreal-engine) sur une portion représentative. |
| [Jolt Physics](https://github.com/jrouwe/JoltPhysics) | Bibliothèque C++ de corps rigides. Conserver Chaos et CharacterMovement tant qu’un problème de physique mesuré ne justifie pas une autre intégration. |
| [godot_voxel](https://github.com/Zylann/godot_voxel) | Extension Godot 4. Référence pour des terrains volumétriques si des grottes modifiables sont décidées. Aucun besoin établi sur ce sentier. |

## Priorité du premier prototype

Le 25 décembre, Baptiste autorise le démarrage de la rencontre MS-6 en parallèle du bilan de traversée MS-5 et des tests Windows MS-7. Les mesures autonomes antérieures ne couvrent pas le gobelin.

Rejouer le [parcours court](GAME_DESIGN.md) au clavier-souris et à la manette. Pour chaque mode, noter la précision du déplacement, la stabilité de la caméra, les réactions physiques, la qualité du rendu en mouvement et le plaisir de jeu. Évaluer ces points avant de passer à la traversée de plusieurs heures.

## Vérifications restantes

- [x] Corriger la séquence des pieds et la cadence des huit vues de marche du Scout.
- [ ] Vérifier en jeu la marche de trois quarts dans les deux sens, la lecture à distance et les transitions sur terrain irrégulier.
- [x] Tester en simulation les deux postures près du chêne de gauche et le sprint sous l’arche dans les deux sens.
- [x] Tester localement la variante autorisée de l’arche en gardant un témoin.
- [x] Confirmer avec Baptiste la direction du rendu de l’arche.
- [ ] Vérifier en montant et en redescendant que les poteaux de droite restent visibles et que le talus conserve assez de végétation.
- [ ] Examiner la frise et la lumière du moulin en mouvement, puis la transition de retour vers le sous-bois.
- [ ] Examiner en jeu le raccord herbe-pierre au virage et la forme sombre au retour sous l’arche. Revoir la lisibilité du Scout et les racines avec les deux périphériques réels.
- [ ] Juger le confort des [transitions de lumière et des effets](ART_DIRECTION.md) en marchant puis en sprintant dans les deux sens.
- [x] Effectuer un premier relevé des [temps par image](PERFORMANCE.md) sur le parcours.
- [x] Construire la version Windows Development et vérifier le lancement, les commandes simulées, les sprites et les secteurs du sous-bois.
- [x] Comparer les pics du deuxième aller avec et sans CSV dans Unreal Insights. Les attentes observées ne suffisent pas à établir une cause unique.
- [x] Comparer les deux réglages de visibilité à 1080p et vérifier onze paires de captures.
- [ ] Vérifier les apparitions tardives en rotation libre avant toute adoption du réglage à deux images.
- [ ] Vérifier les **120 FPS minimum en 1080p** sur des essais longs et une version autonome.
- [x] Relever les temps par image, la mémoire et les nettoyages sur plusieurs minutes de trajets répétés entre le départ et le moulin.
- [x] Examiner les collectes et les attentes du fil de jeu avec Unreal Insights.
- [ ] Rechercher séparément la pointe de 597,61 ms et l’immobilisation au troisième aller lors d’un essai automatisé. Vérifier les entrées si le blocage revient.
- [x] Tester les demi-tours aux six limites des secteurs dans les deux sens et à 10 cm de chaque côté.
- [ ] Vérifier visuellement les changements de détail en sprint et sur les profils supérieurs.
- [ ] Évaluer la précision, le freinage, le confort de la caméra et le plaisir de jeu sur le parcours avec les deux périphériques réels.
- [x] Identifier les tests à l’origine des 20 messages et vérifier leur effet sur le démarrage et le contrôle de carte.
- [x] Vérifier le suivi LFS de la carte et des neuf instances de matériau.

**Piste ultérieure, à valider.** Comparer une [végétation 3D au pixel art fin](ART_DIRECTION.md) avec le rendu actuel sur un court tronçon, à densité constante. Décider après examen en mouvement et mesure des temps par image en 1080p.

## Fonctionnalités prévues à cadrer avec Baptiste

- Multijoueur avec un objectif commun de survie et de traversée des biomes. Préciser le format des parties avant le premier essai réseau.
- Cycle jour-nuit avec des créatures plus agressives la nuit. Définir les comportements, puis tester la transition, la lisibilité et la fluidité.
- Besoins vitaux à détailler dans la [conception du jeu](GAME_DESIGN.md). Ces fonctionnalités restent à développer.

## Phases du projet

Les étapes 1 à 12 concernent les fondations. Les phases 2, 3 et 4 ont commencé aux étapes 13, 15 et 16. Les phases suivantes restent prévisionnelles et demandent un accord avant développement.

| Phase | État | Prochain résultat attendu |
| --- | --- | --- |
| 1. Fondations | En place | Surveiller les nouveaux messages de démarrage en distinguant les trois tests connus en français. |
| 2. Contrôleur FPS | En cours | Évaluer les sensations sur la carte de test au clavier-souris et avec une vraie manette. |
| 3. Sprites | En cours | Évaluer les transitions en jouant, puis vérifier pentes, éclairage et lisibilité à distance. |
| 4. Direction artistique | En cours | Évaluer la première forêt en jouant, l’intégration du sprite et la fluidité sur la durée. |
| 5. Créature interactive | Gobelin et santé en test | Vérifier la lisibilité du coup, la jauge et l’esquive au clavier-souris puis à la manette. Décider du comportement à zéro PV avec Baptiste. |
| 6. Prototype | À venir | Tester la stabilité, le son, les interactions et les performances en version Windows autonome. |
| 7. Monde ouvert | Ultérieure | Évaluer World Partition et les HLOD sur un terrain étendu. Étudier séparément la répartition de la végétation avec PCG autour d’un chemin tracé par une courbe. Préserver les passages et les vues sur les repères. |
| 8. Gameplay approfondi | Ultérieure | Choisir les systèmes de progression après retour sur le prototype. |
