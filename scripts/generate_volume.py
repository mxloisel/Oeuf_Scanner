import sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider

# On ajoute la racine du projet au chemin Python pour pouvoir importer data/egg_config.py.
# Path(__file__) = chemin de CE fichier (generate_volume.py)
# .parent = le dossier scripts/
# .parent.parent = la racine du projet
sys.path.insert(0, str(Path(__file__).parent.parent))
from data.egg_config import ZONES, NB_SLICES, SIZE

# ============================================================
#  Argument de ligne de commande
# ============================================================
# sys.argv[1] peut valoir "dessus", "cote", ou être absent.
# Si absent → on affiche les DEUX vues côte à côte (mode par défaut).
#
#   py scripts/generate_volume.py          → les deux vues côte à côte
#   py scripts/generate_volume.py dessus   → vue du dessus uniquement
#   py scripts/generate_volume.py cote     → vue de côté uniquement

ORIENTATIONS_VALIDES = ("dessus", "cote")

# Intensité du bruit gaussien (écart-type en niveaux de gris).
# 0 = pas de bruit, ~8-15 = bruit réaliste de scanner, 30+ = très bruité.
BRUIT_SIGMA = 11.5

if len(sys.argv) > 1:
    ORIENTATION = sys.argv[1]
    if ORIENTATION not in ORIENTATIONS_VALIDES:
        print(f"Erreur : orientation '{ORIENTATION}' inconnue. Choisir parmi : {ORIENTATIONS_VALIDES}")
        sys.exit(1)
else:
    ORIENTATION = None   # None = afficher les deux côte à côte

# ============================================================
#  Fonction de construction du volume
# ============================================================
# "def" définit une fonction : un bloc de code réutilisable.
# Ici on peut l'appeler deux fois avec des orientations différentes
# sans répéter le code. "return" renvoie le résultat à l'appelant.

def build_volume(orientation, sigma=BRUIT_SIGMA):
    """Construit et retourne le volume 3D pour une orientation donnée."""
    vol = np.zeros((NB_SLICES, SIZE, SIZE), dtype=np.uint8)
    cx = SIZE // 2
    cy = SIZE // 2
    cz = NB_SLICES // 2
    z_idx, y_idx, x_idx = np.indices((NB_SLICES, SIZE, SIZE))

    for zone in ZONES:
        r_L, r_M, r_C = zone["demi_axes"]
        d_L, d_M, d_C = zone["decalage"]

        # Facteur de déformation "poire" lu depuis la config (0 = ellipsoïde pur).
        poire = zone.get("poire", 0)

        if orientation == "dessus":
            # Vue du dessus d'un oeuf debout : on regarde de haut en bas le long de l'axe L.
            # x=M (gauche-droite), y=C (avant-arrière), z=L (direction des slices).
            # Premières slices = pointe, dernières slices = gros bout.
            rx, ry, rz = r_M, r_C, r_L
            dx, dy, dz = d_M, d_C, d_L
            x_local = x_idx - (cx + dx)
            y_local = y_idx - (cy + dy)
            z_local = z_idx - (cz + dz)
            # Déformation poire sur z (= axe L).
            # z_local > 0 (gros bout) → z_eff plus grand → coupe plus petite → bout arrondi réduit.
            # z_local < 0 (pointe) → z_eff plus petit → coupe plus grande → bout étilé.
            z_eff = z_local * (1.0 + poire * z_local / rz) if poire != 0 else z_local
            dist = x_local**2/rx**2 + y_local**2/ry**2 + z_eff**2/rz**2
        else:  # "cote"
            # Vue de côté d'un oeuf debout : l'axe long (L) est vertical dans l'image.
            # x=M (gauche-droite), y=L (haut-bas de l'image), z=C (profondeur avant-arrière).
            rx, ry, rz = r_M, r_L, r_C
            dx, dy, dz = d_M, d_L, d_C
            x_local = x_idx - (cx + dx)
            y_local = y_idx - (cy + dy)
            z_local = z_idx - (cz + dz)
            # Déformation poire sur y (= axe L = vertical dans l'image).
            # y_local > 0 (bas de l'image = gros bout) → y_eff plus grand → surface plus loin → bout arrondi.
            # y_local < 0 (haut de l'image = pointe) → y_eff plus petit → surface plus proche → bout effilé.
            y_eff = y_local * (1.0 + poire * y_local / ry) if poire != 0 else y_local
            dist = x_local**2/rx**2 + y_eff**2/ry**2 + z_local**2/rz**2
        mask = (dist >= zone["seuil_min"]) & (dist <= zone["seuil_max"])
        vol[mask] = zone["valeur"]

    # --- Ajout de bruit gaussien ---
    # np.random.normal génère un tableau de valeurs aléatoires suivant une
    # distribution gaussienne (courbe en cloche) centrée sur 0, d'écart-type sigma.
    # On convertit en int16 (entiers signés) pour que la soustraction ne déborde pas
    # (uint8 ne peut pas stocker des valeurs négatives).
    # np.clip borne le résultat dans [0, 255] avant de revenir en uint8.
    if sigma > 0:
        bruit = np.random.normal(loc=0, scale=sigma, size=vol.shape)
        vol = np.clip(vol.astype(np.int16) + bruit.astype(np.int16), 0, 255).astype(np.uint8)

    return vol

