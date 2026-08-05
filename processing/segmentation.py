"""
Segmentation en deux passes : Otsu binaire (fond / œuf) puis Multi-Otsu
sur les pixels du premier plan seulement (jaune / blanc / coquille).
"""
from pathlib import Path
from matplotlib.widgets import Slider
import matplotlib.pyplot as plt
import numpy as np
from skimage import io
from tqdm import tqdm
from skimage.filters import threshold_otsu, threshold_multiotsu
from skimage.morphology import remove_small_objects
from scipy import ndimage as ndi

IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.tif', '.tiff', '.bmp'}


# ----------------------------------------------------------------------
# 1. Chargement
# ----------------------------------------------------------------------
def load_images_from_folder(folder):
    paths = sorted(p for p in Path(folder).iterdir() if p.suffix.lower() in IMAGE_EXTENSIONS)
    return [load_grayscale(p) for p in tqdm(paths, desc='Chargement', unit='img')]

def load_grayscale(path):
    return io.imread(path, as_gray=True).astype(float)


# ----------------------------------------------------------------------
# 2. Masque du premier plan (Otsu binaire)
# ----------------------------------------------------------------------
def foreground_mask(image):
    t_fond = threshold_otsu(image)
    mask = image > t_fond

    # garde uniquement le plus grand composant connexe
    lbl, n = ndi.label(mask)
    if n > 1:
        tailles = ndi.sum(mask, lbl, range(1, n + 1))
        mask = lbl == (np.argmax(tailles) + 1)

    return ndi.binary_fill_holes(mask)


# ----------------------------------------------------------------------
# 3. Seuillage Multi-Otsu sur le premier plan
# ----------------------------------------------------------------------
def segment_foreground(image, mask, n_classes=3):
    thresholds = threshold_multiotsu(image[mask], classes=n_classes)
    regions = np.digitize(image, bins=thresholds)
    regions = np.where(mask, regions, -1)  # -1 = fond exclu
    return regions


# ----------------------------------------------------------------------
# 4. Extraction des masques par zone
# ----------------------------------------------------------------------
def extract_masks(regions, min_size=50):
    mask_jaune    = remove_small_objects(regions == 0, max_size=min_size)
    mask_blanc    = remove_small_objects(regions == 1, max_size=min_size)
    mask_coquille = remove_small_objects(regions == 2, max_size=min_size)
    return mask_jaune, mask_blanc, mask_coquille


# ----------------------------------------------------------------------
# 5. Sauvegarde
# ----------------------------------------------------------------------
def save_masks(mask_jaune, mask_blanc, mask_coquille):
    io.imsave('jaune.png',    (mask_jaune    * 255).astype(np.uint8))
    io.imsave('blanc.png',    (mask_blanc    * 255).astype(np.uint8))
    io.imsave('coquille.png', (mask_coquille * 255).astype(np.uint8))


    
def on_scroll(event, slider, nb_images):
    nouvelle_valeur = slider.val + event.step
    # np.clip empêche de dépasser les bornes [0, NB_SLICES-1]
    nouvelle_valeur = np.clip(nouvelle_valeur, 0, nb_images - 1)
    slider.set_val(nouvelle_valeur)   # set_val met à jour le slider ET appelle update()


# ----------------------------------------------------------------------
# Pipeline complet
# ----------------------------------------------------------------------
def main(path, n_classes=3, min_size=50):
    images= load_images_from_folder(path)
    nb_images = len(images)
    middle_index = nb_images // 2
    print(f"Nombre d'images chargées : {nb_images}")

    masks_fg = [foreground_mask(img) for img in tqdm(images, desc='Masque fond  ', unit='img')]
    masks_jaunes, masks_blancs, masks_coquilles, regions = [], [], [], []
    for img, mask_fg in tqdm(zip(images, masks_fg), desc='Segmentation ', unit='img', total=len(images)):
        region = segment_foreground(img, mask_fg, n_classes)
        mask_jaune, mask_blanc, mask_coquille = extract_masks(region, min_size)
        masks_jaunes.append(mask_jaune)
        masks_blancs.append(mask_blanc)
        masks_coquilles.append(mask_coquille)
        regions.append(region)

    # --- Mode vue pour faire défiller les images d'un dossiers ---
    fig, ax = plt.subplots(nrows=2, ncols=3)
    plt.subplots_adjust(bottom=0.2)

    img1 = ax[0, 0].imshow(images[middle_index], cmap='gray')
    ax[0, 0].set_title(f'Original | Coupe {middle_index}')

    img2 = ax[0, 1].imshow(regions[middle_index], cmap='gray')
    ax[0, 1].set_title('Multi Otsu')

    img3 = ax[1, 0].imshow(masks_jaunes[middle_index], cmap='gray')
    ax[1, 0].set_title('Couche n°1')

    img4 = ax[1, 1].imshow(masks_blancs[middle_index], cmap='gray')
    ax[1, 1].set_title('Couche n°2')

    img5 = ax[1, 2].imshow(masks_coquilles[middle_index], cmap='gray')
    ax[1, 2].set_title('Couche n°3')
    
    for a in ax.ravel():
        a.axis('off')

    ax_slider = plt.axes([0.2, 0.05, 0.6, 0.03])
    slider = Slider(ax_slider, "Coupe", 0, nb_images - 1 , valinit=middle_index, valstep=1)

    def update(val):
        coupe = int(slider.val)
        img1.set_data(images[coupe])
        ax[0, 0].set_title(f"Original | Coupe {coupe}")
        img2.set_data(regions[coupe])
        img3.set_data(masks_jaunes[coupe])
        img4.set_data(masks_blancs[coupe])
        img5.set_data(masks_coquilles[coupe])
        fig.canvas.draw_idle()

    slider.on_changed(update)
    fig.canvas.mpl_connect("scroll_event", lambda event: on_scroll(event, slider, nb_images))

    plt.show()

    # save_masks(mask_jaune, mask_blanc, mask_coquille)

    return masks_jaunes[middle_index], masks_blancs[middle_index], masks_coquilles[middle_index]


if __name__ == "__main__":
    # main("export/2026-07-31_16-27-41/côté")
    # main("export/tests")
    main("export/tests/crane", n_classes=4)
