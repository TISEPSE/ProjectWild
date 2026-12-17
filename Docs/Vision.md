# Vision de ProjectWild

[Accueil](../README.md) · [Suivi du prototype](Roadmap.md)

## Jeu et direction artistique

ProjectWild est un FPS fantastique en monde ouvert. Les décors sont en 3D stylisée. Les créatures, les animaux et les PNJ sont représentés en pixel art avec huit directions de vue.

Le premier prototype doit rester petit pour permettre de mesurer la fluidité sur le PC cible avant d’étendre le monde.

## Cadre technique

| Élément | Choix retenu |
| --- | --- |
| Plateforme | PC Windows 64 bits |
| Processeur | AMD Ryzen 5 3600 |
| Carte graphique | NVIDIA GeForce GTX 1660 SUPER |
| Mémoire | 16 Go |
| Moteur | Unreal Engine 5.8.4 |
| Développement | C++ et Blueprints |

Paper2D, Enhanced Input et PCG sont chargés. Le registre de World Partition est initialisé. Les tests en jeu restent à réaliser. Voir l’[architecture](ARCHITECTURE.md) et la [conception du jeu](GAME_DESIGN.md).

## Objectif de performance

Le prototype vise **120 FPS minimum en 1080p** (1920 × 1080) sur le PC cible, soit environ 8,33 ms par image. Aucune mesure de performance en jeu n’a encore été réalisée.

## Méthode de travail

Le développement avance par étapes, avec du code sans commentaires et une documentation tenue à jour. Baptiste valide les modifications du jeu avant leur mise en œuvre. Les tâches courantes de suivi sont réalisées directement.
