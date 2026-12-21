"""Arbre des catégories du catalogue (pattern Composite)."""

from __future__ import annotations

from collections import deque
from decimal import Decimal

from soukconnect.produit import Produit

SEPARATEUR = " › "


class Categorie:
    """Un nœud de l'arbre, avec ses produits et ses sous-catégories."""

    def __init__(self, nom: str):
        if not nom.strip():
            raise ValueError("Le nom de la catégorie est obligatoire")
        self.nom = nom.strip()
        self._parent: Categorie | None = None
        self._enfants: list[Categorie] = []
        self._produits: list[Produit] = []

    def ajouter_sous_categorie(self, nom: str) -> Categorie:
        nom = nom.strip()
        if not nom:
            raise ValueError("Le nom de la catégorie est obligatoire")
        if any(enfant.nom == nom for enfant in self._enfants):
            raise ValueError(f"« {nom} » existe déjà sous « {self.nom} »")
        enfant = Categorie(nom)
        enfant._parent = self
        self._enfants.append(enfant)
        return enfant

    def ajouter_produit(self, produit: Produit) -> None:
        self._produits.append(produit)

    @property
    def parent(self) -> Categorie | None:
        return self._parent

    @property
    def enfants(self) -> tuple[Categorie, ...]:
        return tuple(self._enfants)

    @property
    def produits(self) -> tuple[Produit, ...]:
        return tuple(self._produits)

    def nombre_produits(self) -> int:
        """Nombre de produits dans ce nœud et ses descendants."""
        return len(self._produits) + sum(enfant.nombre_produits() for enfant in self._enfants)

    def profondeur(self) -> int:
        niveau = 0
        noeud = self
        while noeud._parent is not None:
            niveau += 1
            noeud = noeud._parent
        return niveau

    def chemin(self) -> str:
        """Fil d'Ariane depuis la racine jusqu'à cette catégorie."""
        noms: list[str] = []
        noeud: Categorie | None = self
        while noeud is not None:
            noms.append(noeud.nom)
            noeud = noeud._parent
        return SEPARATEUR.join(reversed(noms))

    def valeur_stock(self) -> Decimal:
        """Valeur du stock de la catégorie et de toutes ses sous-catégories."""
        valeur_locale = sum(
            (produit.valeur_stock() for produit in self._produits),
            Decimal("0"),
        )
        return valeur_locale + sum(
            (enfant.valeur_stock() for enfant in self._enfants),
            Decimal("0"),
        )

    def tous_les_produits(self) -> list[Produit]:
        """Parcours en profondeur préfixe : nœud, puis enfants."""
        produits = list(self._produits)
        for enfant in self._enfants:
            produits.extend(enfant.tous_les_produits())
        return produits

    def trouver(self, nom: str) -> Categorie | None:
        """Recherche en profondeur d'une catégorie par son nom."""
        if self.nom == nom:
            return self
        for enfant in self._enfants:
            trouvee = enfant.trouver(nom)
            if trouvee is not None:
                return trouvee
        return None

    def hauteur(self) -> int:
        """Nombre de niveaux sous ce nœud (une feuille a une hauteur de zéro)."""
        if not self._enfants:
            return 0
        return 1 + max(enfant.hauteur() for enfant in self._enfants)

    def parcours_largeur(self) -> list[str]:
        """Noms de catégories niveau par niveau."""
        noms: list[str] = []
        file = deque([self])
        while file:
            noeud = file.popleft()
            noms.append(noeud.nom)
            file.extend(noeud._enfants)
        return noms

    def afficher(self, niveau: int = 0) -> str:
        lignes = [f"{'  ' * niveau}{self.nom} ({self.nombre_produits()})"]
        for enfant in self._enfants:
            lignes.append(enfant.afficher(niveau + 1))
        return "\n".join(lignes)
