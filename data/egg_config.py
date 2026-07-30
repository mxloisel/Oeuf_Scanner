# ============================================================
#  Configuration géométrique de l'oeuf
# ============================================================
# Les zones sont définies dans le repère propre de l'oeuf :
#
#   Axe L (Long)  → du bout pointu vers le gros bout
#   Axe M (Moyen) → gauche ↔ droite (largeur)
#   Axe C (Court) → haut ↕ bas (hauteur, direction de la gravité)
#
# Le générateur (generate_volume.py) se chargera de projeter ces axes
# sur le volume 3D selon l'orientation choisie.
# ============================================================

# --- Dimensions du volume 3D généré (en pixels) ---
NB_SLICES = 400   # nombre de coupes (augmenté pour l'oeuf debout : le gros bout s'étend plus loin)
SIZE = 500        # largeur et hauteur de chaque coupe

# --- Zones de l'oeuf ---
# Les zones sont listées par ordre de priorité CROISSANTE.
# Chaque zone "écrase" les précédentes là où elles se chevauchent.
# → La coquille écrase le fond noir ; le blanc écrase la coquille dans l'intérieur ;
#   le jaune écrase le blanc.
#
# Chaque zone est un dictionnaire avec :
#   "nom"       : nom lisible de la zone
#   "valeur"    : intensité en niveaux de gris (0 = noir, 255 = blanc vif)
#   "demi_axes" : (r_L, r_M, r_C) — demi-axes de l'ellipsoïde en pixels
#   "decalage"  : (d_L, d_M, d_C) — décalage du centre par rapport au centre de l'oeuf
#   "seuil_min" : distance normalisée minimale (incluse) pour appartenir à la zone
#   "seuil_max" : distance normalisée maximale (incluse)
#                 → distance = 0 au centre, 1 à la surface de l'ellipsoïde

ZONES = [
    {
        # La coquille = fine couche externe (entre 97 % et 100 % du rayon).
        # Elle est très bright (255) car le calcium est dense au scanner.
        "nom": "coquille",
        "valeur": 255,
        "demi_axes": (140, 100, 100),
        "decalage": (0, 0, 0),
        "seuil_min": 0.97,
        "seuil_max": 1.00,
        # Déformation asymétrique : 0 = ellipsoïde pur, 0.2 = forme d'oeuf réaliste.
        # La pointe (bout haut) est plus effilée, le gros bout (bas) est plus arrondi.
        "poire": 0.12,
    },
    {
        # Le blanc d'oeuf = tout l'intérieur (0 % → 97 % du rayon).
        # Il est affiché en gris moyen (128).
        "nom": "blanc",
        "valeur": 128,
        "demi_axes": (140, 100, 100),
        "decalage": (0, 0, 0),
        "seuil_min": 0.00,
        "seuil_max": 0.97,
        "poire": 0.12,
    },
    {
        # Le jaune = petite ellipsoïde décalée par gravité (vers le bas = +C)
        # et légèrement vers le gros bout (+L).
        # Il est affiché en gris foncé (64).
        "nom": "jaune",
        "valeur": 64,
        "demi_axes": (55, 50, 50),
        # d_L=40 → le jaune est clairement décalé vers le bas (gros bout) : physiquement correct pour l'oeuf debout.
        "decalage": (30, 7, 0),
        "seuil_min": 0.00,
        "seuil_max": 1.00,
        "poire": 0.0,  # Le jaune est quasi sphérique, pas de déformation.
    },
]
