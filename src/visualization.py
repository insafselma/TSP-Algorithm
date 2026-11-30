# Carte 2D et courbes de convergence
#
# Toutes les fonctions enregistrent une image PNG dans le dossier de sortie
# (par défaut "resultats/") et peuvent aussi afficher la fenêtre matplotlib.

import os

import matplotlib.pyplot as plt

from src.tsp_core import cout_trajet


# Palette catégorielle (ordre fixe, jamais cyclée) : une couleur par algorithme.
# La couleur suit l'algorithme, pas son classement.
COULEURS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
# Encres de texte et éléments discrets (axes, grille).
TEXTE = "#1f1f1f"
TEXTE_SECONDAIRE = "#6b6b6b"
GRILLE = "#e6e6e6"
POINT_VILLE = "#9c9c9c"


def _style_axes(ax):
    """Axes discrets : pas de cadre haut/droite, grille légère en arrière-plan."""
    for cote in ("top", "right"):
        ax.spines[cote].set_visible(False)
    for cote in ("left", "bottom"):
        ax.spines[cote].set_color(GRILLE)
    ax.tick_params(colors=TEXTE_SECONDAIRE, labelsize=8)
    ax.grid(True, color=GRILLE, linewidth=0.8)
    ax.set_axisbelow(True)


def _sauver(fig, dossier, nom_fichier, afficher):
    """Enregistre la figure en PNG, puis l'affiche ou la ferme."""
    os.makedirs(dossier, exist_ok=True)
    chemin = os.path.join(dossier, nom_fichier)
    fig.savefig(chemin, dpi=150, bbox_inches="tight")
    if afficher:
        plt.show()
    else:
        plt.close(fig)
    return chemin


def _dessiner_trajet(ax, trajet, villes, couleur, noms=True):
    """Dessine un circuit fermé sur un axe ; Alger est mise en évidence."""
    xs = [villes[i][1] for i in trajet + [trajet[0]]]
    ys = [villes[i][2] for i in trajet + [trajet[0]]]
    ax.plot(xs, ys, "-", color=couleur, linewidth=2, zorder=2)
    # Anneau blanc autour des points pour les détacher des lignes.
    ax.scatter(xs[:-1], ys[:-1], s=36, color=couleur, edgecolor="white",
               linewidth=1.5, zorder=3)
    # Alger (ville de départ) : marqueur plus grand et sombre.
    ax.scatter([villes[0][1]], [villes[0][2]], s=110, marker="*", color=TEXTE,
               edgecolor="white", linewidth=1, zorder=4)
    if noms:
        for nom, x, y in villes:
            ax.annotate(nom, (x, y), xytext=(4, 4), textcoords="offset points",
                        fontsize=6.5, color=TEXTE_SECONDAIRE)
    ax.set_aspect("equal", adjustable="box")
    _style_axes(ax)


def tracer_villes(villes, dossier="resultats", afficher=True):
    """Figure 1 : position des villes sur le plan (x_km, y_km)."""
    fig, ax = plt.subplots(figsize=(9, 5.5))
    xs = [v[1] for v in villes]
    ys = [v[2] for v in villes]
    ax.scatter(xs, ys, s=40, color=COULEURS[0], edgecolor="white", linewidth=1.5, zorder=3)
    ax.scatter([villes[0][1]], [villes[0][2]], s=160, marker="*", color=TEXTE,
               edgecolor="white", linewidth=1, zorder=4, label="Alger (départ)")
    for nom, x, y in villes:
        ax.annotate(nom, (x, y), xytext=(5, 4), textcoords="offset points",
                    fontsize=8, color=TEXTE)
    ax.set_title("Représentation spatiale des %d villes d'Algérie" % len(villes),
                 color=TEXTE, loc="left", fontsize=12)
    ax.set_xlabel("x (km)", color=TEXTE_SECONDAIRE)
    ax.set_ylabel("y (km)", color=TEXTE_SECONDAIRE)
    ax.set_aspect("equal", adjustable="box")
    ax.legend(frameon=False, fontsize=8, labelcolor=TEXTE)
    _style_axes(ax)
    return _sauver(fig, dossier, "01_villes.png", afficher)


