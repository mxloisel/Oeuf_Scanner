"""Construction du volume 3D à partir d'un fantôme et d'une orientation.

Ce module contient toute la logique mathématique de génération des volumes.
Il ne sait rien de l'affichage ni de la ligne de commande.
"""

from __future__ import annotations

import numpy as np

from scanner.models.zone import ZoneConfig
from scanner.phantoms.base import Phantom


class VolumeBuilder:
    """Construit un volume 3D (NB_SLICES × SIZE × SIZE) représentant un scan CT.

    Le builder reçoit un Phantom qui fournit la géométrie de l'objet,
    puis génère le tableau NumPy correspondant selon l'orientation choisie.

    Usage :
        phantom = EggPhantom()
        builder = VolumeBuilder(phantom)
        vol = builder.build("cote")         # tableau uint8 de forme (400, 500, 500)
    """

    ORIENTATIONS = ("dessus", "cote")
    """Orientations disponibles.

    - "dessus" : on regarde l'objet du dessus → l'axe L est la profondeur (Z du tableau).
    - "cote"   : on regarde l'objet de côté  → l'axe L est la hauteur  (Y du tableau).
    """

    def __init__(self, phantom: Phantom) -> None:
        self._phantom = phantom

    def build(self, orientation: str, sigma: float | None = None) -> np.ndarray:
        """Construit et retourne le volume 3D.

        Args:
            orientation: "dessus" ou "cote".
            sigma:       Écart-type du bruit gaussien.
                         None → utilise phantom.noise_sigma.

        Returns:
            Tableau NumPy de forme (NB_SLICES, SIZE, SIZE), dtype=uint8.
        """
        if orientation not in self.ORIENTATIONS:
            raise ValueError(
                f"orientation doit être dans {self.ORIENTATIONS!r}, reçu : {orientation!r}"
            )

        if sigma is None:
            sigma = self._phantom.noise_sigma

        nb_slices = self._phantom.nb_slices
        size = self._phantom.size
        cx = cy = size // 2
        cz = nb_slices // 2

        # Tableau de départ : tout à zéro (fond noir)
        vol = np.zeros((nb_slices, size, size), dtype=np.uint8)

        # Grilles de coordonnées pour tout le volume en une seule fois (vectorisé)
        z_idx, y_idx, x_idx = np.indices((nb_slices, size, size))
        
        for zone in self._phantom.zones:
            print(f"Peinture de la zone {zone.nom!r} (valeur={zone.valeur})…")
            self._apply_zone(vol, zone, orientation, x_idx, y_idx, z_idx, cx, cy, cz)

        # Bruit gaussien simulant le capteur physique
        if sigma > 0:
            bruit = np.random.normal(loc=0, scale=sigma, size=vol.shape)
            vol = np.clip(
                vol.astype(np.int16) + bruit.astype(np.int16), 0, 255
            ).astype(np.uint8)

        return vol

    @staticmethod
    def _apply_zone(
        vol: np.ndarray,
        zone: ZoneConfig,
        orientation: str,
        x_idx: np.ndarray,
        y_idx: np.ndarray,
        z_idx: np.ndarray,
        cx: int,
        cy: int,
        cz: int,
    ) -> None:
        """Peint une zone dans le volume en place.

        Selon l'orientation, les axes L/M/C du fantôme sont projetés
        différemment sur les axes X/Y/Z du tableau NumPy.
        """
        r_L, r_M, r_C = zone.demi_axes
        d_L, d_M, d_C = zone.decalage
        poire = zone.poire

        if orientation == "dessus":
            # Vue du dessus : L=profondeur(Z), M=horizontal(X), C=vertical(Y)
            rx, ry, rz = r_M, r_C, r_L
            dx, dy, dz = d_M, d_C, d_L
            x_local = x_idx - (cx + dx)
            y_local = y_idx - (cy + dy)
            z_local = z_idx - (cz + dz)
            z_eff = z_local * (1.0 + poire * z_local / rz) if poire else z_local
            dist = x_local**2 / rx**2 + y_local**2 / ry**2 + z_eff**2 / rz**2

        else:  # "cote"
            # Vue de côté : L=vertical(Y), M=horizontal(X), C=profondeur(Z)
            rx, ry, rz = r_M, r_L, r_C
            dx, dy, dz = d_M, d_L, d_C
            x_local = x_idx - (cx + dx)
            y_local = y_idx - (cy + dy)
            z_local = z_idx - (cz + dz)
            y_eff = y_local * (1.0 + poire * y_local / ry) if poire else y_local
            dist = x_local**2 / rx**2 + y_eff**2 / ry**2 + z_local**2 / rz**2

        mask = (dist >= zone.seuil_min) & (dist <= zone.seuil_max)
        vol[mask] = zone.valeur
