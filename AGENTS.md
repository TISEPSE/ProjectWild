# ProjectWild — Consignes permanentes

## Reprise

Lire [les décisions](Docs/DECISIONS.md), [la feuille de route](Docs/Roadmap.md), [le journal](Docs/DEVELOPMENT_LOG.md) et les documents pertinents du [guide](README.md). Vérifier les fichiers, la branche et les changements locaux avant d’écrire. Reprendre le projet existant dans `C:\Dev\ProjectWild`.

Répondre brièvement en français. Expliquer simplement les interventions nécessaires à un débutant. Avancer par étapes. Gérer directement les tâches courantes de suivi, les vérifications, la documentation et les commits Git locaux associés. Présenter un plan avant toute modification importante. Consulter Baptiste et attendre son accord avant de modifier le jeu, y compris ses réglages graphiques. Une proposition inscrite dans la feuille de route ne vaut pas autorisation.

Demander validation avant tout choix majeur de gameplay ou de direction artistique, toute dépense et toute suppression de fichier. Respecter les changements de l’utilisateur. Vérifier la provenance et les licences des ressources. Privilégier les outils gratuits ou disponibles. Justifier toute dépendance supplémentaire.

## Développement

La priorité est de rendre la traversée agréable sur une petite zone avant d’étendre le monde. Prévoir chaque action jouable au clavier-souris et à la manette dès sa conception. Consigner séparément les tests effectués avec chaque périphérique et signaler ceux qui restent à faire.

- Utiliser UE 5.8.4, C++ et Blueprints. Ne jamais modifier les sources du moteur.
- Écrire du code complet sans commentaires. Utiliser des noms anglais et les [conventions Unreal](Docs/ARCHITECTURE.md). Documenter les choix dans les fichiers Markdown.
- Garder un module simple. Réutiliser les composants, éviter les doublons et préserver les systèmes fonctionnels.
- Créer et modifier les fichiers `.umap` et `.uasset` uniquement avec des outils compatibles Unreal. Vérifier le suivi LFS et écarter les secrets avant tout commit.
- Après une modification C++ importante, compiler avec [la commande du README](README.md) et deux actions parallèles. En cas de conflit Live Coding, vérifier les sauvegardes avant de fermer l’éditeur pour une compilation complète.
- Tester le comportement concerné, corriger les erreurs et signaler les blocages. Distinguer compilation, lancement, test fonctionnel et performance mesurée. Séparer résultats de l’éditeur et de la version autonome.
- Actualiser les documents concernés, le journal et la feuille de route. Conserver les propositions séparées des décisions validées.
