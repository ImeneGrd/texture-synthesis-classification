import random
import time
import numpy as np
from PIL import Image
from pathlib import Path

from src.EfrosLeung import effros_leung
from src.KMeans import KMeans, assign_clusters
from src import utils
from src.TextureClassification import (
    SIMPLE_FILTERS,
    prepare_dataset,
    extract_patches,
    subdivide_patches,
    describe_patches,
    histogram_descriptor,
    filter_descriptor,
    evaluate_clustering,
    adjusted_rand_index,
    precision_recall_by_texture,
    add_gaussian_noise,
    apply_gaussian_blurr,
    create_gabor_filters,
    gabor_descriptor
)

MAX_ITERATIONS = 100
TOLERANCE = 1e-10

# ------------------------------------ Optimisation sur DO ------------------------------------ #

def fit_kmeans(data, k, seed):
    """
    Fits K-Means with a reproductible initializarion and returns its centers.
    """
    random.seed(seed)
    centroids, _ = KMeans(data, k, max_iteration=MAX_ITERATIONS, tolerance=TOLERANCE)

    return centroids

def compare_initializations(data, source_labels, k, seeds):
    """
    Computes purity and ARI for each initialization.
    """
    results = {}

    for seed in seeds:
        centroids = fit_kmeans(data, k, seed)
        _, cluster_ids = assign_clusters(data, centroids)

        composition, purity = evaluate_clustering(source_labels, cluster_ids, k)

        results[seed] = {
            "purity": purity,
            "ari": adjusted_rand_index(composition),
        }

    return results

def compare_descriptors(patches, source_labels, k, descriptor, configurations, seeds):
    """
    Compares descriptor configurations using the same patches and seeds.

    configuration maps each configuration name to its descriptor parameter.
    """
    results = {}

    for name, parameter in configurations.items():
        data = describe_patches(patches, descriptor, parameter)
        results[name] = compare_initializations(data, source_labels, k, seeds)

    return results

def compare_k(data, source_labels, k_values, seeds):
    """
    Compares several values of clusters k using the same descriptors.
    """
    results = {}

    for k in k_values:
        results[f"k = {k}"] = compare_initializations(data, source_labels, k, seeds)

    return results

def display_evaluation(title, composition, purity, texture_names, cluster_labels=None):
    """
    Displays clustering scores and classification results.

    For test data, cluster_labels must contain the labels learned on DO.
    """
    ari = adjusted_rand_index(composition)
    precision, recall, confusion_matrix = precision_recall_by_texture(composition, cluster_labels=cluster_labels)

    print(f"\n{title}")
    utils.print_clustering_evaluation(composition, purity, texture_names)
    print(f"ARI: {ari:.4f}")

    utils.print_classification_evaluation(precision, recall, confusion_matrix, texture_names)

def inspect_clustering(data, source_labels, texture_names, k, seed):
    """
    Runs K-Means on a dataset and displays detailed classification results.
    """
    centroids = fit_kmeans(data, k, seed)
    _, cluster_ids = assign_clusters(data, centroids)

    composition, purity = evaluate_clustering(source_labels, cluster_ids, k)
    display_evaluation(
        f"Detailed evaluation on DO - k = {k}, seed = {seed}",
        composition, purity, texture_names
    )

def inspect_histograms(patches, source_labels, texture_names, k, category_values, seeds):
    """
    Displays detailed results for several histogram configurations.
    """
    for n_categories in category_values:
        data = describe_patches(patches, histogram_descriptor, n_categories)

        print(f"\nHistogram with {n_categories} categories")

        for seed in seeds:
            inspect_clustering(data, source_labels, texture_names,k=k, seed=seed)

