import matplotlib.pyplot as plt
from pathlib import Path
from PIL import Image
import numpy as np

def scatter_plot(fileName, dimension):
    """
    Scatter plot given a file of points coordinates.

    - fileName: the data to load.
    - dimension: the scatter points dimension ('2d' for 2D points, '3d' for 3D points).

    - returns sed: squared euclidian distance
    """
    match dimension:
        case '2d':
            data = np.loadtxt(fileName)
            print(f"\n2D Data Dimensions : {data.shape}")
            print("\n2D Data preview - 5 first points :")
            print(data[:5])

            plt.figure(figsize=(7,7))
            plt.scatter(data[:,0], data[:,1], s=3)
         
            plt.title("2D scatter plot")
            plt.xlabel("X Coordinate")
            plt.ylabel("Y Coordinate")
            plt.axis("equal")
            plt.show()
        case '3d':
            data = np.loadtxt(fileName)
            print(f"\n3D Data Dimensions : {data.shape}")
            print("\n3D Data preview - 5 first points :")
            print(data[:5])

            fig = plt.figure(figsize=(7,7))
            ax = fig.add_subplot(projection='3d')
            data_plot = data[::5]
            ax.scatter(data_plot[:,0], data_plot[:,1], data_plot[:,2], s=3)

            plt.title("3D scatter plot")
            ax.set_xlabel('X Coordinate')
            ax.set_ylabel('Y Coordinate')
            ax.set_zlabel('Z Coordinate')
            plt.show()

def plot_patches(patches, columns=10):
    if not patches:
        print("No patch to plot.")
        return

    rows = (len(patches) + columns - 1) // columns

    plt.figure(figsize=(columns * 1.2, rows * 1.2))

    for i in range(len(patches)):
        plt.subplot(rows, columns, i + 1)
        plt.imshow(patches[i], cmap="gray", vmin=0, vmax=255)
        plt.title(f"Patch {i}", fontsize=7)
        plt.axis("off")

    plt.tight_layout()
    plt.show()

def pca_projection(data, centroids):
    """
    Projects data and centroids on the first two PCA axes.

    params:
        - data: the data to project.
        - centroids: the centroids from KMeans algorithm to project.
    
    returns:
        - data_2d: the projected data. shape: (number of points, 2).
        - centroids_2d: projected centers. shape: (number of centers, 2).
    """

    data = np.array(data, dtype=float)
    centroids = np.array(centroids, dtype=float)

    # on calcule la moyenne puis on centre
    mean = data.mean(axis=0)
    centered_data = data - mean

    covariance = ( centered_data.T @ centered_data ) / ( len(data) - 1 )

    # vecteurs propres de la matrice de covariance (dans l'ordre croissant)
    _, eigenvectors = np.linalg.eigh(covariance)
    axes = eigenvectors[:, [-1, -2]]

    data_2d = centered_data @ axes
    centroids_2d = (centroids - mean) @ axes

    return data_2d, centroids_2d

def plot_clustering_pca(data, centroids, cluster_ids):
    """
    Display points and final centers using 2D PCA projection.
    """
    data_2d, centroids_2d = pca_projection(data, centroids)
    cluster_ids = np.array(cluster_ids)

    fig, ax = plt.subplots(figsize=(8,6))

    for cluster in range( len(centroids) ):
        mask = cluster_ids == cluster
        ax.scatter( data_2d[mask, 0], data_2d[mask, 1], s=25, alpha=0.7, label=f"Cluster {cluster}" )
    
    ax.scatter( centroids_2d[:, 0], centroids_2d[:, 1], marker="X", s=180, color="black", label="Final Centers" )

    ax.set_xlabel("PCA Axis 1")
    ax.set_ylabel("PCA Axis 2")
    ax.set_title("PCA Clustering Projection")
    ax.set_aspect("equal", adjustable="box")
    ax.legend()

    fig.tight_layout()
    plt.show()

