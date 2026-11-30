# Point d'entrée du projet : TSP sur 20 villes d'Algérie (départ et retour à Alger).
#
# Lance les 6 méthodes, affiche les résultats dans la console, puis génère
# les graphiques dans le dossier "resultats/".
#
# Utilisation :
#   python main.py                 # exécution normale (fenêtres matplotlib)
#   python main.py --seed 42       # résultats reproductibles
#   python main.py --no-show       # enregistre les images sans les afficher

import argparse
import os
import random
import time

from src.tsp_core import charger_villes, afficher_trajet, cout_trajet
from src.algo_basic import recherche_aleatoire, recherche_locale, hill_climbing
from src.algo_meta import recuit_simule, recherche_tabou, algorithme_genetique
from src import visualization as viz


# Chemin construit a partir de main.py : fonctionne quel que soit le dossier courant.
FICHIER_VILLES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "AlgeriaCities.csv")

# (nom affiché, fonction, paramètres). L'ordre fixe aussi la couleur de chaque méthode.
METHODES = [
    ("Recherche aléatoire", recherche_aleatoire, {"nombre_iterations": 10000}),
    ("Recherche locale", recherche_locale, {"nombre_iterations": 5000}),
    ("Hill climbing", hill_climbing, {}),
    ("Recuit simulé", recuit_simule, {}),
    ("Recherche tabou", recherche_tabou, {"nb_iterations": 500, "taille_tabou": 20}),
    ("Algorithme génétique", algorithme_genetique, {"taille_population": 100, "nb_generations": 500}),
]


def executer(nom, fonction, params, villes, couleur):
    """Lance une méthode et normalise son résultat dans un dictionnaire.

    algo_basic retourne seulement le trajet ; algo_meta retourne
    (trajet, cout, historique). Les deux formes sont acceptées.
    """
    debut = time.time()
    sortie = fonction(villes, **params)
    duree = time.time() - debut

    if isinstance(sortie, tuple):
        trajet, cout, historique = sortie
    else:
        trajet, historique = sortie, None
        cout = cout_trajet(trajet, villes)

    return {"nom": nom, "trajet": trajet, "cout": cout, "historique": historique,
            "duree": duree, "couleur": couleur}


def main():
    parser = argparse.ArgumentParser(description="TSP - méta-heuristiques sur 20 villes d'Algérie")
    parser.add_argument("--seed", type=int, default=None, help="graine aléatoire (reproductibilité)")
    parser.add_argument("--no-show", action="store_true", help="ne pas ouvrir les fenêtres graphiques")
    parser.add_argument("--dossier", default="resultats", help="dossier des images générées")
    args = parser.parse_args()

    if args.seed is not None:
        random.seed(args.seed)
    afficher = not args.no_show

    villes = charger_villes(FICHIER_VILLES)
    print(f"{len(villes)} villes chargées, départ : {villes[0][0]}\n")

    resultats = []
    for k, (nom, fonction, params) in enumerate(METHODES):
        print("=" * 70)
        print(nom)
        print("=" * 70)
        r = executer(nom, fonction, params, villes, viz.COULEURS[k])
        afficher_trajet(r["trajet"], villes)
        print(f"Temps d'exécution : {r['duree']:.2f} s\n")
        resultats.append(r)

    # Tableau récapitulatif, trié du plus court au plus long.
    print("=" * 70)
    print("RÉCAPITULATIF")
    print("=" * 70)
    print(f"{'Méthode':<24} {'Distance (km)':>14} {'Temps (s)':>10}")
    for r in sorted(resultats, key=lambda r: r["cout"]):
        print(f"{r['nom']:<24} {r['cout']:>14.2f} {r['duree']:>10.2f}")

    meilleur = min(resultats, key=lambda r: r["cout"])
    print(f"\nMeilleure méthode : {meilleur['nom']} ({meilleur['cout']:.2f} km)")

    # Graphiques.
    images = [
        viz.tracer_villes(villes, args.dossier, afficher),
        viz.tracer_trajets(resultats, villes, args.dossier, afficher),
        viz.tracer_meilleur(meilleur, villes, args.dossier, afficher),
        viz.tracer_comparaison(resultats, args.dossier, afficher),
        viz.tracer_convergence(resultats, args.dossier, afficher),
    ]
    print("\nImages enregistrées :")
    for chemin in images:
        if chemin:
            print("  " + chemin)


if __name__ == "__main__":
    main()
