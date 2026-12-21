"""Files FIFO pour les commandes à préparer."""

from __future__ import annotations

from collections import deque
from collections.abc import Iterator

from soukconnect.commande import Commande, StatutCommande


class FileVide(Exception):
    """On a demandé le premier élément d'une file vide."""


class _Noeud[T]:
    __slots__ = ("suivant", "valeur")

    def __init__(self, valeur: T):
        self.valeur = valeur
        self.suivant: _Noeud[T] | None = None


class FileChainee[T]:
    """File chaînée : enfiler et défiler en O(1)."""

    def __init__(self) -> None:
        self._tete: _Noeud[T] | None = None
        self._queue: _Noeud[T] | None = None
        self._taille = 0

    def enfiler(self, valeur: T) -> None:
        noeud = _Noeud(valeur)
        if self._queue is None:
            self._tete = noeud
        else:
            self._queue.suivant = noeud
        self._queue = noeud
        self._taille += 1

    def defiler(self) -> T:
        if self._tete is None:
            raise FileVide("La file est vide")
        noeud = self._tete
        self._tete = noeud.suivant
        if self._tete is None:
            self._queue = None
        self._taille -= 1
        return noeud.valeur

    def tete(self) -> T:
        if self._tete is None:
            raise FileVide("La file est vide")
        return self._tete.valeur

    def est_vide(self) -> bool:
        return self._taille == 0

    def __len__(self) -> int:
        return self._taille

    def __iter__(self) -> Iterator[T]:
        noeud = self._tete
        while noeud is not None:
            yield noeud.valeur
            noeud = noeud.suivant


class FileCommandes:
    """Les commandes payées, à préparer dans leur ordre d'arrivée."""

    def __init__(self) -> None:
        self._file: deque[Commande] = deque()

    def ajouter(self, commande: Commande) -> None:
        """Ajoute une commande payée, sinon lève ValueError."""
        if commande.statut is not StatutCommande.PAYEE:
            raise ValueError("Seules les commandes payées peuvent être préparées")
        self._file.append(commande)

    def prochaine(self) -> Commande:
        """Retire et renvoie la première commande, ou lève FileVide."""
        if not self._file:
            raise FileVide("La file des commandes est vide")
        return self._file.popleft()

    def consulter(self) -> Commande | None:
        """Renvoie la première commande sans la retirer."""
        return self._file[0] if self._file else None

    def position(self, numero: str) -> int:
        """Renvoie le rang (1 = première commande), ou lève KeyError."""
        for rang, commande in enumerate(self._file, start=1):
            if commande.numero == numero:
                return rang
        raise KeyError(numero)

    def __len__(self) -> int:
        return len(self._file)
