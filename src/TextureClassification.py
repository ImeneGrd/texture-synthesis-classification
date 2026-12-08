import numpy as np
import random

from PIL import Image, ImageFilter
from pathlib import Path

SIMPLE_FILTERS = (
    np.array([[-1, 1]], dtype=float),        # horizontal
    np.array([[-1], [1]], dtype=float),       # vertical
    np.array([[-1, 0], [0, 1]], dtype=float), # diagonale
    np.array([[0, -1], [1, 0]], dtype=float)  # anti diagonale
)

# ------------------------------------ Opérations sur les patchs ------------------------------------ #

def extract_patches(image_path, patch_size):
    """
    Extracts patches from a grayscale image.

    params:
        - image_path: path to the source image.
        - patch_size: the size of the patch (width, height)

    returns:
        - patches: the list of the patches ( 2D arrays of shape (height, width) ) extracted from the image.
        Incomplete patches from the border of the image are ignored.
    """
    width, height = patch_size
    # TODO: ajouter vérif validité height et width

    with Image.open(image_path) as image:
        pixels = np.array(image)

    image_height, image_width = pixels.shape
    patches = []

    for i in range(0, image_height - height + 1, height):
        for j in range(0, image_width - width + 1, width):
            patch = pixels[i:i + height, j:j + width]
            patches.append(patch)

    return patches

def subdivide_patches(patches, labels, patch_size):
    """
    Subdivides existing patches into smaller non overlapping patches.
    The new patches keep the labels of their parent patches.

    params:
        - patches: list of 2D Arrays.
        - labels: source image label for each patch.
        - patch_size: size of the divided patches (width, height).

    returns:
        - subpatches: list of smaller patches.
        - subpatch_labels: corresponding source image labels.
    """
    width, height = patch_size
    subpatches = []
    subpatch_labels = []

    for patch, label in zip(patches, labels):
        patch_height, patch_width = patch.shape

        for i in range(0, patch_height - height + 1, height):
            for j in range(0, patch_width - width + 1, width):
                subpatch = patch[i:i + height, j:j + width]
                subpatches.append(subpatch)
                subpatch_labels.append(label)

    return subpatches, subpatch_labels

def split_patches(patches):
    patches_half_size = len(patches) // 2

    mixed_patches = patches.copy()
    random.shuffle(mixed_patches)
    
    DO = mixed_patches[:patches_half_size]
    DT = mixed_patches[patches_half_size:]

    return DO, DT

# ------------------------------------ Description des patchs   ------------------------------------ #

def histogram_descriptor(patch, n_categories):
    """
    Computes a normalized grayscale histogram descriptor for a patch.

    params:
        - patch: 2D numpy array representing the patch to describe. Represents grayscale intensities.
        - n_categories: the number of catergories to split the histogram intensities into. Range: [0-255]
    
    returns:
        - descriptor: 1S numpy array of n_categories frequencies, one for each category.
    
    Each category value is normalized into a value in a [0-1] range.
    The sum of each value over the n_categories categories equals to 1.
    """
    height, width = patch.shape
    descriptor = [ 0 for _ in range(n_categories)]
    for i in range(height):
        for j in range(width):
            category = int(patch[i][j]) * n_categories // 256
            descriptor[category] += 1

    return np.array(descriptor, dtype=float) / (height * width)

def filter_descriptor(patch, filters):
    """
    Computes a texture descriptor using mean absolute filter responses.

    params:
        - patch: 2D numpy array representing the patch to describe.
        - filters: sequence of arrays representing the filters to apply.
    
    returns:
        - descriptor: 1D numpy array containing one mean absolute value for each filter.
    
    Each filter is slided over the patch pixel per pixel. No padding is used, the borders processing is ignored.
    """
    patch = patch.astype(float)
    height, width = patch.shape
    descriptor = []
    
    for filter in filters:
        filter_height, filter_width = filter.shape
        sum_abs = 0.0
        n_values = 0.0

        for i in range(height - filter_height + 1):
            for j in range(width - filter_width + 1):
                partition = patch[i:i + filter_height, j:j + filter_width]
                response = np.sum(partition * filter)
                sum_abs += abs(response)
                n_values += 1
        
        mean_value = sum_abs / n_values
        descriptor.append(mean_value)

    return np.array(descriptor)

