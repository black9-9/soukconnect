# Prédictions · TP4

## Avant la mesure

| Besoin de SoukConnect | Structure choisie | Opération dominante | Complexité prédite |
|---|---|---|---|
| Annuler la dernière modification du panier | Deux piles (LIFO) | Consulter/dépiler le sommet | O(1) |
| Préparer les commandes dans l'ordre d'arrivée | File `deque` (FIFO) | Ajouter/retirer en tête | O(1) par commande |
| Retrouver un produit par sa référence (SKU) | Dictionnaire | Recherche par clé | O(1) en moyenne |
| Retirer le premier élément d'une liste Python (`list.pop(0)`) | Liste dynamique | Décaler les éléments | O(n) par retrait |

Si une recherche linéaire prend 1 unité pour 1 000 produits, elle devrait prendre environ **100 unités** pour 100 000 produits : le nombre d'éléments est multiplié par 100.

## Mesures

Médiane de cinq séries, temps en millisecondes. La recherche porte sur le dernier SKU (pire cas pour le parcours linéaire). Les temps sont propres à cette machine et incluent la vidange complète de la liste ou de la deque.

| n | Recherche linéaire (ms) | Index dict (ms) | Vidange `pop(0)` (ms) | Vidange `popleft()` (ms) |
|---:|---:|---:|---:|---:|
| 1 000 | 0.03074 | 0.00009 | 0.09910 | 0.03270 |
| 10 000 | 0.29715 | 0.00008 | 6.42250 | 0.28990 |
| 100 000 | 3.59354 | 0.00008 | 812.47290 | 3.43360 |

## Interprétation

- Quand `n` est multiplié par 10, la recherche linéaire est multipliée par environ 9.7 puis 12.1 : cela correspond à O(n), les écarts venant du bruit de mesure.
- La recherche par dictionnaire reste autour de 0.00008 ms : elle est en O(1) en moyenne.
- Pour la vidange complète, `pop(0)` est multiplié par environ 64.8 puis 126.5. Chaque retrait décale les éléments restants ; répété `n` fois, le coût total est O(n²).
- La deque est multipliée par environ 8.9 puis 11.8 pour une vidange dix fois plus grande : chaque retrait en tête coûte O(1), soit O(n) pour vider la file.
- Un unique `pop(0)` paraît instantané parce que le déplacement de quelques éléments est rapide. Le coût devient visible quand il faut répéter ce décalage sur toute la liste.
