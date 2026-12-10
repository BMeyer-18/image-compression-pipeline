from Compression import compress_image
from Decompression import decompress_image
from CompressionVariations import *
import numpy as np
import pandas as pd
from os import path
from PIL import Image
import time

def benchmark():
    """
    Run and save benchmarks
    """
    # constant info
    in_path = "./data/banana/banana.JPEG"
    bin_path = "./data/banana/banana.bin"
    original_size = path.getsize(in_path)

    # lists to store data
    k_vals = np.logspace(1,7,7, base=2).astype(int)
    bin_size = np.zeros(k_vals.shape)
    decompressed_size = np.zeros(k_vals.shape)
    total_loss = np.zeros(k_vals.shape)
    kmeans_iterations = np.zeros(k_vals.shape)
    compression_runtime = np.zeros(k_vals.shape)
    decompression_runtime = np.zeros(k_vals.shape)

    for i in range(k_vals.size):
        out_path = f"data/banana/banana_decompressed_k{k_vals[i]}.jpeg"

        print(f"\nBEGINNING ROUND {i}")
        # Measure time for compression
        print("BEGINNING COMPRESSION")
        comp_start = time.time()
        iterations = compress_image(in_path, bin_path, k_vals[i])
        compression_runtime[i] = time.time() - comp_start
        kmeans_iterations[i] = iterations

        # Measure time for decompression
        print("\nBEGINNING DECOMPRESSION")
        decomp_start = time.time()
        decompress_image(bin_path, out_path)
        decompression_runtime[i] = time.time() - decomp_start

        # record file sizes
        print("RECORDING FILE SIZES AND LOSS")
        bin_size[i] = path.getsize(bin_path)
        decompressed_size[i] = path.getsize(out_path)
        total_loss[i] = calculate_loss(in_path, out_path)

    # convert results to dataframe and save as csv
    print("SAVING DATA")
    mat = np.array([k_vals, np.ones(k_vals.size)*original_size, bin_size, decompressed_size, total_loss, compression_runtime, decompression_runtime])
    df = pd.DataFrame(mat.transpose(), columns = ['k','OriginalSize','BinSize','DecompressedSize','Loss','CompressionTime','DecompressionTime'])
    df.to_csv('data/benchmarks.csv')

    print("DONE!")


def benchmark_variations():
    """
    Run and benchmark compression/decompression with and without various algorithms
    """
    in_path = "./data/banana/banana.JPEG"
    bin_path = "./data/banana/banana.bin"
    out_path = "./data/banana_test.jpeg"

    # compress and decompress without clustering
    start_time = time.time()
    compress_no_clustering(in_path, bin_path)
    compression_time = time.time() - start_time
    decompress_image(bin_path, out_path)
    decompression_time = time.time() - compression_time - start_time

    original_size = path.getsize(in_path)
    bin_size = path.getsize(bin_path)
    out_size = path.getsize(out_path)
    total_loss = calculate_loss(in_path, out_path)


def calculate_loss(input_path, output_path):
    """
    Calculate total data lost through compression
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
    #compress_image_lossless('./data/dog/dog.JPEG', './data/dog/dog_ls.bin')
    #decompress_image('./data/dog/dog_ls.bin', './data/dog/dog_ls.png')