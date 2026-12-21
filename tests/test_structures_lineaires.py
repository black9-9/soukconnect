from decimal import Decimal

import pytest

from soukconnect.actions_panier import (
    AjouterArticle,
    ChangerQuantite,
    Historique,
    RetirerArticle,
)
from soukconnect.catalogue import Catalogue, ProduitIntrouvable
from soukconnect.client import Client
from soukconnect.commande import Commande
from soukconnect.cooperative import Cooperative
from soukconnect.file_commandes import FileChainee, FileCommandes, FileVide
from soukconnect.paiement import PaiementLivraison
from soukconnect.panier import Panier
from soukconnect.pile import Pile, PileVide
from soukconnect.produit import ProduitEnStock


def produit(sku: str = "ARG-250", stock: int = 10) -> ProduitEnStock:
    return ProduitEnStock(sku, "Huile d'argan", Decimal("149.90"), stock)


def panier_neuf() -> Panier:
    return Panier(Client("Youssef Alaoui", "youssef@example.ma", "Casablanca"))


def commande_payee(sku: str) -> Commande:
    panier = panier_neuf()
    panier.ajouter(produit(sku), 1)
    commande = Commande.depuis_panier(panier)
    commande.payer(PaiementLivraison())
    return commande


def test_pile_est_lifo_et_expose_son_sommet():
    pile: Pile[int] = Pile()
    pile.empiler(1)
    pile.empiler(2)
    assert pile.sommet() == 2
    assert len(pile) == 2
    assert pile.depiler() == 2
    assert pile.depiler() == 1
    assert pile.est_vide()


def test_pile_vide_leve_une_exception():
    pile: Pile[int] = Pile()
    with pytest.raises(PileVide):
        pile.depiler()
    with pytest.raises(PileVide):
        pile.sommet()


def test_pile_vider_supprime_tous_les_elements():
    pile: Pile[int] = Pile()
    pile.empiler(1)
    pile.vider()
    assert pile.est_vide()


def test_file_chainee_est_fifo_et_iterable():
    file: FileChainee[int] = FileChainee()
    file.enfiler(1)
    file.enfiler(2)
    assert file.tete() == 1
    assert list(file) == [1, 2]
    assert len(file) == 2
    assert file.defiler() == 1
    assert file.defiler() == 2


def test_file_chainee_se_vide_proprement():
    file: FileChainee[str] = FileChainee()
    file.enfiler("dernier")
    assert file.defiler() == "dernier"
    assert file.est_vide()
    file.enfiler("nouveau")
    assert file.defiler() == "nouveau"


def test_file_chainee_vide_leve_une_exception():
    file: FileChainee[str] = FileChainee()
    with pytest.raises(FileVide):
        file.tete()
    with pytest.raises(FileVide):
        file.defiler()


def test_file_commandes_refuse_une_commande_non_payee():
    panier = panier_neuf()
    panier.ajouter(produit(), 1)
    commande = Commande.depuis_panier(panier)
    with pytest.raises(ValueError):
        FileCommandes().ajouter(commande)


def test_file_commandes_ajoute_consulte_et_defile_dans_l_ordre():
    file = FileCommandes()
    premiere = commande_payee("ARG-250")
    seconde = commande_payee("POT-12")
    file.ajouter(premiere)
    file.ajouter(seconde)
    assert file.consulter() is premiere
    assert file.position(premiere.numero) == 1
    assert file.position(seconde.numero) == 2
    assert len(file) == 2
    assert file.prochaine() is premiere
    assert file.consulter() is seconde


def test_file_commandes_vide_et_position_absente():
    file = FileCommandes()
    assert file.consulter() is None
    with pytest.raises(FileVide):
        file.prochaine()
    with pytest.raises(KeyError):
        file.position("SC-9999")


def test_retirer_article_est_annulable():
    panier = panier_neuf()
    article = produit()
    panier.ajouter(article, 3)
    historique = Historique()
    action = RetirerArticle(panier, article)
    historique.executer(action)
    assert panier.est_vide()
    assert historique.annuler() == action.description
    assert panier.quantite_de(article) == 3


def test_changer_quantite_est_annulable():
    panier = panier_neuf()
    article = produit()
    panier.ajouter(article, 2)
    historique = Historique()
    historique.executer(ChangerQuantite(panier, article, 5))
    assert panier.quantite_de(article) == 5
    historique.annuler()
    assert panier.quantite_de(article) == 2


def test_historique_retablit_et_nouvelle_action_efface_le_futur():
    panier = panier_neuf()
    article = produit()
    historique = Historique()
    ajout = AjouterArticle(panier, article, 2)
    historique.executer(ajout)
    assert historique.peut_annuler()
    assert historique.annuler() == ajout.description
    assert historique.peut_retablir()
    assert historique.retablir() == ajout.description
    historique.annuler()
    historique.executer(AjouterArticle(panier, article))
    assert not historique.peut_retablir()
    assert panier.quantite_de(article) == 1


def test_historique_vide_retourne_none():
    historique = Historique()
    assert historique.annuler() is None
    assert historique.retablir() is None
    assert not historique.peut_annuler()
    assert not historique.peut_retablir()


def test_catalogue_indexe_et_refuse_les_sku_dupliques():
    catalogue = Catalogue()
    article = produit()
    catalogue.ajouter(article)
    assert catalogue.trouver(article.sku) is article
    assert catalogue.rechercher_lineaire(article.sku) is article
    assert article.sku in catalogue
    assert len(catalogue) == 1
    with pytest.raises(ValueError):
        catalogue.ajouter(produit())
    with pytest.raises(ProduitIntrouvable):
        catalogue.trouver("POT-12")


def test_catalogue_retirer_maintient_l_index_de_cooperative():
    cooperative = Cooperative("Argan", "Essaouira")
    article = ProduitEnStock("ARG-250", "Huile", Decimal("10"), 5, cooperative)
    catalogue = Catalogue()
    catalogue.ajouter(article)
    assert catalogue.par_cooperative("Argan") == [article]
    assert catalogue.retirer(article.sku) is article
    assert catalogue.par_cooperative("Argan") == []
    assert article.sku not in catalogue


def test_cooperative_refuse_un_sku_deja_publie():
    cooperative = Cooperative("Argan", "Essaouira")
    article = ProduitEnStock("ARG-250", "Huile", Decimal("10"), 5, cooperative)
    cooperative.publier(article)
    doublon = ProduitEnStock("ARG-250", "Huile bis", Decimal("12"), 3, cooperative)
    with pytest.raises(ValueError):
        cooperative.publier(doublon)
