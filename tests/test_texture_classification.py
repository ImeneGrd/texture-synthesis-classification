import random
import numpy as np
from pathlib import Path

from src import TextureClassification as tc
from src import utils

def test_extract_patches():
    project_dir = Path(__file__).resolve().parent.parent
    image_path = project_dir / "data" / "images_classif" / "dataset1" / "D1.gif"

    patches = tc.extract_patches( image_path, (64, 64) )

    print("\nTest extract_patches")
    print("-"*20)
    print(f"Number of patches: {len(patches)}")

    if patches:
        print(f"Patch shape: {patches[0].shape}")
        print(f"Some values of Patch 1:\n{patches[0][:5, :5]}")

        utils.plot_patches(patches[:6], columns=3)

    print("\ntest extract patches passed.")

def test_subdivide_patches():
    print("\nTest subdivide patches")
    print("-"*22)
    patch = np.arange(16).reshape(4, 4)

    subpatches, labels = tc.subdivide_patches([patch], [7], (2, 2))

    expected = [
        [[0, 1], [4, 5]],
        [[2, 3], [6, 7]],
        [[8, 9], [12, 13]],
        [[10, 11], [14, 15]],
    ]

    assert len(subpatches) == 4
    assert labels == [7, 7, 7, 7]

    for actual, wanted in zip(subpatches, expected):
        assert np.array_equal(actual, wanted)

    print("\ntest subdivide patches passed.")

