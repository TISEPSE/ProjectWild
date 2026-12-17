# Architecture technique

[Accueil](../README.md) · [Performances](PERFORMANCE.md)

## État observé

Le descripteur `ProjectWild.uproject` déclare un module Runtime, `ProjectWild`. Les cibles Game et Editor utilisent ce module. Son fichier `Build.cs` dépend de Core, CoreUObject et Engine. Le point d’entrée est dans `Source/ProjectWild/ProjectWild.cpp`. Aucun contrôleur de jeu ni niveau personnalisé n’est encore présent.

Le journal confirme le chargement de Paper2D, Enhanced Input et PCG. Les classes d’entrée par défaut sont configurées dans `Config/DefaultInput.ini`. Le registre de World Partition s’initialise au lancement. La carte moteur Entry ne valide ni le streaming d’un monde ni les commandes du joueur.

## Organisation progressive

Garder un seul module tant qu’une séparation n’est pas justifiée. Le C++ porte les calculs, les composants réutilisables et les règles de jeu. Les Blueprints assemblent les acteurs, les ressources et les effets. Exposer les paramètres utiles dans l’éditeur.

Créer les dossiers selon les besoins. Sous `Source/ProjectWild/`, commencer par les domaines utiles au prototype comme Player, Creatures et Components. Sous `Content/ProjectWild/`, prévoir Maps, Input, Blueprints, Art, Audio et Data. Ajouter les dépendances C++ des plugins à leur première utilisation effective.

Pour une créature, séparer mouvement et collisions, sélection de la vue et lecture de l’animation. Un Data Asset pourra regrouper les variantes. Si le combat est validé, préférer une interface de dégâts indépendante de la classe et du sprite. Tester une navigation simple avant d’envisager Behavior Trees et Blackboard.

## Noms anglais

| Ressources | Préfixes respectifs |
| --- | --- |
| Blueprint, composant Blueprint, widget | `BP_`, `BPC_`, `WBP_` |
| Texture, matériau, instance, maillage statique | `T_`, `M_`, `MI_`, `SM_` |
| Sprite, Flipbook, Data Asset | `SPR_`, `FB_`, `DA_` |
| Input Action, Input Mapping Context | `IA_`, `IMC_` |
| Behavior Tree, Blackboard, niveau | `BT_`, `BB_`, `L_` |

Exemples proposés pour le prototype — `IA_Move`, `IMC_Player`, `FB_Goblin_Walk_Back` et `L_PrototypeForest`.
