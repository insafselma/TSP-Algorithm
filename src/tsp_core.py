 # Chargement, distances, 2-opt


# Module csv : permet de lire les données des villes depuis un fichier CSV.
import csv
# Module math : fournit des fonctions mathématiques, notamment la racine carrée.
import math
# Module random : permet de faire des tirages et mélanges aléatoires.
import random


# Fonction charger_villes : lit le fichier CSV et construit la liste des villes.
# Elle place ensuite Alger au début de la liste (indice 0), pour que tous les
# algorithmes utilisent la même ville de départ.
def charger_villes(fichier):
    """Lit le CSV et retourne les villes sous la forme [(nom, x, y), ...]."""
    # villes : liste qui va contenir un tuple par ville (nom, coordonnée x, coordonnée y).
    villes = []

    # f : fichier CSV ouvert en lecture ; newline="" évite des problèmes de lignes,
    # encoding="utf-8" permet de lire correctement les caractères accentués.
    with open(fichier, newline="", encoding="utf-8") as f:
        # lecteur : objet qui lit le CSV ligne par ligne et associe chaque colonne
        # à son nom (ex. city, x_km, y_km), sous forme de dictionnaire.
        lecteur = csv.DictReader(f)

        # ligne : dictionnaire correspondant à la ligne CSV actuellement lue.
        for ligne in lecteur:
            # nom : nom de la ville, récupéré dans la colonne "city".
            nom = ligne["city"]
            # x : coordonnée horizontale de la ville convertie en nombre décimal.
            x = float(ligne["x_km"])
            # y : coordonnée verticale de la ville convertie en nombre décimal.
            y = float(ligne["y_km"])
            # Ajoute la ville sous forme de tuple (nom, x, y) à la liste.
            villes.append((nom, x, y))

    # i : indice parcourant la liste pour chercher la ville d'Alger/Algiers.
    for i in range(len(villes)):
        # Vérifie si le nom commence par "alg" (sans distinguer majuscules/minuscules).
        if villes[i][0].lower().startswith("alg"):
            # Échange la ville trouvée avec la première ville pour mettre Alger à l'indice 0.
            villes[0], villes[i] = villes[i], villes[0]
            # Arrête la recherche dès qu'Alger est trouvée.
            break
    # Renvoie la liste des villes, avec Alger en première position si elle a été trouvée.
    return villes


# Fonction distance : calcule la distance euclidienne entre deux villes à partir
# de leurs coordonnées x et y. Cette distance représente le coût d'un déplacement.
def distance(ville1, ville2):
    """Calcule la distance euclidienne entre deux villes (en km)."""
    # dx : différence entre les coordonnées horizontales des deux villes.
    dx = ville1[1] - ville2[1]
    # dy : différence entre les coordonnées verticales des deux villes.
    dy = ville1[2] - ville2[2]
    # Calcule sqrt(dx² + dy²) et retourne la distance.
    return math.sqrt(dx * dx + dy * dy)


# Fonction cout_trajet : calcule la longueur totale d'un circuit en additionnant
# chaque déplacement, y compris le dernier déplacement qui ramène à Alger.
def cout_trajet(trajet, villes):
    """Retourne la distance totale du trajet, retour à Alger inclus."""
    # total : somme des distances parcourues ; commence à zéro.
    total = 0

    # i : position de la ville actuelle dans la liste des indices du trajet.
    for i in range(len(trajet)):
        # ville_actuelle : tuple contenant le nom et les coordonnées de la ville visitée à la position i.
        ville_actuelle = villes[trajet[i]]
        # ville_suivante : ville qui vient après la ville actuelle.
        # Le modulo (%) permet de revenir à l'indice 0 après le dernier indice :
        # cela ferme le circuit et ajoute le retour vers Alger.
        ville_suivante = villes[trajet[(i + 1) % len(trajet)]]
        # Ajoute la distance entre la ville actuelle et la ville suivante au total.
        total = total + distance(ville_actuelle, ville_suivante)

    # Renvoie la distance complète du circuit.
    return total


# Fonction trajet_aleatoire : crée une solution initiale aléatoire du TSP.
# Alger reste à la position 0 ; seules les autres villes sont mélangées.
def trajet_aleatoire(nb_villes):
    """Crée un trajet aléatoire qui commence par Alger (indice 0)."""
    # autres : liste des indices des villes autres qu'Alger : 1, 2, ..., nb_villes-1.
    autres = list(range(1, nb_villes))
    # Mélange les indices de cette liste sur place, dans un ordre aléatoire.
    random.shuffle(autres)
    # Retourne un trajet commençant par 0 (Alger), suivi des villes mélangées.
    return [0] + autres


