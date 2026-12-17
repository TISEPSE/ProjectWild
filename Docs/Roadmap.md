# Suivi du prototype

[Accueil](../README.md) · [Vision du jeu](Vision.md)

## État au 17 décembre 2026

| Étape | Résultat |
| --- | --- |
| 1. Inspection | Structure, sources C++ et configuration vérifiées. Compilation de ProjectWildEditor Win64 Development réussie avant la reprise avec `-MaxParallelActions=2`. |
| 2. Ouverture | UE 5.8.4 a chargé le module ProjectWild et la carte Entry. Le contrôle de la carte a signalé 0 erreur et 0 avertissement. |
| 3. Diagnostic | Le journal contient 20 messages `LogAutomationTest: Error: Condition failed`. Le démarrage s’est terminé. Le test responsable reste inconnu. |
| 4. Outils | Git 2.56.1 et Git LFS 3.8.1 détectés dans PowerShell. |
| 5. Dépôt | Branche main créée. Exclusions et attributs LFS vérifiés sur des chemins de test. |
| 6. Premier commit | Commit local `476d21f` de 10 fichiers, après retrait du jeton Android. |
| 7. Documentation | Guide de démarrage, vision et suivi du prototype rédigés. |
| 8. Versionnement des documents | Commit local `e9de104`. |
| 9. Cible et audit | Cible actualisée dans `0639930`. Plugins et réglages examinés dans le journal de lancement. |
| 10. Continuité du projet | Consignes et documents permanents rédigés. Voir le [journal](DEVELOPMENT_LOG.md). |
| 11. Versionnement | Documentation permanente intégrée au suivi Git et règles de validation actualisées. |
| 12. Profil graphique | Profil initial appliqué. Réglages vérifiés sans rendu en mode jeu, dont le passage des ombres de Moyen à Épique. |

## Priorité du premier prototype

Rejouer le [parcours court](GAME_DESIGN.md) au clavier-souris et à la manette. Pour chaque mode, noter la précision du déplacement, la stabilité de la caméra, les réactions physiques, la qualité du rendu en mouvement et le plaisir de jeu. Évaluer ces points avant de passer à la traversée de plusieurs heures.

## Vérifications restantes

- [ ] Mesurer les temps par image sur le PC cible pour vérifier l’objectif de **120 FPS minimum en 1080p**.
- [ ] Confirmer visuellement que la carte Entry s’affiche et que l’éditeur répond.
- [ ] Identifier le test à l’origine des 20 messages et évaluer son impact.
- [ ] Vérifier le suivi LFS sur une première ressource Unreal réelle.

## Phases du projet

Les étapes ci-dessus appartiennent à la phase 1. Les phases suivantes restent prévisionnelles et demandent un accord avant développement.

| Phase | État | Prochain résultat attendu |
| --- | --- | --- |
| 1. Fondations | En cours | Traiter les vérifications de démarrage et préparer les dossiers utiles. |
| 2. Contrôleur FPS | À venir | Tester le compromis dynamique et arcade, la physique, les graphismes et la fluidité sur une petite carte avec les deux modes de contrôle. |
| 3. Sprites | À venir | Tourner autour d’une créature et vérifier les huit vues et la continuité des animations. |
| 4. Direction artistique | À venir | Évaluer une première forêt, l’intégration des sprites et les temps par image. |
| 5. Créature interactive | À valider | Tester une rencontre complète si son déroulement est approuvé. |
| 6. Prototype | À venir | Tester la stabilité, le son, les interactions et les performances en version Windows autonome. |
| 7. Monde ouvert | Ultérieure | Étendre progressivement le trajet de A à B, tester le rythme de la traversée et le chargement par zones. |
| 8. Gameplay approfondi | Ultérieure | Choisir les systèmes de progression après retour sur le prototype. |
