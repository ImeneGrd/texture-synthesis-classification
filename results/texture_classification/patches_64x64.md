# Classification de textures — Patchs 64×64

## 1. Protocole expérimental

- Images : D1.gif, D10.gif, D108.gif et D5.gif.
- Extraction de patchs 64×64 sans recouvrement.
- Les bandes incomplètes aux bords des images sont ignorées.
- 100 patchs par image, soit 400 patchs au total.
- Séparation aléatoire par image :
  - DO : 50 patchs par texture, soit 200 patchs.
  - DT : 50 patchs par texture, soit 200 patchs.
- Graine du découpage DO/DT : 0.
- Nombre de clusters : k = 4.
- Initialisation : premier centre aléatoire, puis sélection des points
  les plus éloignés de leur centre existant le plus proche.
- Nombre maximal d’itérations : 100.
- Tolérance : 1e-10, appliquée au déplacement maximal au carré des centres.
- Graines d’initialisation comparées : 0, 1, 2, 3 et 4.

Les comparaisons des sections 3 à 11 sont réalisées sur DO. Le même découpage est utilisé pour toutes les configurations. Les sections 12 à 14 présentent les évaluations sur DT, les textures synthétisées et les patchs dégradés.

## 2. Descripteurs et mesures

### Histogrammes

Histogrammes des niveaux de gris, normalisés par le nombre de pixels du patch. La somme des composantes de chaque descripteur vaut 1.

Nombres de catégories testés : 8, 16, 32 et 64.

### Filtres simples

Quatre filtres de différences :
- Horizontal : [-1, 1].
- Vertical : [[-1], [1]].
- Diagonal : [[-1, 0], [0, 1]].
- Anti-diagonal : [[0, -1], [1, 0]].

Chaque composante du descripteur correspond à la moyenne des valeurs absolues des réponses d’un filtre. Les filtres sont appliqués sans padding.

Le descripteur obtenu contient quatre valeurs, sans standardisation supplémentaire.

### Mesures

- Pureté : proportion des patchs appartenant à la texture majoritaire de leur cluster.
- ARI : accord entre les clusters et les textures d’origine, corrigé pour tenir compte du hasard.

Pour ces deux mesures, une valeur plus élevée est préférable. L’ARI n’est pas un pourcentage de patchs correctement classés.

## 3. Résultats des histogrammes par graine

| Catégories | Graine | Pureté | ARI |
|---:|---:|---:|---:|
| 8 | 0 | 79,50 % | 0,5650 |
| 8 | 1 | 62,00 % | 0,4420 |
| 8 | 2 | 71,50 % | 0,4800 |
| 8 | 3 | 75,00 % | 0,6322 |
| 8 | 4 | 75,00 % | 0,6322 |
| 16 | 0 | 76,00 % | 0,5231 |
| 16 | 1 | 72,00 % | 0,4843 |
| 16 | 2 | 77,00 % | 0,5364 |
| 16 | 3 | 76,00 % | 0,5231 |
| 16 | 4 | 76,00 % | 0,5231 |
| 32 | 0 | 66,50 % | 0,4430 |
| 32 | 1 | 66,50 % | 0,4430 |
| 32 | 2 | 74,00 % | 0,5063 |
| 32 | 3 | 69,00 % | 0,4553 |
| 32 | 4 | 69,00 % | 0,4553 |
| 64 | 0 | 76,00 % | 0,5394 |
| 64 | 1 | 61,50 % | 0,4472 |
| 64 | 2 | 61,50 % | 0,4472 |
| 64 | 3 | 76,00 % | 0,5394 |
| 64 | 4 | 76,00 % | 0,5394 |

## 4. Résultats des filtres simples par graine

| Graine | Pureté | ARI |
|---:|---:|---:|
| 0 | 57,00 % | 0,2309 |
| 1 | 47,50 % | 0,1472 |
| 2 | 51,50 % | 0,1757 |
| 3 | 47,50 % | 0,1550 |
| 4 | 47,50 % | 0,1550 |

## 5. Comparaison globale

Les moyennes, minima et maxima portent sur les cinq initialisations.

| Descripteur | Pureté moyenne | Pureté min–max | ARI moyen | ARI min–max |
|---|---:|---:|---:|---:|
| Histogramme — 8 catégories | 72,60 % | 62,00–79,50 % | 0,5503 | 0,4420–0,6322 |
| Histogramme — 16 catégories | 75,40 % | 72,00–77,00 % | 0,5180 | 0,4843–0,5364 |
| Histogramme — 32 catégories | 69,00 % | 66,50–74,00 % | 0,4606 | 0,4430–0,5063 |
| Histogramme — 64 catégories | 70,20 % | 61,50–76,00 % | 0,5025 | 0,4472–0,5394 |
| Filtres simples | 50,20 % | 47,50–57,00 % | 0,1728 | 0,1472–0,2309 |

