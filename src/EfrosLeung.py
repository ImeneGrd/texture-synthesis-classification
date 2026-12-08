import numpy as np
import matplotlib.pyplot as plt
import random

import time

from PIL import Image
from pathlib import Path

def load_texture(fileName):
    """
    Loads a grayscale or RGB image as a NumPy array.
    """
    with Image.open(fileName) as image:
        if image.mode not in ("L", "RGB"):
            image = image.convert("RGB")

        return np.array(image)

# charge une texture
def load_texture_(fileName):
    #print("\nin function load_texture.")
    #print("="*30)
    try:
        with Image.open(fileName) as img:
            img.show()
            print(f"\nImage {fileName} opened !")
            print(f"Format: {img.format} - Size: {img.size} - Mode: {img.mode}")

            # DEBUG
            # img = plt.imread(fileName)
            # plt.imshow(img)
            # plt.show()

            img_array = np.array(img)
            print(f"Shape : {img_array.shape}")

            return img_array
    except IOError:
        print(f"Failed to load {fileName}. Check the file path")


# extraire un patch aléatoire pour remplir l'image de base
def get_random_patch(texture, patch_size):
    #print("\nin function get_random_patch.")
    #print("="*30)
    h, w = texture.shape[:2]

    if patch_size <= 0 or patch_size > h or patch_size > w:
        print("Patch size is too long")
        return

    #print(f"Height: {h} - Width: {w} - Mode: {mode}")

    i, j = random.randint(0, h-patch_size), random.randint(0, w-patch_size)
    #print(f"(i, j) = ({i}, {j})")

    patch = texture[i:i+patch_size, j:j+patch_size]

    #print(f"Patch size: {patch.shape}")
    return patch


# PIL = (largeur, hauteur) = (width, height)
# numpy = (hauteur, largeur) = (height, width)
def init_base_image(fileName, height, width, mode, patch):
    #print("\nin function init_base_image.")
    #print("="*30)

    is_filled = np.zeros((height, width), dtype=bool)

    size = (width, height)
    img = Image.new(mode, size, "white")
    patch_h, patch_w = patch.shape[:2]

    i, j = (height - patch_h) // 2, (width - patch_w) // 2

    #print(f"image to fill - size: ({height}, {width})")
    #print(f"patch - start position: ({i}, {j})")

    img_array = np.array(img)
    img_array[i:i+patch_h, j:j+patch_w] = patch
    is_filled[i:i+patch_h, j:j+patch_w] = True

    # DEBUG
    # img = Image.fromarray(img_array)

    # path = "results/" + fileName + ".png"
    # img.save(path)

    # image = plt.imread(path)
    # plt.imshow(image)
    # plt.show()

    return img_array, is_filled

def get_max_neighbors(neighborhood_size, is_filled):
    #print("\nin function get_max_neighbors.")
    #print("="*30)
    pixel = None

    h, w = is_filled.shape

    radius = neighborhood_size // 2
    max_neighbors = 0

    for i in range(h):
        for j in range(w):
            if is_filled[i, j]: continue
            else:
                r_start, r_stop = max(0, i - radius), min(h, i + radius+1)
                c_start, c_stop = max(0, j - radius), min(w, j + radius+1)

                neighborhood = is_filled[r_start:r_stop, c_start:c_stop]
                neighbor_count = np.count_nonzero(neighborhood)

                if neighbor_count > max_neighbors:
                    max_neighbors = neighbor_count
                    pixel = (i,j)

    # debug
    # print(f"max neighbors: {max_neighbors}")
    # print(f"chosen pixel: {pixel}")
    
    return pixel

# calcul de SSD : distance aux moindre carré
def compute_distance(w, src_patch):
    dist = 0.0

    for i, j, color in w:
        color = color.astype(np.float64) # on convertit pcq les couleurs sont stockées en uint8
        src_color = src_patch[i,j].astype(np.float64)

        dist += np.sum((color - src_color) ** 2)

    return dist / len(w)

# version optimisée du calcul de distances
def compute_distances(w, source_patches):
    """
    Computes the SSD to every source windown using only known pixels.
    """
    rows = np.array([i for i, j, color in w], dtype=np.intp)
    cols = np.array([j for i, j, color in w], dtype=np.intp)
    colors = np.array([color for i, j, color in w], dtype=np.float64)

    differences = source_patches[:, :, rows, cols] - colors

    # niveaux de gris
    if differences.ndim == 3:
        return np.sum(differences ** 2, axis=2) / len(w)

    # RGB
    return np.sum(differences ** 2, axis=(2,3)) / len(w)

