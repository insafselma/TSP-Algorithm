# Random, Local Search, Hill Climbing

from src.tsp_core import *
def recherche_aleatoire(villes, nombre_iterations=10000):
    best = trajet_aleatoire(len(villes))               # solution initiale au hasard
    cout_best = cout_trajet(best, villes)

    for i in range(nombre_iterations):
        s = trajet_aleatoire(len(villes))              # nouvelle solution au hasard
        cout_s = cout_trajet(s, villes)
        if cout_s < cout_best:                         # si elle est meilleure, on la garde
            best = s
            cout_best = cout_s
    return best


if __name__ == "__main__":
    villes = charger_villes("algeria_20_cities_xy.csv")
    solution = recherche_aleatoire(villes, 10000)
    afficher_trajet(solution, villes)
    # tracer_trajet(solution, villes, "Recherche aléatoire")

def recherche_locale(villes, nombre_iterations=5000):
    courant = trajet_aleatoire(len(villes))
    cout_courant = cout_trajet(courant, villes)

    for i in range(nombre_iterations):
        voisin = voisin_aleatoire(courant)             # un seul voisin au hasard
        cout_voisin = cout_trajet(voisin, villes)
        if cout_voisin < cout_courant:                 # premier voisin meilleur -> on le prend
            courant = voisin
            cout_courant = cout_voisin
    return courant


if __name__ == "__main__":
    villes = charger_villes("algeria_20_cities_xy.csv")
    solution = recherche_locale(villes, 5000)
    afficher_trajet(solution, villes)
    # tracer_trajet(solution, villes, "Recherche locale")

def hill_climbing(villes):
    courant = trajet_aleatoire(len(villes))            # 1. point de départ au hasard
    cout_courant = cout_trajet(courant, villes)

    while True:
        voisins = tous_les_voisins(courant)            # 2. tous les voisins
        meilleur = meilleur_voisin(voisins, villes)    # 3. le meilleur d'entre eux
        cout_meilleur = cout_trajet(meilleur, villes)

        if cout_meilleur < cout_courant:               # 4. s'il est meilleur, on y va
            courant = meilleur
            cout_courant = cout_meilleur
        else:                                          # 5. sinon on s'arrête
            break
    return courant


if __name__ == "__main__":
    villes = charger_villes("algeria_20_cities_xy.csv")
    solution = hill_climbing(villes)
    afficher_trajet(solution, villes)
    # tracer_trajet(solution, villes, "Hill Climbing")
