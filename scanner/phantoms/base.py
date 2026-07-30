"""Classe de base abstraite pour tout fantôme (objet scannable).

Un "fantôme" est le terme médical pour un objet de référence utilisé
pour calibrer ou simuler un scanner.
"""

from abc import ABC, abstractmethod
from typing import List

from scanner.models.zone import ZoneConfig


class Phantom(ABC):
    """Interface commune à tout objet que le scanner peut numériser.

    Pour créer un nouveau fantôme (ex. : une pomme, un cerveau…),
    il suffit d'hériter de cette classe et d'implémenter les 4 propriétés.

    Exemple minimal :
        class PommePhantom(Phantom):
            @property
            def nb_slices(self) -> int: return 300
            @property
            def size(self) -> int: return 400
            @property
            def noise_sigma(self) -> float: return 8.0
            @property
            def zones(self) -> list[ZoneConfig]:
                return [ZoneConfig(nom="chair", valeur=100, demi_axes=(80, 80, 80))]
    """

    @property
    @abstractmethod
    def nb_slices(self) -> int:
        """Nombre de coupes dans le volume 3D (axe Z)."""
        ...

    @property
    @abstractmethod
    def size(self) -> int:
        """Largeur et hauteur (en pixels) de chaque coupe carrée."""
        ...

    @property
    @abstractmethod
    def zones(self) -> List[ZoneConfig]:
        """Liste des zones anatomiques, par ordre de priorité croissante.

        La dernière zone de la liste écrase toutes les précédentes
        (comme des calques superposés).
        """
        ...

    @property
    @abstractmethod
    def noise_sigma(self) -> float:
        """Écart-type du bruit gaussien simulant le bruit du capteur (0 = sans bruit)."""
        ...
