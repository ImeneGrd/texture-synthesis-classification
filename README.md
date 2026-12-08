# Texture Synthesis and Classification

Academic project carried out during my second year of Master's in Computer Science (Imaging and 3D Technologies) at Claude Bernard Lyon 1 University.

## Implemented methods

- Efros-Leung texture synthesis for RGB and grayscale images
- Multidimensional K-Means clustering implmented from scratch
- Texture descriptors: normalized grayscale histograms, directional difference filters and Gabor filters
- Clustering evaluation: purity, Adjusted Rand Index (ARI), precision, recall and confusion matrices

## Texture Synthesis

The Efros-Leung algorithm progressively synthesizes an image from an initial patch extracted from a source texture.

The experiments study the influence of the neighborhood size, the initial patch size and the tolerance parameter epsilon.

### Influence of the neighborhood size

Output size: 100x100, initial patch size: 10x10, epsilon = 0.05.

| Source | 5x5 | 9x9 | 11x11 | 15x15 |
|---|---|---|---|---|
| ![Source](data/textures_data/text3.png) | ![5x5](results/textures/text3/text3_100x100_10_5_005_optim.png) | ![9x9](results/textures/text3/text3_100x100_10_9_005_optim.png) | ![11x11](results/textures/text3/text3_100x100_10_11_005_optim.png) | ![15x15](results/textures/text3/text3_100x100_10_15_005_optim.png) |


### Influence of epsilon

Output size: 100x100, initial patch size: 10x10, neighborhood size: 15x15.

| Source | Epsilon = 0.05 | Epsilon = 0.2 | Epsilon = 0.5 |
|---|---|---|---|
| ![Source](data/textures_data/text6.png) | ![0.05](results/textures/text6/text6_100x100_10_15_005_optim.png) | ![0.2](results/textures/text6/text6_100x100_10_15_02_optim.png) | ![0.5](results/textures/text6/text6_100x100_10_15_05_optim.png) |


### Execution time optimization

The initial implmentation used Python loops to compare neighborhoods. The optimized version uses NumPy vectorization and `sliding_window_view`.

Comparison on text3.png, with a 100x100 output, a 10x10 initial patch, a 5x5 neighborhood and epsilon = 0.05:

| Version | Execution time (s) |
|---|---:|
| Initial implementation | 1741.63 |
| Optimized implementation | 90.75 |

The optimized version is approximatively 19.2 times faster.

More synthesis results can be found in [results/textures](results/textures/)

## Texture classification

K-Means is implmented for data of arbitrary dimension using farthest-first centroid initialization.

The experiments compare :

- Texture descriptors
- Histogram bin counts
- Patch sizes
- Number of clusters
- Initialization seeds

### Protocol

Four textures (D1, D10, D108 and D5) are divided into non overlapping 64x64 patches.

- DO: 200 patches used for fitting and configuration selection.
- DT: 200 patches used for evaluation.

**Selected configuration:** 16-bin normalized histograms and k=4 clusters.

### Results

| Evaluation | Number of patches | Purity | ARI |
|---|---:|---:|---:|
| DO | 200 | 76.00% | 0.5231 |
| DT | 200 | 78.00% | 0.5490 |
| Synthesized textures | 16 | 75.00% | 0.6667 |
| DT with noise | 200 | 78.00% | 0.5463 |
| DT with blur | 200 | 74.50% | 0.4626 |
| DT with noise and blur | 200 | 75.00% | 0.4645 |

156 out of 200 test patches were correctly classified.

### Cluster visualization

PCA projection of the texture descriptors and cluster centers. PCA is used only for visualization.

![PCA visualization](results/texture_classification/histogram_16bins_seed0_DO.png)

### Robustness for noise and blur

![Noise and blur](results/texture_classification/noise_blurr/comparison.png)

The evaluation is limited to four source textures, a single DO/DT split and a fixed set of noise and blur parameters.

More detailed results and discussions in French:

- [Classification experiments](results/texture_classification/patches_64x64.md)
- [Additional experiments](results/texture_classification/experiments.md)
- [Execution times](results/execution_times.txt)

## Project structure

- `src/EfrosLeung.py`: texture synthesis.
- `src/KMeans.py`: K-means implementation.
- `src/TextureClassification.py`: patch extraction, texture descriptors and evaluation metrics.
- `src/utils.py`: visualization and image saving functions.
- `experiments/perf.py`: classification experiments.
- `tests/`: tests for texture classification.
- `data/`: input images and datasets provided for the course.
- `results/`: experimental results and analysis.

## Installation

Python 3.12.3 was used for this project.

From the root directory:

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
```

## Usage

Texture synthesis:

```bash
python -m src.EfrosLeung
```

K-means:

```bash
python -m src.KMeans
```

Texture classification experiments:

```bash
python -m experiments.perf
```

Experiment parameters can be configured directly in the corresponding Python files.

## Tests

```bash
python -m tests.test_texture_classification
```

