# Simulated Annealing, Tabu, Genetic
#
# Chaque algorithme retourne le même triplet :
#   (meilleur_trajet, meilleur_cout, historique)
# historique : liste du meilleur coût trouvé à chaque itération/génération,
# utilisée pour tracer les courbes de convergence.


# Module math : fournit exp() pour la probabilité d'acceptation du recuit simulé.
import math
# Module random : tirages aléatoires (acceptation, sélection, etc.).
import random
# deque : file à taille limitée, idéale pour la liste tabou (les anciens
# mouvements sortent automatiquement quand la liste est pleine).
from collections import deque

# Fonctions communes définies dans tsp_core.
from src.tsp_core import (
    cout_trajet,
    trajet_aleatoire,
    echanger,
    voisin_aleatoire,
    croisement,
    mutation,
    choisir_parent,
)


# ---------------------------------------------------------------------------
# 1) Recuit simulé
# ---------------------------------------------------------------------------
# Principe : on part d'un trajet aléatoire et on teste un voisin aléatoire.
# - Si le voisin est meilleur, on l'accepte toujours.
# - S'il est moins bon, on l'accepte avec la probabilité exp(-delta / T).
# La température T diminue progressivement : au début on explore beaucoup
# (on accepte souvent de mauvais voisins), à la fin on n'accepte presque
# plus que les améliorations.
def recuit_simule(villes, temperature_initiale=1000.0, refroidissement=0.995,
                  temperature_min=0.01, iterations_par_palier=100):
    """Recuit simulé pour le TSP. Retourne (meilleur_trajet, meilleur_cout, historique)."""
    # actuel : solution courante, initialisée au hasard (Alger en tête).
    actuel = trajet_aleatoire(len(villes))
    # cout_actuel : distance totale de la solution courante.
    cout_actuel = cout_trajet(actuel, villes)

    # meilleur / meilleur_cout : meilleure solution rencontrée depuis le début.
    meilleur = actuel
    meilleur_cout = cout_actuel

    # T : température courante.
    T = temperature_initiale
    # historique : meilleur coût enregistré après chaque palier de température.
    historique = [meilleur_cout]

    # On continue tant que la température n'est pas trop basse.
    while T > temperature_min:
        # À chaque température, on effectue plusieurs essais.
        for _ in range(iterations_par_palier):
            # voisin : trajet obtenu en échangeant deux villes (hors Alger).
            voisin = voisin_aleatoire(actuel)
            cout_voisin = cout_trajet(voisin, villes)
            # delta : variation de coût ; négatif = amélioration.
            delta = cout_voisin - cout_actuel

            # Critère de Metropolis : accepte les améliorations, et parfois
            # les dégradations selon la température.
            if delta < 0 or random.random() < math.exp(-delta / T):
                actuel = voisin
                cout_actuel = cout_voisin

                # Met à jour la meilleure solution si nécessaire.
                if cout_actuel < meilleur_cout:
                    meilleur = actuel
                    meilleur_cout = cout_actuel

        # Refroidissement géométrique : T diminue d'un facteur constant.
        T = T * refroidissement
        historique.append(meilleur_cout)

    return meilleur, meilleur_cout, historique