#def effros_leung(fileName, patch_size, neighborhood_size, output_fileName):
def effros_leung(fileName, output_size, patch_size, neighborhood_size, epsilon, output_fileName):
    """
    Synthesis RGB or grayscale texture.

    params:
        - fileName: the texture to load
        - output_size: size of the generated image (height, width).
        - patch_size: the random patch to extract from the texture to fill the base image
        - neighborhood_size: the size of the neighborhood around the central pixel to fill
        - epsilon: tolerance used to select patches close to the best match
        - output_fileName: the name of the image we output at the end

    returns:
        - img: the generated image.
    """

    if isinstance(fileName, np.ndarray): # patch de DT
        texture = fileName
    else: # texture rgb depuis un dossier
        texture = load_texture(fileName)

    # format de l'image
    if texture.ndim == 2: mode = "L"
    elif texture.ndim == 3 and texture.shape[2] == 3: mode = "RGB"
    else: raise ValueError("the source must be of shape (h,w) or (h,w,3)")

    height, width = output_size
    source_height, source_width = texture.shape[:2]

    # vérifs de sécurité
    if texture.dtype != np.uint8: raise ValueError("pixels type must be uint8.")
    if not 1 <= patch_size <= min(height, width, source_height, source_width): raise ValueError("initial patch must fit in the source image.")
    if neighborhood_size < 3 or neighborhood_size % 2 == 0: raise ValueError("neighborhood size must be odd and >= 3.")
    if neighborhood_size > min(source_height, source_width): raise ValueError("neighborhood size must fit in the source image.")
    if epsilon < 0: raise ValueError("epsilon must be positive.")

    # initialisation de l'image à synthétiser
    patch = get_random_patch(texture, patch_size)
    img_array, is_filled = init_base_image(output_fileName, height, width, mode, patch)
    radius = neighborhood_size // 2

    # préparation des patchs sources - optimisation: on les prépare toutes en une fois
    source_patches = np.lib.stride_tricks.sliding_window_view(
        texture.astype(np.float64),
        (neighborhood_size, neighborhood_size),
        axis=(0, 1)
    )
    # sur des textures rgb on déplace les composantes sur le dernier axe - optimisation
    if texture.ndim == 3: source_patches = np.moveaxis(source_patches, 2, -1)

    while not np.all(is_filled):
        pixel = get_max_neighbors(neighborhood_size, is_filled) # on recup le pixel dont le voisinage a le + d'info
        w = []

        # construction du voisinage connu autour du pixel
        for i in range (neighborhood_size):
            for j in range (neighborhood_size):
                img_i = pixel[0] - radius + i
                img_j = pixel[1] - radius + j

                if 0 <= img_i < height and 0 <= img_j < width and is_filled[img_i, img_j]:
                    w.append((i, j, img_array[img_i, img_j]))

        # on calcule les distances assez proches
        distances = compute_distances(w, source_patches)
        threshold = (1 + epsilon) * distances.min()
        candidates = np.argwhere(distances <= threshold)

        # choix aléatoir d'un patch candidat 
        src_i, src_j = random.choice(candidates) + radius
        img_array[pixel[0], pixel[1]] = texture[src_i, src_j]
        is_filled[pixel[0], pixel[1]] = True

    img = Image.fromarray(img_array)

    if output_fileName is not None:
        output_path = Path("results") / output_fileName
        output_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(output_path)

    return img


# --------- TESTS --------- #

if __name__ == "__main__":
#    texture = load_texture("../data/textures_data/text3.png")
#    patch = get_random_patch(texture, 4)
#
#    img_array, is_filled = init_base_image("test_0", 100, 100, "RGB", patch)
#
#    pixel = get_max_neighbors(5, is_filled)

    image_path = "data/textures_data/text2.png"
    output_size = (64, 64)
    patch_size = 10
    neighborhood_size = 15
    epsilon = 0.07
    output_fileName = "text4_64x64_10_15_007_optim.png"

    print("starting synthesis..")
    start_time = time.perf_counter()
    img = effros_leung(image_path, output_size, patch_size, neighborhood_size, epsilon, output_fileName)
    execution_time = time.perf_counter() - start_time

    print(f"\nExecution time: {execution_time:.2f} seconds / {execution_time / 60:.2f} minutes")

    with open("results/execution_times.txt", "a", encoding="utf-8") as file:
        file.write(
            f"output_size={output_size}, "
            f"patch_size={patch_size}, "
            f"neighborhood_size={neighborhood_size}, "
            f"epsilon={epsilon}, "
            f"time={execution_time:.2f}s / {execution_time / 60:.2} minutes\n"
        )
    print("\nsynthesis succesfully done. check the texture on /results/" + output_fileName + "\n")
