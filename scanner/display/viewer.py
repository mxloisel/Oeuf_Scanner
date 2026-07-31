"""Visionneuse interactive de coupes scanner (slider + molette de la souris).

Ce module ne sait rien de la physique du scan : il reçoit juste
un ou deux tableaux NumPy et les affiche.
"""

from __future__ import annotations

import os
from datetime import datetime

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider


class SliceViewer:
    """Affiche un ou deux volumes 3D avec navigation entre les coupes.

    Modes :
      - Vue simple  : SliceViewer(vol, title="côté").show()
      - Vue double  : SliceViewer(vol_dessus, title="dessus",
                                  vol2=vol_cote, title2="côté").show()

    Navigation :
      - Glisser le slider en bas de la fenêtre.
      - Faire défiler la molette de la souris.
    """

    def __init__(
        self,
        vol: np.ndarray,
        title: str = "Coupe",
        vol2: np.ndarray | None = None,
        title2: str = "",
    ) -> None:
        self._vol = vol
        self._vol2 = vol2
        self._title = title
        self._title2 = title2
        self._nb_slices = vol.shape[0]


    # ------------------------------------------------------------------
    # Vues internes
    # ------------------------------------------------------------------

    def show(self) -> None:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 7))
        plt.subplots_adjust(bottom=0.12)

        img1 = ax1.imshow(self._vol[0], cmap="gray", vmin=0, vmax=255, origin="upper")
        ax1.set_title(f"Coupe 0  |  {self._title}")

        img2 = ax2.imshow(self._vol2[0], cmap="gray", vmin=0, vmax=255, origin="upper")
        ax2.set_title(f"Coupe 0  |  {self._title2}")

        ax_slider = plt.axes([0.2, 0.04, 0.6, 0.03])
        slider = Slider(ax_slider, "Coupe", 0, self._nb_slices - 1, valinit=0, valstep=1)

        def update(val: float) -> None:
            coupe = int(slider.val)
            img1.set_data(self._vol[coupe])
            ax1.set_title(f"Coupe {coupe}  |  {self._title}")
            img2.set_data(self._vol2[coupe])
            ax2.set_title(f"Coupe {coupe}  |  {self._title2}")
            fig.canvas.draw_idle()

        slider.on_changed(update)
        fig.canvas.mpl_connect("scroll_event", lambda e: self._on_scroll(e, slider))
        plt.show()

    def save(self, base_dir: str = "export") -> str:
        """Enregistre les coupes dans base_dir/<date_heure>/<vue>/coupe_NNN.png.

        Args:
            base_dir: Dossier racine de l'export. Défaut : "export" (relatif au cwd).

        Returns:
            Le chemin du dossier horodaté créé (ex: export/2026-07-31_14-30-00).
        """
        horodatage = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        dossier_export = os.path.join(base_dir, horodatage)

        self._save_volume(self._vol, self._title, dossier_export)
        if self._vol2 is not None:
            self._save_volume(self._vol2, self._title2, dossier_export)

        print(f"Export terminé : {dossier_export}")
        return dossier_export

    @staticmethod
    def _save_volume(vol: np.ndarray, vue: str, dossier_base: str) -> None:
        """Enregistre toutes les coupes d'un volume dans dossier_base/vue/."""
        dossier = os.path.join(dossier_base, vue)
        os.makedirs(dossier, exist_ok=True)
        for i in range(vol.shape[0]):
            plt.imsave(
                os.path.join(dossier, f"coupe_{i:03d}.png"),
                vol[i],
                cmap="gray",
                vmin=0,
                vmax=255,
            )
        

    # ------------------------------------------------------------------
    # Gestion de la molette
    # ------------------------------------------------------------------

    @staticmethod
    def _on_scroll(event, slider: Slider) -> None:
        nouvelle_valeur = np.clip(slider.val + event.step, 0, slider.valmax)
        slider.set_val(nouvelle_valeur)