## 6. Composition des clusters — Exécutions de référence

Les numéros des clusters sont arbitraires et ne désignent pas directement les textures d’origine.

### Histogramme à 16 catégories — Graine 0

| Cluster | D1 | D10 | D108 | D5 | Total |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 37 | 14 | 0 | 51 |
| 1 | 21 | 0 | 0 | 50 | 71 |
| 2 | 29 | 0 | 0 | 0 | 29 |
| 3 | 0 | 13 | 36 | 0 | 49 |
| Total | 50 | 50 | 50 | 50 | 200 |

Pureté : 76,00 %. ARI : 0,5231.

Observations :
- D1 est répartie entre les clusters 1 et 2.
- Le cluster 1 mélange une partie de D1 avec tous les patchs de D5.
- D10 et D108 sont mélangées dans les clusters 0 et 3.

### Filtres simples — Graine 0

| Cluster | D1 | D10 | D108 | D5 | Total |
|---:|---:|---:|---:|---:|---:|
| 0 | 42 | 6 | 13 | 4 | 65 |
| 1 | 0 | 8 | 5 | 0 | 13 |
| 2 | 8 | 6 | 18 | 34 | 66 |
| 3 | 0 | 30 | 14 | 12 | 56 |
| Total | 50 | 50 | 50 | 50 | 200 |

Pureté : 57,00 %. ARI : 0,2309.

Observations :
- Plusieurs textures sont présentes dans chaque cluster.
- D108 n’est majoritaire dans aucun cluster.
- D10 est majoritaire dans deux clusters différents.

## 7. Bilan des descripteurs sur les patchs 64×64, avec k = 4

- Sur ce DO, les histogrammes obtiennent de meilleurs scores moyens que les quatre filtres simples testés.
- L’histogramme à 16 catégories donne la meilleure pureté moyenne et la plus faible variation des deux scores entre les initialisations.
- L’histogramme à 8 catégories donne le meilleur ARI moyen, mais ses résultats dépendent davantage de l’initialisation.
- Le meilleur ARI observé est 0,6322, avec 8 catégories et les graines 3 ou 4. La pureté correspondante est de 75,00 %.
- La meilleure pureté observée est de 79,50 %, avec 8 catégories et la graine 0. L’ARI correspondant est de 0,5650.
- La pureté et l’ARI ne classent donc pas toujours les solutions dans le même ordre.

Les configurations à 8 et 16 catégories sont conservées pour la suite.

Ces conclusions concernent quatre textures, un seul découpage DO/DT et cinq initialisations. Elles ne constituent pas encore une évaluation sur DT ni une conclusion générale sur toutes les textures.

## Influence de la taille des patchs : comparaison 64×64 et 32×32

### Protocole

- Textures utilisées : D1, D10, D108 et D5.
- Chaque patch de DO de 64×64 est subdivisé en quatre patchs de 32×32, sans recouvrement.
- Chaque sous-patch conserve le label de sa texture d’origine.
- DO passe de 200 à 800 patchs, soit 200 patchs par texture.
- Les pixels utilisés pour l’optimisation restent les mêmes. Les pixels réservés à DT ne sont pas utilisés.
- Descripteurs : histogrammes normalisés à 8 et 16 catégories.
- KMeans : k = 4, maximum de 100 itérations, tolérance de 1e-10.
- Graines d’initialisation : 0, 1, 2, 3 et 4.
- Évaluation sur DO : pureté et ARI.

### Résultats détaillés en 32×32

| Catégories | Graine | Pureté | ARI |
|---|---:|---:|---:|
| 8 | 0 | 73,25 % | 0,5530 |
| 8 | 1 | 81,25 % | 0,6226 |
| 8 | 2 | 68,62 % | 0,4330 |
| 8 | 3 | 73,75 % | 0,4754 |
| 8 | 4 | 73,75 % | 0,4754 |
| 16 | 0 | 73,25 % | 0,5677 |
| 16 | 1 | 69,62 % | 0,4416 |
| 16 | 2 | 72,00 % | 0,4663 |
| 16 | 3 | 69,38 % | 0,4409 |
| 16 | 4 | 70,00 % | 0,4432 |

### Comparaison des tailles

Les moyennes, minima et maxima sont calculés sur les cinq initialisations.

| Taille | Catégories | Pureté moyenne | Pureté min–max | ARI moyen | ARI min–max |
|---|---:|---:|---|---:|---|
| 64×64 | 8 | 72,60 % | 62,00–79,50 % | **0,5503** | 0,4420–0,6322 |
| 64×64 | 16 | **75,40 %** | 72,00–77,00 % | 0,5180 | 0,4843–0,5364 |
| 32×32 | 8 | 74,12 % | 68,62–81,25 % | 0,5119 | 0,4330–0,6226 |
| 32×32 | 16 | 70,85 % | 69,38–73,25 % | 0,4719 | 0,4409–0,5677 |

