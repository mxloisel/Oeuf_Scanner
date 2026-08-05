import numpy as np
import matplotlib.pyplot as plt
from skimage.io import imread
from skimage import segmentation, feature, future
from sklearn.ensemble import RandomForestClassifier
from functools import partial

# The input image.
# image = imread("export/2026-07-31_16-27-41/côté/coupe_200.png", as_gray=True)
# image = imread("export/tests/scanner_crane.jpg", as_gray=True)
image = imread("export/tests/scanner_crane_cote.jpg", as_gray=True)

h, w = image.shape

# Training labels: 0 = unlabeled, adjust rectangles to match your image zones.
training_labels = np.zeros((h, w), dtype=np.uint8)
training_labels[:int(h * 0.05), :] = 1           # background (top band)
training_labels[int(h * 0.95):, :] = 1           # background (bottom band)
training_labels[:, :int(w * 0.05)] = 1           # background (left band)
training_labels[:, int(w * 0.95):] = 1           # background (right band)
training_labels[int(h*0.4):int(h*0.6), int(w*0.4):int(w*0.6)] = 2  # interior
training_labels[int(h*0.2):int(h*0.3), int(w*0.2):int(w*0.3)] = 3  # shell/bone

sigma_min = 1
sigma_max = 16
features_func = partial(
    feature.multiscale_basic_features,
    intensity=True,
    edges=True,
    texture=True,
    sigma_min=sigma_min,
    sigma_max=sigma_max,
    channel_axis=None,  # grayscale image
)
features = features_func(image)
clf = RandomForestClassifier(n_estimators=50, n_jobs=-1, max_depth=10, max_samples=0.05)
clf = future.fit_segmenter(training_labels, features, clf)
result = future.predict_segmenter(features, clf)

fig, ax = plt.subplots(1, 2, sharex=True, sharey=True, figsize=(9, 4))
ax[0].imshow(segmentation.mark_boundaries(image, result, mode='thick'), cmap='gray')
ax[0].contour(training_labels)
ax[0].set_title('Image, masques et frontières')
ax[1].imshow(result, cmap='jet')
ax[1].set_title('Segmentation')
fig.tight_layout()
plt.show()
