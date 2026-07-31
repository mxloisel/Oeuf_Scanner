# CT Scanner — Simulateur pédagogique

Simulateur de scanner CT (tomodensitométrie) en Python.  
Génère des volumes 3D synthétiques à partir de **fantômes** — des objets géométriques paramétrables — et les affiche sous forme de coupes interactives.

Projet initialement conçu autour d'un oeuf de poule, mais l'architecture est extensible à n'importe quelle forme (fruit, organe, etc.).

---

## Structure du projet

```
scanner_oeuf/
├── pyproject.toml              # métadonnées et dépendances (équivalent pom.xml)
├── scanner/
│   ├── models/
│   │   └── zone.py             # dataclass ZoneConfig — décrit une zone anatomique
│   ├── phantoms/
│   │   ├── base.py             # classe abstraite Phantom (interface)
│   │   └── egg.py              # EggPhantom — oeuf de poule (implémentation concrète)
│   ├── core/
│   │   └── volume_builder.py   # VolumeBuilder — construit le volume 3D
│   ├── display/
│   │   └── viewer.py           # SliceViewer — visionneuse interactive matplotlib
│   └── cli/
│       └── main.py             # point d'entrée en ligne de commande
└── tests/
    └── test_volume_builder.py
```

---

## Prérequis

- Python 3.10+
- Un environnement virtuel (ex. : `myFirstVenv`)

---

## Installation

```bash
# Créer et activer l'environnement virtuel (une seule fois)
python -m venv myFirstVenv
myFirstVenv\Scripts\activate      # Windows
# source myFirstVenv/bin/activate  # macOS / Linux

# Installer le projet en mode éditable
pip install -e .
```

---

## Utilisation

```bash
# Afficher les deux vues côte à côte (dessus + côté)
python -m scanner.cli.main

# Sans bruit gaussien
python -m scanner.cli.main --sigma 0

# Avec export
python -m scanner.cli.main --export

# Après `pip install -e .`, commande directe disponible :
ct-scanner
ct-scanner --sigma 0
```

**Navigation dans la fenêtre :**
- Glisser le slider en bas pour changer de coupe
- Molette de la souris pour défiler coupe par coupe

---

## Exporter les coupes en images

Depuis le code, après avoir créé le viewer :

```python
viewer = SliceViewer(vol_dessus, title="dessus", vol2=vol_cote, title2="côté")
viewer.save()                    # → export/2026-07-31_14-30-00/dessus/ + .../côté/
viewer.save("C:/mes_exports")    # dossier racine personnalisé
```

Structure générée :
```
export/
└── 2026-07-31_14-30-00/
    ├── dessus/
    │   ├── coupe_000.png
    │   └── …
    └── côté/
        ├── coupe_000.png
        └── …
```

Le dossier `export/` est ignoré par Git (`.gitignore`).

---

## Ajouter un nouveau fantôme

Créer un fichier dans `scanner/phantoms/`, hériter de `Phantom` et implémenter les 4 propriétés :

```python
# scanner/phantoms/apple.py
from scanner.phantoms.base import Phantom
from scanner.models.zone import ZoneConfig

class ApplePhantom(Phantom):
    @property
    def nb_slices(self) -> int: return 300

    @property
    def size(self) -> int: return 400

    @property
    def noise_sigma(self) -> float: return 8.0

    @property
    def zones(self) -> list[ZoneConfig]:
        return [
            ZoneConfig(nom="peau",  valeur=220, demi_axes=(90, 85, 85), seuil_min=0.95, seuil_max=1.0),
            ZoneConfig(nom="chair", valeur=110, demi_axes=(90, 85, 85)),
        ]
```

`VolumeBuilder` et `SliceViewer` fonctionnent sans modification.

---

## Lancer les tests

```bash
pip install pytest
pytest tests/
```

