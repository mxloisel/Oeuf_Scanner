"""Fantôme oeuf : modélise un oeuf de poule standard.

Géométrie dans le repère (L, M, C) :
  - L : axe long — du bout pointu (négatif) vers le gros bout (positif)
  - M, C : axes transversaux — ici M = C = 100 pour une section parfaitement ronde
  - poire = 0.12 : facteur d'asymétrie qui donne la forme caractéristique de l'oeuf
"""

from typing import List

from scanner.models.zone import ZoneConfig
from scanner.phantoms.base import Phantom


class EggPhantom(Phantom):
    """Oeuf de poule modélisé par trois zones ellipsoïdales imbriquées.

    Zones (de l'extérieur vers l'intérieur) :
      1. coquille  : fine couche extérieure lumineuse (valeur = 255)
      2. blanc     : albumen remplissant l'intérieur de la coquille (valeur = 128)
      3. jaune     : vitellus excentré vers le gros bout (valeur = 64)
    """

    @property
    def nb_slices(self) -> int:
        return 400

    @property
    def size(self) -> int:
        return 500

    @property
    def noise_sigma(self) -> float:
        return 11.5

    @property
    def zones(self) -> List[ZoneConfig]:
        return [
            ZoneConfig(
                nom="coquille",
                valeur=255,
                demi_axes=(140, 100, 100),
                decalage=(0, 0, 0),
                seuil_min=0.90,
                seuil_max=1.00,
                poire=0.12,
            ),
            ZoneConfig(
                nom="blanc",
                valeur=128,
                demi_axes=(140, 100, 100),
                decalage=(0, 0, 0),
                seuil_min=0.00,
                seuil_max=0.90,
                poire=0.12,
            ),
            ZoneConfig(
                nom="jaune",
                valeur=64,
                demi_axes=(55, 50, 50),
                decalage=(30, 7, 0),
                seuil_min=0.00,
                seuil_max=1.00,
                poire=0.0,
            ),
        ]
