# Performances

[Accueil](../README.md) · [Décisions](DECISIONS.md)

## Cible validée

**120 FPS minimum en 1080p** (1920 × 1080), soit environ 8,33 ms par image sur Ryzen 5 3600, GTX 1660 SUPER 6 Go et 16 Go de RAM. Aucune mesure en jeu disponible.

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
