from PIL import Image
import time
from algorithms.LempelZiv import decode_lz

def decompress_image(input_path, output_path):
    """
    Complete the full decompression process from a binary file, including reading metadata,
    reconstructing the Huffman Tree, and performing Lempel-Ziv decompression.

    Args:
        input_path (str): The path to the compressed binary data from the compress_image function

        output_path (str): The path where the decompressed image will be saved
    
    Returns:
        (float): The number of seconds required for rebuilding the Huffman Tree

        (float): The number of seconds required for performing Lempel-Ziv decompression
    """
    # load text and convert to bits
    bit_string = read_bytes_to_bits(input_path)
    #print('loaded file')

    # read metadata, including formatting tree
    metadata, bit_string = read_metadata(bit_string)
    escape_idx = find_escape_string(bit_string)
    huffman_start = time.time()
    tree = read_huffman_tree(bit_string[:escape_idx])
    huffman_time = time.time() - huffman_start
    #print('read metadata')
    
    # decompress with reverse lempel-ziv
    bit_string = bit_string[escape_idx+32+metadata[2]:]
    lz_start = time.time()
    colors = decode_lz(bit_string, tree)
    lz_time = time.time() - lz_start
    #print('decompressed colors')

    # write to image and save
    save_image(colors, metadata[:2], output_path)
    #print('saved decompressed image')

    return huffman_time, lz_time


def read_bytes_to_bits(input_path):
    """
    Read byte data and convert it to a bit string

    Args:
        input_path (str): The path to the binary file to be read
    
    Returns:
        (string): The bit string containing binary data, from the bytes
    """
    with open(input_path, 'rb') as file:
        byte_data = file.read()
        return ''.join([format(b, '08b') for b in byte_data])


def read_metadata(bit_string):
    """
    Read and reformat metadata from the binary data, including dimensions, padding.
    Does not read the Huffman Tree.

    Args:
        bit_string (str): The bit string to read metadata from
    
    Returns:
        (list): A list of metadata as integers, in the following order: height, width, padding

        (str): The rest of the bits of the bit string not used for metadata
    """
    comma = format(ord(','), '08b')
    metadata = []
    current_bytes = ""

    for i in range(0, len(bit_string), 8):
        byte = bit_string[i:i+8]
        if byte == comma:
            if len(current_bytes) == 0:
                pass
            metadata.append(int(current_bytes, 2))
            if len(metadata) == 3:
                return metadata, bit_string[i+8:]
            current_bytes = ""
        else:
            current_bytes += byte

    raise RuntimeError("cannot read metadata")


def find_escape_string(bit_string):
    """
    Locate the escape bit string that marks end of the portion of the bit string representing
    the Huffman Tree.

    Args:
        bit_string (str): The bit string to read metadata from
    
    Returns:
        (int): The index of the start of the escape sequence, or -1 if it cannot be found
    """
    escape = ''.join([format(b, '08b') for b in b'\xAA\xBB\xCC\xDD'])

    for i in range(0, len(bit_string), 8):
        if bit_string[i:i+32] == escape:
            return i

    return -1


def read_huffman_tree(bit_string):
    """
    Read and rebuild the Huffman Tree from the bit string

    Args:
        bit_string (str): The bit string to read metadata from
    
    Returns:
        (tuple): The Huffman Tree, represented as a tuple of tuples of tuples.
    """
    opening = format(ord('('), '08b')
    closing = format(ord(')'), '08b')
    # if bit string is exactly 3 bits, it must be a color, so return rgb
    if len(bit_string) == 24:
        return tuple(int(bit_string[i:i+8], 2) for i in range(0, 24, 8))

    # otherwise, split children and parse each individually without surrounding parentheses
    idx = find_child_split(bit_string)
    left_child = strip_parentheses(bit_string[:idx])
    right_child = strip_parentheses(bit_string[idx:])

    return (read_huffman_tree(left_child), read_huffman_tree(right_child))


def find_child_split(bit_string):
    """
    Find the index of split between children of an internal node in the Huffman Tree,
    as written to binary

    Args:
        bit_string (str): The bit string to read metadata from

    Returns:
        (int): The index of the start of the second child present in the binary pair of children
    """
    opening = format(ord('('), '08b')
    closing = format(ord(')'), '08b')

    # if left child has no parenthesis, assume it uses 3 bits
    if bit_string[:8] != opening:
        return 24

    # search for closing parenthesis of left child
    count = 0
    for i in range(0, len(bit_string), 8):
        byte = bit_string[i:i+8]
        if byte == opening:
            count += 1
        elif byte == closing:
            count -= 1
            if count == 0:
                return i+8

    # if there is at least one opening parenthesis and fewer closing parentheses, formatting must be incorrect
    if count != 0:
        raise ValueError("Huffman string has incorrect parenthesis formatting")


def strip_parentheses(bit_string):
    """
    Strip away outer parentheses, in bit form

    Args:
        bit_string (str): The bit string to read metadata from
    
    Returns:
        The bit string, but without any opening or closing parentheses on the outside
    """
    # strip opening parenthesis if present
    if bit_string[:8] == format(ord('('), '08b'):
        bit_string = bit_string[8:]

    # strip closing parenthesis if present
    if bit_string[-8:] == format(ord(')'), '08b'):
        bit_string = bit_string[:-8]

    # return bit string without outer parentheses
    return bit_string


def save_image(colors, dims, path):
    """
    Save the decompressed image as a file

    Args:
        colors (np.ndarray): Matrix of each color, which should have n rows and 3 columns (RGB)

        dims (tuple): The dimensions of the image to be rebuilt. Must match the number of rows in colors

        path (str): The path at which the decompressed image will be saved
    """
    image = Image.new(mode="RGB", size=dims)
    image.putdata(colors)
    image.save(path, format="jpeg")