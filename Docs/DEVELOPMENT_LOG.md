# Journal de développement

[Accueil](../README.md) · [Feuille de route](Roadmap.md)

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
