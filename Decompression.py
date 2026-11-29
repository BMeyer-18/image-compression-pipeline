from PIL import Image
import numpy as np
from sys import byteorder

def decompress_image(input_path, output_path):
    """
    decompress image from binary file
    """
    # load text and convert to bits
    bit_string = read_bytes_to_bits(input_path)
    print(bit_string[:152])

    # read metadata (including formatting tree, removing padding)
    #dims, tree, lz_string = read_metadata(bit_string)

    # decompress with reverse lempel-ziv

    # write to image and save


def read_bytes_to_bits(input_path):
    """
    byte data -> bits
    """
    with open(input_path, 'rb') as file:
        byte_data = file.read()
        return ''.join([format(b, '08b') for b in byte_data])


def read_metadata(bit_string):
    """
    read and reformat metadata
    """
    comma = format(ord(','), '08b')
    metadata = []
    current_byte = ""
    print(bit_string[:45])
    while len(metadata) < 3 and len(bit_string) > 8:
        byte = bit_string[0:8]
        if byte == comma:
            metadata.append(int(current_byte,2))
            current_byte = ""
        else:
            current_byte += byte
        bit_string = bit_string[8:]

    return 0, 1, 2