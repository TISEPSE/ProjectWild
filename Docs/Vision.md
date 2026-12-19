# Vision de ProjectWild

[Accueil](../README.md) · [Suivi du prototype](Roadmap.md)

## Jeu et direction artistique

ProjectWild est un FPS fantastique en monde ouvert. Les décors sont en 3D stylisée. Les créatures, les animaux et les PNJ sont représentés en pixel art avec huit directions de vue.

**Guns ’n Goblins** est la référence d’inspiration principale indiquée par Baptiste. Les [repères visuels](ART_DIRECTION.md) guident l’intégration des sprites dans le paysage et la lecture de la scène en vue subjective.

Le joueur doit survivre pour rejoindre un point B très éloigné de son point de départ A. Cette traversée prendra plusieurs heures de jeu. Le monde ouvert doit donner de l’intérêt au trajet lui-même.

Le déplacement doit rester plaisant sur la durée, à mi-chemin entre dynamisme et arcade. Le premier prototype se limite à une petite zone pour évaluer la physique, les sensations, la qualité visuelle et la fluidité au clavier-souris comme à la manette.

## Multijoueur

En multijoueur, tous les joueurs partageront le même objectif, survivre et traverser les différents biomes jusqu’à destination. Le nombre de joueurs et les relations entre eux restent à préciser. Le prototype actuel se teste avec un seul joueur local.

## Jour, nuit et survie

Les créatures deviennent plus agressives la nuit. La faim, la soif, le sommeil et la chaleur font partie des besoins à prendre en compte pendant le voyage. Le rythme du cycle et les règles de survie restent à définir.

## Cadre technique

| Élément | Choix retenu |
| --- | --- |
| Plateforme | PC Windows 64 bits |
| Processeur | AMD Ryzen 5 3600 |
| Carte graphique | NVIDIA GeForce GTX 1660 SUPER |
| Mémoire | 16 Go |
| Moteur | Unreal Engine 5.8.4 |
| Développement | C++ et Blueprints |

Enhanced Input a été testé en jeu avec des entrées simulées. Les [sprites Paper2D](DIRECTIONAL_SPRITES.md) ont une carte de test dédiée. PCG est chargé et le registre de World Partition est initialisé. Voir l’[architecture](ARCHITECTURE.md) et la [conception du jeu](GAME_DESIGN.md).

## Objectif de performance

Le prototype vise **120 FPS minimum en 1080p** (1920 × 1080) sur le PC cible, soit environ 8,33 ms par image. Un [premier relevé sur le parcours](PERFORMANCE.md) est disponible. La cible reste à valider sur la durée.

## Méthode de travail

Le développement avance par étapes, avec du code sans commentaires et une documentation tenue à jour. Baptiste valide les modifications du jeu avant leur mise en œuvre. Les tâches courantes de suivi sont réalisées directement.
