"""TP5 : comparer filtre linéaire, arbre binaire et liste triée avec bisect."""

from __future__ import annotations

import bisect
import csv
import random
import sys
import time
from decimal import Decimal
from pathlib import Path

from mesures.outils_mesure import mediane_ms, sku_numero
from soukconnect.arbre_prix import ArbrePrix, filtrer_lineaire
from soukconnect.produit import ProduitEnStock

DOSSIER_RESULTATS = Path("docs/mesures")
NB_REQUETES = 20
RESULTATS_ATTENDUS = 10


def generer_produits(n: int, hasard: random.Random) -> list[ProduitEnStock]:
    produits = []
    for i in range(n):
        centimes = hasard.randint(1_000, 90_000)
        prix = Decimal(centimes) / 100
        produits.append(ProduitEnStock(sku_numero(i), f"Article {i}", prix, 1))
    return produits


def generer_fourchettes(
    n: int,
    hasard: random.Random,
) -> list[tuple[Decimal, Decimal]]:
    largeur = Decimal(890 * RESULTATS_ATTENDUS) / n
    fourchettes = []
    for _ in range(NB_REQUETES):
        bas = Decimal(hasard.randint(1_000, 80_000)) / 100
        fourchettes.append((bas, bas + largeur))
    return fourchettes


def requetes_lineaires(
    produits: list[ProduitEnStock],
    fourchettes: list[tuple[Decimal, Decimal]],
) -> None:
    for bas, haut in fourchettes:
        filtrer_lineaire(produits, bas, haut)


def requetes_arbre(
    arbre: ArbrePrix,
    fourchettes: list[tuple[Decimal, Decimal]],
) -> None:
    for bas, haut in fourchettes:
        arbre.rechercher_intervalle(bas, haut)


def requetes_dichotomie(
    tries: list[ProduitEnStock],
    prix_tries: list[Decimal],
    fourchettes: list[tuple[Decimal, Decimal]],
) -> None:
    """Liste triée par prix + bisect : O(log n + k) par requête."""
    for bas, haut in fourchettes:
        debut = bisect.bisect_left(prix_tries, bas)
        fin = bisect.bisect_right(prix_tries, haut)
        tries[debut:fin]


def construire_arbre(produits: list[ProduitEnStock]) -> ArbrePrix:
    arbre = ArbrePrix()
    for produit in produits:
        arbre.inserer(produit)
    return arbre


def par_requete(duree_ms: float) -> float:
    return round(duree_ms / NB_REQUETES, 5)


def mesurer_taille(n: int) -> dict[str, int | float]:
    hasard = random.Random(n)
    produits = generer_produits(n, hasard)
    fourchettes = generer_fourchettes(n, hasard)

    debut = time.perf_counter()
    arbre = construire_arbre(produits)
    construction_ms = (time.perf_counter() - debut) * 1000
    tries = sorted(produits, key=lambda produit: produit.prix)
    prix_tries = [produit.prix for produit in tries]

    return {
        "n": n,
        "hauteur_arbre": arbre.hauteur(),
        "construction_arbre_ms": round(construction_ms, 1),
        "lineaire_ms": par_requete(mediane_ms(requetes_lineaires, produits, fourchettes)),
        "arbre_ms": par_requete(mediane_ms(requetes_arbre, arbre, fourchettes)),
        "dichotomie_ms": par_requete(
            mediane_ms(requetes_dichotomie, tries, prix_tries, fourchettes)
        ),
    }


def mesurer_arbre_degenere() -> list[tuple[int, int, float]]:
    """Insérer des prix déjà triés : chaque insertion parcourt la branche."""
    lignes = []
    for n in [1_000, 2_000, 4_000]:
        produits = [
            ProduitEnStock(sku_numero(i), "A", Decimal(i + 1), 1)
            for i in range(n)
        ]
        debut = time.perf_counter()
        arbre = construire_arbre(produits)
        lignes.append((n, arbre.hauteur(), (time.perf_counter() - debut) * 1000))
    return lignes


def tracer(resultats: list[dict[str, int | float]], fichier: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    tailles = [resultat["n"] for resultat in resultats]
    figure, axe = plt.subplots(figsize=(7, 4.5))
    series = [
        ("lineaire_ms", "Filtre linéaire O(n)"),
        ("arbre_ms", "Arbre binaire O(h + k)"),
        ("dichotomie_ms", "Liste triée + bisect O(log n + k)"),
    ]
    for cle, etiquette in series:
        axe.plot(
            tailles,
            [resultat[cle] for resultat in resultats],
            marker="o",
            label=etiquette,
        )
    axe.set_xscale("log")
    axe.set_yscale("log")
    axe.set_xlabel("Nombre de produits n (échelle log)")
    axe.set_ylabel("Temps par requête, en ms (échelle log)")
    axe.set_title("Recherche des produits dans une fourchette de prix")
    axe.grid(True, which="both", alpha=0.3)
    axe.legend()
    figure.tight_layout()
    figure.savefig(fichier, dpi=150)
    plt.close(figure)
    print(f"Courbe enregistrée : {fichier}")


def main() -> None:
    tailles = [1_000, 10_000, 100_000]
    if "--grand" in sys.argv:
        tailles.append(1_000_000)
    DOSSIER_RESULTATS.mkdir(parents=True, exist_ok=True)

    resultats = []
    print(f"{'n':>9}|{'h':>4}|{'linéaire':>10}|{'arbre':>9}|{'bisect':>9} (ms/requête)")
    for n in tailles:
        resultat = mesurer_taille(n)
        resultats.append(resultat)
        print(
            f"{n:>9}|{resultat['hauteur_arbre']:>4}|"
            f"{resultat['lineaire_ms']:>10.4f}|"
            f"{resultat['arbre_ms']:>9.4f}|"
            f"{resultat['dichotomie_ms']:>9.4f}"
        )

    chemin_csv = DOSSIER_RESULTATS / "resultats_tp5.csv"
    with chemin_csv.open("w", newline="", encoding="utf-8") as fichier:
        ecrivain = csv.DictWriter(fichier, fieldnames=list(resultats[0]))
        ecrivain.writeheader()
        ecrivain.writerows(resultats)
    print(f"Résultats enregistrés : {chemin_csv}")

    print("\nArbre dégénéré (prix insérés dans l'ordre croissant) :")
    for n, hauteur, duree in mesurer_arbre_degenere():
        print(f"n = {n:>5} : hauteur {hauteur:>5}, construction en {duree:8.1f} ms")

    tracer(resultats, DOSSIER_RESULTATS / "courbe_tp5.png")


if __name__ == "__main__":
    main()
