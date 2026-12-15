import numpy as np
from random import randrange, random

def cluster(data, k, max_iter=1000):
    """
    Perform K-Means Clustering to the set of colors.
    The process is described in great detail in the methodology section of the README.

    Args:
        data (np.ndarray): All colors present in the original image, in order and in
        the same quantities.

        k (int): The number of colors to be present in the final compressed image

        max_iter (int): The maximum number of iterations to run for if convergence is not reached

    Returns:
        (np.ndarray): A matrix containing each centroid of the final clusters

        (np.ndarray): A vector containing the label of the cluster to which each point belongs

        (int): The total number of iterations required for clustering
    """
    centroids = pickCentroids(data, k)
    #print('picked centroids\n')
    iterations = 0

    while iterations < max_iter:
        iterations += 1

        # sort points into clusters based on current centroids
        dists = np.zeros((len(data), len(centroids)))
        for i in range(len(centroids)):
            # set a column of dists to each point's distance from the centroid at that index
            dists[:,i] = np.linalg.norm(data - centroids[i], axis=1)
        # get a vector of the same size as data, in which each value is the index of the closest centroid
        labels = dists.argmin(axis=1)

        # recalculate centroids based on clusters
        newCentroids = np.array([calculateCentroid(data, labels, c) for c in range(len(centroids))])

        # check convergence
        if areCentroidsEqual(centroids, newCentroids):
            return newCentroids, labels, iterations
        centroids = newCentroids
        #print(f"completed iteration {iterations}")
    return centroids, labels, iterations


def pickCentroids(data, k):
    """
    Perform K-Means++ initial centroid selection to the set of colors.
    The process is described in great detail in the methodology section of the README.

    Args:
        data (np.ndarray): All colors present in the original image, in order and in
        the same quantities.

        k (int): The number of centroids to be selected
    
    Returns:
        (np.ndarray): A matrix containing each initial centroid
    """
    # choose random point to be first centroid
    centroids = np.array([data[randrange(len(data))]])

    # choose other k-1 centroids (points likely far from already-selected centroids)
    while len(centroids) < k:
        # find all points' distance to closest centroid using NumPy matrix operations
        dists = np.zeros((len(data), len(centroids)))
        for i in range(len(centroids)):
            # set a column of dists to each point's distance from the centroid at that index
            dists[:,i] = np.linalg.norm(data - centroids[i], axis=1)
        
        # condense dists to a vector with only the smallest distance to a centroid
        sqDists = dists.min(axis=1) ** 2

        # set threshold based on sum, and find first point where data passes index
        threshold = random() * sqDists.sum()
        centroids = np.append(centroids, [data[np.where(sqDists.cumsum() >= threshold)[0][0]]], axis=0)
        #print(f"picked centroid {len(centroids)}")
    return centroids


def calculateCentroid(data, labels, c):
    """
    Calculate the centroid of a cluster, or if there are no points in the cluster,
    select a random point to be the centroid.

    Args:
        data (np.ndarray): All colors present in the original image, in order and in
        the same quantities.

        labels (np.ndarray): A vector containing the index of the cluster to which each point belongs

        c (int): The index of the cluster which the centroid is being calculated for
    
    Returns:
        (np.ndarray): The newly-calculated centroid of the cluster
    """
    idc = labels == c
    if sum(idc) == 0:
        return data[randrange(len(data))]
    return data[idc].mean(axis=0)


def areCentroidsEqual(centroids1, centroids2):
    """
    Check that all centroids are equal, or at least similar within the threshold 0.5

    Args:
        centroids1 (np.ndarray): A list of centroids of the data, in any order

        centroids2 (np.ndarray): A list of centroids of the data, in any order
    
    Returns:
        (bool): True if the centroids contain the same or all very similar points, or false otherwise
    """
    # make sure they have equal numbers of elements
    if len(centroids1) != len(centroids2):
        return False

    # sort arrays in same order to compare similar elements
    diffs = np.sort(centroids1, axis=0) - np.sort(centroids2, axis=0)

    # check if individual differences are within threshold of 0.5
    return (abs(diffs) < 0.5).all()