def run_gabor_experiment(DO, DO_labels, texture_names, k=4, n_categories=16, seeds=(0, 1, 2, 3, 4)):
    """
    Compares histogram descriptor and Gabor filters descriptor.
    """
    filters = create_gabor_filters()

    print("Computing Gabor descriptors..", flush=True)

    start = time.perf_counter()
    data_gabor = describe_patches(DO, gabor_descriptor, filters)
    print(f"Gabor Descriptors: {data_gabor.shape} - {time.perf_counter() - start}")

    mean = data_gabor.mean(axis=0)
    scale = data_gabor.std(axis=0)

    scale[scale < 1e-12] = 1.0 # éviter la division par 0
    
    data_gabor = (data_gabor - mean) / scale
    data_histogram = describe_patches(DO, histogram_descriptor, n_categories)

    results = {
        f"Histogram - {n_categories} categories": compare_initializations(data_histogram, DO_labels, k, seeds),
        f"Gabor - 12 filters - 24 standardized features": compare_initializations(data_gabor, DO_labels, k, seeds)
    }

    utils.print_descriptor_comparison(results, title="Histogram / Gabor comparison on DO")
    print("\nGabor Evaluation on DO")
    inspect_clustering(data_gabor, DO_labels, texture_names, k, seed=seeds[0])

    example_patches = []
    labels = np.asarray(DO_labels)

    for label, texture_name in enumerate(texture_names):
        index = int(np.flatnonzero(labels == label)[0])
        example_patches.append(DO[index])
        print(f"Visualisation: {texture_name}, DO[{index}]")

    output_dir = (Path(__file__).resolve().parent.parent) / "results" / "texture_classification" / "gabor"

    utils.plot_gabor_filters_and_responses(example_patches, texture_names, filters, output_dir)

    return results

def run_gabor_optimizations(DO, DO_labels, texture_names, k=4, seeds=(0,1,2,3,4)):
    """
    Compares 4 Gabor configurations using DO.
    """
    configurations = [
        ((2, 4, 8), 0.5), # config de base
        ((2, 4, 6), 0.5),
        ((2, 4, 8), 0.25), # plus grandes freq
        ((2, 4, 8), 0.75),
    ]

    results = {}
    for number, (sigmas, lmbd) in enumerate(configurations, start=1):
        name = f"Gabor - sigmas={sigmas}, lmbd={lmbd}"
        print(f"Config {number}/{len(configurations)}: {name}", flush=True)

        filters = create_gabor_filters(sigmas=sigmas, lmbd=lmbd)

        start = time.perf_counter()
        data = describe_patches(DO, gabor_descriptor, filters)
        duration = time.perf_counter() - start
        print(f"Descriptors: {data.shape} - {duration:.2f} secondes")

        mean = data.mean(axis=0)
        scale = data.std(axis=0)
        scale[scale < 1e-12] = 1.0

        data = (data - mean) / scale

        scores = {}
        for seed in seeds:
            centroids = fit_kmeans(data, k, seed)
            _, cluster_ids = assign_clusters(data, centroids)
            
            composition, purity = evaluate_clustering(DO_labels, cluster_ids, k)
            precision, recall, _ = precision_recall_by_texture(composition)

            scores[seed] = {
                "purity": purity,
                "ari": adjusted_rand_index(composition),
                "precision": precision,
                "recall": recall,
            }
        
        results[name] = scores
    utils.print_descriptor_comparison(results, title="Gabor parameter comparison on DO")

    for name, scores in results.items():
        print(f"\n{name} - scores per texture on different seeds")

        precisions = np.array([score["precision"] for score in scores.values()])
        recalls = np.array([score["recall"] for score in scores.values()])

        for i, texture_name in enumerate(texture_names):
            print(
                f"{texture_name}: "
                f"precision mean={precisions[:, i].mean():.2%} | "
                f"recall mean={recalls[:, i].mean():.2%} | "
                f"recall min={recalls[:, i].min():.2%} | "
                f"recall max={recalls[:, i].max():.2%}"
            )

    return results


def run_optimization_experiments(DO, DO_labels, texture_names, k, seeds):
    """
    Runs the optimization experiments on the original patches.
    """
    # nb de catégories et la taille des patchs
    DO_32, DO_labels_32 = subdivide_patches(DO, DO_labels, (32, 32))
    histogram_experiment = (
        ("64x64", DO, DO_labels, (8, 16, 32, 64)),
        ("32x32", DO_32, DO_labels_32, (8, 16)),
    )

    for size, patches, labels, categoty_values in histogram_experiment:
        configurations = {
            f"Histogram {n} - categories - patches {size}": n
            for n in categoty_values
        }

        results = compare_descriptors(patches, labels, k, descriptor=histogram_descriptor, configurations=configurations, seeds=seeds)
        utils.print_descriptor_comparison(results, title=f"Histogram comparison - patches {size}")

    # comparaison avec les filtres simples
    filter_results = compare_descriptors(DO, DO_labels, k, descriptor=filter_descriptor, configurations={"Simple Filters": SIMPLE_FILTERS}, seeds=seeds)
    utils.print_descriptor_comparison(filter_results, title="Simple filters - patches 64x64")

    # nb de clusters avec histogramme 8 bins
    data_DO_8 = describe_patches(DO, histogram_descriptor, 8)
    k_results = compare_k(data_DO_8, DO_labels, k_values=(2, 3, 4, 5, 6), seeds=seeds)
    utils.print_descriptor_comparison(k_results, title="K comparison - patches 64x64 - histogram with 8 categories",)

    # analyse des erreurs par texture pour les deux bins d'histogrammes retenus
    inspect_histograms(DO, DO_labels, texture_names, k=k, category_values=(8,16), seeds=seeds)

