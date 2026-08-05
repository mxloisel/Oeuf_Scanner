"""
Segmentation multi-zones par Multi-Otsu avec correction d'illumination.

Workflow :
1. Débruitage (flou gaussien léger) -> atténue le bruit / moiré
2. Correction d'illumination (soustraction d'un fond estimé par flou gaussien large)
3. Détermination du nombre de classes (manuel ou automatique via pics d'histogramme)
4. Seuillage Multi-Otsu
5. Nettoyage morphologique (petits objets / petits trous)
6. Labellisation des régions connexes + propriétés (aire, centroïde, etc.)
"""

import numpy as np
from skimage import io, color, morphology, measure
from skimage.filters import threshold_multiotsu
from scipy.ndimage import gaussian_filter
from scipy.signal import find_peaks
import matplotlib.pyplot as plt


# ----------------------------------------------------------------------
# 1. Chargement
# ----------------------------------------------------------------------
def load_grayscale(path):
    img = io.imread(path)
    if img.ndim == 3:
        if img.shape[2] == 4:
            img = color.rgba2rgb(img)
        img = color.rgb2gray(img)
    # normalise en [0, 1] float
    img = img.astype(float)
    if img.max() > 1.0:
        img = img / img.max()
    return img


# ----------------------------------------------------------------------
# 2. Débruitage
# ----------------------------------------------------------------------
def denoise(image, sigma=1.5):
    """Flou gaussien léger pour lisser le bruit / moiré sans détruire les contours."""
    return gaussian_filter(image, sigma=sigma)


# ----------------------------------------------------------------------
# 3. Correction d'illumination (retire le dégradé de fond)
# ----------------------------------------------------------------------
def correct_illumination(image, sigma=80):
    """
    Estime le fond (basse fréquence spatiale) par un flou gaussien à grand rayon,
    puis le soustrait. Le résultat est renormalisé en [0, 1].
    sigma doit être nettement plus grand que la taille des objets à préserver.
    """
    background = gaussian_filter(image, sigma=sigma)
    corrected = image - background
    corrected = corrected - corrected.min()
    corrected = corrected / (corrected.max() + 1e-8)
    return corrected, background


# ----------------------------------------------------------------------
# 4. Détermination automatique du nombre de classes
# ----------------------------------------------------------------------
def optimal_n_classes(image, max_classes=6, prominence_ratio=0.02):
    """
    Compte les pics (modes) de l'histogramme lissé.
    n_classes ~= nombre de pics + 1 (les seuils séparent les modes).
    Retourne une valeur bornée entre 2 et max_classes.
    """
    hist, _ = np.histogram(image.ravel(), bins=256, range=(0, 1))
    smoothed = gaussian_filter(hist.astype(float), sigma=3)
    peaks, _ = find_peaks(smoothed, prominence=smoothed.max() * prominence_ratio)
    n = len(peaks) + 1
    return int(np.clip(n, 2, max_classes))


# ----------------------------------------------------------------------
# 5. Seuillage Multi-Otsu
# ----------------------------------------------------------------------
def segment_multiotsu(image, n_classes):
    thresholds = threshold_multiotsu(image, classes=n_classes)
    regions = np.digitize(image, bins=thresholds)
    return regions, thresholds


# ----------------------------------------------------------------------
# 6. Nettoyage morphologique
# ----------------------------------------------------------------------
def clean_regions(regions, min_size=100):
    cleaned = np.zeros_like(regions)
    for label_val in np.unique(regions):
        mask = regions == label_val
        mask = morphology.remove_small_objects(mask, max_size=min_size)
        mask = morphology.remove_small_holes(mask, max_size=min_size)
        cleaned[mask] = label_val
    return cleaned


# ----------------------------------------------------------------------
# Pipeline complet
# ----------------------------------------------------------------------
def main(path, manual_n_classes=None, min_size=100):
    image = load_grayscale(path)

    n_classes = manual_n_classes or optimal_n_classes(image)
    print(f"Nombre de classes utilisé : {n_classes}")

    regions, thresholds = segment_multiotsu(image, n_classes)
    print(f"Seuils trouvés : {thresholds}")

    regions_clean = clean_regions(regions, min_size=min_size)

    labeled = measure.label(regions_clean)
    props = measure.regionprops(labeled, intensity_image=image)
    print(f"Nombre de régions labellisées : {labeled.max()}")
    for p in props:
        print(f"  région {p.label} - aire={p.area:.0f}px, "
              f"intensité moyenne={p.intensity_mean:.3f}, centroïde={p.centroid}")

    # --- visualisation ---
    fig, axes = plt.subplots(2, 2)

    axes[0, 0].imshow(image, cmap='gray');         axes[0, 0].set_title('Original')
    axes[0, 1].imshow(regions, cmap='nipy_spectral');       axes[0, 1].set_title(f'Multi-Otsu ({n_classes} classes)')
    axes[1, 0].imshow(regions_clean, cmap='nipy_spectral'); axes[1, 0].set_title('Nettoyé (morphologie)')
    axes[1, 1].imshow(labeled, cmap='nipy_spectral');       axes[1, 1].set_title(f'{labeled.max()} régions labellisées')
    for ax in axes.ravel():
        ax.axis('off')
    plt.tight_layout()
    plt.savefig('segmentation_result.png', dpi=150)
    plt.show()

    return regions_clean, labeled, props


if __name__ == "__main__":
    # Sur ton image : 4 zones visibles à l'oeil (fond, anneau, remplissage, disque intérieur)
    # -> tu peux fixer manual_n_classes=4 directement, ou laisser None pour auto-détection
    main("export/2026-07-31_16-27-41/côté/coupe_200.png", manual_n_classes=4)
    # main("export/tests/scanner_crane.jpg",  manual_n_classes=3)
    # main("export/tests/scanner_crane_cote.jpg",  manual_n_classes=4)