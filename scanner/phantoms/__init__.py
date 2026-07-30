"""Fantômes : les objets que le scanner peut numériser."""

from scanner.phantoms.base import Phantom
from scanner.phantoms.egg import EggPhantom

__all__ = ["Phantom", "EggPhantom"]
