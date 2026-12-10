from PIL import Image
import numpy as np
from random import random
from algorithms.KMeansClustering import cluster
from algorithms.HuffmanCoding import build_huffman_tree, get_huffman_codes
from algorithms.LempelZiv import encode_lz, decode_no_lz
from Compression import *
from Decompression import *

def compress_no_clustering(input_path, output_path):
    """
    Lossless compression that skips the clustering step
    """
    # load image
    image = Image.open(input_path).convert('RGB')
    dims = image.size
    colors = np.array(image.getdata())
    print('read image')

    # get unique colors and their labels as stand-in for clustering
    unique_colors = np.unique(colors, axis=0)
    labels = np.zeros(colors.shape[0])
    for i in range(len(unique_colors)):
        labels[np.all(colors == unique_colors[i], axis=1)] = i
    print('got colors')

    # build Huffman tree and get codes
    freqs = {tuple(unique_colors[i]): (labels == i).sum() for i in range(len(unique_colors))}
    tree = build_huffman_tree(freqs)
    codes = get_huffman_codes(tree, unique_colors)
    print('built huffman tree')

    # encode to binary string with Lempel-Ziv
    string, padding = encode_lz(labels, codes)
    metadata = generate_metadata_string(dims, padding, tree)
    print('finished encoding')

    # convert to bytes and write to file
    byte_data = convert_to_bytes(metadata + string)
    write_to_file(byte_data, output_path)
    print('finished compression')


def compress_no_huffman(input_path, output_path, k):
    """
    Lossless compression that skips the clustering step
    """
    # load image
    image = Image.open(input_path).convert('RGB')
    dims = image.size
    colors = np.array(image.getdata())

    # reduce colors in image (lossy)
    centroids, labels, iterations = cluster(colors, k)
    rounded_centroids = round_centroids(centroids)
    #print('completed clustering\n')

    # build mock Huffman tree with random frequencies
    freqs = {tuple(rounded_centroids[i]): random() for i in range(len(centroids))}
    tree = build_huffman_tree(freqs)
    codes = get_huffman_codes(tree, rounded_centroids)
    #print('built huffman tree')

    # encode to binary string with Lempel-Ziv
    string, padding = encode_lz(labels, codes)
    metadata = generate_metadata_string(dims, padding, tree)
    #print('finished encoding')

    # convert to bytes and write to file
    byte_data = convert_to_bytes(metadata + string)
    write_to_file(byte_data, output_path)
    #print('finished compression')
    
    return iterations


def compress_no_lz(input_path, output_path, k):
    """
    Lossless compression that skips the clustering step
    """
    # load image
    image = Image.open(input_path).convert('RGB')
    dims = image.size
    colors = np.array(image.getdata())

    # reduce colors in image (lossy)
    centroids, labels, iterations = cluster(colors, k)
    rounded_centroids = round_centroids(centroids)
    #print('completed clustering\n')

    # build Huffman tree and get codes
    freqs = {tuple(rounded_centroids[i]): (labels == i).sum() for i in range(len(centroids))}
    tree = build_huffman_tree(freqs)
    codes = get_huffman_codes(tree, rounded_centroids)
    #print('built huffman tree')

    # Write huffman codes straight to string with no lempel-ziv
    string = ""
    for label in labels:
        string += codes[label]
    padding = (8 - len(string)%8)%8
    string = padding*'0' + string
    metadata = generate_metadata_string(dims, padding, tree)
    #print('finished encoding')

    # convert to bytes and write to file
    byte_data = convert_to_bytes(metadata + string)
    write_to_file(byte_data, output_path)
    #print('finished compression')

    return iterations


def decompress_no_lz(input_path, output_path):
    """
    decompress image from binary file
    """
    # load text and convert to bits
    bit_string = read_bytes_to_bits(input_path)
    #print('loaded file')

    # read metadata, including formatting tree
    metadata, bit_string = read_metadata(bit_string)
    escape_idx = find_escape_string(bit_string)
    tree = read_huffman_tree(bit_string[:escape_idx])
    #print('read metadata')
    
    # decompress with reverse lempel-ziv
    bit_string = bit_string[escape_idx+32+metadata[2]:]
    colors = decode_no_lz(bit_string, tree)
    #print('decompressed colors')

    # write to image and save
    save_image(colors, metadata[:2], output_path)
    #print('saved decompressed image')