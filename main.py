from Compression import compress_image
from Decompression import decompress_image
import numpy as np
import pandas as pd
from os import path
from PIL import Image
import time

def benchmark():
    """
    Run and save benchmarks of the code, across k values of powers of 2.
    Save the results of benchmarking on data/benchmarks.csv
    """
    # constant info
    in_path = "./data/banana/banana.JPEG"
    bin_path = "./data/banana/banana.bin"
    original_size = path.getsize(in_path)

    # lists to store data
    k_vals = np.logspace(1,6,6, base=2).astype(int) #BACK TO 6
    bin_size = np.zeros(k_vals.shape)
    decompressed_size = np.zeros(k_vals.shape)
    total_loss = np.zeros(k_vals.shape)
    kmeans_iterations = np.zeros(k_vals.shape)
    kmeans_runtime = np.zeros(k_vals.shape)
    huffman_tree_runtime = np.zeros(k_vals.shape)
    huffman_coding_runtime = np.zeros(k_vals.shape)
    lz_encoding_runtime = np.zeros(k_vals.shape)
    compression_runtime = np.zeros(k_vals.shape)
    huffman_decoding_runtime = np.zeros(k_vals.shape)
    lz_decoding_runtime = np.zeros(k_vals.shape)
    decompression_runtime = np.zeros(k_vals.shape)

    for i in range(k_vals.size):
        # save decompressed file separately for later viewing
        out_path = f"data/banana/banana_decompressed_k{k_vals[i]}.jpeg"

        # get data for compression
        print(f"\nBEGINNING ROUND {i}")
        # Measure time for compression
        print("BEGINNING COMPRESSION")
        comp_start = time.time()
        iterations, kmeans_time, huffman_tree_time, huffman_coding_time, lz_time = compress_image(in_path, bin_path, k_vals[i])
        compression_runtime[i] = time.time() - comp_start
        kmeans_iterations[i] = iterations
        kmeans_runtime[i] = kmeans_time
        huffman_tree_runtime[i] = huffman_tree_time
        huffman_coding_runtime[i] = huffman_coding_time
        lz_encoding_runtime[i] = lz_time

        # get data for decompression
        print("\nBEGINNING DECOMPRESSION")
        decomp_start = time.time()
        huffman_time, lz_time = decompress_image(bin_path, out_path)
        decompression_runtime[i] = time.time() - decomp_start
        huffman_decoding_runtime[i] = huffman_time
        lz_decoding_runtime[i] = lz_time

        # record file sizes
        print("RECORDING FILE SIZES AND LOSS")
        bin_size[i] = path.getsize(bin_path)
        decompressed_size[i] = path.getsize(out_path)
        total_loss[i] = calculate_loss(in_path, out_path)

    # convert results to dataframe and save as csv
    print("SAVING DATA")
    mat = np.array([k_vals, np.ones(k_vals.size)*original_size, bin_size, decompressed_size, total_loss, kmeans_runtime, huffman_tree_runtime, huffman_coding_runtime, lz_encoding_runtime, compression_runtime, huffman_decoding_runtime, lz_decoding_runtime, decompression_runtime])
    df = pd.DataFrame(mat.transpose(), columns = ['k','OriginalSize','BinSize','DecompressedSize','Loss','KMeansTime','HuffmanTreeTime','HuffmanEncodingTime','LZEncodingTime','CompressionTime','HuffmanDecodingTime','LZDecodingTime','DecompressionTime'])
    df.to_csv('data/benchmarks.csv')

    print("DONE!")


def calculate_loss(input_path, output_path):
    """
    Calculate the sum of squares of total data lost through compression.

    Args:
        input_path (str): The path to the original uncompressed image

        output_path (str): The path to the compressed image with fewer colors
    
    Returns:
        (float): the sum of the squared distances between the RGB points of the two images, measuring the loss
    """
    # load in original image colors as np matrix
    with Image.open(input_path).convert('RGB') as img:
        original = np.array(img.getdata())

    # load in compressed image colors as np matrix
    with Image.open(output_path).convert('RGB') as img:
        compressed = np.array(img.getdata())

    # return squared euclidean distance between each original and compressed color
    sq_dists = np.square(np.linalg.norm(original-compressed, axis=1))
    return sq_dists.sum()



if __name__ == "__main__":
    benchmark()