# Fonction echanger : produit un voisin d'un trajet en échangeant deux positions.
# Elle retourne une nouvelle liste et ne modifie pas le trajet reçu.
def echanger(trajet, i, j):
    """Retourne une copie du trajet où les positions i et j sont échangées."""
    # nouveau : copie indépendante du trajet original pour préserver celui-ci.
    nouveau = trajet.copy()
    # Échange les deux éléments situés aux positions i et j dans la copie.
    nouveau[i], nouveau[j] = nouveau[j], nouveau[i]
    # Retourne le trajet modifié.
    return nouveau


# Fonction voisin_aleatoire : choisit au hasard deux positions différentes,
# sans toucher à la position 0 (Alger), puis échange les villes de ces positions.
def voisin_aleatoire(trajet):
    """Construit un seul voisin aléatoire en échangeant deux villes (hors Alger)."""
    # i : première position tirée au hasard parmi les positions après Alger.
    i = random.randint(1, len(trajet) - 1)
    # j : deuxième position tirée dans la même plage ; elle doit être différente de i.
    j = random.randint(1, len(trajet) - 1)

    # Répète le tirage de j tant qu'il désigne la même position que i.
    while j == i:
        # Tire une nouvelle position pour j.
        j = random.randint(1, len(trajet) - 1)

    # Utilise echanger pour créer et retourner le voisin sans modifier le trajet original.
    return echanger(trajet, i, j)


# Fonction tous_les_voisins : génère la liste de tous les trajets accessibles
# en échangeant deux villes distinctes, en gardant Alger fixe à la position 0.
def tous_les_voisins(trajet):
    """Retourne tous les voisins possibles obtenus par un échange de deux villes."""
    # voisins : liste vide qui recevra chaque trajet voisin généré.
    voisins = []

    # i : première position d'échange ; commence à 1 pour ne pas déplacer Alger.
    for i in range(1, len(trajet)):
        # j : deuxième position ; commence après i pour éviter les doublons
        # et pour ne pas échanger une position avec elle-même.
        for j in range(i + 1, len(trajet)):
            # Crée le voisin obtenu en échangeant i et j, puis l'ajoute à la liste.
            voisins.append(echanger(trajet, i, j))

    # Renvoie la liste de tous les voisins générés.
    return voisins


# Fonction meilleur_voisin : compare les coûts de plusieurs trajets et retourne
# celui qui a la distance totale la plus faible. Utile pour choisir un candidat.
def meilleur_voisin(liste_trajets, villes):
    """Retourne le trajet de coût minimal dans la liste fournie."""
    # meilleur : initialise le meilleur candidat avec le premier trajet de la liste.
    meilleur = liste_trajets[0]

    # t : trajet candidat parcouru un par un dans la liste.
    for t in liste_trajets:
        # Compare le coût de t au coût du meilleur candidat trouvé jusque-là.
        if cout_trajet(t, villes) < cout_trajet(meilleur, villes):
            # Si t est plus court, il devient le nouveau meilleur candidat.
            meilleur = t

    # Renvoie le trajet qui possède la distance la plus petite.
    return meilleur


# Fonction croisement : opérateur de l'algorithme génétique.
# Elle combine une partie du premier parent et l'ordre des villes du deuxième
# parent pour créer un enfant sans ville répétée ni ville manquante.
def croisement(parent1, parent2):
    """Crée un enfant en combinant deux trajets parents, en gardant Alger en tête."""
    # n : nombre de villes/positions dans le trajet parent.
    n = len(parent1)
    # a : position de début du segment prélevé dans parent1 (Alger est exclu).
    a = random.randint(1, n - 2)
    # b : borne de fin du segment (exclue) ; elle est après a.
    b = random.randint(a + 1, n - 1)
    # morceau : segment de parent1 allant de la position a jusqu'à b exclue.
    morceau = parent1[a:b]

    # reste : liste qui contiendra les villes du parent2 non présentes dans morceau.
    reste = []
    # ville : indice d'une ville parcourue dans parent2.
    for ville in parent2:
        # Conserve les villes autres qu'Alger (0) et absentes du segment morceau.
        if ville != 0 and ville not in morceau:
            # Ajoute la ville conservée à la liste reste, dans l'ordre du parent2.
            reste.append(ville)

    # Assemble l'enfant : Alger, une partie de reste, le segment morceau,
    # puis le reste des villes restantes. Les tranches respectent la position a.
    return [0] + reste[:a - 1] + morceau + reste[a - 1:]


