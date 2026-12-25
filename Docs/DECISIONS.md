# Registre des décisions

[Accueil](../README.md) · [Feuille de route](Roadmap.md)

## Validé au 17 décembre 2026

| Sujet | Décision |
| --- | --- |
| Jeu | FPS fantastique original en monde ouvert, avec des éléments de RPG et une vue exclusivement subjective. |
| Rendu | Décor et végétation en 3D stylisée. Créatures, animaux et PNJ en pixel art à huit directions. |
| Objectif du jeu | Survivre entre un point A et un point B très éloignés, sur plusieurs heures de jeu. |
| Déplacement | Compromis entre dynamique et arcade, avec des changements de direction rapides et une légère inertie. |
| Commandes | Jeu entièrement jouable au clavier-souris et à la manette. Prévoir les deux dès le prototype. |
| Priorité | Tester la physique, les déplacements, les graphismes, la fluidité et le plaisir de jeu dans une petite zone avant toute extension. |
| Performance | **120 FPS minimum en 1080p**. Cette validation remplace la mention de 60 images par seconde du document initial. Voir les [mesures](PERFORMANCE.md). |
| Technique | UE 5.8.4, C++ et Blueprints, un module au départ. Paper2D et Enhanced Input prévus pour le prototype. World Partition et PCG pour l’extension. |
| Travail | Français, code sans commentaires, Git et Git LFS locaux. Gérer directement la documentation, les vérifications et les commits locaux associés. Obtenir l’accord de Baptiste avant de modifier le jeu. |

## Profil graphique validé le 17 décembre 2026

Conserver une direction artistique commune sur tous les PC. Démarrer avec un [profil léger](PERFORMANCE.md) et préserver les paliers de qualité supérieurs pour les machines puissantes. Le rendu des sprites et du décor devra être évalué à chaque palier.

## Essai du contrôleur au 17 décembre 2026

Le développement du joueur et de sa carte de test a été autorisé. Les [valeurs de départ](GAME_DESIGN.md), l’affectation des boutons et les formes simples du parcours sont provisoires. Les commandes et la caméra doivent être évaluées en jeu.

Baptiste a demandé l’accroupissement. Le prototype utilise une commande maintenue et une vitesse de 2,25 m/s, à ajuster après essai.

## Essai de forêt des 17 et 18 décembre 2026

Baptiste a autorisé une petite scène forestière jouable et demandé de vérifier les intersections du feuillage avec les arbres. La carte séparée `L_Amberwood` conserve le contrôleur existant. L’image fournie sert de référence exploratoire. La palette, l’éclairage et la composition de cet essai restent provisoires.

## Essai d’éclairage du 18 décembre 2026

Baptiste a confié en autonomie l’éclairage et les effets visuels légers de la promenade. L’essai se limite à Amberwood, sans changement des réglages globaux ni des commandes. L’intensité, les couleurs et la densité des effets restent à évaluer en jeu.

## Optimisation du 18 décembre 2026

Baptiste demande de limiter le chargement et le rendu des éléments lointains. L’essai utilise les volumes de chargement natifs d’Unreal le long du petit sentier. Les collisions restent dans le niveau persistant. Le découpage de la future carte ouverte et les distances définitives restent à valider après les [mesures](PERFORMANCE.md).

## Feuillage du 18 décembre 2026

À la demande de Baptiste, revoir les feuilles des buissons en conservant un sous-bois fourni et léger à afficher. Le nouveau modèle de noisetier est un essai à évaluer en jeu.

## Finitions du 18 décembre 2026

Baptiste valide un essai plus soigné du décor low poly sur le trajet existant. Les variations des arbres, les détails du sentier et les textures de cet essai restent à évaluer en jeu avant de fixer le style.

## Organisation du 18 décembre 2026

Baptiste demande de centraliser le suivi et la connaissance du projet dans ProjectWild Hub. Le développement et les tests restent locaux. Consulter le Hub à la reprise et actualiser les fiches après chaque étape. Les fiches importées reprennent l’historique du dépôt. Les validations dans le Hub sont réservées à Baptiste.

## Référence indiquée le 19 décembre 2026

Baptiste a insisté sur Guns ’n Goblins comme [inspiration principale](ART_DIRECTION.md). Le trajet de survie entre deux points éloignés reste le principe de ProjectWild. Les essais graphiques et les mécaniques de combat demandent un accord séparé.

## Variante de l’arche autorisée le 19 décembre 2026

Baptiste autorise une comparaison locale de la terre et des pierres pixelisées, d’un sous-bois assombri et d’une lumière ambrée dans Amberwood. Conserver le tracé, les collisions et les commandes. L’extension de ce rendu au reste du monde demande un nouvel accord.

## Direction retenue pour Amberwood le 19 décembre 2026

Baptiste confirme que la variante de l’arche correspond à l’ambiance recherchée et demande de poursuivre. Prolonger ce traitement sur le sentier existant jusqu’au moulin. Le tracé, les commandes et les collisions sont conservés. Une extension du monde reste à discuter séparément.

## Retouche locale du 19 décembre 2026

Baptiste autorise à éclaircir les buissons de 25 à 30 % au premier plan droit de la montée du moulin. Conserver la densité de la forêt au fond. Le résultat reste à examiner en mouvement.

## Multijoueur demandé le 19 décembre 2026

Baptiste demande d’inclure un mode multijoueur dans le jeu. Cette demande porte sur le périmètre du projet. Le format des parties et l’architecture réseau restent à définir avant leur mise en œuvre. La fiche ADR-6 du Hub attend la validation formelle de Baptiste.

## Traversée et cycle jour-nuit du 19 décembre 2026

Baptiste demande un cycle jour-nuit avec des créatures plus agressives la nuit. La validation formelle de la fiche ADR-7 dans le Hub lui revient. Ses réponses Q-4, Q-6 et Q-7 précisent le rôle ennemi de la première créature, les dangers liés aux créatures et aux besoins vitaux, ainsi que l’objectif commun de survie et de traversée des biomes en multijoueur.

## 25 décembre 2026 — Première rencontre

Baptiste donne la priorité au gameplay et accepte de commencer le gobelin hostile dans Amberwood avant la fin du bilan de traversée. Détection, poursuite, attaque et animation à huit directions constituent la première étape. L’esquive utilise les déplacements existants au clavier ou au stick.

## À soumettre avant mise en œuvre

- Réglages définitifs du déplacement, caméra, affectation des commandes et éventuel coût du sprint.
- Règles des besoins vitaux et conséquences d’un échec.

- Protocole de validation des performances, choix définitif du brouillard et éventuelles options graphiques supplémentaires.
- Composition finale de la forêt, palette, niveau de détail, rendu des mains et des armes.
- Réglages définitifs du gobelin, santé, dégâts, combat, difficulté et butin.
- Durée du cycle, comportements nocturnes, progression, météo et ampleur du monde.

Pour chaque arbitrage futur, noter la date, le choix, sa raison et la décision remplacée le cas échéant. Une mesure technique doit être consignée dans le journal.