# ---------------------------------------------------------------------------
# 2) Recherche Tabou
# ---------------------------------------------------------------------------
# Principe : à chaque itération on examine TOUS les voisins (échanges de deux
# villes) et on se déplace vers le meilleur, même s'il est moins bon que la
# solution courante. Pour éviter de revenir en arrière (cycles), les derniers
# mouvements effectués sont interdits : ils sont placés dans la liste tabou.
# Critère d'aspiration : un mouvement tabou est quand même autorisé s'il
# donne une solution meilleure que la meilleure trouvée jusqu'ici.
def recherche_tabou(villes, nb_iterations=500, taille_tabou=20):
    """Recherche tabou pour le TSP. Retourne (meilleur_trajet, meilleur_cout, historique)."""
    actuel = trajet_aleatoire(len(villes))
    meilleur = actuel
    meilleur_cout = cout_trajet(actuel, villes)

    # liste_tabou : derniers mouvements interdits. Un mouvement est représenté
    # par la paire de villes échangées (triée), par ex. (3, 7).
    liste_tabou = deque(maxlen=taille_tabou)
    historique = [meilleur_cout]

    for _ in range(nb_iterations):
        # meilleur_voisin_iter : meilleur voisin autorisé de cette itération.
        meilleur_voisin_iter = None
        cout_voisin_iter = float("inf")
        mouvement_iter = None

        # Parcourt tous les échanges possibles (Alger, position 0, reste fixe).
        for i in range(1, len(actuel)):
            for j in range(i + 1, len(actuel)):
                voisin = echanger(actuel, i, j)
                cout_voisin = cout_trajet(voisin, villes)
                # mouvement : les deux villes échangées, indépendamment de l'ordre.
                mouvement = tuple(sorted((actuel[i], actuel[j])))

                est_tabou = mouvement in liste_tabou
                # aspiration : on lève l'interdiction si on bat le record global.
                aspiration = cout_voisin < meilleur_cout

                if (not est_tabou or aspiration) and cout_voisin < cout_voisin_iter:
                    meilleur_voisin_iter = voisin
                    cout_voisin_iter = cout_voisin
                    mouvement_iter = mouvement

        # Si tous les voisins sont tabous (cas rare), on arrête.
        if meilleur_voisin_iter is None:
            break

        # Se déplace vers le meilleur voisin et rend ce mouvement tabou.
        actuel = meilleur_voisin_iter
        liste_tabou.append(mouvement_iter)

        if cout_voisin_iter < meilleur_cout:
            meilleur = actuel
            meilleur_cout = cout_voisin_iter

        historique.append(meilleur_cout)

    return meilleur, meilleur_cout, historique


# ---------------------------------------------------------------------------
# 3) Algorithme génétique
# ---------------------------------------------------------------------------
# Principe : on fait évoluer une population de trajets.
# À chaque génération :
#   - élitisme : les meilleurs individus passent directement à la suivante ;
#   - sélection par tournoi de deux parents ;
#   - croisement des parents pour produire un enfant ;
#   - mutation (petite modification aléatoire) de l'enfant.
def algorithme_genetique(villes, taille_population=100, nb_generations=500,
                         proba_mutation=0.1, taille_tournoi=3, nb_elites=2):
    """Algorithme génétique pour le TSP. Retourne (meilleur_trajet, meilleur_cout, historique)."""
    # population : liste de trajets aléatoires (tous commencent par Alger).
    population = [trajet_aleatoire(len(villes)) for _ in range(taille_population)]

    # Trie la population du plus court au plus long trajet.
    population.sort(key=lambda t: cout_trajet(t, villes))
    meilleur = population[0]
    meilleur_cout = cout_trajet(meilleur, villes)
    historique = [meilleur_cout]

    for _ in range(nb_generations):
        # nouvelle_population : commence avec les élites (copiées telles quelles).
        nouvelle_population = population[:nb_elites]

        # Complète la population avec des enfants.
        while len(nouvelle_population) < taille_population:
            parent1 = choisir_parent(population, villes, taille_tournoi)
            parent2 = choisir_parent(population, villes, taille_tournoi)
            enfant = croisement(parent1, parent2)
            enfant = mutation(enfant, proba_mutation)
            nouvelle_population.append(enfant)

        population = nouvelle_population
        population.sort(key=lambda t: cout_trajet(t, villes))

        # Grâce à l'élitisme, le meilleur ne peut jamais se dégrader.
        if cout_trajet(population[0], villes) < meilleur_cout:
            meilleur = population[0]
            meilleur_cout = cout_trajet(meilleur, villes)

        historique.append(meilleur_cout)

    return meilleur, meilleur_cout, historique
