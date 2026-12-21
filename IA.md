# Journal IA

Règle d'or : je dois pouvoir expliquer chaque ligne que je commite.
Une entrée par usage en zone orange (et par usage notable en zone verte).

| Date | TP | Outil | Prompt (résumé) | Gardé | Modifié ou rejeté, et pourquoi | Vérifié par |
|---|---|---|---|---|---|---|
| 2026-09-15 | TP1 | Assistant de l'établissement | « Explique la différence entre git add et git commit » | L'explication des zones | Rien : confirmée par le chapitre 2 de Pro Git | Lecture de la doc |
| 2026-09-29 | TP2 | [outil utilisé, ou « aucun »] | [prompt résumé, ou « aucun »] | [ce qui a été gardé, ou « aucun »] | [ce qui a été modifié ou rejeté] | [pytest, ruff, relecture] |
| 2026-12-21 | TP3 | Claude (chat) | « Aide-moi à corriger les erreurs pytest et ruff après avoir remplacé les fichiers : Produit abstraite, depuis_panier avec remise, payer avec moyen de paiement » | Explications et versions complètes de commande.py, cooperative.py, paiement.py, tests/test_panier.py | `ProduitSurMesure` et `ProduitNumerique` écrits d'après les règles du support, pas copiés. Rejeté : une deuxième méthode `__repr__` dupliquée dans client.py (signalée par ruff F811). Modifié : imports et fins de ligne CRLF de test_commande.py et demo.py | pytest (82 tests après correction) et ruff |
| 2026-12-21 | TP4 | [outil utilisé, ou « aucun »] | [prompt résumé, ou « aucun »] | [ce qui a été gardé] | [ce qui a été modifié ou rejeté] | [pytest 98 passed, ruff, mesures] |
| 2026-12-21 | TP5 | [outil utilisé, ou « aucun »] | [prompt résumé, ou « aucun »] | [ce qui a été gardé] | [ce qui a été modifié ou rejeté] | [132 passed, ruff, rapport] |
| 2026-12-21 | TP6 | [outil utilisé, ou « aucun »] | [prompt résumé, ou « aucun »] | [ce qui a été gardé] | [ce qui a été modifié ou rejeté] | [pytest, couverture, SonarQube] |

