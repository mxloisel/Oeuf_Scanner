import matplotlib
import matplotlib.pyplot as plt
import numpy as np

from pathlib import Path
from skimage.io import imread
from skimage import filters, morphology
from matplotlib.widgets import Slider
from tqdm import tqdm


matplotlib.rcParams['font.size'] = 9

IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.tif', '.tiff', '.bmp'}


# ----------------------------------------------------------------------
# 1. Chargement
# ----------------------------------------------------------------------
def load_grayscale(path):
    return imread(path, as_gray=True)

def load_images_from_folder(folder):
    paths = sorted(p for p in Path(folder).iterdir() if p.suffix.lower() in IMAGE_EXTENSIONS)
    return [load_grayscale(p) for p in tqdm(paths, desc='Chargement', unit='img')]


# ----------------------------------------------------------------------
# 2. Seuillage Multi-Otsu
# ----------------------------------------------------------------------
def segment_multiotsu(image, n_classes):
    thresholds = filters.threshold_multiotsu(image, classes=n_classes)
    regions = np.digitize(image, bins=thresholds)
    return regions, thresholds


# ----------------------------------------------------------------------
# 3. Détection de contours
# ----------------------------------------------------------------------
def detect_edges(image, regions):
    edge_roberts = filters.roberts(image)
    edge_sobel = filters.sobel(image)
    otsu_edge_roberts = filters.roberts(regions)
    otsu_edge_sobel = filters.sobel(regions)
    otsu_clean_edge_sobel = filters.sobel(morphology.remove_small_objects(regions, max_size=100))   
    otsu_clean_edge_roberts = filters.roberts(morphology.remove_small_objects(regions, max_size=100))
    return edge_roberts, edge_sobel, otsu_edge_roberts, otsu_edge_sobel, otsu_clean_edge_sobel, otsu_clean_edge_roberts 

# ----------------------------------------------------------------------
# 4. Nettoyage morphologique
# ----------------------------------------------------------------------
def clean_regions(regions, min_size=100):
    cleaned = np.zeros_like(regions)
    for label_val in np.unique(regions):
        mask = regions == label_val
        mask = morphology.remove_small_objects(mask, max_size=min_size)
        mask = morphology.remove_small_holes(mask, max_size=min_size)
        cleaned[mask] = label_val
    return cleaned


def on_scroll(event, slider, nb_images):
    nouvelle_valeur = np.clip(slider.val + event.step, 0, nb_images - 1)
    slider.set_val(nouvelle_valeur)


# ----------------------------------------------------------------------
# Pipeline complet
# ----------------------------------------------------------------------
def main(path, n_classes=3):
    p = Path(path)
    _main_folder(p, n_classes)


def _process_image(image, n_classes):
    regions, thresholds = segment_multiotsu(image, n_classes)
    regions_clean = clean_regions(regions, min_size=100)
    edge_roberts, edge_sobel, otsu_edge_roberts, otsu_edge_sobel, otsu_clean_edge_sobel, otsu_clean_edge_roberts = detect_edges(image, regions_clean)
    return regions, regions_clean, edge_sobel, otsu_edge_sobel, otsu_clean_edge_sobel, edge_roberts, otsu_edge_roberts, otsu_clean_edge_roberts, thresholds


def _main_folder(folder, n_classes):
    images = load_images_from_folder(folder)
    nb_images = len(images)
    middle_index = nb_images // 2
    print(f"Nombre d'images chargées : {nb_images}")

    results = [_process_image(img, n_classes) for img in tqdm(images, desc='Traitement', unit='img')]
    all_regions, all_regions_clean, all_sobel, all_sobel_otsu, all_sobel_clean, all_roberts, all_roberts_otsu, all_roberts_clean, _ = zip(*results)

    fig, ax = plt.subplots(nrows=3, ncols=3)
    plt.subplots_adjust(bottom=0.2)

    img1 = ax[0, 0].imshow(images[middle_index], cmap='gray');           ax[0, 0].set_title(f'Original | Coupe {middle_index}')
    img2 = ax[0, 1].imshow(all_regions[middle_index], cmap='jet');       ax[0, 1].set_title(f'Multi-Otsu ({n_classes} classes)')
    img3 = ax[0, 2].imshow(all_regions_clean[middle_index], cmap='jet'); ax[0, 2].set_title('Nettoyé (morphologie)')
    img4 = ax[1, 0].imshow(all_sobel[middle_index], cmap='gray');      ax[1, 0].set_title('Sobel edge on original image')
    img5 = ax[1, 1].imshow(all_sobel_otsu[middle_index], cmap='gray');   ax[1, 1].set_title('Sobel edge on Multi-Otsu result')
    img6 = ax[1, 2].imshow(all_sobel_clean[middle_index], cmap='gray');  ax[1, 2].set_title('Sobel edge on cleaned Multi-Otsu result')
    img7 = ax[2, 0].imshow(all_roberts[middle_index], cmap='gray');      ax[2, 0].set_title('Roberts edge on original image')
    img8 = ax[2, 1].imshow(all_roberts_otsu[middle_index], cmap='gray');   ax[2, 1].set_title('Roberts edge on Multi-Otsu result')
    img9 = ax[2, 2].imshow(all_roberts_clean[middle_index], cmap='gray');  ax[2, 2].set_title('Roberts edge on cleaned Multi-Otsu result')
    
    for a in ax.ravel():
        a.axis('off')

    ax_slider = plt.axes([0.2, 0.05, 0.6, 0.03])
    slider = Slider(ax_slider, "Coupe", 0, nb_images - 1, valinit=middle_index, valstep=1)

    def update(val):
        coupe = int(slider.val)
        img1.set_data(images[coupe]);             ax[0, 0].set_title(f'Original | Coupe {coupe}')
        img2.set_data(all_regions[coupe])
        img3.set_data(all_regions_clean[coupe])
        img4.set_data(all_sobel[coupe])
        img5.set_data(all_sobel_otsu[coupe])
        img6.set_data(all_sobel_clean[coupe])
        img7.set_data(all_roberts[coupe])
        img8.set_data(all_roberts_otsu[coupe])
        img9.set_data(all_roberts_clean[coupe])
        fig.canvas.draw_idle()

    slider.on_changed(update)
    fig.canvas.mpl_connect("scroll_event", lambda event: on_scroll(event, slider, nb_images))

    plt.show()


if __name__ == "__main__":
    # main("export/tests/crane_face", n_classes=4)
    # main("export/tests/crane", n_classes=4)
    main("export/tests/oeuf", n_classes=4)