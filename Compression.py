from PIL import Image
import numpy as np
import time
from algorithms.KMeansClustering import cluster
from algorithms.HuffmanCoding import build_huffman_tree, get_huffman_codes
from algorithms.LempelZiv import encode_lz

def compress_image(input_path, output_path, k):
    """
    driver function for lossy image compression (with k-means clustering)
    """
    # load image
    image = Image.open(input_path).convert('RGB')
    dims = image.size
    colors = np.array(image.getdata())

    # reduce colors in image (lossy)
    kmeans_start = time.time()
    centroids, labels, iterations = cluster(colors, k)
    kmeans_time = time.time() - kmeans_start
    rounded_centroids = round_centroids(centroids)
    #print('completed clustering\n')

    # build Huffman tree and get codes
    huffman_start = time.time()
    freqs = {tuple(rounded_centroids[i]): (labels == i).sum() for i in range(len(centroids))}
    tree = build_huffman_tree(freqs)
    huffman_tree_time = time.time() - huffman_start
    codes = get_huffman_codes(tree, rounded_centroids)
    huffman_coding_time = time.time() - huffman_tree_time - huffman_start
    #print('built huffman tree')

    # encode to binary string with Lempel-Ziv
    lz_start = time.time()
    string, padding = encode_lz(labels, codes)
    lz_time = time.time() - lz_start
    metadata = generate_metadata_string(dims, padding, tree)
    #print('finished encoding')

    # convert to bytes and write to file
    byte_data = convert_to_bytes(metadata + string)
    write_to_file(byte_data, output_path)
    #print('finished compression')

    return iterations, kmeans_time, huffman_tree_time, huffman_coding_time, lz_time


def round_centroids(centroids):
    """
    Round centroids while avoiding other characters checked in decompression
    """
    opening = ord('(')
    closing = ord(')')

    rounded = centroids.round().astype(int)
    rounded[rounded == opening] = opening-1
    rounded[rounded == closing] = closing+1

    return rounded


def generate_metadata_string(dims, padding, tree):
    """
    Generate string of metadata to preface encoded image
    """
    tree_string = generate_tree_string(tree)
    comma = convert_to_bits(ord(','))
    escape = ''.join([format(b, '08b') for b in b'\xAA\xBB\xCC\xDD'])
    return convert_to_bits(dims[0]) + comma + convert_to_bits(dims[1]) + comma + convert_to_bits(padding) + comma + tree_string + escape


def generate_tree_string(tree):
    """
    generate string to represent tree
    """
    tree_string = ""
    for subtree in tree:
        if len(subtree) == 3:
            for color in subtree:
                tree_string += convert_to_bits(color)
        else:
            tree_string += convert_to_bits(ord('(')) + generate_tree_string(subtree) + convert_to_bits(ord(')'))
    return tree_string


def convert_to_bytes(bit_string):
    """
    convert bits to bytes
    """
    if len(bit_string)%8 != 0:
        raise ValueError("bit string doesn't have a length of a multiple of 8")
    
    byte_list = []
    for i in range(0, len(bit_string), 8):
        byte = bit_string[i:i+8]
        byte_list.append(int(byte, 2))
    return bytes(byte_list)


def convert_to_bits(num):
    """
    convert int to bit string and pad with leading zeros to closest multiple of 8 (rounding up)
    """
    string = format(num, 'b')
    padding = (8 - len(string)%8)%8
    return '0'*padding + string


def write_to_file(byte_data, path):
    """
    write bytes to file
    """
    with open(path, 'wb') as f:
        f.write(byte_data)