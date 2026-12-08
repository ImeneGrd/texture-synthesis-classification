# Projet de Méthodes Statistiques pour l'image : Synthèse et classification de textures

Ce projet implémente deux algorithmes :

- Un algorithme de synthèse de textures : *Efros & Leung 1999*. Il s'exécute sur les images RGB et en niveaux de gris.
- Un algorithme de classification : *K-Means*. Fonctionne pour des données en dimension quelconque, appliqué à la classification de patchs et patchs issus de données synthétisées à partir de l'algorithme cité ci-dessus.

Les expériences étudient les paramètres de la synthèse, le choix des descripteurs et des paramètres de la classification, puis évaluent le classificateur sur des patchs réservés aux tests, des textures synthétisées et des patchs auxquels on ajoute du bruit et du flou.

## 1. Installation

Python 3.12.3 a été utilisé pour l'implémentation du projet. Il utilise `NumPy`, `Pillow` et `Matplotlib`.

Depuis la racine du projet sous WSL (Linux) :

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
```

Les commandes qui seront présentées ci-dessous seront aussi à exécuter depuis la racine du projet.

## 2. Organisation du Projet

| Emplacement | Contenu |
|---|---|
| `src/EfrosLeung.py` | Synthèse de textures |
| `src/KMeans.py` | Algorithme K-Means : initialisation, affectation et mise à jour des centres |
| `src/TextureClassification.py` | Préparation des patchs, description, mesures et perturbations |
| `src/utils.py` | Visualisations, sauvegarde et affichage des comparaisons |
| `experiments/perf.py` | Exécution des expériences de classification |
| `tests/test_texture_classification.py` | Tests de préparation des données, descripteurs et mesures |
| `data/textures_data` | Textures sources RGB pour la synthèse |
| `data/classif_data` | Données gaussiennes en 2d et 3d pour les premiers tests de KMeans |
| `data/images_classif` | Quelques datasets de textures pour la classification |
| `results/textures` | Synthèse enregistrées lors de plusieurs essais de paramètres sur la texture (**format: textX_outputSize_patchSize_neighborhoodSize_epsilon.png**)|
| `results/texture_classification` | Figures, résultats, et analyse de la classification |

## 3. Synthèse de Textures

### Principe

L’image est construite progressivement à partir d’un petit patch prélevé aléatoirement dans la texture source et placé au centre de l’image à synthétiser

A chaque étape :

1. Sélectionner un pixel non rempli ayant le plus grand nombre de voisins déjà connus.
2. Comparer ce voisinage connu avec d'autres patchs de la texture source.
3. Calculer les distances SSD (somme de différences au carré), normalisée par le nombre de pixels connus.
4. Retenir les candidats dont la distance est inférieure ou égale à $(1 + \varepsilon) \cdot \text{distance\_min}$ (Construction de l'ensemble $ \Omega $')
5. Choisir un candidat aléatoirement et copier la valeur de son pixel central.

La texture source peut être un chemin vers une image, ou directement un tableau NumPy. Cela permet de charger une image depuis un emplacement, et synthétiser des textures directement depuis l'ensemble DT. Les formats pris en charge `(hauteur, largeur)` pour les textures en niveaux de gris, et `(hauteur, largeur, 3)` pour les textures RGB.

### Paramètres

| Paramètre | Rôle |
| --- | --- |
| `output_size` | Dimensions de l'image résultant de la synthèse : `(hauteur, largeur)` |
| `patch_size` | Dimension du patch initial placé au centre de l'image à synthétiser |
| `neighborhood_size` | Taille de la fenêtre utilisée pour comparer les voisinages |
| `epsilon` | Tolérance autour de la meilleure distance |

Le voisinage doit avoir une taille impaire, supérieure ou égale à 3 et pouvant être entièrement inclu dans la texture source.

Un voisinage plus grand prend en compte davantage de contexte, il peut améliorer la continuité de certains motifs, mais augmente le travail de comparaison par candidat et donc les temps de calculs.

Un epsilon plus grand autorise davantage de candidats. Un epsilon plus petit rend le choix plus strict. Le choix de epsilon est donc important selon le résultat recherché.

### Exécution

```bash
python -m src.EfrosLeung
```

Les paramètres sont configurés dans le bloc principal de `src/EfrosLeung.py` : `image_path`, `output_size`, `patch_size`, `neighborhood_size`, `epsilon` et `output_fileName`.

L’image est enregistrée dans `results/`, au chemin `output_fileName`. Le temps d’exécution est enregistré dans [execution_times.txt](results/execution_times.txt).

### Influence du voisinage et du epsilon

Exemple de plusieurs voisinages avec `text3.png`, une sortie de 100×100 pixels, un patch initial de 10×10 et `epsilon = 0.05` :

| Texture source | Voisinage 5x5 | Voisinage 9x9 | Voisinage 11x11 | Voisinage 15x15 |
|---|---|---|---|---|
| ![Source text3](data/textures_data/text3.png) | ![Synthèse avec voisinage 5](results/textures/text3/text3_100x100_10_5_005_optim.png) | ![Synthèse avec voisinage 9](results/textures/text3/text3_100x100_10_9_005_optim.png) | ![Synthèse avec voisinage 11](results/textures/text3/text3_100x100_10_11_005_optim.png) | ![Synthèse avec voisinage 15](results/textures/text3/text3_100x100_10_15_005_optim.png) |

Sur ces exemples, le voisinage 15×15 conserve mieux la structure régulière de la texture. Les tirages aléatoires diffèrent entre les deux synthèses.

Exemple de plusieurs valeurs de `epsilon` avec `text6.png`, une sortie de 100x100, un patch initial de 10x10 et un voisinage de 15x15 :

| Texture source | epsilon = 0.05 | epsilon = 0.2 | epsilon = 0.5 |
|---|---|---|---|
| ![Source text6](data/textures_data/text6.png) | ![Synthèse avec epsilon = 0.05](results/textures/text6/text6_100x100_10_15_005_optim.png) | ![Synthèse avec epsilon = 0.2](results/textures/text6/text6_100x100_10_15_02_optim.png) | ![Synthèse avec epsilon = 0.05](results/textures/text6/text6_100x100_10_15_05_optim.png) |

Sur ces exemples, la valeur qu'on donne à epsilon influence sur l'erreur autorisée. On remarque qu'on autorise un peu plus de liberté et qu'on perd donc du contexte.

D'autres essais de tailles de voisinage, d'images produites et de valeurs epsilon sont enregistrés dans [results/textures](results/textures/).

### Optimisation du temps de calcul

La première version de l'algorithme implémentée comparait les voisinages avec des boucles Python. La version optimisée prépare les patchs sources avec `sliding_window_view`, puis calcule les distances aux patchs par des opérations vectorisées NumPy.

Pour un essai sur `text3.png`, avec une sortie 100x100, un patch initial de 10x10, un voisinage de 5x5 et un `epsilon = 0.05`, on obtient les résultats suivants :

| Version | Temps d'exécution |
|---|---:|
| Avant optimisation | 1 741,63 secondes - 29,03 minutes |
| Après optimisation | 90,75 secondes - 1,51 minutes |

## 4. Classification des textures

### K-Means

L'algorithme prend un tableau de données sous la forme `(nombre de points, dimension)`

On choisit aléatoirement le premier centre à l'initialisation. Chacun des `k-1` centre est le point dont la distance au centre existant le plus proche est maximale.

On répète ensuite les étapes suivantes :

1. Affecter chaque point au centre le plus proche.
2. Recalculer chaque centre comme étant la moyenne de ses points.
3. Vérifier le déplacement max au carré des centres.

L’algorithme s’arrête lorsque ce déplacement atteint la tolérance ou lorsque le maximum d’itérations est atteint.

Les exemples de gaussiennes 2d et 3d peuvent être executés avec :
```bash
python -m src.KMeans
```

### Préparation de DO et DT

Les résultats présentés ici portent sur quatre textures : **D1, D10, D108 et D5**, dans `data/images_classif/dataset1/`.

Chaque image fournit 100 patchs non recouvrants de 64×64.

La séparation est effectuée par texture :

- DO : 50 patchs par texture, soit 200 patchs
- DT : 50 patchs par texture, soit 200 patchs

Les choix de configurations sont effectués sur DO. Les centres et les associations cluster/texture sur DO sont ensuite conservés pour l'évaluation sur DT.

### Descripteurs étudiés

Deux descripteurs de patchs ont été implémentés :

- **Histogrammes normalisés de niveaux de gris** : répétition des intensités dans plusieurs catégories.
- **Filtres simples** : moyenne des valeurs absolues des réponses de quatre filtres de différences, dans la direction horizontale, verticale, et les deux diagonales.
- **Filtres de Gabor** : Quelques filtres de gabor avec quelques tests sur les différents paramètres. L'étude n'a pas été très poussée par manque de temps.

Les expériences sur DO comparent :

- les deux descripteurs.
- 8, 16, 32, 64 catégories d'histogrammes.
- des patchs de 64x64 et de 32x32.
- des nombres de clusters de 2 à 6 (même si logiquement pour quatre textures le nombre optimal est `k = 4`).
- cinq graines d'initialisation (de 0 à 4).

### Mesures d'évaluation

- **Pureté** : proportion de points appartenant à la texture majoritaire de leur cluster.
- **ARI** : accord entre les regroupement et les textures d'origine, corrigé de l'accord attendu par hasard.
- **Précision et rappel par texture** : analyse des prédictions après affectation de chaque cluster à une texture (la majoritaire).
- **Matrice de confusion** : détails des confusions entre textures.

Les associations texture/cluster obtenues dans DO sont les mêmes conservées pour l'évaluation sur DT.

La pureté et l'ARI évaluent les regroupements, ils ne remplaent pas l'analyse des labels prédits.

### Configuration retenue

| Paramètre | Valeur |
|---|---|
| Taille des patchs | 64×64 |
| Descripteur | Histogramme normalisé |
| Nombre de catégories | 16 |
| Nombre de clusters | 4 |
| Graine | 0 |
| Maximum d’itérations | 100 |
| Tolérance sur le déplacement au carré | 1e-10 |

Sur DO, les histogrammes à 16 catégories obtiennent une pureté moyenne de 75,40 % et un ARI moyen de 0,5180 sur les cinq graines, contre 50,20 % et 0,1728 pour les filtres simples.

Aucun réglage ou test spécifique n'a été effectué pour la tolérance et le nombre maximum d'itérations.

### Résultats principaux

| Evaluation | Nombre de patchs | Pureté | ARI |
|---|---:|---:|---:|
| DO | 200 | 76,00 % | 0,5231 |
| DT | 200 | 78,00 % | 0,5490 |
| Textures synthétisées à partir de DT | 16 | 75,00 % | 0,6667 |
| DT bruité - sigma = 10 | 200 | 78,00 % | 0,5463 |
| DT flouté - rayon = 1,0 | 200 | 74,50 % | 0,4626 |
| DT bruité puis flouté | 200 | 75,00 % | 0,4645 |

Sur DT, 156 patchs sur 200 reçoivent le bon label. Les principales erreurs ont porté sur D1 confondue avec D5, ou confusion entre D10 et D108, qui pourrait s'expliquer avec le fait que l'histogramme normalisé n'est pas un descripteur très robuste.

Pour l'évaluation après synthèse de textures, un patch de DT par texture sert de source à une image 128x128. Chaque synthèse est ensuite découpée en 4 patchs de 64x64. Ce qui nous donne un petit dataset de 16 patchs à classifier. 12 patchs sur 16 sont correctement classifiés, et les 4 patchs de D1 sont prédit comme étant D5 (ce qui est donc cohérent avec les premiers résultats).

Avec les perturbations testées, les scores globaux restent proches de ceux de DT pour le bruit seul. Le flou entraîne une baisse plus présente.

Les résultats détaillés des scores, analyses, etc., se trouvent dans [le compte rendu des expériences](results/texture_classification/patches_64x64.md).

### Visualisation

Projection des descripteurs de DO sur les deux premiers axes de l'ACP, avec les clusters et leurs centres :

![Projection PCA des clusters sur DO](results/texture_classification/histogram_16bins_seed0_DO.png)

On utilise cette ACP uniquement pour la visualisation.

Exemple de perturbations appliquées aux même patch de DT :

![Original, bruit, flou et bruit puis flou](results/texture_classification/noise_blurr/comparison.png)

## 5. Reproduire les expériences

Dans le `main()` de `experiments/perf.py`, choisir la valeur de la variable `experiment` puis lancer :

```bash
python -m experiments.perf
```

| Valeur de `experiment` | Expérience |
|---|---|
| `"DO"` | Comparaisons des descripteurs et configurations sur DO |
| `"DT"` | Apprentissage sur DO, puis évaluations de DO et DT |
| `"SYNTHESIS"` | Synthèse d’une image à partir d’un patch de DT par texture |
| `"SYNTHESIS_TEST"` | Classification des patchs des synthèses enregistrées |
| `"NOiSE_BLURR"` | Comparaison de DT original, bruité, flouté et bruité puis flouté |

Les paramètres principaux se trouvent dans ce même `main()` : jeu de données, taille des patchs, nombre de catégories, nombre de clusters et graines.

Le mode `"SYNTHESIS"` enregistre ses sources et les résultats dans `results/texture_classification/synthesis_dt/`.

Le mode `"SYNTHESIS_TEST"` utilise les images déjà enregistrées.

Les résultats numériques sont affichés dans le terminal.
Les résultats retenus sont regroupés dans les fichiers Markdown de `results/texture_classification/`.

## 6. Tests

```bash
python -m tests.test_texture_classification.py
```

Les tests couvrent :

- l'extraction, la subdivision et la séparation des patchs.
- la préparation de DO et DT.
- les descripteurs.
- la construction des matrices de descripteurs.
- le calcul des scores d'évaluation.

## 7. Limites et prolongements

Les histogrammes représentent les intensités, mais ignorent leur organisation spatiale. Des textures visuellement différentes peuvent donc avoir des descripteurs proches.

L’évaluation de classification repose sur quatre textures et un seul découpage DO/DT. Les patchs des deux ensembles proviennent des mêmes images d’origine. L’évaluation après synthèse comporte seulement une image générée par texture. Le coût de l'algorithme en termes de calcul, même après optimisation empêche de multiplier et/ou d'aggrandir les expériences.

Les essais de robustesse utilisent un seul niveau de bruit, un seul rayon de flou et une réalisation du bruit. Des tests plus poussés et des variations de paramètres pourraient amener à des résultats différents, et donc à de potentielles conclusions.

Les prolongements intéressants à envisager selon moi seraient :

- évaluer sur davantage de textures ou sur un dataset plus large.
- répéter les découpages et les synthèses pour voir les variations.
- comparer plusieurs intensités de bruits et de flous.
- étudier plus de descripteurs, notamment les filtres de Gabor (une première étude a été faite mais pas assez testé, une conclusion n'a dont pas pu être faite).
