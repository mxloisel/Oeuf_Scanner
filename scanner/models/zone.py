"""Définition du modèle de données ZoneConfig.

Une ZoneConfig décrit une zone anatomique dans le repère propre du fantôme.
"""

from dataclasses import dataclass, field
from typing import Tuple


@dataclass
class ZoneConfig:
    """Décrit une zone anatomique (ex : coquille, blanc, jaune pour un oeuf).

    Les demi-axes et décalages sont exprimés dans le repère (L, M, C) :
      - L (Long)  : axe long de l'objet
      - M (Moyen) : axe médian (gauche ↔ droite)
      - C (Court) : axe court (haut ↕ bas)
    """

    nom: str                              # nom descriptif de la zone
    valeur: int                           # intensité en niveaux de gris [0, 255]
    demi_axes: Tuple[int, int, int]       # (r_L, r_M, r_C) en pixels
    decalage: Tuple[int, int, int] = field(default_factory=lambda: (0, 0, 0))
    seuil_min: float = 0.0               # distance normalisée min pour appartenir à la zone
    seuil_max: float = 1.0               # distance normalisée max
    poire: float = 0.0                   # déformation asymétrique [0 = ellipsoïde pur]