def gabor_filter(theta, sigma, lmbd):
    """
    Builds Gabor filters.

    params:
        - theta: orientation in radius.
        - sigma: Gaussian standard deviation.
        - lmbd = frequency parameter.

    returns:
        - kernel: 2D array containing the filter coefficients.
    """
    if sigma <= 0 or lmbd <=0: raise ValueError("sigma and lmbd must be > 0.")

    radius = int(np.ceil(3 * sigma))
    coordinates = np.arange(-radius, radius + 1, dtype=float)
    x, y = np.meshgrid(coordinates, coordinates)

    x_prime = x * np.cos(theta) + y * np.sin(theta)
    y_prime = x * np.sin(theta) - y * np.cos(theta)

    gaussian = np.exp(
        -(x_prime**2 + y_prime**2) / (2 * sigma**2) 
    )
    oscillation = np.cos(2 * np.pi * lmbd * x_prime / sigma)

    return gaussian * oscillation

def create_gabor_filters(orientations=(0, np.pi/4, np.pi/2, 3*np.pi/4), sigmas = (2,4,8), lmbd = 0.5):
    """
    Builds 12 Gabor filters: 3 scales and 4 orientations.

    """
    return [
        gabor_filter(theta, sigma, lmbd)
        for sigma in sigmas
        for theta in orientations
    ]

def gabor_descriptor(patch, filters):
    """
    Describes a grayscale patch using Gabor filters response.

    For each filter, returns the mean and standard deviation of the absolute response. No padding used.
    """
    patch = np.asanyarray(patch, dtype=float) / 255.0
    if patch.ndim !=2: raise ValueError("a grayscale patch is required.")

    descriptor = []
    for kernel in filters:
        if kernel.shape[0] > patch.shape[0] or kernel.shape[1] > patch.shape[1]: raise ValueError("kernel must fit inside the patch.")

        windows = np.lib.stride_tricks.sliding_window_view(patch, kernel.shape)
        # convolution : on somme les produits à chaque position
        response = np.einsum(
            "ijuv,uv->ij",
            windows,
            kernel[::1, ::-1]
        )

        absolute_response = np.abs(response)
        descriptor.extend([
            absolute_response.mean(),
            absolute_response.std()
        ])

    return np.array(descriptor, dtype=float)

# ------------------------------------ Préparation des données  ------------------------------------ #

def prepare_dataset(images_dir, patch_size):
    """
    Pipeline of Preparing a Dataset to classify.

    Each image is devides into patches, then randomly split into DO and DT.

    Labels identify each patch's source image according to sorted fileName order.

    params:
        - images_dir: Directory containing the GIF images.
        - patch_size: the patch size (width, height).
    
    returns:
        - DO: optimization patches.
        - DT: Test patches.
        - DO_labels: source image label for each patch in DO.
        - DT_labels: source image label for each patch in DT.
    """
    image_paths = sorted(Path(images_dir).glob("*.gif"))

    DO = []
    DT = []
    DO_labels = []
    DT_labels = []
    for label, image_path in enumerate(image_paths):
        patches = extract_patches(image_path, patch_size)
        
        patches_DO, patches_DT = split_patches(patches)
        
        DO.extend(patches_DO)
        DT.extend(patches_DT)

        DO_labels.extend([label] * len(patches_DO))
        DT_labels.extend([label] * len(patches_DT))

    return DO, DT, DO_labels, DT_labels

def describe_patches(patches, descriptor, descriptor_parameter):
    """
    Describes the patches with a given descriptor function.

    params:
        - patches: non empty list of patches to describe.
        - descriptor: function to apply to each patch.
        - descriptor_parameters: parameter required for the descriptor (nb categories for histograms and FILTERS for filters).
    
    returns:
        - data: 2D NumPy array of shape (number of patches, descriptor size). Each row describes one patch.
    """
    data = []

    for patch in patches:
        values = descriptor(patch, descriptor_parameter)
        data.append(values)

    return np.array(data, dtype=float)

# ------------------------------------ Scores d'évaluations     ------------------------------------ #