# ============================================================
#  Génération du/des volume(s)
# ============================================================
if ORIENTATION is None:
    print("Génération des deux volumes (dessus + côté)...")
    vol_dessus = build_volume("dessus")
    vol_cote   = build_volume("cote")
    print("Terminé.")
else:
    vol = build_volume(ORIENTATION)
    print(f"Volume généré : {vol.shape}  (orientation='{ORIENTATION}')")

# ============================================================
#  Affichage
# ============================================================
if ORIENTATION is None:
    # --- Mode côte à côte ---
    # plt.subplots(1, 2) crée 1 ligne et 2 colonnes de sous-graphiques.
    # figsize=(14, 6) = taille de la fenêtre en pouces (largeur × hauteur).
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    plt.subplots_adjust(bottom=0.15)

    img1 = ax1.imshow(vol_dessus[0], cmap="gray", vmin=0, vmax=255, origin="upper")
    ax1.set_title("Coupe 0  |  dessus")

    img2 = ax2.imshow(vol_cote[0], cmap="gray", vmin=0, vmax=255, origin="upper")
    ax2.set_title("Coupe 0  |  côté")

    # Slider unique centré en bas, qui contrôle les deux vues simultanément
    ax_slider = plt.axes([0.2, 0.04, 0.6, 0.03])
    slider = Slider(ax_slider, "Coupe", 0, NB_SLICES - 1, valinit=0, valstep=1)

    def update(val):
        coupe = int(slider.val)
        img1.set_data(vol_dessus[coupe])
        ax1.set_title(f"Coupe {coupe}  |  dessus")
        img2.set_data(vol_cote[coupe])
        ax2.set_title(f"Coupe {coupe}  |  côté")
        fig.canvas.draw_idle()

else:
    # --- Mode vue unique ---
    fig, ax = plt.subplots()
    plt.subplots_adjust(bottom=0.2)

    img = ax.imshow(vol[0], cmap="gray", vmin=0, vmax=255, origin="upper")
    ax.set_title(f"Coupe 0  |  orientation : {ORIENTATION}")

    ax_slider = plt.axes([0.2, 0.05, 0.6, 0.03])
    slider = Slider(ax_slider, "Coupe", 0, NB_SLICES - 1, valinit=0, valstep=1)

    def update(val):
        coupe = int(slider.val)
        img.set_data(vol[coupe])
        ax.set_title(f"Coupe {coupe}  |  orientation : {ORIENTATION}")
        fig.canvas.draw_idle()

slider.on_changed(update)

# --- Scroll de la molette pour avancer/reculer les coupes ---
# fig.canvas.mpl_connect "branche" une fonction sur un événement de la fenêtre.
# "scroll_event" se déclenche à chaque coup de molette.
# event.step vaut +1 (molette vers le haut) ou -1 (vers le bas).
def on_scroll(event):
    nouvelle_valeur = slider.val + event.step
    # np.clip empêche de dépasser les bornes [0, NB_SLICES-1]
    nouvelle_valeur = np.clip(nouvelle_valeur, 0, NB_SLICES - 1)
    slider.set_val(nouvelle_valeur)   # set_val met à jour le slider ET appelle update()

fig.canvas.mpl_connect("scroll_event", on_scroll)

plt.show()