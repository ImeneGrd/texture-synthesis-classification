# Expériences de classification de textures

Les protocoles, résultats et analyses détaillés sont regroupés dans
[patches_64x64.md](patches_64x64.md).

Les comparaisons sur DO portent sur :

- les histogrammes et quatre filtres simples ;
- les histogrammes à 8, 16, 32 et 64 catégories ;
- les patchs de 64×64 et 32×32 ;
- les nombres de clusters de 2 à 6 ;
- cinq graines d’initialisation.

Configuration retenue pour poursuivre le TP :
patchs 64×64, histogrammes normalisés à 16 catégories, k = 4.

L’exécution de référence utilise la graine KMeans 0 :
pureté de 76,00 % et ARI de 0,5231 sur DO.

La prochaine étape est l’évaluation sur DT, avec les centres et
l’association cluster → texture appris sur DO.

Les filtres de Gabor restent une extension éventuelle.