def evaluate_clustering(source_labels, cluster_ids, k):
    """
    Computes cluster composition and purity.

    params:
        - source_labels: the texture images labels.
        - cluster_ids: clusters ids from the K-Means classification.
        - k: the number of clusters from the K-Means classification.
    
    returns:
        - composition: array with clusters as rows and source textures as columns.
        - purity: proporion between 0 and 1.
    """
    n_textures = max(source_labels) + 1
    composition = np.zeros((k, n_textures), dtype=int)

    for source, cluster in zip(source_labels, cluster_ids):
        composition[cluster, source] += 1

    majority_counts = composition.max(axis=1)
    purity = majority_counts.sum() / len(source_labels)

    return composition, purity

def adjusted_rand_index(composition):
    """
    Computes the Adjusted Rand Index (ARI) from a cluster composition table.

    params:
        - composition: 2D array - clusters as rows, textures as columns.

    returns:
        - ari: the adjusted rand index.
    """
    n = int(composition.sum())

    # si le dataset contient moins de 2 éléments, on renvoie 1 par convention
    if n < 2: return 1.0

    cluster_sizes = composition.sum(axis=1)
    texture_sizes = composition.sum(axis=0)
    total_pairs = n * (n - 1) // 2

    same_cluster = int(np.sum(cluster_sizes * (cluster_sizes - 1) // 2))    # paires dans le même cluster
    same_texture = int(np.sum(texture_sizes * (texture_sizes - 1) // 2))    # paires de la même texture
    same_both = int(np.sum(composition * (composition - 1) // 2))           # paire de mêmes textures placées dans le même cluster
    different_both = total_pairs - same_cluster - same_texture + same_both  # paire de textures différentes placées dans des clusters différents

    # index de Rand
    rand_index = (same_both + different_both) / total_pairs

    # accord attendu par hasard
    p_cluster = same_cluster / total_pairs
    p_texture = same_texture / total_pairs

    expected_rand = (p_cluster * p_texture + (1 - p_cluster) * (1 - p_texture))
    if expected_rand == 1.0: return 1.0 # deux partitions identiques

    return (rand_index - expected_rand) / (1 - expected_rand)

def precision_recall_by_texture(composition, cluster_labels=None):
    """
    Builds confusion matrix and computes precision and recall per texture.
    Each cluster is assigned to its majority texture.

    params:
        - composition: array with clusters as rows and textures as columns.

    returns:
        - precision: precision for each texture.
        - recall: recall for each texture.
        - confusion_matrix: counts with true textures on rows and predicted textures on columns.
    """
    n_textures = composition.shape[1]

    if cluster_labels is None:
        cluster_labels = composition.argmax(axis=1)

    confusion_matrix = np.zeros((n_textures, n_textures), dtype=int)

    for cluster in range(composition.shape[0]):
        predicted_texture = cluster_labels[cluster]

        for true_texture in range(n_textures):
            confusion_matrix[true_texture, predicted_texture] += ( composition[cluster, true_texture] )

    precision = np.zeros(n_textures, dtype=float)
    recall = np.zeros(n_textures, dtype=float)

    for texture in range(n_textures):
        tp = confusion_matrix[texture, texture]
        fp = confusion_matrix[:, texture].sum() - tp
        fn = confusion_matrix[texture, :].sum() - tp

        if tp + fp > 0:
            precision[texture] = tp / (tp + fp)
        if tp + fn > 0:
            recall[texture] = tp / (tp + fn)

    return precision, recall, confusion_matrix

# ------------------------------------ Bruits et Flou  ------------------------------------ #

def add_gaussian_noise(patch, sigma, rng):
    """
    Adds Gaussian noise to a grayscale patch.

    params:
        - patch: the patch to add the noise to.
        - sigma: noise on the 0-255 intensity.
        - rng: randome number generator.
    
    returns: a new uint8 array with values clipped to [0,255]
    """

    if sigma < 0: raise ValueError("sigma must be positive.")

    noise = rng.normal(loc=0.0, scale=sigma, size=patch.shape)
    noisy_patch = patch.astype(float) + noise

    return np.clip(np.rint(noisy_patch), 0, 255).astype(np.uint8)

def apply_gaussian_blurr(patch, radius):
    """
    Applies Gaussian blurr to a grayscale patch.

    params:
        - patch: the patch to apply the blurr to.
        - radius: gaussian standard deviation in pixel.
    
    returns: a new uint8 array with the same shape.
    """
    if radius < 0: raise ValueError("radius must be positive.")

    image = Image.fromarray(patch)
    blurred_images = image.filter(ImageFilter.GaussianBlur(radius=radius))

    return np.array(blurred_images)