def test_split_patches():
    project_dir = Path(__file__).resolve().parent.parent
    image_path = project_dir / "data" / "images_classif" / "dataset1" / "D1.gif"

    patches = tc.extract_patches( image_path, (64, 64) )
    DO, DT = tc.split_patches(patches)

    print("\nTest split_patches")
    print("-"*20)
    print(f"Initial dataset: {len(patches)} patches.")
    print(f"DO: {len(DO)} patches | DT: {len(DT)} patches")

    assert( len(DO) == len(patches) // 2 )
    assert( len(DT) == len(patches) // 2 )
    assert( len(DO) + len(DT) == len(patches) )

    for name, subset in [ ("DO", DO), ("DT", DT) ]:
        if subset:
            print(f"\n{name} - first patch preview:")
            print(subset[0][:5, :5])

            utils.plot_patches(subset[:6], columns=3)

    print("\ntest split patches passed.")

def test_histogram_descriptor():
    print("\nTest histogram_descriptor")
    print("-"*25)

    patch = np.array([[0, 15], [16, 255]], dtype=np.uint8)
    descriptor = tc.histogram_descriptor(patch, 16)

    expected = np.zeros(16)
    expected[0] = 0.5
    expected[1] = 0.25
    expected[15] = 0.25

    print(f"Descriptor: {descriptor}")
    print(f"Sum: {descriptor.sum()}")

    assert( descriptor.shape == (16,) )
    assert( np.allclose(descriptor, expected))

    print("\ntest histogram descriptor passed.")

def test_filter_descriptor():
    print("\nTest filter_descriptor")
    print("-"*25)

    # patch constant : aucune variation
    constant_patch = np.full( (3,3), 100, dtype=np.uint8 )
    descriptor = tc.filter_descriptor(constant_patch, tc.SIMPLE_FILTERS)

    print(f"Constant patch:\n{constant_patch}")
    print(f"Constant patch descriptor: {descriptor}\n")

    assert( descriptor.shape == (4,) )
    assert( np.allclose(descriptor, [0, 0, 0, 0]) )

    # patch variant : lignes égales mais pas les colonnes
    patch = np.array([
        [10, 10, 50],
        [10, 10, 50],
        [10, 10, 50]
    ], dtype=np.uint8)

    descriptor = tc.filter_descriptor(patch, tc.SIMPLE_FILTERS)
    expected = [20, 0, 20, 20]

    print(f"Patch:\n{patch}")
    print(f"Patch descriptor: {descriptor}\n")

    assert( descriptor.shape == (4, ) )
    assert( np.allclose(descriptor, expected) )

    print("\ntest filter descriptor passed.")

def test_prepare_data():
    project_dir = Path(__file__).resolve().parent.parent
    images_dir = project_dir / "data" / "images_classif" / "dataset1"

    DO, DT, DO_labels, DT_labels = tc.prepare_dataset( images_dir, (64, 64) )

    print("\nTest prepare_dataset")
    print("-"*20)
    
    assert( len(DO) == len(DO_labels) )
    assert( len(DT) == len(DT_labels) )
    assert all(patch.shape == (64, 64) for patch in DO + DT)

    print(f"DO : {len(DO)} patchs, {len(DO_labels)} labels")
    print(f"DT : {len(DT)} patchs, {len(DT_labels)} labels\n")

    source_labels = sorted(set(DO_labels + DT_labels))

    for label in source_labels:
        print(
            f"Texture {label} : "
            f"{DO_labels.count(label)} patchs dans DO, "
            f"{DT_labels.count(label)} patchs dans DT"
        )

    for name, patches, labels in [ ("DO", DO, DO_labels), ("DT", DT, DT_labels) ]:
        selected_indices = []
        for label in source_labels:
            candidates = [
                i for i, source in enumerate(labels)
                if source == label
            ]
            n_samples = min(2, len(candidates))
            selected_indices.extend(random.sample(candidates, n_samples))

        print(f"\n{name} - labels in display order")
        print(f"\n{[labels[i] for i in selected_indices]}")

        utils.plot_patches([patches[i] for i in selected_indices])

    print("\ntest prepare dataset passed.")

def test_describe_patches():
    print("\nTest describe_patches")
    print("-"*22)

    project_dir = Path(__file__).resolve().parent.parent
    images_dir = project_dir / "data" / "images_classif" / "dataset1"

    DO, _, _, _ = tc.prepare_dataset( images_dir, (64, 64) )
    assert DO, "DO Dataset is empty."

    # histogrammes
    data_hist = tc.describe_patches(DO, tc.histogram_descriptor, 16)

    assert( data_hist.shape == (len(DO), 16) )
    assert( np.allclose(data_hist.sum(axis=1), 1.0) )

    print(f"Histogram matrix shape: {data_hist.shape}")
    print(f"\nFirst histogram descriptor:\n{data_hist[0]}")

    # filtres
    data_filters = tc.describe_patches(DO, tc.filter_descriptor, tc.SIMPLE_FILTERS)

    assert( data_filters.shape == (len(DO), len(tc.SIMPLE_FILTERS)) )
    assert( np.all(data_filters >= 0) )

    print(f"\nFilters matrix shape: {data_filters.shape}")
    print(f"\nFirst filter descriptor:\n{data_filters[0]}")

    print("\ntest describe patches passed.")

def test_adjusted_rand_index():
    print("\nTest adjusted_rand_index")
    print("-"*25)
    # colonnes: textures A et B
    # lignes: clusters {A1, A2} - {B1} - {B2}
    composition = np.array([
        [2, 0],
        [0, 1],
        [0, 1]
    ])

    ari = tc.adjusted_rand_index(composition)
    print(f"ARI: {ari:.6f}")
    assert np.isclose(ari, 4 / 7)

    print("\ntest adjusted rand index passed.")

def test_precision_recall_by_texture():
    print("\nTest precision_recall_by_texture")
    print("-"*32)
    composition = np.array([
        [4, 0],
        [2, 1],
        [0, 4],
    ])

    precision, recall, confusion_matrix = (tc.precision_recall_by_texture(composition))

    expected_confusion = np.array([
        [6, 0],
        [1, 4],
    ])

    assert np.array_equal(confusion_matrix, expected_confusion)
    assert np.allclose(precision, [6 / 7, 1.0])
    assert np.allclose(recall, [1.0, 4 / 5])

    print("\nTest precision_recall_by_texture")
    print("Confusion matrix — rows: true, columns: predicted")
    print(confusion_matrix)
    print("Precision:", precision)
    print("Recall:", recall)
    print("test precision recall passed.")

if __name__ == "__main__":
    test_extract_patches()
    #test_subdivide_patches()
    test_split_patches()
    test_histogram_descriptor()
    test_filter_descriptor()
    test_prepare_data()
    test_describe_patches()
    test_adjusted_rand_index()
    test_precision_recall_by_texture()
