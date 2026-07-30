"""Interface en ligne de commande du scanner CT.

Point d'entrée principal du programme. Se lance via :
  python -m scanner.cli.main          (sans installation)
  ct-scanner                          (après `pip install -e .`)
"""

import argparse

from scanner.core.volume_builder import VolumeBuilder
from scanner.display.viewer import SliceViewer
from scanner.phantoms.egg import EggPhantom


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="ct-scanner",
        description="Simulateur de scanner CT pédagogique.",
    )
    parser.add_argument(
        "orientation",
        nargs="?",
        choices=VolumeBuilder.ORIENTATIONS,
        default=None,
        help=(
            "Orientation de la vue : 'dessus' ou 'cote'. "
            "Si absent, les deux vues sont affichées côte à côte."
        ),
    )
    parser.add_argument(
        "--sigma",
        type=float,
        default=None,
        metavar="SIGMA",
        help="Écart-type du bruit gaussien (0 = sans bruit). Défaut : valeur du fantôme.",
    )
    return parser.parse_args()


def main() -> None:
    """Point d'entrée principal."""
    args = _parse_args()

    # Instanciation du fantôme et du builder
    phantom = EggPhantom()
    builder = VolumeBuilder(phantom)

    if args.orientation is None:
        # Aucune orientation précisée → on génère et affiche les deux
        print("Génération des deux volumes (dessus + côté)…")
        vol_dessus = builder.build("dessus", sigma=args.sigma)
        vol_cote = builder.build("cote", sigma=args.sigma)
        print("Terminé. Ouverture de la fenêtre…")
        viewer = SliceViewer(vol_dessus, title="dessus", vol2=vol_cote, title2="côté")
    else:
        print(f"Génération du volume en orientation '{args.orientation}'…")
        vol = builder.build(args.orientation, sigma=args.sigma)
        print(f"Terminé : {vol.shape}. Ouverture de la fenêtre…")
        viewer = SliceViewer(vol, title=args.orientation)

    viewer.show()


if __name__ == "__main__":
    main()
