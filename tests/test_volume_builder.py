"""Tests unitaires de VolumeBuilder."""

import numpy as np
import pytest

from scanner.phantoms.egg import EggPhantom
from scanner.core.volume_builder import VolumeBuilder


@pytest.fixture
def builder() -> VolumeBuilder:
    return VolumeBuilder(EggPhantom())


def test_build_retourne_tableau_uint8(builder: VolumeBuilder) -> None:
    vol = builder.build("cote", sigma=0)
    assert vol.dtype == np.uint8


def test_build_forme_correcte(builder: VolumeBuilder) -> None:
    phantom = EggPhantom()
    vol = builder.build("cote", sigma=0)
    assert vol.shape == (phantom.nb_slices, phantom.size, phantom.size)


def test_build_orientation_invalide(builder: VolumeBuilder) -> None:
    with pytest.raises(ValueError):
        builder.build("diagonale")


def test_build_sans_bruit_valeurs_connues(builder: VolumeBuilder) -> None:
    """Le centre du volume doit contenir du blanc (valeur 128) en vue de côté."""
    vol = builder.build("cote", sigma=0)
    phantom = EggPhantom()
    cx = cy = phantom.size // 2
    cz = phantom.nb_slices // 2
    # La coupe centrale au centre doit être dans le blanc (ou le jaune)
    assert vol[cz, cy, cx] in (64, 128), (
        f"Valeur au centre inattendue : {vol[cz, cy, cx]}"
    )
