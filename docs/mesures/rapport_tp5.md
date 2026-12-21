# Rapport de mesures · TP5

> Transparence : les prédictions de complexité de ce rapport ont été préparées avec l'assistance d'IA. Elles ne sont donc pas présentées comme un travail réalisé « IA éteinte ».

Machine : Intel Core i7-13620H, 15,6 Go de mémoire, Windows, Python 3.15.0. Mesures en médiane de cinq séries, sur 20 fourchettes de prix reproductibles à graine fixe.

## 1. Prédictions

| Opération | Complexité prédite | Temps à n = 100 000 si n = 1 000 vaut 1 unité |
|---|---|---:|
| Filtre linéaire d'une fourchette, résultats triés | O(n + k log k) | environ 100 |
| Recherche par fourchette dans l'arbre aléatoire | O(h + k), h attendu O(log n) | environ 1 à 2 |
| Liste triée + `bisect` | O(log n + k) | environ 1 à 2 |
| Construire l'arbre avec des prix déjà triés | O(n²) | doubler n multiplie le temps par environ 4 |

Les fourchettes sont dimensionnées pour obtenir environ dix résultats, donc `k` reste petit devant `n`.

## 2. Mesures

| n | Hauteur de l'arbre | Linéaire (ms/requête) | Arbre (ms/requête) | Bisect (ms/requête) |
|---:|---:|---:|---:|---:|
| 1 000 | 23 | 0.06408 | 0.00230 | 0.00065 |
| 10 000 | 30 | 0.67808 | 0.00548 | 0.00185 |
| 100 000 | 39 | 7.35684 | 0.00240 | 0.00125 |

Construction de l'ABR aléatoire : 2.2 ms, 27.9 ms et 335.0 ms pour 1 000, 10 000 et 100 000 produits respectivement.

Construction de l'arbre dégénéré (hauteur attendue `n`) :

| n | Hauteur | Construction (ms) |
|---:|---:|---:|
| 1 000 | 1 000 | 51.5 |
| 2 000 | 2 000 | 223.5 |
| 4 000 | 4 000 | 800.3 |

![Courbe temps = f(n)](courbe_tp5.png)

## 3. Interprétation

La recherche linéaire est multipliée par 10.58 puis 10.85 lorsque `n` est multiplié par 10, ce qui confirme une croissance proche de `O(n)`. Les recherches par ABR et `bisect` sont très rapides, mais leurs temps absolus sont de quelques microsecondes : les petits échantillons, les constantes, le cache et le coût des comparaisons de `Decimal` rendent leurs rapports bruités et non monotones. L'arbre aléatoire grandit en hauteur de 23 à 39 niveaux ; dans l'arbre dégénéré, la hauteur vaut `n` et le temps de construction est multiplié par 4.34 puis 3.58 quand `n` double, conforme à l'ordre quadratique attendu. Pour l'écran « produits entre 100 et 300 DH », l'ABR retourne les produits triés en `O(h + k)` et peut être pertinent si sa hauteur reste faible ; l'insertion aléatoire observée ici ne garantit toutefois pas l'équilibrage en production.
