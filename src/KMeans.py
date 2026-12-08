import numpy as np
import random
#from . import utils

from PIL import Image

def compute_distance(centroid, point):
    """
    Computes the squared euclidian distance between two points.

    params:
        - centroid: the first point, a cluster's center.
        - point: the second point, a data from a dataset.

    returns:
        - sed: squared euclidian distance.
    """
    sed = 0
    for i in range(len(centroid)):
        sed += (centroid[i] - point[i])**2
    
    return sed

def init_centroids(data, k):
    """
    Initializes centroids.

    The first centroid is picked up randomly from the data.
    The other k-1 centroids are chosen as follows :
        - for each data, we compute its distance to each cluster. we store the min distance.
        - we store the maximum of the min distances computed.
        - the point related to this distance is the next center chosen.

    params:
        - data: the data in which we initialize our cluster centers.
        - k: the number of clusters.

    returns:
        - centroids: the clusters' centers.
    """
    centroids = []
    c = random.choice(data)
    centroids.append(c)
#    print(c)
#    print(f"Liste des centroides : {centroids}\n")

    for k_ in range(1, k):
        min_distances = []
        for i in range (len(data)):
            min_dist = np.inf
            for center in centroids:
                dist = compute_distance(center, data[i])
                if min_dist > dist: 
                    min_dist = dist # je récupère les plus petite distance
            min_distances.append(min_dist)
        
        # debug
#        print(f"min_distances size : {len(min_distances)}")
#        print(f"dataset size : {len(data)}")
        # TODO: arrêter le programme correctement si les tailles ne correspondent pas

        max_dist = -1
        for i in range(len(min_distances)):
            if max_dist < min_distances[i]:
                max_dist = min_distances[i]
                selected_center = data[i]
#                iteration = i

        centroids.append(selected_center)
#        print(f"selected center : {selected_center}")
#        print(f"Liste des centroids à l'itération k = {k_ + 1} : {centroids}\n")

    return centroids
    
def assign_clusters(data, centroids):
    """
    Assigns each point to its nearest centroid.

    params:
        - data: 2D numpy array ( shape: (nb_points, dimension) ).
        - centroids: sequence of cluster centers.

    returns:
        - clusters: list of clusters containing their assigned points.
        - cluster_ids: 1D numpy array containing cluster index of each point (in the same order as data).
    """
    if len(centroids) == 0:
        raise ValueError("At least one center is required.")

    clusters = [ [] for _ in centroids ]
    cluster_ids = []

    # affecter les points aux clusters
    for p in data:
        min_dist = np.inf
        selected_cluster = 0

        for c in range(len(centroids)):
            dist = compute_distance(centroids[c], p)

            if dist < min_dist:
                min_dist = dist # je récupère la plus petite distance au cluster - c est l'indice de ce centre dans centroids
                selected_cluster = c # je stocke l'indice du centre le plus proche du point p

        clusters[selected_cluster].append(p) # j'affecte le point à son cluster le plus proche
        cluster_ids.append(selected_cluster)

    return clusters, np.array(cluster_ids, dtype=int)

def KMeans(data, k, max_iteration=100, tolerance=1e-3):
    """
    K-Means clustering algorithm.

    params:
        - data: the data classify.
        - k: the number of clusters.
        - max_iterations: the maximum number of iterations in which we calculate the new centers.
        - tolerance: tolerance value to compare the distances between previous and actual clusters. 

    returns:
        - centroids: the clusters' centers.
        - clusters: each cluster with its data.
    """
    #TODO: check validité de k

    if max_iteration < 1 or tolerance < 0:
        raise ValueError(
            "max_iterations doit être supérieur à 1."
            "tolerance doit être positif ou nul"
        )

    centroids = init_centroids(data, k)

    d = np.inf
    nb_iterations = 0

    # affectation des données aux clusters puis calcul des nouveaux centres, jusqu'à stabilisation
    while(d > tolerance and nb_iterations < max_iteration):
        previous_centroids = [center.copy() for center in centroids]
        clusters, _ = assign_clusters(data, centroids) # affecter les points aux clusters

        # calcul des nouveaux centres
        for i in range(k):
            if len(clusters[i]) == 0:
                continue

            sum = [ 0.0 for _ in range(len(clusters[i][0])) ]
            mean_point = [ 0.0 for _ in range(len(clusters[i][0])) ]

            # calcul de moyennes des points au sein du cluster i
            for p in clusters[i]:
                for j in range(len(p)):
                    sum[j] += p[j]
            
            for j in range(len(mean_point)):
                mean_point[j] = sum[j] / len(clusters[i])

            centroids[i] = mean_point

        d = 0.0

        for i in range(k):
            dist = compute_distance(centroids[i], previous_centroids[i])
            if dist > d:
                d = dist

        nb_iterations += 1

    clusters, _ = assign_clusters(data, centroids)
    
    print("Classification Done.")

    return centroids, clusters


if __name__ ==  "__main__":
    # visualisation des données
    #utils.scatter_plot("../data/classif_data/gmm2d.asc", '2d')
    #utils.scatter_plot("../data/classif_data/gmm3d.asc", '3d')

    print("\nTest K-Means Algorithm")
    print("="*20)
    data = np.loadtxt("../data/classif_data/gmm2d.asc", ndmin=2)
    centroids, clusters = KMeans(data, 3)

#    # visualisation 2D - KMeans
#    # à intégrer juste après centroids = init_centroids(data, k)
#    plt.ion()
#    fig, ax = plt.subplots(figsize=(7,7))
#
#    ax.scatter(data[:, 0], data[:, 1], s=3, color="lightblue")
#
#    centers_array = np.array(centroids)
#    center_plot = ax.scatter(centers_array[:, 0], centers_array[:, 1], marker="x", s=120, color="red")
#
#    ax.axis("equal")
#    ax.set_title("Initial Centers")
#    plt.show()
#    plt.pause(1)

#    # à intégrer à la fin du while après nb_iterations += 1
#        center_plot.set_offsets(centroids) # on remplace les positions des anciens centres par les positions des nouveaux centres
#        ax.set_title(f"Iteration {nb_iterations}")
#        plt.pause(1)

#    # à intégrer avant le return
#    plt.ioff()
#    plt.show()