### Observations

Avec 8 catégories, passer en 32×32 augmente légèrement la pureté moyenne, mais diminue l’ARI moyen. Avec 16 catégories, les deux scores moyens diminuent.

La meilleure pureté sur une exécution est obtenue en 32×32 avec 8 catégories et la graine 1 : 81,25 %. Cependant, les résultats varient selon l’initialisation ; cette seule exécution ne suffit pas à privilégier cette configuration.

La configuration 64×64 avec 8 catégories conserve le meilleur ARI moyen. La configuration 64×64 avec 16 catégories conserve la meilleure pureté moyenne et les plus faibles écarts entre les scores minimaux et maximaux.

La subdivision augmente le nombre de patchs sans ajouter de nouveaux pixels au jeu d’optimisation. Chaque histogramme est calculé sur 1 024 pixels au lieu de 4 096. Cette expérience modifie donc simultanément la taille des patchs et leur nombre : elle ne permet pas d’isoler leurs effets respectifs.

### Choix provisoire

### Bilan de la comparaison des tailles

Nous conservons les patchs de 64×64 pour la suite. Sur ce DO, leur subdivision en 32×32 n’apporte pas d’amélioration suffisante pour retenir cette taille.

Les expériences suivantes approfondissent la comparaison des histogrammes à 8 et 16 catégories.

## 9. Influence du nombre de clusters

### Protocole

- Même DO : 200 patchs de 64×64 issus des quatre textures.
- Descripteur : histogramme normalisé à 8 catégories.
- Valeurs de k : 2, 3, 4, 5 et 6.
- Graines d’initialisation : 0, 1, 2, 3 et 4.
- Maximum de 100 itérations et tolérance de 1e-10.

Le découpage DO/DT reste identique. Changer la graine d’initialisation modifie le tirage du premier centre de KMeans.

### Résultats

Les moyennes, minima et maxima portent sur les cinq initialisations.

| k | Pureté moyenne | Pureté min–max | ARI moyen | ARI min–max |
|---:|---:|---:|---:|---:|
| 2 | 50,00 % | 50,00–50,00 % | 0,4863 | 0,4863–0,4863 |
| 3 | 67,60 % | 62,50–74,50 % | 0,5694 | 0,4865–0,6949 |
| 4 | 72,60 % | 62,00–79,50 % | 0,5503 | 0,4420–0,6322 |
| 5 | 83,80 % | 71,00–87,00 % | 0,5960 | 0,4308–0,6373 |
| 6 | 86,20 % | 85,00–86,50 % | 0,5879 | 0,5765–0,5907 |

### Interprétation

Parmi ces configurations, k = 5 donne le meilleur ARI moyen. Le meilleur ARI individuel est obtenu avec k = 3 et la graine 2 : 0,6949, pour une pureté de 74,50 %.

Augmenter le nombre de clusters peut améliorer la pureté en divisant les données en groupes plus petits. Une pureté supérieure ne garantit donc pas que chaque texture corresponde à un seul cluster.

Pour la suite, nous conservons k = 4 afin de viser un groupe par texture. Ce choix correspond à notre objectif expérimental ; ce n’est pas la valeur qui maximise tous les scores obtenus.

## 10. Évaluation détaillée par texture

### Méthode

Nous reprenons les histogrammes à 8 et 16 catégories, avec des patchs 64×64, k = 4 et les cinq graines d’initialisation.

Après KMeans, chaque cluster reçoit le label de sa texture majoritaire sur DO. Cette association sert uniquement à interpréter et évaluer les résultats : les labels ne participent pas au calcul des centres.

Plusieurs clusters peuvent recevoir le même label. En cas d’égalité, l’implémentation choisit la première texture dans l’ordre : D1, D10, D108, D5.

Pour chaque texture :

- La précision mesure la proportion de prédictions de cette texture qui sont correctes.
- Le rappel mesure la proportion des patchs de cette texture effectivement reconnus.

Lorsqu’une texture n’est jamais prédite, sa précision est indéfinie ; notre code affiche 0 par convention.

Tous ces résultats restent calculés sur DO. Ils ne mesurent pas encore les performances sur des données de test.

### Histogrammes à 8 catégories

Chaque cellule contient « précision / rappel », en pourcentage.

