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

## Vérifications restantes

- [ ] Mesurer les temps par image sur le PC cible pour vérifier l’objectif de **120 FPS minimum en 1080p**.
- [ ] Confirmer visuellement que la carte Entry s’affiche et que l’éditeur répond.
- [ ] Identifier le test à l’origine des 20 messages et évaluer son impact.
- [ ] Vérifier le suivi LFS sur une première ressource Unreal réelle.

## Suite proposée, à valider étape par étape

1. Relever les fonctionnalités et plugins déjà actifs dans le projet.
2. Définir le périmètre de la première scène jouable et le protocole de mesure des performances.
3. Tester le déplacement et la caméra à la première personne dans une petite scène.
4. Vérifier la lisibilité d’un sprite à huit directions dans le décor 3D.
5. Mesurer les performances sur le PC cible avant d’étendre la scène.