def plot_gabor_filters_and_responses(patches, texture_names, filters, output_dir, sigmas=(2,4,8), angles=(0,45,90,135)):
    """
    Displays the gabor filters and its absolute responses on one patch per texture and saves the figures.
    """
    rows, cols = len(sigmas), len(angles)
    if len(filters) != rows * cols: raise ValueError("Filter does not match sigmas and angles.")
    if len(patches) != len(texture_names) or len(patches) == 0: raise ValueError("Provide one patch per texture name.")

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    titles = [
        f"sigma={sigma}, theta={angle}"
        for sigma in sigmas
        for angle in angles
    ]

    # affichage des filtres
    limit = max(float(np.abs(kernel).max()) for kernel in filters)
    max_size = max(kernel.shape[0] for kernel in filters)
    fig, axes = plt.subplots(rows, cols, figsize=(10, 7), squeeze=False, layout="constrained")

    for ax, kernel, title in zip(axes.flat, filters, titles):
        # on ajoute des 0 pour l'affichage
        padding = (max_size - kernel.shape[0]) // 2
        displayed_kernel = np.pad(kernel, padding)

        im = ax.imshow(displayed_kernel, cmap="RdBu_r", vmin=-limit, vmax=limit, interpolation="nearest")
        ax.set_title(f"{title} — {kernel.shape[0]}x{kernel.shape[1]}", fontsize=9)
        ax.axis("off")

    fig.suptitle("Gabor filter bank")
    fig.colorbar(im, ax=list(axes.flat), label="Filter coefficient", shrink=0.8)
    fig.savefig(output_dir / "gabor_filters.png", dpi=150)
    plt.show(block=True)
    plt.close()

    all_responses = []

    for patch in patches:
        patch_float = np.asarray(patch, dtype=float) / 255.0
        responses = []

        for kernel in filters:
            windows = np.lib.stride_tricks.sliding_window_view(patch_float, kernel.shape)
            response = np.einsum(
                "ijuv,uv->ij",
                windows,
                kernel[::-1, ::-1]
            )
            responses.append(np.abs(response))

        all_responses.append(responses)

    maxima = [
        max(1e-12, max(float(responses[i].max())
        for responses in all_responses))
        for i in range(len(filters))
    ]

    for patch, name, responses in zip(patches, texture_names, all_responses):
        fig = plt.figure(figsize=(13, 8), layout="constrained")
        grid = fig.add_gridspec(rows, cols + 1)

        ax = fig.add_subplot(grid[:, 0])
        ax.imshow(patch, cmap="gray", vmin=0, vmax=255, interpolation="nearest")
        ax.set_title(f"{name}\nOriginal patch")
        ax.axis("off")

        for i, response in enumerate(responses):
            ax = fig.add_subplot(grid[i // cols, 1 + i % cols])

            ax.imshow(response, cmap="gray", vmin=0, vmax=maxima[i], interpolation="nearest")
            ax.set_title(
                f"{titles[i]} — {response.shape[0]}x{response.shape[1]}\n"
                f"mean={response.mean():.3f}, std={response.std():.3f}",
                fontsize=8
            )
            ax.axis("off")

        fig.suptitle(f"{name} — absolute Gabor responses before standardization")
        fig.savefig(output_dir / f"gabor_responses_{name}.png", dpi=150)
        plt.show(block=True)
        plt.close()

    print(f"Gabor figures saved in: {output_dir}")

def print_clustering_evaluation(composition, purity, texture_names):
    """
    Display cluster composition and overall purity.
    """
    print("\nClusters Composition")

    for cluster, count in enumerate(composition):
        details = [
            f"{name}: {count}"
            for name, count in zip(texture_names, count)
        ]
        print(f"Cluster {cluster} - " + " | ".join(details))

    print(f"Purity: {purity:.2%}")

def print_descriptor_comparison(results, title="Descriptor Comparison"):
    """
    Displays purities and ARI values for each seed, and then the mean, min and max values.
    """
    print(f"\n{title}")

    for name, scores_by_seed in results.items():
        print(f"\n{name}")

        purities = []
        ari_values = []

        for seed, scores in scores_by_seed.items():
            purities.append(scores["purity"])
            ari_values.append(scores["ari"])
            print(
                f"seed: {seed} "
                f"purity: {scores["purity"]:.2%} "
                f"ari: {scores["ari"]:.4f}"
            )

        print(
            f"Purity - Mean: {np.mean(purities):.2%} | "
            f"Min: {min(purities):.2%} | "
            f"Max: {max(purities):.2%}"
        )

        print(
            f"ARI - Mean: {np.mean(ari_values):.4f} | "
            f"Min: {min(ari_values):.4f} | "
            f"Max: {max(ari_values):.4f}"
        )

def print_classification_evaluation(precision, recall, confusion_matrix, texture_names):
    """
    Displays the confusion matrix and precision/recall for each texture.
    Rows represent true textures, and columns predicted textures.
    """
    print("\nConfusion matrix - rows: true, columns: predicted")
    print(f"{'True / Pred':>12}" + "".join(
        f"{name:>10}" for name in texture_names
    ))

    for name, row in zip(texture_names, confusion_matrix):
        print(f"{name:>12}" + "".join(
            f"{count:>10}" for count in row
        ))

    print("\nScore per texture")
    for name, p, r in zip(texture_names, precision, recall):
        print(f"{name}: precision = {p:.2%} | recall = {r:.2%}")

def save_patch_variants(variants, output_dir):
    """
    Saves patch variants separately and in a comparison figure.

    variants maps each variant name to its grayscale patch.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(
        1, len(variants),
        figsize=(3 * len(variants), 3),
        squeeze=False
    )

    for ax, (name, patch) in zip(axes[0], variants.items()):
        Image.fromarray(patch).save(output_dir / f"{name}.png")

        ax.imshow(
            patch, cmap="gray",
            vmin=0, vmax=255,
            interpolation="nearest"
        )
        ax.set_title(name.replace("_", " "))
        ax.axis("off")

    fig.tight_layout()
    fig.savefig(output_dir / "comparison.png", dpi=150)
    plt.close(fig)

    print(f"Patch previews saved in: {output_dir}")