def tracer_trajets(resultats, villes, dossier="resultats", afficher=True):
    """Petits multiples : le meilleur circuit de chaque algorithme (grille 2 x 3)."""
    n = len(resultats)
    colonnes = 3
    lignes = (n + colonnes - 1) // colonnes
    fig, axes = plt.subplots(lignes, colonnes, figsize=(15, 3.6 * lignes),
                             sharex=True, sharey=True)
    axes = list(axes.flat) if n > 1 else [axes]

    for k, r in enumerate(resultats):
        ax = axes[k]
        _dessiner_trajet(ax, r["trajet"], villes, r["couleur"], noms=True)
        ax.set_title("%s — %.1f km" % (r["nom"], r["cout"]),
                     color=TEXTE, loc="left", fontsize=10)

    # Masque les cases vides éventuelles.
    for ax in axes[n:]:
        ax.set_visible(False)

    fig.suptitle("Meilleur circuit trouvé par chaque méthode (départ et retour : Alger ★)",
                 color=TEXTE, x=0.01, ha="left", fontsize=13)
    fig.tight_layout()
    return _sauver(fig, dossier, "02_trajets.png", afficher)


def tracer_meilleur(resultat, villes, dossier="resultats", afficher=True):
    """Grande carte du meilleur circuit toutes méthodes confondues."""
    fig, ax = plt.subplots(figsize=(10, 6))
    _dessiner_trajet(ax, resultat["trajet"], villes, resultat["couleur"], noms=True)
    ax.set_title("Meilleur circuit : %s — %.1f km" % (resultat["nom"], resultat["cout"]),
                 color=TEXTE, loc="left", fontsize=12)
    ax.set_xlabel("x (km)", color=TEXTE_SECONDAIRE)
    ax.set_ylabel("y (km)", color=TEXTE_SECONDAIRE)
    return _sauver(fig, dossier, "03_meilleur_trajet.png", afficher)


def tracer_comparaison(resultats, dossier="resultats", afficher=True):
    """Barres horizontales : distance obtenue par chaque méthode (plus court en haut)."""
    tries = sorted(resultats, key=lambda r: r["cout"], reverse=True)
    noms = [r["nom"] for r in tries]
    couts = [r["cout"] for r in tries]

    fig, ax = plt.subplots(figsize=(9, 0.55 * len(tries) + 1.2))
    # Une seule mesure -> une seule couleur ; l'identité est donnée par l'étiquette.
    barres = ax.barh(noms, couts, height=0.6, color=COULEURS[0], edgecolor="white", linewidth=2)
    for barre, c in zip(barres, couts):
        ax.text(barre.get_width() + max(couts) * 0.01, barre.get_y() + barre.get_height() / 2,
                "%.1f km" % c, va="center", fontsize=8.5, color=TEXTE)
    ax.set_xlim(0, max(couts) * 1.12)
    ax.set_xlabel("Distance totale (km)", color=TEXTE_SECONDAIRE)
    ax.set_title("Comparaison des méthodes", color=TEXTE, loc="left", fontsize=12)
    _style_axes(ax)
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", colors=TEXTE, labelsize=9)
    return _sauver(fig, dossier, "04_comparaison.png", afficher)


def tracer_convergence(resultats, dossier="resultats", afficher=True):
    """Courbes de convergence : meilleur coût en fonction de l'avancement.

    Les méthodes n'ont pas la même unité d'itération (paliers de température,
    itérations, générations) : l'axe horizontal est donc l'avancement en %.
    Seules les méthodes qui fournissent un historique sont tracées.
    """
    avec_historique = [r for r in resultats if r.get("historique")]
    if not avec_historique:
        return None

    fig, ax = plt.subplots(figsize=(10, 5.5))
    for r in avec_historique:
        h = r["historique"]
        avancement = [100.0 * i / (len(h) - 1) if len(h) > 1 else 0 for i in range(len(h))]
        # La distance finale figure dans la légende (les courbes finissent
        # souvent très proches : des étiquettes en bout de ligne se chevauchent).
        ax.plot(avancement, h, color=r["couleur"], linewidth=2,
                label="%s — %.1f km" % (r["nom"], h[-1]))

    ax.set_xlim(0, 100)
    ax.set_xlabel("Avancement de l'algorithme (%)", color=TEXTE_SECONDAIRE)
    ax.set_ylabel("Meilleure distance trouvée (km)", color=TEXTE_SECONDAIRE)
    ax.set_title("Courbes de convergence", color=TEXTE, loc="left", fontsize=12)
    ax.legend(frameon=False, fontsize=9, labelcolor=TEXTE, loc="upper right")
    _style_axes(ax)
    return _sauver(fig, dossier, "05_convergence.png", afficher)