# ------------------------------------ Test sur DT  ------------------------------------ #

def run_test_experiment(DO, DT, DO_labels, DT_labels, texture_names, k, n_categories, seed):
    """
    Leanrs centers and cluster labels on DO, then evaluates on DO and DT.
    """
    data_DO = describe_patches(DO, histogram_descriptor, n_categories)
    data_DT = describe_patches(DT, histogram_descriptor, n_categories)

    centroids = fit_kmeans(data_DO, k, seed)
    _, cluster_ids_DO = assign_clusters(data_DO, centroids)

    # un apprentissage sur DO
    composition_DO, purity_DO = evaluate_clustering(DO_labels, cluster_ids_DO, k)
    cluster_labels = composition_DO.argmax(axis=1)
    display_evaluation("Evaluation on DO", composition_DO, purity_DO, texture_names, cluster_labels=cluster_labels)

    # test sur DT avec les mêmes centres et les mêmes labels de clusters
    _, cluster_ids_DT = assign_clusters(data_DT, centroids)

    composition_DT, purity_DT = evaluate_clustering(DT_labels, cluster_ids_DT, k)
    display_evaluation("Evaluation on DT", composition_DT, purity_DT, texture_names, cluster_labels=cluster_labels)

def run_gabor_test_experiment(DO, DT, DO_labels, DT_labels, texture_names, k=4, seed=0, sigmas=(2, 4, 6), lmbd=0.5):
    """Learns on DO, then evaluates Gabor descriptors on DT."""
    filters = create_gabor_filters(sigmas=sigmas, lmbd=lmbd)

    print("Computing Gabor descriptors on DO and DT..", flush=True)
    data_DO = describe_patches(DO, gabor_descriptor, filters)
    data_DT = describe_patches(DT, gabor_descriptor, filters)

    # on centre uniquement sur DO
    mean = data_DO.mean(axis=0)
    scale = data_DO.std(axis=0)
    scale[scale < 1e-12] = 1.0

    data_DO = (data_DO - mean) / scale
    data_DT = (data_DT - mean) / scale

    centroids = fit_kmeans(data_DO, k, seed)
    _, cluster_ids_DO = assign_clusters(data_DO, centroids)

    composition_DO, purity_DO = evaluate_clustering(DO_labels, cluster_ids_DO, k)
    cluster_labels = composition_DO.argmax(axis=1)

    display_evaluation("Gabor - Evaluation on DO", composition_DO, purity_DO, texture_names, cluster_labels=cluster_labels)

    # évaluation sur DT
    _, cluster_ids_DT = assign_clusters(data_DT, centroids)
    composition_DT, purity_DT = evaluate_clustering(DT_labels, cluster_ids_DT, k)

    display_evaluation("Gabor - Evaluation on DT", composition_DT, purity_DT, texture_names, cluster_labels=cluster_labels)

# ------------------------------------ Test Synthèse sur DT ------------------------------------ #

