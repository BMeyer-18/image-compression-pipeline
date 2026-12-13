# Image Compression Pipeline

## Introduction
The ultimate goal of compression is to reduce an amount of information into the smallest possible amount of data, while losing as little information as possible. Lossless compression, which loses no data, is necessary when every piece of data is important. A use case for this may be a piece of code, in which every character is necessary for the language's syntax. The alternative is lossy compression, which loses some data, but can reduce the size of the file far more than lossless compression is capable of. A use case for this may be a detailed image, for which there are so many pixels and colors that the human eye can barely tell the difference between them. Thus, we can save space while not losing much quality, even if we lose some data.

There are many ways to perform lossy image compression, and one method involves the K-Means Clustering algorithm. K-Means Clustering groups similar colors together such that the image contains a total of $k$ unique colors. This is lossy compression, because there is no way to return to the original image with even more colors.

K-Means Clustering simplifies the image, but it doesn't necessarily make the file smaller. On the contrary, Lempel-Ziv encoding is an algorithm that can drastically compress data in a file, and it's significantly more effective when data contains repetitive patterns. This is more likely to occur when there are fewer data types in the file, which is why K-Means Clustering is so effective when paired with Lempel-Ziv. In addition, Lempel-Ziv represents each unique piece of data with a code of some kind, and those can be optimally created with Huffman Coding, which is an algorithm that encodes unique pieces of data with binary codes. Huffman Coding ensures that more common data types are represented with shorter codes, which significantly improves the effectiveness of Lempel-Ziv. Both Lempel-Ziv and Huffman Coding are lossless on their own, but are significantly more effective when paired with the lossy K-Means Clustering algorithm. These are used for compression, and mirror algorithms are used for decompression.

## Methodology
The image compression pipeline has three steps: K-Means Clustering, Huffman Coding, and Lempel Ziv. Each of these algorithms contributes to image compression, and they directly affect the performance of the next algorithm. K-Means Clustering is a lossy step, so the data lost cannot be recovered in decompression. Only the Lempel-Ziv compression and Huffman Coding can be reversed, so the decompression pipeline is composed of just those two steps.

In this repository, the wrapper function for compression and some helper functions can be found in `Compression.py`, and the the same for decompression can be found in `Decompression.py`. The code for K-Means Clustering, Huffman Coding, and Lempel-Ziv are in the `algorithms/` folder.

### K-Means Clustering
#### Overview
K-Means Clustering is an iterative minimization algorithm that groups data points into $k$ groups, and replaces each point in each group with the group's centroid such that data loss is minimized. Each pixel in an image has a red, green, and blue value representing a its color, so we can think of each pixel as a data point in $\mathbb{R}^3$ where the axes are red, green, and blue. K-Means Clustering selects an initial set of centroids to group points around, and iteratively refines those centroids until reaching a local minimum of loss.

#### Clustering
Each iteration, K-Means Clustering begins by assigning each point to the closest centroid. This can be done by making an $n\times3$ matrix of all $n$ pixels and their RGB components, subtracting out a centroid, and finding the row-wise norm for each centroid. We can put each point's distance from each centroid in an $n\times k$ matrix and find the index of the row-wise minimum with numpy, which forms an $n\times1$ vector in which each value is the index of the closest centroid to the point at that position. Each group of points closest to a centroid is a cluster. We then find the optimal centroid for each cluster, which is the mean point along the R, G, and B axes. If the new set of centroids are the same as the old set of centroids (or are at least within a certain convergence threshold), then those must be the optimal centroids for minimization of loss. However, if the old and new centroids are different, we run another iteration. This is guaranteed to find a local minimum for loss, but is not necessarily guaranteed to find the optimal solution.

