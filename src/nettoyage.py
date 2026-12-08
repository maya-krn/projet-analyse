"""Fonctions de chargement et de nettoyage du jeu Online Retail (Kaggle).

Elles sont utilisées par les notebooks 01, 02 et 03.
Chaque fonction fait une seule tâche et renvoie un nouveau DataFrame :
le fichier brut n'est jamais modifié.
"""

from pathlib import Path

import pandas as pd

# Noms des colonnes : anglais (fichier Kaggle) -> français (analyse)
NOMS_COLONNES = {
    "InvoiceNo": "facture",
    "StockCode": "code_produit",
    "Description": "description",
    "Quantity": "quantite",
    "InvoiceDate": "date_facture",
    "UnitPrice": "prix_unitaire",
    "CustomerID": "id_client",
    "Country": "pays",
}

# Codes qui ne sont pas des produits : frais de port, frais bancaires,
# ajustements manuels, remises, dons, échantillons...
CODES_NON_PRODUITS = [
    "POST", "DOT", "M", "m", "C2", "D", "S", "B",
    "BANK CHARGES", "AMAZONFEE", "CRUK", "PADS",
]


def charger_donnees(chemin):
    """Lit le CSV Kaggle avec les bons types, et renomme les colonnes en français."""
    ventes = pd.read_csv(
        chemin,
        encoding="latin-1",
        dtype={"InvoiceNo": str, "StockCode": str, "Description": str,
               "CustomerID": "Int64", "Country": str},
    )
    ventes["InvoiceDate"] = pd.to_datetime(ventes["InvoiceDate"], format="%m/%d/%Y %H:%M")
    return ventes.rename(columns=NOMS_COLONNES)


def est_annulation(ventes):
    """Vrai pour les lignes d'annulation : le numéro de facture commence par C."""
    return ventes["facture"].str.startswith("C")


def est_ajustement(ventes):
    """Vrai pour les écritures comptables : le numéro de facture commence par A."""
    return ventes["facture"].str.startswith("A")


def est_non_produit(ventes):
    """Vrai pour les codes qui ne désignent pas un produit vendu (frais, bons cadeaux...)."""
    codes = ventes["code_produit"]
    return codes.isin(CODES_NON_PRODUITS) | codes.str.startswith("gift_")


def retirer_commandes_annulees(commandes, annulations):
    """Retire les commandes annulées ensuite à l'identique.

    Une commande est retirée si une annulation existe pour le même client,
    le même produit et la même quantité (au signe près).
    Une annulation ne retire qu'une seule commande : on numérote les
    lignes identiques (rang) des deux côtés pour les associer une à une.
    Renvoie les commandes gardées et le nombre de lignes retirées.
    """
    cles = ["id_client", "code_produit", "quantite"]
    annulees = annulations.assign(quantite=-annulations["quantite"])
    annulees = annulees.dropna(subset=["id_client"]).sort_values("date_facture")
    annulees["rang"] = annulees.groupby(cles).cumcount()
    annulees = annulees[cles + ["rang"]]

    commandes = commandes.sort_values("date_facture")
    rang = commandes.groupby(cles, dropna=False).cumcount()
    marquees = commandes.assign(rang=rang).merge(
        annulees, on=cles + ["rang"], how="left", indicator=True,
        validate="one_to_one",
    )
    assert len(marquees) == len(commandes)
    a_garder = (marquees["_merge"] == "left_only").to_numpy()
    return commandes[a_garder], int((~a_garder).sum())


def ajouter_colonnes_calculees(ventes):
    """Ajoute le montant de chaque ligne et les découpages de la date."""
    jours_fr = {
        "Monday": "lundi", "Tuesday": "mardi", "Wednesday": "mercredi",
        "Thursday": "jeudi", "Friday": "vendredi", "Saturday": "samedi",
        "Sunday": "dimanche",
    }
    ventes = ventes.copy()
    ventes["montant"] = ventes["quantite"] * ventes["prix_unitaire"]
    ventes["mois"] = ventes["date_facture"].dt.to_period("M").dt.to_timestamp()
    ventes["jour_semaine"] = ventes["date_facture"].dt.day_name().map(jours_fr)
    ventes["heure"] = ventes["date_facture"].dt.hour
    ventes["client_connu"] = ventes["id_client"].notna()
    return ventes


def charger_ventes_propres(dossier_processed):
    """Relit le fichier nettoyé produit par le notebook 02, avec les bons types."""
    chemin = Path(dossier_processed) / "ventes_propres.csv"
    return pd.read_csv(
        chemin,
        dtype={"facture": str, "code_produit": str, "id_client": "Int64"},
        parse_dates=["date_facture", "mois"],
    )