# Fonction mutation : opérateur génétique qui introduit parfois une petite
# modification aléatoire dans un trajet, afin de diversifier la population.
def mutation(trajet, proba=0.1):
    """Échange deux villes avec la probabilité proba ; sinon conserve le trajet."""
    # proba : probabilité de mutation (0.1 signifie 10 % si le tirage est uniforme).
    # Le tirage random.random() produit un réel dans [0, 1).
    if random.random() < proba:
        # Si le tirage est inférieur à proba, retourne un voisin obtenu par échange.
        return voisin_aleatoire(trajet)
    # Si la mutation n'a pas lieu, retourne le trajet reçu tel quel.
    return trajet


# Fonction choisir_parent : sélection par tournoi pour l'algorithme génétique.
# Elle tire quelques individus et retient celui dont le trajet est le plus court.
def choisir_parent(population, villes, taille_tournoi=3):
    """Choisit le meilleur trajet parmi un petit groupe tiré de la population."""
    # candidats : sous-liste de trajets sélectionnés au hasard dans la population.
    # taille_tournoi indique combien de trajets participeront au tournoi.
    candidats = random.sample(population, taille_tournoi)
    # Sélectionne parmi les candidats le trajet de distance minimale et le retourne.
    return meilleur_voisin(candidats, villes)


# Fonction afficher_trajet : affiche dans la console les noms des villes dans
# l'ordre de visite, ajoute le retour au départ et affiche la distance totale.
def afficher_trajet(trajet, villes):
    """Affiche le circuit sous forme de noms et sa distance totale en kilomètres."""
    # noms : liste de chaînes qui contiendra les noms des villes du trajet.
    noms = []
    # i : indice de ville présent dans le trajet ; sert à récupérer son nom.
    for i in trajet:
        # Ajoute le nom de la ville correspondant à l'indice i.
        noms.append(villes[i][0])
    # Ajoute le nom de la première ville pour afficher le retour à Alger.
    noms.append(villes[trajet[0]][0])
    # Affiche les noms séparés par une flèche pour visualiser l'ordre de visite.
    print(" -> ".join(noms))
    # Affiche le coût calculé avec deux chiffres après la virgule.
    print("Distance totale : %.2f km" % cout_trajet(trajet, villes))


# Fonction tracer_trajet : affiche une représentation graphique du trajet.
# Elle utilise matplotlib pour dessiner les segments entre les coordonnées
# des villes et inscrire leurs noms sur le graphique.
def tracer_trajet(trajet, villes, titre="Trajet"):
    """Dessine le circuit et indique sa distance dans le titre du graphique."""
    # pyplot : sous-module de matplotlib utilisé pour créer et afficher le graphique.
    import matplotlib.pyplot as plt

    # xs : liste des coordonnées horizontales des villes parcourues, dans l'ordre.
    xs = []
    # ys : liste des coordonnées verticales des villes parcourues, dans l'ordre.
    ys = []

    # i : indice d'une ville du trajet ; on ajoute aussi le premier indice à la fin
    # pour dessiner le segment de retour vers Alger et fermer le circuit.
    for i in trajet + [trajet[0]]:
        # Ajoute la coordonnée x de la ville i à la liste des abscisses.
        xs.append(villes[i][1])
        # Ajoute la coordonnée y de la ville i à la liste des ordonnées.
        ys.append(villes[i][2])

    # Dessine les points des villes et les lignes bleues reliant les points,
    # avec des marqueurs circulaires (o).
    plt.plot(xs, ys, "b-o")

    # v : tuple représentant chacune des villes de la liste villes.
    for v in villes:
        # Écrit le nom de la ville à côté de ses coordonnées sur le graphique.
        plt.text(v[1], v[2], v[0], fontsize=7)

    # Ajoute le titre et la distance du trajet, arrondie à un chiffre après la virgule.
    plt.title(titre + " : %.1f km" % cout_trajet(trajet, villes))
    # Nomme l'axe horizontal (coordonnée x en kilomètres).
    plt.xlabel("x (km)")
    # Nomme l'axe vertical (coordonnée y en kilomètres).
    plt.ylabel("y (km)")
    # Affiche la fenêtre du graphique.
    plt.show()