#### Centroid Selection
The accuracy and efficiency of K-Means Clustering can be improved with K-Means++, an algorithm for determining more optimal initial centroids. K-Means Clustering begins with an initial set of centroids, which can be determined randomly, but that can lead to a higher number of iterations and a higher likelihood of finding a local minimum that isn't the global minimum. K-Means++ instead works by picking a random point to be the first centroid, and iteratively picking new centroids that are far away from the already-picked centroids. This works by making an $n\times k$ matrix of each point's distance from the each currently-selected matrix, finding the minimum of each row, and condensing that to an $n\times1$ vector of each point's distance to the closest centroid. We then set a random threshold between 0 and the sum of that vector, and cumulatively sum up the elements of that distance vector until the sum crosses the threshold. A point is more likely to cause the sum to cross the threshold if it has a larger distance from its nearest centroid, so we select that point as our next centroid. This process repeats until we have selected $k$ centroids, so we can begin K-Means Clustering, expecting to get an optimal solution in fewer iterations than the random approach.

Each color value for red, green, and blue must be an integer between 0 and 255. This gives us a total of $256^3=16,777,216$ possible colors in an image, but most people can't tell the difference between (255,255,254) and (255,255,255), so why keep track of them as two separate colors? With K-Means Clustering, we simplify an image to contain just $k$ colors, which can be drastically fewer with very little visual difference, depending on the image and $k$ value.

### Huffman Coding
#### Overview
Huffman Coding assigns each unique value a binary code based on how often it occurs. In the case of image compression, each unique RGB color is assigned a binary code such that no color's code is a prefix for any other color's code. This makes each binary code indistinguishable from any other when read in order, while allowing individual codes to have different lengths. The alternative would be to use codes that all have the same length, but it would be inefficient if a code used 50 times had the same length as a code used just once. Huffman coding requires two steps: building the Huffman tree, and encoding the text.

#### Building the Huffman Tree
The first part of Huffman Coding is forming a Huffman Tree. A Huffman Tree is a rooted binary tree in which each node except the root represents a 0 or a 1, and each leaf is associated with a value. This ensures that no code contains any other complete code as a prefix. To build a Huffman Tree, we start by finding the number of instances of each color present in the image (of $k$ total colors after K-Means Clustering). Each color is the root node of its own tree, and none are connected yet. We then find the two elements with the smallest frequencies, and make them the children of a new root node whose frequency is the sum of its children's frequencies. The right child should have a smaller (or equal) frequency compared to the left child. We repeat this process selecting nodes to combine together into a tree with a new root node joining them until all nodes are part of the same binary tree. This puts colors with smaller frequencies at the bottom of the tree, and puts nodes with larger frequencies on higher layers of the tree. Each node (excluding the root) represents a 0 or a 1 in the color's binary code, so a color at a higher layer means that it has a shorter code that takes up less space. In Python, each color can be represented as a 3-element tuple with an RGB code, and each internal node can be represented as a 2-element tuple that contains other nodes and/or colors.

#### Encoding
After forming the Huffman Tree, we must determine the code of each color. We can do this by running depth-first searches through the tree until every node has been visited. When following a path down a Huffman Tree, every left child is a 0 and every right child is a 1. For every node after the root, when visiting a node, add a 0 or 1 to the end of the code according to the direction of the node. When you reach a leaf, add the final 0 or 1, and you have the complete Huffman Code for the color associated with that leaf. The depth-first searches can be completed recursively, and each complete code can be added to a dictionary mapping colors to codes. We will also have to write the Huffman Tree to the final binary file created through compression so that it can be recreated for decompression.

#### Decoding
The decompression process requires the Huffman Tree to be rebuilt. There are multiple ways to write the Huffman Tree to the file, but that was not the main focus of this project, so I used the simple approach of essentially writing the tuple of tuples to text not separated by commas as metadata. We can recursively go through the tuples-of-tuples-of-tuples to rebuild the Huffman Tree. Then, when we encounter a Huffman code while decoding the file, we can go down the tree, taking the left child for each 0 and the right child for each 1. When we find ourselves at a leaf, we know we've read a full Huffman Code, and that's our color. That's how we can create codes of variable lengths while still reading them without error.