def run_synthesis_experiment(DT, DT_labels, texture_names, output_dir, output_size=(128,128), initial_patch_size=10, neighborhood_size=5, epsilon=0.05, seed=0):
    """
    Synthesizes one image from a random patch in DT (one patch for each texture).
    Saves each patch source and generated image in output_dir.
    
    Returns the generated image paths and their source texture labels. 
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    selection = random.Random(seed)
    generated_paths = []
    generated_labels = []

    for label, texture_name in enumerate(texture_names):
        # indice de patchs de DT de la texture
        indices = [i for i, value in enumerate(DT_labels) if value == label]
        if not indices: raise ValueError("No DT patch available.")

        index = selection.choice(indices)
        source = DT[index]
        prefix = f"{texture_names[index]}_dt_{index}"

        Image.fromarray(source).save(output_dir / "source_patches" / f"{prefix}_source.png") # on sauvegarde le patch source
        print(
            f"Starting synthesis {label + 1} / {len(texture_names)}: "
            f"{texture_names}, DT[{index}]", flush=True
        )

        random.seed(seed + label)

        start = time.perf_counter()
        generated = effros_leung(source, output_size, initial_patch_size, neighborhood_size, epsilon, output_fileName=None)
        duration = time.perf_counter() - start

        output_path = output_dir / "synthesis" / f"{prefix}_synthesis.png"
        generated.save(output_path)

        generated_paths.append(generated)
        generated_labels.append(label)

        print(f"Saved: {output_path} ({duration:.2f} s / {duration / 60:.2f} min)", flush=True)

    return generated_paths, generated_labels

# ------------------------------------ Test Classification depuis Synthèse sur DT ------------------------------------ #

def run_classification_on_dt_synthesis_experiment(DO, DO_labels, DT_labels, texture_names, synthesis_dir, patch_size=(64,64), k=4, n_categories=16, seed=0):
    """
    Evaluates patches from synthesized textures from DT.
    """
    image_paths = sorted(Path(synthesis_dir).glob("*_synthesis.png"))
    if not image_paths: raise FileNotFoundError(f"no images found in {synthesis_dir}")

    synthesis_patches = []
    synthesis_labels = []

    for image_path in image_paths:
        source_index = int(image_path.stem.split("_dt_")[1].split("_")[0])
        source_label = DT_labels[source_index]

        patches = extract_patches(image_path, patch_size)
        if not patches: raise ValueError("image too small.")

        synthesis_patches.extend(patches)
        synthesis_labels.extend([source_label] * len(patches))

        print(
            f"{texture_names[source_label]} - DT[{source_index}]: "
            f"{len(patches)} synthesis patches"            
        )

    print(
        f"Total: {len(image_paths)} synthesis images, "
        f"{len(synthesis_patches)} patches"
    )

    # on reconstruit le classieur sur le même DO
    data_DO = describe_patches(DO, histogram_descriptor, n_categories)
    centroids = fit_kmeans(data_DO, k, seed)

    _, cluster_ids_DO = assign_clusters(data_DO, centroids)
    composition_DO, _ = evaluate_clustering(DO_labels, cluster_ids_DO, k)
    cluster_labels = composition_DO.argmax(axis=1)

    # on classifie les nouveaux patchs avec les centres fixés
    data_synthesis = describe_patches(synthesis_patches, histogram_descriptor, n_categories)
    _, cluster_ids = assign_clusters(data_synthesis, centroids)
    composition, purity = evaluate_clustering(synthesis_labels, cluster_ids, k)

    display_evaluation("Evaluation on textures from DT synthesis", composition, purity, texture_names, cluster_labels=cluster_labels)

    return composition, purity

# ------------------------------------ Test Bruits et Flous ------------------------------------ #

def run_noise_blurr_experiment(DO, DT, DO_labels, DT_labels, texture_names, k=4, n_categories=16, seed=0, noise_sigma=10, blur_radius=1.0, noise_seed=0):
    """
    Evaluates clean, noisy, blurred and noisy/blurred DT patches.
    """
    data_DO = describe_patches(DO, histogram_descriptor, n_categories)
    centroids = fit_kmeans(data_DO, k, seed)

    _, cluster_ids_DO = assign_clusters(data_DO, centroids)
    composition_DO, _ = evaluate_clustering(DO_labels, cluster_ids_DO, k)
    cluster_labels = composition_DO.argmax(axis=1)

    rng = np.random.default_rng(noise_seed)

    noisy_DT = [ add_gaussian_noise(p, noise_sigma, rng) for p in DT ]
    blurred_DT = [ apply_gaussian_blurr(p, blur_radius) for p in DT ]
    noisy_blurred_DT = [ apply_gaussian_blurr(p, blur_radius) for p in noisy_DT ]

    example_index = 0
    texture_name = texture_names[DT_labels[example_index]]

    example_dir = (
        Path(__file__).resolve().parent.parent 
        / "results" / "texture_classification" / "noise_blurr"
        / f"{texture_name}_dt_{example_index}"
        / f"sigma_{noise_sigma}_blur_{blur_radius}_seed_{noise_seed}"
    )
    utils.save_patch_variants(
        {
            "original": DT[example_index],
            "noise": noisy_DT[example_index],
            "blur": blurred_DT[example_index],
            "noise_blur": noisy_blurred_DT[example_index],
        },
        example_dir
    )

    experiments = [
        ("Original DT", DT),
        (f"Noise - sigma={noise_sigma}", noisy_DT),
        (f"Blur - radius={blur_radius}", blurred_DT),
        (
            f"Noise then blur - sigma={noise_sigma}, radius={blur_radius}",
            noisy_blurred_DT
        ),
    ]

    results = {}

    for title, patches in experiments:
        data = describe_patches(patches, histogram_descriptor, n_categories)
        _, cluster_ids = assign_clusters(data, centroids)
        composition, purity = evaluate_clustering(DT_labels, cluster_ids, k)

        display_evaluation(title, composition, purity, texture_names, cluster_labels=cluster_labels)

        results[title] = {
            "purity": purity,
            "ari": adjusted_rand_index(composition),
        }

    return results

def main():
    #experiment = "DO"
    experiment = "DT"
    #experiment = "GABOR"
    #experiment = "GABOR_OPT"
    #experiment = "GABOR_DT"
    #experiment = "SYNTHESIS"
    #experiment = "SYNTHESIS_TEST"
    #experiment = "NOiSE_BLURR"

    # config de l'expérience
    patch_size = (64, 64)
    n_categories = 16
    k = 4
    split_seed = 0
    kmeans_seed = 0

    project_dir = Path(__file__).resolve().parent.parent
    images_dir = project_dir / "data" / "images_classif" / "dataset1"

    # préparation du dataset
    random.seed(split_seed)
    DO, DT, DO_labels, DT_labels = prepare_dataset(images_dir, patch_size)
    texture_names = [path.stem for path in sorted(images_dir.glob("*.gif"))]

    # lancement de l'expérience
    if experiment == "DO":
        run_optimization_experiments(DO, DO_labels, texture_names, k, seeds=(0, 1, 2, 3, 4))
    elif experiment == "DT":
        run_test_experiment(DO, DT, DO_labels, DT_labels, texture_names, k, n_categories, kmeans_seed)
    elif experiment == "SYNTHESIS":
        output_dir = project_dir / "results" / "texture_classification" / "synthesis_dt"
        run_synthesis_experiment(DT, DT_labels, texture_names, output_dir, output_size=(128,128), initial_patch_size=10, neighborhood_size=5, epsilon=0.05, seed=0)
    elif experiment == "SYNTHESIS_TEST":
        synthesis_dir = (project_dir / "results" / "texture_classification" / "synthesis_dt" / "synthesis")
        run_classification_on_dt_synthesis_experiment(DO, DO_labels, DT_labels, texture_names, synthesis_dir, patch_size=patch_size, k=k, n_categories=n_categories, seed=kmeans_seed)
    elif experiment == "NOiSE_BLURR":
        run_noise_blurr_experiment(DO, DT, DO_labels, DT_labels, texture_names, k=k, n_categories=n_categories, seed=kmeans_seed, noise_sigma=10, blur_radius=1.0, noise_seed=0)
    elif experiment == "GABOR":
        run_gabor_experiment(DO, DO_labels, texture_names, k=k, n_categories=n_categories, seeds=(0, 1, 2, 3, 4))
    elif experiment == "GABOR_OPT":
        run_gabor_optimizations(DO, DO_labels, texture_names, k=k, seeds=(0, 1, 2, 3, 4))
    elif experiment == "GABOR_DT":
        run_gabor_test_experiment(DO, DT, DO_labels, DT_labels, texture_names, k=k, seed=kmeans_seed, sigmas=(2, 4, 6), lmbd=0.5)
    else:
        raise ValueError("experiment must be DO or DT.")

if __name__ == "__main__":
    main()
    #utils.print_clustering_evaluation(composition, purity, texture_names)
    #utils.plot_clustering_pca(data_DO, centroids, cluster_ids_DO)

