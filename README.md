# Analyse des ventes d'une boutique en ligne de cadeaux (2010-2011)

Mini projet du module *Python pour l'analyse de données*.

## La question étudiée

Une boutique en ligne anglaise vend des cadeaux, surtout à des professionnels (grossistes).
**Quand, où, quoi et à qui vend-elle ?**

1. **Évolution :** comment le chiffre d'affaires évolue-t-il au fil des mois ? Y a-t-il une saison forte ?
2. **Moment d'achat :** quels jours et quelles heures concentrent les commandes ?
3. **Pays :** hors Royaume-Uni, quels pays et quels continents rapportent le plus ? Leur panier moyen est-il différent ?
4. **Produits :** quels produits rapportent le plus ? Lesquels sont le plus annulés ?
5. **Clients :** les clients reviennent-ils ? Quelle part du chiffre d'affaires vient des meilleurs clients ?

## Les données

| | |
|---|---|
| **Jeu** | *E-Commerce Data* (Kaggle) : https://www.kaggle.com/datasets/carrie1/ecommerce-data |
| **Source d'origine** | *Online Retail*, UCI Machine Learning Repository : https://archive.ics.uci.edu/dataset/352/online+retail |
| **Licence** | CC BY 4.0 (source UCI) : usage libre en citant l'auteur |
| **Citation** | Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33 |
| **Période** | du 01/12/2010 au 09/12/2011 |
| **Taille** | 541 909 lignes, 8 colonnes, 45 Mo |
| **Téléchargé le** | 08/12/2026 |

| Colonne | Contenu |
|---|---|
| `InvoiceNo` | Numéro de facture. Commence par `C` si c'est une annulation |
| `StockCode` | Code du produit |
| `Description` | Nom du produit |
| `Quantity` | Quantité |
| `InvoiceDate` | Date et heure de la facture |
| `UnitPrice` | Prix unitaire, en livres sterling (£) |
| `CustomerID` | Numéro du client |
| `Country` | Pays du client |

**Seconde table, construite à la main :** `data/raw/pays.csv` (nom français, continent, membre de l'UE en 2011).
Elle sert à la jointure du notebook 03.

### Récupérer les données

Le fichier fait 45 Mo : il n'est pas dans Git.

1. Aller sur https://www.kaggle.com/datasets/carrie1/ecommerce-data (compte Kaggle gratuit).
2. Cliquer sur **Download**, puis dézipper.
3. Placer `data.csv` dans `data/raw/` (sans le renommer).

## Installation

```bash
git clone <url-du-depot>
cd projet-analyse
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS et Linux
source .venv/bin/activate
pip install -r requirements.txt
```

Dans VS Code : ouvrir un notebook, puis **Select Kernel › Python Environments › .venv**.

## Ordre d'exécution

Lancer chaque notebook avec **Restart** puis **Run All**, dans cet ordre :

| Notebook | Rôle | Produit |
|---|---|---|
| `notebooks/01_exploration.ipynb` | Inspecter les données, sans rien modifier | Constats et décisions |
| `notebooks/02_nettoyage.ipynb` | Nettoyer, avec un journal chiffré | `data/processed/ventes_propres.csv`, `annulations.csv`, `journal_nettoyage.csv` |
| `notebooks/03_analyse.ipynb` | Jointure, agrégations, analyse dans le temps, graphiques | `figures/*.png` |

Les fonctions réutilisées sont dans `src/nettoyage.py`.

## Structure

```
projet-analyse/
├── data/
│   ├── raw/             fichiers d'origine, jamais modifiés (data.csv, pays.csv)
│   └── processed/       fichiers nettoyés, produits par le notebook 02
├── notebooks/           numérotés dans l'ordre d'exécution
├── src/nettoyage.py     fonctions de chargement et de nettoyage
├── figures/             graphiques enregistrés
├── requirements.txt
├── .gitignore
└── README.md
```

## Le nettoyage en bref

| Étape | Décision | Lignes |
|---|---|---|
| 1 | Doublons exacts supprimés | 5 268 |
| 2 | Annulations (factures `C`) mises à part | 9 251 |
| 3 | Écritures comptables (factures `A`) supprimées | 3 |
| 4 | Quantités négatives (corrections de stock) supprimées | 1 336 |
| 5 | Prix nuls supprimés | 1 174 |
| 6 | Codes non produits (port, frais, bons cadeaux) supprimés | 2 340 |
| 7 | Commandes annulées ensuite à l'identique retirées | 3 083 |
| 7 bis | Grosses quantités **gardées** (grossistes) | 0 |
| 8 | Clients manquants **gardés**, signalés par `client_connu` | 131 387 |

Résultat : **519 454 lignes de ventes** (95,9 % du fichier), soit **9,85 millions £** de chiffre d'affaires.
Le détail et les raisons sont dans le notebook 02.

## Principaux résultats

**1. Les ventes explosent avant Noël.** Septembre à novembre 2011 font 41 % du chiffre d'affaires de janvier à novembre.
Novembre 2011 est le meilleur mois (1,44 million £).

![Chiffre d'affaires par mois](figures/01_ca_par_mois.png)

**2. On commande en semaine, autour de midi, jamais le samedi.** 78 % des commandes arrivent entre 10 h et 15 h.

![Commandes par jour et par heure](figures/03_commandes_jour_heure.png)

**3. Le Royaume-Uni fait 85 % du chiffre d'affaires.** Hors Royaume-Uni : Pays-Bas, Irlande, Allemagne, France.
Les Pays-Bas ont seulement 9 clients, mais un panier moyen de 3 048 £.

**4. Un catalogue très éclaté.** Le présentoir à gâteaux est n° 1 (170 000 £), mais les 10 premiers produits ne font que 8 % du chiffre d'affaires.
Les annulations sont rares (4,6 % du montant commandé).

**5. Des clients fidèles.** 65 % des clients reviennent. Les 10 % meilleurs clients font 60 % du chiffre d'affaires.

![Fidélité des clients](figures/06_fidelite_clients.png)

## Limites

- Une seule année : on ne peut pas dire si la hausse d'automne revient chaque année.
- Décembre 2011 ne compte que 9 jours.
- 25 % des lignes n'ont pas de client : la question 5 ne porte que sur les clients connus (85 % du chiffre d'affaires).
- Pas de coûts : on parle de chiffre d'affaires, pas de bénéfice.
- Le lien entre une annulation et sa commande est approché (même client, produit et quantité).
- Hors Europe de l'Ouest, peu de clients par pays : un seul client peut changer un classement.
- Grossistes et particuliers sont mélangés : le fichier ne dit pas qui est qui.
