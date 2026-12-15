from PIL import Image
import numpy as np
import time
from algorithms.KMeansClustering import cluster
from algorithms.HuffmanCoding import build_huffman_tree, get_huffman_codes
from algorithms.LempelZiv import encode_lz

def compress_image(input_path, output_path, k):
    """
    The driver function for the lossy image compression algorithm, performing
    K-Means Clustering with K-Means++, Huffman Coding, and Lempel-Ziv Compression

    Args:
        input_path (str): The path to the image to be compressed

        output_path (str): The path where the compressed binary file will be saved

        k (int): The number of colors to be present in the compressed image
    
    Returns:
        (int): The number of iterations required for K-Means Clustering

        (float): The number of seconds required for K-Means Clustering

        (float): The number of seconds required for building the Huffman Tree

        (float): The number of seconds required for finding the Huffman Codes
    
        (float): The number of seconds required for performing Lempel-Ziv compression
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
    Round centroids, while avoiding other characters that will be checked in decompression

    Args:
        centroids (np.ndarray): List of points that act as the final colors of the compressed image
    
    Returns:
        (np.ndarray): The same list of points, except all are integers, and none have problematic values.
    """
    opening = ord('(')
    closing = ord(')')

    rounded = centroids.round().astype(int)
    rounded[rounded == opening] = opening-1
    rounded[rounded == closing] = closing+1

    return rounded


def generate_metadata_string(dims, padding, tree):
    """
    Generate a string of metadata to preface the encoded image, showing the dimensions,
    the padding, and the Huffman Tree.

    Args:
        dims (tuple): A tuple of the width and height of the image, in pixels

        padding (int): The number of 0s to be appended to the bit string to get it to an even 8

        tree (tuple): Tuple of tuples of tuples representing the Huffman Tree
    
    Returns:
        (str): The bit string containing all this data, separated by the code for a comma
    """
    tree_string = generate_tree_string(tree)
    comma = convert_to_bits(ord(','))
    escape = ''.join([format(b, '08b') for b in b'\xAA\xBB\xCC\xDD'])
    return convert_to_bits(dims[0]) + comma + convert_to_bits(dims[1]) + comma + convert_to_bits(padding) + comma + tree_string + escape


def generate_tree_string(tree):
    """
    Generate a bit string to represent a Huffman Tree

    Args:
        tree (tuple): Tuple of tuples of tuples representing the Huffman Tree
    
    Returns:
        (str): A representation of the tuple as a string, with each character converted to binary.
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
    Convert bits to bytes

    Args:
        bit_string (str): A string of 0s and 1s
    
    Returns:
        (bytes): A series of bytes formed from the bits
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
    Convert an int to a bit string, and pad with leading zeros to the
    closest multiple of 8 (rounding up)

    Args:
        num (int): The number to be converted to a bit string
    
    Returns:
        (str): The 8-bit bit string representation of the integer
    """
    string = format(num, 'b')
    padding = (8 - len(string)%8)%8
    return '0'*padding + string


def write_to_file(byte_data, path):
    """
    Write the byte data to a file

    Args:
        byte_data (bytes): The bytes to be written to a file

        path (str): The path of the file to be written to
    """
    with open(path, 'wb') as f:
        f.write(byte_data)