# Sprites à huit directions

[Accueil](../README.md) · [Critères visuels](ART_DIRECTION.md)

Spécification à implémenter et à tester. Commencer par le repos (Idle) et la marche (Walk).

## Sélection de la vue

1. Conserver l’orientation physique de la créature pour ses déplacements, ses collisions et sa navigation.
2. Projeter sur le plan horizontal son vecteur avant et le vecteur allant de la créature vers la caméra. Utiliser la position de la caméra, même si le joueur regarde ailleurs.
3. Calculer l’angle signé avec les projections sur les axes droit et avant de la créature. La convention proposée utilise `atan2(droite, avant)` en degrés, ramené dans [0, 360[.
4. Choisir le secteur de 45° le plus proche. Conserver le secteur courant légèrement au-delà de sa frontière de 22,5° pour éviter les oscillations. Régler cette marge par essai et calculer les écarts sur le cercle.
5. Orienter uniquement le plan visuel vers la caméra autour de l’axe vertical. Si la projection est presque nulle, tester le maintien de la dernière vue valide.

| Angle central | Vue depuis la position de la caméra |
| --- | --- |
| 0° | Face |
| 45° | Trois-quarts avant droit |
| 90° | Profil droit |
| 135° | Trois-quarts arrière droit |
| 180° | Dos |
| 225° | Trois-quarts arrière gauche |
| 270° | Profil gauche |
| 315° | Trois-quarts avant gauche |

La droite est celle de la créature. Pour une même action, transférer la progression relative du cycle au changement de vue, même si les Flipbooks ont des durées différentes. Prévoir des réglages de cadence, durée, boucle, priorité, ancrage et échelle. Éviter le miroir automatique pour les détails asymétriques.

## Tests à réaliser

- Tour complet autour d’une créature immobile, puis rotation de la créature seule. Vérifier les huit vues, la transition 359°/0° et les frontières de secteur.
- Déplacement simultané, recul et pas latéraux. Contrôler que la direction du mouvement ne remplace pas l’orientation réelle et que la marche reste continue.
- Pente, caméra très proche ou en surplomb. Contrôler les pieds, la stabilité de la vue et les collisions.
- Plusieurs créatures visibles. Vérifier l’indépendance des animations et mesurer le coût des mises à jour.

Course, attaque, réaction aux dégâts et mort viendront selon les besoins validés.
