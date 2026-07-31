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
        "--sigma",
        type=float,
        default=None,
        metavar="SIGMA",
        help="Écart-type du bruit gaussien (0 = sans bruit). Défaut : valeur du fantôme.",
    )

    parser.add_argument(
        "--display",
        action="store_true",
        help="Afficher les volumes générés dans une fenêtre graphique.",
    )

    parser.add_argument(
        "--export",
        action="store_true",
        help="Exporter les volumes générés dans le dossier 'export/'.",
    )
    return parser.parse_args()


def main() -> None:
    """Point d'entrée principal."""
    args = _parse_args()

    if (not args.export and not args.display) :
        print(
            "Aucune action demandée : utilisez --display pour afficher ou --export pour exporter."
        )
        return

    phantom = EggPhantom()
    builder = VolumeBuilder(phantom)

    print("Génération des deux volumes (dessus + côté)…")
    vol_dessus = builder.build("dessus", sigma=args.sigma)
    vol_cote = builder.build("cote", sigma=args.sigma)
    viewer = SliceViewer(vol_dessus, title="dessus", vol2=vol_cote, title2="côté")
    if args.export:
        print("Export des volumes dans le dossier 'export/'…")
        viewer.save()
    if args.display:
        print("Terminé. Ouverture de la fenêtre…")
        viewer.show()


if __name__ == "__main__":
    main()
