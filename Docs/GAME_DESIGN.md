# Conception du jeu

[Accueil](../README.md) · [Décisions](DECISIONS.md)

ProjectWild est le nom provisoire d’un FPS fantastique original avec des éléments de RPG. Le joueur explore librement un monde en relief, exclusivement à la première personne.

Guns ’n Goblins est la [référence d’inspiration principale](ART_DIRECTION.md). Sa présentation sur Steam met en avant la survie face à des hordes et la reconstruction d’un bastion. Dans ProjectWild, la traversée reste l’objectif. La nature des rencontres, les armes et la progression restent à définir avec Baptiste.

## Jouer à plusieurs

Tous les joueurs ont le même objectif de survie et de traversée des biomes (réponse de Baptiste à Q-7). Le nombre de joueurs, la coopération ou l’affrontement, la possibilité de rejoindre un trajet en cours et les sauvegardes restent à préciser.

## Survivre à la traversée

Le joueur part d’un point A et cherche à atteindre vivant un point B très éloigné. Le voyage doit occuper plusieurs heures de jeu. Cette durée concerne l’expérience complète. Les créatures et les besoins vitaux, dont la faim, la soif, le sommeil et la chaleur, menacent le voyageur (Q-6). La distance exacte, les seuils et les conséquences d’un échec restent ouverts.

## Cycle jour-nuit

Les créatures deviennent plus agressives la nuit. Avant de développer ce comportement, définir avec Baptiste la durée du cycle et ce qui change pour une créature à la tombée de la nuit. La détection et la poursuite sont deux pistes à comparer. Aucun bonus de dégâts ni changement du nombre de créatures n’est décidé.

## Premier test sur une petite zone

Le déplacement doit être amusant en lui-même. Entre dynamisme et arcade, on recherche un démarrage franc, des changements de direction rapides et une légère inertie qui laisse au joueur le contrôle de ses arrêts. Les valeurs devront être réglées en jouant.

Le parcours court [L_Movement](../README.md) est disponible. Le répéter au clavier-souris puis à la manette avant d’agrandir la carte.

| Épreuve | Ce qu’on cherche à vérifier |
| --- | --- |
| Partir, slalomer entre deux obstacles et s’arrêter près d’un repère | Peut-on corriger sa trajectoire rapidement et s’arrêter précisément sans glisser ? |
| Monter, descendre et traverser une pente en biais | Le contact au sol et les collisions sont-ils prévisibles, sans rebond ni blocage ? |
| Contourner un obstacle en gardant un repère en vue | Peut-on déplacer le personnage et ajuster la caméra simultanément avec précision ? |
| Refaire le trajet à vitesse normale puis en changeant souvent de direction | Le décor reste-t-il beau et lisible en mouvement ? La caméra reste-t-elle confortable ? |

Relever les temps par image et le ressenti séparément. Après plusieurs passages, noter ce qui donne envie de refaire le trajet et ce qui fatigue ou gêne. Les créatures, le combat et les systèmes de survie peuvent attendre ce premier bilan.

## Étape ultérieure proposée

La forêt jouable `L_Amberwood` sert déjà à juger l’intégration du mannequin Scout dans le décor. La première créature interactive aura un rôle ennemi (Q-4). Son espèce et ses comportements restent à définir.

Le parcours suivant reste à valider avant développement.

1. Suivre un chemin entre des arbres et des rochers, puis quitter le sentier pour tester les pentes et les collisions.
2. Contourner un gobelin immobile. Ses huit vues doivent se succéder sans que son corps se tourne artificiellement vers le joueur.
3. Le regarder marcher derrière un arbre, puis réapparaître sans rupture du cycle de marche.
4. Dans une phase ultérieure, tester une rencontre simple avec détection, poursuite, attaque, dégâts, mort et objet récupérable.

## Commandes

Chaque action doit être accessible au clavier-souris et à la manette. Les futurs menus doivent aussi pouvoir se parcourir entièrement à la manette. Les [commandes du prototype](../README.md) utilisent Enhanced Input.

Réglages d’essai du personnage — marche à 4,5 m/s, sprint maintenu à 7,5 m/s, saut d’environ un mètre en théorie, caméra à 1,70 m du bas de la capsule et champ de vision de 95°. Le sprint n’a pas de coût pour ce test. Les réglages définitifs, l’endurance et les interactions restent à préciser. Les mouvements de caméra additionnels devront rester discrets et configurables.

Maintenir la commande d’accroupissement réduit la vitesse à 2,25 m/s et abaisse progressivement la vue à 1,06 m du bas de la capsule. Au relâchement, le personnage se redresse dès que la hauteur disponible le permet. La transition de caméra dure 0,20 s. Au stick droit, les faibles inclinaisons donnent une rotation plus fine. La vitesse maximale et la sensibilité de la souris sont conservées. Pour le bilan, vérifier les arrêts au pied d’un repère, les corrections lentes en visant et les inversions rapides de posture.

## Combat et progression envisagés

Les armes, la magie, le rythme et la difficulté restent ouverts. Si le combat est retenu, les impacts suivront les volumes physiques et les animations seront synchronisées avec les dégâts. Inventaire, équipement, artisanat, quêtes, dialogues et progression sont des pistes à long terme.

L’extension du monde pourra associer des zones composées à la main et une génération procédurale contrôlée. Les règles de placement devront préserver les itinéraires et la cohérence du terrain.
