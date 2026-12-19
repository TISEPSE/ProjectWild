# Direction artistique

[Accueil](../README.md) · [Sprites directionnels](DIRECTIONAL_SPRITES.md)

Les paysages, la végétation, les bâtiments et les objets du décor sont en 3D stylisée. Les créatures, animaux et PNJ, y compris les boss et marchands, sont visibles en pixel art 2D. Les volumes 3D de navigation et de collision restent invisibles.

## Inspiration principale — Guns ’n Goblins

Baptiste a précisé cette priorité le 19 décembre 2026. La [fiche Steam de Guns ’n Goblins](https://store.steampowered.com/app/881940/Guns_n_Goblins/) présente le jeu de Lance et Argl. Voir également la fiche ART-3 du Hub. Les dix captures ont été consultées comme références visuelles. Aucune ressource du jeu n’a été importée.

| Observation sur les captures | Piste pour ProjectWild, à valider |
| --- | --- |
| Au camp, le feu éclaire quelques personnages devant une forêt bleu-vert sombre. | Guider le regard vers une halte sur le chemin avec une lumière chaude localisée. |
| Le sol, la maçonnerie et les armes présentent des motifs pixelisés. | Tester une taille de motif cohérente entre la terre, les pierres de l’arche et le sprite. Garder les volumes 3D lisibles en mouvement. |
| Les créatures se détachent par leurs contours et leur contraste avec les plans lointains. | Vérifier que le Scout se repère sur fond de feuillage, même en dehors d’une zone éclairée. |

**Variante jouable du 19 décembre.** Baptiste a autorisé cet essai local. [Comparer les deux rendus en 1080p](Arche.html) en déplaçant la ligne sur chaque vue. Le témoin et la variante ont été capturés au même pas fixe dans UnrealEditor-Cmd. La [première capture Windows](Amberwood/WindowsArche.png) reste disponible séparément.

Les pierres prennent une teinte d’ardoise et les ornements ressortent sur les bannières. Une lumière ambrée éclaire le pilier droit. Le passage est plus sombre que la clairière. Sur le premier essai, le sol formait un damier trop marqué. La variante jouable réintroduit une partie de la terre d’origine entre les motifs. Les [matériaux et l’éclairage](ARCHITECTURE.md) sont propres à ProjectWild.

**Du sous-bois au moulin.** Baptiste confirme que le rendu de l’arche correspond à la direction recherchée. La [montée](Amberwood/ApresMontee.png) reprend le grain de la terre et du bois. La lumière revient progressivement sur la clairière. Sur le [moulin](Amberwood/ApresMoulin.png), la frise rouge et or rappelle les losanges des bannières. Les fenêtres ambrées se détachent de la pierre froide.

**Clôture droite.** Dans la [montée éclaircie](Amberwood/MonteeAeree.png), les deux traverses en bois guident le regard vers le moulin. Entre les groupes de noisetiers, on distingue maintenant le talus et les fleurs. Pour vérifier le résultat, choisir « Clôture droite » dans le [comparateur](Arche.html) et déplacer la ligne sur le poteau au premier plan.

À revoir en jouant dans les deux sens, au clavier-souris et à la manette. Examiner le scintillement de la terre, la transition entre les zones de lumière et les contours du Scout près des racines.

## Vérifier l’intégration dans le décor

| Situation | Résultat recherché |
| --- | --- |
| Approche et recul | Pixels nets, silhouette lisible, aucun halo blanc ni scintillement gênant. |
| Passage derrière un tronc | Le tronc masque uniquement la partie cachée du sprite. |
| Marche sur une pente | Les pieds restent au contact du sol et l’ombre suit la créature. |
| Passage du soleil à l’ombre | Les couleurs restent cohérentes avec la scène et la silhouette reste lisible. |
| Vue lointaine | Le brouillard et la profondeur affectent le sprite comme son environnement. |

Comparer les matériaux sur une même scène, avec un cadrage identique. Examiner les contours en mouvement avant de retenir un anticrénelage ou un post-traitement.

## Piste d’ambiance — le chemin vers le moulin

L’image partagée par Baptiste le 17 décembre 2026 est une référence exploratoire. Dans cette scène, deux grands arbres encadrent une ouverture lumineuse. Le chemin de terre serpente entre des ruines et mène à un village dominé par un moulin. Les bords du sentier sont riches en fougères, herbes et pierres, tandis que le centre reste dégagé. Les verts profonds du sous-bois contrastent avec la lumière dorée sur le chemin.

Pour la traversée de ProjectWild, essayer un repère visible de loin qui disparaît derrière le relief puis réapparaît au détour du chemin. Observer si le joueur retrouve naturellement sa direction. Sur une courte portion, comparer la lisibilité d’un sprite en plein soleil et à l’ombre des arbres. Garder des pixels nets et vérifier l’ombre au sol pendant la marche.

## Essai jouable dans L_Amberwood

Deux chênes encadrent le départ. Une arche en pierre, des lanternes et un moulin fixe jalonnent le sentier. Les volumes à facettes utilisent des couleurs par sommet, une lumière chaude et une brume légère. Le personnage de test en pixel art permet de juger sa lisibilité dans le sous-bois. Les gobelins, les mains et l’arme de la référence restent à discuter.

Les petites feuilles des chênes sont rattachées à la couronne. Au départ, vérifier de près que les feuilles ne traversent plus l’écorce, notamment à gauche. Observer aussi le raccord entre les fougères et les racines en s’accroupissant.

## Lumière en mouvement

L’essai du 18 décembre alterne l’ombre des chênes et sept trouées de lumière chaude. La brume donne de la profondeur aux plans successifs. Les lanternes et les fenêtres éclairées du moulin attirent le regard à l’approche de la clairière.

Les herbes et les fougères oscillent doucement, avec une base fixe. Quelques grains de pollen dérivent dans la lumière et s’effacent à proximité du regard. Les chênes restent immobiles. Aucun mouvement de caméra ajouté.

Pour la revue, rester immobile quelques secondes au départ, puis passer sous l’arche dans les deux sens et sprinter vers le moulin. Repérer un éventuel scintillement de l’herbe, une variation gênante de luminosité ou des particules qui détournent le regard. Comparer debout et accroupi.

## Buissons du sous-bois

L’essai du 18 décembre remplace les masses arrondies et les petits triangles noirs des noisetiers. Chaque buisson a 16 tiges coudées. Les 192 feuilles du modèle proche partent des tiges et présentent un pli central. Les verts sont plus sombres au cœur du buisson et tirent vers le jaune au sommet. Le matériau garde de la lumière sous les feuilles. Le nombre de buissons et leurs emplacements sont conservés.

Vérifier la silhouette entre les rochers au départ, puis longer les buissons à droite de l’arche. Observer les changements de détail en s’éloignant et les éventuelles intersections avec le sol et les rochers.

## Finitions du sentier

L’essai conserve les facettes visibles. Quatre profils de chêne varient en hauteur, en largeur et en inclinaison. Les feuilles partent de la surface des couronnes. Les racines se ramifient près du sol. Le grain du bois suit le tronc, la mousse se concentre au pied des arbres et sur le haut des pierres.

Sur le chemin, la terre est plus claire aux endroits de passage. De petits groupes de galets, de feuilles pliées, de brindilles et de fleurs violettes soulignent les bords. Pour juger la densité, regarder le premier virage depuis le départ puis longer les pierres avant la montée. Vérifier que le personnage en pixel art se détache toujours.

## Revue du sentier du 18 décembre 2026

La [galerie locale](Amberwood.html) réunit dix captures non retouchées du prototype, dont deux prises au même endroit face au chêne de gauche. Les vues de départ, du virage et du moulin proviennent du trajet à la marche. Les six vues de l’inspection au clavier simulé et la vue de retour au stick simulé complètent cette série.

| Debout | Accroupi |
| --- | --- |
| ![Racines du chêne de gauche](Amberwood/Debout.png) | ![Vue abaissée près des racines](Amberwood/Accroupi.png) |

Les contrôles de collision passent et le joueur peut longer les racines accroupi. Deux défauts visuels restent à examiner. Un brin d’herbe traverse la [pierre du virage](Amberwood/Virage.png). Au retour sous l’arche, une forme sombre semble flotter sur le ciel clair à gauche du pilier droit, au [clavier](Amberwood/Retour.png) comme au [stick](Amberwood/RetourStick.png). Le générateur de l’arche place des feuilles individuelles devant les piliers. Vérifier l’origine de la forme dans l’éditeur avant toute retouche.

Le Scout reste identifiable au départ et au retour, y compris lorsqu’une racine le masque en partie. Les images fixes ne suffisent pas à juger les scintillements, le confort des transitions lumineuses ni la gêne éventuelle du pollen en mouvement.

## Pistes à valider

**Végétation en pixel art fin.** Baptiste envisage pour plus tard des arbres, des buissons et des herbes au motif pixelisé assez fin pour préserver le relief des volumes 3D. Une piste serait de travailler les textures des troncs et des feuilles en gardant la scène en 1080p natif. La taille du pixel reste à choisir en mouvement, de près et au loin.

Si cet essai est autorisé, conserver le cadrage de la [clôture droite](Arche.html) et les mêmes plantations pour comparer les textures. Chercher le scintillement des feuilles, vérifier la silhouette du Scout et mesurer les temps par image sur le PC cible. Tester ensuite la répartition automatique séparément pour distinguer son coût de celui du rendu.

Explorer des formes low poly lisibles, des textures stylisées, des ombres douces et une végétation légèrement animée. Comparer le gain d’ambiance et le coût du brouillard, du vent, des particules et des variations de lumière. Les sons localisés et les pas selon la surface peuvent renforcer l’immersion.

La palette, le niveau de détail, les mains et les armes en vue subjective restent à définir avec Baptiste. Blender sert à produire la texture de cet essai. Consigner la source et la licence de chaque ressource externe avant intégration.
