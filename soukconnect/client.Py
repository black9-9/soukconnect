import re

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$", re.IGNORECASE)


class Client:
    """Client de la place de marché Souk Connect."""

    def __init__(self, nom, email, ville, est_pro=False):
        if not isinstance(nom, str) or not nom.strip():
            raise ValueError("Le nom du client est obligatoire.")
        if not isinstance(email, str) or not _EMAIL_RE.fullmatch(email.strip()):
            raise ValueError(f"Adresse e-mail invalide : {email!r}")

        self._nom = nom.strip()
        self._email = email.strip().lower()
        self._ville = ville
        self._est_pro = bool(est_pro)

    @property
    def nom(self):
        return self._nom

    @property
    def email(self):
        return self._email

    @property
    def ville(self):
        return self._ville

    def est_pro(self):
        return self._est_pro

    def __eq__(self, other):
        if not isinstance(other, Client):
            return NotImplemented
        return self._email == other._email

    def __hash__(self):
        return hash(self._email)

    def __repr__(self) -> str:
        return (
            f"Client(nom={self._nom!r}, email={self._email!r}, "
            f"ville={self._ville!r}, est_pro={self._est_pro})"
        )