| Graine | D1 | D10 | D108 | D5 |
|---:|---:|---:|---:|---:|
| 0 | 100,00 / 68,00 | 74,00 / 74,00 | 75,00 / 78,00 | 76,56 / 98,00 |
| 1 | 50,00 / 98,00 | 74,47 / 70,00 | 72,73 / 80,00 | 0,00 / 0,00 |
| 2 | 100,00 / 36,00 | 74,00 / 74,00 | 75,00 / 78,00 | 61,25 / 98,00 |
| 3 | 100,00 / 100,00 | 50,00 / 100,00 | 0,00 / 0,00 | 100,00 / 100,00 |
| 4 | 100,00 / 100,00 | 50,00 / 100,00 | 0,00 / 0,00 | 100,00 / 100,00 |

Sur trois des cinq initialisations, une texture n’est jamais prédite : D5 avec la graine 1, puis D108 avec les graines 3 et 4.

Avec les graines 3 et 4, D1 occupe deux clusters et les patchs de D10 et D108 sont tous regroupés dans un même cluster. Malgré un ARI de 0,6322, les quatre textures ne sont donc pas distinguées.

Matrice de confusion pour la graine 3 :

| Texture réelle / prédite | D1 | D10 | D108 | D5 |
|---|---:|---:|---:|---:|
| D1 | 50 | 0 | 0 | 0 |
| D10 | 0 | 50 | 0 | 0 |
| D108 | 0 | 50 | 0 | 0 |
| D5 | 0 | 0 | 0 | 50 |

Le rappel de D10 vaut 100 %, mais sa précision vaut seulement 50 % : tous les patchs de D108 sont également prédits comme D10.

### Histogrammes à 16 catégories

Chaque cellule contient « précision / rappel », en pourcentage.

| Graine | D1 | D10 | D108 | D5 |
|---:|---:|---:|---:|---:|
| 0 | 100,00 / 58,00 | 72,55 / 74,00 | 73,47 / 72,00 | 70,42 / 100,00 |
| 1 | 100,00 / 42,00 | 72,55 / 74,00 | 73,47 / 72,00 | 63,29 / 100,00 |
| 2 | 100,00 / 62,00 | 72,55 / 74,00 | 73,47 / 72,00 | 72,46 / 100,00 |
| 3 | 100,00 / 58,00 | 72,55 / 74,00 | 73,47 / 72,00 | 70,42 / 100,00 |
| 4 | 100,00 / 58,00 | 72,55 / 74,00 | 73,47 / 72,00 | 70,42 / 100,00 |

Les quatre textures sont partiellement reconnues à chaque exécution. Les principales erreurs concernent :

- D1, dont une partie des patchs est prédite comme D5 ;
- D10 et D108, qui restent partiellement confondues.

Le rappel de D1 varie de 42 % à 62 %. Tous les patchs de D5 sont retrouvés, mais la précision de D5 reste inférieure à 100 % puisque ce groupe contient également des patchs de D1.

Matrice de confusion pour la graine 0 :

| Texture réelle / prédite | D1 | D10 | D108 | D5 |
|---|---:|---:|---:|---:|
| D1 | 29 | 0 | 0 | 21 |
| D10 | 0 | 37 | 13 | 0 |
| D108 | 0 | 14 | 36 | 0 |
| D5 | 0 | 0 | 0 | 50 |

### Apport de cette évaluation

Les scores par texture révèlent des erreurs masquées par les scores globaux, notamment l’absence complète de prédictions pour une texture.

La matrice de confusion regroupe les clusters auxquels le même label a été attribué. Elle doit donc être complétée par la composition des clusters pour observer la fragmentation d’une texture.

Sur DO, avec cette attribution par majorité, la proportion totale de prédictions correctes est égale à la pureté. Les précisions et rappels par texture apportent surtout une analyse plus détaillée des erreurs.

## 11. Configuration retenue pour la suite

| Paramètre | Valeur retenue |
|---|---|
| Taille des patchs | 64×64 |
| Descripteur | Histogramme normalisé |
| Nombre de catégories | 16 |
| Nombre de clusters | 4 |
| Graine du découpage DO/DT | 0 |
| Graine KMeans de l’exécution de référence | 0 |
| Maximum d’itérations | 100 |
| Tolérance sur le déplacement au carré | 1e-10 |

On retient 16 catégories pour la meilleure pureté moyenne, la moindre variation des scores entre les cinq initialisations et la reconnaissance partielle des quatre textures à chaque exécution.

Ce choix constitue un compromis : l’histogramme à 8 catégories obtient un ARI moyen supérieur, mais peut laisser une texture entièrement non reconnue.

La graine 0 conserve l’exécution de référence déjà étudiée. Elle donne une pureté de 76,00 % et un ARI de 0,5231 sur DO. Elle n’est pas présentée comme la meilleure initialisation possible.

Le maximum d’itérations et la tolérance sont conservés ; leur influence n’a pas fait l’objet d’une comparaison spécifique.