### Lempel-Ziv
#### Overview
Lempel-Ziv is a lossless compression algorithm that converts a list of symbols into a binary code that keeps track of already-used sequences of symbols to compress data without needing a key. As the algorithm iteratively progresses through the input colors, it keeps track of each sequence of colors. Every time it encounters a new sequence of colors, it will refer to that sequence as a reference to an already-seen sequence, followed by a new color. This makes the algorithm especially useful for repetitive images with the same patterns over and over again, which is why K-Means Clustering limiting the color selection is so useful. Additionally, each symbol is referenced using a binary code, so Huffman Coding optimizes those signals for length. In short, both K-Means Clustering and Huffman Coding improve the performance of Lempel-Ziv.

#### Compression
Lempel-Ziv builds an ordered list of sequences as the algorithm iterates through the series of symbols in the signal. The first element in the list at index 0 is the null symbol $\epsilon$, which refers to an empty sequence. Then, with every iteration, the algorithm keeps track of the current cumulative sequence of symbols. It continues adding to this sequence until the cumulative sequence is not yet present in the growing list of sequences. The new sequence is then added to the list, and a binary sequence is added to the bit string representing the larger signal. The first part of the binary sequence is the index of the preceding sequence, which is the sequence composed of all signals except the last one. This way, instead of writing the entire sequence to the file, the algorithm just writes one integer referencing that sequence. This uses $\lceil\log_2(s)\rceil$ bits where $s$ is the current number of recorded sequences, since the reference can only be to a previous sequence, which requires that many bits or fewer. The next part of the binary sequence is a code corresponding to the last character in the sequence, which in this case, uses the Huffman Code corresponding to that color. This continues through the entire sequence of colors in the image, eventually returning a binary sequence representing the image. This is then written to a `.bin` file, and is the final compressed data.

#### Decompression
After rebuilding the Huffman Tree, decoding Lempel-Ziv is the last major step of decompression. The decopmression algorithm doesn't know the list of sequences built by the compression algorithm, so that is rebuilt as it progresses through the signal. We start with just the empty sequence $\epsilon$, and the algorithm iteratively reads the bit sequence to determine each following color sequence. It reads $\lceil\log_2(s)\rceil$ bits to determine the index of the previous sequence, then uses Huffman decoding to determine the next color following the referenced sequence. That sequence and the following color are added to the list of colors in the image, and the process continues until the full binary string has been processed. The list of colors produced should now be the same as it was for the original image after K-Means Clustering, so the colors can be reshaped into an image according to dimensions saved in the metadata, and that can be saved to an image. That's the full process of decompression.

## Results

### Runtime
Graph and overview

### Compression and Loss
Graph and overview

## Discussion
n for # of pixels, c for # of colors, k for # of clusters

### K-Means Clustering

#### Time Complexity
$\Theta(nk^2)$ for KMeans++ (k centroids found one by one, and compared to n colors k times), NP-Hard for clustering but number of iterations increases probably proportional to $k$ probably

#### Space Complexity
$\Theta(k)$ for KMeans++ and $\Theta(n)$ clustering

### Huffman Coding

#### Time Complexity
$\Theta(k\ log\ k)$ for putting $k$ colors into tree with $log\ k$ layers, and $\Theta(n)$ for each color. For decompression, $\Theta(k)$ for rebuilding and $\Theta(n)$ for decoding

#### Space Complexity
$\Theta(k)$ for making tree, $\Theta(n)$ for $n$ colors. For decompression, $\Theta(k)$ for rebuilding and $\Theta(n)$ for decoding

### Lempel-Ziv

#### Time Complexity
$\Theta(n^2)$ for encoding, $\Theta(n\ log\ k)$ for decoding (for searching through every color sequence in tree)

#### Space Complexity
$\Theta(n)$ for encoding and decoding

## Conclusion
wrap it up